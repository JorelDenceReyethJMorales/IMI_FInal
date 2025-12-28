# Demo Mode Implementation Summary

## ✅ Completed Features

### 1. Demo Mode Toggle in UI

- **Location**: Top-right header next to operator info
- **Button States**:
  - **ENABLED** (Demo Mode ON): Amber button labeled "Disable Demo Mode"
  - **DISABLED** (Demo Mode OFF): Blue button labeled "Enable Demo Mode"
- **Functionality**: Click to instantly toggle between modes

### 2. Automatic State Management

- Demo mode state is loaded on app startup via `/api/status` endpoint
- Toggle endpoint `/api/demo/toggle` handles switching
- Set endpoint `/api/demo/set` allows specific state control

### 3. Calibration Protection

When **Demo Mode is ENABLED**:

- ❌ Calibration tab shows RED WARNING banner
- ❌ "Semi-Automatic Mode" button is disabled (opacity: 50%, pointer-events: none)
- ❌ "Manual Command Mode" button is disabled (opacity: 50%, pointer-events: none)
- ❌ Calibration API endpoints return HTTP 400 error:
  ```json
  {
    "detail": "Calibration is disabled in Demo Mode. Please disable Demo Mode to run calibrations."
  }
  ```

When **Demo Mode is DISABLED**:

- ✅ Calibration tab is fully functional
- ✅ Both calibration modes are enabled
- ✅ All calibration endpoints work normally

### 4. Visual Indicators

- **Header Badge**: "DEMO MODE" badge appears when enabled
- **Toggle Button**: Changes color and label based on state
- **Warning Messages**:
  - Connection Panel info banner explains simulation
  - Calibration tab red warning when disabled

### 5. Clean State Transitions

- Switching modes automatically disconnects any connected instruments
- Prevents conflicts between demo simulations and real hardware
- Shows confirmation message with new state

## 📋 Files Modified

### Backend

1. **`app/config.py`**

   - Added `DEMO_MODE: bool = True` configuration

2. **`app/main.py`**

   - Added global `demo_mode_enabled` variable
   - Created `get_gpib_manager()` function for dynamic manager creation
   - Added `/api/demo/toggle` endpoint
   - Added `/api/demo/set` endpoint
   - Updated `/api/status` to return current demo mode state
   - Added demo mode checks to calibration endpoints

3. **`app/services/demo_gpib_manager.py`** (Created)
   - Complete mock GPIB manager for demo operations
   - Simulates instrument connections and responses
   - Generates realistic measurement data

### Frontend

1. **`src/App.jsx`**

   - Added `demoMode` state variable
   - Added `loadStatus()` function to fetch demo mode state
   - Added `handleToggleDemoMode()` function
   - Added demo mode toggle button in header
   - Added demo mode disabled state for calibration section
   - Imported `AlertCircle` icon from lucide-react

2. **`src/components/ConnectionPanel.jsx`**
   - Added `demoMode` prop
   - Added demo mode info banner with explanation
   - Updated component to display simulated instrument warning

## 🔄 How It Works

### Toggling Demo Mode

1. **User clicks toggle button** in header
2. **Frontend calls** `POST /api/demo/toggle`
3. **Backend**:
   - Toggles `demo_mode_enabled` flag
   - Recreates GPIB manager (Demo or Real)
   - Recreates calibration service
   - Returns new state
4. **Frontend**:
   - Updates `demoMode` state
   - Auto-disconnects instruments if needed
   - Shows confirmation message
5. **UI updates** with appropriate buttons/warnings

### Attempting Calibration in Demo Mode

1. **User clicks "Start Calibration"** (attempt)
2. **Frontend calls** `/api/calibration/semi-auto/start`
3. **Backend checks** `demo_mode_enabled`
4. **If true**: Returns 400 error
5. **Frontend catches error**: Shows alert to user
6. **User must** click "Disable Demo Mode" to proceed

## 🎯 User Experience Flow

### Exploring in Demo Mode

```
Start App
  ↓
[DEMO MODE ON] - Header badge shows "DEMO MODE"
  ↓
Connect simulated instruments ✓
  ↓
Send manual commands ✓
  ↓
Try to calibrate? → Blocked with red warning
  ↓
Click "Disable Demo Mode" → Confirm
```

### Using Real Hardware

```
Start App (Demo Mode ON)
  ↓
Click "Disable Demo Mode" button
  ↓
[DEMO MODE OFF] - Button turns blue
  ↓
Connect real GPIB instruments ✓
  ↓
Send real commands ✓
  ↓
Run calibration ✓
```

## 🔒 Safety Features

1. **Cannot accidentally calibrate** in demo mode
2. **Clear visual warnings** when in demo mode
3. **Automatic disconnection** when switching modes
4. **Protected API endpoints** - return 400 error for calibration in demo
5. **Disabled UI controls** - cannot interact with calibration when disabled

## 📝 Technical Details

### Backend Demo Mode Check

```python
if demo_mode_enabled:
    raise HTTPException(
        status_code=400,
        detail="Calibration is disabled in Demo Mode..."
    )
```

### Frontend Disabled State

```jsx
{
  demoMode && (
    <div className='p-4 bg-red-50 border-l-4 border-red-400'>
      <AlertCircle className='w-5 h-5 text-red-600' />
      <div>Calibration Disabled</div>
    </div>
  );
}

<div className='flex space-x-4 opacity-50 pointer-events-none'>
  {/* Disabled buttons */}
</div>;
```

## ✨ Benefits

✅ **Safe exploration**: Try everything without real hardware
✅ **Easy switching**: One-click toggle between modes
✅ **Protected**: Cannot accidentally run real calibrations in demo
✅ **Clear feedback**: Users always know what mode they're in
✅ **Clean transitions**: Automatic state cleanup when switching

## 🚀 Ready to Use

The application is now fully configured with:

- ✅ Demo mode enabled by default
- ✅ Functional toggle button
- ✅ Protected calibration endpoints
- ✅ Visual indicators throughout UI
- ✅ Smooth mode transitions

Users can now safely explore all features in demo mode and quickly switch to production mode when ready!
