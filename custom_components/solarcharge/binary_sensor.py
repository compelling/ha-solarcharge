"""Binary sensors for active SolarCharge buy and sell windows."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SolarChargeCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up SolarCharge binary sensors."""
    coordinator: SolarChargeCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SolarChargeBuyActiveBinarySensor(coordinator, entry),
            SolarChargeSellActiveBinarySensor(coordinator, entry),
        ]
    )


class SolarChargeBaseBinarySensor(CoordinatorEntity[SolarChargeCoordinator], BinarySensorEntity):
    """Base binary sensor class."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "SolarCharge Optimizer",
            "manufacturer": "Compelling Software",
            "model": "Cloud Energy Optimizer",
        }


class SolarChargeBuyActiveBinarySensor(SolarChargeBaseBinarySensor):
    """Indicates whether a grid-buy window is currently active."""

    _attr_name = "Grid Buy Active"
    _attr_icon = "mdi:battery-arrow-down"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_buy_active"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.buy_active)


class SolarChargeSellActiveBinarySensor(SolarChargeBaseBinarySensor):
    """Indicates whether a grid-sell window is currently active."""

    _attr_name = "Grid Sell Active"
    _attr_icon = "mdi:battery-arrow-up"

    def __init__(self, coordinator: SolarChargeCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_sell_active"

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.sell_active)
