# Development Guide

## Overview

This guide covers setup, testing, code quality, integration testing, and troubleshooting for SolarCharge developers.

### Important Notes for Developers & Agents
- **Git workflow**: Never create git commits; user handles all commits
- **Runtime environment**: The plugin runs on a Raspberry Pi, not locally
- **Inspecting runtime state**: Never search the local filesystem for Home Assistant config files or runtime data. Always ask the user to SSH into the Pi if you need to inspect runtime state

## Setup

### Install Development Dependencies
```bash
pip install -r requirements-dev.txt
```

This installs:
- **Testing**: pytest, pytest-asyncio, pytest-cov
- **Formatting**: black
- **Linting**: ruff
- **Type Checking**: mypy

## Testing

### Run All Tests
```bash
pytest
```

Runs all 25+ test cases across:
- `test_coordinator.py` - Window logic (10+ cases), buffer averaging (5+ cases)
- `test_api.py` - API client and dataclasses (10+ cases)
- `test_config_flow.py` - Configuration validation (5+ cases)

### Run Specific Test File
```bash
pytest tests/custom_components/solarcharge/test_coordinator.py -v
```

### Run Tests with Coverage
```bash
pytest --cov=custom_components/solarcharge tests/
```

### Run Only Window Logic Tests
```bash
pytest tests/custom_components/solarcharge/test_coordinator.py::TestWindowLogic -v
```

### Test Infrastructure
Tests use `sys.path` manipulation to import integration code without Home Assistant dependencies, allowing local execution without HA installation.

## Code Quality

### Format Code with Black
```bash
black custom_components/solarcharge/ tests/
```
Configured for line-length=100 (see `pyproject.toml`)

### Lint with Ruff
```bash
ruff check custom_components/solarcharge/ tests/
```
Configured for Python 3.11+ with selective rules (see `pyproject.toml`)

### Type Check with MyPy
```bash
mypy custom_components/solarcharge/
```
Configured to enforce type hints (see `pyproject.toml`)

## Integration Testing in Home Assistant

### Manual Testing in Dev Environment
1. Copy the integration to your Home Assistant dev instance:
   ```bash
   rsync -avz --delete \
     ./custom_components/solarcharge/ \
     USER@192.168.x.y:/config/custom_components/solarcharge/
   ```

2. Restart Home Assistant Core:
   ```bash
   ssh USER@192.168.x.y "ha core restart"
   ```

3. Add the integration via UI: **Settings → Devices & Services → + Add Integration → SolarCharge**

### Configuration Flow Testing

**Test without control entities:**
- Expected: Error message "Configure at least one of: Buy/Sell Switches or Work Mode Select entity."
- This validation is enforced in both `async_step_user()` and `async_step_init()`

**Test with Buy/Sell switches:**
- Configure both Grid Buy and Grid Sell switches
- Expected: Integration creates entry successfully

**Test with Work Mode Select:**
- Configure Inverter Work Mode dropdown with mode names
- Expected: Integration creates entry successfully

**Test with both:**
- Configure both switches and work mode
- Expected: Integration creates entry successfully (validation accepts either/both)

### Runtime Testing

1. **Verify sensors appear:**
   - `sensor.solarcharge_optimizer_grid_buy_window` → Active buy window
   - `sensor.solarcharge_optimizer_grid_sell_window` → Active sell window
   - `sensor.solarcharge_optimizer_ev_target_power` → Target EV power (Watts)

2. **Verify switches appear:**
   - `switch.solarcharge_optimizer_grid_buy_mode` → Manual buy override
   - `switch.solarcharge_optimizer_grid_sell_mode` → Manual sell override
   - `switch.solarcharge_optimizer_ev_force_max_charge` → EV max charge override
   - `switch.solarcharge_optimizer_inverter_write_kill_switch` → Safety kill switch

3. **Test manual overrides:**
   - Turn on "Grid Buy Mode" switch and verify inverter responds
   - Turn on "EV Force Max Charge" and verify charger current limit increases
   - Toggle kill switch and verify inverter stops responding to control requests
   - Check logs for "Inverter control written" messages

