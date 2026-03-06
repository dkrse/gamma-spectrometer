"""
Application settings dialog.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
                              QLabel, QSpinBox, QDoubleSpinBox, QCheckBox,
                              QPushButton, QComboBox, QTabWidget, QWidget)
from PyQt6.QtCore import Qt
import json
import os


class SettingsDialog(QDialog):
    """Application settings dialog."""

    def __init__(self, parent=None, settings=None):
        super().__init__(parent)
        self.settings = settings or self.get_default_settings()
        self.init_ui()
        self.load_values()

    def init_ui(self):
        """Initialize UI."""
        self.setWindowTitle('Settings')
        self.setMinimumSize(600, 500)

        layout = QVBoxLayout(self)

        # Create tabs for different setting categories
        tabs = QTabWidget()

        # Tab 1: Peak detection
        peaks_tab = self.create_peaks_tab()
        tabs.addTab(peaks_tab, 'Peak Detection')

        # Tab 2: Display
        display_tab = self.create_display_tab()
        tabs.addTab(display_tab, 'Display')

        # Tab 3: Online mode
        online_tab = self.create_online_tab()
        tabs.addTab(online_tab, 'Online Mode')

        layout.addWidget(tabs)

        # Buttons
        buttons_layout = QHBoxLayout()

        btn_defaults = QPushButton('Restore defaults')
        btn_defaults.clicked.connect(self.restore_defaults)
        buttons_layout.addWidget(btn_defaults)

        buttons_layout.addStretch()

        btn_cancel = QPushButton('Cancel')
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)

        btn_save = QPushButton('Save')
        btn_save.setDefault(True)
        btn_save.clicked.connect(self.save_and_close)
        btn_save.setStyleSheet('QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 5px 15px; }')
        buttons_layout.addWidget(btn_save)

        layout.addLayout(buttons_layout)

    def create_peaks_tab(self):
        """Creates the peak detection settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Group: Minimum peak height
        height_group = QGroupBox('Minimum peak height')
        height_layout = QVBoxLayout()

        # Minimum absolute height (counts)
        min_height_layout = QHBoxLayout()
        min_height_layout.addWidget(QLabel('Minimum height (counts):'))
        self.min_peak_height = QSpinBox()
        self.min_peak_height.setRange(0, 100000)
        self.min_peak_height.setSingleStep(10)
        self.min_peak_height.setToolTip('Minimum count for peak detection (0 = automatic)')
        min_height_layout.addWidget(self.min_peak_height)
        height_layout.addLayout(min_height_layout)

        # Minimum relative height (% of maximum)
        rel_height_layout = QHBoxLayout()
        rel_height_layout.addWidget(QLabel('Minimum relative height (%):'))
        self.min_peak_height_percent = QDoubleSpinBox()
        self.min_peak_height_percent.setRange(0, 100)
        self.min_peak_height_percent.setSingleStep(0.5)
        self.min_peak_height_percent.setDecimals(1)
        self.min_peak_height_percent.setSuffix(' %')
        self.min_peak_height_percent.setToolTip('Minimum peak height as % of the highest peak')
        rel_height_layout.addWidget(self.min_peak_height_percent)
        height_layout.addLayout(rel_height_layout)

        height_group.setLayout(height_layout)
        layout.addWidget(height_group)

        # Group: Other parameters
        params_group = QGroupBox('Other detection parameters')
        params_layout = QVBoxLayout()

        # Minimum distance between peaks
        distance_layout = QHBoxLayout()
        distance_layout.addWidget(QLabel('Min. distance between peaks:'))
        self.min_peak_distance = QSpinBox()
        self.min_peak_distance.setRange(1, 100)
        self.min_peak_distance.setSingleStep(1)
        self.min_peak_distance.setSuffix(' channels')
        self.min_peak_distance.setToolTip('Minimum number of channels between two peaks')
        distance_layout.addWidget(self.min_peak_distance)
        params_layout.addLayout(distance_layout)

        # Prominence
        prominence_layout = QHBoxLayout()
        prominence_layout.addWidget(QLabel('Prominence factor:'))
        self.prominence_factor = QDoubleSpinBox()
        self.prominence_factor.setRange(0.1, 10.0)
        self.prominence_factor.setSingleStep(0.1)
        self.prominence_factor.setDecimals(1)
        self.prominence_factor.setToolTip('Factor for prominence calculation (higher = stricter)')
        prominence_layout.addWidget(self.prominence_factor)
        params_layout.addLayout(prominence_layout)

        params_group.setLayout(params_layout)
        layout.addWidget(params_group)

        layout.addStretch()
        return tab

    def create_display_tab(self):
        """Creates the display settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Group: Plot
        graph_group = QGroupBox('Plot settings')
        graph_layout = QVBoxLayout()

        # Default plot style
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel('Default plot style:'))
        self.default_plot_style = QComboBox()
        self.default_plot_style.addItem('Dots', 'dots')
        self.default_plot_style.addItem('Lines', 'lines')
        self.default_plot_style.addItem('Filled', 'filled')
        style_layout.addWidget(self.default_plot_style)
        graph_layout.addLayout(style_layout)

        # Default Y-axis scale
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel('Default Y-axis scale:'))
        self.default_y_scale = QComboBox()
        self.default_y_scale.addItem('Logarithmic', 'log')
        self.default_y_scale.addItem('Linear', 'linear')
        scale_layout.addWidget(self.default_y_scale)
        graph_layout.addLayout(scale_layout)

        # Show peaks on load
        self.show_peaks_default = QCheckBox('Show peaks when loading spectrum')
        graph_layout.addWidget(self.show_peaks_default)

        # Show labels on load
        self.show_labels_default = QCheckBox('Show labels when loading spectrum')
        graph_layout.addWidget(self.show_labels_default)

        # X-axis unit
        x_axis_layout = QHBoxLayout()
        x_axis_layout.addWidget(QLabel('X-axis unit:'))
        self.x_axis_unit = QComboBox()
        self.x_axis_unit.addItem('Energy (keV)', 'keV')
        self.x_axis_unit.addItem('Channels', 'channels')
        self.x_axis_unit.setToolTip('Choose between energy (keV) or channel numbers on X-axis')
        x_axis_layout.addWidget(self.x_axis_unit)
        graph_layout.addLayout(x_axis_layout)

        graph_group.setLayout(graph_layout)
        layout.addWidget(graph_group)

        # Group: Identification tolerance
        tolerance_group = QGroupBox('Nuclide identification')
        tolerance_layout = QVBoxLayout()

        tol_layout = QHBoxLayout()
        tol_layout.addWidget(QLabel('Energy tolerance (+-keV):'))
        self.energy_tolerance = QDoubleSpinBox()
        self.energy_tolerance.setRange(1.0, 100.0)
        self.energy_tolerance.setSingleStep(1.0)
        self.energy_tolerance.setDecimals(1)
        self.energy_tolerance.setSuffix(' keV')
        self.energy_tolerance.setToolTip('Tolerance for matching peaks with nuclide database')
        tol_layout.addWidget(self.energy_tolerance)
        tolerance_layout.addLayout(tol_layout)

        tolerance_group.setLayout(tolerance_layout)
        layout.addWidget(tolerance_group)

        layout.addStretch()
        return tab

    def create_online_tab(self):
        """Creates the online mode settings tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Group: Refresh
        refresh_group = QGroupBox('Refresh settings')
        refresh_layout = QVBoxLayout()

        refresh_int_layout = QHBoxLayout()
        refresh_int_layout.addWidget(QLabel('Default refresh interval:'))
        self.default_refresh_interval = QComboBox()
        self.default_refresh_interval.addItem('5 seconds', 5000)
        self.default_refresh_interval.addItem('10 seconds', 10000)
        self.default_refresh_interval.addItem('30 seconds', 30000)
        self.default_refresh_interval.addItem('60 seconds', 60000)
        refresh_int_layout.addWidget(self.default_refresh_interval)
        refresh_layout.addLayout(refresh_int_layout)

        refresh_group.setLayout(refresh_layout)
        layout.addWidget(refresh_group)

        layout.addStretch()
        return tab

    def load_values(self):
        """Loads values from settings into widgets."""
        # Peak detection
        self.min_peak_height.setValue(self.settings.get('min_peak_height', 0))
        self.min_peak_height_percent.setValue(self.settings.get('min_peak_height_percent', 1.0))
        self.min_peak_distance.setValue(self.settings.get('min_peak_distance', 5))
        self.prominence_factor.setValue(self.settings.get('prominence_factor', 0.5))

        # Display
        plot_style = self.settings.get('default_plot_style', 'lines')
        index = self.default_plot_style.findData(plot_style)
        if index >= 0:
            self.default_plot_style.setCurrentIndex(index)

        y_scale = self.settings.get('default_y_scale', 'log')
        index = self.default_y_scale.findData(y_scale)
        if index >= 0:
            self.default_y_scale.setCurrentIndex(index)

        self.show_peaks_default.setChecked(self.settings.get('show_peaks_default', True))
        self.show_labels_default.setChecked(self.settings.get('show_labels_default', True))
        self.energy_tolerance.setValue(self.settings.get('energy_tolerance', 10.0))

        x_unit = self.settings.get('x_axis_unit', 'keV')
        index = self.x_axis_unit.findData(x_unit)
        if index >= 0:
            self.x_axis_unit.setCurrentIndex(index)

        # Online mode
        refresh = self.settings.get('default_refresh_interval', 10000)
        index = self.default_refresh_interval.findData(refresh)
        if index >= 0:
            self.default_refresh_interval.setCurrentIndex(index)

    def save_and_close(self):
        """Saves settings and closes dialog."""
        # Peak detection
        self.settings['min_peak_height'] = self.min_peak_height.value()
        self.settings['min_peak_height_percent'] = self.min_peak_height_percent.value()
        self.settings['min_peak_distance'] = self.min_peak_distance.value()
        self.settings['prominence_factor'] = self.prominence_factor.value()

        # Display
        self.settings['default_plot_style'] = self.default_plot_style.currentData()
        self.settings['default_y_scale'] = self.default_y_scale.currentData()
        self.settings['show_peaks_default'] = self.show_peaks_default.isChecked()
        self.settings['show_labels_default'] = self.show_labels_default.isChecked()
        self.settings['energy_tolerance'] = self.energy_tolerance.value()
        self.settings['x_axis_unit'] = self.x_axis_unit.currentData()

        # Online mode
        self.settings['default_refresh_interval'] = self.default_refresh_interval.currentData()

        self.accept()

    def restore_defaults(self):
        """Restores default values."""
        self.settings = self.get_default_settings()
        self.load_values()

    @staticmethod
    def get_default_settings():
        """Returns default settings."""
        return {
            # Peak detection
            'min_peak_height': 0,          # 0 = automatic
            'min_peak_height_percent': 1.0, # 1% of maximum
            'min_peak_distance': 5,         # channels
            'prominence_factor': 0.5,

            # Display
            'default_plot_style': 'lines',
            'default_y_scale': 'log',
            'show_peaks_default': True,
            'show_labels_default': True,
            'energy_tolerance': 10.0,  # keV
            'x_axis_unit': 'keV',      # keV or channels

            # Online mode
            'default_refresh_interval': 10000,  # ms
        }


class SettingsManager:
    """Settings manager - loading and saving to file."""

    def __init__(self, filename='settings.json'):
        self.filename = filename
        self.settings = self.load()

    def load(self):
        """Loads settings from file."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    print(f"[INFO] Settings loaded from {self.filename}")
                    return settings
            except Exception as e:
                print(f"[WARNING] Error loading settings: {e}")
                return SettingsDialog.get_default_settings()
        else:
            print(f"[INFO] Settings file does not exist, using defaults")
            return SettingsDialog.get_default_settings()

    def save(self, settings):
        """Saves settings to file."""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            print(f"[INFO] Settings saved to {self.filename}")
            self.settings = settings
            return True
        except Exception as e:
            print(f"[ERROR] Error saving settings: {e}")
            return False

    def get(self, key, default=None):
        """Gets a setting value."""
        return self.settings.get(key, default)

    def set(self, key, value):
        """Sets a setting value."""
        self.settings[key] = value
