"""Tests for SolarCharge API client."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from custom_components.solarcharge.api import (
    InverterSettings,
    ChargerSettings,
    AggregatedMetrics,
    _to_int,
)


class TestToIntConversion:
    """Test integer conversion helper."""

    def test_valid_string_int(self):
        """Test converting valid string to int."""
        assert _to_int("42") == 42

    def test_valid_int(self):
        """Test int passthrough."""
        assert _to_int(42) == 42

    def test_zero_string(self):
        """Test '00' string converts to default."""
        assert _to_int("00") == 0

    def test_none_returns_default(self):
        """Test None returns default."""
        assert _to_int(None) == 0
        assert _to_int(None, default=10) == 10

    def test_invalid_string(self):
        """Test invalid string returns default."""
        assert _to_int("invalid") == 0
        assert _to_int("invalid", default=5) == 5


class TestInverterSettings:
    """Test InverterSettings dataclass."""

    def test_create_settings(self):
        """Test creating inverter settings."""
        settings = InverterSettings(
            sell_from=9,
            sell_to=12,
            buy_from=14,
            buy_to=20,
            profile_name="Test",
        )
        assert settings.sell_from == 9
        assert settings.sell_to == 12
        assert settings.buy_from == 14
        assert settings.buy_to == 20
        assert settings.profile_name == "Test"


class TestChargerSettings:
    """Test ChargerSettings dataclass."""

    def test_create_settings(self):
        """Test creating charger settings."""
        settings = ChargerSettings(
            from_hour=10,
            to_hour=16,
            amps=16,
            voltage=230,
            max_amps=20,
            profile_name="Eco",
        )
        assert settings.from_hour == 10
        assert settings.to_hour == 16
        assert settings.amps == 16
        assert settings.voltage == 230
        assert settings.max_amps == 20
        assert settings.profile_name == "Eco"


class TestAggregatedMetrics:
    """Test AggregatedMetrics dataclass."""

    def test_create_metrics(self):
        """Test creating aggregated metrics."""
        metrics = AggregatedMetrics(
            solar=5.2,
            export=0.5,
            pack=1.0,
            usage=3.7,
            soc=0.75,
        )
        assert metrics.solar == 5.2
        assert metrics.export == 0.5
        assert metrics.pack == 1.0
        assert metrics.usage == 3.7
        assert metrics.soc == 0.75

    def test_metrics_without_soc(self):
        """Test metrics without SoC."""
        metrics = AggregatedMetrics(
            solar=5.2,
            export=0.5,
            pack=1.0,
            usage=3.7,
        )
        assert metrics.soc is None


class TestSolarChargeApiClient:
    """Test API client."""

    @pytest.mark.asyncio
    async def test_client_initialization(self):
        """Test API client initialization."""
        from custom_components.solarcharge.api import SolarChargeApiClient

        session = AsyncMock()
        client = SolarChargeApiClient(
            session=session,
            plant_id="PLANT123",
            serial_num="SN456",
            charger_id="CH789",
        )
        assert client._plant_id == "PLANT123"
        assert client._serial_num == "SN456"
        assert client._charger_id == "CH789"

    @pytest.mark.asyncio
    async def test_client_no_charger_id(self):
        """Test API client without charger ID."""
        from custom_components.solarcharge.api import SolarChargeApiClient

        session = AsyncMock()
        client = SolarChargeApiClient(
            session=session,
            plant_id="PLANT123",
            serial_num="SN456",
        )
        assert client._charger_id == ""

    @pytest.mark.asyncio
    async def test_upload_metrics_success(self):
        """Test successful metrics upload."""
        from custom_components.solarcharge.api import SolarChargeApiClient

        session = AsyncMock()
        response = AsyncMock()
        response.status = 200
        session.post.return_value.__aenter__.return_value = response

        client = SolarChargeApiClient(
            session=session,
            plant_id="PLANT123",
            serial_num="SN456",
        )

        metrics = AggregatedMetrics(
            solar=5.0,
            export=0.5,
            pack=1.0,
            usage=3.5,
            soc=0.75,
        )
        now = datetime.now()
        result = await client.upload_metrics(metrics, "14:00", "14:05", now)

        assert result is True
        session.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_upload_metrics_failure(self):
        """Test failed metrics upload."""
        from custom_components.solarcharge.api import SolarChargeApiClient

        session = AsyncMock()
        response = AsyncMock()
        response.status = 500
        session.post.return_value.__aenter__.return_value = response

        client = SolarChargeApiClient(
            session=session,
            plant_id="PLANT123",
            serial_num="SN456",
        )

        metrics = AggregatedMetrics(
            solar=5.0,
            export=0.5,
            pack=1.0,
            usage=3.5,
            soc=0.75,
        )
        now = datetime.now()
        result = await client.upload_metrics(metrics, "14:00", "14:05", now)

        assert result is False
