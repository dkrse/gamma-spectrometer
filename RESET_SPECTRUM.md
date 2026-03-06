# Reset Spectrum in RadiaCode Device

## Overview

The spectrum reset feature allows you to erase all accumulated data in the RadiaCode device and start a new measurement from scratch. This is useful when:

- Starting a new measurement
- Measuring background before a main measurement
- Calibration measurements
- Comparing different samples

## Usage

### Method 1: Via menu

1. Connect to RadiaCode device (Device -> Connect RadiaCode)
2. Click menu **Device** -> **Reset spectrum in device**
3. Confirm the action in the dialog
4. The device clears the spectrum and starts a new measurement

### Method 2: Via button in panel

1. In the left panel in the "Data Loading" section, find the button **Reset spectrum in device**
2. Click the button
3. Confirm the action in the dialog
4. The device clears the spectrum and starts a new measurement

## What happens during reset?

1. **Clearing accumulated data**: All measured data in the device is erased
2. **Reset measurement time**: Measurement time is reset to 0
3. **Reset statistics**: CPM, uSv/h and other statistics are reset
4. **New measurement**: The device immediately starts a new measurement

## Important notes

WARNING: **This action is irreversible!**
- Erased data cannot be restored
- Save the spectrum before reset if you need to keep it

WARNING: **Reset only affects the device**
- Data already loaded in the application remains unchanged
- Reset does not affect saved files

## Typical usage

### Scenario 1: Background measurement before sample measurement

```
1. Connect RadiaCode
2. Reset spectrum (Device -> Reset spectrum)
3. Wait 30-60 minutes for background data accumulation
4. Load spectrum (Device -> Load spectrum)
5. Save as "background.csv"
6. Reset spectrum
7. Place sample
8. Wait 30-60 minutes
9. Load spectrum
10. Apply background subtraction
```

### Scenario 2: Comparison of multiple samples

```
For each sample:
1. Reset spectrum
2. Place sample
3. Measure for required time (e.g. 10 minutes)
4. Load and save spectrum
5. Repeat for next sample
```

### Scenario 3: Energy calibration

```
1. Reset spectrum
2. Place calibration source (e.g. Cs-137)
3. Measure for 5-10 minutes
4. Load spectrum
5. Identify 661.7 keV peak
6. Adjust calibration if needed
7. Repeat with other sources (Co-60, Am-241)
```

## Technical details

### Function in code

```python
def reset_device_spectrum(self):
    """Resets the spectrum in the RadiaCode device."""
    if self.device is None:
        # Error - not connected
        return

    # Confirmation from user
    reply = QMessageBox.question(...)

    if reply == Yes:
        # Reset spectrum
        self.device.spectrum_reset()
```

### RadiaCode API

The function uses the `spectrum_reset()` method from the RadiaCode library:

```python
from radiacode import RadiaCode

device = RadiaCode()
device.spectrum_reset()  # Resets spectrum in device
```

## Confirmation dialogs

### Confirmation dialog

```
Are you sure you want to reset the spectrum in the RadiaCode device?

This will erase all accumulated data and start a new measurement.

[Yes] [No]
```

### Successful reset

```
Success

The spectrum in the RadiaCode device has been successfully reset.

The device has started a new measurement from scratch.

[OK]
```

### Error

```
Error

Failed to reset spectrum:
[error message]

Try:
- Disconnect and reconnect USB
- Restart the device

[OK]
```

## Best Practices

### 1. Save before reset

Always save the spectrum before reset if needed:

```
File -> Save spectrum... -> [name].csv
```

### 2. Measurement planning

- Background: 30-60 minutes
- Weak sources: 30+ minutes
- Strong sources: 5-10 minutes
- Calibration: 5-10 minutes

### 3. Documentation

Keep records of:
- Date and time of measurement
- Sample / background type
- Measurement duration
- Distance from detector
- Notes

### 4. File organization

```
measurements/
├── 2025-10-26/
│   ├── background_30min.csv
│   ├── cs137_source_10min.csv
│   ├── co60_source_10min.csv
│   └── notes.txt
├── 2025-10-27/
│   └── ...
```

## Troubleshooting

### Problem: Reset not working

**Symptoms:**
- Error message when attempting reset
- Device not responding

**Solution:**
1. Check USB connection
2. Disconnect and reconnect device
3. Restart the application
4. Restart the RadiaCode device
5. Try a different USB port

### Problem: Data not reset

**Symptoms:**
- Old data still visible after reset
- Measurement time is not 0

**Solution:**
1. Check that reset actually completed (confirmation messages)
2. Load spectrum again (Device -> Load spectrum)
3. Wait 1-2 seconds and try again

### Problem: Loss of important data

**Prevention:**
- Always save important measurements before reset
- Use automatic backup
- Keep a laboratory notebook

## Keyboard Shortcuts

Currently no keyboard shortcuts are defined for spectrum reset for safety reasons (to prevent accidental reset).

## FAQ

**Q: Can I restore the spectrum after reset?**
A: No, reset is irreversible. Always save data before reset.

**Q: Does reset affect device calibration?**
A: No, calibration is preserved. Only measured data is reset.

**Q: How long does reset take?**
A: Reset is immediate (< 1 second).

**Q: Can I reset spectrum during online mode?**
A: Yes, but it is recommended to stop online mode before reset.

**Q: What happens to real-time data (CPM, uSv/h)?**
A: These values are also reset to zero and start counting again.

## Safety

### Data loss protection

The application provides two levels of protection:

1. **Confirmation dialogs**: User must confirm reset
2. **Warnings**: Clear warnings about irreversibility

### Recommendations

- Never reset without a backup
- Use consistent file naming
- Keep a laboratory notebook

## Related features

- **Load spectrum from RadiaCode**: Loads current spectrum without reset
- **Online mode**: Continuous spectrum display
- **Clear background**: Clears background spectrum (application only)

## Updates

- **v1.2.0**: Added spectrum reset feature in device
- Button in panel for quick access
- Menu item for reset
- Confirmation dialogs

## References

- RadiaCode documentation: https://www.radiacode.com/
- RadiaCode Python library: https://github.com/cdump/radiacode
