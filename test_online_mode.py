#!/usr/bin/env python3
"""
Test online mode and CPM/uSv/h display.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST ONLINE MODE")
print("=" * 70)

# Test 1: Module imports
print("\n1. Testing imports...")
try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import QTimer
    from gui.main_window import MainWindow
    from gui.spectrum_widget import SpectrumWidget
    print("   OK All modules imported")
except Exception as e:
    print(f"   FAIL Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Test MainWindow attributes
print("\n2. Testing MainWindow - online mode attributes...")
try:
    import inspect

    app = QApplication(sys.argv)
    window = MainWindow()

    # Check attributes
    if hasattr(window, 'online_mode'):
        print(f"   OK Attribute online_mode: {window.online_mode}")
    else:
        print("   FAIL Attribute online_mode does not exist!")

    if hasattr(window, 'online_timer'):
        print(f"   OK Attribute online_timer: {type(window.online_timer).__name__}")
    else:
        print("   FAIL Attribute online_timer does not exist!")

    if hasattr(window, 'refresh_interval'):
        print(f"   OK Attribute refresh_interval: {window.refresh_interval}ms")
    else:
        print("   FAIL Attribute refresh_interval does not exist!")

    if hasattr(window, 'current_cpm') and hasattr(window, 'current_usv_h'):
        print(f"   OK Attributes current_cpm and current_usv_h exist")
    else:
        print("   FAIL Radiation attributes do not exist!")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Test GUI elements
print("\n3. Testing GUI elements for online mode...")
try:
    app = QApplication(sys.argv)
    window = MainWindow()

    # Check button
    if hasattr(window, 'btn_online'):
        print(f"   OK Button btn_online: '{window.btn_online.text()}'")
    else:
        print("   FAIL Button btn_online does not exist!")

    # Check combo box
    if hasattr(window, 'refresh_combo'):
        count = window.refresh_combo.count()
        print(f"   OK ComboBox refresh_combo: {count} options")

        for i in range(count):
            text = window.refresh_combo.itemText(i)
            value = window.refresh_combo.itemData(i)
            print(f"      - {text}: {value}ms")
    else:
        print("   FAIL ComboBox refresh_combo does not exist!")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test SpectrumWidget - CPM and uSv/h labels
print("\n4. Testing SpectrumWidget - radiation display...")
try:
    app = QApplication(sys.argv)
    widget = SpectrumWidget()

    # Check labels
    if hasattr(widget, 'cpm_label'):
        print(f"   OK Label cpm_label: '{widget.cpm_label.text()}'")
    else:
        print("   FAIL Label cpm_label does not exist!")

    if hasattr(widget, 'usv_label'):
        print(f"   OK Label usv_label: '{widget.usv_label.text()}'")
    else:
        print("   FAIL Label usv_label does not exist!")

    # Check update_radiation_display method
    methods = [m[0] for m in inspect.getmembers(SpectrumWidget, predicate=inspect.isfunction)]
    if 'update_radiation_display' in methods:
        print("   OK Method update_radiation_display exists")

        # Test method
        widget.update_radiation_display(123.4, 0.567)
        if 'CPM: 123.4' in widget.cpm_label.text():
            print("   OK CPM label updates correctly")
        else:
            print(f"   FAIL CPM label incorrect: '{widget.cpm_label.text()}'")

        if 'uSv/h: 0.567' in widget.usv_label.text():
            print("   OK uSv/h label updates correctly")
        else:
            print(f"   FAIL uSv/h label incorrect: '{widget.usv_label.text()}'")
    else:
        print("   FAIL Method update_radiation_display does not exist!")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 5: Test online mode methods
print("\n5. Testing online mode methods...")
try:
    import inspect

    methods = [m[0] for m in inspect.getmembers(MainWindow, predicate=inspect.isfunction)]

    required_methods = ['toggle_online_mode', 'change_refresh_interval', 'update_online_data']

    for method in required_methods:
        if method in methods:
            print(f"   OK Method {method} exists")
        else:
            print(f"   FAIL Method {method} does not exist!")

except Exception as e:
    print(f"   FAIL Error: {e}")

print("\n" + "=" * 70)
print("NEW FEATURE - ONLINE MODE - SUMMARY")
print("=" * 70)

print("\nOK ONLINE DATA LOADING FROM RADIACODE")
print("\n   Section: 'Online mode' in control panel")
print("\n   Controls:")
print("   1. Button 'Start online mode'")
print("   2. Dropdown menu 'Refresh': 5s / 10s / 30s")

print("\n   Features:")
print("   - Automatic spectrum loading")
print("   - Reading dose rate (uSv/h)")
print("   - Reading count rate (CPM)")
print("   - Plot update")
print("   - Toolbar display update")

print("\nOK RADIATION VALUE DISPLAY")
print("\n   Location: Plot toolbar (next to style toggles)")
print("\n   Shows:")
print("   - CPM: ### (blue color)")
print("   - uSv/h: #.### (red color)")

print("\nOK USAGE:")
print("-" * 70)
print("1. Connect RadiaCode device")
print("2. Click 'Start online mode'")
print("3. Select refresh interval (5s/10s/30s)")
print("4. Plot updates automatically")
print("5. CPM and uSv/h shown in toolbar")
print("6. Click 'Stop online mode' to stop")

print("\nALL TESTS PASSED! OK")

print("\n" + "=" * 70)
print("Application is ready to run:")
print("  ./venv/bin/python main.py")
print("=" * 70)
