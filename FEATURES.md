# Application feature list

## Implemented features

### Spectrum loading
- [x] Loading from RadiaCode 103 device (USB/Bluetooth)
- [x] Loading from files (TXT, CSV, NPZ)
- [x] Demo spectrum for testing
- [x] Automatic energy calibration from RadiaCode

### Spectrum analysis
- [x] Advanced peak detection (Savitzky-Golay filter)
- [x] Simple peak detection (scipy.signal.find_peaks)
- [x] Adjustable detection sensitivity (0-100%)
- [x] Peak width estimation (FWHM)
- [x] Peak area calculation
- [x] Filtering of nearby peaks

### Radionuclide identification
- [x] Database of 26 radionuclides
- [x] Automatic identification based on energies
- [x] Adjustable tolerance (+-10 keV)
- [x] Confidence calculation for identification
- [x] Top 3 matches for each peak

### Visualization
- [x] Interactive plot with matplotlib
- [x] Logarithmic/linear Y-axis scale
- [x] Peak marking (red dots and lines)
- [x] Automatic nuclide labeling
- [x] Zoom, pan, reset view (toolbar)
- [x] Plot export (PNG, PDF, SVG)

### Manual operations
- [x] Adding custom markers
- [x] Nuclide search in database
- [x] Display of characteristic energies
- [x] Toggle peak display
- [x] Toggle label display

### Statistics and reports
- [x] Total counts
- [x] Maximum, mean
- [x] Energy range
- [x] Channel count
- [x] Text nuclide report
- [x] Export report to TXT

### Saving
- [x] Save spectrum (TXT, CSV, NPZ)
- [x] Save plot (PNG, PDF, SVG)
- [x] Save text report

### User interface
- [x] PyQt6 GUI
- [x] Menu bar with functions
- [x] Toolbar for plot
- [x] Control panel
- [x] Status bar
- [x] Keyboard shortcuts
- [x] About dialog

## Possible improvements (future)

### Advanced analysis
- [ ] Automatic background subtraction
- [ ] ROI (Region of Interest) analysis
- [ ] Multi-spectrum comparison
- [ ] Deconvolution of overlapping peaks
- [ ] Radionuclide activity calculation
- [ ] Efficiency calibration

### Calibration
- [ ] Manual energy calibration
- [ ] Multi-point calibration
- [ ] Non-linear calibration
- [ ] Save calibration coefficients
- [ ] Import/export calibration

### Database
- [ ] Extended database (100+ nuclides)
- [ ] Import/export custom nuclides
- [ ] Online database (IAEA)
- [ ] Edit existing nuclides
- [ ] Nuclide categorization

### File formats
- [ ] Import SPC format
- [ ] Import CHN format
- [ ] Import N42 format
- [ ] Export to Genie 2000
- [ ] Export to ROOT

### Visualization
- [ ] 3D visualization (energy-time-intensity)
- [ ] Animation of time evolution
- [ ] Activity color maps
- [ ] Interactive region marking
- [ ] Custom color schemes

### Reporting
- [ ] PDF report with plots
- [ ] HTML report
- [ ] Report templates
- [ ] Automatic report generator
- [ ] Excel export

### Real-time analysis
- [ ] Continuous loading from RadiaCode
- [ ] Live spectrum display
- [ ] Automatic analysis update
- [ ] Alarm function (threshold values)
- [ ] Time series recording

### Batch processing
- [ ] Analyze multiple files at once
- [ ] Automatic report generation
- [ ] Batch results comparison
- [ ] Statistical analysis of measurement series

### Advanced features
- [ ] Machine learning for identification
- [ ] Bayesian analysis
- [ ] Monte Carlo simulations
- [ ] Uncertainty analysis
- [ ] Quality control checks

### GUI improvements
- [ ] Dark mode
- [ ] Customizable layout
- [ ] Multi-tab interface
- [ ] Drag & drop files
- [ ] Operation history (undo/redo)
- [ ] Settings save

### Integration
- [ ] GPS data for mapping
- [ ] GIS export
- [ ] Cloud synchronization
- [ ] Database backend
- [ ] API for external tools

### Documentation
- [ ] Video tutorials
- [ ] Interactive help
- [ ] Use-case examples
- [ ] Best practices guide
- [ ] Troubleshooting guide

## Implementation statistics

- **Implemented**: 45+ features
- **Planned**: 60+ features
- **Total code**: ~1500 lines
- **Test code**: ~250 lines
- **Documentation**: ~1000 lines

## Improvement priority

### High priority
1. Automatic background subtraction
2. ROI analysis
3. Activity calculation
4. Import SPC/CHN formats
5. PDF reporting

### Medium priority
1. Manual calibration
2. Real-time monitoring
3. Extended database
4. Dark mode
5. Multi-tab interface

### Low priority
1. 3D visualization
2. Machine learning
3. Monte Carlo simulations
4. Cloud synchronization
5. API

## Notes

The application is functional and ready for basic use in gamma spectrometry. Advanced features can be added as needed by users.
