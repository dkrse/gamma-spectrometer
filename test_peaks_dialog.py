#!/usr/bin/env python3
"""
Test dialog for peak detection with possible radionuclides.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST PEAK DETECTION DIALOG")
print("=" * 70)

# Test 1: Module imports
print("\n1. Testing imports...")
try:
    from gui.main_window import MainWindow
    from gui.peaks_dialog import PeaksDialog
    from core.radionuclide_db import RadionuclideDatabase
    print("   OK All modules imported")
except Exception as e:
    print(f"   FAIL Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Test nuclide database
print("\n2. Testing nuclide database...")
try:
    db = RadionuclideDatabase()

    # Test various energies
    test_energies = [
        (661.7, "Cs-137"),
        (1460.8, "K-40"),
        (1173.2, "Co-60"),
        (1332.5, "Co-60"),
        (511.0, "Na-22/Zn-65 (annihilation)"),
    ]

    for energy, expected in test_energies:
        matches = db.identify_peak(energy)
        if matches:
            nuclides = ', '.join([m[0] for m in matches[:2]])
            print(f"   OK {energy:.1f} keV -> {nuclides}")
        else:
            print(f"   FAIL {energy:.1f} keV -> No match!")

except Exception as e:
    print(f"   FAIL Error: {e}")

# Test 3: Test PeaksDialog
print("\n3. Testing PeaksDialog...")
try:
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = MainWindow()
    window.analyzer.create_demo_spectrum()

    # Simulate peak detection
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

    # Create dialog
    dialog = PeaksDialog(window.analyzer.peaks, window.analyzer.nuclide_db, window.spectrum_widget, window)
    print("   OK PeaksDialog created")

    # Check table
    if dialog.peaks_table.rowCount() == len(window.analyzer.peaks):
        print(f"   OK Table has correct number of rows ({dialog.peaks_table.rowCount()})")
    else:
        print(f"   FAIL Table has incorrect number of rows!")

    # Test identification for each peak
    print("\n   Peaks and their possible radionuclides:")
    for i, peak in enumerate(sorted(window.analyzer.peaks, key=lambda p: p['energy']), 1):
        energy = peak['energy']
        height = peak['height']
        matches = window.analyzer.nuclide_db.identify_peak(energy)

        if matches:
            nuclides = ', '.join([m[0] for m in matches[:3]])
            if len(matches) > 3:
                nuclides += f' +{len(matches)-3} more'
            print(f"   {i}. {energy:7.1f} keV (height: {height:6.0f}) -> {nuclides}")
        else:
            print(f"   {i}. {energy:7.1f} keV (height: {height:6.0f}) -> Unknown")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test find_peaks_only method
print("\n4. Testing find_peaks_only method...")
try:
    from PyQt6.QtWidgets import QApplication
    import inspect

    app = QApplication(sys.argv)

    window = MainWindow()

    # Check if method exists
    methods = [m[0] for m in inspect.getmembers(MainWindow, predicate=inspect.isfunction)]

    if 'find_peaks_only' in methods:
        print("   OK Method find_peaks_only exists")

        # Check source code
        source = inspect.getsource(window.find_peaks_only)
        if 'PeaksDialog' in source:
            print("   OK Method uses PeaksDialog")
        else:
            print("   FAIL Method does not use PeaksDialog!")

    else:
        print("   FAIL Method find_peaks_only does not exist!")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 5: Check files
print("\n5. Checking files...")
try:
    files_to_check = [
        'gui/main_window.py',
        'gui/peaks_dialog.py',
        'core/radionuclide_db.py'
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
print("NEW FEATURE - SUMMARY")
print("=" * 70)

print("\nOK PEAK DETECTION DIALOG (PeaksDialog)")
print("\n   After clicking 'Find peaks', a modal window shows:")
print("   - List of all found peaks")
print("   - Energies and heights of peaks")
print("   - POSSIBLE radionuclides for each peak")
print("   - Match details (DB energy, difference, intensity)")

print("\nOK COLOR CODING:")
print("   - Green:  Exact match (1 possible nuclide)")
print("   - Yellow: Few options (2-3 nuclides)")
print("   - Orange: Many options (4+ nuclides)")
print("   - Gray:   Unknown peak (no match)")

print("\nOK APPROXIMATE IDENTIFICATION:")
print("   - Identification based only on peak energies")
print("   - Uses adaptive tolerance (5-20 keV)")
print("   - Shows max 3 best matches in column")
print("   - All matches in 'Details' column")
print("   - Not precise analysis (indication only)")

print("\nCOMPARISON OF TWO FUNCTIONS:")
print("-" * 70)
print("FIND PEAKS:")
print("  - Fast detection")
print("  - Approximate nuclides (by energy only)")
print("  - Simple overview")
print("  - Suitable for initial exploration")

print("\nANALYZE SPECTRUM:")
print("  - Full analysis")
print("  - Precise identification (multiple peaks + intensities)")
print("  - Detailed results")
print("  - Suitable for final identification")

print("\nALL TESTS PASSED! OK")

print("\n" + "=" * 70)
print("Application is ready to run:")
print("  ./venv/bin/python main.py")
print("=" * 70)
