# CSV Export Format

## Overview

The RadiaCode Analyzer application allows exporting gamma spectra to CSV format with metadata for further processing in programs such as Excel, Python, MATLAB, or other data analysis tools.

## CSV file format

### With metadata (default)

```csv
# RadiaCode Gamma Spectrum Export
# Total Counts: 423884
# Channels: 1024
# Energy Range: 0.0 - 3069.0 keV
# Background Subtracted: No
#
Channel,Energy_keV,Counts
0,0.00,60
1,3.00,61
2,6.00,59
3,9.00,51
...
```

### Without metadata

```csv
Channel,Energy_keV,Counts
0,0.00,60
1,3.00,61
2,6.00,59
3,9.00,51
...
```

## File structure

### Metadata section (optional)

Lines starting with `#` contain metadata:

- **RadiaCode Gamma Spectrum Export** - Format identifier
- **Total Counts** - Total number of detected particles
- **Channels** - Number of energy channels (typically 1024)
- **Energy Range** - Energy range in keV (min - max)
- **Background Subtracted** - Whether background was subtracted (Yes/No)

### Data section

#### Columns:

1. **Channel** (Integer) - Channel number (0 to N-1)
2. **Energy_keV** (Float) - Energy in kiloelectronvolts, 2 decimal places
3. **Counts** (Integer) - Number of detected particles in the given channel

#### Format:
- Separator: comma (`,`)
- Decimal separator: period (`.`)
- Energy: 2 decimal places (e.g. `661.70`)
- Counts: integer without decimal places

## Usage in application

### Saving spectrum

1. Load spectrum (from RadiaCode, file or demo)
2. Menu -> **File** -> **Save spectrum...**
3. Select format: **CSV files (*.csv)**
4. Enter filename and save

### Programmatic usage

```python
from core.spectrum_analyzer import SpectrumAnalyzer

analyzer = SpectrumAnalyzer()
analyzer.create_demo_spectrum()

# Export with metadata
analyzer.save_spectrum_to_file('spectrum.csv', include_metadata=True)

# Export without metadata
analyzer.save_spectrum_to_file('spectrum_simple.csv', include_metadata=False)
```

## Loading in other programs

### Microsoft Excel

1. Open Excel
2. **Data** -> **From Text/CSV**
3. Select file
4. Excel automatically recognizes commas as separators
5. Lines with `#` will be ignored or can be removed

### Python (pandas)

```python
import pandas as pd

# Load CSV
df = pd.read_csv('spectrum.csv', comment='#')

# Display
print(df.head())

# Select data
channels = df['Channel']
energies = df['Energy_keV']
counts = df['Counts']

# Plot
import matplotlib.pyplot as plt
plt.plot(energies, counts)
plt.yscale('log')
plt.xlabel('Energy (keV)')
plt.ylabel('Counts')
plt.show()
```

### Python (numpy)

```python
import numpy as np

# Load (skip lines with #)
data = np.loadtxt('spectrum.csv', delimiter=',', skiprows=7)

channels = data[:, 0]
energies = data[:, 1]
counts = data[:, 2]
```

### MATLAB

```matlab
% Load CSV
data = readtable('spectrum.csv', 'CommentStyle', '#');

% Select data
channels = data.Channel;
energies = data.Energy_keV;
counts = data.Counts;

% Plot
figure;
semilogy(energies, counts);
xlabel('Energy (keV)');
ylabel('Counts');
title('Gamma Spectrum');
grid on;
```

### R

```r
# Load CSV
data <- read.csv('spectrum.csv', comment.char='#')

# Display
head(data)

# Plot
plot(data$Energy_keV, data$Counts, type='l', log='y',
     xlab='Energy (keV)', ylab='Counts',
     main='Gamma Spectrum')
```

## Comparison with other formats

### CSV vs TXT

| Property | CSV | TXT |
|----------|-----|-----|
| Separator | Comma | Tab |
| Compatibility | Excel, all tools | Text editors |
| File size | Smaller | Similar |
| Readability | Good | Very good |

### CSV vs NPZ

| Property | CSV | NPZ |
|----------|-----|-----|
| Format | Text | Binary |
| File size | Larger (~3x) | Smaller |
| Load speed | Slower | Faster |
| Portability | All platforms | Python/NumPy only |
| Readability | Yes (text editor) | No (binary) |
| Excel compatibility | Yes | No |

