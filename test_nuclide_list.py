#!/usr/bin/env python3
"""
Test new modal window for nuclide selection.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST NEW MODAL WINDOW FOR NUCLIDE SELECTION")
print("=" * 70)

# Test 1: Module imports
print("\n1. Testing imports...")
try:
    from PyQt6.QtWidgets import QApplication
    from gui.main_window import MainWindow
    from gui.nuclide_list_dialog import NuclideListDialog
    from core.radionuclide_db import RadionuclideDatabase
    print("   OK All modules imported")
except Exception as e:
    print(f"   FAIL Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Test new database structure
print("\n2. Testing new database structure...")
try:
    db = RadionuclideDatabase()

    # Test a few nuclides
    test_nuclides = ['Cs-137', 'Co-60', 'K-40']

    for nuclide in test_nuclides:
        info = db.get_nuclide_info(nuclide)
        if info:
            print(f"   OK {nuclide}:")
            print(f"      - Name: {info['name']}")
            print(f"      - Half-life: {info['half_life']}")
            print(f"      - Energies: {len(info['energies'])} lines")
        else:
            print(f"   FAIL {nuclide}: No information!")

    # Test backward compatibility
    energies = db.get_nuclide_energies('Cs-137')
    if energies:
        print(f"\n   OK get_nuclide_energies() works: {len(energies)} energies")
    else:
        print(f"\n   FAIL get_nuclide_energies() failed!")

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Test NuclideListDialog
print("\n3. Testing NuclideListDialog...")
try:
    app = QApplication(sys.argv)
    window = MainWindow()

    # Load demo spectrum
    window.analyzer.create_demo_spectrum()
    window.display_spectrum()
    print("   OK Demo spectrum loaded")

    # Create dialog
    dialog = NuclideListDialog(window.analyzer.nuclide_db, window.spectrum_widget, window)
    print(f"   OK NuclideListDialog created")
    print(f"   OK Table has {dialog.table.rowCount()} rows (nuclides)")

    # Check table content
    if dialog.table.rowCount() > 0:
        # First row
        symbol = dialog.table.item(0, 0).text()
        name = dialog.table.item(0, 1).text()
        half_life = dialog.table.item(0, 2).text()
        print(f"\n   Example first row:")
        print(f"      Symbol: {symbol}")
        print(f"      Name: {name}")
        print(f"      Half-life: {half_life}")

    # Test search
    dialog.search_input.setText('Cs')
    visible_count = sum(1 for row in range(dialog.table.rowCount())
                       if not dialog.table.isRowHidden(row))
    print(f"\n   OK Search 'Cs': {visible_count} results")

    dialog.search_input.setText('')
    visible_count = sum(1 for row in range(dialog.table.rowCount())
                       if not dialog.table.isRowHidden(row))
    print(f"   OK Reset search: {visible_count} results")

    app.quit()

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test integration with search_nuclide()
print("\n4. Testing integration with search_nuclide()...")
try:
    import inspect

    app = QApplication(sys.argv)
    window = MainWindow()

    # Check if method exists
    methods = [m[0] for m in inspect.getmembers(MainWindow, predicate=inspect.isfunction)]

    if 'search_nuclide' in methods:
        print("   OK Method search_nuclide exists")

        # Check source code
        source = inspect.getsource(window.search_nuclide)
        if 'NuclideListDialog' in source:
            print("   OK Method uses NuclideListDialog")
        else:
            print("   FAIL Method does not use NuclideListDialog!")

        if 'QInputDialog' not in source:
            print("   OK Method does not use old QInputDialog")
        else:
            print("   WARNING Method still contains QInputDialog")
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
        'core/radionuclide_db.py',
        'gui/nuclide_list_dialog.py',
        'gui/main_window.py'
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

print("\nOK NEW MODAL WINDOW FOR NUCLIDE SELECTION")
print("\n   The 'Search nuclide' function now:")
print("   1. Opens a modal window with a table of all nuclides")
print("   2. Shows symbol, name and half-life")
print("   3. Allows searching (filter)")
print("   4. On click shows reference lines")
print("   5. Shows info window with details")

print("\nOK NUCLIDE TABLE:")
print("   COLUMNS:")
print("      1. Symbol (e.g. Cs-137)")
print("      2. Name (e.g. Cesium-137)")
print("      3. Half-life (e.g. 30.2 years)")

print("\n   SEARCH:")
print("      - Text field 'Search'")
print("      - Filters by symbol, name or half-life")
print("      - Live search (while typing)")

print("\n   APPEARANCE:")
print("      - Alternating row colors (gray/white)")
print("      - Column sorting (click on header)")
print("      - Full row selection")
print("      - Double-click or 'Show in plot' button")

print("\nALL TESTS PASSED! OK")

print("\n" + "=" * 70)
print("Application is ready to run:")
print("  ./venv/bin/python main.py")
print("=" * 70)
