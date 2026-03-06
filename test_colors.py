#!/usr/bin/env python3
"""
Test improved dark mode colors.
"""

import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget,
                              QTableWidget, QTableWidgetItem, QPushButton,
                              QLabel, QLineEdit, QComboBox, QCheckBox,
                              QGroupBox, QHBoxLayout)
from gui.theme_manager import ThemeManager

class ColorTestWindow(QMainWindow):
    """Window for color testing."""

    def __init__(self):
        super().__init__()
        self.theme_manager = ThemeManager()
        self.dark_mode = False
        self.init_ui()

    def init_ui(self):
        """Initialize UI."""
        self.setWindowTitle('Test improved dark mode colors')
        self.setMinimumSize(800, 600)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Toggle button
        toggle_btn = QPushButton('Toggle dark/light mode')
        toggle_btn.clicked.connect(self.toggle_theme)
        layout.addWidget(toggle_btn)

        # Label
        label = QLabel('Test label - check text readability')
        layout.addWidget(label)

        # Input fields
        input_group = QGroupBox('Input fields')
        input_layout = QVBoxLayout()

        line_edit = QLineEdit('Test text in QLineEdit')
        input_layout.addWidget(line_edit)

        combo = QComboBox()
        combo.addItems(['Option 1', 'Option 2', 'Option 3'])
        input_layout.addWidget(combo)

        checkbox = QCheckBox('Test checkbox')
        checkbox.setChecked(True)
        input_layout.addWidget(checkbox)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # Table - main test
        table_label = QLabel('<b>Table - check white background and white text:</b>')
        layout.addWidget(table_label)

        table = QTableWidget(5, 3)
        table.setHorizontalHeaderLabels(['Column 1', 'Column 2', 'Column 3'])
        table.setAlternatingRowColors(True)

        # Fill table with test data
        for row in range(5):
            for col in range(3):
                item = QTableWidgetItem(f'Row {row+1}, Column {col+1}')
                table.setItem(row, col, item)

        layout.addWidget(table)

        # Info label
        info = QLabel(
            '<i>Check:</i><br>'
            'OK Text in table is readable<br>'
            'OK No white background with white text<br>'
            'OK All widgets have good contrast'
        )
        layout.addWidget(info)

        # Apply light mode at start
        self.setStyleSheet(self.theme_manager.get_light_stylesheet())

    def toggle_theme(self):
        """Toggle between dark and light mode."""
        self.dark_mode = not self.dark_mode

        if self.dark_mode:
            self.setStyleSheet(self.theme_manager.get_dark_stylesheet())
            print("OK Switched to dark mode")
        else:
            self.setStyleSheet(self.theme_manager.get_light_stylesheet())
            print("OK Switched to light mode")

def main():
    """Main function."""
    print("=" * 60)
    print("TEST IMPROVED DARK MODE COLORS")
    print("=" * 60)
    print("\nCheck:")
    print("1. Switch to dark mode")
    print("2. Verify that text in table is readable")
    print("3. Check that there is no white background with white text")
    print("4. Verify contrast of all widgets")
    print("=" * 60 + "\n")

    app = QApplication(sys.argv)
    window = ColorTestWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
