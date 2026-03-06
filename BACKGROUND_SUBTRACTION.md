# Automatic Background Subtraction

## Overview

The automatic background subtraction feature allows you to subtract a background spectrum from the measured spectrum, which significantly improves peak and nuclide identification in the presence of background radiation.

## How it works

1. **Load background spectrum** - First load a background spectrum (e.g. a measurement in a room without a source)
2. **Interpolation** - The background spectrum is interpolated to the same energy channels as the main spectrum
3. **Subtraction** - The background is subtracted from the main spectrum
4. **Protection against negative values** - All negative values are replaced with zeros

## Usage

### 1. Loading background spectrum

In the right panel, find the **"Background Subtraction"** section:

1. Click **"Load background"**
2. Select a file with background spectrum (TXT, CSV or NPZ)
3. The application displays info about the loaded file

### 2. Enabling subtraction

After loading the background spectrum:

1. Check **"Subtract background"**
2. The plot automatically updates and shows the spectrum after subtraction
3. The original spectrum remains saved

### 3. Showing overlay

To compare the original and background spectrum:

1. Check **"Show background"**
2. The plot shows the background spectrum (orange dashed line)
3. This lets you visually verify the quality of the background measurement

### 4. Disabling subtraction

To return to the original spectrum:

1. Uncheck **"Subtract background"**
2. The application restores the original spectrum

### 5. Clearing background

To clear the loaded background:

1. Click **"Clear background"**
2. Confirm the choice
3. The background spectrum is cleared and the original is restored

## Usage example

### Scenario: Measuring Cs-137 source in a room with natural background

1. **Background measurement** (30 minutes without source)
   - Save as `background.csv`

2. **Measurement with source** (30 minutes with Cs-137)
   - Load in the application

3. **Apply subtraction**
   - Load `background.csv` as background
   - Enable "Subtract background"

4. **Result**
   - Cs-137 peak (661.7 keV) will be more prominent
   - Natural background (K-40, Bi-214, etc.) will be suppressed
   - Better nuclide identification

## Technical details

### Background interpolation

If the background spectrum has different energy channels than the main spectrum, the application automatically performs linear interpolation:

```python
background_interp = np.interp(
    energies_main,
    energies_background,
    counts_background
)
```

### Protection against negative values

After subtraction, all negative values are replaced with zeros:

```python
subtracted[subtracted < 0] = 0
```

This is important because:
- Physically, a negative particle count is impossible
- Logarithmic scale does not work with negative values
- It ensures algorithm stability

### Scale factor (future feature)

Currently the scale factor is fixed at 1.0, but in the future an option to scale the background may be added:

- `scale_factor < 1.0` - Weaker background (shorter measurement)
- `scale_factor = 1.0` - Same conditions
- `scale_factor > 1.0` - Stronger background (longer measurement)

## Supported formats

Background spectrum can be in these formats:

### TXT format
```
# Energy (keV)    Counts
0.0               145
3.0               132
6.0               158
...
```

### CSV format
```
Energy (keV),Counts
0.0,145
3.0,132
6.0,158
...
```

### NPZ format
NumPy archive with two arrays:
- `energies` - array of energies in keV
- `counts` - array of counts

## Best Practices

### 1. Measurement conditions

For best results:
- **Same measurement times** - Background and main measurement should have the same duration
- **Same geometry** - Detector in the same position
- **Same settings** - Same calibration, same voltage

### 2. Background measurement quality

Verifying quality:
1. Use "Show background" for overlay
2. Check that background has a similar shape to the main spectrum in the low-energy region
3. Background should not contain peaks that are not in the main spectrum

### 3. When to use subtraction

**Use when:**
- Measurement contains strong natural background
- You need to identify weak sources
- You need accurate activity quantification

**Do not use when:**
- Background is negligible compared to signal
- You do not have a quality background measurement
- Measurement conditions differ significantly

## Technical implementation

### Functions in `SpectrumAnalyzer`

```python
# Load background
load_background_from_file(filename)

# Apply subtraction
subtract_background(scale_factor=1.0)

# Restore original spectrum
restore_original_spectrum()

# Clear background
clear_background()
```

### Attributes

```python
self.background_data           # Background counts
self.background_energies       # Background energies
self.background_subtracted     # Flag: Is subtraction active?
self.original_spectrum_data    # Original data before subtraction
```

## Testing

To test functionality, run:

```bash
python test_background_subtraction.py
```

The test verifies:
- Loading background from file
- Applying subtraction
- Checking for negative values
- Restoring original spectrum
- Clearing background
- Scale factor functionality

## Troubleshooting

### Problem: "Failed to load background"

**Solution:**
- Verify file format (TXT, CSV, NPZ)
- Check that the file contains the correct columns
- Verify the file is not corrupted

### Problem: "Negative values after subtraction"

**Solution:**
- The application automatically replaces negative values with zeros
- If this occurs frequently, background may be stronger than signal
- Consider longer signal measurement or shorter background measurement

### Problem: Plot looks "empty" after subtraction

**Solution:**
- Background may be too strong relative to signal
- Use "Show background" for comparison
- Check that you loaded the correct background file
- Consider whether subtraction is appropriate for your measurement

## Future improvements

Planned features:

1. **Adjustable scale factor** - GUI element for setting scale factor
2. **Background estimation** - Automatic background estimation from data
3. **Time normalization** - Automatic scaling by measurement time
4. **Multi-background support** - Comparison of multiple background measurements
5. **Background library** - Library of standard background spectra

## References

- IAEA TECDOC-363: "Practical Aspects of Operating a Neutron Activation Analysis Laboratory"
- Knoll, G.F.: "Radiation Detection and Measurement"
- Gilmore, G.: "Practical Gamma-ray Spectrometry"

## Author

Implemented as part of RadiaCode Gamma Spectrometer Analyzer v1.2
