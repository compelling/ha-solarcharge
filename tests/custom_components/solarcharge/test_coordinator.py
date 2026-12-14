"""Tests for SolarCharge window logic."""
import sys
from pathlib import Path

# Add the custom_components directory to the path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "custom_components"))

from solarcharge.coordinator import _is_hour_in_window


class TestWindowLogic:
    """Test hour window checking logic."""

    def test_simple_window_in_range(self):
        """Test hour within a simple window."""
        assert _is_hour_in_window(10, 15, 12) is True

    def test_simple_window_at_start(self):
        """Test hour at window start (inclusive)."""
        assert _is_hour_in_window(10, 15, 10) is True

    def test_simple_window_at_end(self):
        """Test hour at window end (exclusive)."""
        assert _is_hour_in_window(10, 15, 15) is False

    def test_simple_window_before_start(self):
        """Test hour before window start."""
        assert _is_hour_in_window(10, 15, 9) is False

    def test_simple_window_after_end(self):
        """Test hour after window end."""
        assert _is_hour_in_window(10, 15, 16) is False

    def test_midnight_wrap_in_range(self):
        """Test hour in midnight-wrapping window."""
        assert _is_hour_in_window(22, 6, 23) is True
        assert _is_hour_in_window(22, 6, 3) is True

    def test_midnight_wrap_outside_range(self):
        """Test hour outside midnight-wrapping window."""
        assert _is_hour_in_window(22, 6, 12) is False

    def test_zero_width_window(self):
        """Test zero-width window (disabled)."""
        assert _is_hour_in_window(10, 10, 10) is False
        assert _is_hour_in_window(10, 10, 9) is False
        assert _is_hour_in_window(10, 10, 11) is False

    def test_disabled_window(self):
        """Test disabled window (0,0)."""
        assert _is_hour_in_window(0, 0, 0) is False
        assert _is_hour_in_window(0, 0, 12) is False

    def test_midnight_at_start(self):
        """Test window starting at midnight."""
        assert _is_hour_in_window(0, 5, 0) is True
        assert _is_hour_in_window(0, 5, 3) is True

    def test_midnight_at_end(self):
        """Test window ending at midnight."""
        assert _is_hour_in_window(20, 0, 20) is True
        assert _is_hour_in_window(20, 0, 23) is True


class TestAggregatedMetrics:
    """Test metric aggregation and averaging."""

    def test_buffer_add_and_average(self):
        """Test adding samples and calculating average."""
        from solarcharge.coordinator import DataBuffer

        buf = DataBuffer()
        buf.add(1.0, 0.5, 0.2, 0.3, 0.75)
        buf.add(2.0, 1.0, 0.4, 0.6, 0.80)

        avg = buf.average()
        assert avg is not None
        assert avg.solar == 1.5
        assert avg.export == 0.75
        assert avg.pack == 0.3
        assert avg.usage == 0.45
        assert avg.soc == 0.80  # Latest SoC

    def test_buffer_clear(self):
        """Test buffer clearing."""
        from solarcharge.coordinator import DataBuffer

        buf = DataBuffer()
        buf.add(1.0, 0.5, 0.2, 0.3, 0.75)
        buf.clear()

        avg = buf.average()
        assert avg is None

    def test_buffer_empty_average(self):
        """Test average on empty buffer."""
        from solarcharge.coordinator import DataBuffer

        buf = DataBuffer()
        avg = buf.average()
        assert avg is None

    def test_buffer_soc_latest_value(self):
        """Test that buffer keeps latest SoC value."""
        from solarcharge.coordinator import DataBuffer

        buf = DataBuffer()
        buf.add(1.0, 0.5, 0.2, 0.3, 0.75)
        buf.add(2.0, 1.0, 0.4, 0.6, None)
        buf.add(1.5, 0.7, 0.3, 0.4, 0.80)

        avg = buf.average()
        assert avg is not None
        assert avg.soc == 0.80  # Latest non-None SoC

    def test_buffer_multiple_samples_averaging(self):
        """Test averaging with multiple samples."""
        from solarcharge.coordinator import DataBuffer

        buf = DataBuffer()
        for _ in range(10):
            buf.add(2.0, 1.0, 0.5, 1.5, 0.80)

        avg = buf.average()
        assert avg is not None
        assert avg.solar == 2.0
        assert avg.export == 1.0
        assert avg.pack == 0.5
        assert avg.usage == 1.5
        assert avg.soc == 0.80

