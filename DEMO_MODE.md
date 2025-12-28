# Demo Mode Documentation

## Overview

The GPIB Calibration System now includes a **Demo Mode** that allows you to test and explore all functionality without requiring physical GPIB hardware connections.

## Features

### Demo Mode Enabled (Default)

When Demo Mode is enabled (default), the application:

- ✅ Simulates GPIB instrument connections
- ✅ Generates realistic instrument responses (IDN queries, measurements, etc.)
- ✅ Allows full testing of calibration workflows (manual and semi-automatic)
- ✅ Simulates measurement data with realistic noise/variation
- ✅ Records all commands and responses in logs
- ✅ Generates full calibration reports

### What Works in Demo Mode

- **Instrument Connection**: Connect to simulated calibrators and DUTs
- **Manual Mode**: Send individual SCPI commands and see simulated responses
- **Semi-Auto Mode**: Run complete calibration test sequences
- **Command Logging**: Monitor all commands and responses
- **Report Generation**: Create and save calibration reports
- **Data Export**: Export simulation results as JSON

### What is Simulated

| Feature                  | Simulation                            |
| ------------------------ | ------------------------------------- |
| GPIB Hardware            | ✓ No hardware needed                  |
| Instrument IDN Responses | ✓ Realistic manufacturer/model/serial |
| Measurements             | ✓ Simulated with realistic noise      |
| Communication Delays     | ✓ Realistic latency added             |
| Command Responses        | ✓ Valid SCPI-style responses          |
| Test Results             | ✓ Realistic calibration data          |
| Reports                  | ✓ Full reports with all data          |

## Configuration

### Enable/Disable Demo Mode

Demo mode is controlled by the `DEMO_MODE` environment variable in `backend/app/config.py`:

```python
# Demo Mode (set to True for demo, False for real hardware)
DEMO_MODE: bool = True
```

#### Option 1: Change in config.py (Simple)

```python
# Set to True for demo mode (no hardware needed)
DEMO_MODE: bool = True

# Set to False to require real GPIB hardware
DEMO_MODE: bool = False
```

#### Option 2: Environment Variable

```bash
# Before running the backend
export DEMO_MODE=False  # Linux/Mac
set DEMO_MODE=False     # Windows
```

#### Option 3: .env File

Create a `.env` file in the `backend/` directory:

```
DEMO_MODE=True
```

## Usage

### Starting with Demo Mode

```bash
# Backend automatically uses demo mode by default
python run.py

# Frontend starts normally
npm run dev
```

### Demo Mode UI Indicators

- **Header Badge**: A yellow "DEMO MODE" badge appears in the top-left when demo mode is active
- **Connection Panel**: A blue information banner explains that instruments are simulated
- **Simulated Responses**: All GPIB commands show realistic responses

### Testing Workflow

1. **Connection Phase**

   - Select simulated calibrator and DUT models
   - Click "Connect" (no GPIB address validation needed)
   - Instruments connect instantly with simulated IDN responses

2. **Manual Command Testing**

   - Send individual SCPI commands
   - Receive realistic simulated responses
   - Monitor all commands in the command log

3. **Calibration Testing**

   - Configure test parameters (voltage range, frequencies, etc.)
   - Run semi-automatic calibration
   - Generate full calibration reports
   - Export reports as JSON

4. **Data Verification**
   - View generated reports
   - Check measurement data and uncertainties
   - Verify calculations and compliance

## Simulated Instruments

The demo mode includes realistic simulations for:

### Calibrators

- Fluke 5522A
- Fluke 8845A

### Digital Multimeters (DMM)

- Keysight 34461A
- Keysight 34411A

### Power Supplies (PSU)

- Keysight E3631A
- Agilent N6705B

## Switching to Real Hardware

To use real GPIB instruments:

1. **Disable Demo Mode**

   ```python
   # In backend/app/config.py
   DEMO_MODE: bool = False
   ```

2. **Ensure PyVISA is Configured**

   - GPIB hardware drivers must be installed
   - Valid GPIB addresses must be used

3. **Restart the Backend**
   ```bash
   python run.py
   ```

## Demo Mode Behavior

### Connection Behavior

- All connections succeed instantly
- No GPIB address validation
- Simulated serial numbers and firmware versions

### Response Behavior

- Voltage queries return values with realistic variation (±0.0001V)
- Frequency queries return values with realistic variation (±0.1Hz)
- All responses have simulated communication delays (50-200ms)

### Measurement Behavior

- Realistic measurement uncertainty calculations
- Simulated environmental factors
- Valid coverage factors and confidence levels

## Advanced Testing

### Custom Test Scenarios

In Demo Mode, you can test:

- High voltage calibration (100V+ ranges)
- Low current measurements (nanoamp ranges)
- Frequency response over wide ranges (1Hz - 100kHz)
- Temperature compensation algorithms
- Uncertainty budget calculations

### Load Testing

Demo Mode is ideal for:

- Testing UI responsiveness with many calibration points
- Stress-testing report generation
- Validating data export functionality
- Performance profiling without hardware limitations

## Troubleshooting

### Demo Mode Not Active

**Check**: Header should show "DEMO MODE" badge

**Solution**: Verify `DEMO_MODE=True` in `backend/app/config.py`

### Simulated Responses Seem Wrong

**Check**: Responses follow SCPI standard format

**Realistic Behavior**:

- Voltage values: 0.000000E+00 format (6 decimal places)
- Frequency values: 1000.00 format (2 decimal places)
- OK/1 responses for non-query commands

### Can't Switch to Real Hardware

**Ensure**:

1. `DEMO_MODE=False` in config.py
2. GPIB drivers installed and configured
3. Valid GPIB addresses (e.g., GPIB0::1::INSTR)
4. Hardware is powered and connected
5. Backend logs show hardware initialization

## Performance Notes

Demo Mode performance:

- **Connection Time**: < 500ms per instrument
- **Command Response**: 100-300ms (realistic delays)
- **Calibration Test (10 points)**: 2-3 seconds
- **Report Generation**: < 100ms

These delays simulate realistic hardware behavior and network latency.

## Files Modified for Demo Mode

- `backend/app/config.py` - Added `DEMO_MODE` setting
- `backend/app/main.py` - Added demo mode initialization
- `backend/app/services/demo_gpib_manager.py` - New demo manager class
- `frontend/src/App.jsx` - Added demo status tracking and display
- `frontend/src/components/ConnectionPanel.jsx` - Added demo mode banner

## Summary

Demo Mode allows full exploration and testing of the GPIB Calibration System without any physical hardware. It's perfect for:

- Training and learning
- UI/UX validation
- Calibration workflow testing
- Report generation testing
- Performance evaluation

Simply run the application with `DEMO_MODE=True` and start testing!
