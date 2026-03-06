"""
Main spectrum analyzer - combines peak detection and radionuclide identification.
"""

import numpy as np
from .peak_finder import PeakFinder
from .radionuclide_db import RadionuclideDatabase


class SpectrumAnalyzer:
    """Main class for gamma spectrum analysis."""

    def __init__(self):
        self.peak_finder = PeakFinder()
        self.nuclide_db = RadionuclideDatabase()
        self.spectrum_data = None
        self.energies = None
        self.peaks = []
        self.identified_nuclides = {}

        # Background subtraction
        self.background_data = None
        self.background_energies = None
        self.background_subtracted = False
        self.original_spectrum_data = None

    def load_spectrum_from_device(self, device, max_retries=3):
        """
        Loads spectrum from RadiaCode device with retry mechanism.

        Args:
            device: RadiaCode device (from radiacode library)
            max_retries: Maximum number of attempts on USB timeout

        Returns:
            True if successful, False otherwise
        """
        import time

        for attempt in range(max_retries):
            try:
                print(f"[DEBUG] Loading spectrum from RadiaCode (attempt {attempt + 1}/{max_retries})...")

                # Attempt to load spectrum
                spectrum = device.spectrum()
                print(f"[DEBUG] Spectrum loaded, channels: {len(spectrum.counts)}")

                self.spectrum_data = np.array(spectrum.counts)

                # Calculate energies based on calibration
                a0, a1, a2 = spectrum.a0, spectrum.a1, spectrum.a2
                print(f"[DEBUG] Calibration: a0={a0:.3f}, a1={a1:.3f}, a2={a2:.6f}")

                channels = np.arange(len(self.spectrum_data))
                self.energies = a0 + a1 * channels + a2 * channels * channels

                print(f"[DEBUG] Energy range: {np.min(self.energies):.1f} - {np.max(self.energies):.1f} keV")
                print(f"[DEBUG] Counts range: {np.min(self.spectrum_data):.0f} - {np.max(self.spectrum_data):.0f}")

                return True

            except Exception as e:
                error_msg = str(e)
                print(f"[ERROR] Attempt {attempt + 1} failed: {error_msg}")

                # USB timeout - retry
                if 'timeout' in error_msg.lower() or 'USBTimeoutError' in str(type(e).__name__):
                    if attempt < max_retries - 1:
                        wait_time = 1 + attempt  # 1s, 2s, 3s
                        print(f"[INFO] USB timeout, waiting {wait_time}s before next attempt...")
                        time.sleep(wait_time)
                        continue
                    else:
                        print(f"[ERROR] USB timeout after {max_retries} attempts")
                        return False
                else:
                    # Other error - cannot fix
                    print(f"[ERROR] Error loading spectrum: {e}")
                    import traceback
                    traceback.print_exc()
                    return False

        return False

    def load_spectrum_from_file(self, filename):
        """
        Loads spectrum from file.

        Supported formats:
        - .txt: two columns (energy, counts)
        - .csv: two columns (energy, counts)
        - .npz: numpy array
        """
        try:
            if filename.endswith('.npz'):
                data = np.load(filename)
                self.energies = data['energies']
                self.spectrum_data = data['counts']
            elif filename.endswith('.csv'):
                # Load CSV handling multiple headers
                energies_list = []
                counts_list = []
                has_three_columns = False

                with open(filename, 'r') as f:
                    for line_num, line in enumerate(f):
                        line = line.strip()

                        # Skip empty lines
                        if not line:
                            continue

                        # Skip comments starting with #
                        if line.startswith('#'):
                            continue

                        # Skip header
                        if 'Channel' in line or 'Energy' in line or 'Counts' in line:
                            # Detect format from header
                            if 'Channel,Energy_keV,Counts' in line:
                                has_three_columns = True
                            continue

                        try:
                            parts = line.split(',')

                            if has_three_columns and len(parts) >= 3:
                                # Our format: Channel, Energy_keV, Counts
                                channel = int(parts[0].strip())
                                energy = float(parts[1].strip())
                                count = float(parts[2].strip())
                                energies_list.append(energy)
                                counts_list.append(count)
                            elif len(parts) >= 2:
                                # Old format: energy, counts
                                energy = float(parts[0].strip())
                                count = float(parts[1].strip())
                                energies_list.append(energy)
                                counts_list.append(count)
                        except (ValueError, IndexError) as e:
                            # Skip invalid lines
                            print(f"[WARNING] Skipping invalid line: {line[:50]}")
                            continue

                self.energies = np.array(energies_list)
                self.spectrum_data = np.array(counts_list)
                print(f"[INFO] Loaded: {len(self.energies)} points from CSV")
            elif filename.endswith('.txt'):
                # Load TXT skipping comments (#)
                data = np.loadtxt(filename, comments='#')

                if data.ndim == 2:
                    # 2D array (multiple columns)
                    if data.shape[1] >= 3:
                        # Format: Channel, Energy, Counts
                        self.energies = data[:, 1]
                        self.spectrum_data = data[:, 2]
                    elif data.shape[1] >= 2:
                        # Old format: Energy, Counts
                        self.energies = data[:, 0]
                        self.spectrum_data = data[:, 1]
                    else:
                        raise ValueError("TXT file has wrong number of columns")
                else:
                    # 1D array - counts only, auto-generate energies
                    self.spectrum_data = data
                    self.energies = np.arange(len(self.spectrum_data)) * 3.0

                print(f"[INFO] Loaded: {len(self.energies)} points from TXT")
            else:
                raise ValueError(f"Unsupported file format: {filename}")

            return True
        except Exception as e:
            print(f"Error loading spectrum from file: {e}")
            return False

    def save_spectrum_to_file(self, filename, include_metadata=True):
        """
        Saves spectrum to file.

        Args:
            filename: Path to output file
            include_metadata: Add metadata to CSV/TXT (True/False)

        Returns:
            True if successful, False otherwise
        """
        if self.spectrum_data is None or self.energies is None:
            return False

        try:
            if filename.endswith('.npz'):
                # NPZ format - compact binary
                np.savez(filename, energies=self.energies, counts=self.spectrum_data)

            elif filename.endswith('.csv'):
                # CSV format with metadata
                with open(filename, 'w') as f:
                    if include_metadata:
                        # Metadata as comments
                        f.write(f"# RadiaCode Gamma Spectrum Export\n")
                        f.write(f"# Total Counts: {np.sum(self.spectrum_data):.0f}\n")
                        f.write(f"# Channels: {len(self.spectrum_data)}\n")
                        f.write(f"# Energy Range: {np.min(self.energies):.1f} - {np.max(self.energies):.1f} keV\n")
                        if self.background_subtracted:
                            f.write(f"# Background Subtracted: Yes\n")
                        else:
                            f.write(f"# Background Subtracted: No\n")
                        f.write(f"#\n")

                    # Header
                    f.write("Channel,Energy_keV,Counts\n")

                    # Data
                    for i, (energy, count) in enumerate(zip(self.energies, self.spectrum_data)):
                        f.write(f"{i},{energy:.2f},{count:.0f}\n")

            elif filename.endswith('.txt'):
                # TXT format - tab-separated
                with open(filename, 'w') as f:
                    if include_metadata:
                        f.write(f"# RadiaCode Gamma Spectrum Export\n")
                        f.write(f"# Total Counts: {np.sum(self.spectrum_data):.0f}\n")
                        f.write(f"# Channels: {len(self.spectrum_data)}\n")
                        f.write(f"# Energy Range: {np.min(self.energies):.1f} - {np.max(self.energies):.1f} keV\n")
                        if self.background_subtracted:
                            f.write(f"# Background Subtracted: Yes\n")
                        else:
                            f.write(f"# Background Subtracted: No\n")
                        f.write(f"#\n")

                    # Header
                    f.write("# Channel\tEnergy (keV)\tCounts\n")

                    # Data
                    for i, (energy, count) in enumerate(zip(self.energies, self.spectrum_data)):
                        f.write(f"{i}\t{energy:.2f}\t{count:.0f}\n")

            else:
                # Unknown extension, use CSV as default
                if not filename.endswith('.csv'):
                    filename = filename + '.csv'

                with open(filename, 'w') as f:
                    if include_metadata:
                        f.write(f"# RadiaCode Gamma Spectrum Export\n")
                        f.write(f"# Total Counts: {np.sum(self.spectrum_data):.0f}\n")
                        f.write(f"# Channels: {len(self.spectrum_data)}\n")
                        f.write(f"# Energy Range: {np.min(self.energies):.1f} - {np.max(self.energies):.1f} keV\n")
                        if self.background_subtracted:
                            f.write(f"# Background Subtracted: Yes\n")
                        else:
                            f.write(f"# Background Subtracted: No\n")
                        f.write(f"#\n")

                    f.write("Channel,Energy_keV,Counts\n")
                    for i, (energy, count) in enumerate(zip(self.energies, self.spectrum_data)):
                        f.write(f"{i},{energy:.2f},{count:.0f}\n")

            return True

        except Exception as e:
            print(f"Error saving spectrum: {e}")
            return False

    def create_demo_spectrum(self):
        """Creates a demo spectrum for testing."""
        # Create 1024 channels, 3 keV/channel
        channels = 1024
        self.energies = np.arange(channels) * 3.0

        # Create background
        self.spectrum_data = np.random.poisson(50, channels).astype(float)

        # Add several peaks (Cs-137, Co-60, K-40)
        self._add_gaussian_peak(661.7, 5000, 30)   # Cs-137
        self._add_gaussian_peak(1173.2, 2000, 35)  # Co-60
        self._add_gaussian_peak(1332.5, 2000, 35)  # Co-60
        self._add_gaussian_peak(1460.8, 1000, 40)  # K-40
        self._add_gaussian_peak(511.0, 800, 25)    # Annihilation

        return True

    def _add_gaussian_peak(self, energy, height, width):
        """Adds a Gaussian peak to the spectrum."""
        # Find channel for given energy
        channel = np.argmin(np.abs(self.energies - energy))

        # Create Gaussian peak
        sigma = width / 2.355  # FWHM -> sigma
        x = np.arange(len(self.spectrum_data))
        peak = height * np.exp(-0.5 * ((x - channel) / sigma) ** 2)

        self.spectrum_data += peak

    def analyze_spectrum(self, method='advanced', sensitivity=0.5):
        """
        Analyzes spectrum - finds peaks and identifies nuclides.

        Args:
            method: 'simple' or 'advanced'
            sensitivity: Detection sensitivity (0.0 - 1.0)

        Returns:
            Dictionary with analysis results
        """
        if self.spectrum_data is None or self.energies is None:
            return {'error': 'No spectrum loaded'}

        # Peak detection
        if method == 'simple':
            self.peaks = self.peak_finder.find_peaks_simple(
                self.spectrum_data, self.energies,
                prominence_factor=2.0 + (1.0 - sensitivity) * 3.0
            )
        else:
            self.peaks = self.peak_finder.find_peaks_advanced(
                self.spectrum_data, self.energies,
                sensitivity=sensitivity
            )

        # Nuclide identification
        self.identified_nuclides = {}
        for peak in self.peaks:
            matches = self.nuclide_db.identify_peak(peak['energy'])
            if matches:
                peak['matches'] = matches
                # Add to identified nuclides list
                for nuclide, db_energy, intensity, diff in matches[:3]:  # Top 3 matches
                    if nuclide not in self.identified_nuclides:
                        self.identified_nuclides[nuclide] = []
                    self.identified_nuclides[nuclide].append({
                        'peak_energy': peak['energy'],
                        'db_energy': db_energy,
                        'intensity': intensity,
                        'difference': diff,
                        'peak_height': peak['height']
                    })

        # Calculate confidence for each nuclide
        for nuclide in self.identified_nuclides:
            peaks_found = len(self.identified_nuclides[nuclide])
            peaks_expected = len(self.nuclide_db.get_nuclide_energies(nuclide))
            if peaks_expected > 0:
                confidence = min(100, (peaks_found / peaks_expected) * 100)
            else:
                confidence = 50
            self.identified_nuclides[nuclide].append({'confidence': confidence})

        return {
            'peaks_found': len(self.peaks),
            'nuclides_identified': len(self.identified_nuclides),
            'peaks': self.peaks,
            'nuclides': self.identified_nuclides
        }

    def get_spectrum_statistics(self):
        """Returns spectrum statistics."""
        if self.spectrum_data is None:
            return None

        return {
            'total_counts': np.sum(self.spectrum_data),
            'max_counts': np.max(self.spectrum_data),
            'mean_counts': np.mean(self.spectrum_data),
            'energy_range': (np.min(self.energies), np.max(self.energies)),
            'channels': len(self.spectrum_data)
        }

    def get_nuclide_report(self):
        """Creates a text report of identified nuclides."""
        if not self.identified_nuclides:
            return "No nuclides were identified."

        report = "=== IDENTIFIED RADIONUCLIDES ===\n\n"

        # Sort by number of found peaks
        sorted_nuclides = sorted(
            self.identified_nuclides.items(),
            key=lambda x: len([p for p in x[1] if 'peak_energy' in p]),
            reverse=True
        )

        for nuclide, peaks in sorted_nuclides:
            # Find confidence (it is the last entry)
            confidence = 50
            peak_list = [p for p in peaks if 'peak_energy' in p]

            if peaks and 'confidence' in peaks[-1]:
                confidence = peaks[-1]['confidence']

            report += f"\n{nuclide} (Confidence: {confidence:.0f}%)\n"
            report += "-" * 50 + "\n"

            for peak in peak_list:
                report += (f"  Energy: {peak['peak_energy']:.1f} keV "
                          f"(DB: {peak['db_energy']:.1f} keV, "
                          f"Delta: {peak['difference']:.1f} keV)\n"
                          f"  Intensity: {peak['intensity']:.1f}%, "
                          f"Peak height: {peak['peak_height']:.0f}\n\n")

        return report

    def load_background_from_file(self, filename):
        """
        Loads background spectrum from file.

        Args:
            filename: Path to background spectrum file

        Returns:
            True if successful, False otherwise
        """
        try:
            if filename.endswith('.npz'):
                data = np.load(filename)
                self.background_energies = data['energies']
                self.background_data = data['counts']

            elif filename.endswith('.csv'):
                # Load CSV with same logic as main spectrum
                energies_list = []
                counts_list = []
                has_three_columns = False

                with open(filename, 'r') as f:
                    for line_num, line in enumerate(f):
                        line = line.strip()

                        # Skip empty lines
                        if not line:
                            continue

                        # Skip comments starting with #
                        if line.startswith('#'):
                            continue

                        # Skip header
                        if 'Channel' in line or 'Energy' in line or 'Counts' in line:
                            # Detect format from header
                            if 'Channel,Energy_keV,Counts' in line:
                                has_three_columns = True
                            continue

                        try:
                            parts = line.split(',')

                            if has_three_columns and len(parts) >= 3:
                                # Our format: Channel, Energy_keV, Counts
                                channel = int(parts[0].strip())
                                energy = float(parts[1].strip())
                                count = float(parts[2].strip())
                                energies_list.append(energy)
                                counts_list.append(count)
                            elif len(parts) >= 2:
                                # Old format: energy, counts
                                energy = float(parts[0].strip())
                                count = float(parts[1].strip())
                                energies_list.append(energy)
                                counts_list.append(count)
                        except (ValueError, IndexError) as e:
                            # Skip invalid lines
                            continue

                self.background_energies = np.array(energies_list)
                self.background_data = np.array(counts_list)

            elif filename.endswith('.txt'):
                # Load TXT skipping comments (#)
                data = np.loadtxt(filename, comments='#')

                if data.ndim == 2:
                    # 2D array (multiple columns)
                    if data.shape[1] >= 3:
                        # Format: Channel, Energy, Counts
                        self.background_energies = data[:, 1]
                        self.background_data = data[:, 2]
                    elif data.shape[1] >= 2:
                        # Old format: Energy, Counts
                        self.background_energies = data[:, 0]
                        self.background_data = data[:, 1]
                    else:
                        raise ValueError("TXT file has wrong number of columns")
                else:
                    # 1D array - counts only, auto-generate energies
                    self.background_data = data
                    self.background_energies = np.arange(len(self.background_data)) * 3.0

            else:
                raise ValueError(f"Unsupported file format: {filename}")

            print(f"[INFO] Background loaded: {len(self.background_data)} points")
            return True

        except Exception as e:
            print(f"Error loading background spectrum: {e}")
            import traceback
            traceback.print_exc()
            return False

    def subtract_background(self, scale_factor=1.0):
        """
        Subtracts background spectrum from current spectrum.

        Args:
            scale_factor: Background scaling factor (1.0 = no scaling)

        Returns:
            True if successful, False otherwise
        """
        if self.spectrum_data is None:
            print("[ERROR] No spectrum loaded")
            return False

        if self.background_data is None:
            print("[ERROR] No background spectrum loaded")
            return False

        # Save original if not saved yet
        if self.original_spectrum_data is None:
            self.original_spectrum_data = self.spectrum_data.copy()

        try:
            # Interpolate background to same energies as spectrum
            if len(self.background_energies) != len(self.energies) or \
               not np.allclose(self.background_energies, self.energies):
                # Interpolate background to spectrum energies
                background_interp = np.interp(
                    self.energies,
                    self.background_energies,
                    self.background_data
                )
            else:
                background_interp = self.background_data

            # Subtract background with scaling
            subtracted = self.original_spectrum_data - (background_interp * scale_factor)

            # Replace negative values with zeros
            subtracted[subtracted < 0] = 0

            self.spectrum_data = subtracted
            self.background_subtracted = True

            print(f"[INFO] Background subtracted (scale factor: {scale_factor})")
            return True

        except Exception as e:
            print(f"Error subtracting background: {e}")
            return False

    def restore_original_spectrum(self):
        """
        Restores the original spectrum (before background subtraction).

        Returns:
            True if successful, False otherwise
        """
        if self.original_spectrum_data is None:
            print("[INFO] No original spectrum saved")
            return False

        self.spectrum_data = self.original_spectrum_data.copy()
        self.background_subtracted = False
        print("[INFO] Original spectrum restored")
        return True

    def clear_background(self):
        """Clears the loaded background spectrum."""
        self.background_data = None
        self.background_energies = None
        if self.original_spectrum_data is not None:
            self.restore_original_spectrum()
        print("[INFO] Background cleared")
