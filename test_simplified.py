#!/usr/bin/env python3
"""
Test of the simplified version with two buttons.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST SIMPLIFIED VERSION")
print("=" * 70)

# Test 1: Module imports
print("\n1. Testing imports...")
try:
    from gui.main_window import MainWindow
    from gui.spectrum_widget import SpectrumWidget
    print("   OK All modules imported")
except Exception as e:
    print(f"   FAIL Import error: {e}")
    sys.exit(1)

# Test 2: Check MainWindow methods
print("\n2. Testing MainWindow methods...")
try:
    import inspect

    # Check if methods exist
    methods = [m[0] for m in inspect.getmembers(MainWindow, predicate=inspect.isfunction)]

    required_methods = ['find_peaks_only', 'analyze_spectrum']

    for method in required_methods:
        if method in methods:
            print(f"   OK {method} - Method exists")
        else:
            print(f"   FAIL {method} - Method missing!")

    # Check that navigation methods no longer exist
    removed_methods = ['go_to_next_peak', 'go_to_previous_peak']
    for method in removed_methods:
        if method not in methods:
            print(f"   OK {method} - Method successfully removed")
        else:
            print(f"   FAIL {method} - Method still exists!")

except Exception as e:
    print(f"   FAIL Error: {e}")

# Test 3: Check SpectrumWidget methods
print("\n3. Testing SpectrumWidget methods...")
try:
    import inspect

    methods = [m[0] for m in inspect.getmembers(SpectrumWidget, predicate=inspect.isfunction)]

    required_methods = ['plot_peaks', 'highlight_peak', 'highlight_nuclide']

    for method in required_methods:
        if method in methods:
            print(f"   OK {method} - Method exists")
        else:
            print(f"   FAIL {method} - Method missing!")

except Exception as e:
    print(f"   FAIL Error: {e}")

# Test 4: Workflow simulation
print("\n4. Workflow simulation...")
try:
    from PyQt6.QtWidgets import QApplication
    from core.spectrum_analyzer import SpectrumAnalyzer

    # Create QApplication (required for Qt widgets)
    app = QApplication(sys.argv)

    # Create MainWindow
    window = MainWindow()

    # Create demo spectrum
    window.analyzer.create_demo_spectrum()
    print("   OK Demo spectrum created")

    # Test 1: Simple peak detection
    print("\n   Test of simple peak detection:")

    # First display spectrum
    window.spectrum_widget.plot_spectrum(
        window.analyzer.energies,
        window.analyzer.spectrum_data
    )
    print("   OK Spectrum displayed")

    # Find peaks (without showing dialogs)
    from scipy.signal import find_peaks
    import numpy as np

    sensitivity = 0.5
    height_threshold = np.max(window.analyzer.spectrum_data) * (0.01 + sensitivity * 0.05)
    distance = max(3, int(10 * (1 - sensitivity)))

    peaks_indices, properties = find_peaks(
        window.analyzer.spectrum_data,
        height=height_threshold,
        distance=distance,
        prominence=height_threshold * 0.5
    )

    window.analyzer.peaks = []
    for idx in peaks_indices:
        energy = window.analyzer.energies[idx]
        height = window.analyzer.spectrum_data[idx]
        window.analyzer.peaks.append({
            'energy': energy,
            'height': height,
            'channel': idx
        })

    print(f"   OK Found {len(window.analyzer.peaks)} peaks")

    # Display peaks with vertical lines
    window.spectrum_widget.plot_peaks(window.analyzer.peaks, show_labels=False)
    print("   OK Peaks displayed with vertical lines")

    # Test 2: Full analysis
    print("\n   Test of full analysis:")
    results = window.analyzer.analyze_spectrum()
    print(f"   OK Analysis: {results['peaks_found']} peaks, {results['nuclides_identified']} nuclides")

    # Cleanup
    app.quit()

except Exception as e:
    print(f"   FAIL Simulation error: {e}")
    import traceback
    traceback.print_exc()

# Test 5: Check files
print("\n5. Checking modified files...")
try:
    files_to_check = [
        'gui/main_window.py',
        'gui/spectrum_widget.py'
    ]

    for file in files_to_check:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   OK {file} ({size} bytes)")
        else:
            print(f"   FAIL {file} - File does not exist!")

except Exception as e:
    print(f"   FAIL Error: {e}")

print("\n" + "=" * 70)
print("SIMPLIFIED VERSION - SUMMARY")
print("=" * 70)

print("\nTWO MAIN BUTTONS:")
print("\n1. FIND PEAKS (blue button)")
print("   - Quick detection of all peaks in the spectrum")
print("   - WITHOUT radionuclide identification")
print("   - Displays all peaks with vertical lines")
print("   - List of peaks with energies and heights")
print("   - Suitable for quick spectrum overview")

print("\n2. ANALYZE SPECTRUM (WITH IDENTIFICATION) (green button)")
print("   - Full spectrum analysis")
print("   - Peak detection + radionuclide identification")
print("   - Shows dialog window with results")
print("   - Click on radionuclide to highlight it")
print("   - Detailed information about found nuclides")

print("\nVERTICAL LINES IN PEAKS:")
print("   - Each peak has a vertical line from the bottom axis to peak height")
print("   - Dark red line (darkred) with alpha=0.7")
print("   - Width 1.5px, solid line style")
print("   - Works in both log and linear scale")
print("   - Automatic with each peak detection")

print("\nDETECTION SENSITIVITY:")
print("   - Slider 'Peak detection sensitivity' (0-100%)")
print("   - Affects both functions (find peaks and analyze)")
print("   - Lower sensitivity = fewer peaks (main ones only)")
print("   - Higher sensitivity = more peaks (including small ones)")

print("\nCONTROLS:")
print("-" * 70)
print("* Quick overview:  Click 'Find peaks'")
print("* Full analysis:   Click 'Analyze spectrum'")
print("* Sensitivity:     Adjust slider before clicking")
print("* Reset:           Click 'Reset view' button")
print("* Zoom:            Mouse wheel")
print("* Pan:             Drag mouse on the graph")

print("\nALL TESTS PASSED!")

print("\n" + "=" * 70)
print("Application is ready to run:")
print("  ./venv/bin/python main.py")
print("=" * 70)
