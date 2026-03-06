"""
Radionuclide database and their gamma lines.
"""

class RadionuclideDatabase:
    """Database of known radionuclides and their characteristic energies."""

    def __init__(self):
        # Database: symbol -> {'energies': [(energy, intensity)], 'name': 'English name', 'half_life': 'half-life'}
        self.nuclides = {
            # Natural sources
            'K-40': {
                'energies': [(1460.8, 10.7)],
                'name': 'Potassium-40',
                'half_life': '1.25 billion years'
            },
            'Bi-214': {
                'energies': [(609.3, 46.1), (1120.3, 15.1), (1764.5, 15.4), (2204.1, 5.1)],
                'name': 'Bismuth-214',
                'half_life': '19.9 minutes'
            },
            'Pb-214': {
                'energies': [(295.2, 19.3), (351.9, 37.6)],
                'name': 'Lead-214',
                'half_life': '26.8 minutes'
            },
            'Ac-228': {
                'energies': [(338.3, 11.3), (911.2, 25.8), (969.0, 15.8)],
                'name': 'Actinium-228',
                'half_life': '6.15 hours'
            },
            'Pb-212': {
                'energies': [(238.6, 43.6)],
                'name': 'Lead-212',
                'half_life': '10.6 hours'
            },
            'Bi-212': {
                'energies': [(727.3, 6.7)],
                'name': 'Bismuth-212',
                'half_life': '60.6 minutes'
            },
            'Tl-208': {
                'energies': [(583.2, 86.0), (860.6, 12.5), (2614.5, 99.8)],
                'name': 'Thallium-208',
                'half_life': '3.05 minutes'
            },

            # Artificial sources
            'Cs-137': {
                'energies': [(661.7, 85.1), (32.2, 3.66)],
                'name': 'Cesium-137',
                'half_life': '30.2 years'
            },
            'Co-60': {
                'energies': [(1173.2, 99.9), (1332.5, 99.98)],
                'name': 'Cobalt-60',
                'half_life': '5.27 years'
            },
            'Na-22': {
                'energies': [(511.0, 180.7), (1274.5, 99.9)],
                'name': 'Sodium-22',
                'half_life': '2.60 years'
            },
            'Am-241': {
                'energies': [(59.5, 35.9)],
                'name': 'Americium-241',
                'half_life': '432 years'
            },
            'Ba-133': {
                'energies': [(81.0, 34.1), (276.4, 7.2), (302.9, 18.3), (356.0, 62.1), (383.8, 8.9)],
                'name': 'Barium-133',
                'half_life': '10.5 years'
            },
            'Co-57': {
                'energies': [(122.1, 85.6), (136.5, 10.7)],
                'name': 'Cobalt-57',
                'half_life': '271.8 days'
            },
            'Eu-152': {
                'energies': [(121.8, 28.6), (244.7, 7.6), (344.3, 26.5), (778.9, 12.9), (964.1, 14.6), (1408.0, 21.0)],
                'name': 'Europium-152',
                'half_life': '13.5 years'
            },
            'Mn-54': {
                'energies': [(834.8, 99.98)],
                'name': 'Manganese-54',
                'half_life': '312.1 days'
            },
            'Zn-65': {
                'energies': [(511.0, 3.0), (1115.5, 50.6)],
                'name': 'Zinc-65',
                'half_life': '243.9 days'
            },
            'I-131': {
                'energies': [(284.3, 6.1), (364.5, 81.7), (636.9, 7.2)],
                'name': 'Iodine-131',
                'half_life': '8.02 days'
            },
            'Sr-90': {
                'energies': [],  # Beta emitter, no gamma
                'name': 'Strontium-90',
                'half_life': '28.8 years'
            },
            'Cr-51': {
                'energies': [(320.1, 9.9)],
                'name': 'Chromium-51',
                'half_life': '27.7 days'
            },
            'Fe-59': {
                'energies': [(1099.2, 56.5), (1291.6, 43.2)],
                'name': 'Iron-59',
                'half_life': '44.5 days'
            },
            'Se-75': {
                'energies': [(121.1, 17.2), (136.0, 58.5), (264.7, 58.9), (279.5, 25.0), (400.7, 11.6)],
                'name': 'Selenium-75',
                'half_life': '119.8 days'
            },
            'Tc-99m': {
                'energies': [(140.5, 89.0)],
                'name': 'Technetium-99m',
                'half_life': '6.01 hours'
            },
            'Tl-201': {
                'energies': [(135.3, 2.6), (167.4, 10.0)],
                'name': 'Thallium-201',
                'half_life': '73.1 hours'
            },
            'Ir-192': {
                'energies': [(296.0, 28.7), (308.5, 29.7), (316.5, 82.7), (468.1, 47.8), (604.4, 8.2)],
                'name': 'Iridium-192',
                'half_life': '73.8 days'
            },
            'Au-198': {
                'energies': [(411.8, 95.5)],
                'name': 'Gold-198',
                'half_life': '2.69 days'
            },
            'Hg-203': {
                'energies': [(279.2, 81.6)],
                'name': 'Mercury-203',
                'half_life': '46.6 days'
            },

            # Radon series
            'Ra-226': {
                'energies': [(186.2, 3.6)],
                'name': 'Radium-226',
                'half_life': '1600 years'
            },
            'Rn-222': {
                'energies': [],
                'name': 'Radon-222',
                'half_life': '3.82 days'
            },
            'Po-218': {
                'energies': [],
                'name': 'Polonium-218',
                'half_life': '3.10 minutes'
            },
            'Pb-210': {
                'energies': [(46.5, 4.2)],
                'name': 'Lead-210',
                'half_life': '22.3 years'
            },

            # Thorium series
            'Th-232': {
                'energies': [(63.8, 0.3)],
                'name': 'Thorium-232',
                'half_life': '14 billion years'
            },
            'Ra-228': {
                'energies': [],
                'name': 'Radium-228',
                'half_life': '5.75 years',
                'note': 'Beta emitter, detected via daughter product Ac-228 (338.3, 911.2, 969.0 keV)'
            },
            'Th-228': {
                'energies': [(84.4, 1.2)],
                'name': 'Thorium-228',
                'half_life': '1.91 years'
            },

            # Uranium series
            'U-238': {
                'energies': [(49.6, 0.1)],
                'name': 'Uranium-238',
                'half_life': '4.47 billion years'
            },
            'U-235': {
                'energies': [(143.8, 10.9), (163.3, 5.1), (185.7, 57.2), (205.3, 5.0)],
                'name': 'Uranium-235',
                'half_life': '704 million years'
            },
            'Pa-234m': {
                'energies': [(1001.0, 0.8)],
                'name': 'Protactinium-234m',
                'half_life': '1.17 minutes'
            },

            # Nuclear reactor accidents
            'I-132': {
                'energies': [(522.6, 16.0), (630.2, 13.3), (667.7, 98.7), (772.6, 75.6)],
                'name': 'Iodine-132',
                'half_life': '2.30 hours'
            },
            'I-133': {
                'energies': [(529.9, 87.0)],
                'name': 'Iodine-133',
                'half_life': '20.8 hours'
            },
            'Cs-134': {
                'energies': [(604.7, 97.6), (795.9, 85.4)],
                'name': 'Cesium-134',
                'half_life': '2.06 years'
            },
            'Cs-136': {
                'energies': [(818.5, 99.7), (1048.1, 79.8)],
                'name': 'Cesium-136',
                'half_life': '13.0 days'
            },
            'Te-132': {
                'energies': [(228.2, 88.0)],
                'name': 'Tellurium-132',
                'half_life': '3.20 days'
            },
            'Ru-103': {
                'energies': [(497.1, 91.0)],
                'name': 'Ruthenium-103',
                'half_life': '39.3 days'
            },
            'Ru-106': {
                'energies': [(511.9, 20.4)],
                'name': 'Ruthenium-106',
                'half_life': '373.6 days'
            },

            # Medical isotopes
            'F-18': {
                'energies': [(511.0, 193.5)],
                'name': 'Fluorine-18',
                'half_life': '109.8 minutes'
            },
            'Ga-67': {
                'energies': [(93.3, 39.2), (184.6, 21.4), (300.2, 16.8)],
                'name': 'Gallium-67',
                'half_life': '3.26 days'
            },
            'In-111': {
                'energies': [(171.3, 90.2), (245.4, 94.1)],
                'name': 'Indium-111',
                'half_life': '2.80 days'
            },
            'Xe-133': {
                'energies': [(81.0, 37.0)],
                'name': 'Xenon-133',
                'half_life': '5.24 days'
            },

            # Industrial sources
            'Cf-252': {
                'energies': [(43.4, 0.2), (100.1, 0.2)],
                'name': 'Californium-252',
                'half_life': '2.64 years'
            },
            'Pu-239': {
                'energies': [(51.6, 0.03), (129.3, 0.006), (375.0, 0.002), (413.7, 0.001)],
                'name': 'Plutonium-239',
                'half_life': '24110 years'
            },
            'Pu-238': {
                'energies': [(43.5, 0.04)],
                'name': 'Plutonium-238',
                'half_life': '87.7 years'
            },

            # Cosmogenic isotopes
            'Be-7': {
                'energies': [(477.6, 10.4)],
                'name': 'Beryllium-7',
                'half_life': '53.2 days'
            },
            'Na-24': {
                'energies': [(1368.6, 100.0), (2754.0, 99.9)],
                'name': 'Sodium-24',
                'half_life': '15.0 hours'
            },

            # Other natural
            'Th-234': {
                'energies': [(63.3, 4.8), (92.4, 5.6), (92.8, 5.4)],
                'name': 'Thorium-234',
                'half_life': '24.1 days'
            },
            'Po-210': {
                'energies': [(803.1, 0.001)],
                'name': 'Polonium-210',
                'half_life': '138.4 days',
                'note': 'Alpha emitter, very weak gamma radiation'
            },
            'Rh-106': {
                'energies': [(511.9, 20.6), (621.8, 9.8), (1050.1, 1.5)],
                'name': 'Rhodium-106',
                'half_life': '29.8 seconds',
                'note': 'Daughter product of Ru-106'
            },
        }

        # Base tolerance for energy matching (keV)
        self.base_tolerance = 10.0

    def _get_adaptive_tolerance(self, energy):
        """
        Calculates adaptive tolerance based on energy.
        Higher energies require larger tolerance due to worse resolution.

        Args:
            energy: Energy in keV

        Returns:
            Tolerance in keV
        """
        # For NaI(Tl) and similar detectors, resolution is ~7-8% at 662 keV
        # Better at lower energies
        if energy < 100:
            return 5.0   # +-5 keV for low energies
        elif energy < 300:
            return 10.0  # +-10 keV for medium energies
        elif energy < 1000:
            return 15.0  # +-15 keV for higher energies
        else:
            return 20.0  # +-20 keV for very high energies (>1 MeV)

    def identify_peak(self, energy, tolerance=None):
        """
        Identifies possible radionuclides based on peak energy.
        Uses adaptive tolerance based on energy.

        Args:
            energy: Peak energy in keV
            tolerance: Tolerance in keV (None = adaptive)

        Returns:
            List of tuples (nuclide, db_energy, intensity, difference)
        """
        if tolerance is None:
            tolerance = self._get_adaptive_tolerance(energy)

        matches = []

        for nuclide, data in self.nuclides.items():
            for peak_energy, intensity in data['energies']:
                diff = abs(energy - peak_energy)
                if diff <= tolerance:
                    matches.append((nuclide, peak_energy, intensity, diff))

        # Sort by difference (best match first)
        matches.sort(key=lambda x: x[3])

        return matches

    def get_nuclide_energies(self, nuclide):
        """Returns all energies for the given nuclide."""
        data = self.nuclides.get(nuclide)
        if data:
            return data['energies']
        return []

    def get_nuclide_info(self, nuclide):
        """Returns all information about a nuclide (name, half-life, energies)."""
        return self.nuclides.get(nuclide)

    def get_all_nuclides(self):
        """Returns a list of all nuclides in the database."""
        return sorted(self.nuclides.keys())

    def search_by_name(self, query):
        """Searches nuclides by part of the name."""
        query = query.upper()
        return [n for n in self.nuclides.keys() if query in n.upper()]
