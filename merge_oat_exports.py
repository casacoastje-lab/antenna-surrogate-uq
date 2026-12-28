"""
merge_oat_exports.py — Merge exported CSVs into single design CSVs.

Combines: <id>_S11.csv + <id>_Gain24.csv + <id>_Gain58.csv + <id>_Eff24.csv + <id>_Eff58.csv
Into:     <id>.csv (501 points, interpolated gain/eff)

Usage: python merge_oat_exports.py
"""

import os
import csv
import glob

BASE = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE"
RAW_DIR = os.path.join(BASE, "data", "raw")

def read_csv_rows(filepath):
    """Read a CSV file and return list of rows (excluding header)."""
    if not os.path.exists(filepath):
        return []
    with open(filepath, 'r') as f:
        reader = csv.reader(f)
        rows = list(reader)
    # Skip header
    return rows[1:] if len(rows) > 1 else []

def parse_gain_eff(s11_rows, gain24_rows, gain58_rows, eff24_rows, eff58_rows):
    """
    Merge S11 (501 points) with gain/eff (sparse points) via linear interpolation.
    Returns list of [freq, s11, gain, eff] rows.
    """
    # Parse S11
    s11_data = []
    for row in s11_rows:
        if len(row) >= 2:
            try:
                freq = float(row[0])
                s11 = float(row[1])
                s11_data.append((freq, s11))
            except ValueError:
                pass
    
    # Parse gain (combine 2.4 and 5.8 GHz points)
    gain_data = []
    for rows in [gain24_rows, gain58_rows]:
        for row in rows:
            if len(row) >= 4:
                try:
                    freq = float(row[0])
                    # Use PeakRealizedGain (column 3, 0-indexed)
                    gain = float(row[3])
                    gain_data.append((freq, gain))
                except (ValueError, IndexError):
                    pass
    
    # Parse efficiency (combine 2.4 and 5.8 GHz points)
    eff_data = []
    for rows in [eff24_rows, eff58_rows]:
        for row in rows:
            if len(row) >= 2:
                try:
                    freq = float(row[0])
                    # Use first efficiency column (0-indexed row[1])
                    eff = float(row[1]) * 100  # Convert to percentage
                    eff_data.append((freq, eff))
                except (ValueError, IndexError):
                    pass
    
    # Sort by frequency
    gain_data.sort(key=lambda x: x[0])
    eff_data.sort(key=lambda x: x[0])
    
    # Interpolate gain and efficiency onto S11 frequency grid
    result = []
    for freq, s11 in s11_data:
        # Interpolate gain
        gain = interpolate(freq, gain_data)
        # Interpolate efficiency
        eff = interpolate(freq, eff_data)
        result.append([freq, s11, gain, eff])
    
    return result

def interpolate(x, data_points):
    """Linear interpolation of x in sorted data_points [(x1,y1), (x2,y2), ...]."""
    if not data_points:
        return 0.0
    if len(data_points) == 1:
        return data_points[0][1]
    
    # Clamp to range
    if x <= data_points[0][0]:
        return data_points[0][1]
    if x >= data_points[-1][0]:
        return data_points[-1][1]
    
    # Find surrounding points
    for i in range(len(data_points) - 1):
        x1, y1 = data_points[i]
        x2, y2 = data_points[i + 1]
        if x1 <= x <= x2:
            if x2 == x1:
                return y1
            t = (x - x1) / (x2 - x1)
            return y1 + t * (y2 - y1)
    
    return data_points[-1][1]


def main():
    # Find all S11 files (these indicate completed runs)
    s11_files = glob.glob(os.path.join(RAW_DIR, "*_S11.csv"))
    print(f"Found {len(s11_files)} S11 file(s)")
    
    merged_count = 0
    for s11_path in s11_files:
        # Extract design_id
        basename = os.path.basename(s11_path)
        design_id = basename.replace("_S11.csv", "")
        
        # Check if already merged
        merged_path = os.path.join(RAW_DIR, design_id + ".csv")
        if os.path.exists(merged_path) and design_id != "BASE-000-NOMINAL":
            print(f"  SKIP {design_id}: already merged")
            continue
        
        # Read all component files
        s11_rows = read_csv_rows(s11_path)
        gain24_rows = read_csv_rows(os.path.join(RAW_DIR, design_id + "_Gain24.csv"))
        gain58_rows = read_csv_rows(os.path.join(RAW_DIR, design_id + "_Gain58.csv"))
        eff24_rows = read_csv_rows(os.path.join(RAW_DIR, design_id + "_Eff24.csv"))
        eff58_rows = read_csv_rows(os.path.join(RAW_DIR, design_id + "_Eff58.csv"))
        
        if not s11_rows:
            print(f"  SKIP {design_id}: no S11 data")
            continue
        
        # Merge
        merged = parse_gain_eff(s11_rows, gain24_rows, gain58_rows, eff24_rows, eff58_rows)
        
        if not merged:
            print(f"  SKIP {design_id}: merge produced no data")
            continue
        
        # Write merged CSV
        with open(merged_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["freq_GHz", "S11_dB", "realized_gain_dBi", "radiation_efficiency_pct"])
            for row in merged:
                writer.writerow(row)
        
        print(f"  OK {design_id}: {len(merged)} points -> {design_id}.csv")
        merged_count += 1
    
    print(f"\nMerged {merged_count} design(s)")
    print(f"Output: {RAW_DIR}")


if __name__ == '__main__':
    main()
