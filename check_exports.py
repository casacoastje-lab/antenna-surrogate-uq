import os

raw_dir = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\data\raw"

files = [
    "EXPORT_final_PeakGain_2p4.csv",
    "EXPORT_final_PeakGain_5p8.csv",
    "EXPORT_final_RadEff_2p4.csv",
    "EXPORT_final_RadEff_5p8.csv",
    "EXPORT_final_CP_Gain_2p4.csv",
    "EXPORT_final_CP_Gain_5p8.csv",
    "EXPORT_S11.csv",
]

for fname in files:
    fpath = os.path.join(raw_dir, fname)
    if os.path.exists(fpath):
        print("=" * 60)
        print(fname)
        print("=" * 60)
        with open(fpath, 'r') as f:
            lines = f.readlines()
        print(f"  Lines: {len(lines)}")
        for i, line in enumerate(lines[:15]):
            print(f"  {i+1}: {line.rstrip()}")
        if len(lines) > 15:
            print(f"  ... ({len(lines)-15} more lines)")
        print()
