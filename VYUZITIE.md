# Application Usage Examples

## Application controls

### Main window

```
+---------------------------------------------------------------------+
| RadiaCode Gamma Spectrometer Analyzer                               |
+---------------------------------------------------------------------+
| File  Device  View  Help                                            |
+----------------------------------+----------------------------------+
|                                  | Data Loading                    |
|   [Spectrum plot]                |  [Load from RadiaCode]          |
|                                  |  [Load from file]               |
|   Y                              |  [Demo spectrum]                |
|   |                              |                                  |
|   |    /\                        | Spectrum Analysis               |
|   |   /  \     /\                |  Method: [Advanced  v]          |
|   |  /    \   /  \               |  Sensitivity: [||||||||  ] 50%  |
|   +------------------------  X   |  [Analyze spectrum]             |
|      Energy (keV)                |                                  |
|                                  | Plot display                    |
|                                  |  Y-axis scale: [Logarithmic v]  |
|                                  |  Zoom: mouse wheel              |
|                                  |                                  |
|                                  | Statistics                      |
|                                  |  Total counts: 425000           |
|                                  |  Maximum: 5045                  |
|                                  |  ...                            |
+----------------------------------+----------------------------------+
```

### Analysis results dialog

After analysis the following is shown:

```
+---------------------------------------------------------------------+
| Radionuclide analysis results                                       |
+---------------------------------------------------------------------+
| Analysis summary                                                    |
| Peaks found: 5 | Identified radionuclides: 4                       |
+---------------------------------------------------------------------+
| Found radionuclides                                                 |
+----------+--------------------+------------+-------------+---------+
|Radionuclide| Name             | Confidence | Found       | Details |
|           |                    |            | energies    |         |
+----------+--------------------+------------+-------------+---------+
| Co-60    | Cobalt-60          | 100%       | 1173.2 keV, | ...     |
|          |                    |            | 1332.5 keV  |         |
+----------+--------------------+------------+-------------+---------+
| Cs-137   | Cesium-137         | 100%       | 661.7 keV   | ...     |
+----------+--------------------+------------+-------------+---------+
| K-40     | Potassium-40       | 100%       | 1460.8 keV  | ...     |
+----------+--------------------+------------+-------------+---------+
| Na-22    | Sodium-22          | 50%        | 511.0 keV   | ...     |
+----------+--------------------+------------+-------------+---------+
|                                                                     |
| Not found radionuclides (common in background)                     |
+----------+--------------------------------+------------------------+
|Radionuclide| Name                       | Expected energies      |
+----------+--------------------------------+------------------------+
| Bi-214   | Bismuth-214 (radon series)   | 609.3, 1120.3, 1764.5 |
+----------+--------------------------------+------------------------+
| Pb-214   | Lead-214 (radon series)      | 295.2, 351.9 keV      |
+----------+--------------------------------+------------------------+
|                                                                     |
| These radionuclides are common in natural background.              |
|                                                                     |
|                      [Copy]  [Close]                               |
+---------------------------------------------------------------------+
```

## Usage examples

### Example 1: Background analysis in a room

**Procedure:**
1. Start the application: `./run.sh`
2. Click **"Demo spectrum"** (or load measured spectrum)
3. Set:
   - Method: Advanced
   - Sensitivity: 50%
4. Click **"Analyze spectrum"**

**Expected results:**
- K-40 (1460.8 keV) - from concrete, bricks
- Bi-214 (609.3, 1120.3, 1764.5 keV) - radon series
- Pb-214 (295.2, 351.9 keV) - radon series
- Tl-208 (2614.5 keV) - thorium series

**Results dialog shows:**
- Found nuclides with confidence
- Not found common nuclides (if not present)

### Example 2: Zoom on a specific peak

**Procedure:**
1. Load spectrum
2. Analyze
3. Position cursor over an interesting peak (e.g. 661.7 keV)
4. Scroll up with mouse wheel
5. Plot zooms in centered on the peak

**Options:**
- **Zoom in**: Scroll up (more detail)
- **Zoom out**: Scroll down (wider view)
- **Pan**: Toolbar or middle mouse button
- **Reset**: "Home" button in toolbar

