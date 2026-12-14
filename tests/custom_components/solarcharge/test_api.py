"""Tests for SolarCharge API client."""

from custom_components.solarcharge.api import (
    AggregatedMetrics,
    ChargerSettings,
    InverterSettings,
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
