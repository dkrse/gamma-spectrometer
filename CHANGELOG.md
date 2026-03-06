# Changelog

All significant changes to the project will be documented in this file.

## [1.2.0] - 2025-10-26

### Added
- **Automatic background subtraction**
  - Load background spectrum from file (TXT, CSV, NPZ)
  - Automatic interpolation of background to energy channels of the main spectrum
  - Checkbox to enable/disable background subtraction
  - Checkbox to show background overlay in the plot
  - Protection against negative values after subtraction
  - Option to restore the original spectrum
  - Button to clear the loaded background
  - Info panel with name of the loaded background file

- **Improved CSV export**
  - Spectrum export with metadata (Total Counts, Channels, Energy Range)
  - Background subtraction info in metadata
  - Three columns: Channel, Energy_keV, Counts
  - Option to export with/without metadata
  - Format compatible with Excel, Python, MATLAB, R
  - Precision: 2 decimal places for energy, integers for counts

- **Reset spectrum in RadiaCode device**
  - Menu item "Device -> Reset spectrum in device"
  - Button "Reset spectrum in device" in control panel
  - Confirmation dialogs for safety
  - Clears accumulated data in device and starts new measurement
  - Useful for background measurement and sample comparison

- **New functions in SpectrumAnalyzer**
  - `load_background_from_file()` - loads background from file
  - `subtract_background()` - subtracts background from spectrum
  - `restore_original_spectrum()` - restores the original spectrum
  - `clear_background()` - clears loaded background

- **New functions in SpectrumWidget**
  - `plot_background_overlay()` - shows background as overlay in the plot

- **Documentation**
  - New file BACKGROUND_SUBTRACTION.md with complete feature description
  - New file CSV_EXPORT_FORMAT.md with detailed CSV format description
  - New file RESET_SPECTRUM.md with instructions for spectrum reset
  - Test script test_background_subtraction.py
  - Test script test_csv_export.py
  - Test script test_save_load_cycle.py
  - Best practices for using subtraction and export
  - Usage examples in Python, Excel, MATLAB, R

### Improved
- Better peak identification in presence of background
- Option to visually compare spectrum and background
- UI panel for background subtraction
- CSV export now contains Channel, Energy_keV and Counts
- Improved metadata in exported files
- Fixed loading of CSV and TXT files (correct parsing of 3 columns)
- Fixed loading of background files (same logic as main spectrum)
- Removed display of x,y coordinates (on request)
- **Statistics and results moved to modal window** - UI space freed up
- **Application window is now resizable** - can be maximized and resized
- Minimum window size set to 1000x600px

### Testing
- Added unit tests for background subtraction
- Test of background interpolation
- Test of scale factor functionality
- Test of original spectrum restoration
- Added unit tests for CSV/TXT/NPZ export
- Test of export with/without metadata
- Test of export after background subtraction

## [1.1.0] - 2025-10-25

### Added
- **Analysis results dialog**
  - Summary table of found radionuclides
  - Display of full nuclide names (e.g. "Cesium-137", "Lead-214 (radon series)")
  - Color coding by confidence (green > 80%, yellow > 50%, orange < 50%)
  - List of common background nuclides not found
  - Informational note about not found nuclides
  - Button to copy results to clipboard

- **Mouse wheel zoom**
  - Scroll up = zoom in
  - Scroll down = zoom out
  - Zoom centered on cursor position
  - Works correctly for both logarithmic and linear scale

- **Toggle between linear and logarithmic scale**
  - New "Y-axis scale" combo box in control panel
  - Synchronized with menu action
  - Info tooltip about zoom function

### Improved
- User interface is more organized
- Analysis results are better visualized
- Plot interaction is more intuitive

### Documentation
- Updated USER_GUIDE.md
- Added test_new_features.py
- Added CHANGELOG.md

## [1.0.0] - 2025-10-25

### Added
- Basic application for gamma spectrometry
- Spectrum loading from RadiaCode 103
- Spectrum loading from files (TXT, CSV, NPZ)
- Demo spectrum for testing
- Peak detection (2 algorithms: advanced and simple)
- Database of 26 radionuclides
- Automatic radionuclide identification
- Interactive plot with matplotlib
- Plot export (PNG, PDF, SVG)
- Text report export
- Manual peak marking
- Nuclide search in database
- Spectrum statistics
- Complete documentation (README.md, USER_GUIDE.md)
- Test scripts
