import json
import csv
import os

# --- File configuration ---
INPUT_FILENAME = "data/ug.json"
OUTPUT_FILENAME = "data/ug.csv"
# --------------------------

def calculate_energy(channel, a0, a1, a2):
    """Calculates energy in keV based on calibration coefficients and channel number."""
    # Energy = a0 + a1*Channel + a2*Channel^2
    return a0 + a1 * channel + a2 * (channel ** 2)

def generate_spectrum_csv(input_file, output_file):
    """
    Loads JSON spectrum data from a file, calculates energy (keV) for each channel
    and saves the data (Energy, Count) to a CSV file.
    """
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found.")
        print("Make sure the JSON data file (e.g. spectrum_input.json) exists in the same directory.")
        return

    # 1. Load JSON data from file
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print(f"Error: File '{input_file}' does not contain valid JSON format.")
        return
    except IOError:
        print(f"Error: Could not open or read file '{input_file}'.")
        return

    # Extract calibration coefficients and counts
    a0 = data.get("a0", 0.0)
    a1 = data.get("a1", 0.0)
    a2 = data.get("a2", 0.0)
    counts = data.get("counts", [])
    duration = data.get("duration", 0.0)

    # Check that spectrum data is present
    if not counts:
        print("Error: JSON data is missing 'counts' array. CSV file was not created.")
        return

    # 2. Create spectrum data (Energy vs. Count)
    spectrum_data = []

    for i, count in enumerate(counts):
        energy = calculate_energy(i, a0, a1, a2)

        # Add pair (energy, count)
        # Use float for energy and int for count
        spectrum_data.append([energy, count])

    # 3. Write to CSV file
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            csv_writer = csv.writer(csvfile)

            # Optional: Write calibration parameters as comments
            csv_writer.writerow([f"# Source file: {input_file}"])
            csv_writer.writerow([f"# Calibration E[keV] = a0 + a1*Channel + a2*Channel^2"])
            csv_writer.writerow([f"# a0: {a0}"])
            csv_writer.writerow([f"# a1: {a1}"])
            csv_writer.writerow([f"# a2: {a2}"])
            if duration > 0.0:
                csv_writer.writerow([f"# Measurement duration: {duration} s"])
            csv_writer.writerow(["#"])

            # CSV header
            csv_writer.writerow(["Energy (keV)", "Counts"])

            # Spectrum data
            csv_writer.writerows(spectrum_data)

        print(f"Successfully created file: {output_file}")
        print(f"Contains {len(spectrum_data)} data points.")

    except IOError:
        print(f"Error: Could not write to output file '{output_file}'.")


# Run the function
if __name__ == "__main__":
    generate_spectrum_csv(INPUT_FILENAME, OUTPUT_FILENAME)
