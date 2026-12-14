"""Pytest configuration and fixtures for SolarCharge tests."""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Add custom_components to path before any imports
sys.path.insert(0, str(Path(__file__).parent.parent / "custom_components"))

# Mock homeassistant modules before they are imported
sys.modules["homeassistant"] = MagicMock()
sys.modules["homeassistant.config_entries"] = MagicMock()
sys.modules["homeassistant.core"] = MagicMock()
sys.modules["homeassistant.util"] = MagicMock()
sys.modules["homeassistant.util.dt"] = MagicMock()
sys.modules["homeassistant.const"] = MagicMock()
sys.modules["homeassistant.helpers.config_validation"] = MagicMock()
sys.modules["homeassistant.helpers.selector"] = MagicMock()
