# RadiaCode Gamma Spectrometer Analyzer - User Guide

## Quick Start

### 1. Installation

```bash
# Create virtual environment and install dependencies
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
```

**OR** simply run:

```bash
./run.sh
```

The `run.sh` script automatically creates the virtual environment and installs dependencies.

### 2. Running the application

```bash
./venv/bin/python main.py
```

or

```bash
./run.sh
```

### 3. Testing functionality

Before running the GUI for the first time, you can test the functionality:

```bash
./venv/bin/python test_analyzer.py
```

## Basic usage

### Step 1: Loading a spectrum

You have three options:

**A) Demo spectrum** (easiest for testing):
1. Click the **"Demo spectrum"** button
2. The application creates a test spectrum with Cs-137, Co-60, K-40

**B) Load from file**:
1. Click **"Load from file"**
2. Select a file (TXT, CSV or NPZ)

**C) From RadiaCode device**:
1. Connect RadiaCode 103 via USB or Bluetooth
2. Click **"Load from RadiaCode"**

### Step 2: Spectrum analysis

1. Select method:
   - **Advanced** (recommended) - better detection
   - **Simple** - faster, basic

2. Set sensitivity:
   - **Lower (0-30%)** - only prominent peaks
   - **Medium (40-60%)** - recommended
   - **Higher (70-100%)** - detects smaller peaks too

3. Click **"Analyze spectrum"**

### Step 3: Results

The application displays:
- **Spectrum plot** with marked peaks (red lines)
- **Energy labels** and identified nuclides
- **Results dialog**:
  - Summary table of found radionuclides
  - Nuclide names (e.g. "Cesium-137 (Cs-137)")
  - Confidence for each nuclide
  - List of common nuclides not found
  - Button to copy results
- **Text report** with details in the right panel
- **Statistics** of the spectrum

## Application features

### Plot display

- **Mouse wheel zoom**:
  - Scroll up = zoom in
  - Scroll down = zoom out
  - Zoom is centered on cursor position
- **Pan**: Use toolbar or hold middle mouse button and drag
- **Scale switching**:
  - "Y-axis scale" combo box in the right panel
  - Or Menu -> View -> Logarithmic scale
  - Logarithmic scale (default) - better for wide value range
  - Linear scale - better for small differences
- **Hide peaks**: Menu -> View -> Show peaks (uncheck)

### Manual marking

1. Click **"Add marker"**
2. Enter energy (e.g. 661.7 for Cs-137)
3. Optionally add a label (e.g. "Cs-137 test")

### Nuclide search

1. Click **"Search nuclide"**
2. Select nuclide from the list
3. A list of its characteristic energies is shown

### Export

**Export plot**:
- Menu -> File -> Export plot
- Saves as PNG, PDF or SVG

**Export report**:
- Menu -> File -> Export report
- Saves text file with results

**Save spectrum**:
- Menu -> File -> Save spectrum
- Saves spectrum for later analysis

## File formats

### TXT format (two columns separated by space/tab)
```
# Energy (keV)    Counts
0.0               145
3.0               132
6.0               158
```

### CSV format
```
Energy (keV),Counts
0.0,145
3.0,132
6.0,158
```

### NPZ format
NumPy archive with `energies` and `counts` arrays.

## Radionuclide database

The application recognizes the most common radionuclides:

**Natural**:
- K-40 (1460.8 keV) - potassium in concrete, soil
- Bi-214, Pb-214 (radon series)
- Tl-208 (2614.5 keV) - thorium series
- Ra-226, Th-232, U-238, U-235

**Artificial sources**:
- Cs-137 (661.7 keV) - cesium
- Co-60 (1173.2, 1332.5 keV) - cobalt
- Am-241 (59.5 keV) - americium
- Ba-133, Eu-152, Mn-54, Zn-65

## Tips and tricks

### Optimal sensitivity
- For background: 40-50%
- For strong sources: 50-70%
- For weak sources: 60-80%

### Radon detection
Look for peaks:
- **Pb-214**: 295.2 keV, 351.9 keV
- **Bi-214**: 609.3 keV, 1120.3 keV, 1764.5 keV

### Calibration
1. Use a known source (e.g. Cs-137)
2. Verify the peak is at the correct energy (661.7 keV)
3. If not, adjust calibration in the RadiaCode device

## Troubleshooting

### "ModuleNotFoundError: No module named 'numpy'"
```bash
# Install dependencies
./venv/bin/pip install -r requirements.txt
```

### "RadiaCode device not found"
- Check USB connection
- Try restarting the device
- Linux: verify Bluetooth connection
- Check that `radiacode` is installed:
  ```bash
  ./venv/bin/pip install radiacode
  ```

### "No peaks found"
- Lower the sensitivity
- Try simple method
- Check that the spectrum contains data

### Plot not displaying
- Try reset view (the "Home" button in the toolbar)
- Switch log/linear scale
- Restart the application

## Keyboard shortcuts

- **Ctrl+O** - Open file
- **Ctrl+S** - Save spectrum
- **Ctrl+Q** - Quit application

## Usage examples

### 1. Background analysis in a room
```
1. Leave RadiaCode measuring for 1-2 hours
2. Load spectrum into the application
3. Analyze with sensitivity 50%
4. Expected nuclides: K-40, Bi-214, Pb-214, Tl-208
```

### 2. Calibration test with Cs-137 source
```
1. Measure spectrum with Cs-137 source
2. Load into the application
3. Analyze - look for peak around 661.7 keV
4. Verify the energy is correct
```

### 3. Radon detection
```
1. Measure spectrum at a location suspected of radon
2. Analyze with higher sensitivity (60-70%)
3. Look for Pb-214 (295, 352 keV) and Bi-214 (609, 1120, 1765 keV)
```

## Important notes

WARNING: **Calibration**: The application uses calibration from the RadiaCode device or assumes 3 keV/channel

WARNING: **Accuracy**: Nuclide identification is indicative, tolerance +-10 keV

WARNING: **Background**: For better results, subtract background

WARNING: **Measurement time**: Longer measurement time = better statistics = better peak detection

## Project structure

```
gamma-spectrum/
├── main.py                  # Main program
├── run.sh                   # Launch script
├── test_analyzer.py         # Test script
├── requirements.txt         # Dependencies
├── README.md               # Documentation (EN)
├── USER_GUIDE.md           # This guide
├── core/                   # Core logic
│   ├── spectrum_analyzer.py    # Analyzer
│   ├── peak_finder.py          # Peak detection
│   └── radionuclide_db.py      # Nuclide database
└── gui/                    # GUI
    ├── main_window.py          # Main window
    └── spectrum_widget.py      # Plot widget
```

## Algorithms

### Advanced peak detection method
1. Savitzky-Golay smoothing
2. Adaptive background estimation
3. Second derivative for detection
4. FWHM estimation (full width at half maximum)
5. Peak area calculation

### Nuclide identification
1. Comparison of energies with database (+-10 keV)
2. Confidence calculation based on number of matching peaks
3. Sorted by match quality

## Future development

Planned features:
- [ ] Automatic background subtraction
- [ ] Energy calibration in application
- [ ] Activity calculation
- [ ] ROI analysis
- [ ] Spectrum comparison
- [ ] PDF export

## Useful links

- RadiaCode: https://www.radiacode.com/
- Python library: https://github.com/cdump/radiacode
- Gamma spectroscopy: https://en.wikipedia.org/wiki/Gamma_spectroscopy
