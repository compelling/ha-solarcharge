"""Tests for SolarCharge integration."""
import pytest


@pytest.fixture
def hass_client():
    """Mock Home Assistant instance."""
    class MockHass:
        def __init__(self):
            self.states = {}
            self.services_called = []
        
        def get_state(self, entity_id):
            return self.states.get(entity_id)
    
    return MockHass()
