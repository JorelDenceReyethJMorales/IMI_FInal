# Demo Mode Reset - Calibration Now Enabled

## Overview

The demo mode has been **reset and restructured** to allow full calibration testing with simulated instruments. Previously, demo mode blocked calibration access. Now calibration works seamlessly in demo mode.

## What Changed

### ✅ Calibration Now Works in Demo Mode

**Before:** Calibration tab was disabled in demo mode
**After:** Calibration is fully functional with simulated measurements

### UI Updates

1. **Calibration Tab** - Now fully enabled in demo mode
2. **Warning Banner** - Changed from blocking red to informational amber
   - Text: "Demo Mode: Simulated Calibration"
   - Explains that measurements are simulated for testing
3. **Buttons** - All calibration buttons now functional
   - Semi-Automatic Mode button - ENABLED
   - Manual Command Mode button - ENABLED

### Backend Changes

- No blocking checks in calibration endpoints
- Demo mode uses `DemoGPIBManager` for simulated measurements
- Calibration service works identically in both modes

## How to Use Demo Mode for Calibration

### 1. Start the Application

```bash
# Backend (auto-uses demo mode)
cd backend
python run.py

# Frontend (in another terminal)
cd frontend
npm run dev
```

### 2. Connection Phase

- Go to **Connection** tab
- Select simulated instruments
- Click "Connect" (simulated connection succeeds)

### 3. Run Calibration

- Go to **Calibration** tab
- Note the amber "Demo Mode: Simulated Calibration" banner
- Choose **Semi-Automatic Mode** or **Manual Command Mode**
- **Semi-Auto**: Click "Start Calibration" to run complete test
- **Manual**: Send individual SCPI commands to calibrator/DUT

### 4. View Results

- Results tab shows all test points
- Simulated measurements with realistic values
- Pass/Fail status based on uncertainty calculations
- Export as JSON for further analysis

## Demo Mode Features

| Feature                 | Status | Notes                                  |
| ----------------------- | ------ | -------------------------------------- |
| Instrument Connection   | ✅     | Simulated successful connection        |
| Manual SCPI Commands    | ✅     | Realistic responses to any command     |
| Semi-Auto Calibration   | ✅     | Full test sequence with simulated data |
| Measurement Data        | ✅     | Generated with realistic noise         |
| Uncertainty Calculation | ✅     | ISO/IEC 17025 compliant                |
| Report Generation       | ✅     | Full calibration reports saved         |
| Command Logging         | ✅     | All commands logged and visible        |
| Data Export             | ✅     | Export results as JSON                 |

## Configuration

### Enable Demo Mode (Default)

In `backend/app/config.py`:

```python
DEMO_MODE: bool = True  # Demo mode enabled
```

### Disable Demo Mode (Real Hardware)

In `backend/app/config.py`:

```python
DEMO_MODE: bool = False  # Requires real GPIB hardware
```

Or toggle at runtime using the **"Disable Demo Mode"** button in the header.

## Workflow Example

```
1. Start with DEMO MODE = True
2. Connect to simulated Fluke 5522A and Keysight 34461A
3. Run semi-automatic calibration test
4. View results with simulated measurements
5. Export calibration report as JSON
6. Toggle to real hardware mode when ready for production
```

## Demo Mode Behavior

### Simulated Responses

- IDN queries return realistic instrument info
- All SCPI commands get valid responses
- Measurements include realistic variations
- Communication delays are simulated

### Simulated Measurements

- Generated with realistic noise patterns
- Vary by measurement range
- Include systematic and random components
- Passed through standard deviation calculations

### Realistic Calibration Results

- Uncertainty calculations use actual formulas
- Pass/Fail based on ISO/IEC 17025 criteria
- Reports identical to real calibration data
- All statistics calculated identically

## Integration with Real Hardware

When switching to real hardware (`DEMO_MODE = False`):

1. **Same API** - No code changes needed
2. **Same UI** - Interface works identically
3. **Same Calibration** - Same algorithms and report format
4. **Seamless Transition** - Toggle mode without restarting

## Files Modified

### Frontend

- `src/App.jsx` - Removed calibration blocking, updated UI message

### No Backend Changes Needed

- Backend already supports calibration in demo mode
- DemoGPIBManager handles all simulated operations
- CalibrationService works with any GPIB manager

## Testing Workflow

### Quick Test (2-3 minutes)

1. Run app with demo mode enabled
2. Connect to simulated instruments
3. Send a few manual commands in Manual Mode
4. Verify responses appear in Command Monitor

### Full Calibration Test (5-10 minutes)

1. Run app with demo mode enabled
2. Connect to simulated instruments
3. Go to Semi-Automatic Mode
4. Configure test range (e.g., 0-10V with 5 points)
5. Click "Start Calibration"
6. View results and export JSON

### Validation Test

1. Run same test multiple times
2. Compare reports - should be similar but not identical (simulated variation)
3. Check uncertainty calculations
4. Verify pass/fail logic

## Next Steps

- **For Development**: Use demo mode for rapid testing
- **For Testing**: Use demo mode to validate workflows
- **For Production**: Disable demo mode and connect real hardware
- **For CI/CD**: Demo mode allows headless testing
