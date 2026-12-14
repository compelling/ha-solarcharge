{
    "config": {
        "step": {
            "user": {
                "title": "Connect SolarCharge",
                "description": "Enter your SolarCharge credentials and select the Home Assistant entities to monitor and control.",
                "data": {
                    "plant_id": "Plant ID",
                    "serial_num": "Serial Number",
                    "charger_id": "EV Charger ID (optional)",
                    "solar_sensor": "Solar Production Power Sensor",
                    "load_sensor": "House Load Power Sensor",
                    "export_sensor": "Grid Export Power Sensor",
                    "import_sensor": "Grid Import Power Sensor",
                    "battery_soc_sensor": "Battery State of Charge (%) Sensor",
                    "buy_switch": "Grid Buy / Force Charge Switch (optional)",
                    "sell_switch": "Grid Sell / Force Discharge Switch (optional)",
                    "work_mode_select": "Inverter Work Mode Dropdown (optional)",
                    "mode_buy": "Work Mode Option for Grid Buy",
                    "mode_sell": "Work Mode Option for Grid Sell",
                    "mode_default": "Work Mode Option for Default / Idle",
                    "charger_switch": "EV Charger Enable Switch (optional)",
                    "charger_amps_number": "EV Charger Current Limit (Amps)",
                    "kill_switch": "Inverter Write Kill Switch",
                },
            }
        },
        "abort": {"already_configured": "This SolarCharge plant is already configured."},
        "error": {
            "need_inverter_control": "Configure at least one of: Buy/Sell Switches or Work Mode Select entity."
        },
    },
    "options": {
        "step": {
            "init": {
                "title": "SolarCharge Entity Mapping",
                "data": {
                    "charger_id": "EV Charger ID (optional)",
                    "solar_sensor": "Solar Production Power Sensor",
                    "load_sensor": "House Load Power Sensor",
                    "export_sensor": "Grid Export Power Sensor",
                    "import_sensor": "Grid Import Power Sensor",
                    "battery_soc_sensor": "Battery State of Charge (%) Sensor",
                    "buy_switch": "Grid Buy / Force Charge Switch (optional)",
                    "sell_switch": "Grid Sell / Force Discharge Switch (optional)",
                    "work_mode_select": "Inverter Work Mode Dropdown (optional)",
                    "mode_buy": "Work Mode Option for Grid Buy",
                    "mode_sell": "Work Mode Option for Grid Sell",
                    "mode_default": "Work Mode Option for Default / Idle",
                    "charger_switch": "EV Charger Enable Switch (optional)",
                    "charger_amps_number": "EV Charger Current Limit (Amps)",
                    "kill_switch": "Inverter Write Kill Switch",
                },
            }
        },
        "error": {
            "need_inverter_control": "Configure at least one of: Buy/Sell Switches or Work Mode Select entity."
        },
    },
}
