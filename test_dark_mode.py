#!/usr/bin/env python3
"""
Dark mode test - verifies that the plot correctly switches between light and dark mode.
"""

import sys
import numpy as np
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from gui.spectrum_widget import SpectrumWidget

def generate_test_spectrum():
    """Creates a test spectrum."""
    energies = np.linspace(0, 3000, 1000)

    # Background
    background = 1000 * np.exp(-energies / 500) + 50

    # Gaussian peaks
    spectrum = background.copy()
    peaks = [
        (661.7, 5000, 20),    # Cs-137
        (1173.2, 3000, 25),   # Co-60
        (1332.5, 3000, 25),   # Co-60
    ]

    for peak_energy, amplitude, width in peaks:
        peak = amplitude * np.exp(-((energies - peak_energy)**2) / (2 * width**2))
        spectrum += peak

    noise = np.random.poisson(spectrum)

    return energies, noise

def main():
    """Main function."""
    print("=" * 60)
    print("DARK MODE TEST")
    print("=" * 60)

    app = QApplication(sys.argv)

    # Create widget
    widget = SpectrumWidget()
    widget.setWindowTitle('Dark mode test')
    widget.resize(1000, 600)

    # Load test spectrum
    print("\n[1/3] Loading test spectrum...")
    energies, counts = generate_test_spectrum()
    widget.plot_spectrum(energies, counts)
    print("  OK Spectrum loaded")

    # Show widget in light mode
    print("\n[2/3] Showing in light mode (3s)...")
    widget.set_dark_mode(False)
    widget.show()

    # Function to switch to dark mode
    def switch_to_dark():
        print("\n[3/3] Switching to dark mode...")
        widget.set_dark_mode(True)
        print("  OK Dark mode activated")
        print("\n" + "=" * 60)
        print("Test complete!")
        print("Plot should be in dark mode.")
        print("Close the window to exit.")
        print("=" * 60)

    # Switch to dark mode after 3 seconds
    QTimer.singleShot(3000, switch_to_dark)

    # Start application
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
