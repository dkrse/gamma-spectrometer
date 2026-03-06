#!/usr/bin/env python3
"""
Performance test with large spectrum.
"""

import sys
import numpy as np
from PyQt6.QtWidgets import QApplication
from gui.spectrum_widget import SpectrumWidget

def generate_large_spectrum(n_channels=20000):
    """Creates a large test spectrum."""
    # Simulated spectrum with multiple peaks
    energies = np.linspace(0, 3000, n_channels)

    # Background (exponential decay)
    background = 1000 * np.exp(-energies / 500) + 50

    # Add Gaussian peaks
    spectrum = background.copy()

    # Several peaks
    peaks = [
        (661.7, 5000, 20),    # Cs-137
        (1173.2, 3000, 25),   # Co-60
        (1332.5, 3000, 25),   # Co-60
        (1460.8, 2000, 30),   # K-40
        (511.0, 1500, 15),    # Annihilation
    ]

    for peak_energy, amplitude, width in peaks:
        # Gaussian peak
        peak = amplitude * np.exp(-((energies - peak_energy)**2) / (2 * width**2))
        spectrum += peak

    # Add noise
    noise = np.random.poisson(spectrum)

    return energies, noise

def main():
    """Main function."""
    print("=" * 60)
    print("PERFORMANCE TEST - Large spectrum")
    print("=" * 60)

    # Create application
    app = QApplication(sys.argv)

    # Create widget
    widget = SpectrumWidget()
    widget.setWindowTitle('Performance test - 20,000 channels')
    widget.resize(1200, 800)

    # Generate large spectrum
    print("\n[1/4] Generating large spectrum (20,000 channels)...")
    energies, counts = generate_large_spectrum(20000)
    print(f"  OK Generated: {len(energies)} points")
    print(f"  OK Max energy: {energies[-1]:.1f} keV")
    print(f"  OK Max counts: {np.max(counts)}")

    # Test without downsampling
    print("\n[2/4] Test WITHOUT downsampling...")
    widget.use_downsampling = False
    import time
    start = time.time()
    widget.plot_spectrum(energies, counts)
    elapsed = time.time() - start
    print(f"  OK Render time: {elapsed:.3f}s")

    # Test with downsampling
    print("\n[3/4] Test WITH downsampling...")
    widget.use_downsampling = True
    start = time.time()
    widget.plot_spectrum(energies, counts)
    elapsed_opt = time.time() - start
    print(f"  OK Render time: {elapsed_opt:.3f}s")

    # Results
    print("\n[4/4] Optimization results:")
    print(f"  - Original time: {elapsed:.3f}s")
    print(f"  - Optimized time: {elapsed_opt:.3f}s")
    speedup = elapsed / elapsed_opt if elapsed_opt > 0 else 0
    print(f"  - Speedup: {speedup:.1f}x")
    print(f"  - Improvement: {(1 - elapsed_opt/elapsed)*100:.1f}%")

    print("\n" + "=" * 60)
    print("Test complete! Application remains open for interaction testing.")
    print("Try zoom, pan and other tools.")
    print("=" * 60)

    # Show widget
    widget.show()

    # Start application
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
