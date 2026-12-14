"""Control switches for SolarCharge overrides and kill switch."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_KILL_SWITCH, DOMAIN
from .coordinator import SolarChargeCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up SolarCharge switches."""
    coordinator: SolarChargeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SolarChargeGridBuySwitch(coordinator, entry),
            SolarChargeGridSellSwitch(coordinator, entry),
            SolarChargeEvOverrideSwitch(coordinator, entry),
            SolarChargeKillSwitch(coordinator, entry),
        ]
    )


class SolarChargeBaseSwitch(CoordinatorEntity[SolarChargeCoordinator], SwitchEntity):
    """Base switch class."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "SolarCharge Optimizer",
            "manufacturer": "Compelling Software",
            "model": "Cloud Energy Optimizer",
        }


class SolarChargeGridBuySwitch(SolarChargeBaseSwitch):
    """Switch representing and overriding Grid Buy (AC Charge) mode."""

    _attr_name = "Grid Buy Mode"
    _attr_icon = "mdi:transmission-tower-import"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_grid_buy"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.buy_active)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_force_inverter_mode("buy", True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_force_inverter_mode("buy", False)


class SolarChargeGridSellSwitch(SolarChargeBaseSwitch):
    """Switch representing and overriding Grid Sell (Discharge) mode."""

    _attr_name = "Grid Sell Mode"
    _attr_icon = "mdi:transmission-tower-export"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_grid_sell"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.sell_active)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_force_inverter_mode("sell", True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_force_inverter_mode("sell", False)


class SolarChargeEvOverrideSwitch(SolarChargeBaseSwitch):
    """Switch to force EV charging at max amps outside SolarCharge schedule."""

    _attr_name = "EV Force Max Charge"
    _attr_icon = "mdi:ev-station"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_ev_override"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.ev_force_charge)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_ev_override(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_ev_override(False)


class SolarChargeKillSwitch(SolarChargeBaseSwitch):
    """Switch to block all inverter control writes while keeping telemetry uploads active."""

    _attr_name = "Inverter Write Kill Switch"
    _attr_icon = "mdi:shield-lock"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_kill_switch"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.kill_switch)

    async def async_turn_on(self, **kwargs: Any) -> None:
        new_options = {**self._entry.options, CONF_KILL_SWITCH: True}
        self.hass.config_entries.async_update_entry(self._entry, options=new_options)

    async def async_turn_off(self, **kwargs: Any) -> None:
        new_options = {**self._entry.options, CONF_KILL_SWITCH: False}
        self.hass.config_entries.async_update_entry(self._entry, options=new_options)
