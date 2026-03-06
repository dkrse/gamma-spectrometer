# RadiaCode Gamma Spectrometer Analyzer

Application for gamma spectrum analysis from RadiaCode 103 detector with automatic radionuclide identification.

## Author

**krse**

## License

MIT License

Copyright (c) 2025 krse

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Features

- **Spectrum loading** from multiple sources:
  - Directly from RadiaCode 103 device via USB/Bluetooth
  - From files (TXT, CSV, NPZ)
  - Demo spectrum for testing

- **Automatic analysis**:
  - Peak detection (2 algorithms)
  - Automatic radionuclide identification
  - Adjustable detection sensitivity

- **Visualization**:
  - Interactive spectrum plot with matplotlib
  - Logarithmic/linear scale
  - Peak and identified nuclide markers
  - Zoom, pan and other tools

- **Manual operations**:
  - Adding custom markers
  - Nuclide search in database
  - Display of characteristic energies

- **Export**:
  - Save spectrum to files
  - Export plots (PNG, PDF, SVG)
  - Export text reports

## Installation

### Requirements

- Python 3.8 or newer
- RadiaCode 103 device (optional)

### Install dependencies

```bash
pip install -r requirements.txt
```

### Dependencies

- **PyQt6** - GUI framework
- **numpy** - numerical computations
- **matplotlib** - visualization
- **scipy** - signal processing, peak detection
- **radiacode** - communication with RadiaCode device (optional)

## Running

```bash
python main.py
```

or

```bash
chmod +x main.py
./main.py
```

## Usage

### 1. Loading a spectrum

**From RadiaCode device:**
1. Connect RadiaCode 103 via USB or Bluetooth
2. Click `Device` -> `Connect RadiaCode`
3. Click `Load Spectrum`

**From file:**
1. Click `File` -> `Open file...`
2. Select a spectrum file (TXT, CSV or NPZ)

**Demo spectrum:**
1. Click `Help` -> `Load demo spectrum`
2. The demo spectrum contains Cs-137, Co-60, K-40 and an annihilation peak

### 2. Spectrum analysis

1. Select peak detection method:
   - **Advanced** - uses Savitzky-Golay filter and adaptive threshold
   - **Simple** - basic detection using scipy

2. Set detection sensitivity (0-100%)
   - Lower sensitivity = fewer peaks, only prominent ones
   - Higher sensitivity = more peaks, including less prominent ones

3. Click **Analyze Spectrum**

4. Results are displayed:
   - Peaks marked in the plot (red dots and lines)
   - Identified nuclides in the text area
   - Spectrum statistics

### 3. Manual marking

**Add marker:**
1. Click `Add marker`
2. Enter energy in keV
3. Optionally enter a label

**Search nuclide:**
1. Click `Search nuclide`
2. Select nuclide from the list
3. A list of characteristic energies is shown

### 4. Display

- **Logarithmic scale**: `View` -> `Logarithmic Scale`
- **Show peaks**: `View` -> `Show Peaks`
- **Show labels**: `View` -> `Show Labels`

### 5. Export

**Export plot:**
1. `File` -> `Export plot...`
2. Select format (PNG, PDF, SVG)

**Export report:**
1. `File` -> `Export report...`
2. Save text report with results

## Project structure

```
gamma-spectrum/
├── main.py                      # Main entry point
├── requirements.txt             # Dependencies
├── README.md                    # Documentation
├── core/                        # Core logic
│   ├── __init__.py
│   ├── spectrum_analyzer.py     # Main analyzer
│   ├── peak_finder.py           # Peak detection
│   └── radionuclide_db.py       # Nuclide database
└── gui/                         # User interface
    ├── __init__.py
    ├── main_window.py           # Main window
    └── spectrum_widget.py       # Spectrum plot widget
```

## Radionuclide database

The application contains a database of the most common radionuclides:

**Natural sources:**
- K-40 (potassium)
- Bi-214, Pb-214 (radon series)
- Ac-228, Pb-212, Bi-212, Tl-208 (thorium series)
- Ra-226, Th-232, U-238, U-235 (decay series)

**Artificial sources:**
- Cs-137 (cesium)
- Co-60 (cobalt)
- Na-22 (sodium)
- Am-241 (americium)
- Ba-133 (barium)
- Co-57 (cobalt)
- Eu-152 (europium)
- Mn-54 (manganese)
- Zn-65 (zinc)

## Peak detection algorithms

### Advanced method
- Smoothing with Savitzky-Golay filter
- Adaptive background estimation
- Second derivative for detection
- Peak width estimation (FWHM)
- Peak area estimation
- Filtering of nearby peaks

### Simple method
- Gaussian smoothing
- Detection using scipy.signal.find_peaks
- Prominence-based threshold
- Minimum distance between peaks

## Nuclide identification

1. For each detected peak, nuclides are searched in the database
2. Energy matching tolerance: ±10 keV (default)
3. Confidence evaluated based on number of matching peaks
4. Top 3 closest matches displayed for each peak

## File formats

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

## Keyboard shortcuts

- `Ctrl+O` - Open file
- `Ctrl+S` - Save spectrum
- `Ctrl+Q` - Quit application

## Troubleshooting

### RadiaCode device not found
- Check USB connection
- Check Bluetooth connection (Linux only)
- Try restarting the device
- Verify that the `radiacode` library is installed: `pip install radiacode`

### Errors in peak detection
- Lower the detection sensitivity
- Use the simple method
- Check that the spectrum contains sufficient data

### Plot not displaying correctly
- Try switching between log/linear scale
- Use reset view in the plot toolbar
- Check that the spectrum was loaded correctly

## Usage examples

### Basic background analysis
1. Load a spectrum (e.g. from RadiaCode after 1 hour of measurement)
2. Analyze with advanced method, sensitivity 50%
3. Expected nuclides: K-40, Bi-214, Pb-214, Tl-208

### Cs-137 source analysis
1. Load spectrum with Cs-137 source
2. Analyze with higher sensitivity (70-80%)
3. Main peak: 661.7 keV
4. Possible Compton continuum

### Energy calibration
1. Use known sources (Cs-137, Co-60)
2. Identify peaks
3. Compare measured energies with database
4. Adjust calibration in RadiaCode device

## Future improvements

Possible future enhancements:
- Import/export to SPC, CHN formats
- Advanced calibration tools
- Activity calculation
- Custom nuclide database
- Multi-spectrum comparison
- Automatic background subtraction
- ROI (Region of Interest) analysis
- PDF report export with plots

## Contact and support

For questions and issues regarding RadiaCode device:
- https://www.radiacode.com/
- https://github.com/cdump/radiacode

For the radiacode Python library:
- https://github.com/cdump/radiacode
