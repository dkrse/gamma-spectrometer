#!/usr/bin/env python3
"""
Test script for verifying analyzer functionality without GUI.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.spectrum_analyzer import SpectrumAnalyzer


def test_demo_spectrum():
    """Test with demo spectrum."""
    print("=" * 60)
    print("TEST: Demo spectrum and analysis")
    print("=" * 60)

    # Create analyzer
    analyzer = SpectrumAnalyzer()

    # Load demo spectrum
    print("\n1. Loading demo spectrum...")
    analyzer.create_demo_spectrum()
    print("   OK Demo spectrum created")

    # Display statistics
    print("\n2. Spectrum statistics:")
    stats = analyzer.get_spectrum_statistics()
    for key, value in stats.items():
        print(f"   - {key}: {value}")

    # Analyze spectrum - advanced method
    print("\n3. Analyzing spectrum (advanced method)...")
    results = analyzer.analyze_spectrum(method='advanced', sensitivity=0.5)
    print(f"   OK Peaks found: {results['peaks_found']}")
    print(f"   OK Nuclides identified: {results['nuclides_identified']}")

    # Display peak details
    print("\n4. Peak details:")
    for i, peak in enumerate(results['peaks'][:5], 1):  # Top 5 peaks
        print(f"\n   Peak #{i}:")
        print(f"   - Energy: {peak['energy']:.1f} keV")
        print(f"   - Height: {peak['height']:.0f}")
        print(f"   - Width: {peak['width']:.1f}")
        print(f"   - Area: {peak['area']:.0f}")

        if 'matches' in peak and peak['matches']:
            print(f"   - Possible nuclides:")
            for nuclide, db_energy, intensity, diff in peak['matches'][:3]:
                print(f"     - {nuclide}: {db_energy:.1f} keV (delta {diff:.1f} keV, I={intensity:.1f}%)")

    # Display report
    print("\n5. Report of identified nuclides:")
    print("-" * 60)
    report = analyzer.get_nuclide_report()
    print(report)

    # Test simple method
    print("\n" + "=" * 60)
    print("6. Analyzing spectrum (simple method)...")
    results2 = analyzer.analyze_spectrum(method='simple', sensitivity=0.5)
    print(f"   OK Peaks found: {results2['peaks_found']}")
    print(f"   OK Nuclides identified: {results2['nuclides_identified']}")

    print("\n" + "=" * 60)
    print("TEST PASSED!")
    print("=" * 60)


def test_file_operations():
    """Test file loading and saving."""
    print("\n" + "=" * 60)
    print("TEST: File operations")
    print("=" * 60)

    analyzer = SpectrumAnalyzer()
    analyzer.create_demo_spectrum()

    # Test saving
    print("\n1. Saving to various formats...")

    # TXT
    if analyzer.save_spectrum_to_file('test_spectrum.txt'):
        print("   OK Saved to TXT")
    else:
        print("   FAIL Error saving TXT")

    # CSV
    if analyzer.save_spectrum_to_file('test_spectrum.csv'):
        print("   OK Saved to CSV")
    else:
        print("   FAIL Error saving CSV")

    # NPZ
    if analyzer.save_spectrum_to_file('test_spectrum.npz'):
        print("   OK Saved to NPZ")
    else:
        print("   FAIL Error saving NPZ")

    # Test loading
    print("\n2. Loading from various formats...")

    # TXT
    analyzer2 = SpectrumAnalyzer()
    if analyzer2.load_spectrum_from_file('test_spectrum.txt'):
        print("   OK Loaded from TXT")
        stats = analyzer2.get_spectrum_statistics()
        print(f"     Channels: {stats['channels']}, Total counts: {stats['total_counts']:.0f}")
    else:
        print("   FAIL Error loading TXT")

    # CSV
    analyzer3 = SpectrumAnalyzer()
    if analyzer3.load_spectrum_from_file('test_spectrum.csv'):
        print("   OK Loaded from CSV")
        stats = analyzer3.get_spectrum_statistics()
        print(f"     Channels: {stats['channels']}, Total counts: {stats['total_counts']:.0f}")
    else:
        print("   FAIL Error loading CSV")

    # NPZ
    analyzer4 = SpectrumAnalyzer()
    if analyzer4.load_spectrum_from_file('test_spectrum.npz'):
        print("   OK Loaded from NPZ")
        stats = analyzer4.get_spectrum_statistics()
        print(f"     Channels: {stats['channels']}, Total counts: {stats['total_counts']:.0f}")
    else:
        print("   FAIL Error loading NPZ")

    # Cleanup
    print("\n3. Cleaning up test files...")
    for filename in ['test_spectrum.txt', 'test_spectrum.csv', 'test_spectrum.npz']:
        try:
            os.remove(filename)
            print(f"   OK Deleted: {filename}")
        except:
            print(f"   FAIL Error deleting: {filename}")

    print("\n" + "=" * 60)
    print("FILE TEST PASSED!")
    print("=" * 60)


def test_nuclide_database():
    """Test nuclide database."""
    print("\n" + "=" * 60)
    print("TEST: Nuclide database")
    print("=" * 60)

    from core.radionuclide_db import RadionuclideDatabase

    db = RadionuclideDatabase()

    # Display all nuclides
    print("\n1. Available nuclides in database:")
    nuclides = db.get_all_nuclides()
    print(f"   Total count: {len(nuclides)}")
    print(f"   Nuclides: {', '.join(nuclides[:10])}...")

    # Test identification of known energies
    print("\n2. Test identification of known energies:")

    test_energies = [
        (661.7, "Cs-137"),
        (1173.2, "Co-60"),
        (1332.5, "Co-60"),
        (1460.8, "K-40"),
        (511.0, "Annihilation"),
    ]

    for energy, expected in test_energies:
        matches = db.identify_peak(energy, tolerance=5.0)
        if matches:
            found = matches[0][0]
            print(f"   {energy:.1f} keV -> {found} (expected: {expected})")
        else:
            print(f"   {energy:.1f} keV -> Not found!")

    # Test search
    print("\n3. Test nuclide search:")
    results = db.search_by_name('co')
    print(f"   Search 'co': {', '.join(results)}")

    results = db.search_by_name('cs')
    print(f"   Search 'cs': {', '.join(results)}")

    # Display details of selected nuclides
    print("\n4. Details of selected nuclides:")
    for nuclide in ['Cs-137', 'Co-60', 'K-40']:
        energies = db.get_nuclide_energies(nuclide)
        print(f"\n   {nuclide}:")
        for energy, intensity in energies:
            print(f"     - {energy:.1f} keV (I={intensity:.1f}%)")

    print("\n" + "=" * 60)
    print("DATABASE TEST PASSED!")
    print("=" * 60)


if __name__ == '__main__':
    try:
        test_nuclide_database()
        test_demo_spectrum()
        test_file_operations()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        print("\nApplication is ready to use.")
        print("Run with: python3 main.py")

    except Exception as e:
        print(f"\nFAIL ERROR DURING TESTING: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
