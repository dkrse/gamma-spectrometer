"""
Widget for displaying the time history of the spectrum.
X-axis: Energy (keV)
Y-axis: Time
Each count is displayed as a dot.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFileDialog, QMessageBox
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
from datetime import datetime, timedelta
import csv
from gui.nuclide_list_dialog import NuclideListDialog


class TimeSpectrumWidget(QWidget):
    """Widget for displaying the time history of the spectrum."""

    def __init__(self, nuclide_db=None, parent=None):
        super().__init__(parent)
        self.nuclide_db = nuclide_db  # Nuclide database for search
        self.setup_ui()

        # Data for differential measurement (count rate)
        self.time_points = []           # List of measurement times
        self.spectrum_history = []      # Spectrum history (each spectrum = np array)
        self.previous_spectrum = None   # Previous spectrum
        self.previous_time = None       # Time of previous measurement

        # Settings
        self.max_time_window = 600  # Show last 10 minutes (in seconds)
        self.max_history = 600  # Max 600 spectra (1 point/second = 10min)
        self.start_time = None  # Time of first record

        # Dark mode
        self.dark_mode = False

        # Energy range for display
        self.energy_bins = None

        # Mesh object for heatmap (created at first update)
        self.mesh = None
        self.colorbar = None

        # Nuclide reference lines
        self.reference_lines = []  # List of matplotlib Line2D objects

    def setup_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # Info label
        info_label = QLabel('Count Rate over time (CPS) | Left: Pan/Drag | Right: Rectangle zoom | Wheel: Zoom | Color = Intensity')
        info_label.setStyleSheet('font-size: 11px; padding: 5px;')
        layout.addWidget(info_label)

        # Matplotlib figure
        self.figure = Figure(figsize=(10, 6))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)

        # Set up figure
        self.figure.tight_layout(pad=0.1)
        self.figure.subplots_adjust(left=0.08, right=0.98, top=0.94, bottom=0.10)

        # Initialize plot
        self.ax.set_xlabel('Energy (keV)', fontsize=11)
        self.ax.set_ylabel('Time (seconds)', fontsize=11)
        self.ax.set_title('Gamma Spectrum Time History', fontsize=12, fontweight='bold')
        self.ax.grid(True, alpha=0.3)

        # Add canvas without toolbar
        layout.addWidget(self.canvas, 1)

        # Connect interactive events for zoom
        self.canvas.mpl_connect('scroll_event', self.on_scroll)
        self.canvas.mpl_connect('button_press_event', self.on_mouse_press)
        self.canvas.mpl_connect('button_release_event', self.on_mouse_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_move)

        # For rectangle zoom (right button)
        self.zoom_start = None
        self.zoom_rect = None

        # For pan/drag (left button)
        self.pan_active = False
        self.pan_start_x = None
        self.pan_start_y = None
        self.pan_xlim = None
        self.pan_ylim = None

    def set_dark_mode(self, enabled):
        """Sets dark mode for the plot."""
        self.dark_mode = enabled

        if enabled:
            # Dark mode colors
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
            self.ax.grid(True, alpha=0.3, color='#505050')

            # Change colormap on mesh if it exists
            if self.mesh is not None:
                self.mesh.set_cmap('hot')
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
            self.ax.grid(True, alpha=0.3, color='gray')

            # Change colormap on mesh if it exists
            if self.mesh is not None:
                self.mesh.set_cmap('viridis')

        self.canvas.draw()

    def add_spectrum_data(self, energies, counts):
        """
        Adds new spectrum to the time history.
        Calculates count rate (CPS) as difference from previous spectrum.

        Args:
            energies: numpy array of energies (keV)
            counts: numpy array of counts per channel (cumulative)
        """
        current_time = datetime.now()

        # Set start time on first call
        if self.start_time is None:
            self.start_time = current_time
            self.energy_bins = energies  # Save energy bins

        # Calculate relative time in seconds
        time_offset = (current_time - self.start_time).total_seconds()

        # If this is the first measurement, just save and return
        if self.previous_spectrum is None:
            self.previous_spectrum = counts.copy()
            self.previous_time = time_offset
            return

        # Calculate DIFFERENTIAL SPECTRUM (new counts since last measurement)
        delta_time = time_offset - self.previous_time
        if delta_time <= 0:
            return  # Cannot divide by zero

        # Delta counts = new counts - old counts
        delta_counts = counts - self.previous_spectrum

        # Count rate (CPS) = delta_counts / delta_time
        count_rate = delta_counts / delta_time

        # Prevent negative values (can occur on device restart)
        count_rate = np.maximum(count_rate, 0)

        # Save to history
        self.time_points.append(time_offset)
        self.spectrum_history.append(count_rate)

        # Keep only last max_history records
        if len(self.time_points) > self.max_history:
            self.time_points = self.time_points[-self.max_history:]
            self.spectrum_history = self.spectrum_history[-self.max_history:]

        # Update for next measurement
        self.previous_spectrum = counts.copy()
        self.previous_time = time_offset

        # Update display
        self.update_plot()

    def update_plot(self):
        """Updates the plot display as a count rate heatmap."""
        if len(self.time_points) == 0 or self.energy_bins is None:
            return

        # Create 2D matrix for heatmap
        # Rows = time points, Columns = energy channels
        heatmap_data = np.array(self.spectrum_history)

        # Ensure no negative values or NaN
        heatmap_data = np.maximum(heatmap_data, 0)
        heatmap_data = np.nan_to_num(heatmap_data, nan=0.0, posinf=0.0, neginf=0.0)

        # Use logarithmic scale for better visualization
        # For values close to 0, log10(x+1) ~= 0
        # For values > 10, log10(x+1) grows logarithmically
        heatmap_log = np.log10(heatmap_data + 1)  # +1 to avoid log(0)

        # Make sure result is clean
        heatmap_log = np.nan_to_num(heatmap_log, nan=0.0, posinf=10.0, neginf=0.0)

        # Calculate relative time against most recent measurement
        # Most recent = 0, oldest = -max_time
        latest_time = self.time_points[-1]
        relative_times = np.array([t - latest_time for t in self.time_points])

        # FIXED Y-axis limits (always the same, independent of data count)
        y_min = -self.max_time_window
        y_max = 0

        # Create grid for pcolormesh - each time point has a width
        time_step = 1.0  # Each point has 1s width on Y-axis
        y_edges = []
        for rt in relative_times:
            y_edges.append(rt - time_step/2)
        y_edges.append(relative_times[-1] + time_step/2)
        y_edges = np.array(y_edges)

        # X-axis edges (energy bins) - need to create edges
        # For N bins we need N+1 edges
        if len(self.energy_bins) > 1:
            energy_step = self.energy_bins[1] - self.energy_bins[0]
            x_edges = np.concatenate([
                [self.energy_bins[0] - energy_step/2],
                self.energy_bins[:-1] + energy_step/2,
                [self.energy_bins[-1] + energy_step/2]
            ])
        else:
            x_edges = self.energy_bins

        # Save current limits
        save_limits = hasattr(self, '_user_zoomed') and self._user_zoomed
        if save_limits:
            current_xlim = self.ax.get_xlim()
            current_ylim = self.ax.get_ylim()

        # Remove old mesh if it exists
        if self.mesh is not None:
            self.mesh.remove()

        # Create new mesh
        cmap = 'hot' if self.dark_mode else 'viridis'

        # Set min/max values for colorbar
        vmin = 0
        vmax = np.max(heatmap_log) if np.max(heatmap_log) > 0 else 1.0

        self.mesh = self.ax.pcolormesh(
            x_edges,
            y_edges,
            heatmap_log,
            cmap=cmap,
            shading='flat',
            rasterized=True,
            vmin=vmin,
            vmax=vmax
        )

        # Create colorbar only once
        if self.colorbar is None:
            self.colorbar = self.figure.colorbar(self.mesh, ax=self.ax, label='log10(CPS + 1)')

            # Axis and title settings (only at initialization)
            self.ax.set_xlabel('Energy (keV)', fontsize=11)
            self.ax.set_ylabel('Time (s)', fontsize=11)
            self.ax.set_title('Count Rate over time (heatmap)', fontsize=12, fontweight='bold')
            self.ax.grid(False)
        else:
            # Update colorbar
            self.colorbar.update_normal(self.mesh)

        # Restore limits
        if save_limits:
            # Keep zoom
            self.ax.set_xlim(current_xlim)
            self.ax.set_ylim(current_ylim)
        else:
            # Default view - FIXED limits
            if len(self.energy_bins) > 0:
                self.ax.set_xlim(self.energy_bins[0], self.energy_bins[-1])
            self.ax.set_ylim(y_min, y_max)

        # Redraw
        self.canvas.draw_idle()

    def clear_data(self):
        """Clears all data."""
        self.time_points = []
        self.spectrum_history = []
        self.previous_spectrum = None
        self.previous_time = None
        self.start_time = None
        self.energy_bins = None

        # Remove mesh if it exists
        if self.mesh is not None:
            try:
                self.mesh.remove()
            except:
                pass
            self.mesh = None

        # Remove colorbar if it exists
        if self.colorbar is not None:
            try:
                self.colorbar.remove()
            except:
                pass
            self.colorbar = None

        # Remove reference lines
        self.reference_lines = []

        self.ax.clear()
        self.ax.set_xlabel('Energy (keV)', fontsize=11)
        self.ax.set_ylabel('Time (seconds)', fontsize=11)
        self.ax.set_title('Count Rate over time (heatmap)', fontsize=12, fontweight='bold')
        self.canvas.draw()

    def set_time_window(self, seconds):
        """
        Sets the time window for display.

        Args:
            seconds: Number of seconds of history to display
        """
        self.max_time_window = seconds
        # Keep 1 point per second for better visualization
        self.max_history = int(seconds)
        self.update_plot()

    def get_data_count(self):
        """Returns the number of recorded time points."""
        return len(self.time_points)

    def save_to_csv(self):
        """Saves the time plot to a CSV file."""
        if len(self.time_points) == 0 or self.energy_bins is None:
            QMessageBox.warning(self, "Error", "No data to save.")
            return

        # Open file dialog
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save time plot",
            "time_spectrum.csv",
            "CSV files (*.csv);;All files (*.*)"
        )

        if not file_path:
            return

        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # Header: time + energy bins
                header = ['Time_s'] + [f'E_{e:.2f}_keV' for e in self.energy_bins]
                writer.writerow(header)

                # Write each time point and its spectrum
                for time_point, spectrum in zip(self.time_points, self.spectrum_history):
                    row = [time_point] + spectrum.tolist()
                    writer.writerow(row)

            QMessageBox.information(self, "Success", f"Time plot saved to:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save file:\n{str(e)}")

    def load_from_csv(self):
        """Loads the time plot from a CSV file."""
        # Open file dialog
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Load time plot",
            "",
            "CSV files (*.csv);;All files (*.*)"
        )

        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)

                # Read header
                header = next(reader)

                # Extract energy bins from header
                energy_bins = []
                for col in header[1:]:  # Skip first column (Time_s)
                    # Format: E_123.45_keV
                    try:
                        energy_str = col.split('_')[1]
                        energy_bins.append(float(energy_str))
                    except:
                        pass

                if len(energy_bins) == 0:
                    QMessageBox.critical(self, "Error", "Failed to load energy bins from CSV.")
                    return

                self.energy_bins = np.array(energy_bins)

                # Clear old data
                self.time_points = []
                self.spectrum_history = []

                # Read data
                for row in reader:
                    if len(row) < 2:
                        continue

                    time_point = float(row[0])
                    spectrum = np.array([float(x) for x in row[1:]])

                    self.time_points.append(time_point)
                    self.spectrum_history.append(spectrum)

                # Set start time
                if len(self.time_points) > 0:
                    self.start_time = datetime.now() - timedelta(seconds=self.time_points[-1])
                    # Set previous for possible further measurements
                    self.previous_time = self.time_points[-1]
                    # previous_spectrum left None, as we don't have cumulative data

                # Update display
                self.update_plot()

                QMessageBox.information(
                    self,
                    "Success",
                    f"Loaded {len(self.time_points)} time points\n"
                    f"Energy range: {self.energy_bins[0]:.1f} - {self.energy_bins[-1]:.1f} keV"
                )

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load file:\n{str(e)}")

    def reset_zoom(self):
        """Resets zoom to original values."""
        # Cancel user zoom
        if hasattr(self, '_user_xlim'):
            delattr(self, '_user_xlim')
        if hasattr(self, '_user_zoomed'):
            delattr(self, '_user_zoomed')

        # Set limits to fixed range
        if len(self.energy_bins) > 0:
            self.ax.set_xlim(self.energy_bins[0], self.energy_bins[-1])

        y_min = -self.max_time_window
        y_max = 0
        self.ax.set_ylim(y_min, y_max)

        self.canvas.draw_idle()

    def on_scroll(self, event):
        """Mouse wheel zoom - same as in main plot."""
        if event.inaxes != self.ax:
            return

        # Get current limits
        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()

        # Get cursor position
        xdata = event.xdata
        ydata = event.ydata

        if xdata is None or ydata is None:
            return

        # Zoom factor
        base_scale = 1.2
        if event.button == 'up':
            # Scroll up = Zoom IN
            scale_factor = 1 / base_scale
        elif event.button == 'down':
            # Scroll down = Zoom OUT
            scale_factor = base_scale
        else:
            return

        # New limits centered on cursor position
        new_xlim = [
            xdata - (xdata - xlim[0]) * scale_factor,
            xdata + (xlim[1] - xdata) * scale_factor
        ]

        new_ylim = [
            ydata - (ydata - ylim[0]) * scale_factor,
            ydata + (ylim[1] - ydata) * scale_factor
        ]

        # Apply new limits
        self.ax.set_xlim(new_xlim)
        self.ax.set_ylim(new_ylim)

        # Mark that user zoomed
        self._user_xlim = new_xlim
        self._user_zoomed = True

        self.canvas.draw_idle()

    def on_mouse_press(self, event):
        """Handles mouse button press - left=pan, right=zoom."""
        if event.inaxes != self.ax:
            return

        if event.button == 1:  # Left button = pan
            self.pan_active = True
            self.pan_start_x = event.xdata
            self.pan_start_y = event.ydata
            self.pan_xlim = self.ax.get_xlim()
            self.pan_ylim = self.ax.get_ylim()

        elif event.button == 3:  # Right button = rectangle zoom
            self.zoom_start = (event.xdata, event.ydata)

    def on_mouse_move(self, event):
        """Handles mouse movement - for pan or drawing zoom rectangle."""
        if event.inaxes != self.ax:
            return

        # Pan with left button
        if self.pan_active:
            if self.pan_start_x is None or self.pan_start_y is None:
                return

            # Calculate difference
            dx = event.xdata - self.pan_start_x
            dy = event.ydata - self.pan_start_y

            # New limits
            new_x_min = self.pan_xlim[0] - dx
            new_x_max = self.pan_xlim[1] - dx
            new_y_min = self.pan_ylim[0] - dy
            new_y_max = self.pan_ylim[1] - dy

            # Apply new limits
            self.ax.set_xlim([new_x_min, new_x_max])
            self.ax.set_ylim([new_y_min, new_y_max])

            # Mark that user panned
            self._user_zoomed = True

            self.canvas.draw_idle()

        # Draw zoom rectangle with right button
        elif self.zoom_start is not None:
            # Remove old rectangle
            if self.zoom_rect is not None:
                self.zoom_rect.remove()
                self.zoom_rect = None

            # Draw new rectangle
            x0, y0 = self.zoom_start
            x1, y1 = event.xdata, event.ydata

            from matplotlib.patches import Rectangle
            width = x1 - x0
            height = y1 - y0

            color = '#64B5F6' if self.dark_mode else '#1976D2'
            self.zoom_rect = Rectangle(
                (x0, y0), width, height,
                fill=False,
                edgecolor=color,
                linewidth=2,
                linestyle='--',
                alpha=0.5
            )
            self.ax.add_patch(self.zoom_rect)
            self.canvas.draw_idle()

    def on_mouse_release(self, event):
        """Handles mouse button release."""
        # Release left button = end pan
        if event.button == 1:
            self.pan_active = False
            self.pan_start_x = None
            self.pan_start_y = None
            self.pan_xlim = None
            self.pan_ylim = None
            return

        # Release right button = apply rectangle zoom
        if self.zoom_start is None or event.button != 3:
            return

        if event.inaxes != self.ax:
            self.zoom_start = None
            if self.zoom_rect is not None:
                self.zoom_rect.remove()
                self.zoom_rect = None
                self.canvas.draw_idle()
            return

        # Get coordinates
        x0, y0 = self.zoom_start
        x1, y1 = event.xdata, event.ydata

        # Remove rectangle
        if self.zoom_rect is not None:
            self.zoom_rect.remove()
            self.zoom_rect = None

        # Apply zoom
        if abs(x1 - x0) > 0.01 and abs(y1 - y0) > 0.01:  # Min size
            new_xlim = sorted([x0, x1])
            self.ax.set_xlim(new_xlim)
            self.ax.set_ylim(sorted([y0, y1]))

            # Mark that user zoomed
            self._user_xlim = new_xlim
            self._user_zoomed = True

            self.canvas.draw_idle()

        self.zoom_start = None

    def search_nuclide(self):
        """Opens dialog for nuclide search and shows reference lines."""
        if self.nuclide_db is None:
            QMessageBox.warning(
                self,
                "Error",
                "Nuclide database is not available."
            )
            return

        if self.energy_bins is None:
            QMessageBox.warning(
                self,
                "Error",
                "Load a spectrum first!"
            )
            return

        # Open nuclide selection dialog
        dialog = NuclideListDialog(self.nuclide_db, self, self)
        if dialog.exec():
            # Successfully selected nuclide
            nuclide = dialog.selected_nuclide
            if nuclide:
                # Get energies from database
                energies_data = self.nuclide_db.get_nuclide_energies(nuclide)

                if not energies_data:
                    # Nuclide has no defined energies
                    info = self.nuclide_db.get_nuclide_info(nuclide)
                    name = info.get('name', nuclide) if info else nuclide
                    note = info.get('note', '') if info else ''

                    # Special handling for Ra-228
                    if nuclide == 'Ra-228':
                        from PyQt6.QtWidgets import QMessageBox
                        reply = QMessageBox.question(
                            self,
                            "Ra-228 - Beta emitter",
                            f"{name} ({nuclide}) is a pure beta emitter without gamma lines.\n\n"
                            f"{note}\n\n"
                            f"Do you want to show Ac-228 lines instead?",
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                        )
                        if reply == QMessageBox.StandardButton.Yes:
                            # Show Ac-228
                            ac228_energies = self.nuclide_db.get_nuclide_energies('Ac-228')
                            if ac228_energies:
                                energies = [e[0] for e in ac228_energies]
                                self.draw_reference_lines('Ac-228 (Ra-228 daughter)', energies)
                                QMessageBox.information(
                                    self,
                                    "Success",
                                    f"Reference lines shown for Ac-228 (daughter product of Ra-228)\n"
                                    f"Number of lines: {len(energies)}"
                                )
                        return

                    # For other nuclides without lines
                    message = f"{name} ({nuclide}) has no defined gamma lines in the database.\n\n"
                    message += f"This nuclide does not emit gamma radiation or lines are not available."
                    if note:
                        message += f"\n\nNote: {note}"

                    QMessageBox.warning(
                        self,
                        "No gamma lines",
                        message
                    )
                    return

                # Extract only energies (first element from tuple (energy, intensity))
                energies = [e[0] for e in energies_data]

                self.draw_reference_lines(nuclide, energies)
                QMessageBox.information(
                    self,
                    "Success",
                    f"Reference lines shown for {nuclide}\n"
                    f"Number of lines: {len(energies)}"
                )

    def draw_reference_lines(self, nuclide_name, energies):
        """Draws vertical reference lines for selected energies."""
        # Line color
        line_color = '#FF6B6B' if self.dark_mode else '#E74C3C'

        # Get current Y-limits
        ylim = self.ax.get_ylim()

        # Draw vertical lines for each energy
        for energy in energies:
            line = self.ax.axvline(
                x=energy,
                color=line_color,
                linestyle='--',
                linewidth=1.5,
                alpha=0.7,
                label=f'{nuclide_name}: {energy:.1f} keV'
            )
            self.reference_lines.append(line)

        # Redraw plot
        self.canvas.draw_idle()

    def clear_reference_lines(self):
        """Removes all reference lines from the plot."""
        if len(self.reference_lines) == 0:
            QMessageBox.information(
                self,
                "Info",
                "No reference lines to remove."
            )
            return

        # Remove all lines from plot
        for line in self.reference_lines:
            line.remove()

        self.reference_lines = []

        # Redraw plot
        self.canvas.draw_idle()

        QMessageBox.information(
            self,
            "Success",
            "Reference lines have been removed."
        )
