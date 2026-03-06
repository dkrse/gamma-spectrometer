"""
Dialog for displaying simple peak detection results.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTextEdit, QGroupBox, QScrollArea,
                              QWidget, QTableWidget, QTableWidgetItem, QHeaderView,
                              QSplitter, QAbstractItemView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor


class PeaksDialog(QDialog):
    """Dialog for displaying peak detection results with possible radionuclides."""

    def __init__(self, peaks, nuclide_db, spectrum_widget, parent=None):
        super().__init__(parent)
        self.peaks = peaks
        self.nuclide_db = nuclide_db
        self.spectrum_widget = spectrum_widget
        self.peak_matches = {}  # Dict: row -> [(nuclide, energy, intensity, diff), ...]
        self.init_ui()

    def init_ui(self):
        """Initialize UI."""
        self.setWindowTitle('Peak Detection Results')
        self.setMinimumSize(900, 700)

        layout = QVBoxLayout(self)

        # Header with summary
        summary_group = self.create_summary_section()
        layout.addWidget(summary_group)

        # Table with peaks and possible nuclides
        peaks_group = self.create_peaks_section()
        layout.addWidget(peaks_group)

        # Info note
        info_label = QLabel(
            'INFO: <b>Legend:</b><br>'
            '- <b>Delta</b> = Difference between measured energy and database value (keV). Smaller delta = better match.<br>'
            '- <b>I (intensity)</b> = Relative gamma emission intensity in % (probability that this gamma line will be emitted per decay). '
            'Higher intensity = stronger gamma line, should create a higher peak in the spectrum.<br>'
            '- For precise identification use the "Analyze spectrum (with identification)" button.'
        )
        info_label.setWordWrap(True)
        info_label.setTextFormat(Qt.TextFormat.RichText)
        info_label.setStyleSheet("padding: 10px; background-color: #e3f2fd; border-radius: 5px; font-size: 11px;")
        layout.addWidget(info_label)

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
        group = QGroupBox('Detection summary')
        layout = QVBoxLayout()

        # Statistics
        stats_label = QLabel(f"<b>Peaks found:</b> {len(self.peaks)}")
        stats_label.setStyleSheet("font-size: 14px; padding: 10px;")
        layout.addWidget(stats_label)

        group.setLayout(layout)
        return group

    def create_peaks_section(self):
        """Creates the section with peaks and possible nuclides."""
        group = QGroupBox('Found peaks and possible radionuclides')
        group.setStyleSheet("QGroupBox { font-weight: bold; color: #1976d2; }")
        layout = QVBoxLayout()

        # Table
        self.peaks_table = QTableWidget()
        self.peaks_table.setColumnCount(4)
        self.peaks_table.setHorizontalHeaderLabels([
            'Energy (keV)', 'Height', 'Possible radionuclides', 'Details'
        ])

        # Fill table
        sorted_peaks = sorted(self.peaks, key=lambda p: p['energy'])
        self.peaks_table.setRowCount(len(sorted_peaks))

        for row, peak in enumerate(sorted_peaks):
            energy = peak['energy']
            height = peak['height']

            # Column 1: Energy
            energy_item = QTableWidgetItem(f'{energy:.1f}')
            energy_item.setFont(QFont('Arial', 10, QFont.Weight.Bold))
            energy_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.peaks_table.setItem(row, 0, energy_item)

            # Column 2: Height
            height_item = QTableWidgetItem(f'{height:.0f}')
            height_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.peaks_table.setItem(row, 1, height_item)

            # Find possible radionuclides for this energy
            matches = self.nuclide_db.identify_peak(energy)

            # Save matches for this row
            self.peak_matches[row] = matches

            # Column 3: Possible radionuclides (max 3 best)
            if matches:
                top_matches = matches[:3]
                nuclides_str = ', '.join([m[0] for m in top_matches])
                nuclides_item = QTableWidgetItem(nuclides_str)

                # Color by number of matches
                if len(matches) == 1:
                    nuclides_item.setBackground(QColor(200, 255, 200))  # Green - exact match
                elif len(matches) <= 3:
                    nuclides_item.setBackground(QColor(255, 255, 200))  # Yellow - few options
                else:
                    nuclides_item.setBackground(QColor(255, 220, 200))  # Orange - many options

                self.peaks_table.setItem(row, 2, nuclides_item)

                # Column 4: Details (sorted by delta)
                details = []
                for i, (nuclide, db_energy, intensity, diff) in enumerate(top_matches[:3], 1):
                    details.append(
                        f"{i}. {nuclide}: {db_energy:.1f} keV "
                        f"(Delta: {diff:.1f} keV, I: {intensity:.1f}%)"
                    )
                if len(matches) > 3:
                    details.append(f'... +{len(matches)-3} more')

                details_str = '; '.join(details)
                details_item = QTableWidgetItem(details_str)
                details_item.setToolTip('Sorted by delta (best match first)')
                self.peaks_table.setItem(row, 3, details_item)
            else:
                # No match
                no_match_item = QTableWidgetItem('Unknown')
                no_match_item.setBackground(QColor(240, 240, 240))
                no_match_item.setForeground(QColor(150, 150, 150))
                self.peaks_table.setItem(row, 2, no_match_item)
                self.peaks_table.setItem(row, 3, QTableWidgetItem('No match in database'))

        # Column width settings
        header = self.peaks_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        # Alternating row colors
        self.peaks_table.setAlternatingRowColors(True)

        # Row selection settings
        self.peaks_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.peaks_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        # Connect click handler
        self.peaks_table.cellClicked.connect(self.on_peak_clicked)

        # Info label
        info_label = QLabel(
            'Green = exact match, Yellow = few options, Orange = many options, Gray = unknown peak\n'
            'Click row to highlight radionuclide in the plot'
        )
        info_label.setStyleSheet('font-size: 11px; color: #666; font-style: italic; padding: 5px;')
        layout.addWidget(info_label)

        layout.addWidget(self.peaks_table)

        group.setLayout(layout)
        return group

    def on_peak_clicked(self, row, column):
        """Handles click on a peak row - highlights radionuclide in the plot."""
        # Get matches for this row
        matches = self.peak_matches.get(row, [])

        if not matches:
            return

        # Take first (best) match
        nuclide, db_energy, intensity, diff = matches[0]

        # Get all energies of this nuclide
        energies = self.nuclide_db.get_nuclide_energies(nuclide)

        if energies:
            # Show reference lines in plot
            self.spectrum_widget.show_nuclide_reference_lines(nuclide, energies)

            # Update info text in status bar (if exists)
            if hasattr(self.parent(), 'statusBar'):
                self.parent().statusBar.showMessage(
                    f'Highlighted radionuclide: {nuclide} (energy: {db_energy:.1f} keV, intensity: {intensity:.1f}%)'
                )

    def copy_to_clipboard(self):
        """Copies results to clipboard."""
        from PyQt6.QtWidgets import QApplication

        text = "=== PEAK DETECTION RESULTS ===\n\n"
        text += f"Peaks found: {len(self.peaks)}\n\n"
        text += "PEAKS AND POSSIBLE RADIONUCLIDES:\n"
        text += "-" * 80 + "\n"

        for peak in sorted(self.peaks, key=lambda p: p['energy']):
            energy = peak['energy']
            height = peak['height']

            text += f"\nEnergy: {energy:.1f} keV (height: {height:.0f})\n"

            matches = self.nuclide_db.identify_peak(energy)
            if matches:
                text += f"  Possible radionuclides ({len(matches)}):\n"
                for nuclide, db_energy, intensity, diff in matches[:5]:
                    text += f"    - {nuclide}: {db_energy:.1f} keV (Delta: {diff:.1f} keV, I: {intensity:.1f}%)\n"
                if len(matches) > 5:
                    text += f"    ... +{len(matches)-5} more\n"
            else:
                text += "  No match in database\n"

        clipboard = QApplication.clipboard()
        clipboard.setText(text)

        # Show confirmation
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(self, 'Copied', 'Results have been copied to clipboard.')
