#!/usr/bin/env python3
"""
Test for automatic background subtraction.
"""

import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.spectrum_analyzer import SpectrumAnalyzer


def test_background_subtraction():
    """Test basic background subtraction functionality."""
    print("=== TEST BACKGROUND SUBTRACTION ===\n")

    analyzer = SpectrumAnalyzer()

    # 1. Create demo spectrum (contains signal + background)
    print("1. Creating demo spectrum with background...")
    analyzer.create_demo_spectrum()
    original_max = np.max(analyzer.spectrum_data)
    print(f"   Maximum of original spectrum: {original_max:.0f}")

    # 2. Create simulated background (background only, no peaks)
    print("\n2. Creating simulated background...")
    channels = 1024
    background_energies = np.arange(channels) * 3.0
    background_data = np.random.poisson(50, channels).astype(float)

    # Save background to file
    bg_filename = '/tmp/test_background.csv'
    with open(bg_filename, 'w') as f:
        f.write('Energy (keV),Counts\n')
        for e, c in zip(background_energies, background_data):
            f.write(f'{e:.1f},{c:.0f}\n')

    print(f"   Background saved to: {bg_filename}")
    print(f"   Average background value: {np.mean(background_data):.1f}")

    # 3. Load background
    print("\n3. Loading background from file...")
    success = analyzer.load_background_from_file(bg_filename)
    if not success:
        print("   FAIL Error: Failed to load background")
        return False
    print("   OK Background loaded successfully")

    # 4. Apply subtraction
    print("\n4. Applying background subtraction...")
    success = analyzer.subtract_background(scale_factor=1.0)
    if not success:
        print("   FAIL Error: Failed to subtract background")
        return False

    subtracted_max = np.max(analyzer.spectrum_data)
    print(f"   OK Subtraction successful")
    print(f"   Maximum after subtraction: {subtracted_max:.0f}")
    print(f"   Difference: {original_max - subtracted_max:.0f}")

    # 5. Verify results
    print("\n5. Verifying results...")
    if analyzer.background_subtracted:
        print("   OK background_subtracted flag is set")
    else:
        print("   FAIL background_subtracted flag is not set")
        return False

    if analyzer.original_spectrum_data is not None:
        print("   OK Original spectrum is saved")
    else:
        print("   FAIL Original spectrum is not saved")
        return False

    # Check for negative values (should be replaced with zeros)
    negative_count = np.sum(analyzer.spectrum_data < 0)
    if negative_count == 0:
        print(f"   OK No negative values ({negative_count})")
    else:
        print(f"   FAIL Negative values found: {negative_count}")
        return False

    # 6. Test original spectrum restoration
    print("\n6. Testing original spectrum restoration...")
    success = analyzer.restore_original_spectrum()
    if not success:
        print("   FAIL Error: Failed to restore original")
        return False

    restored_max = np.max(analyzer.spectrum_data)
    print(f"   OK Original restored")
    print(f"   Maximum of restored spectrum: {restored_max:.0f}")

    if np.allclose(restored_max, original_max):
        print("   OK Restored spectrum matches original")
    else:
        print(f"   FAIL Restored spectrum does not match (difference: {abs(restored_max - original_max):.0f})")
        return False

    # 7. Test clearing background
    print("\n7. Testing background clear...")
    analyzer.clear_background()
    if analyzer.background_data is None:
        print("   OK Background cleared")
    else:
        print("   FAIL Background was not cleared")
        return False

    # Cleanup
    os.remove(bg_filename)

    print("\n" + "="*50)
    print("ALL TESTS PASSED!")
    print("="*50)
    return True


def test_scale_factor():
    """Test background scale factor."""
    print("\n\n=== TEST SCALE FACTOR ===\n")

    analyzer = SpectrumAnalyzer()
    analyzer.create_demo_spectrum()

    # Create background
    channels = 1024
    background_energies = np.arange(channels) * 3.0
    background_data = np.ones(channels) * 100.0  # Constant background

    analyzer.background_energies = background_energies
    analyzer.background_data = background_data

    original_value = analyzer.spectrum_data[100]
    print(f"Original value at channel 100: {original_value:.1f}")

    # Test with different scale factors
    for scale in [0.5, 1.0, 2.0]:
        analyzer.restore_original_spectrum()  # Reset
        analyzer.subtract_background(scale_factor=scale)
        new_value = analyzer.spectrum_data[100]
        expected = max(0, original_value - (100.0 * scale))
        print(f"Scale factor {scale}: {new_value:.1f} (expected: {expected:.1f})")

        if abs(new_value - expected) < 0.1:
            print(f"   OK Correct")
        else:
            print(f"   FAIL Incorrect (difference: {abs(new_value - expected):.1f})")
            return False

    print("\nSCALE FACTOR TEST PASSED")
    return True


if __name__ == '__main__':
    success1 = test_background_subtraction()
    success2 = test_scale_factor()

    if success1 and success2:
        print("\nALL TESTS PASSED!")
        sys.exit(0)
    else:
        print("\nSOME TESTS FAILED")
        sys.exit(1)