### Example 3: Switching scale

**Logarithmic scale** (default):
```
Y (counts)
10000 +     **
 1000 +   **  **  **
  100 + **        **
   10 +              *-
    1 +--------------------
      0  500 1000 1500 keV
```
- See both small and large peaks
- Better for wide range of values

**Linear scale**:
```
Y (counts)
5000 +     **
4000 +     ||
3000 +     ||
2000 +   **||**  **
1000 + **  ||    **
   0 +--------------------
     0  500 1000 1500 keV
```
- Better to see differences between similar peaks
- Small peaks may be invisible

**Switching:**
1. Combo box "Y-axis scale" -> Select "Linear" or "Logarithmic"
2. Or Menu -> View -> Logarithmic scale

### Example 4: Exporting results

**Plot export:**
1. Menu -> File -> Export plot
2. Select format:
   - PNG - for presentations, web
   - PDF - for documents, print
   - SVG - vector, editable

**Report export:**
1. Menu -> File -> Export report
2. A text file is created with:
   - Analysis summary
   - List of found nuclides
   - Details of each peak

**Copy to clipboard:**
1. In the results dialog
2. Click **"Copy to clipboard"**
3. Paste into document (Ctrl+V)

### Example 5: Identifying unknown source

**Scenario:** Found an old device with an unknown radioactive source.

**Procedure:**
1. Place RadiaCode near the source
2. Measure for 5-10 minutes
3. Load spectrum into the application
4. Analyze with sensitivity 60-70%

**Interpreting results:**

**If you find:**
- **Cs-137 (661.7 keV)** -> Calibration source, old medical device
- **Co-60 (1173.2, 1332.5 keV)** -> Calibration source, industrial device
- **Am-241 (59.5 keV)** -> Ionization smoke detector
- **Ra-226 + daughter products** -> Old luminous clock dial

**Results dialog shows:**
- Confidence for each identification
- Confidence > 80% -> high reliability
- Confidence 50-80% -> medium reliability
- Confidence < 50% -> low reliability, verification needed

### Example 6: Radon detection in a building

**Procedure:**
1. Place RadiaCode in a basement
2. Measure for 2-4 hours
3. Load spectrum
4. Analyze with sensitivity 50-60%

**Look for:**
- **Pb-214**: 295.2 keV, 351.9 keV
- **Bi-214**: 609.3 keV, 1120.3 keV, 1764.5 keV

**If found:**
- Radon presence confirmed
- High confidence -> high concentration
- Low confidence -> low concentration

**If not found:**
- Shown in results dialog under "Not found"
- Radon is not present or concentration is very low

## Tips and tricks

### Display optimization

1. **For weak sources:**
   - Increase sensitivity to 70-80%
   - Use logarithmic scale
   - Zoom into region of interest

2. **For strong sources:**
   - Lower sensitivity to 30-40%
   - Try linear scale
   - Look for Compton continuum

3. **For detailed analysis:**
   - Zoom onto specific peak with mouse wheel
   - Switch to linear scale
   - Check peak width (FWHM)

### Confidence interpretation

- **100%**: All expected peaks found
- **50-99%**: Some peaks found
- **< 50%**: Only one peak found, may be ambiguous

### Troubleshooting

**Problem:** Too many peaks
- **Solution:** Lower sensitivity

**Problem:** Too few peaks
- **Solution:** Increase sensitivity

**Problem:** Cannot see small peaks
- **Solution:** Use logarithmic scale + zoom

**Problem:** Peaks overlap
- **Solution:** Zoom + linear scale

## Keyboard shortcuts

- **Ctrl+O**: Open file
- **Ctrl+S**: Save spectrum
- **Ctrl+Q**: Quit
- **Mouse wheel**: Zoom in/out
- **Middle mouse button + drag**: Pan

## Color coding in results dialog

- **Green**: Confidence > 80% (high reliability)
- **Yellow**: Confidence 50-80% (medium reliability)
- **Orange**: Confidence < 50% (low reliability)
- **Red**: Not found nuclides (common in background)
