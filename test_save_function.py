#!/usr/bin/env python3
"""
Test for file save function.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.spectrum_analyzer import SpectrumAnalyzer


def test_save_with_new_signature():
    """Test saving with new function signature."""
    print("=== TEST FILE SAVING ===\n")

    analyzer = SpectrumAnalyzer()

    # Create demo spectrum
    print("1. Creating demo spectrum...")
    analyzer.create_demo_spectrum()
    print("   OK Spectrum created")

    # Test 1: Save CSV with metadata
    print("\n2. Testing CSV save with metadata...")
    csv_file = '/tmp/test_save.csv'
    try:
        result = analyzer.save_spectrum_to_file(csv_file, include_metadata=True)
        if result:
            print("   OK Save successful")
            if os.path.exists(csv_file):
                print(f"   OK File exists: {csv_file}")
                size = os.path.getsize(csv_file)
                print(f"   OK Size: {size} bytes")
            else:
                print("   FAIL File does not exist!")
                return False
        else:
            print("   FAIL Save failed!")
            return False
    except Exception as e:
        print(f"   FAIL Error: {e}")
        return False

    # Test 2: Save TXT
    print("\n3. Testing TXT save...")
    txt_file = '/tmp/test_save.txt'
    try:
        result = analyzer.save_spectrum_to_file(txt_file, include_metadata=True)
        if result and os.path.exists(txt_file):
            print("   OK TXT saved successfully")
        else:
            print("   FAIL TXT save failed")
            return False
    except Exception as e:
        print(f"   FAIL Error: {e}")
        return False

    # Test 3: Save NPZ
    print("\n4. Testing NPZ save...")
    npz_file = '/tmp/test_save.npz'
    try:
        result = analyzer.save_spectrum_to_file(npz_file)  # NPZ has no metadata parameter
        if result and os.path.exists(npz_file):
            print("   OK NPZ saved successfully")
        else:
            print("   FAIL NPZ save failed")
            return False
    except Exception as e:
        print(f"   FAIL Error: {e}")
        return False

    # Test 4: Save without metadata
    print("\n5. Testing CSV save without metadata...")
    csv_no_meta = '/tmp/test_save_no_meta.csv'
    try:
        result = analyzer.save_spectrum_to_file(csv_no_meta, include_metadata=False)
        if result and os.path.exists(csv_no_meta):
            print("   OK CSV without metadata saved successfully")

            # Verify that metadata is actually absent
            with open(csv_no_meta, 'r') as f:
                first_line = f.readline()

            if first_line.startswith('#'):
                print("   FAIL Contains metadata (should not)")
                return False
            else:
                print("   OK Does not contain metadata (correct)")
        else:
            print("   FAIL Save failed")
            return False
    except Exception as e:
        print(f"   FAIL Error: {e}")
        return False

    # Test 5: Backward compatibility - call without parameter (should use default True)
    print("\n6. Testing backward compatibility...")
    csv_default = '/tmp/test_save_default.csv'
    try:
        # Old call without include_metadata parameter
        result = analyzer.save_spectrum_to_file(csv_default)
        if result and os.path.exists(csv_default):
            print("   OK Save with default parameter successful")

            # Should contain metadata (default is True)
            with open(csv_default, 'r') as f:
                content = f.read()

            if 'RadiaCode Gamma Spectrum Export' in content:
                print("   OK Contains metadata (default=True)")
            else:
                print("   WARNING Does not contain metadata (expected with default=True)")
        else:
            print("   FAIL Save failed")
            return False
    except Exception as e:
        print(f"   FAIL Error: {e}")
        return False

    # Cleanup
    for f in [csv_file, txt_file, npz_file, csv_no_meta, csv_default]:
        if os.path.exists(f):
            os.remove(f)

    print("\n" + "="*50)
    print("ALL SAVE TESTS PASSED!")
    print("="*50)
    return True


if __name__ == '__main__':
    success = test_save_with_new_signature()

    if success:
        print("\nTEST PASSED - Saving works correctly!")
        sys.exit(0)
    else:
        print("\nTEST FAILED - Problem with saving!")
        sys.exit(1)
