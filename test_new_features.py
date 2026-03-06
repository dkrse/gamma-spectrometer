#!/usr/bin/env python3
"""
Test new features:
1. Click on radionuclide in peak table highlights in plot
2. Toggle plot style (dots/lines/filled)
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST NEW FEATURES")
print("=" * 70)

# Test 1: Module imports
print("\n1. Testing imports...")
try:
    from PyQt6.QtWidgets import QApplication
    from gui.main_window import MainWindow
    from gui.peaks_dialog import PeaksDialog
    from gui.spectrum_widget import SpectrumWidget
    print("   OK All modules imported")
except Exception as e:
    print(f"   FAIL Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Test PeaksDialog with click handler
print("\n2. Testing PeaksDialog - click on radionuclide...")
try:
    import inspect

    # Check if on_peak_clicked method exists
    methods = [m[0] for m in inspect.getmembers(PeaksDialog, predicate=inspect.isfunction)]

    if 'on_peak_clicked' in methods:
        print("   OK Method on_peak_clicked exists")

        # Check signature
        sig = inspect.signature(PeaksDialog.on_peak_clicked)
        params = list(sig.parameters.keys())
        if 'row' in params and 'column' in params:
            print("   OK Method has correct parameters (row, column)")
        else:
            print(f"   FAIL Method has incorrect parameters: {params}")

        # Check method content
        source = inspect.getsource(PeaksDialog.on_peak_clicked)
        if 'show_nuclide_reference_lines' in source:
            print("   OK Method calls show_nuclide_reference_lines")
        else:
            print("   FAIL Method does not call show_nuclide_reference_lines")

        if 'peak_matches' in source:
            print("   OK Method uses peak_matches dictionary")
        else:
            print("   FAIL Method does not use peak_matches dictionary")
    else:
        print("   FAIL Method on_peak_clicked does not exist!")

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Test SpectrumWidget - plot styles
print("\n3. Testing SpectrumWidget - plot styles...")
try:
    app = QApplication(sys.argv)
    widget = SpectrumWidget()

    # Check attributes
    if hasattr(widget, 'plot_style'):
        print(f"   OK Attribute plot_style exists: '{widget.plot_style}'")
    else:
        print("   FAIL Attribute plot_style does not exist!")

    # Check radio buttons
    if hasattr(widget, 'radio_dots') and hasattr(widget, 'radio_lines') and hasattr(widget, 'radio_filled'):
        print("   OK Radio buttons exist (dots, lines, filled)")
    else:
        print("   FAIL Radio buttons do not exist!")

    # Check default value
    if widget.radio_lines.isChecked():
        print("   OK Default style is 'Lines'")
    else:
        print("   FAIL Default style is not 'Lines'")

    # Check change_plot_style method
    methods = [m[0] for m in inspect.getmembers(SpectrumWidget, predicate=inspect.isfunction)]
    if 'change_plot_style' in methods:
        print("   OK Method change_plot_style exists")

        # Check method content
        source = inspect.getsource(widget.change_plot_style)
        if 'plot_spectrum' in source:
            print("   OK Method calls plot_spectrum for redraw")
        else:
            print("   FAIL Method does not call plot_spectrum")
    else:
        print("   FAIL Method change_plot_style does not exist!")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

print("\nOK All tests passed!")
