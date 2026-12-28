"""Diagnostic and schedule status sensors for SolarCharge."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SolarChargeCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up SolarCharge sensors."""
    coordinator: SolarChargeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SolarChargeBuyWindowSensor(coordinator, entry),
            SolarChargeSellWindowSensor(coordinator, entry),
            SolarChargeEvPowerSensor(coordinator, entry),
        ]
    )


class SolarChargeBaseSensor(CoordinatorEntity[SolarChargeCoordinator], SensorEntity):
    """Base sensor class."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "SolarCharge Optimizer",
            "manufacturer": "Compelling Software",
            "model": "Cloud Energy Optimizer",
        }


class SolarChargeBuyWindowSensor(SolarChargeBaseSensor):
    """Displays the active grid-buy time window from SolarCharge."""

    _attr_name = "Grid Buy Window"
    _attr_icon = "mdi:battery-charging"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_buy_window"

    @property
    def native_value(self) -> str:
        s = self.coordinator.inverter_settings
        if not s or (s.buy_from == 0 and s.buy_to == 0):
            return "Off"
        return f"{s.buy_from:02d}:00-{s.buy_to:02d}:00"

    @property
    def extra_state_attributes(self) -> dict[str, int | bool]:
        s = self.coordinator.inverter_settings
        return {
            "active": self.coordinator.buy_active,
            "from_hour": s.buy_from if s else 0,
            "to_hour": s.buy_to if s else 0,
        }


class SolarChargeSellWindowSensor(SolarChargeBaseSensor):
    """Displays the active grid-sell time window from SolarCharge."""

    _attr_name = "Grid Sell Window"
    _attr_icon = "mdi:transmission-tower-export"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_sell_window"

    @property
    def native_value(self) -> str:
        s = self.coordinator.inverter_settings
        if not s or (s.sell_from == 0 and s.sell_to == 0):
            return "Off"
        return f"{s.sell_from:02d}:00-{s.sell_to:02d}:00"

    @property
    def extra_state_attributes(self) -> dict[str, int | bool]:
        s = self.coordinator.inverter_settings
        return {
            "active": self.coordinator.sell_active,
            "from_hour": s.sell_from if s else 0,
            "to_hour": s.sell_to if s else 0,
        }


class SolarChargeEvPowerSensor(SolarChargeBaseSensor):
    """Displays target EV charging power calculated from SolarCharge schedule."""

    _attr_name = "EV Target Power"
    _attr_device_class = SensorDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_ev_target_power"

    @property
    def native_value(self) -> int:
        voltage = (
            self.coordinator.charger_settings.voltage if self.coordinator.charger_settings else 230
        )
        return int(self.coordinator.ev_active_amps * voltage)
