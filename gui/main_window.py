"""
Main application window for gamma spectrometry.
"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QPushButton, QLabel, QTextEdit, QFileDialog,
                              QGroupBox, QSlider, QCheckBox, QComboBox,
                              QMessageBox, QInputDialog, QSplitter, QStatusBar,
                              QDialog, QTabWidget)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction
import sys
import os
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.spectrum_widget import SpectrumWidget
from gui.time_spectrum_widget import TimeSpectrumWidget
from gui.peaks_dialog import PeaksDialog
from gui.nuclide_list_dialog import NuclideListDialog
from gui.settings_dialog import SettingsDialog, SettingsManager
from gui.theme_manager import ThemeManager
from core.spectrum_analyzer import SpectrumAnalyzer
import matplotlib.pyplot as plt


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()

        # Load settings
        self.settings_manager = SettingsManager()

        self.analyzer = SpectrumAnalyzer()
        self.device = None

        # Online mode
        self.online_mode = False
        self.online_timer = QTimer()
        self.online_timer.timeout.connect(self.update_online_data)
        self.refresh_interval = self.settings_manager.get('default_refresh_interval', 10000)

        # Current radiation values
        self.current_cpm = 0.0
        self.current_usv_h = 0.0
        self.current_total_count = 0
        self.current_temperature = 0.0

        # Online mode - measurement time
        self.online_start_time = None
        self.online_elapsed_seconds = 0

        # Data for info dialog
        self.current_stats_text = 'No data'
        self.current_results_text = ''

        # Dark mode
        self.dark_mode = False
        self.theme_manager = ThemeManager()

        self.init_ui()
        self.apply_settings()

    def init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle('RadiaCode Gamma Spectrometer Analyzer')
        self.setGeometry(100, 100, 1400, 900)
        self.setMinimumSize(1000, 600)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)

        # Splitter to divide into plot and info panel
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left side - plot
        left_panel = self.create_spectrum_panel()
        splitter.addWidget(left_panel)

        # Right side - controls and info
        right_panel = self.create_control_panel()
        splitter.addWidget(right_panel)

        # Set proportions
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter)

        # Menu bar
        self.create_menu_bar()

        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage('Ready')

    def create_menu_bar(self):
        """Create menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu('&File')

        open_file_action = QAction('&Open file...', self)
        open_file_action.setShortcut('Ctrl+O')
        open_file_action.triggered.connect(self.load_from_file)
        file_menu.addAction(open_file_action)

        demo_action = QAction('Load &demo spectrum', self)
        demo_action.triggered.connect(self.load_demo_spectrum)
        file_menu.addAction(demo_action)

        file_menu.addSeparator()

        save_file_action = QAction('&Save spectrum...', self)
        save_file_action.setShortcut('Ctrl+S')
        save_file_action.triggered.connect(self.save_to_file)
        file_menu.addAction(save_file_action)

        file_menu.addSeparator()

        export_plot_action = QAction('Export &plot...', self)
        export_plot_action.triggered.connect(self.export_plot)
        file_menu.addAction(export_plot_action)

        export_report_action = QAction('Export &report...', self)
        export_report_action.triggered.connect(self.export_report)
        file_menu.addAction(export_report_action)

        file_menu.addSeparator()

        # Time history submenu
        time_menu = file_menu.addMenu('⏱️ Time History')

        save_time_csv_action = QAction('Save time history to CSV...', self)
        save_time_csv_action.triggered.connect(self.save_time_history_csv)
        time_menu.addAction(save_time_csv_action)

        load_time_csv_action = QAction('Load time history from CSV...', self)
        load_time_csv_action.triggered.connect(self.load_time_history_csv)
        time_menu.addAction(load_time_csv_action)

        file_menu.addSeparator()

        exit_action = QAction('E&xit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Device menu
        device_menu = menubar.addMenu('&Device')

        connect_action = QAction('&Connect RadiaCode', self)
        connect_action.triggered.connect(self.connect_device)
        device_menu.addAction(connect_action)

        load_spectrum_action = QAction('&Load spectrum', self)
        load_spectrum_action.triggered.connect(self.load_from_device)
        device_menu.addAction(load_spectrum_action)

        device_menu.addSeparator()

        reset_spectrum_action = QAction('&Reset spectrum in device', self)
        reset_spectrum_action.triggered.connect(self.reset_device_spectrum)
        device_menu.addAction(reset_spectrum_action)

        # View menu
        view_menu = menubar.addMenu('&View')

        self.log_scale_action = QAction('&Logarithmic scale', self)
        self.log_scale_action.setCheckable(True)
        self.log_scale_action.setChecked(True)
        self.log_scale_action.triggered.connect(self.toggle_log_scale)
        view_menu.addAction(self.log_scale_action)

        self.show_peaks_action = QAction('Show &peaks', self)
        self.show_peaks_action.setCheckable(True)
        self.show_peaks_action.setChecked(True)
        self.show_peaks_action.triggered.connect(self.toggle_peaks)
        view_menu.addAction(self.show_peaks_action)

        self.show_labels_action = QAction('Show &labels', self)
        self.show_labels_action.setCheckable(True)
        self.show_labels_action.setChecked(True)
        self.show_labels_action.triggered.connect(self.toggle_labels)
        view_menu.addAction(self.show_labels_action)

        view_menu.addSeparator()

        self.x_axis_kev_action = QAction('X-axis: &keV', self)
        self.x_axis_kev_action.setCheckable(True)
        self.x_axis_kev_action.setChecked(True)
        self.x_axis_kev_action.triggered.connect(lambda: self.set_x_axis_unit('keV'))
        view_menu.addAction(self.x_axis_kev_action)

        self.x_axis_channels_action = QAction('X-axis: &Channels', self)
        self.x_axis_channels_action.setCheckable(True)
        self.x_axis_channels_action.setChecked(False)
        self.x_axis_channels_action.triggered.connect(lambda: self.set_x_axis_unit('channels'))
        view_menu.addAction(self.x_axis_channels_action)

        view_menu.addSeparator()

        add_marker_action = QAction('Add &marker', self)
        add_marker_action.triggered.connect(self.add_manual_marker)
        view_menu.addAction(add_marker_action)

        search_nuclide_action = QAction('Search &nuclide', self)
        search_nuclide_action.triggered.connect(self.search_nuclide)
        view_menu.addAction(search_nuclide_action)

        view_menu.addSeparator()

        show_info_action = QAction('Show &information', self)
        show_info_action.setShortcut('Ctrl+I')
        show_info_action.triggered.connect(self.show_info_dialog)
        view_menu.addAction(show_info_action)

        view_menu.addSeparator()

        # Dark mode toggle
        self.dark_mode_action = QAction('🌙 &Dark mode', self)
        self.dark_mode_action.setCheckable(True)
        self.dark_mode_action.setShortcut('Ctrl+D')
        self.dark_mode_action.triggered.connect(self.toggle_dark_mode)
        view_menu.addAction(self.dark_mode_action)

        # Settings menu
        settings_menu = menubar.addMenu('&Settings')

        settings_action = QAction('&Settings...', self)
        settings_action.setShortcut('Ctrl+,')
        settings_action.triggered.connect(self.show_settings)
        settings_menu.addAction(settings_action)

        # Help menu
        help_menu = menubar.addMenu('&Help')

        about_action = QAction('&About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_spectrum_panel(self):
        """Create spectrum panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)

        # QTabWidget for switching between spectrum and time history
        self.spectrum_tabs = QTabWidget()

        # Tab 1: Classic spectrum
        self.spectrum_widget = SpectrumWidget()
        self.spectrum_tabs.addTab(self.spectrum_widget, '📊 Spectrum')

        # Tab 2: Time history
        self.time_spectrum_widget = TimeSpectrumWidget(self.analyzer.nuclide_db)
        self.spectrum_tabs.addTab(self.time_spectrum_widget, '⏱️ Time History')

        layout.addWidget(self.spectrum_tabs)

        return panel

    def create_control_panel(self):
        """Create control panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Online mode group
        online_group = QGroupBox('Online mode')
        online_layout = QVBoxLayout()

        # Start/stop button
        self.btn_online = QPushButton('▶ Start online mode')
        self.btn_online.clicked.connect(self.toggle_online_mode)
        self.btn_online.setStyleSheet('QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }')
        online_layout.addWidget(self.btn_online)

        # Refresh interval selector
        refresh_layout = QHBoxLayout()
        refresh_layout.addWidget(QLabel('Refresh:'))

        self.refresh_combo = QComboBox()
        self.refresh_combo.addItem('5 seconds', 5000)
        self.refresh_combo.addItem('10 seconds', 10000)
        self.refresh_combo.addItem('30 seconds', 30000)
        # Index will be set in apply_settings()
        self.refresh_combo.currentIndexChanged.connect(self.change_refresh_interval)
        refresh_layout.addWidget(self.refresh_combo)

        online_layout.addLayout(refresh_layout)

        online_group.setLayout(online_layout)
        layout.addWidget(online_group)

        # Peak detection group
        analysis_group = QGroupBox('Peak detection')
        analysis_layout = QVBoxLayout()

        # Sensitivity slider
        sensitivity_layout = QVBoxLayout()
        sensitivity_layout.addWidget(QLabel('Peak detection sensitivity:'))
        self.sensitivity_slider = QSlider(Qt.Orientation.Horizontal)
        self.sensitivity_slider.setMinimum(0)
        self.sensitivity_slider.setMaximum(100)
        self.sensitivity_slider.setValue(50)
        self.sensitivity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.sensitivity_slider.setTickInterval(10)
        self.sensitivity_label = QLabel('50%')
        self.sensitivity_slider.valueChanged.connect(
            lambda v: self.sensitivity_label.setText(f'{v}%'))
        sensitivity_layout.addWidget(self.sensitivity_slider)
        sensitivity_layout.addWidget(self.sensitivity_label)
        analysis_layout.addLayout(sensitivity_layout)

        # Peak detection button
        btn_find_peaks = QPushButton('🔍 Find peaks')
        btn_find_peaks.clicked.connect(self.find_peaks_only)
        btn_find_peaks.setStyleSheet('QPushButton { background-color: #2196F3; color: white; font-weight: bold; padding: 10px; }')
        btn_find_peaks.setToolTip('Find and display all peaks with possible radionuclides')
        analysis_layout.addWidget(btn_find_peaks)

        analysis_group.setLayout(analysis_layout)
        layout.addWidget(analysis_group)

        # Background subtraction group
        background_group = QGroupBox('Background subtraction')
        background_layout = QVBoxLayout()

        # Load background button
        btn_load_background = QPushButton('📁 Load background')
        btn_load_background.clicked.connect(self.load_background)
        btn_load_background.setToolTip('Load background spectrum from file')
        background_layout.addWidget(btn_load_background)

        # Checkbox to enable/disable subtraction
        self.subtract_bg_checkbox = QCheckBox('Subtract background')
        self.subtract_bg_checkbox.setEnabled(False)
        self.subtract_bg_checkbox.stateChanged.connect(self.toggle_background_subtraction)
        background_layout.addWidget(self.subtract_bg_checkbox)

        # Checkbox to show overlay
        self.show_background_checkbox = QCheckBox('Show background')
        self.show_background_checkbox.setEnabled(False)
        self.show_background_checkbox.stateChanged.connect(self.toggle_background_overlay)
        background_layout.addWidget(self.show_background_checkbox)

        # Clear background button
        btn_clear_background = QPushButton('Clear background')
        btn_clear_background.clicked.connect(self.clear_background)
        background_layout.addWidget(btn_clear_background)

        # Info label
        self.background_info_label = QLabel('No background')
        self.background_info_label.setStyleSheet('font-size: 9px; color: #666; font-style: italic;')
        self.background_info_label.setWordWrap(True)
        background_layout.addWidget(self.background_info_label)

        background_group.setLayout(background_layout)
        layout.addWidget(background_group)

        # Display group
        view_group = QGroupBox('Plot display')
        view_layout = QVBoxLayout()

        # Log/linear scale toggle
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel('Y-axis scale:'))
        self.scale_combo = QComboBox()
        self.scale_combo.addItems(['Logarithmic', 'Linear'])
        self.scale_combo.currentIndexChanged.connect(self.change_scale)
        scale_layout.addWidget(self.scale_combo)
        view_layout.addLayout(scale_layout)

        # Zoom info
        zoom_info = QLabel('💡 Zoom: mouse wheel')
        zoom_info.setStyleSheet('font-size: 10px; color: #666; font-style: italic;')
        view_layout.addWidget(zoom_info)

        # Reset button
        btn_reset = QPushButton('🔄 Reset view')
        btn_reset.clicked.connect(self.reset_view)
        btn_reset.setToolTip('Reset plot to original settings')
        view_layout.addWidget(btn_reset)

        view_group.setLayout(view_layout)
        layout.addWidget(view_group)

        # Nuclide search group
        nuclide_group = QGroupBox('Quick search')
        nuclide_layout = QVBoxLayout()

        # Nuclide search button
        btn_search_nuclide = QPushButton('🔍 Search nuclide')
        btn_search_nuclide.clicked.connect(self.search_nuclide)
        btn_search_nuclide.setStyleSheet('QPushButton { background-color: #FF9800; color: white; font-weight: bold; padding: 10px; }')
        btn_search_nuclide.setToolTip('Search radionuclide and display its reference lines')
        nuclide_layout.addWidget(btn_search_nuclide)

        # Info label
        nuclide_info = QLabel('💡 Quick access to nuclide database')
        nuclide_info.setStyleSheet('font-size: 9px; color: #666; font-style: italic;')
        nuclide_info.setWordWrap(True)
        nuclide_layout.addWidget(nuclide_info)

        nuclide_group.setLayout(nuclide_layout)
        layout.addWidget(nuclide_group)

        layout.addStretch()

        return panel

    def connect_device(self):
        """Connect to RadiaCode device."""
        try:
            import radiacode
            self.statusBar.showMessage('Connecting to RadiaCode...')

            # Attempt connection with longer timeout
            self.device = radiacode.RadiaCode()

            # Test communication - try to read basic info
            try:
                fw_version = self.device.fw_version()
                serial = self.device.serial_number()
                QMessageBox.information(
                    self,
                    'Success',
                    f'RadiaCode connection successful!\n\n'
                    f'Serial number: {serial}\n'
                    f'Firmware: {fw_version}'
                )
                self.statusBar.showMessage(f'Connected to RadiaCode (S/N: {serial})')
            except Exception as test_e:
                # Even if test fails, device may be connected
                QMessageBox.warning(
                    self,
                    'Warning',
                    f'Device connected, but communication is unstable:\n{str(test_e)}\n\n'
                    f'Try disconnecting and reconnecting the USB cable.'
                )
                self.statusBar.showMessage('Connected to RadiaCode (unstable communication)')

        except ImportError:
            QMessageBox.warning(self, 'Error', 'radiacode library is not installed.\nRun: pip install radiacode')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Failed to connect to device:\n{str(e)}\n\nTry:\n- Disconnect and reconnect USB\n- Restart device\n- Check USB permissions (sudo)')

    def load_from_device(self):
        """Load spectrum from RadiaCode device."""
        if self.device is None:
            self.connect_device()

        if self.device is None:
            return

        try:
            self.statusBar.showMessage('Loading spectrum from RadiaCode... (may take a few seconds)')

            # Load spectrum with retry mechanism
            if self.analyzer.load_spectrum_from_device(self.device, max_retries=3):
                self.display_spectrum()
                self.update_statistics()

                # For offline load, show only total count (not CPM/µSv/h)
                if self.analyzer.spectrum_data is not None:
                    total = int(np.sum(self.analyzer.spectrum_data))
                    self.spectrum_widget.update_radiation_display(0, 0, total_count=total, elapsed_seconds=None)

                self.statusBar.showMessage('Spectrum loaded from RadiaCode')
                QMessageBox.information(
                    self,
                    'Success',
                    'Spectrum was successfully loaded from RadiaCode device.'
                )
            else:
                QMessageBox.warning(
                    self,
                    'Error',
                    'Failed to load spectrum from RadiaCode.\n\n'
                    'Possible solutions:\n'
                    '1. Disconnect and reconnect USB cable\n'
                    '2. Restart RadiaCode device\n'
                    '3. Try turning Bluetooth off and on (if using BT)\n'
                    '4. Check USB permissions (Linux: sudo usermod -a -G dialout $USER)'
                )
                self.statusBar.showMessage('Error loading spectrum')

        except Exception as e:
            QMessageBox.warning(
                self,
                'Error',
                f'Unexpected error loading spectrum:\n{str(e)}\n\n'
                f'Try restarting the application and device.'
            )
            self.statusBar.showMessage('Error loading')

    def load_from_file(self):
        """Load spectrum from file."""
        filename, _ = QFileDialog.getOpenFileName(
            self, 'Open spectrum',
            '', 'All files (*.txt *.csv *.npz);;Text files (*.txt);;CSV files (*.csv);;NumPy files (*.npz)')

        if filename:
            self.statusBar.showMessage('Loading file...')
            if self.analyzer.load_spectrum_from_file(filename):
                self.display_spectrum()
                self.update_statistics()

                # For offline load, show only total count (not CPM/µSv/h)
                if self.analyzer.spectrum_data is not None:
                    total = int(np.sum(self.analyzer.spectrum_data))
                    self.spectrum_widget.update_radiation_display(0, 0, total_count=total, elapsed_seconds=None)

                self.statusBar.showMessage(f'Loaded: {os.path.basename(filename)}')
            else:
                QMessageBox.warning(self, 'Error', 'Failed to load file')
                self.statusBar.showMessage('Error loading file')

    def save_to_file(self):
        """Save spectrum to file."""
        if self.analyzer.spectrum_data is None:
            QMessageBox.warning(self, 'Error', 'No spectrum loaded')
            return

        filename, _ = QFileDialog.getSaveFileName(
            self, 'Save spectrum',
            '', 'Text files (*.txt);;CSV files (*.csv);;NumPy files (*.npz)')

        if filename:
            # Save with metadata (default)
            if self.analyzer.save_spectrum_to_file(filename, include_metadata=True):
                self.statusBar.showMessage(f'Saved: {os.path.basename(filename)}')
                QMessageBox.information(
                    self,
                    'Success',
                    f'Spectrum was successfully saved to:\n{os.path.basename(filename)}'
                )
            else:
                QMessageBox.warning(self, 'Error', 'Failed to save file')

    def load_demo_spectrum(self):
        """Load demo spectrum for testing."""
        self.statusBar.showMessage('Generating demo spectrum...')
        self.analyzer.create_demo_spectrum()
        self.display_spectrum()
        self.update_statistics()

        # For offline load, show only total count (not CPM/µSv/h)
        if self.analyzer.spectrum_data is not None:
            total = int(np.sum(self.analyzer.spectrum_data))
            self.spectrum_widget.update_radiation_display(0, 0, total_count=total, elapsed_seconds=None)

        self.current_results_text = 'Demo spectrum loaded.\n\nContains:\n- Cs-137 (661.7 keV)\n- Co-60 (1173.2, 1332.5 keV)\n- K-40 (1460.8 keV)\n- Annihilation (511 keV)'
        self.statusBar.showMessage('Demo spectrum loaded')

    def display_spectrum(self):
        """Display spectrum in plot."""
        if self.analyzer.spectrum_data is not None:
            self.spectrum_widget.plot_spectrum(
                self.analyzer.energies,
                self.analyzer.spectrum_data
            )

    def update_statistics(self):
        """Update statistics (save to variable)."""
        stats = self.analyzer.get_spectrum_statistics()
        if stats:
            text = f"Total counts: {stats['total_counts']:.0f}\n"
            text += f"Maximum: {stats['max_counts']:.0f}\n"
            text += f"Average: {stats['mean_counts']:.1f}\n"
            text += f"Energy range: {stats['energy_range'][0]:.1f} - {stats['energy_range'][1]:.1f} keV\n"
            text += f"Channels: {stats['channels']}"
            self.current_stats_text = text
        else:
            self.current_stats_text = 'No data'

    def add_manual_marker(self):
        """Add manual marker."""
        energy, ok = QInputDialog.getDouble(
            self, 'Add marker',
            'Enter energy (keV):',
            661.7, 0, 3000, 1)

        if ok:
            label, ok2 = QInputDialog.getText(
                self, 'Add marker',
                'Enter label (optional):')

            if ok2:
                self.spectrum_widget.add_manual_marker(energy, label)

    def search_nuclide(self):
        """Search nuclide in database and display reference lines."""
        # Check if spectrum is loaded
        if self.analyzer.spectrum_data is None:
            QMessageBox.warning(
                self,
                'Error',
                'Please load a spectrum first!\n\n'
                'Reference lines will only be shown if you have a spectrum loaded.'
            )
            return

        # Open modal window with nuclide selection
        dialog = NuclideListDialog(self.analyzer.nuclide_db, self.spectrum_widget, self)
        if dialog.exec():
            # Nuclide successfully selected
            nuclide = dialog.selected_nuclide
            if nuclide:
                self.statusBar.showMessage(f'Reference lines displayed for {nuclide}')

    def export_plot(self):
        """Export plot to file."""
        filename, _ = QFileDialog.getSaveFileName(
            self, 'Export plot',
            '', 'PNG images (*.png);;PDF files (*.pdf);;SVG files (*.svg)')

        if filename:
            if self.spectrum_widget.export_plot(filename):
                self.statusBar.showMessage(f'Plot exported: {os.path.basename(filename)}')
            else:
                QMessageBox.warning(self, 'Error', 'Failed to export plot')

    def export_report(self):
        """Export text report."""
        if not self.current_results_text:
            QMessageBox.warning(self, 'Error', 'No results to export')
            return

        filename, _ = QFileDialog.getSaveFileName(
            self, 'Export report',
            '', 'Text files (*.txt)')

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.current_results_text)
                self.statusBar.showMessage(f'Report exported: {os.path.basename(filename)}')
            except Exception as e:
                QMessageBox.warning(self, 'Error', f'Failed to save report:\n{str(e)}')

    def save_time_history_csv(self):
        """Save time history to CSV."""
        self.time_spectrum_widget.save_to_csv()

    def load_time_history_csv(self):
        """Load time history from CSV."""
        self.time_spectrum_widget.load_from_csv()

    def change_scale(self, index):
        """Change Y-axis scale according to selection."""
        is_log = (index == 0)  # 0 = Logarithmic, 1 = Linear
        self.spectrum_widget.set_log_scale(is_log)
        # Update menu action as well
        self.log_scale_action.setChecked(is_log)

    def toggle_log_scale(self):
        """Toggle logarithmic scale from menu."""
        self.spectrum_widget.set_log_scale(self.log_scale_action.isChecked())
        # Update combo box as well
        self.scale_combo.setCurrentIndex(0 if self.log_scale_action.isChecked() else 1)

    def toggle_peaks(self):
        """Toggle peak display."""
        self.spectrum_widget.toggle_peaks(self.show_peaks_action.isChecked())
        if self.analyzer.peaks:
            self.spectrum_widget.plot_spectrum(
                self.analyzer.energies,
                self.analyzer.spectrum_data
            )
            if self.show_peaks_action.isChecked():
                self.spectrum_widget.plot_peaks(self.analyzer.peaks, self.show_labels_action.isChecked())

    def toggle_labels(self):
        """Toggle label display."""
        self.spectrum_widget.toggle_labels(self.show_labels_action.isChecked())
        if self.analyzer.peaks and self.show_peaks_action.isChecked():
            self.spectrum_widget.plot_spectrum(
                self.analyzer.energies,
                self.analyzer.spectrum_data
            )
            self.spectrum_widget.plot_peaks(self.analyzer.peaks, self.show_labels_action.isChecked())

    def set_x_axis_unit(self, unit):
        """Set X-axis unit (keV or channels)."""
        self.spectrum_widget.x_axis_unit = unit

        # Update menu checkboxes
        self.x_axis_kev_action.setChecked(unit == 'keV')
        self.x_axis_channels_action.setChecked(unit == 'channels')

        # Save to settings
        self.settings_manager.set('x_axis_unit', unit)
        self.settings_manager.save(self.settings_manager.settings)

        # Redraw plot
        if self.analyzer.spectrum_data is not None:
            self.spectrum_widget.plot_spectrum(
                self.analyzer.energies,
                self.analyzer.spectrum_data
            )
            if self.analyzer.peaks and self.show_peaks_action.isChecked():
                self.spectrum_widget.plot_peaks(self.analyzer.peaks, self.show_labels_action.isChecked())

        self.statusBar.showMessage(f'X-axis set to: {unit}')

    def reset_view(self):
        """Reset plot view to original settings."""
        self.spectrum_widget.reset_view()

        # Disable peak and label display
        self.show_peaks_action.setChecked(False)
        self.show_labels_action.setChecked(False)

        self.statusBar.showMessage('Plot reset to original settings')

    def apply_settings(self):
        """Apply settings at application startup."""
        # Default plot style
        plot_style = self.settings_manager.get('default_plot_style', 'lines')
        self.spectrum_widget.plot_style = plot_style
        # Set correct radio button
        if plot_style == 'dots':
            self.spectrum_widget.radio_dots.setChecked(True)
        elif plot_style == 'lines':
            self.spectrum_widget.radio_lines.setChecked(True)
        elif plot_style == 'filled':
            self.spectrum_widget.radio_filled.setChecked(True)

        # Default Y-axis scale
        y_scale = self.settings_manager.get('default_y_scale', 'log')
        is_log = (y_scale == 'log')
        self.log_scale_action.setChecked(is_log)
        self.spectrum_widget.is_log_scale = is_log
        if hasattr(self.spectrum_widget, 'scale_combo'):
            if is_log:
                self.spectrum_widget.scale_combo.setCurrentIndex(0)
            else:
                self.spectrum_widget.scale_combo.setCurrentIndex(1)

        # Default peak and label display
        show_peaks = self.settings_manager.get('show_peaks_default', True)
        show_labels = self.settings_manager.get('show_labels_default', True)
        self.show_peaks_action.setChecked(show_peaks)
        self.show_labels_action.setChecked(show_labels)
        self.spectrum_widget.show_peaks = show_peaks
        self.spectrum_widget.show_labels = show_labels

        # Energy tolerance for nuclide identification
        energy_tolerance = self.settings_manager.get('energy_tolerance', 10.0)
        self.spectrum_widget.energy_tolerance = energy_tolerance

        # X-axis: keV or channels
        x_axis_unit = self.settings_manager.get('x_axis_unit', 'keV')
        self.spectrum_widget.x_axis_unit = x_axis_unit
        self.x_axis_kev_action.setChecked(x_axis_unit == 'keV')
        self.x_axis_channels_action.setChecked(x_axis_unit == 'channels')

        # Refresh interval for online mode
        refresh_interval = self.settings_manager.get('default_refresh_interval', 10000)
        self.refresh_interval = refresh_interval
        # Find correct index in combo box
        index = self.refresh_combo.findData(refresh_interval)
        if index >= 0:
            self.refresh_combo.setCurrentIndex(index)

        # Dark mode
        dark_mode = self.settings_manager.get('dark_mode', False)
        self.dark_mode = dark_mode
        self.dark_mode_action.setChecked(dark_mode)
        if dark_mode:
            self.setStyleSheet(self.theme_manager.get_dark_stylesheet())
            plt.rcParams.update(self.theme_manager.get_matplotlib_dark_params())
            self.spectrum_widget.set_dark_mode(True)
            self.time_spectrum_widget.set_dark_mode(True)
        else:
            self.setStyleSheet(self.theme_manager.get_light_stylesheet())
            plt.rcParams.update(self.theme_manager.get_matplotlib_light_params())
            self.spectrum_widget.set_dark_mode(False)
            self.time_spectrum_widget.set_dark_mode(False)

    def show_settings(self):
        """Show settings dialog."""
        dialog = SettingsDialog(self, self.settings_manager.settings)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Save settings
            self.settings_manager.save(dialog.settings)
            # Apply new settings
            self.apply_settings()
            QMessageBox.information(self, 'Settings', 'Settings saved and applied.')

    def show_about(self):
        """Show application information."""
        about_text = """
        <h2>RadiaCode Gamma Spectrometer Analyzer</h2>
        <p><b>Version:</b> 1.1</p>
        <p><b>Author:</b> krse</p>

        <p>Application for gamma spectrum analysis from RadiaCode 103 detector.</p>

        <p><b>Features:</b></p>
        <ul>
            <li>Load spectrum from RadiaCode device</li>
            <li>Load spectrum from file (TXT, CSV, NPZ)</li>
            <li>Automatic peak detection</li>
            <li>Automatic radionuclide identification</li>
            <li>Manual peak marking</li>
            <li>Mouse wheel zoom</li>
            <li>Radionuclide highlighting</li>
            <li>Plot and report export</li>
        </ul>

        <p><b>Keyboard shortcuts:</b></p>
        <ul>
            <li>Ctrl+O - Open file</li>
            <li>Ctrl+S - Save spectrum</li>
            <li>Ctrl+Q - Exit</li>
        </ul>
        """
        QMessageBox.about(self, 'About', about_text)

    def find_peaks_only(self):
        """Find and display all peaks without radionuclide identification."""
        if self.analyzer.spectrum_data is None:
            QMessageBox.warning(self, 'Error', 'Please load a spectrum first')
            return

        self.statusBar.showMessage('Searching for peaks...')

        # Get sensitivity
        sensitivity = self.sensitivity_slider.value() / 100.0

        # Find only peaks without nuclide identification
        from scipy.signal import find_peaks
        import numpy as np

        # Get settings
        min_height = self.settings_manager.get('min_peak_height', 0)
        min_height_percent = self.settings_manager.get('min_peak_height_percent', 1.0)
        min_distance = self.settings_manager.get('min_peak_distance', 5)
        prominence_factor = self.settings_manager.get('prominence_factor', 0.5)

        # Calculate height_threshold
        max_count = np.max(self.analyzer.spectrum_data)

        if min_height > 0:
            # Use absolute value
            height_threshold = min_height
        else:
            # Use relative value (% of maximum) + sensitivity
            height_threshold = max_count * (min_height_percent / 100.0 + sensitivity * 0.05)

        # Distance between peaks
        distance = max(min_distance, int(10 * (1 - sensitivity)))

        peaks_indices, properties = find_peaks(
            self.analyzer.spectrum_data,
            height=height_threshold,
            distance=distance,
            prominence=height_threshold * prominence_factor
        )

        # Create list of peaks
        self.analyzer.peaks = []
        for idx in peaks_indices:
            energy = self.analyzer.energies[idx]
            height = self.analyzer.spectrum_data[idx]
            self.analyzer.peaks.append({
                'energy': energy,
                'height': height,
                'channel': idx
            })

        # Enable peak display
        self.spectrum_widget.show_peaks = True
        self.show_peaks_action.setChecked(True)

        # Display spectrum with peaks
        self.spectrum_widget.plot_spectrum(
            self.analyzer.energies,
            self.analyzer.spectrum_data
        )
        self.spectrum_widget.plot_peaks(self.analyzer.peaks, show_labels=False)

        # Display results in text area
        peaks_count = len(self.analyzer.peaks)
        summary = f"=== PEAK DETECTION ===\n\n"
        summary += f"Peaks found: {peaks_count}\n\n"

        if peaks_count > 0:
            summary += "PEAKS AND POSSIBLE RADIONUCLIDES:\n"
            summary += "-" * 60 + "\n\n"

            for i, peak in enumerate(sorted(self.analyzer.peaks, key=lambda p: p['energy']), 1):
                energy = peak['energy']
                height = peak['height']
                summary += f"{i:3d}. {energy:7.1f} keV  (height: {height:.0f})\n"

                # Find possible radionuclides
                matches = self.analyzer.nuclide_db.identify_peak(energy)
                if matches:
                    summary += f"     Possible: "
                    summary += ", ".join([f"{m[0]} ({m[1]:.1f} keV)" for m in matches[:3]])
                    if len(matches) > 3:
                        summary += f" +{len(matches)-3} more"
                    summary += "\n"
                else:
                    summary += "     Unknown peak\n"
                summary += "\n"

        self.current_results_text = summary
        self.statusBar.showMessage(f'Found {peaks_count} peaks')

        # Show dialog with results
        if peaks_count > 0:
            dialog = PeaksDialog(self.analyzer.peaks, self.analyzer.nuclide_db, self.spectrum_widget, self)
            dialog.exec()

    def toggle_online_mode(self):
        """Toggle online/offline mode."""
        if not self.online_mode:
            # Start online mode
            if self.device is None:
                self.connect_device()

            if self.device is None:
                QMessageBox.warning(
                    self,
                    'Error',
                    'Please connect to RadiaCode device first!'
                )
                return

            self.online_mode = True
            self.online_timer.start(self.refresh_interval)
            self.btn_online.setText('⏸ Stop online mode')
            self.btn_online.setStyleSheet('QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 8px; }')

            # Reset time
            import time
            self.online_start_time = time.time()
            self.online_elapsed_seconds = 0

            self.statusBar.showMessage(f'Online mode started (refresh every {self.refresh_interval//1000}s)')

            # Immediately load first data
            self.update_online_data()
        else:
            # Stop online mode
            self.online_mode = False
            self.online_timer.stop()
            self.btn_online.setText('▶ Start online mode')
            self.btn_online.setStyleSheet('QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }')

            # Reset time
            self.online_start_time = None
            self.online_elapsed_seconds = 0

            self.statusBar.showMessage('Online mode stopped')

    def change_refresh_interval(self):
        """Change refresh interval."""
        self.refresh_interval = self.refresh_combo.currentData()

        # If online mode is active, restart timer with new interval
        if self.online_mode:
            self.online_timer.stop()
            self.online_timer.start(self.refresh_interval)
            self.statusBar.showMessage(f'Refresh interval changed to {self.refresh_interval//1000}s')

    def update_online_data(self):
        """Update data in online mode."""
        if not self.online_mode or self.device is None:
            return

        try:
            # Calculate time since online mode started
            if self.online_start_time is not None:
                self.online_elapsed_seconds = time.time() - self.online_start_time

            # Load current data from RadiaCode using data_buf()
            try:
                from radiacode.types import RealTimeData, RareData

                data_buf = self.device.data_buf()

                if data_buf and len(data_buf) > 0:
                    # Filter RealTimeData objects
                    real_time_data = [d for d in data_buf if isinstance(d, RealTimeData)]

                    if real_time_data:
                        # Take last record (newest)
                        latest_data = real_time_data[-1]

                        # dose_rate is already in Sv/h, convert to µSv/h (× 1 000 000 / 100)
                        self.current_usv_h = latest_data.dose_rate * 1_000_000.0 / 100.0

                        # count_rate is in CPS (counts per second), convert to CPM (× 60)
                        self.current_cpm = latest_data.count_rate * 60.0
                    else:
                        print("No RealTimeData in buffer")

                    # Filter RareData objects for temperature
                    rare_data = [d for d in data_buf if isinstance(d, RareData)]

                    if rare_data:
                        # Take last record (newest)
                        latest_rare = rare_data[-1]
                        self.current_temperature = latest_rare.temperature
                    else:
                        print("No RareData in buffer")
                else:
                    print("data_buf is empty")

            except Exception as e:
                print(f"Error reading data_buf: {e}")
                import traceback
                traceback.print_exc()

            # Load spectrum
            try:
                if self.analyzer.load_spectrum_from_device(self.device, max_retries=1):
                    self.display_spectrum()

                    # Add data to time history
                    if self.analyzer.energies is not None and self.analyzer.spectrum_data is not None:
                        self.time_spectrum_widget.add_spectrum_data(
                            self.analyzer.energies,
                            self.analyzer.spectrum_data
                        )
            except Exception as e:
                print(f"Error loading spectrum: {e}")

            # Get total count from spectrum (always when we have data)
            if self.analyzer.spectrum_data is not None:
                self.current_total_count = int(np.sum(self.analyzer.spectrum_data))

            # Update display in toolbar (with time and total count)
            self.spectrum_widget.update_radiation_display(
                self.current_cpm,
                self.current_usv_h,
                total_count=self.current_total_count,
                elapsed_seconds=self.online_elapsed_seconds
            )

            # Update status bar
            hours = int(self.online_elapsed_seconds // 3600)
            minutes = int((self.online_elapsed_seconds % 3600) // 60)
            seconds = int(self.online_elapsed_seconds % 60)

            self.statusBar.showMessage(
                f'Online: ⏱ {hours:02d}:{minutes:02d}:{seconds:02d} | '
                f'Total: {self.current_total_count} | '
                f'CPM={self.current_cpm:.1f}, µSv/h={self.current_usv_h:.3f} | '
                f'🌡 {self.current_temperature:.1f}°C '
                f'(next refresh in {self.refresh_interval//1000}s)'
            )

        except Exception as e:
            print(f"Error in online mode: {e}")
            import traceback
            traceback.print_exc()
            self.statusBar.showMessage(f'Error in online mode: {str(e)}')

    def load_background(self):
        """Load background spectrum from file."""
        filename, _ = QFileDialog.getOpenFileName(
            self, 'Open background spectrum',
            '', 'All files (*.txt *.csv *.npz);;Text files (*.txt);;CSV files (*.csv);;NumPy files (*.npz)')

        if filename:
            self.statusBar.showMessage('Loading background...')
            if self.analyzer.load_background_from_file(filename):
                self.background_info_label.setText(f'Loaded: {os.path.basename(filename)}')
                self.subtract_bg_checkbox.setEnabled(True)
                self.show_background_checkbox.setEnabled(True)
                self.statusBar.showMessage(f'Background loaded: {os.path.basename(filename)}')
                QMessageBox.information(
                    self,
                    'Success',
                    f'Background spectrum loaded from file:\n{os.path.basename(filename)}\n\n'
                    f'Enable "Subtract background" to apply subtraction.'
                )
            else:
                QMessageBox.warning(self, 'Error', 'Failed to load background spectrum')
                self.statusBar.showMessage('Error loading background')

    def toggle_background_subtraction(self, state):
        """Enable/disable background subtraction."""
        if self.analyzer.spectrum_data is None:
            QMessageBox.warning(self, 'Error', 'Please load a spectrum first')
            self.subtract_bg_checkbox.setChecked(False)
            return

        if state == Qt.CheckState.Checked.value:
            # Enable subtraction
            if self.analyzer.subtract_background():
                self.display_spectrum()
                self.statusBar.showMessage('Background subtracted')
            else:
                QMessageBox.warning(self, 'Error', 'Failed to subtract background')
                self.subtract_bg_checkbox.setChecked(False)
        else:
            # Disable subtraction - restore original
            if self.analyzer.restore_original_spectrum():
                self.display_spectrum()
                self.statusBar.showMessage('Original spectrum restored')

    def toggle_background_overlay(self, state):
        """Show/hide background spectrum in plot."""
        if self.analyzer.background_data is None:
            return

        if state == Qt.CheckState.Checked.value:
            # Show background as overlay
            self.spectrum_widget.plot_background_overlay(
                self.analyzer.background_energies,
                self.analyzer.background_data
            )
        else:
            # Hide overlay - redraw only main spectrum
            self.display_spectrum()

    def clear_background(self):
        """Clear loaded background spectrum."""
        if self.analyzer.background_data is None:
            QMessageBox.information(self, 'Info', 'No background spectrum loaded')
            return

        reply = QMessageBox.question(
            self,
            'Confirmation',
            'Are you sure you want to clear the loaded background spectrum?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.analyzer.clear_background()
            self.background_info_label.setText('No background')
            self.subtract_bg_checkbox.setEnabled(False)
            self.subtract_bg_checkbox.setChecked(False)
            self.show_background_checkbox.setEnabled(False)
            self.show_background_checkbox.setChecked(False)
            self.display_spectrum()
            self.statusBar.showMessage('Background cleared')

    def reset_device_spectrum(self):
        """Reset spectrum in RadiaCode device."""
        if self.device is None:
            QMessageBox.warning(
                self,
                'Error',
                'Not connected to RadiaCode device!\n\n'
                'Please connect first via Device → Connect RadiaCode.'
            )
            return

        # Confirmation
        reply = QMessageBox.question(
            self,
            'Confirmation',
            'Are you sure you want to reset the spectrum in RadiaCode device?\n\n'
            'This will erase all accumulated data and start a new measurement.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.statusBar.showMessage('Resetting spectrum in device...')

                # Reset spectrum in device
                self.device.spectrum_reset()

                # Clear time history
                self.time_spectrum_widget.clear_data()

                self.statusBar.showMessage('Spectrum in device reset')
                QMessageBox.information(
                    self,
                    'Success',
                    'Spectrum in RadiaCode device was successfully reset.\n\n'
                    'Device started a new measurement from zero.'
                )

            except Exception as e:
                QMessageBox.warning(
                    self,
                    'Error',
                    f'Failed to reset spectrum:\n{str(e)}\n\n'
                    f'Try:\n'
                    f'- Disconnect and reconnect USB\n'
                    f'- Restart device'
                )
                self.statusBar.showMessage('Error resetting spectrum')

    def show_info_dialog(self):
        """Show modal window with spectrum information."""
        dialog = QDialog(self)
        dialog.setWindowTitle('Spectrum information')
        dialog.setMinimumSize(700, 600)

        layout = QVBoxLayout(dialog)

        # Tabs for statistics and results
        tabs = QTabWidget()

        # Tab 1: Statistics
        stats_widget = QWidget()
        stats_layout = QVBoxLayout(stats_widget)

        stats_label = QLabel(self.current_stats_text)
        stats_label.setWordWrap(True)
        stats_label.setStyleSheet('font-size: 12pt; padding: 10px;')
        stats_layout.addWidget(stats_label)
        stats_layout.addStretch()

        tabs.addTab(stats_widget, '📊 Statistics')

        # Tab 2: Analysis results
        results_widget = QWidget()
        results_layout = QVBoxLayout(results_widget)

        results_text = QTextEdit()
        results_text.setReadOnly(True)
        results_text.setText(self.current_results_text if self.current_results_text else 'No analysis results.\n\nLoad a spectrum and run analysis.')
        results_text.setStyleSheet('font-size: 11pt;')
        results_layout.addWidget(results_text)

        tabs.addTab(results_widget, '🔬 Analysis results')

        layout.addWidget(tabs)

        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        btn_export = QPushButton('📄 Export report')
        btn_export.clicked.connect(lambda: self.export_report())
        buttons_layout.addWidget(btn_export)

        btn_close = QPushButton('Close')
        btn_close.clicked.connect(dialog.accept)
        btn_close.setDefault(True)
        buttons_layout.addWidget(btn_close)

        layout.addLayout(buttons_layout)

        dialog.exec()

    def toggle_dark_mode(self):
        """Toggle between dark and light mode."""
        self.dark_mode = self.dark_mode_action.isChecked()

        # Apply theme to entire application
        if self.dark_mode:
            # Dark mode
            self.setStyleSheet(self.theme_manager.get_dark_stylesheet())
            # Apply to matplotlib
            plt.rcParams.update(self.theme_manager.get_matplotlib_dark_params())
            # Apply to spectrum widget
            self.spectrum_widget.set_dark_mode(True)
            # Apply to time spectrum widget
            self.time_spectrum_widget.set_dark_mode(True)
        else:
            # Light mode
            self.setStyleSheet(self.theme_manager.get_light_stylesheet())
            # Apply to matplotlib
            plt.rcParams.update(self.theme_manager.get_matplotlib_light_params())
            # Apply to spectrum widget
            self.spectrum_widget.set_dark_mode(False)
            # Apply to time spectrum widget
            self.time_spectrum_widget.set_dark_mode(False)

        # Save setting
        self.settings_manager.set('dark_mode', self.dark_mode)
        self.settings_manager.save(self.settings_manager.settings)

        # Redraw plot with new theme
        if self.analyzer.spectrum_data is not None:
            self.spectrum_widget.plot_spectrum(
                self.analyzer.energies,
                self.analyzer.spectrum_data
            )
            if self.analyzer.peaks and self.show_peaks_action.isChecked():
                self.spectrum_widget.plot_peaks(self.analyzer.peaks, self.show_labels_action.isChecked())

        self.statusBar.showMessage(f"{'🌙 Dark' if self.dark_mode else '☀️ Light'} mode activated")
