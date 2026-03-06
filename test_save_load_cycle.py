#!/usr/bin/env python3
"""
Test complete cycle: save and load back.
"""

import sys
import os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.spectrum_analyzer import SpectrumAnalyzer


def test_save_and_load_cycle():
    """Test saving and subsequent loading of spectrum."""
    print("=== TEST SAVE-LOAD CYCLE ===\n")

    # 1. Create original spectrum
    print("1. Creating original spectrum...")
    analyzer1 = SpectrumAnalyzer()
    analyzer1.create_demo_spectrum()

    original_energies = analyzer1.energies.copy()
    original_counts = analyzer1.spectrum_data.copy()

    print(f"   Original: {len(original_energies)} points")
    print(f"   Max energy: {np.max(original_energies):.1f} keV")
    print(f"   Max counts: {np.max(original_counts):.0f}")
    print(f"   Total counts: {np.sum(original_counts):.0f}")

    # 2. Save to CSV
    print("\n2. Saving to CSV...")
    csv_file = '/tmp/test_cycle.csv'
    success = analyzer1.save_spectrum_to_file(csv_file, include_metadata=True)

    if not success:
        print("   FAIL Save failed")
        return False

    print("   OK Saved")

    # Show first few lines
    print("\n   First 15 lines of CSV file:")
    with open(csv_file, 'r') as f:
        for i, line in enumerate(f):
            if i < 15:
                print(f"   {line.rstrip()}")

    # 3. Load back
    print("\n3. Loading from CSV...")
    analyzer2 = SpectrumAnalyzer()
    success = analyzer2.load_spectrum_from_file(csv_file)

    if not success:
        print("   FAIL Loading failed")
        return False

    loaded_energies = analyzer2.energies
    loaded_counts = analyzer2.spectrum_data

    print(f"   Loaded: {len(loaded_energies)} points")
    print(f"   Max energy: {np.max(loaded_energies):.1f} keV")
    print(f"   Max counts: {np.max(loaded_counts):.0f}")
    print(f"   Total counts: {np.sum(loaded_counts):.0f}")

    # 4. Compare
    print("\n4. Comparing original vs loaded...")

    # Length
    if len(original_energies) == len(loaded_energies):
        print("   OK Length matches")
    else:
        print(f"   FAIL Length mismatch! Original: {len(original_energies)}, Loaded: {len(loaded_energies)}")
        return False

    # Energies
    energy_diff = np.max(np.abs(original_energies - loaded_energies))
    if energy_diff < 0.1:
        print(f"   OK Energies match (max diff: {energy_diff:.4f} keV)")
    else:
        print(f"   FAIL Energies mismatch! Max diff: {energy_diff:.1f} keV")
        return False

    # Counts
    counts_diff = np.max(np.abs(original_counts - loaded_counts))
    if counts_diff < 1:
        print(f"   OK Counts match (max diff: {counts_diff:.1f})")
    else:
        print(f"   FAIL Counts mismatch! Max diff: {counts_diff:.0f}")
        print(f"   First 10 original: {original_counts[:10]}")
        print(f"   First 10 loaded: {loaded_counts[:10]}")
        return False

    # 5. Sample comparison of some points
    print("\n5. Data sample (first 5 and last 5 points):")
    print("   Index | Orig Energy | Load Energy | Orig Counts | Load Counts")
    print("   " + "-"*65)
    for i in [0, 1, 2, 3, 4]:
        print(f"   {i:5d} | {original_energies[i]:11.2f} | {loaded_energies[i]:11.2f} | "
              f"{original_counts[i]:11.0f} | {loaded_counts[i]:11.0f}")

    print("   " + "..."*15)

    for i in range(len(original_energies)-5, len(original_energies)):
        print(f"   {i:5d} | {original_energies[i]:11.2f} | {loaded_energies[i]:11.2f} | "
              f"{original_counts[i]:11.0f} | {loaded_counts[i]:11.0f}")

    # Cleanup
    os.remove(csv_file)

    print("\n" + "="*60)
    print("SAVE-LOAD CYCLE PASSED!")
    print("="*60)
    return True


def test_txt_cycle():
    """Test saving and loading TXT format."""
    print("\n\n=== TEST TXT SAVE-LOAD ===\n")

    analyzer1 = SpectrumAnalyzer()
    analyzer1.create_demo_spectrum()
    original_energies = analyzer1.energies.copy()
    original_counts = analyzer1.spectrum_data.copy()

    txt_file = '/tmp/test_cycle.txt'
    analyzer1.save_spectrum_to_file(txt_file)

    analyzer2 = SpectrumAnalyzer()
    analyzer2.load_spectrum_from_file(txt_file)

    # Compare with tolerance 1.0 (rounding during save)
    energies_match = np.allclose(original_energies, analyzer2.energies, rtol=0, atol=0.1)
    counts_match = np.allclose(original_counts, analyzer2.spectrum_data, rtol=0, atol=1.0)

    if energies_match and counts_match:
        print(f"   OK Energies match")
        print(f"   OK Counts match (max diff: {np.max(np.abs(original_counts - analyzer2.spectrum_data)):.2f})")
        print("TXT CYCLE PASSED")
        os.remove(txt_file)
        return True
    else:
        print(f"   FAIL Energies match: {energies_match}")
        print(f"   FAIL Counts match: {counts_match}")
        print("TXT CYCLE FAILED")
        return False


def test_npz_cycle():
    """Test saving and loading NPZ format."""
    print("\n\n=== TEST NPZ SAVE-LOAD ===\n")

    analyzer1 = SpectrumAnalyzer()
    analyzer1.create_demo_spectrum()
    original = analyzer1.spectrum_data.copy()

    npz_file = '/tmp/test_cycle.npz'
    analyzer1.save_spectrum_to_file(npz_file)

    analyzer2 = SpectrumAnalyzer()
    analyzer2.load_spectrum_from_file(npz_file)

    if np.allclose(original, analyzer2.spectrum_data):
        print("NPZ CYCLE PASSED")
        os.remove(npz_file)
        return True
    else:
        print("NPZ CYCLE FAILED")
        return False


if __name__ == '__main__':
    success1 = test_save_and_load_cycle()
    success2 = test_txt_cycle()
    success3 = test_npz_cycle()

    if success1 and success2 and success3:
        print("\nALL SAVE-LOAD TESTS PASSED!")
        sys.exit(0)
    else:
        print("\nSOME TESTS FAILED")
        sys.exit(1)
