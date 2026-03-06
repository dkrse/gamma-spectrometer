#!/usr/bin/env python3
"""
RadiaCode Gamma Spectrometer Analyzer
Main application entry point.
"""

import sys
from PyQt6.QtWidgets import QApplication
from gui.main_window import MainWindow


def main():
    """Launches the application."""
    app = QApplication(sys.argv)
    app.setApplicationName('RadiaCode Analyzer')
    app.setOrganizationName('RadiaCode')

    # Create and show main window
    window = MainWindow()
    window.show()

    # Start event loop
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
