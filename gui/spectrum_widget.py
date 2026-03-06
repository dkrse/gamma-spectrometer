"""
Widget for displaying gamma spectrum using matplotlib.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QRadioButton, QButtonGroup, QLabel
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np


class SpectrumWidget(QWidget):
    """Widget for displaying and interacting with the spectrum."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.plot_style = 'lines'  # 'dots', 'lines', 'filled'
        self.setup_ui()
        self.peaks = []
        self.manual_markers = []
        self.show_peaks = True
        self.show_labels = True

        # For double-click detection
        self.last_click_time = 0
        self.double_click_threshold = 0.3  # seconds

        # Tolerance for nuclide identification (keV)
        self.energy_tolerance = 10.0

        # X-axis unit: 'keV' or 'channels'
        self.x_axis_unit = 'keV'

        # Optimization for large data
        self.max_plot_points = 5000  # Maximum number of points for smooth plot
        self.use_downsampling = True  # Automatic downsampling

        # Additional optimizations
        self.use_fast_draw = True  # Use fast redrawing

        # Dark mode
        self.dark_mode = False

    def set_dark_mode(self, enabled):
        """Sets dark mode for the plot."""
        self.dark_mode = enabled

        if enabled:
            # Dark mode colors - lighter for better contrast
            self.figure.patch.set_facecolor('#1a1a1a')
            self.ax.set_facecolor('#242424')
            self.ax.spines['bottom'].set_color('#b0b0b0')
            self.ax.spines['top'].set_color('#b0b0b0')
            self.ax.spines['left'].set_color('#b0b0b0')
            self.ax.spines['right'].set_color('#b0b0b0')
            self.ax.tick_params(colors='#d0d0d0', which='both')
            self.ax.xaxis.label.set_color('#e8e8e8')
            self.ax.yaxis.label.set_color('#e8e8e8')
            self.ax.title.set_color('#f0f0f0')
        else:
            # Light mode colors
            self.figure.patch.set_facecolor('white')
            self.ax.set_facecolor('white')
            self.ax.spines['bottom'].set_color('black')
            self.ax.spines['top'].set_color('black')
            self.ax.spines['left'].set_color('black')
            self.ax.spines['right'].set_color('black')
            self.ax.tick_params(colors='black', which='both')
            self.ax.xaxis.label.set_color('black')
            self.ax.yaxis.label.set_color('black')
            self.ax.title.set_color('black')

        # Redraw canvas
        self.canvas.draw()

    def _downsample_data(self, x_data, y_data, max_points=5000):
        """
        Intelligent downsampling for large data (LTTB algorithm variant).
        Preserves peaks and important features.

        Args:
            x_data: X data
            y_data: Y data
            max_points: Maximum number of points

        Returns:
            (x_downsampled, y_downsampled)
        """
        n = len(y_data)

        # If data is small, no downsampling needed
        if n <= max_points:
            return x_data, y_data

        # Downsampling ratio
        ratio = n / max_points
        bucket_size = int(np.ceil(ratio))

        # For each bucket, select point with highest value (preserves peaks)
        x_down = []
        y_down = []

        for i in range(0, n, bucket_size):
            bucket_end = min(i + bucket_size, n)
            bucket_y = y_data[i:bucket_end]
            bucket_x = x_data[i:bucket_end]

            # Find max in bucket (preserves peaks)
            max_idx = np.argmax(bucket_y)

            x_down.append(bucket_x[max_idx])
            y_down.append(bucket_y[max_idx])

            # Also add min to preserve shape (optional)
            if len(bucket_y) > 2:
                min_idx = np.argmin(bucket_y)
                if min_idx != max_idx:
                    x_down.append(bucket_x[min_idx])
                    y_down.append(bucket_y[min_idx])

        # Sort by X
        sort_idx = np.argsort(x_down)
        x_down = np.array(x_down)[sort_idx]
        y_down = np.array(y_down)[sort_idx]

        print(f"[OPTIMIZATION] Downsampling: {n} -> {len(x_down)} points ({100*len(x_down)/n:.1f}%)")
        return x_down, y_down

    def setup_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # Matplotlib figure with tight_layout
        self.figure = Figure(figsize=(10, 6))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)

        # Set figure to fill entire area - with space for title
        self.figure.tight_layout(pad=0.1)
        self.figure.subplots_adjust(left=0.08, right=0.98, top=0.94, bottom=0.08)

        # Custom simple toolbar - without matplotlib NavigationToolbar
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setContentsMargins(5, 0, 5, 0)
        toolbar_layout.setSpacing(8)

        # Add stretch at beginning - pushes everything to the right
        toolbar_layout.addStretch()

        # Radio buttons for plot style - larger text
        style_label = QLabel('Style:')
        style_label.setStyleSheet('font-size: 17px; font-weight: bold;')
        toolbar_layout.addWidget(style_label)

        self.style_button_group = QButtonGroup(self)

        self.radio_dots = QRadioButton('Dots')
        self.radio_lines = QRadioButton('Lines')
        self.radio_filled = QRadioButton('Filled')

        # Larger style for radio buttons
        radio_style = 'font-size: 17px; padding: 2px;'
        self.radio_dots.setStyleSheet(radio_style)
        self.radio_lines.setStyleSheet(radio_style)
        self.radio_filled.setStyleSheet(radio_style)

        self.radio_lines.setChecked(True)  # Default

        self.style_button_group.addButton(self.radio_dots, 0)
        self.style_button_group.addButton(self.radio_lines, 1)
        self.style_button_group.addButton(self.radio_filled, 2)

        # Connect signals
        self.radio_dots.toggled.connect(lambda: self.change_plot_style('dots'))
        self.radio_lines.toggled.connect(lambda: self.change_plot_style('lines'))
        self.radio_filled.toggled.connect(lambda: self.change_plot_style('filled'))

        toolbar_layout.addWidget(self.radio_dots)
        toolbar_layout.addWidget(self.radio_lines)
        toolbar_layout.addWidget(self.radio_filled)

        # Separator
        separator1 = QLabel('│')
        separator1.setStyleSheet('color: #ccc; font-size: 14px;')
        toolbar_layout.addWidget(separator1)

        # Labels for radiation data (online mode) - compact
        # Label for measurement time
        self.time_label = QLabel('')
        self.time_label.setStyleSheet('font-weight: bold; color: #4CAF50; font-family: monospace; font-size: 17px;')
        toolbar_layout.addWidget(self.time_label)

        # Label for Total Count
        self.total_count_label = QLabel('')
        self.total_count_label.setStyleSheet('font-weight: bold; color: #FF9800; font-size: 17px;')
        toolbar_layout.addWidget(self.total_count_label)

        # Label for CPM
        self.cpm_label = QLabel('CPM: ---')
        self.cpm_label.setStyleSheet('font-weight: bold; color: #1976d2; font-size: 17px;')
        toolbar_layout.addWidget(self.cpm_label)

        # Label for µSv/h
        self.usv_label = QLabel('µSv/h: ---')
        self.usv_label.setStyleSheet('font-weight: bold; color: #d32f2f; font-size: 17px;')
        toolbar_layout.addWidget(self.usv_label)

        # Add toolbar and canvas to main layout
        layout.addLayout(toolbar_layout)
        layout.addWidget(self.canvas, 1)  # stretch=1 so canvas fills remaining space

        # Plot settings
        self.ax.set_xlabel('Energy (keV)', fontsize=12)
        self.ax.set_ylabel('Counts', fontsize=12)
        self.ax.set_title('Gamma Spectrum', fontsize=14, fontweight='bold')
        self.ax.grid(True, alpha=0.3)

        # Plot interaction
        self.canvas.mpl_connect('button_press_event', self.on_click)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        self.canvas.mpl_connect('scroll_event', self.on_scroll)

        # Save current state for zoom
        self.is_log_scale = True
        self.original_xlim = None
        self.original_ylim = None

        # Save data for nuclide highlighting
        self.current_energies = None
        self.current_counts = None
        self.highlighted_nuclide = None

        # Pan/drag state
        self.pan_active = False
        self.pan_start_x = None
        self.pan_start_y = None
        self.pan_xlim = None
        self.pan_ylim = None

    def plot_spectrum(self, energies, counts):
        """
        Display spectrum.

        Args:
            energies: Array of energies (keV)
            counts: Array of counts
        """
        # Save data for later use
        self.current_energies = energies
        self.current_counts = counts

        self.ax.clear()

        # Create channels (indices) for display
        channels = np.arange(len(counts))

        # Decide whether to use energy or channels
        if self.x_axis_unit == 'channels':
            x_data = channels
            x_label = 'Channel'
        else:
            x_data = energies
            x_label = 'Energy (keV)'

        # OPTIMIZATION: Downsampling for large data
        if self.use_downsampling and len(x_data) > self.max_plot_points:
            x_plot, y_plot = self._downsample_data(x_data, counts, self.max_plot_points)
        else:
            x_plot, y_plot = x_data, counts

        # KEY FIX: Clean data for log scale - prevent negative values
        if self.is_log_scale:
            # For log scale: ensure no zeros or negative values
            y_plot = np.maximum(y_plot, 0.1)  # Minimum value 0.1 for log scale
            y_plot = np.nan_to_num(y_plot, nan=0.1, posinf=1e6, neginf=0.1)

        # Main plot - according to selected style
        if self.plot_style == 'dots':
            # Dots (scatter) - use rasterized for faster rendering
            self.ax.scatter(x_plot, y_plot, s=1, c='blue', alpha=0.6, label='Spectrum', rasterized=True)
        elif self.plot_style == 'lines':
            # Lines - use rasterized
            self.ax.plot(x_plot, y_plot, linewidth=0.8, c='blue', alpha=0.8, label='Spectrum', rasterized=True)
        elif self.plot_style == 'filled':
            # Filled area
            self.ax.fill_between(x_plot, y_plot, alpha=0.5, color='blue', label='Spectrum', rasterized=True)
            self.ax.plot(x_plot, y_plot, linewidth=0.5, c='darkblue', alpha=0.8, rasterized=True)

        # Set scale
        if self.is_log_scale:
            self.ax.set_yscale('log')
        else:
            self.ax.set_yscale('linear')

        # Settings
        self.ax.set_xlabel(x_label, fontsize=12)
        self.ax.set_ylabel('Counts', fontsize=12)
        self.ax.set_title('Gamma Spectrum', fontsize=14, fontweight='bold')
        self.ax.grid(True, alpha=0.3, which='both')
        self.ax.legend()

        # Set limits
        self.ax.set_xlim(0, np.max(x_data))
        if self.is_log_scale:
            # For log scale use clean data
            y_min = max(0.1, np.min(y_plot[y_plot > 0])) if len(y_plot[y_plot > 0]) > 0 else 0.1
            y_max = np.max(y_plot) * 1.2 if np.max(y_plot) > 0 else 10
        else:
            # For linear scale
            y_min = 0
            y_max = np.max(counts) * 1.2 if np.max(counts) > 0 else 10
        self.ax.set_ylim(y_min, y_max)

        # Save original limits for reset
        if self.original_xlim is None:
            self.original_xlim = self.ax.get_xlim()
            self.original_ylim = self.ax.get_ylim()

        # Clip plot content to plot area
        self.ax.set_clip_on(True)

        self.canvas.draw()

    def plot_peaks(self, peaks, show_labels=True):
        """
        Display detected peaks in spectrum.

        Args:
            peaks: List of peaks (dictionary with keys: energy, height, ...)
            show_labels: Whether to show peak labels
        """
        self.peaks = peaks
        self.show_labels = show_labels

        if not self.show_peaks:
            return

        # Get current Y axis limits for label positioning
        ylim = self.ax.get_ylim()
        y_range = ylim[1] - ylim[0]

        # Draw peaks as red dots
        for peak in peaks:
            energy = peak['energy']
            height = peak['height']

            # Convert energy to X coordinate based on current unit
            if self.x_axis_unit == 'channels':
                # Find nearest channel for given energy
                if hasattr(self, 'current_energies') and self.current_energies is not None:
                    channel_idx = np.argmin(np.abs(self.current_energies - energy))
                    x_pos = channel_idx
                else:
                    continue
            else:
                x_pos = energy

            # Red marker
            self.ax.plot(x_pos, height, 'ro', markersize=6, clip_on=True, zorder=5)

            # Vertical line - without drawing outside plot
            self.ax.axvline(x=x_pos, color='red', linestyle='--', alpha=0.5, linewidth=1, clip_on=True)

            # Vertical line at peak center with peak height
            # Get Y limits for log/linear scale
            if self.is_log_scale:
                y_min = max(ylim[0], 1)
            else:
                y_min = max(ylim[0], 0)

            # Draw vertical line from y_min to peak height
            self.ax.plot([x_pos, x_pos], [y_min, height],
                        color='darkred', linestyle='-', alpha=0.7,
                        linewidth=1.5, clip_on=True, zorder=4)

        self.canvas.draw()

    def add_manual_marker(self, energy, label=''):
        """
        Add manual marker to spectrum.

        Args:
            energy: Energy where to add marker (always in keV)
            label: Text for label
        """
        marker = {'energy': energy, 'label': label}
        self.manual_markers.append(marker)

        # Convert energy to X coordinate based on current unit
        if self.x_axis_unit == 'channels':
            # Find nearest channel for given energy
            if hasattr(self, 'current_energies') and self.current_energies is not None:
                channel_idx = np.argmin(np.abs(self.current_energies - energy))
                x_pos = channel_idx
            else:
                x_pos = energy  # Fallback
        else:
            x_pos = energy

        # Draw green marker
        self.ax.axvline(x=x_pos, color='green', linestyle='-', alpha=0.7, linewidth=2)

        if label:
            y_pos = self.ax.get_ylim()[1] * 0.8
            self.ax.text(x_pos, y_pos, label,
                       rotation=90, fontsize=9, color='green',
                       verticalalignment='bottom',
                       horizontalalignment='right',
                       fontweight='bold')

        self.canvas.draw()

    def clear_manual_markers(self):
        """Clear all manual markers."""
        self.manual_markers = []
        # Need to redraw entire plot

    def toggle_peaks(self, show):
        """Toggle peak display."""
        self.show_peaks = show

    def toggle_labels(self, show):
        """Toggle label display."""
        self.show_labels = show

    def update_radiation_display(self, cpm, usv_h, total_count=None, elapsed_seconds=None):
        """
        Update CPM, µSv/h, total count and time display in toolbar.

        Args:
            cpm: Counts per minute
            usv_h: Microsieverts per hour
            total_count: Total count (optional)
            elapsed_seconds: Elapsed time in seconds (optional)
        """
        # Update time
        if elapsed_seconds is not None and elapsed_seconds > 0:
            hours = int(elapsed_seconds // 3600)
            minutes = int((elapsed_seconds % 3600) // 60)
            seconds = int(elapsed_seconds % 60)
            self.time_label.setText(f'  ⏱ {hours:02d}:{minutes:02d}:{seconds:02d} ')
        else:
            self.time_label.setText('  ')

        # Update total count
        if total_count is not None and total_count > 0:
            self.total_count_label.setText(f'  Total: {total_count:.0f} ')
        else:
            self.total_count_label.setText('  ')

        # Update CPM and µSv/h (show only if > 0, otherwise hide)
        if cpm > 0:
            self.cpm_label.setText(f'  CPM: {cpm:.1f} ')
        else:
            self.cpm_label.setText('  ')

        if usv_h > 0:
            self.usv_label.setText(f'  µSv/h: {usv_h:.3f} ')
        else:
            self.usv_label.setText('  ')

    def set_log_scale(self, log_scale=True):
        """Toggle between logarithmic and linear scale."""
        self.is_log_scale = log_scale
        if log_scale:
            self.ax.set_yscale('log')
        else:
            self.ax.set_yscale('linear')
        self.canvas.draw()

    def change_plot_style(self, style):
        """
        Change plot style (dots/lines/filled).

        Args:
            style: 'dots', 'lines', or 'filled'
        """
        if self.plot_style == style:
            return  # Already set

        self.plot_style = style

        # Redraw plot with new style if we have data
        if self.current_energies is not None and self.current_counts is not None:
            # Save current state
            current_xlim = self.ax.get_xlim()
            current_ylim = self.ax.get_ylim()

            self.plot_spectrum(self.current_energies, self.current_counts)

            # Redisplay peaks only if show_peaks is enabled
            if self.peaks and self.show_peaks:
                self.plot_peaks(self.peaks, self.show_labels)

            # Redisplay reference lines if present
            if self.highlighted_nuclide:
                if 'found' in self.highlighted_nuclide and 'expected' in self.highlighted_nuclide:
                    # Full version with found/expected
                    for energy in self.highlighted_nuclide['expected']:
                        self.ax.axvline(x=energy, color='red', linestyle='--', linewidth=1.5, alpha=0.7)
                elif 'energies' in self.highlighted_nuclide:
                    # Old version
                    for energy in self.highlighted_nuclide['energies']:
                        self.ax.axvline(x=energy, color='red', linestyle='--', linewidth=1.5, alpha=0.7)

            # Restore limits
            self.ax.set_xlim(current_xlim)
            self.ax.set_ylim(current_ylim)
            self.canvas.draw()

    def find_and_mark_nuclide(self, energy):
        """
        Find nearest nuclide to clicked energy and mark it.

        Args:
            energy: Energy in keV where user clicked
        """
        from core.radionuclide_db import RadionuclideDatabase

        db = RadionuclideDatabase()

        # Use configured tolerance
        tolerance = self.energy_tolerance

        # Find all nuclides with energies close to clicked energy
        closest_nuclide = None
        closest_distance = float('inf')
        closest_energy = None

        for nuclide_symbol, nuclide_data in db.nuclides.items():
            for energy_peak, intensity in nuclide_data['energies']:
                distance = abs(energy_peak - energy)

                # If this energy is closer than current best match
                if distance < closest_distance and distance <= tolerance:
                    closest_distance = distance
                    closest_nuclide = nuclide_symbol
                    closest_energy = energy_peak

        # If we found a nuclide, mark all its energies
        if closest_nuclide:
            nuclide_data = db.nuclides[closest_nuclide]
            all_energies = [e for e, i in nuclide_data['energies']]

            # Use highlight_nuclide_with_expected to display all lines
            self.highlight_nuclide_with_expected(
                closest_nuclide,
                [],  # Found peaks (empty, because we don't know which are real in spectrum)
                all_energies  # All expected energies
            )

            print(f"Marked nuclide: {nuclide_data['name']} ({closest_nuclide})")
            print(f"Clicked energy: {energy:.1f} keV, nearest line: {closest_energy:.1f} keV")
        else:
            print(f"No nuclide found near {energy:.1f} keV (tolerance ±{tolerance} keV)")

    def on_click(self, event):
        """Handle click on plot."""
        if event.inaxes != self.ax:
            return

        # Detect double-click
        import time
        current_time = time.time()
        time_diff = current_time - self.last_click_time

        # Left mouse button
        if event.button == 1:
            # Double-click - find and mark nuclide
            if time_diff < self.double_click_threshold:
                energy = event.xdata
                if energy is not None:
                    self.find_and_mark_nuclide(energy)
                    self.last_click_time = 0  # Reset
                    return

            # Single click - start pan/drag
            self.last_click_time = current_time
            self.pan_active = True
            self.pan_start_x = event.xdata
            self.pan_start_y = event.ydata
            self.pan_xlim = self.ax.get_xlim()
            self.pan_ylim = self.ax.get_ylim()
            return

        # Right mouse button - energy information
        if event.button == 3:
            energy = event.xdata
            if energy is not None:
                print(f"Clicked energy: {energy:.1f} keV")

    def on_motion(self, event):
        """Handle mouse movement - for pan/drag."""
        if not self.pan_active or event.inaxes != self.ax:
            return

        if event.xdata is None or event.ydata is None:
            return

        if self.pan_start_x is None or self.pan_start_y is None:
            return

        # Calculate shift
        dx = event.xdata - self.pan_start_x
        dy = event.ydata - self.pan_start_y

        # For log scale, special Y axis handling is needed
        if self.is_log_scale and dy != 0:
            # In log scale, pan logarithmically
            log_pan_ylim = [np.log10(max(self.pan_ylim[0], 1e-10)),
                           np.log10(max(self.pan_ylim[1], 1e-10))]
            log_pan_start_y = np.log10(max(self.pan_start_y, 1e-10))
            log_current_y = np.log10(max(event.ydata, 1e-10))
            log_dy = log_current_y - log_pan_start_y

            new_y_min = 10 ** (log_pan_ylim[0] - log_dy)
            new_y_max = 10 ** (log_pan_ylim[1] - log_dy)
        else:
            # Linear scale
            new_y_min = self.pan_ylim[0] - dy
            new_y_max = self.pan_ylim[1] - dy

        # X axis is always linear
        new_x_min = self.pan_xlim[0] - dx
        new_x_max = self.pan_xlim[1] - dx

        # Set new limits
        self.ax.set_xlim([new_x_min, new_x_max])
        self.ax.set_ylim([new_y_min, new_y_max])

        # Fast drawing - only update canvas without complete redraw
        self.canvas.draw_idle()

    def on_release(self, event):
        """Handle mouse button release."""
        if event.button == 1:
            self.pan_active = False
            self.pan_start_x = None
            self.pan_start_y = None
            self.pan_xlim = None
            self.pan_ylim = None

    def on_scroll(self, event):
        """Handle scroll event for mouse wheel zoom."""
        if event.inaxes != self.ax:
            return

        # Get current limits
        cur_xlim = self.ax.get_xlim()
        cur_ylim = self.ax.get_ylim()

        # Get cursor position
        xdata = event.xdata
        ydata = event.ydata

        if xdata is None or ydata is None:
            return

        # Zoom factor
        base_scale = 1.2
        if event.button == 'up':
            # Zoom in
            scale_factor = 1 / base_scale
        elif event.button == 'down':
            # Zoom out
            scale_factor = base_scale
        else:
            return

        # New limits centered on cursor position
        new_width = (cur_xlim[1] - cur_xlim[0]) * scale_factor
        new_height = (cur_ylim[1] - cur_ylim[0]) * scale_factor

        # Recalculate limits so cursor stays at same position
        relx = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])
        rely = (cur_ylim[1] - ydata) / (cur_ylim[1] - cur_ylim[0])

        # For logarithmic scale use special calculation
        if self.is_log_scale:
            # In log scale we need to work with log values
            log_cur_ylim = [np.log10(max(cur_ylim[0], 1e-10)),
                           np.log10(max(cur_ylim[1], 1e-10))]
            log_ydata = np.log10(max(ydata, 1e-10))

            log_new_height = (log_cur_ylim[1] - log_cur_ylim[0]) * scale_factor
            log_rely = (log_cur_ylim[1] - log_ydata) / (log_cur_ylim[1] - log_cur_ylim[0])

            new_y_min = 10 ** (log_ydata - log_new_height * (1 - log_rely))
            new_y_max = 10 ** (log_ydata + log_new_height * log_rely)
        else:
            new_y_min = ydata - new_height * (1 - rely)
            new_y_max = ydata + new_height * rely

        new_x_min = xdata - new_width * (1 - relx)
        new_x_max = xdata + new_width * relx

        # Set new limits
        self.ax.set_xlim([new_x_min, new_x_max])
        self.ax.set_ylim([new_y_min, new_y_max])

        self.canvas.draw()

    def export_plot(self, filename):
        """Export plot to file."""
        try:
            self.figure.savefig(filename, dpi=300, bbox_inches='tight')
            return True
        except Exception as e:
            print(f"Export error: {e}")
            return False

    def zoom_to_region(self, energy_min, energy_max):
        """Zoom to a specific spectrum region."""
        self.ax.set_xlim(energy_min, energy_max)
        self.canvas.draw()

    def reset_view(self):
        """Reset view to full spectrum - clean plot without lines."""
        if self.original_xlim is not None and self.original_ylim is not None:
            self.ax.set_xlim(self.original_xlim)
            self.ax.set_ylim(self.original_ylim)
        else:
            self.ax.autoscale()

        # Cancel highlighting
        self.highlighted_nuclide = None

        # Disable peak and label display
        self.show_peaks = False
        self.show_labels = False

        # Redraw spectrum WITHOUT peaks and lines - clean plot
        if self.current_energies is not None and self.current_counts is not None:
            self.plot_spectrum(self.current_energies, self.current_counts)
            # DO NOT draw peaks - reset = clean plot
        else:
            self.canvas.draw()

    def highlight_nuclide_with_expected(self, nuclide_name, found_energies, expected_energies):
        """
        Highlight peaks of a specific nuclide - found and expected.

        Args:
            nuclide_name: Nuclide name (e.g. "Cs-137")
            found_energies: List of found peak energies
            expected_energies: List of ALL expected energies from database
        """
        self.highlighted_nuclide = {
            'name': nuclide_name,
            'found': found_energies,
            'expected': expected_energies
        }

        # Redraw spectrum with highlighting
        if self.current_energies is not None and self.current_counts is not None:
            # Save current limits
            current_xlim = self.ax.get_xlim()
            current_ylim = self.ax.get_ylim()

            # Redraw base spectrum preserving selected style
            self.ax.clear()

            # Clean data for log scale - prevent negative values
            counts_plot = self.current_counts.copy() if hasattr(self.current_counts, 'copy') else np.array(self.current_counts)
            if self.is_log_scale:
                counts_plot = np.maximum(counts_plot, 0.1)
                counts_plot = np.nan_to_num(counts_plot, nan=0.1, posinf=1e6, neginf=0.1)

            # Use current plot style (dots/lines/filled)
            if self.plot_style == 'dots':
                self.ax.scatter(self.current_energies, counts_plot, s=1, c='blue', alpha=0.6, label='Spectrum')
            elif self.plot_style == 'lines':
                self.ax.plot(self.current_energies, counts_plot, linewidth=0.8, c='blue', alpha=0.8, label='Spectrum')
            elif self.plot_style == 'filled':
                self.ax.fill_between(self.current_energies, counts_plot, alpha=0.5, color='blue', label='Spectrum')
                self.ax.plot(self.current_energies, counts_plot, linewidth=0.5, c='darkblue', alpha=0.8)

            # Set scale
            if self.is_log_scale:
                self.ax.set_yscale('log')
            else:
                self.ax.set_yscale('linear')

            # Settings
            self.ax.set_xlabel('Energy (keV)', fontsize=12)
            self.ax.set_ylabel('Counts', fontsize=12)
            self.ax.set_title('Gamma Spectrum', fontsize=14, fontweight='bold')
            self.ax.grid(True, alpha=0.3, which='both')
            self.ax.set_clip_on(True)

            # Get Y limits for vertical lines
            ylim = self.ax.get_ylim() if hasattr(self.ax, 'get_ylim') else (1, 1000)
            if self.is_log_scale:
                y_min = max(ylim[0], 1)
            else:
                y_min = max(ylim[0], 0)

            # Draw ALL expected peaks as yellow (expected but not found)
            for expected_energy in expected_energies:
                # Check if this peak was found
                is_found = any(abs(expected_energy - found_e) < 15.0 for found_e in found_energies)

                if not is_found:
                    # Expected but NOT FOUND peak - yellow dashed line
                    self.ax.axvline(x=expected_energy, color='gold', linestyle='--',
                                  alpha=0.6, linewidth=2, zorder=7, clip_on=True,
                                  label=f'Expected {expected_energy:.1f} keV' if expected_energy == expected_energies[0] else '')

            # Redraw all detected peaks
            if self.peaks and self.show_peaks:
                for peak in self.peaks:
                    energy = peak['energy']
                    height = peak['height']

                    # Check if this peak belongs to highlighted nuclide (found)
                    is_found_peak = any(abs(energy - found_e) < 5.0 for found_e in found_energies)

                    if is_found_peak:
                        # FOUND peak - orange color, larger
                        self.ax.plot(energy, height, 'o', color='orange', markersize=10,
                                   markeredgecolor='red', markeredgewidth=2, zorder=10, clip_on=True)
                        self.ax.axvline(x=energy, color='orange', linestyle='-',
                                      alpha=0.8, linewidth=2.5, zorder=9, clip_on=True)
                        # Vertical line with peak height
                        self.ax.plot([energy, energy], [y_min, height],
                                    color='darkorange', linestyle='-', alpha=0.8,
                                    linewidth=2, clip_on=True, zorder=8)
                    else:
                        # Normal peak - red color
                        self.ax.plot(energy, height, 'ro', markersize=6, clip_on=True, zorder=5)
                        self.ax.axvline(x=energy, color='red', linestyle='--',
                                      alpha=0.5, linewidth=1, clip_on=True)
                        # Vertical line with peak height
                        self.ax.plot([energy, energy], [y_min, height],
                                    color='darkred', linestyle='-', alpha=0.7,
                                    linewidth=1.5, clip_on=True, zorder=4)

            # Add legend
            from matplotlib.lines import Line2D
            legend_elements = [
                Line2D([0], [0], color='b', linewidth=0.8, label='Spectrum'),
                Line2D([0], [0], marker='o', color='w', markerfacecolor='orange',
                       markersize=10, markeredgecolor='red', markeredgewidth=2,
                       label=f'{nuclide_name} (found)', linestyle='None'),
                Line2D([0], [0], color='gold', linewidth=2, linestyle='--',
                       label=f'{nuclide_name} (expected)', alpha=0.6)
            ]
            self.ax.legend(handles=legend_elements)

            # Restore limits
            self.ax.set_xlim(current_xlim)
            self.ax.set_ylim(current_ylim)

            self.canvas.draw()

    def highlight_nuclide(self, nuclide_name, peak_energies):
        """
        Highlight peaks of a specific nuclide with a different color.

        Args:
            nuclide_name: Nuclide name (e.g. "Cs-137")
            peak_energies: List of peak energies for this nuclide
        """
        self.highlighted_nuclide = {'name': nuclide_name, 'energies': peak_energies}

        # Redraw spectrum with highlighting
        if self.current_energies is not None and self.current_counts is not None:
            # Save current limits
            current_xlim = self.ax.get_xlim()
            current_ylim = self.ax.get_ylim()

            # Redraw base spectrum preserving selected style
            self.ax.clear()

            # Clean data for log scale - prevent negative values
            counts_plot = self.current_counts.copy() if hasattr(self.current_counts, 'copy') else np.array(self.current_counts)
            if self.is_log_scale:
                counts_plot = np.maximum(counts_plot, 0.1)
                counts_plot = np.nan_to_num(counts_plot, nan=0.1, posinf=1e6, neginf=0.1)

            # Use current plot style (dots/lines/filled)
            if self.plot_style == 'dots':
                self.ax.scatter(self.current_energies, counts_plot, s=1, c='blue', alpha=0.6, label='Spectrum')
            elif self.plot_style == 'lines':
                self.ax.plot(self.current_energies, counts_plot, linewidth=0.8, c='blue', alpha=0.8, label='Spectrum')
            elif self.plot_style == 'filled':
                self.ax.fill_between(self.current_energies, counts_plot, alpha=0.5, color='blue', label='Spectrum')
                self.ax.plot(self.current_energies, counts_plot, linewidth=0.5, c='darkblue', alpha=0.8)

            # Set scale
            if self.is_log_scale:
                self.ax.set_yscale('log')
            else:
                self.ax.set_yscale('linear')

            # Settings
            self.ax.set_xlabel('Energy (keV)', fontsize=12)
            self.ax.set_ylabel('Counts', fontsize=12)
            self.ax.set_title('Gamma Spectrum', fontsize=14, fontweight='bold')
            self.ax.grid(True, alpha=0.3, which='both')
            self.ax.set_clip_on(True)

            # Get Y limits for vertical lines
            ylim = self.ax.get_ylim() if hasattr(self.ax, 'get_ylim') else (1, 1000)
            if self.is_log_scale:
                y_min = max(ylim[0], 1)
            else:
                y_min = max(ylim[0], 0)

            # Redraw all peaks
            if self.peaks and self.show_peaks:
                for peak in self.peaks:
                    energy = peak['energy']
                    height = peak['height']

                    # Check if this peak belongs to highlighted nuclide
                    is_highlighted = False
                    for highlighted_energy in peak_energies:
                        if abs(energy - highlighted_energy) < 5.0:  # 5 keV tolerance
                            is_highlighted = True
                            break

                    if is_highlighted:
                        # Highlighted peak - orange color, larger
                        self.ax.plot(energy, height, 'o', color='orange', markersize=10,
                                   markeredgecolor='red', markeredgewidth=2, zorder=10, clip_on=True)
                        self.ax.axvline(x=energy, color='orange', linestyle='-',
                                      alpha=0.8, linewidth=2.5, zorder=9, clip_on=True)
                        # Vertical line with peak height
                        self.ax.plot([energy, energy], [y_min, height],
                                    color='darkorange', linestyle='-', alpha=0.8,
                                    linewidth=2, clip_on=True, zorder=8)
                    else:
                        # Normal peak - red color
                        self.ax.plot(energy, height, 'ro', markersize=6, clip_on=True, zorder=5)
                        self.ax.axvline(x=energy, color='red', linestyle='--',
                                      alpha=0.5, linewidth=1, clip_on=True)
                        # Vertical line with peak height
                        self.ax.plot([energy, energy], [y_min, height],
                                    color='darkred', linestyle='-', alpha=0.7,
                                    linewidth=1.5, clip_on=True, zorder=4)

            # Add legend for highlighted nuclide
            from matplotlib.lines import Line2D
            legend_elements = [
                Line2D([0], [0], color='b', linewidth=0.8, label='Spectrum'),
                Line2D([0], [0], marker='o', color='w', markerfacecolor='orange',
                       markersize=10, markeredgecolor='red', markeredgewidth=2,
                       label=f'Highlighted: {nuclide_name}', linestyle='None')
            ]
            self.ax.legend(handles=legend_elements)

            # Restore limits
            self.ax.set_xlim(current_xlim)
            self.ax.set_ylim(current_ylim)

            self.canvas.draw()

    def highlight_peak(self, peak_energy):
        """
        Highlight a specific peak in the plot.

        Args:
            peak_energy: Energy of peak to highlight
        """
        if self.current_energies is None or self.current_counts is None:
            return

        # Save current limits
        current_xlim = self.ax.get_xlim()
        current_ylim = self.ax.get_ylim()

        # Redraw base spectrum preserving selected style
        self.ax.clear()

        # Use current plot style (dots/lines/filled)
        if self.plot_style == 'dots':
            self.ax.scatter(self.current_energies, self.current_counts, s=1, c='blue', alpha=0.6, label='Spectrum')
        elif self.plot_style == 'lines':
            self.ax.plot(self.current_energies, self.current_counts, linewidth=0.8, c='blue', alpha=0.8, label='Spectrum')
        elif self.plot_style == 'filled':
            self.ax.fill_between(self.current_energies, self.current_counts, alpha=0.5, color='blue', label='Spectrum')
            self.ax.plot(self.current_energies, self.current_counts, linewidth=0.5, c='darkblue', alpha=0.8)

        # Set scale
        if self.is_log_scale:
            self.ax.set_yscale('log')
        else:
            self.ax.set_yscale('linear')

        # Settings
        self.ax.set_xlabel('Energy (keV)', fontsize=12)
        self.ax.set_ylabel('Counts', fontsize=12)
        self.ax.set_title('Gamma Spectrum', fontsize=14, fontweight='bold')
        self.ax.grid(True, alpha=0.3, which='both')
        self.ax.set_clip_on(True)

        # Get Y limits
        ylim = self.ax.get_ylim() if hasattr(self.ax, 'get_ylim') else (1, 1000)
        if self.is_log_scale:
            y_min = max(ylim[0], 1)
        else:
            y_min = max(ylim[0], 0)

        # Redraw all peaks
        if self.peaks and self.show_peaks:
            for peak in self.peaks:
                energy = peak['energy']
                height = peak['height']

                # Check if this is the highlighted peak
                is_highlighted = abs(energy - peak_energy) < 5.0  # 5 keV tolerance

                if is_highlighted:
                    # HIGHLIGHTED peak - green color, larger
                    self.ax.plot(energy, height, 'o', color='lime', markersize=12,
                               markeredgecolor='green', markeredgewidth=3, zorder=10, clip_on=True)
                    self.ax.axvline(x=energy, color='lime', linestyle='-',
                                  alpha=0.9, linewidth=3, zorder=9, clip_on=True)
                    # Vertical line with peak height - stronger
                    self.ax.plot([energy, energy], [y_min, height],
                                color='green', linestyle='-', alpha=0.9,
                                linewidth=3, clip_on=True, zorder=8)
                else:
                    # Normal peak - red color
                    self.ax.plot(energy, height, 'ro', markersize=6, clip_on=True, zorder=5)
                    self.ax.axvline(x=energy, color='red', linestyle='--',
                                  alpha=0.5, linewidth=1, clip_on=True)
                    # Vertical line with peak height
                    self.ax.plot([energy, energy], [y_min, height],
                                color='darkred', linestyle='-', alpha=0.7,
                                linewidth=1.5, clip_on=True, zorder=4)

        # Restore limits
        self.ax.set_xlim(current_xlim)
        self.ax.set_ylim(current_ylim)

        self.canvas.draw()

    def plot_background_overlay(self, bg_energies, bg_counts):
        """
        Display background spectrum as overlay in plot.

        Args:
            bg_energies: Array of background spectrum energies
            bg_counts: Array of background spectrum counts
        """
        if self.current_energies is None or self.current_counts is None:
            return

        # Save current limits
        current_xlim = self.ax.get_xlim()
        current_ylim = self.ax.get_ylim()

        # Redraw base spectrum
        self.ax.clear()

        # Clean data for log scale - prevent negative values
        counts_plot = self.current_counts.copy() if hasattr(self.current_counts, 'copy') else np.array(self.current_counts)
        bg_counts_plot = bg_counts.copy() if hasattr(bg_counts, 'copy') else np.array(bg_counts)
        if self.is_log_scale:
            counts_plot = np.maximum(counts_plot, 0.1)
            counts_plot = np.nan_to_num(counts_plot, nan=0.1, posinf=1e6, neginf=0.1)
            bg_counts_plot = np.maximum(bg_counts_plot, 0.1)
            bg_counts_plot = np.nan_to_num(bg_counts_plot, nan=0.1, posinf=1e6, neginf=0.1)

        # Main spectrum
        if self.plot_style == 'dots':
            self.ax.scatter(self.current_energies, counts_plot, s=1, c='blue', alpha=0.6, label='Spectrum')
        elif self.plot_style == 'lines':
            self.ax.plot(self.current_energies, counts_plot, linewidth=0.8, c='blue', alpha=0.8, label='Spectrum')
        elif self.plot_style == 'filled':
            self.ax.fill_between(self.current_energies, counts_plot, alpha=0.5, color='blue', label='Spectrum')
            self.ax.plot(self.current_energies, counts_plot, linewidth=0.5, c='darkblue', alpha=0.8)

        # Background overlay - orange color
        self.ax.plot(bg_energies, bg_counts_plot, linewidth=0.8, c='orange', alpha=0.7, label='Background', linestyle='--')

        # Settings
        if self.is_log_scale:
            self.ax.set_yscale('log')
        else:
            self.ax.set_yscale('linear')

        self.ax.set_xlabel('Energy (keV)', fontsize=12)
        self.ax.set_ylabel('Counts', fontsize=12)
        self.ax.set_title('Gamma Spectrum', fontsize=14, fontweight='bold')
        self.ax.grid(True, alpha=0.3, which='both')
        self.ax.legend()
        self.ax.set_clip_on(True)

        # Restore limits
        self.ax.set_xlim(current_xlim)
        self.ax.set_ylim(current_ylim)

        self.canvas.draw()

    def show_nuclide_reference_lines(self, nuclide_name, energies):
        """
        Display reference lines for a searched nuclide.

        Args:
            nuclide_name: Nuclide name (e.g. "Cs-137")
            energies: List of tuples (energy, intensity)
        """
        if self.current_energies is None or self.current_counts is None:
            return

        # Save current limits
        current_xlim = self.ax.get_xlim()
        current_ylim = self.ax.get_ylim()

        # Redraw base spectrum preserving selected style
        self.ax.clear()

        # Create channels (indices) for display
        channels = np.arange(len(self.current_counts))

        # Decide whether to use energy or channels
        if self.x_axis_unit == 'channels':
            x_data = channels
            x_label = 'Channel'
        else:
            x_data = self.current_energies
            x_label = 'Energy (keV)'

        # OPTIMIZATION: Downsampling for large data
        if self.use_downsampling and len(x_data) > self.max_plot_points:
            x_plot, y_plot = self._downsample_data(x_data, self.current_counts, self.max_plot_points)
        else:
            x_plot, y_plot = x_data, self.current_counts

        # Clean data for log scale - prevent negative values
        if self.is_log_scale:
            y_plot = np.maximum(y_plot, 0.1)
            y_plot = np.nan_to_num(y_plot, nan=0.1, posinf=1e6, neginf=0.1)

        # Use current plot style (dots/lines/filled)
        if self.plot_style == 'dots':
            self.ax.scatter(x_plot, y_plot, s=1, c='blue', alpha=0.6, label='Spectrum', rasterized=True)
        elif self.plot_style == 'lines':
            self.ax.plot(x_plot, y_plot, linewidth=0.8, c='blue', alpha=0.8, label='Spectrum', rasterized=True)
        elif self.plot_style == 'filled':
            self.ax.fill_between(x_plot, y_plot, alpha=0.5, color='blue', label='Spectrum', rasterized=True)
            self.ax.plot(x_plot, y_plot, linewidth=0.5, c='darkblue', alpha=0.8, rasterized=True)

        # Set scale
        if self.is_log_scale:
            self.ax.set_yscale('log')
        else:
            self.ax.set_yscale('linear')

        # Settings
        self.ax.set_xlabel(x_label, fontsize=12)
        self.ax.set_ylabel('Counts', fontsize=12)
        self.ax.set_title(f'Gamma Spectrum - Reference: {nuclide_name}', fontsize=14, fontweight='bold')
        self.ax.grid(True, alpha=0.3, which='both')
        self.ax.set_clip_on(True)

        # Get Y limits
        ylim = self.ax.get_ylim() if hasattr(self.ax, 'get_ylim') else (1, 1000)
        if self.is_log_scale:
            y_min = max(ylim[0], 1)
        else:
            y_min = max(ylim[0], 0)

        # Draw reference lines for nuclide - PURPLE color
        # STICK SPECTRUM: Line height depends on intensity (professional approach)
        for energy, intensity in energies:
            # Convert energy to X coordinate based on current unit
            if self.x_axis_unit == 'channels':
                # Find nearest channel for given energy
                channel_idx = np.argmin(np.abs(self.current_energies - energy))
                x_pos = channel_idx
            else:
                x_pos = energy

            # Calculate line height based on intensity
            # Intensity is in %, normalize to relative height in plot
            # For log scale use log space, for linear use direct ratio

            if self.is_log_scale:
                # In log scale: height in log space
                log_y_min = np.log10(max(y_min, 1))
                log_y_max = np.log10(ylim[1])
                log_range = log_y_max - log_y_min

                # Height proportional to intensity (10-90% of plot height)
                relative_height = 0.1 + (min(intensity, 100.0) / 100.0) * 0.8
                log_y_top = log_y_min + log_range * relative_height
                y_top = 10 ** log_y_top
            else:
                # In linear scale: height proportional to intensity
                y_range = ylim[1] - y_min
                relative_height = 0.1 + (min(intensity, 100.0) / 100.0) * 0.8
                y_top = y_min + y_range * relative_height

            # Vertical line from bottom to height determined by intensity (STICK)
            self.ax.plot([x_pos, x_pos], [y_min, y_top],
                        color='purple', linestyle='-', alpha=0.8,
                        linewidth=2.5, clip_on=True, zorder=7)

            # Thin dashed line for rest of plot (optional, for orientation)
            if relative_height < 0.85:  # Only if not near top
                self.ax.plot([x_pos, x_pos], [y_top, ylim[1]],
                            color='purple', linestyle=':', alpha=0.3,
                            linewidth=1, clip_on=True, zorder=6)

            # Label with energy and intensity - above stick top
            if self.is_log_scale:
                log_y_top = np.log10(y_top)
                log_offset = (np.log10(ylim[1]) - log_y_top) * 0.05  # 5% above stick
                y_label_pos = 10 ** (log_y_top + log_offset)
            else:
                y_offset = (ylim[1] - y_top) * 0.05  # 5% above stick
                y_label_pos = y_top + y_offset

            self.ax.text(x_pos, y_label_pos, f'{energy:.1f}\n({intensity:.1f}%)',
                       rotation=90, fontsize=8, color='purple',
                       verticalalignment='bottom',
                       horizontalalignment='left',
                       fontweight='bold', alpha=0.9,
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                                edgecolor='purple', alpha=0.7, linewidth=1))

        # DO NOT draw detected peaks - only nuclide reference lines

        # Add legend - only spectrum and reference
        from matplotlib.lines import Line2D
        legend_elements = [
            Line2D([0], [0], color='b', linewidth=0.8, label='Spectrum'),
            Line2D([0], [0], color='purple', linewidth=2, linestyle='--',
                   label=f'{nuclide_name} (reference)', alpha=0.7)
        ]
        self.ax.legend(handles=legend_elements)

        # Restore limits
        self.ax.set_xlim(current_xlim)
        self.ax.set_ylim(current_ylim)

        self.canvas.draw()
