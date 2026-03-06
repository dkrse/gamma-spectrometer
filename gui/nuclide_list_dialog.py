#!/usr/bin/env python3
"""
Nuclide list dialog.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QHeaderView, QAbstractItemView, QGroupBox, QDoubleSpinBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor


class NuclideListDialog(QDialog):
    """Dialog showing a list of all nuclides in the database."""

    def __init__(self, nuclide_db, spectrum_widget, parent=None):
        super().__init__(parent)
        self.nuclide_db = nuclide_db
        self.spectrum_widget = spectrum_widget
        self.selected_nuclide = None

        self.setWindowTitle('Select Radionuclide')
        self.resize(800, 600)

        self.setup_ui()
        self.populate_table()

    def setup_ui(self):
        """Create UI components."""
        layout = QVBoxLayout()

        # Title
        title = QLabel('Select radionuclide:')
        title.setStyleSheet('font-size: 14px; font-weight: bold; padding: 5px;')
        layout.addWidget(title)

        # Search filter group
        filter_group = QGroupBox('Filters')
        filter_layout = QVBoxLayout()

        # Search field by name
        search_layout = QHBoxLayout()
        search_label = QLabel('Name:')
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Enter symbol or name...')
        self.search_input.textChanged.connect(self.filter_table)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        filter_layout.addLayout(search_layout)

        # Search by energy range (from-to keV)
        energy_layout = QHBoxLayout()
        energy_layout.addWidget(QLabel('Energy:'))

        self.energy_from = QDoubleSpinBox()
        self.energy_from.setRange(0, 10000)
        self.energy_from.setSingleStep(10)
        self.energy_from.setDecimals(1)
        self.energy_from.setSuffix(' keV')
        self.energy_from.setSpecialValueText('Min')
        self.energy_from.setValue(0)
        self.energy_from.valueChanged.connect(self.filter_table)
        energy_layout.addWidget(self.energy_from)

        energy_layout.addWidget(QLabel('—'))

        self.energy_to = QDoubleSpinBox()
        self.energy_to.setRange(0, 10000)
        self.energy_to.setSingleStep(10)
        self.energy_to.setDecimals(1)
        self.energy_to.setSuffix(' keV')
        self.energy_to.setSpecialValueText('Max')
        self.energy_to.setValue(0)
        self.energy_to.valueChanged.connect(self.filter_table)
        energy_layout.addWidget(self.energy_to)

        btn_clear_energy = QPushButton('Clear')
        btn_clear_energy.clicked.connect(self.clear_energy_filter)
        energy_layout.addWidget(btn_clear_energy)

        filter_layout.addLayout(energy_layout)

        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)

        # Nuclide table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(['Symbol', 'Name', 'Half-life'])

        # Table settings
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSortingEnabled(True)

        # Stretch columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

        # Double-click or Enter to select
        self.table.cellDoubleClicked.connect(self.on_nuclide_selected)

        layout.addWidget(self.table)

        # Buttons
        button_layout = QHBoxLayout()

        self.btn_select = QPushButton('Show in plot')
        self.btn_select.setStyleSheet('background-color: #4CAF50; color: white; padding: 8px;')
        self.btn_select.clicked.connect(self.on_nuclide_selected)

        btn_cancel = QPushButton('Cancel')
        btn_cancel.setStyleSheet('background-color: #f44336; color: white; padding: 8px;')
        btn_cancel.clicked.connect(self.reject)

        button_layout.addWidget(self.btn_select)
        button_layout.addWidget(btn_cancel)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    def populate_table(self):
        """Fills the table with nuclide list."""
        nuclides = self.nuclide_db.get_all_nuclides()
        self.table.setRowCount(len(nuclides))

        for row, symbol in enumerate(nuclides):
            info = self.nuclide_db.get_nuclide_info(symbol)

            # Symbol
            symbol_item = QTableWidgetItem(symbol)
            symbol_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, symbol_item)

            # Name
            name_item = QTableWidgetItem(info['name'])
            self.table.setItem(row, 1, name_item)

            # Half-life
            half_life_item = QTableWidgetItem(info['half_life'])
            self.table.setItem(row, 2, half_life_item)

            # Alternating color (every other row)
            if row % 2 == 0:
                color = QColor(245, 245, 245)
                for col in range(3):
                    self.table.item(row, col).setBackground(color)

    def filter_table(self):
        """Filters the table by entered text and energy range."""
        search_text = self.search_input.text().lower()
        energy_min = self.energy_from.value()
        energy_max = self.energy_to.value()

        for row in range(self.table.rowCount()):
            # Filter by text (name)
            text_match = False
            if not search_text:
                text_match = True
            else:
                for col in range(self.table.columnCount()):
                    item = self.table.item(row, col)
                    if item and search_text in item.text().lower():
                        text_match = True
                        break

            # Filter by energy
            energy_match = True
            if energy_min > 0 or energy_max > 0:
                symbol = self.table.item(row, 0).text()
                energies = self.nuclide_db.get_nuclide_energies(symbol)

                # Check if nuclide has at least one energy in range
                energy_match = False
                for energy, intensity in energies:
                    if energy_min == 0 and energy_max == 0:
                        energy_match = True
                        break
                    elif energy_min > 0 and energy_max == 0:
                        if energy >= energy_min:
                            energy_match = True
                            break
                    elif energy_min == 0 and energy_max > 0:
                        if energy <= energy_max:
                            energy_match = True
                            break
                    else:
                        if energy_min <= energy <= energy_max:
                            energy_match = True
                            break

            # Show/hide row
            self.table.setRowHidden(row, not (text_match and energy_match))

    def clear_energy_filter(self):
        """Clears the energy filter."""
        self.energy_from.setValue(0)
        self.energy_to.setValue(0)
        self.filter_table()

    def on_nuclide_selected(self):
        """Handles nuclide selection."""
        selected_rows = self.table.selectedIndexes()
        if not selected_rows:
            return

        row = selected_rows[0].row()
        symbol = self.table.item(row, 0).text()

        # Get nuclide energies
        energies = self.nuclide_db.get_nuclide_energies(symbol)

        if energies:
            # Show reference lines in plot
            self.spectrum_widget.show_nuclide_reference_lines(symbol, energies)

            # Show info window with details
            self.show_nuclide_info(symbol, energies)

            self.selected_nuclide = symbol
            self.accept()

    def show_nuclide_info(self, nuclide, energies):
        """Shows information window about the nuclide."""
        from PyQt6.QtWidgets import QMessageBox

        info = self.nuclide_db.get_nuclide_info(nuclide)

        message = f"<b>Nuclide:</b> {nuclide}<br>"
        message += f"<b>Name:</b> {info['name']}<br>"
        message += f"<b>Half-life:</b> {info['half_life']}<br><br>"
        message += "<b>Characteristic energies:</b><br>"

        for energy, intensity in energies:
            message += f"&nbsp;&nbsp;- {energy:.1f} keV (intensity: {intensity:.1f}%)<br>"

        message += "<br><b>Purple lines</b> = reference energies of the nuclide<br>"
        message += 'To clear, use <b>"Reset view"</b>.'

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(f'Nuclide information: {nuclide}')
        msg_box.setTextFormat(Qt.TextFormat.RichText)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.exec()
