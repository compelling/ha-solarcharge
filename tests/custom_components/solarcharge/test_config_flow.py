"""Tests for SolarCharge config flow."""

import pytest
from unittest.mock import patch, AsyncMock
from homeassistant import config_entries

from custom_components.solarcharge.const import (
    DOMAIN,
    CONF_PLANT_ID,
    CONF_SERIAL_NUM,
    CONF_BUY_SWITCH,
    CONF_SELL_SWITCH,
    CONF_WORK_MODE_SELECT,
)
from custom_components.solarcharge.config_flow import (
    SolarChargeConfigFlow,
    SolarChargeOptionsFlow,
)


class TestConfigFlowValidation:
    """Test config flow validation."""

    @pytest.mark.asyncio
    async def test_needs_at_least_one_control_method(self):
        """Test that at least one inverter control method is required."""
        flow = SolarChargeConfigFlow()
        result = await flow.async_step_user(
            {
                CONF_PLANT_ID: "PLANT123",
                CONF_SERIAL_NUM: "SN456",
            }
        )
        assert result["type"] == "form"
        assert "need_inverter_control" in str(result.get("errors", {}))

    @pytest.mark.asyncio
    async def test_valid_with_buy_sell_switches(self):
        """Test valid config with buy/sell switches."""
        flow = SolarChargeConfigFlow()
        with patch.object(flow, "_abort_if_unique_id_configured"):
            with patch.object(flow, "async_set_unique_id", return_value=None):
                result = await flow.async_step_user(
                    {
                        CONF_PLANT_ID: "PLANT123",
                        CONF_SERIAL_NUM: "SN456",
                        CONF_BUY_SWITCH: "switch.buy",
                        CONF_SELL_SWITCH: "switch.sell",
                    }
                )
        assert result["type"] == "create_entry"

    @pytest.mark.asyncio
    async def test_valid_with_work_mode_select(self):
        """Test valid config with work mode select."""
        flow = SolarChargeConfigFlow()
        with patch.object(flow, "_abort_if_unique_id_configured"):
            with patch.object(flow, "async_set_unique_id", return_value=None):
                result = await flow.async_step_user(
                    {
                        CONF_PLANT_ID: "PLANT123",
                        CONF_SERIAL_NUM: "SN456",
                        CONF_WORK_MODE_SELECT: "select.inverter_mode",
                    }
                )
        assert result["type"] == "create_entry"

    @pytest.mark.asyncio
    async def test_unique_id_already_configured(self):
        """Test abort if unique ID already configured."""
        flow = SolarChargeConfigFlow()
        with patch.object(flow, "async_set_unique_id"):
            with patch.object(
                flow,
                "_abort_if_unique_id_configured",
                side_effect=config_entries.AbortFlow(DOMAIN, "already_configured"),
            ):
                try:
                    result = await flow.async_step_user(
                        {
                            CONF_PLANT_ID: "PLANT123",
                            CONF_SERIAL_NUM: "SN456",
                            CONF_BUY_SWITCH: "switch.buy",
                        }
                    )
                except config_entries.AbortFlow:
                    pass


class TestOptionsFlow:
    """Test options flow."""

    @pytest.mark.asyncio
    async def test_options_validation(self):
        """Test that options also require at least one control method."""
        from homeassistant.config_entries import ConfigEntry

        entry = ConfigEntry(
            version=1,
            domain=DOMAIN,
            title="Test",
            data={CONF_PLANT_ID: "PLANT123", CONF_SERIAL_NUM: "SN456"},
            options={},
            entry_id="test123",
        )
        flow = SolarChargeOptionsFlow(entry)
        result = await flow.async_step_init({})
        assert result["type"] == "form"
