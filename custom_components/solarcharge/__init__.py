"""The SolarCharge integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SolarChargeApiClient
from .const import CONF_CHARGER_ID, CONF_PLANT_ID, CONF_SERIAL_NUM, DOMAIN
from .coordinator import SolarChargeCoordinator

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR, Platform.SWITCH]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up SolarCharge from a config entry."""
    session = async_get_clientsession(hass)
    api = SolarChargeApiClient(
        session=session,
        plant_id=entry.data[CONF_PLANT_ID],
        serial_num=entry.data[CONF_SERIAL_NUM],
        charger_id=entry.options.get(CONF_CHARGER_ID) or entry.data.get(CONF_CHARGER_ID),
    )

    coordinator = SolarChargeCoordinator(hass, entry, api)
    coordinator.start_sampling()
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload integration when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    coordinator: SolarChargeCoordinator = hass.data[DOMAIN][entry.entry_id]
    coordinator.stop_sampling()

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return bool(unload_ok)
