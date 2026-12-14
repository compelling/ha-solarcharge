"""Constants for the SolarCharge integration."""

DOMAIN = "solarcharge"
DEFAULT_BASE_URL = "https://compellingsoftware.com"
BRANDING = "sc"

# Configuration keys
CONF_PLANT_ID = "plant_id"
CONF_SERIAL_NUM = "serial_num"
CONF_CHARGER_ID = "charger_id"
CONF_KILL_SWITCH = "kill_switch"

# Inverter Telemetry Sensor Entity IDs (Inputs read from HA)
CONF_SOLAR_SENSOR = "solar_sensor"
CONF_LOAD_SENSOR = "load_sensor"
CONF_EXPORT_SENSOR = "export_sensor"
CONF_IMPORT_SENSOR = "import_sensor"
CONF_BATTERY_SOC_SENSOR = "battery_soc_sensor"

# Inverter Control Entity IDs - Option A: Separate On/Off Switches
CONF_BUY_SWITCH = "buy_switch"
CONF_SELL_SWITCH = "sell_switch"

# Inverter Control Entity IDs - Option B: Single Work-Mode Select Dropdown
CONF_WORK_MODE_SELECT = "work_mode_select"
CONF_MODE_BUY = "mode_buy"
CONF_MODE_SELL = "mode_sell"
CONF_MODE_DEFAULT = "mode_default"

# EV Charger Control Entity IDs (Optional outputs written by HA)
CONF_CHARGER_SWITCH = "charger_switch"
CONF_CHARGER_AMPS_NUMBER = "charger_amps_number"

# Intervals
SAMPLE_INTERVAL_SECONDS = 5
SYNC_INTERVAL_SECONDS = 300  # 5 minutes
DEFAULT_MAX_AMPS = 16

# Window Logic Notes:
# - Hour windows use [start_hour, stop_hour) format (stop hour is exclusive)
# - Windows spanning midnight are supported (e.g., buy_from=22, buy_to=6 means 22:00-05:59)
# - (0, 0) means disabled/off (no window active)
# - (14, 14) is treated as disabled (zero-width window)
# - Hour ranges are checked every 5 minutes; edge-case behavior depends on exact sync time