## Project Structure
```
custom_components/solarcharge/
├── __init__.py              # Integration setup and entry point
├── api.py                   # Cloud API client
├── config_flow.py           # Configuration and options flows (with validation)
├── const.py                 # Constants, keys, and window logic docs
├── coordinator.py           # Data coordinator and business logic (with error handling)
├── manifest.json            # Integration metadata
├── py.typed                 # Marker for type checking support
├── sensor.py                # Diagnostic sensors
├── services.yaml            # Service definitions (force_grid_buy, force_grid_sell, set_ev_override)
├── strings.py               # UI strings with error messages
├── switch.py                # Control switches
└── translations/
    └── en.json              # English translations (HACS compliant)

tests/
├── custom_components/solarcharge/
│   ├── test_api.py          # API client tests (10+ cases)
│   ├── test_config_flow.py  # Config flow validation tests (5+ cases)
│   └── test_coordinator.py  # Window logic (10+ cases) & buffer tests (5+ cases)
```

## Key Design Patterns

### Window Logic
- Hour windows use `[start_hour, stop_hour)` format (stop is exclusive)
- Midnight-wrapping windows supported (e.g., 22:00-06:00)
- `(0, 0)` or same start==stop means disabled/off
- Documented in [const.py](/custom_components/solarcharge/const.py:38-43)

### Error Handling
- Coordinator wraps `_async_update_data()` in try-except
- API failures logged and re-raised for coordinator's retry mechanism
- Kill switch prevents writes while keeping telemetry alive
- Implemented in [coordinator.py](/custom_components/solarcharge/coordinator.py:218-253)

### Configuration
- Options can override data at runtime
- At least one inverter control method must be configured
- Both `async_step_user()` and `async_step_init()` validate this requirement
- Entity selectors validate against existing HA entities
- Implemented in [config_flow.py](/custom_components/solarcharge/config_flow.py:107-173)

## Troubleshooting

### "Need inverter control" Error
Ensure you configure at least:
- **Option A**: Both Grid Buy and Grid Sell switches, OR
- **Option B**: Inverter Work Mode dropdown with mode names

This is enforced by validation in `config_flow.py` to prevent incomplete configurations.

### Inverter Not Responding
1. Check kill switch is OFF
2. Verify entity IDs are correct in options (at **Devices & Services → SolarCharge → Configure**)
3. Check entity states in Home Assistant dev tools (**Developer Tools → States**)
4. Review logs: **Settings → System → Logs** (search for "solarcharge")
5. Enable debug logging in configuration.yaml:
   ```yaml
   logger:
     logs:
       custom_components.solarcharge: debug
   ```

### Telemetry Not Uploading
1. Verify sensor entity IDs in config (Solar Production, House Load, Grid Export, Grid Import, Battery SoC)
2. Test sensors manually: **Developer Tools → States** → Find each power sensor → Verify numeric values
3. Check cloud connectivity and SolarCharge service status
4. Review logs for API errors
5. Verify Plant ID and Serial Number are correct

### Tests Failing Locally
1. Ensure Python 3.11+ is installed
2. Verify dependencies: `pip install -r requirements-dev.txt`
3. Check that test file paths are correct (relative to repo root)
4. Run with verbose output: `pytest -v` to see specific failures

### Type Checking Issues
1. Run mypy to identify type errors: `mypy custom_components/solarcharge/`
2. Add type hints where missing
3. For third-party libraries without stubs, add `# type: ignore` comments where needed

## CI/CD Pipeline

The project includes a GitHub Actions workflow (`.github/workflows/tests.yml`) that:
- Tests on Python 3.11, 3.12, 3.13
- Runs pytest with coverage
- Validates code formatting (Black)
- Lints with Ruff
- Type checks with MyPy
- Validates manifest.json
- Uploads coverage to Codecov

The pipeline runs automatically on push/PR and must pass before merging.

## Code Quality Standards

All code contributions should:
- ✅ Pass all 25+ test cases
- ✅ Format with Black (100 char line length)
- ✅ Pass Ruff linting
- ✅ Type check with MyPy
- ✅ Include docstrings on public methods
- ✅ Have error handling for all async operations
- ✅ Follow Home Assistant patterns and conventions
