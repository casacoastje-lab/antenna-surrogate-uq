import csv
import os
import glob

base_dir = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE"
raw_dir = os.path.join(base_dir, "data", "raw")

# Find all design IDs from S11 files
s11_files = glob.glob(os.path.join(raw_dir, "*_S11.csv"))

print("Found S11 files: " + str(len(s11_files)))

for s11_path in s11_files:
    filename = os.path.basename(s11_path)
    design_id = filename.replace("_S11.csv", "")
    
    gain_path = os.path.join(raw_dir, design_id + "_Gain.csv")
    eff_path = os.path.join(raw_dir, design_id + "_Eff.csv")
    output_path = os.path.join(raw_dir, design_id + ".csv")
    
    # Load S11
    s11 = {}
    with open(s11_path) as f:
        r = csv.reader(f)
        header = next(r)
        for row in r:
            s11[float(row[0])] = float(row[1])
    
    # Load Gain
    gain = {}
    if os.path.exists(gain_path):
        with open(gain_path) as f:
            r = csv.reader(f)
            header = next(r)
            for row in r:
                gain[float(row[0])] = float(row[1])
    
    # Load Efficiency
    eff = {}
    if os.path.exists(eff_path):
        with open(eff_path) as f:
            r = csv.reader(f)
            header = next(r)
            for row in r:
                eff[float(row[0])] = float(row[1]) * 100.0  # Convert to percent
    
    # Merge on common frequencies
    common = sorted(set(s11) & set(gain) & set(eff))
    
    with open(output_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["freq_GHz", "S11_dB", "realized_gain_dBi", "radiation_efficiency_pct"])
        for freq in common:
            w.writerow([freq, s11[freq], gain[freq], eff[freq]])
    
    print(design_id + ": " + str(len(common)) + " points merged -> " + design_id + ".csv")

print("\nAll designs merged!")
print("Next steps:")
print("1. python scripts\\03_parse_exports.py")
print("2. python scripts\\05_extract_targets.py --design-id BASE-000-NOMINAL")
print("3. python scripts\\06_analyze_oat.py")
