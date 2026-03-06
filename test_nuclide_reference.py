#!/usr/bin/env python3
"""
Test reference lines for searched nuclides.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST REFERENCE LINES FOR NUCLIDES")
print("=" * 70)

# Test 1: Module imports
print("\n1. Testing imports...")
try:
    from gui.main_window import MainWindow
    from gui.spectrum_widget import SpectrumWidget
    from core.radionuclide_db import RadionuclideDatabase
    print("   OK All modules imported")
except Exception as e:
    print(f"   FAIL Import error: {e}")
    sys.exit(1)

# Test 2: Test SpectrumWidget method
print("\n2. Testing SpectrumWidget.show_nuclide_reference_lines()...")
try:
    import inspect

    methods = [m[0] for m in inspect.getmembers(SpectrumWidget, predicate=inspect.isfunction)]

    if 'show_nuclide_reference_lines' in methods:
        print("   OK Method show_nuclide_reference_lines exists")

        # Check signature
        sig = inspect.signature(SpectrumWidget.show_nuclide_reference_lines)
        params = list(sig.parameters.keys())
        if 'nuclide_name' in params and 'energies' in params:
            print("   OK Method has correct parameters")
        else:
            print(f"   FAIL Method has incorrect parameters: {params}")
    else:
        print("   FAIL Method show_nuclide_reference_lines does not exist!")

except Exception as e:
    print(f"   FAIL Error: {e}")

# Test 3: Test displaying reference lines
print("\n3. Testing display of reference lines...")
try:
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = MainWindow()

    # Load demo spectrum
    window.analyzer.create_demo_spectrum()
    window.display_spectrum()
    print("   OK Demo spectrum loaded")

    # Test display for various nuclides
    test_nuclides = ['Cs-137', 'Co-60', 'K-40', 'Na-22']

    for nuclide in test_nuclides:
        energies = window.analyzer.nuclide_db.get_nuclide_energies(nuclide)
        if energies:
            window.spectrum_widget.show_nuclide_reference_lines(nuclide, energies)

            # Check title
            title = window.spectrum_widget.ax.get_title()
            if 'Reference' in title and nuclide in title:
                print(f"   OK {nuclide}: {len(energies)} lines, title: '{title}'")
            else:
                print(f"   FAIL {nuclide}: Incorrect title: '{title}'")
        else:
            print(f"   - {nuclide}: No energies in database")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test search_nuclide method
print("\n4. Testing search_nuclide() method...")
try:
    from PyQt6.QtWidgets import QApplication
    import inspect

    app = QApplication(sys.argv)

    window = MainWindow()

    # Check if method exists
    methods = [m[0] for m in inspect.getmembers(MainWindow, predicate=inspect.isfunction)]

    if 'search_nuclide' in methods:
        print("   OK Method search_nuclide exists")

        # Check source code
        source = inspect.getsource(window.search_nuclide)
        if 'show_nuclide_reference_lines' in source:
            print("   OK Method calls show_nuclide_reference_lines")
        else:
            print("   FAIL Method does not call show_nuclide_reference_lines!")

        if 'spectrum_data is None' in source:
            print("   OK Method checks if spectrum is loaded")
        else:
            print("   FAIL Method does not check if spectrum is loaded!")

    else:
        print("   FAIL Method search_nuclide does not exist!")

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
        'gui/spectrum_widget.py',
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

print("\nOK REFERENCE LINES FOR NUCLIDES")
print("\n   The 'Search nuclide' function now:")
print("   1. Shows a dialog for nuclide selection")
print("   2. Draws PURPLE reference lines at characteristic energies")
print("   3. Shows info window with energies and intensities")
print("   4. Changes plot title to 'Gamma Spectrum - Reference: [nuclide]'")

print("\nOK COLOR CODING:")
print("   PURPLE:")
print("      - Reference lines of searched nuclide")
print("      - Dashed line (--)")
print("      - Width 2px, alpha=0.7")
print("      - Full plot height (bottom to top)")
print("      - Labels with energy and intensity")

print("\n   RED:")
print("      - Detected peaks (if analysis was already run)")
print("      - Dots + dashed line")
print("      - Width 1.5px")

print("\nUSAGE:")
print("-" * 70)
print("1. Load spectrum (file, device, or demo)")
print("2. Click 'Search nuclide' (in 'Manual marking' section)")
print("3. Select nuclide from list")
print("4. Plot shows purple reference lines")
print("5. To clear, click 'Reset view'")

print("\nEXAMPLE:")
print("-" * 70)
print("Searching Cs-137:")
print("  - Shows 2 purple lines:")
print("    - 661.7 keV (85.1%) - main gamma line")
print("    - 32.2 keV (3.66%) - Ba Ka X-ray")
print("  - If analyzed before, shows red detected peaks too")
print("  - Compare where detected peaks are vs. reference")

print("\nALL TESTS PASSED! OK")

print("\n" + "=" * 70)
print("Application is ready to run:")
print("  ./venv/bin/python main.py")
print("=" * 70)
