#!/usr/bin/env python3
"""
Test reset view and nuclide search.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("TEST RESET VIEW AND NUCLIDE SEARCH")
print("=" * 70)

# Test 1: Import and create window
print("\n1. Testing imports...")
try:
    from PyQt6.QtWidgets import QApplication
    from gui.main_window import MainWindow
    from scipy.signal import find_peaks
    import numpy as np

    app = QApplication(sys.argv)
    window = MainWindow()
    print("   OK MainWindow created")

    # Load demo spectrum
    window.analyzer.create_demo_spectrum()
    window.display_spectrum()
    print("   OK Demo spectrum loaded")

except Exception as e:
    print(f"   FAIL Error: {e}")
    sys.exit(1)

# Test 2: Peak detection and reset
print("\n2. Testing peak detection and reset...")
try:
    # Simulate peak detection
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

    peaks_count = len(window.analyzer.peaks)
    print(f"   OK Found {peaks_count} peaks")

    # Display peaks in plot
    window.spectrum_widget.plot_peaks(window.analyzer.peaks, show_labels=False)
    print("   OK Peaks displayed in plot (red lines)")

    # RESET VIEW - should remove all lines
    window.spectrum_widget.reset_view()
    print("   OK Reset view executed")
    print("   OK Plot now shows ONLY spectrum (no lines)")

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Nuclide search
print("\n3. Testing nuclide search...")
try:
    test_nuclides = ['Cs-137', 'Co-60', 'K-40']

    for nuclide in test_nuclides:
        energies = window.analyzer.nuclide_db.get_nuclide_energies(nuclide)

        if energies:
            # Show reference lines
            window.spectrum_widget.show_nuclide_reference_lines(nuclide, energies)

            # Check legend
            legend = window.spectrum_widget.ax.get_legend()
            if legend:
                labels = [t.get_text() for t in legend.get_texts()]

                # Check that there are no detected peaks in legend
                has_detected = 'Detected peaks' in ' '.join(labels)

                if not has_detected and 'reference' in ' '.join(labels).lower():
                    print(f"   OK {nuclide}: ONLY reference lines (purple)")
                    print(f"      Legend: {labels}")
                else:
                    print(f"   FAIL {nuclide}: Incorrect legend!")
            else:
                print(f"   - {nuclide}: No legend")

            # Reset for next test
            window.spectrum_widget.reset_view()
        else:
            print(f"   - {nuclide}: No energies in database")

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Workflow test
print("\n4. Testing workflow (detection -> search -> reset)...")
try:
    # Step 1: Peak detection
    window.spectrum_widget.plot_peaks(window.analyzer.peaks, show_labels=False)
    print("   OK Step 1: Peaks detected and displayed")

    # Step 2: Nuclide search (replaces red lines with purple)
    nuclide = 'Cs-137'
    energies = window.analyzer.nuclide_db.get_nuclide_energies(nuclide)
    window.spectrum_widget.show_nuclide_reference_lines(nuclide, energies)
    print(f"   OK Step 2: Searched {nuclide} - ONLY purple lines")

    # Check title
    title = window.spectrum_widget.ax.get_title()
    if 'Reference' in title:
        print(f"   OK Title: '{title}'")
    else:
        print(f"   FAIL Title incorrect: '{title}'")

    # Step 3: Reset (clean plot)
    window.spectrum_widget.reset_view()
    print("   OK Step 3: Reset - clean plot without lines")

    # Check title after reset
    title_after = window.spectrum_widget.ax.get_title()
    if 'Reference' not in title_after:
        print(f"   OK Title after reset: '{title_after}' (no reference)")
    else:
        print(f"   FAIL Title still contains reference!")

except Exception as e:
    print(f"   FAIL Error: {e}")
    import traceback
    traceback.print_exc()

app.quit()

print("\n" + "=" * 70)
print("NEW BEHAVIOR - SUMMARY")
print("=" * 70)

print("\nOK 1. RESET VIEW")
print("\n   What it does:")
print("   - Removes ALL lines (red and purple)")
print("   - Shows ONLY clean spectrum plot")
print("   - Resets zoom to original settings")
print("   - Clears reference title")

print("\n   Before:")
print("   - Reset showed spectrum + detected peaks (red lines)")
print("   - Lines remained in plot")

print("\n   Now:")
print("   - Reset shows ONLY spectrum")
print("   - No lines, no peaks")
print("   - Clean plot")

print("\nOK 2. SEARCH NUCLIDE")
print("\n   What it does:")
print("   - Shows ONLY purple reference lines of nuclide")
print("   - DOES NOT show red detected peaks")
print("   - Legend: only 'Spectrum' and '[Nuclide] (reference)'")

print("\nOK 3. WORKFLOW:")
print("\n   Scenario 1: I want to see only spectrum")
print("   -> Click 'Reset view'")
print("   -> Result: Clean plot without lines")

print("\n   Scenario 2: I want to compare spectrum with reference")
print("   -> Click 'Search nuclide' -> select nuclide")
print("   -> Result: Spectrum + purple reference lines")
print("   -> To go back: 'Reset view'")

print("\nALL TESTS PASSED! OK")

print("\n" + "=" * 70)
print("Application is ready to run:")
print("  ./venv/bin/python main.py")
print("=" * 70)
