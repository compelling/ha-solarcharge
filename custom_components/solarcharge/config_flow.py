"""Config flow for SolarCharge integration."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_BATTERY_SOC_SENSOR,
    CONF_BUY_SWITCH,
    CONF_CHARGER_AMPS_NUMBER,
    CONF_CHARGER_ID,
    CONF_CHARGER_SWITCH,
    CONF_EXPORT_SENSOR,
    CONF_IMPORT_SENSOR,
    CONF_KILL_SWITCH,
    CONF_LOAD_SENSOR,
    CONF_MODE_BUY,
    CONF_MODE_DEFAULT,
    CONF_MODE_SELL,
    CONF_PLANT_ID,
    CONF_SELL_SWITCH,
    CONF_SERIAL_NUM,
    CONF_SOLAR_SENSOR,
    CONF_WORK_MODE_SELECT,
    DOMAIN,
)


def _build_schema(defaults: dict[str, Any], include_credentials: bool = True) -> vol.Schema:
    """Build config/options schema with native HA entity pickers."""
    fields: dict[Any, Any] = {}

    if include_credentials:
        fields[vol.Required(CONF_PLANT_ID, default=defaults.get(CONF_PLANT_ID, ""))] = str
        fields[vol.Required(CONF_SERIAL_NUM, default=defaults.get(CONF_SERIAL_NUM, ""))] = str

    fields[vol.Optional(CONF_CHARGER_ID, default=defaults.get(CONF_CHARGER_ID, ""))] = str

    power_selector = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="sensor", device_class="power")
    )
    soc_selector = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="sensor", device_class="battery")
    )
    switch_selector = selector.EntitySelector(
        selector.EntitySelectorConfig(domain=["switch", "input_boolean"])
    )
    select_selector = selector.EntitySelector(
        selector.EntitySelectorConfig(domain=["select", "input_select"])
    )
    number_selector = selector.EntitySelector(
        selector.EntitySelectorConfig(domain=["number", "input_number"])
    )

    for key in (CONF_SOLAR_SENSOR, CONF_LOAD_SENSOR, CONF_EXPORT_SENSOR, CONF_IMPORT_SENSOR):
        if defaults.get(key):
            fields[vol.Optional(key, default=defaults[key])] = power_selector
        else:
            fields[vol.Optional(key)] = power_selector

    if defaults.get(CONF_BATTERY_SOC_SENSOR):
        fields[
            vol.Optional(
                CONF_BATTERY_SOC_SENSOR, default=defaults[CONF_BATTERY_SOC_SENSOR]
            )
        ] = soc_selector
    else:
        fields[vol.Optional(CONF_BATTERY_SOC_SENSOR)] = soc_selector

    # Option A: Separate Buy/Sell Switches
    for key in (CONF_BUY_SWITCH, CONF_SELL_SWITCH):
        if defaults.get(key):
            fields[vol.Optional(key, default=defaults[key])] = switch_selector
        else:
            fields[vol.Optional(key)] = switch_selector

    # Option B: Single Work-Mode Select Entity
    if defaults.get(CONF_WORK_MODE_SELECT):
        fields[
            vol.Optional(
                CONF_WORK_MODE_SELECT, default=defaults[CONF_WORK_MODE_SELECT]
            )
        ] = select_selector
    else:
        fields[vol.Optional(CONF_WORK_MODE_SELECT)] = select_selector

    fields[
        vol.Optional(CONF_MODE_BUY, default=defaults.get(CONF_MODE_BUY, "Battery First"))
    ] = str
    fields[
        vol.Optional(CONF_MODE_SELL, default=defaults.get(CONF_MODE_SELL, "Grid First"))
    ] = str
    fields[
        vol.Optional(CONF_MODE_DEFAULT, default=defaults.get(CONF_MODE_DEFAULT, "Load First"))
    ] = str

    # EV Charger Entities
    if defaults.get(CONF_CHARGER_SWITCH):
        fields[
            vol.Optional(CONF_CHARGER_SWITCH, default=defaults[CONF_CHARGER_SWITCH])
        ] = switch_selector
    else:
        fields[vol.Optional(CONF_CHARGER_SWITCH)] = switch_selector

    if defaults.get(CONF_CHARGER_AMPS_NUMBER):
        fields[
            vol.Optional(
                CONF_CHARGER_AMPS_NUMBER, default=defaults[CONF_CHARGER_AMPS_NUMBER]
            )
        ] = number_selector
    else:
        fields[vol.Optional(CONF_CHARGER_AMPS_NUMBER)] = number_selector

    fields[vol.Optional(CONF_KILL_SWITCH, default=defaults.get(CONF_KILL_SWITCH, False))] = bool
    return vol.Schema(fields)


class SolarChargeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for SolarCharge."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle the initial setup step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            # Validate that at least one inverter control method is configured
            has_buy_sell = user_input.get(CONF_BUY_SWITCH) or user_input.get(CONF_SELL_SWITCH)
            has_work_mode = user_input.get(CONF_WORK_MODE_SELECT)
            if not (has_buy_sell or has_work_mode):
                errors["base"] = "need_inverter_control"

            if not errors:
                await self.async_set_unique_id(
                    f"{user_input[CONF_PLANT_ID]}_{user_input[CONF_SERIAL_NUM]}"
                )
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"SolarCharge ({user_input[CONF_PLANT_ID]})",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_build_schema({}, include_credentials=True),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> SolarChargeOptionsFlow:
        """Return the options flow."""
        return SolarChargeOptionsFlow(config_entry)


class SolarChargeOptionsFlow(OptionsFlow):
    """Handle SolarCharge options updates."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            # Validate that at least one inverter control method is configured
            has_buy_sell = user_input.get(CONF_BUY_SWITCH) or user_input.get(CONF_SELL_SWITCH)
            has_work_mode = user_input.get(CONF_WORK_MODE_SELECT)
            if not (has_buy_sell or has_work_mode):
                errors["base"] = "need_inverter_control"

            if not errors:
                return self.async_create_entry(title="", data=user_input)

        merged = {**self._config_entry.data, **self._config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=_build_schema(merged, include_credentials=False),
            errors=errors,
        )

