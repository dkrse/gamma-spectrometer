
"""
Dialog for displaying radionuclide analysis results.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTextEdit, QGroupBox, QScrollArea,
                              QWidget, QTableWidget, QTableWidgetItem, QHeaderView,
                              QSplitter)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor


class ResultsDialog(QDialog):
    """Dialog for displaying radionuclide identification results."""

    def __init__(self, analysis_results, nuclide_db, spectrum_widget, parent=None):
        super().__init__(parent)
        self.analysis_results = analysis_results
        self.nuclide_db = nuclide_db
        self.spectrum_widget = spectrum_widget
        self.init_ui()

    def init_ui(self):
        """Initialize UI."""
        self.setWindowTitle('Radionuclide Analysis Results')
        self.setMinimumSize(900, 700)

        layout = QVBoxLayout(self)

        # Header with summary
        summary_group = self.create_summary_section()
        layout.addWidget(summary_group)

        # Splitter for found and not found
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Found radionuclides
        found_group = self.create_found_section()
        splitter.addWidget(found_group)

        # Not found radionuclides (expected but not found)
        not_found_group = self.create_not_found_section()
        splitter.addWidget(not_found_group)

        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter)

        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        btn_copy = QPushButton('Copy to clipboard')
        btn_copy.clicked.connect(self.copy_to_clipboard)
        buttons_layout.addWidget(btn_copy)

        btn_close = QPushButton('Close')
        btn_close.clicked.connect(self.accept)
        btn_close.setDefault(True)
        buttons_layout.addWidget(btn_close)

        layout.addLayout(buttons_layout)

    def create_summary_section(self):
        """Creates the summary section."""
        group = QGroupBox('Analysis summary')
        layout = QVBoxLayout()

        # Statistics
        stats_layout = QHBoxLayout()

        peaks_found = self.analysis_results.get('peaks_found', 0)
        nuclides_identified = self.analysis_results.get('nuclides_identified', 0)

        stats_label = QLabel(
            f"<b>Peaks found:</b> {peaks_found} | "
            f"<b>Identified radionuclides:</b> {nuclides_identified}"
        )
        stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        stats_layout.addWidget(stats_label)

        layout.addLayout(stats_layout)

        group.setLayout(layout)
        return group

    def create_found_section(self):
        """Creates the section with found radionuclides."""
        group = QGroupBox('Found radionuclides')
        group.setStyleSheet("QGroupBox { font-weight: bold; color: #2e7d32; }")
        layout = QVBoxLayout()

        # Table
        self.nuclides_table = QTableWidget()
        self.nuclides_table.setColumnCount(5)
        self.nuclides_table.setHorizontalHeaderLabels([
            'Radionuclide', 'Name', 'Confidence', 'Found energies', 'Details'
        ])

        # Get found nuclides
        identified_nuclides = self.analysis_results.get('nuclides', {})

        self.nuclides_table.setRowCount(len(identified_nuclides))

        # Connect click handler
        self.nuclides_table.cellClicked.connect(self.on_nuclide_clicked)

        # Nuclide name dictionary
        nuclide_names = {
            'K-40': 'Potassium-40',
            'Cs-137': 'Cesium-137',
            'Co-60': 'Cobalt-60',
            'Co-57': 'Cobalt-57',
            'Na-22': 'Sodium-22',
            'Am-241': 'Americium-241',
            'Ba-133': 'Barium-133',
            'Eu-152': 'Europium-152',
            'Mn-54': 'Manganese-54',
            'Zn-65': 'Zinc-65',
            'Bi-214': 'Bismuth-214 (radon series)',
            'Pb-214': 'Lead-214 (radon series)',
            'Ac-228': 'Actinium-228 (thorium series)',
            'Pb-212': 'Lead-212 (thorium series)',
            'Bi-212': 'Bismuth-212 (thorium series)',
            'Tl-208': 'Thallium-208 (thorium series)',
            'Ra-226': 'Radium-226 (uranium series)',
            'Rn-222': 'Radon-222 (uranium series)',
            'Pb-210': 'Lead-210 (uranium series)',
            'Th-232': 'Thorium-232',
            'Th-228': 'Thorium-228',
            'U-238': 'Uranium-238',
            'U-235': 'Uranium-235',
            'Ra-228': 'Radium-228',
            'Po-218': 'Polonium-218',
            'Pa-234m': 'Protactinium-234m',
        }

        row = 0
        for nuclide, peaks in sorted(identified_nuclides.items(),
                                     key=lambda x: len([p for p in x[1] if 'peak_energy' in p]),
                                     reverse=True):
            # Find confidence (it is the last entry)
            confidence = 50
            peak_list = [p for p in peaks if 'peak_energy' in p]

            if peaks and 'confidence' in peaks[-1]:
                confidence = peaks[-1]['confidence']

            # Column 1: Radionuclide
            item = QTableWidgetItem(nuclide)
            item.setFont(QFont('Arial', 10, QFont.Weight.Bold))
            if confidence > 80:
                item.setBackground(QColor(200, 255, 200))  # Light green
            elif confidence > 50:
                item.setBackground(QColor(255, 255, 200))  # Yellow
            else:
                item.setBackground(QColor(255, 220, 200))  # Orange
            self.nuclides_table.setItem(row, 0, item)

            # Column 2: Name
            name = nuclide_names.get(nuclide, '-')
            self.nuclides_table.setItem(row, 1, QTableWidgetItem(name))

            # Column 3: Confidence
            conf_item = QTableWidgetItem(f'{confidence:.0f}%')
            conf_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.nuclides_table.setItem(row, 2, conf_item)

            # Column 4: Energies
            energies_str = ', '.join([f"{p['peak_energy']:.1f} keV" for p in peak_list[:3]])
            if len(peak_list) > 3:
                energies_str += f' (+{len(peak_list)-3} more)'
            self.nuclides_table.setItem(row, 3, QTableWidgetItem(energies_str))

            # Column 5: Details
            details = []
            for peak in peak_list:
                details.append(
                    f"{peak['peak_energy']:.1f} keV "
                    f"(DB: {peak['db_energy']:.1f} keV, "
                    f"Delta: {peak['difference']:.1f} keV, "
                    f"I: {peak['intensity']:.1f}%)"
                )
            details_str = '; '.join(details)
            self.nuclides_table.setItem(row, 4, QTableWidgetItem(details_str))

            row += 1

        # Column width settings
        header = self.nuclides_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        # Alternating row colors
        self.nuclides_table.setAlternatingRowColors(True)

        # Info label
        info_label = QLabel('Click on a radionuclide to highlight it in the plot')
        info_label.setStyleSheet('font-size: 11px; color: #666; font-style: italic; padding: 5px;')
        layout.addWidget(info_label)

        layout.addWidget(self.nuclides_table)

        group.setLayout(layout)
        return group

    def create_not_found_section(self):
        """Creates the section with not found (expected) radionuclides."""
        group = QGroupBox('Not found radionuclides (common in background)')
        group.setStyleSheet("QGroupBox { font-weight: bold; color: #c62828; }")
        layout = QVBoxLayout()

        # List of common background radionuclides
        common_background = [
            ('K-40', 'Potassium-40', [1460.8]),
            ('Bi-214', 'Bismuth-214 (radon series)', [609.3, 1120.3, 1764.5]),
            ('Pb-214', 'Lead-214 (radon series)', [295.2, 351.9]),
            ('Tl-208', 'Thallium-208 (thorium series)', [583.2, 860.6, 2614.5]),
            ('Ac-228', 'Actinium-228 (thorium series)', [338.3, 911.2, 969.0]),
        ]

        # Find which were not found
        identified_nuclides = self.analysis_results.get('nuclides', {})
        not_found = []

        for nuclide, name, energies in common_background:
            if nuclide not in identified_nuclides:
                not_found.append((nuclide, name, energies))

        if not not_found:
            label = QLabel('All common radionuclides were found.')
            label.setStyleSheet("padding: 10px; font-style: italic; color: #666;")
            layout.addWidget(label)
        else:
            # Not found table
            table = QTableWidget()
            table.setColumnCount(3)
            table.setHorizontalHeaderLabels(['Radionuclide', 'Name', 'Expected energies'])
            table.setRowCount(len(not_found))

            for row, (nuclide, name, energies) in enumerate(not_found):
                # Radionuclide
                item = QTableWidgetItem(nuclide)
                item.setBackground(QColor(255, 200, 200))  # Light red
                table.setItem(row, 0, item)

                # Name
                table.setItem(row, 1, QTableWidgetItem(name))

                # Energies
                energies_str = ', '.join([f'{e:.1f} keV' for e in energies])
                table.setItem(row, 2, QTableWidgetItem(energies_str))

            # Column width settings
            header = table.horizontalHeader()
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

            table.setAlternatingRowColors(True)
            layout.addWidget(table)

            # Info note
            info_label = QLabel(
                'These radionuclides are common in natural background. '
                'If not found, it may be due to low activity, '
                'short measurement time, or they are not present in this environment.'
            )
            info_label.setWordWrap(True)
            info_label.setStyleSheet("padding: 10px; background-color: #fff3cd; border-radius: 5px; font-size: 11px;")
            layout.addWidget(info_label)

        group.setLayout(layout)
        return group

    def copy_to_clipboard(self):
        """Copies results to clipboard."""
        from PyQt6.QtWidgets import QApplication

        text = "=== RADIONUCLIDE ANALYSIS RESULTS ===\n\n"

        # Summary
        text += f"Peaks found: {self.analysis_results.get('peaks_found', 0)}\n"
        text += f"Identified radionuclides: {self.analysis_results.get('nuclides_identified', 0)}\n\n"

        # Found
        text += "FOUND RADIONUCLIDES:\n"
        text += "-" * 60 + "\n"

        identified_nuclides = self.analysis_results.get('nuclides', {})
        for nuclide, peaks in sorted(identified_nuclides.items()):
            peak_list = [p for p in peaks if 'peak_energy' in p]
            confidence = peaks[-1].get('confidence', 50) if peaks else 50

            text += f"\n{nuclide} - Confidence: {confidence:.0f}%\n"
            for peak in peak_list:
                text += (f"  {peak['peak_energy']:.1f} keV "
                        f"(DB: {peak['db_energy']:.1f} keV, "
                        f"Delta: {peak['difference']:.1f} keV, "
                        f"I: {peak['intensity']:.1f}%)\n")

        clipboard = QApplication.clipboard()
        clipboard.setText(text)

        # Show confirmation
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(self, 'Copied', 'Results have been copied to clipboard.')

    def on_nuclide_clicked(self, row, column):
        """
        Handler for clicking on a nuclide in the table.

        Args:
            row: Row index
            column: Column index
        """
        # Get nuclide name from first column
        nuclide_item = self.nuclides_table.item(row, 0)
        if nuclide_item is None:
            return

        nuclide_name = nuclide_item.text()

        # Get found peaks from analysis results
        identified_nuclides = self.analysis_results.get('nuclides', {})
        found_peaks = []

        if nuclide_name in identified_nuclides:
            peaks = identified_nuclides[nuclide_name]
            peak_list = [p for p in peaks if 'peak_energy' in p]
            found_peaks = [p['peak_energy'] for p in peak_list]

        # Get ALL expected peaks from database
        expected_peaks_db = self.nuclide_db.get_nuclide_energies(nuclide_name)
        expected_energies = [energy for energy, intensity in expected_peaks_db]

        if not expected_energies:
            return

        # Highlight in plot - send both found and expected
        if self.spectrum_widget:
            self.spectrum_widget.highlight_nuclide_with_expected(
                nuclide_name,
                found_peaks,
                expected_energies
            )

            # Show info
            from PyQt6.QtWidgets import QMessageBox

            info_text = f'Radionuclide {nuclide_name} has been highlighted in the plot.\n\n'
            info_text += f'Found peaks ({len(found_peaks)}): {", ".join([f"{e:.1f} keV" for e in found_peaks])}\n\n'
            info_text += f'Expected peaks ({len(expected_energies)}): {", ".join([f"{e:.1f} keV" for e in expected_energies])}\n\n'
            info_text += 'Orange = found, Yellow = expected but not found\n\n'
            info_text += 'To clear highlighting use the "Reset view" button.'

            QMessageBox.information(self, 'Highlighted', info_text)
