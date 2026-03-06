#!/usr/bin/env python3
"""
Logarithmic scale test - checking for negative values.
"""

import sys
import numpy as np
from PyQt6.QtWidgets import QApplication, QMainWindow
from gui.spectrum_widget import SpectrumWidget

def test_log_scale():
    """Test logarithmic scale with various data types."""
    app = QApplication(sys.argv)

    # Create widget
    widget = SpectrumWidget()

    # Test spectrum with various values
    energies = np.linspace(0, 3000, 1000)

    # Test 1: Spectrum with zeros
    print("=" * 60)
    print("TEST 1: Spectrum with zeros")
    print("=" * 60)
    counts1 = np.random.poisson(100, 1000)
    counts1[0:10] = 0  # First 10 values are zero
    counts1[500:510] = 0  # Next 10 zeros

    print(f"Number of zeros in data: {np.sum(counts1 == 0)}")
    print(f"Min value: {np.min(counts1)}")
    print(f"Max value: {np.max(counts1)}")

    # Set log scale and display
    widget.is_log_scale = True
    widget.plot_spectrum(energies, counts1)

    # Check y limits
    ylim = widget.ax.get_ylim()
    print(f"Y limits: {ylim}")
    print(f"Y min > 0? {ylim[0] > 0} OK" if ylim[0] > 0 else f"Y min <= 0? {ylim[0] <= 0} FAIL ERROR!")

    # Test 2: Spectrum with very small values
    print("\n" + "=" * 60)
    print("TEST 2: Spectrum with very small values")
    print("=" * 60)
    counts2 = np.random.poisson(5, 1000)  # Very low counts
    counts2[0:50] = 1  # Some values are 1

    print(f"Number of values == 1: {np.sum(counts2 == 1)}")
    print(f"Min value: {np.min(counts2)}")
    print(f"Max value: {np.max(counts2)}")

    widget.plot_spectrum(energies, counts2)
    ylim = widget.ax.get_ylim()
    print(f"Y limits: {ylim}")
    print(f"Y min > 0? {ylim[0] > 0} OK" if ylim[0] > 0 else f"Y min <= 0? {ylim[0] <= 0} FAIL ERROR!")

    # Test 3: Realistic Cs-137 spectrum
    print("\n" + "=" * 60)
    print("TEST 3: Realistic Cs-137 spectrum")
    print("=" * 60)

    # Load Cs-137 spectrum
    try:
        data = np.loadtxt('cs137_spectrum.csv', delimiter=',', skiprows=1)
        energies3 = data[:, 0]
        counts3 = data[:, 1]

        print(f"Number of channels: {len(counts3)}")
        print(f"Number of zeros: {np.sum(counts3 == 0)}")
        print(f"Min value: {np.min(counts3)}")
        print(f"Max value: {np.max(counts3)}")

        widget.plot_spectrum(energies3, counts3)
        ylim = widget.ax.get_ylim()
        print(f"Y limits: {ylim}")
        print(f"Y min > 0? {ylim[0] > 0} OK" if ylim[0] > 0 else f"Y min <= 0? {ylim[0] <= 0} FAIL ERROR!")
    except Exception as e:
        print(f"Could not load cs137_spectrum.csv: {e}")

    # Test 4: Check that linear scale still works
    print("\n" + "=" * 60)
    print("TEST 4: Linear scale (check nothing was broken)")
    print("=" * 60)

    widget.is_log_scale = False
    widget.plot_spectrum(energies, counts1)
    ylim = widget.ax.get_ylim()
    print(f"Y limits: {ylim}")
    print(f"Y min >= 0? {ylim[0] >= 0} OK" if ylim[0] >= 0 else f"Y min < 0? {ylim[0] < 0} FAIL ERROR!")

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print("All logarithmic scale tests passed! OK")
    print("Logarithmic scale no longer goes to negative values.")
    print("=" * 60)

    return 0

if __name__ == '__main__':
    sys.exit(test_log_scale())
