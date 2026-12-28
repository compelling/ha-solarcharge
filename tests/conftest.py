"""Pytest configuration and fixtures for SolarCharge tests."""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Add custom_components to path before any imports
sys.path.insert(0, str(Path(__file__).parent.parent / "custom_components"))

# Mock third-party modules that Home Assistant depends on
sys.modules["aiohttp"] = MagicMock()
sys.modules["voluptuous"] = MagicMock()

# Mock homeassistant modules before they are imported
homeassistant = MagicMock()
sys.modules["homeassistant"] = homeassistant

homeassistant.config_entries = MagicMock()
sys.modules["homeassistant.config_entries"] = homeassistant.config_entries

homeassistant.core = MagicMock()
sys.modules["homeassistant.core"] = homeassistant.core

homeassistant.util = MagicMock()
homeassistant.util.dt = MagicMock()
sys.modules["homeassistant.util"] = homeassistant.util
sys.modules["homeassistant.util.dt"] = homeassistant.util.dt

homeassistant.const = MagicMock()
sys.modules["homeassistant.const"] = homeassistant.const

homeassistant.helpers = MagicMock()
homeassistant.helpers.config_validation = MagicMock()
homeassistant.helpers.selector = MagicMock()
homeassistant.helpers.aiohttp_client = MagicMock()
homeassistant.helpers.aiohttp_client.async_get_clientsession = MagicMock()
homeassistant.helpers.event = MagicMock()
homeassistant.helpers.update_coordinator = MagicMock()
sys.modules["homeassistant.helpers"] = homeassistant.helpers
sys.modules["homeassistant.helpers.config_validation"] = homeassistant.helpers.config_validation
sys.modules["homeassistant.helpers.selector"] = homeassistant.helpers.selector
sys.modules["homeassistant.helpers.aiohttp_client"] = homeassistant.helpers.aiohttp_client
sys.modules["homeassistant.helpers.event"] = homeassistant.helpers.event
sys.modules["homeassistant.helpers.update_coordinator"] = homeassistant.helpers.update_coordinator
homeassistant.components = MagicMock()
homeassistant.components.binary_sensor = MagicMock()
homeassistant.components.sensor = MagicMock()
homeassistant.components.switch = MagicMock()
sys.modules["homeassistant.components"] = homeassistant.components
sys.modules["homeassistant.components.binary_sensor"] = homeassistant.components.binary_sensor
sys.modules["homeassistant.components.sensor"] = homeassistant.components.sensor
sys.modules["homeassistant.components.switch"] = homeassistant.components.switch
