"""
Peak detection algorithms for gamma spectra.
"""

import numpy as np
from scipy.signal import find_peaks, savgol_filter
from scipy.ndimage import gaussian_filter1d


class PeakFinder:
    """Class for finding peaks in a spectrum."""

    def __init__(self):
        self.peaks = []
        self.peak_properties = {}

    def find_peaks_simple(self, spectrum, energies, prominence_factor=5.0, min_distance=10):
        """
        Simple peak detection using scipy.

        Args:
            spectrum: Array of counts
            energies: Array of energies
            prominence_factor: Peak prominence factor (multiple of std. deviation)
            min_distance: Minimum distance between peaks in points

        Returns:
            List of dicts with peak info (index, energy, height, width)
        """
        # Adapt parameters based on spectrum size
        spectrum_size = len(spectrum)
        adaptive_sigma = max(1, min(3, spectrum_size // 50))
        adaptive_distance = max(2, min(min_distance, spectrum_size // 20))
        max_width = min(100, spectrum_size // 3)

        # Smooth spectrum for better detection
        smoothed = self._smooth_spectrum(spectrum, sigma=adaptive_sigma)

        # Calculate detection threshold
        background = np.median(spectrum)
        noise = np.std(spectrum[spectrum < np.percentile(spectrum, 75)])
        prominence = background + prominence_factor * noise

        # Minimum peak height
        height_threshold = np.percentile(spectrum, 90)

        # Find peaks with strict criteria
        peak_indices, properties = find_peaks(
            smoothed,
            prominence=prominence,
            distance=adaptive_distance,
            width=(2, max_width),
            height=height_threshold
        )

        # Prepare results
        peaks = []
        for idx in peak_indices:
            if idx < len(energies):
                energy = energies[idx]
                height = spectrum[idx]
                width = properties['widths'][list(peak_indices).index(idx)] if 'widths' in properties else 0

                # Calculate SNR
                local_bg = np.median(spectrum[max(0, idx-50):min(len(spectrum), idx+50)])
                local_noise = np.std(spectrum[max(0, idx-50):min(len(spectrum), idx+50)])

                if local_noise > 0:
                    snr = (height - local_bg) / local_noise
                else:
                    snr = 0

                # Filter peaks with low SNR
                if snr < 4.0:
                    continue

                peaks.append({
                    'index': idx,
                    'energy': energy,
                    'height': height,
                    'width': width,
                    'area': self._estimate_peak_area(spectrum, idx, width),
                    'significance': snr
                })

        # Limit number of peaks
        peaks.sort(key=lambda x: x['significance'], reverse=True)
        peaks = peaks[:100]  # Max 100 peaks

        self.peaks = peaks
        self.peak_properties = properties

        return peaks

    def find_peaks_advanced(self, spectrum, energies, sensitivity=0.5):
        """
        Advanced peak detection with adaptive threshold.

        Args:
            spectrum: Array of counts
            energies: Array of energies
            sensitivity: Detection sensitivity (0.0 - 1.0)

        Returns:
            List of dicts with peak info (index, energy, height, width)
        """
        # Smooth using Savitzky-Golay filter
        window_length = min(21, len(spectrum) // 10 * 2 + 1)
        if window_length < 5:
            window_length = 5
        if window_length % 2 == 0:
            window_length += 1

        try:
            smoothed = savgol_filter(spectrum, window_length=window_length, polyorder=3)
        except:
            smoothed = gaussian_filter1d(spectrum, sigma=2)

        # Estimate adaptive background
        background = self._estimate_background(smoothed)

        # Second derivative for peak detection
        second_derivative = np.gradient(np.gradient(smoothed))

        # Find local maxima
        peaks = []

        # Adaptive threshold based on sensitivity
        nonzero_smoothed = smoothed[smoothed > 0]
        if len(nonzero_smoothed) > 0:
            threshold = np.percentile(nonzero_smoothed, 50 + 30 * sensitivity)
        else:
            threshold = np.percentile(smoothed, 90)

        # Minimum peak height above background (SNR)
        min_snr = 3.5 + (1.0 - sensitivity) * 3.5  # SNR 3.5-7.0

        for i in range(5, len(smoothed) - 5):
            # Peaks: local maximum above threshold
            if (smoothed[i] > smoothed[i-1] and smoothed[i] > smoothed[i+1] and
                smoothed[i] > smoothed[i-2] and smoothed[i] > smoothed[i+2] and
                smoothed[i] > threshold):

                # Calculate SNR (signal-to-noise ratio)
                peak_height = smoothed[i]
                bg = background[i]

                # Local noise
                window_start = max(0, i-50)
                window_end = min(len(smoothed), i+50)
                local_data = smoothed[window_start:window_end]
                noise = np.std(local_data) if len(local_data) > 0 else 1.0

                if noise > 0:
                    snr = (peak_height - bg) / noise
                else:
                    snr = (peak_height - bg) if bg > 0 else peak_height

                # Skip peaks with low SNR
                if snr < min_snr:
                    continue

                # Estimate peak width
                width = self._estimate_width(smoothed, i)

                # Skip too narrow or too wide peaks
                if width < 2 or width > 200:
                    continue

                if i < len(energies):
                    peaks.append({
                        'index': i,
                        'energy': energies[i],
                        'height': spectrum[i],
                        'width': width,
                        'area': self._estimate_peak_area(spectrum, i, width),
                        'significance': snr
                    })

        # Filter peaks that are too close - larger minimum distance
        min_distance = max(5, int(10 * (1.0 - sensitivity)))
        peaks = self._filter_close_peaks(peaks, min_distance=min_distance)

        # Keep only significant peaks
        if peaks:
            # Sort by significance
            peaks.sort(key=lambda x: x['significance'], reverse=True)

            # Keep top peaks or peaks with sufficient SNR
            max_peaks = int(50 + 200 * sensitivity)  # 50-250 peaks
            peaks = [p for p in peaks if p['significance'] > min_snr][:max_peaks]

        # Sort by height
        peaks.sort(key=lambda x: x['height'], reverse=True)

        self.peaks = peaks
        return peaks

    def _smooth_spectrum(self, spectrum, sigma=2):
        """Smooths the spectrum using a Gaussian filter."""
        return gaussian_filter1d(spectrum.astype(float), sigma=sigma)

    def _estimate_background(self, spectrum, window_size=50):
        """Estimates background using a sliding minimum."""
        background = np.zeros_like(spectrum)
        half_window = window_size // 2

        for i in range(len(spectrum)):
            start = max(0, i - half_window)
            end = min(len(spectrum), i + half_window)
            background[i] = np.percentile(spectrum[start:end], 25)

        return background

    def _estimate_width(self, spectrum, peak_idx):
        """Estimates peak width (FWHM - full width at half maximum)."""
        peak_height = spectrum[peak_idx]
        half_height = peak_height / 2

        # Search left
        left_idx = peak_idx
        while left_idx > 0 and spectrum[left_idx] > half_height:
            left_idx -= 1

        # Search right
        right_idx = peak_idx
        while right_idx < len(spectrum) - 1 and spectrum[right_idx] > half_height:
            right_idx += 1

        return right_idx - left_idx

    def _estimate_peak_area(self, spectrum, peak_idx, width):
        """Estimates peak area."""
        width = int(width)
        if width < 1:
            width = 3

        start = max(0, peak_idx - width)
        end = min(len(spectrum), peak_idx + width + 1)

        # Simple estimate: sum minus background
        background = (spectrum[start] + spectrum[end - 1]) / 2
        area = np.sum(spectrum[start:end]) - background * (end - start)

        return max(0, area)

    def _filter_close_peaks(self, peaks, min_distance=3):
        """Removes peaks that are too close together."""
        if not peaks:
            return peaks

        filtered = [peaks[0]]

        for peak in peaks[1:]:
            # Check distance from all already accepted peaks
            too_close = False
            for accepted in filtered:
                if abs(peak['index'] - accepted['index']) < min_distance:
                    # Keep only the higher peak
                    if peak['height'] > accepted['height']:
                        filtered.remove(accepted)
                    else:
                        too_close = True
                    break

            if not too_close:
                filtered.append(peak)

        return filtered

    def get_peak_info(self, peak):
        """Returns formatted information about a peak."""
        return (f"Energy: {peak['energy']:.1f} keV, "
                f"Height: {peak['height']:.0f}, "
                f"Width: {peak['width']:.1f}, "
                f"Area: {peak['area']:.0f}")
