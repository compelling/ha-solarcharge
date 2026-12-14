# Quick Start for Users

## Installation in Home Assistant

### Via HACS (Recommended)
1. Open **HACS** in Home Assistant
2. Click the three dots (menu) → **Custom repositories**
3. Add URL: `https://github.com/compelling/ha-solarcharge`
4. Select category: **Integration**
5. Click **Install**
6. Restart Home Assistant

### Manual Installation
```bash
# SSH into your Home Assistant device
ssh user@192.168.x.y

# Navigate to custom components
cd ~/.homeassistant/custom_components

# Clone the repository
git clone https://github.com/compelling/ha-solarcharge solarcharge

# Restart Home Assistant
ha core restart
```

## Configuration

### Step 1: Create the Integration
1. Go to **Settings → Devices & Services**
2. Click **+ Create Integration**
3. Search for **SolarCharge** and click it
4. Enter your credentials:
   - **Plant ID**: From SolarCharge app
   - **Serial Number**: From SolarCharge app
   - **EV Charger ID** (optional): If using EV charging automation

### Step 2: Map Your Entities (Part 1 - Telemetry)
Select the Home Assistant entities for readings:
- **Solar Production Power Sensor**: e.g., `sensor.growatt_home_pv_power`
- **House Load Power Sensor**: e.g., `sensor.growatt_home_load_power`
- **Grid Export Power Sensor**: e.g., `sensor.growatt_home_exported_power`
- **Grid Import Power Sensor**: e.g., `sensor.growatt_home_imported_power`
- **Battery State of Charge (%)**: e.g., `sensor.growatt_home_battery_soc`

### Step 3: Map Your Entities (Part 2 - Inverter Control)
Choose **ONE** of these options:

#### Option A: Separate Buy/Sell Switches
- **Grid Buy Switch**: Switch to enable AC charging
  - e.g., `switch.growatt_home_charge_from_grid`
- **Grid Sell Switch**: Switch to enable discharge
  - e.g., `switch.growatt_home_discharge_to_grid`

#### Option B: Inverter Work Mode Dropdown
- **Inverter Work Mode Dropdown**: Select entity for inverter mode
  - e.g., `select.growatt_home_work_mode`
- **Work Mode for Grid Buy**: Mode name when buying (e.g., "Battery First")
- **Work Mode for Grid Sell**: Mode name when selling (e.g., "Grid First")
- **Work Mode for Default**: Mode name when idle (e.g., "Load First")

### Step 4: EV Charger (Optional)
If you have an EV charger:
- **Charger Enable Switch**: e.g., `switch.wallbox_charger_enabled`
- **Charger Current Limit (Amps)**: e.g., `number.wallbox_charger_max_amps`

### Step 5: Safety Toggle (Optional)
- **Inverter Write Kill Switch**: Enable to block ALL inverter control writes
  - Useful for testing before going live

## Testing the Integration

### Verify Entities Created
Check that these entities exist:

**Sensors** (read-only diagnostics):
- `sensor.solarcharge_optimizer_grid_buy_window` → Shows active buy window
- `sensor.solarcharge_optimizer_grid_sell_window` → Shows active sell window
- `sensor.solarcharge_optimizer_ev_target_power` → Shows target EV power in Watts

**Switches** (manual control):
- `switch.solarcharge_optimizer_grid_buy_mode` → Manual buy override
- `switch.solarcharge_optimizer_grid_sell_mode` → Manual sell override
- `switch.solarcharge_optimizer_ev_force_max_charge` → EV max charge override
- `switch.solarcharge_optimizer_inverter_write_kill_switch` → Safety kill switch

### Test Configuration Flow
1. ✅ Configuration requires at least one inverter control method
   - Try saving with no switches/select → Should show error
2. ✅ Configuration accepts buy/sell switches
   - Add both and save → Should work
3. ✅ Configuration accepts work mode select
   - Use select dropdown instead → Should work

### Test Manual Overrides
1. Enable kill switch: `switch.solarcharge_optimizer_inverter_write_kill_switch` → ON
2. Try toggling: `switch.solarcharge_optimizer_grid_buy_mode`
   - Check logs: should see warning "kill switch active"
   - Inverter should NOT respond
3. Disable kill switch
4. Toggle buy mode → Inverter should respond
5. Check logs for "Inverter control written"

### Test EV Charger
1. If configured, toggle: `switch.solarcharge_optimizer_ev_force_max_charge`
2. Check that `number.solarcharge_optimizer_charger_amps` changes to max amps
3. Disable toggle → Should return to scheduled amps

### Monitor Telemetry
1. Watch the sensor values update:
   - `sensor.solarcharge_optimizer_grid_buy_window`
   - `sensor.solarcharge_optimizer_grid_sell_window`
   - `sensor.solarcharge_optimizer_ev_target_power`
2. Check Home Assistant logs for telemetry uploads
3. Verify data appears in SolarCharge app

## Troubleshooting

### "Need inverter control" Error
- Make sure to configure at least one:
  - **Option A**: Both buy AND sell switches
  - **Option B**: Inverter work mode select + mode names

### No Entities Appear
- Restart Home Assistant after installation
- Check **Settings → System → Logs** for errors
- Verify integration shows in **Devices & Services**

### Inverter Not Responding
1. Check kill switch is OFF
2. Verify entity IDs are correct in **Settings → Devices & Services → SolarCharge → Configure**
3. Test entity manually:
   - Open **Developer Tools → States**
   - Find your switch/select entity
   - Toggle it manually to verify it works
4. Check integration logs

### No Telemetry Appearing
1. Verify sensor entity IDs in configuration
2. Test sensors manually:
   - **Developer Tools → States**
   - Find each power sensor
   - Verify they have numeric values and units
3. Check internet connectivity
4. Review logs for API errors

## Support

**Documentation**: See [DEVELOPMENT.md](/DEVELOPMENT.md) for detailed setup and testing procedures

**Logs**: View real-time logs at **Settings → System → Logs**

**Debugging**: Enable debug logging:
```yaml
# In configuration.yaml
logger:
  logs:
    custom_components.solarcharge: debug
```

---

**Next Steps**:
1. Test configuration flow
2. Test manual overrides
3. Monitor telemetry uploads
4. Configure automation rules (optional)
5. Enable scheduling in SolarCharge app
