#!/usr/bin/env python3
"""
Test for CSV spectrum export.
"""

import sys
import os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.spectrum_analyzer import SpectrumAnalyzer


def test_csv_export():
    """Test spectrum export to CSV."""
    print("=== TEST CSV EXPORT ===\n")

    analyzer = SpectrumAnalyzer()

    # 1. Create demo spectrum
    print("1. Creating demo spectrum...")
    analyzer.create_demo_spectrum()
    print(f"   OK Spectrum created ({len(analyzer.spectrum_data)} channels)")

    # 2. Export to CSV with metadata
    print("\n2. Exporting to CSV with metadata...")
    csv_filename = '/tmp/test_spectrum_with_metadata.csv'
    success = analyzer.save_spectrum_to_file(csv_filename, include_metadata=True)

    if not success:
        print("   FAIL Export error")
        return False

    print(f"   OK Export successful: {csv_filename}")

    # 3. Load and verify
    print("\n3. Verifying CSV file...")
    with open(csv_filename, 'r') as f:
        lines = f.readlines()

    print(f"   Number of lines: {len(lines)}")

    # Check metadata
    has_metadata = any('RadiaCode Gamma Spectrum Export' in line for line in lines)
    has_total_counts = any('Total Counts' in line for line in lines)
    has_channels = any('Channels' in line for line in lines)
    has_header = any('Channel,Energy_keV,Counts' in line for line in lines)

    if has_metadata:
        print("   OK Metadata present")
    else:
        print("   FAIL Metadata missing")
        return False

    if has_total_counts:
        print("   OK Total Counts present")
    else:
        print("   FAIL Total Counts missing")
        return False

    if has_channels:
        print("   OK Channels present")
    else:
        print("   FAIL Channels missing")
        return False

    if has_header:
        print("   OK Header present")
    else:
        print("   FAIL Header missing")
        return False

    # 4. Verify data
    print("\n4. Verifying data rows...")
    data_lines = [line for line in lines if not line.startswith('#') and line.strip() and 'Channel' not in line]
    print(f"   Number of data rows: {len(data_lines)}")

    if len(data_lines) != len(analyzer.spectrum_data):
        print(f"   FAIL Incorrect number of rows (expected: {len(analyzer.spectrum_data)})")
        return False

    print("   OK Number of rows correct")

    # Verify first row
    first_data = data_lines[0].strip().split(',')
    if len(first_data) == 3:
        channel, energy, counts = first_data
        print(f"   First row: Channel={channel}, Energy={energy}, Counts={counts}")
        print("   OK Format correct")
    else:
        print(f"   FAIL Incorrect format (expected 3 columns, found {len(first_data)})")
        return False

    # 5. Export without metadata
    print("\n5. Exporting without metadata...")
    csv_no_meta = '/tmp/test_spectrum_no_metadata.csv'
    success = analyzer.save_spectrum_to_file(csv_no_meta, include_metadata=False)

    if not success:
        print("   FAIL Export error")
        return False

    with open(csv_no_meta, 'r') as f:
        lines_no_meta = f.readlines()

    has_metadata_no = any('RadiaCode' in line for line in lines_no_meta)

    if not has_metadata_no:
        print("   OK Export without metadata successful")
    else:
        print("   FAIL Metadata present (should not be)")
        return False

    # 6. Test with background subtracted
    print("\n6. Test with background subtracted...")

    # Create background
    bg_energies = np.arange(1024) * 3.0
    bg_data = np.ones(1024) * 50.0
    analyzer.background_energies = bg_energies
    analyzer.background_data = bg_data

    # Apply subtraction
    analyzer.subtract_background()

    csv_subtracted = '/tmp/test_spectrum_subtracted.csv'
    success = analyzer.save_spectrum_to_file(csv_subtracted, include_metadata=True)

    if not success:
        print("   FAIL Export error")
        return False

    # Check that subtraction info is present
    with open(csv_subtracted, 'r') as f:
        content = f.read()

    if 'Background Subtracted: Yes' in content:
        print("   OK Subtraction info present")
    else:
        print("   FAIL Subtraction info missing")
        return False

    # Cleanup
    os.remove(csv_filename)
    os.remove(csv_no_meta)
    os.remove(csv_subtracted)

    print("\n" + "="*50)
    print("ALL TESTS PASSED!")
    print("="*50)
    return True


def test_txt_export():
    """Test spectrum export to TXT."""
    print("\n\n=== TEST TXT EXPORT ===\n")

    analyzer = SpectrumAnalyzer()
    analyzer.create_demo_spectrum()

    print("1. Exporting to TXT format...")
    txt_filename = '/tmp/test_spectrum.txt'
    success = analyzer.save_spectrum_to_file(txt_filename, include_metadata=True)

    if not success:
        print("   FAIL Export error")
        return False

    print(f"   OK Export successful: {txt_filename}")

    # Verify
    with open(txt_filename, 'r') as f:
        lines = f.readlines()

    # Check tab-separated format
    data_lines = [line for line in lines if not line.startswith('#') and line.strip()]
    first_data = data_lines[0].strip().split('\t')

    if len(first_data) == 3:
        print("   OK TXT format (tab-separated) correct")
    else:
        print(f"   FAIL Incorrect format (expected 3 columns, found {len(first_data)})")
        return False

    os.remove(txt_filename)

    print("\nTXT TEST PASSED")
    return True


def test_npz_export():
    """Test spectrum export to NPZ."""
    print("\n\n=== TEST NPZ EXPORT ===\n")

    analyzer = SpectrumAnalyzer()
    analyzer.create_demo_spectrum()

    print("1. Exporting to NPZ format...")
    npz_filename = '/tmp/test_spectrum.npz'
    success = analyzer.save_spectrum_to_file(npz_filename)

    if not success:
        print("   FAIL Export error")
        return False

    print(f"   OK Export successful: {npz_filename}")

    # Load and verify
    print("\n2. Loading and verifying NPZ file...")
    data = np.load(npz_filename)

    if 'energies' in data and 'counts' in data:
        print("   OK Contains 'energies' and 'counts'")
    else:
        print("   FAIL Missing keys")
        return False

    if len(data['energies']) == len(analyzer.energies):
        print(f"   OK Energies length correct ({len(data['energies'])})")
    else:
        print(f"   FAIL Incorrect energies length")
        return False

    if len(data['counts']) == len(analyzer.spectrum_data):
        print(f"   OK Counts length correct ({len(data['counts'])})")
    else:
        print(f"   FAIL Incorrect counts length")
        return False

    os.remove(npz_filename)

    print("\nNPZ TEST PASSED")
    return True


if __name__ == '__main__':
    success1 = test_csv_export()
    success2 = test_txt_export()
    success3 = test_npz_export()

    if success1 and success2 and success3:
        print("\nALL EXPORT TESTS PASSED!")
        sys.exit(0)
    else:
        print("\nSOME TESTS FAILED")
        sys.exit(1)
