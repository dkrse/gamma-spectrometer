#!/usr/bin/env python3
"""
Test of spectrum time history.
"""

import sys
import numpy as np
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton
from PyQt6.QtCore import QTimer
from gui.time_spectrum_widget import TimeSpectrumWidget
import time

class TestWindow(QMainWindow):
    """Test window for time history."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Spectrum Time History Test')
        self.setMinimumSize(1000, 700)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Time spectrum widget
        self.time_widget = TimeSpectrumWidget()
        layout.addWidget(self.time_widget)

        # Control buttons
        btn_layout = QVBoxLayout()

        self.btn_start = QPushButton('Start simulation')
        self.btn_start.clicked.connect(self.start_simulation)
        btn_layout.addWidget(self.btn_start)

        self.btn_stop = QPushButton('Stop simulation')
        self.btn_stop.clicked.connect(self.stop_simulation)
        self.btn_stop.setEnabled(False)
        btn_layout.addWidget(self.btn_stop)

        btn_clear = QPushButton('Clear data')
        btn_clear.clicked.connect(self.time_widget.clear_data)
        btn_layout.addWidget(btn_clear)

        layout.addLayout(btn_layout)

        # Timer for simulation
        self.simulation_timer = QTimer()
        self.simulation_timer.timeout.connect(self.add_simulated_data)

        self.simulation_count = 0

    def start_simulation(self):
        """Starts the online mode simulation."""
        print("=" * 60)
        print("STARTING TIME HISTORY SIMULATION")
        print("=" * 60)

        self.simulation_count = 0
        self.simulation_timer.start(2000)  # Every 2 seconds
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

        print("Simulation started - adding new data every 2s")

    def stop_simulation(self):
        """Stops the simulation."""
        self.simulation_timer.stop()
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)

        print("\n" + "=" * 60)
        print("SIMULATION STOPPED")
        print(f"Total data points: {self.time_widget.get_data_count()}")
        print("=" * 60)

    def add_simulated_data(self):
        """Adds a simulated spectrum."""
        self.simulation_count += 1

        # Generate test spectrum with time-varying peaks
        n_channels = 1000
        energies = np.linspace(0, 3000, n_channels)

        # Background (exponential decay)
        background = 100 * np.exp(-energies / 500) + 10

        # Create spectrum
        spectrum = background.copy()

        # Add Gaussian peaks (intensity varies over time)
        time_factor = np.sin(self.simulation_count * 0.3) * 0.5 + 1.0  # 0.5 - 1.5

        peaks = [
            (661.7, 2000 * time_factor, 20),    # Cs-137 (varying intensity)
            (1173.2, 1000, 25),                 # Co-60
            (1332.5, 1000, 25),                 # Co-60
            (1460.8, 800, 30),                  # K-40
        ]

        for peak_energy, amplitude, width in peaks:
            peak = amplitude * np.exp(-((energies - peak_energy)**2) / (2 * width**2))
            spectrum += peak

        # Add Poisson noise
        spectrum = np.random.poisson(spectrum)

        # Add to time history
        self.time_widget.add_spectrum_data(energies, spectrum)

        # Print info
        data_count = self.time_widget.get_data_count()
        print(f"[{self.simulation_count:3d}] Spectrum added | "
              f"Total data points: {data_count:,} | "
              f"Time factor: {time_factor:.2f}")

def main():
    """Main function."""
    print("=" * 60)
    print("SPECTRUM TIME HISTORY TEST")
    print("=" * 60)
    print("\nThis test simulates online mode:")
    print("* A new spectrum is added every 2 seconds")
    print("* Graph shows X-axis = Energy (keV), Y-axis = Time")
    print("* Each count is displayed as a point")
    print("* You can zoom and pan along the X-axis")
    print("\nControls:")
    print("* Click 'Start simulation'")
    print("* Watch how points accumulate over time")
    print("* Cs-137 peak (661.7 keV) changes over time")
    print("=" * 60 + "\n")

    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