## Best Practices

### 1. File naming

Recommended conventions:

```
spectrum_cs137_300s_20251026.csv          # Source, time, date
background_lab_1800s_20251026.csv         # Type, location, time, date
spectrum_outdoor_600s_subtracted.csv      # Context, time, processing
```

### 2. Data organization

```
project/
├── raw/
│   ├── spectrum_001.csv
│   ├── spectrum_002.csv
│   └── background_001.csv
├── processed/
│   ├── spectrum_001_subtracted.csv
│   └── spectrum_002_subtracted.csv
└── analysis/
    └── results.txt
```

### 3. Metadata

Always export with metadata for:
- Archiving
- Long-term storage
- Sharing with others
- Publications

Export without metadata for:
- Import into older programs
- Minimum file size
- Automated processing

## Usage examples

### Example 1: Cs-137 measurement export

```python
from core.spectrum_analyzer import SpectrumAnalyzer

analyzer = SpectrumAnalyzer()

# Load from RadiaCode
from radiacode import RadiaCode
device = RadiaCode()
analyzer.load_spectrum_from_device(device)

# Export
analyzer.save_spectrum_to_file('cs137_measurement_20251026.csv')
```

### Example 2: Batch export of multiple spectra

```python
import os
from core.spectrum_analyzer import SpectrumAnalyzer

input_dir = 'data/raw/'
output_dir = 'data/csv/'

for filename in os.listdir(input_dir):
    if filename.endswith('.npz'):
        analyzer = SpectrumAnalyzer()
        analyzer.load_spectrum_from_file(os.path.join(input_dir, filename))

        output_name = filename.replace('.npz', '.csv')
        analyzer.save_spectrum_to_file(
            os.path.join(output_dir, output_name),
            include_metadata=True
        )
        print(f'Exported: {output_name}')
```

### Example 3: Export with background subtraction

```python
from core.spectrum_analyzer import SpectrumAnalyzer

analyzer = SpectrumAnalyzer()

# Load main spectrum
analyzer.load_spectrum_from_file('measurement.npz')

# Load background
analyzer.load_background_from_file('background.npz')

# Apply subtraction
analyzer.subtract_background()

# Export (metadata will show "Background Subtracted: Yes")
analyzer.save_spectrum_to_file('measurement_subtracted.csv')
```

## Technical specifications

### Precision

- **Energy**: 2 decimal places (0.01 keV precision)
- **Counts**: Integers (no rounding)
- **Channel**: Integer index (0-based)

### Limits

- **Maximum channels**: Unlimited (typically 1024 or 4096)
- **Maximum energy**: Unlimited (depends on calibration)
- **Maximum count**: 2^63-1 (int64)

### Encoding

- **Character encoding**: UTF-8
- **Line endings**: Unix (`\n`) or Windows (`\r\n`) - automatically per platform
- **Decimal separator**: Period (`.`)

## Troubleshooting

### Problem: Excel does not recognize decimal numbers

**Solution:**
- Check regional settings in Excel
- In some countries the decimal separator is a comma
- Use **Data -> Text to Columns** and set period as decimal separator

### Problem: Lines with # appear as data

**Solution:**
- When importing, specify `#` as comment character
- In pandas: `pd.read_csv(..., comment='#')`
- In numpy: `np.loadtxt(..., comments='#')`

### Problem: Counts are too small/large

**Solution:**
- Check that you loaded the correct file
- Verify background was not subtracted (check metadata)
- Check measurement time

## Additional formats

The application also supports these output formats:

- **TXT** - Tab-separated values (similar to CSV but with tabs)
- **NPZ** - NumPy compressed archive (binary, fastest)

For import into other gamma spectrometry programs consider:
- Genie 2000: Uses CHN format (not supported)
- Gamma Vision: Uses SPC format (not supported)

For these cases use CSV as a universal intermediate format.

## References

- CSV Standard: RFC 4180
- pandas documentation: https://pandas.pydata.org/
- NumPy documentation: https://numpy.org/

## Updates

- **v1.2.0** - Added background subtraction metadata
- **v1.0.0** - First CSV export version
