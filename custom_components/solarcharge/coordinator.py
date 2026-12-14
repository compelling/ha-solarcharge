"""Coordinator handling 5s HA sensor sampling, 5m cloud sync, and entity execution."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN, UnitOfPower
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .api import (
    AggregatedMetrics,
    ChargerSettings,
    InverterSettings,
    SolarChargeApiClient,
)
from .const import (
    CONF_BATTERY_SOC_SENSOR,
    CONF_BUY_SWITCH,
    CONF_CHARGER_AMPS_NUMBER,
    CONF_CHARGER_SWITCH,
    CONF_EXPORT_SENSOR,
    CONF_IMPORT_SENSOR,
    CONF_KILL_SWITCH,
    CONF_LOAD_SENSOR,
    CONF_MODE_BUY,
    CONF_MODE_DEFAULT,
    CONF_MODE_SELL,
    CONF_SELL_SWITCH,
    CONF_SOLAR_SENSOR,
    CONF_WORK_MODE_SELECT,
    DEFAULT_MAX_AMPS,
    DOMAIN,
    SAMPLE_INTERVAL_SECONDS,
    SYNC_INTERVAL_SECONDS,
)

_LOGGER = logging.getLogger(__name__)


def _is_hour_in_window(start_hour: int, stop_hour: int, current_hour: int) -> bool:
    """Check if current_hour is within [start_hour, stop_hour), handling midnight wrap."""
    if (start_hour == 0 and stop_hour == 0) or start_hour == stop_hour:
        return False
    if start_hour < stop_hour:
        return start_hour <= current_hour < stop_hour
    return current_hour >= start_hour or current_hour < stop_hour


class DataBuffer:
    """Accumulates 5-second power samples for 5-minute averaging."""

    def __init__(self) -> None:
        self.solar: list[float] = []
        self.export: list[float] = []
        self.pack: list[float] = []
        self.usage: list[float] = []
        self.latest_soc: float | None = None

    def add(
        self,
        solar_kw: float,
        export_kw: float,
        pack_kw: float,
        usage_kw: float,
        soc: float | None,
    ) -> None:
        self.solar.append(solar_kw)
        self.export.append(export_kw)
        self.pack.append(pack_kw)
        self.usage.append(usage_kw)
        if soc is not None:
            self.latest_soc = soc

    def average(self) -> AggregatedMetrics | None:
        if not self.solar:
            return None

        def avg(vals: list[float]) -> float:
            return round(sum(vals) / len(vals), 3)

        return AggregatedMetrics(
            solar=avg(self.solar),
            export=avg(self.export),
            pack=avg(self.pack),
            usage=avg(self.usage),
            soc=self.latest_soc,
        )

    def clear(self) -> None:
        self.solar.clear()
        self.export.clear()
        self.pack.clear()
        self.usage.clear()
        self.latest_soc = None


class SolarChargeCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinates SolarCharge cloud sync and local HA entity control."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: SolarChargeApiClient) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=SYNC_INTERVAL_SECONDS),
        )
        self.entry = entry
        self.api = api
        self.buffer = DataBuffer()
        self._unsub_sampler = None

        self.inverter_settings: InverterSettings | None = None
        self.charger_settings: ChargerSettings | None = None
        self.ev_force_charge: bool = False
        self.buy_active: bool = False
        self.sell_active: bool = False
        self.ev_active_amps: int = 0

    @property
    def kill_switch(self) -> bool:
        """Return True if inverter control writes are blocked."""
        return bool(self._get_cfg(CONF_KILL_SWITCH, False))

    def _get_cfg(self, key: str, default: Any = None) -> Any:
        """Read from options first, falling back to data."""
        if key in self.entry.options:
            return self.entry.options[key]
        return self.entry.data.get(key, default)

    def start_sampling(self) -> None:
        """Start the 5-second local entity sampler."""
        if self._unsub_sampler is None:
            self._unsub_sampler = async_track_time_interval(
                self.hass,
                self._async_sample_entities,
                timedelta(seconds=SAMPLE_INTERVAL_SECONDS),
            )

    def stop_sampling(self) -> None:
        """Stop the 5-second local entity sampler."""
        if self._unsub_sampler is not None:
            self._unsub_sampler()
            self._unsub_sampler = None

    def _read_power_kw(self, entity_id: str | None) -> float:
        """Read a power sensor from HA and normalize W -> kW."""
        if not entity_id:
            return 0.0
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
            return 0.0
        try:
            val = float(state.state)
        except ValueError:
            return 0.0
        unit = state.attributes.get("unit_of_measurement", UnitOfPower.WATT)
        if unit == UnitOfPower.WATT:
            return max(val, 0.0) / 1000.0
        return max(val, 0.0)

    def _read_soc_fraction(self, entity_id: str | None) -> float | None:
        """Read battery SoC (%) from HA and return 0.0-1.0."""
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
            return None
        try:
            pct = float(state.state)
            return min(max(pct / 100.0, 0.0), 1.0)
        except ValueError:
            return None

    @callback
    def _async_sample_entities(self, _now: datetime) -> None:
        """Sample local HA solar/battery sensors every 5 seconds."""
        solar_kw = self._read_power_kw(self._get_cfg(CONF_SOLAR_SENSOR))
        export_kw = self._read_power_kw(self._get_cfg(CONF_EXPORT_SENSOR))
        pack_kw = self._read_power_kw(self._get_cfg(CONF_IMPORT_SENSOR))
        usage_kw = self._read_power_kw(self._get_cfg(CONF_LOAD_SENSOR))
        soc = self._read_soc_fraction(self._get_cfg(CONF_BATTERY_SOC_SENSOR))

        self.buffer.add(solar_kw, export_kw, pack_kw, usage_kw, soc)

    async def _async_update_data(self) -> dict[str, Any]:
        """Run every 5 minutes: upload averaged telemetry, fetch schedules, and execute control."""
        try:
            now = dt_util.now()

            # 1. Upload averaged metrics
            avg = self.buffer.average()
            if avg is not None:
                start_dt = now - timedelta(seconds=SYNC_INTERVAL_SECONDS)
                uploaded = await self.api.upload_metrics(
                    avg,
                    start_dt.strftime("%H:%M"),
                    now.strftime("%H:%M"),
                    now,
                )
                if uploaded:
                    self.buffer.clear()

            # 2. Fetch and apply inverter buy/sell schedule
            inv_settings = await self.api.get_inverter_settings()
            if inv_settings is not None:
                self.inverter_settings = inv_settings
                await self._apply_inverter_schedule(inv_settings, now.hour)

            # 3. Fetch and apply EV charger schedule
            chg_settings = await self.api.get_charger_settings()
            if chg_settings is not None:
                self.charger_settings = chg_settings
            await self._apply_charger_schedule(now.hour)

            return {
                "buy_active": self.buy_active,
                "sell_active": self.sell_active,
                "ev_active_amps": self.ev_active_amps,
                "inverter_settings": self.inverter_settings,
                "charger_settings": self.charger_settings,
            }
        except Exception as err:
            _LOGGER.error("Error in SolarCharge update cycle: %s", err)
            raise

    async def _apply_inverter_schedule(self, settings: InverterSettings, current_hour: int) -> None:
        """Apply buy/sell state to HA switch entities and/or work-mode select entity."""
        want_buy = _is_hour_in_window(settings.buy_from, settings.buy_to, current_hour)
        want_sell = _is_hour_in_window(settings.sell_from, settings.sell_to, current_hour)

        self.buy_active = want_buy
        self.sell_active = want_sell

        if self.kill_switch:
            _LOGGER.warning(
                "Inverter kill switch active: skipping HA control calls (buy=%s, sell=%s)",
                want_buy,
                want_sell,
            )
            return

        buy_entity = self._get_cfg(CONF_BUY_SWITCH)
        if buy_entity:
            await self._set_switch_state(buy_entity, want_buy)

        sell_entity = self._get_cfg(CONF_SELL_SWITCH)
        if sell_entity:
            await self._set_switch_state(sell_entity, want_sell)

        await self._apply_work_mode_select(want_buy, want_sell)

    async def async_force_inverter_mode(self, mode: str, enable: bool) -> bool:
        """Manually override buy or sell mode from HA switch and sync to SolarCharge."""
        if self.kill_switch:
            _LOGGER.warning("Blocked manual inverter %s toggle due to kill switch", mode)
            return False

        current = self.inverter_settings or InverterSettings(0, 0, 0, 0)
        if mode == "buy":
            has_window = current.buy_from != current.buy_to
            start_h = current.buy_from if (enable and has_window) else (2 if enable else 0)
            stop_h = current.buy_to if (enable and has_window) else (6 if enable else 0)
            updated = InverterSettings(current.sell_from, current.sell_to, start_h, stop_h)
            entity_id = self._get_cfg(CONF_BUY_SWITCH)
            self.buy_active = enable
            if enable:
                self.sell_active = False
        else:
            has_window = current.sell_from != current.sell_to
            start_h = current.sell_from if (enable and has_window) else (9 if enable else 0)
            stop_h = current.sell_to if (enable and has_window) else (12 if enable else 0)
            updated = InverterSettings(start_h, stop_h, current.buy_from, current.buy_to)
            entity_id = self._get_cfg(CONF_SELL_SWITCH)
            self.sell_active = enable
            if enable:
                self.buy_active = False

        if entity_id:
            await self._set_switch_state(entity_id, enable)

        await self._apply_work_mode_select(self.buy_active, self.sell_active)

        self.inverter_settings = updated
        await self.api.set_inverter_settings(updated)
        self.async_set_updated_data(self.data or {})
        return True

    async def _apply_work_mode_select(self, want_buy: bool, want_sell: bool) -> None:
        """Set inverter work mode select option if configured."""
        select_entity = self._get_cfg(CONF_WORK_MODE_SELECT)
        if not select_entity:
            return

        if want_buy:
            target_option = self._get_cfg(CONF_MODE_BUY, "Battery First")
        elif want_sell:
            target_option = self._get_cfg(CONF_MODE_SELL, "Grid First")
        else:
            target_option = self._get_cfg(CONF_MODE_DEFAULT, "Load First")

        current = self.hass.states.get(select_entity)
        if current and current.state == target_option:
            return

        domain = select_entity.split(".", 1)[0]
        await self.hass.services.async_call(
            domain,
            "select_option",
            {"entity_id": select_entity, "option": target_option},
            blocking=True,
        )

    async def _apply_charger_schedule(self, current_hour: int) -> None:
        """Control EV charger switch and amperage number entity."""
        chg_switch = self._get_cfg(CONF_CHARGER_SWITCH)
        chg_amps_num = self._get_cfg(CONF_CHARGER_AMPS_NUMBER)
        if not chg_switch and not chg_amps_num:
            return

        settings = self.charger_settings
        max_amps = settings.max_amps if settings and settings.max_amps else DEFAULT_MAX_AMPS

        if self.ev_force_charge:
            target_amps = max_amps
        elif (
            settings
            and settings.amps > 0
            and _is_hour_in_window(settings.from_hour, settings.to_hour, current_hour)
        ):
            target_amps = min(settings.amps, max_amps)
        else:
            target_amps = 0

        self.ev_active_amps = target_amps

        if chg_amps_num:
            await self.hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": chg_amps_num, "value": target_amps},
                blocking=True,
            )
        if chg_switch:
            await self._set_switch_state(chg_switch, target_amps > 0)

    async def async_set_ev_override(self, enable: bool) -> None:
        """Toggle manual EV max-current override."""
        self.ev_force_charge = enable
        await self._apply_charger_schedule(dt_util.now().hour)
        self.async_set_updated_data(self.data or {})

    async def _set_switch_state(self, entity_id: str, turn_on: bool) -> None:
        """Call switch.turn_on or switch.turn_off if state differs."""
        current_state = self.hass.states.get(entity_id)
        desired_state = "on" if turn_on else "off"
        if current_state and current_state.state == desired_state:
            return
        domain = entity_id.split(".", 1)[0]
        service = "turn_on" if turn_on else "turn_off"
        await self.hass.services.async_call(
            domain,
            service,
            {"entity_id": entity_id},
            blocking=True,
        )
