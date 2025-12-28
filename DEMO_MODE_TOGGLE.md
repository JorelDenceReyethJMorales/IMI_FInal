# Demo Mode Toggle Feature

## Overview

The demo mode now has a **toggle button** in the header that allows you to easily switch between demo mode and real hardware mode.

## Features Added

### 1. **Toggle Button in Header**

- Located in the top-right corner of the application
- Shows "Disable Demo Mode" when demo mode is ON (amber button)
- Shows "Enable Demo Mode" when demo mode is OFF (blue button)
- Click to toggle instantly

### 2. **Automatic Instrument Disconnection**

- When toggling demo mode, any connected instruments are automatically disconnected
- This ensures clean state transitions between modes

### 3. **Calibration Disabled in Demo Mode**

- When demo mode is ON, the Calibration tab is disabled
- A clear red warning message explains why calibration is disabled
- The calibration buttons are non-interactive (opacity reduced, pointer-events disabled)
- Both "Semi-Automatic Mode" and "Manual Command Mode" are disabled

### 4. **Demo Mode Indicators**

- Header shows "DEMO MODE" badge when enabled
- Info banners in Connection Panel explain demo behavior
- Disabled state message in Calibration tab when demo mode is active

## Backend Changes

### New Endpoints

**Toggle Demo Mode:**

```
POST /api/demo/toggle
```

Toggles demo mode on/off and returns the new state.

**Set Demo Mode:**

```
POST /api/demo/set?enabled=true
```

Sets demo mode to a specific state (true or false).

**Get Status:**

```
GET /api/status
```

Returns current application status including demo mode state.

### Behavior

- Demo mode state is maintained during runtime
- When toggled, the GPIB manager is recreated appropriately
- Calibration endpoints (`/api/calibration/semi-auto/start`, `/api/calibration/single-point`) return `400 Bad Request` with error message when demo mode is enabled

## Frontend Changes

### Header Button

- Interactive toggle button that changes color based on state
- Triggers automatic disconnect when toggling
- Shows user-friendly confirmation message

### Calibration Tab Disabled State

- Red warning banner with clear explanation
- Buttons are visually disabled (reduced opacity)
- Cannot interact with calibration controls

### Demo Mode Status

- Always shows demo status in header
- Updates in real-time when toggled
- Affects all related UI elements

## Usage

### To Enable Demo Mode (with real hardware connected)

1. Click **"Enable Demo Mode"** button in header (blue button)
2. Any connected instruments will disconnect
3. Confirmation message shows "Demo mode is now ENABLED"
4. Calibration tab becomes disabled with warning banner

### To Disable Demo Mode (use real hardware)

1. Click **"Disable Demo Mode"** button in header (amber button)
2. Any simulated instruments will disconnect
3. Confirmation message shows "Demo mode is now DISABLED"
4. Calibration tab becomes enabled (if instruments are connected)

### To Run Calibration

1. Ensure demo mode is **DISABLED** (blue button visible)
2. Connect real instruments via Calibration tab
3. Configure test parameters
4. Click "Start Calibration" or send manual commands

## API Behavior

### In Demo Mode (enabled)

- ✅ Instrument connection/disconnection works
- ✅ Manual commands work (for UI testing)
- ✅ Command logging works
- ❌ Calibration requests return 400 error
- ❌ Cannot run calibration tests

### In Production Mode (disabled)

- ✅ Real GPIB hardware required
- ✅ All features enabled
- ✅ Calibration tests work
- ✅ Manual commands work with real instruments

## Error Messages

When trying to calibrate in demo mode:

**Status Code:** 400 Bad Request

```json
{
  "detail": "Calibration is disabled in Demo Mode. Please disable Demo Mode to run calibrations."
}
```

## Technical Implementation

### Backend (app/main.py)

- Global `demo_mode_enabled` variable tracks current state
- `get_gpib_manager()` function creates appropriate manager (Demo or Real)
- `/api/demo/toggle` and `/api/demo/set` endpoints manage state
- Calibration endpoints check `demo_mode_enabled` before execution

### Frontend (src/App.jsx)

- `demoMode` state tracks current mode
- `handleToggleDemoMode()` function handles toggle action
- Calibration section has conditional rendering based on `demoMode`
- Red warning banner shown when demo mode is active

## Summary

The demo mode toggle feature provides:

- **Easy switching** between demo and production modes
- **Clear visual indicators** of current mode
- **Protected calibration** - cannot run calibration in demo mode
- **Clean state transitions** - automatic disconnect when switching modes
- **User-friendly messages** - explains why features are disabled

Users can now safely explore the application in demo mode and quickly switch to production mode when ready to use real instruments.
