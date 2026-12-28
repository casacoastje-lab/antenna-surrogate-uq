import csv
import os

path = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\data\raw\BASE-000-NOMINAL.csv"
with open(path, 'r') as f:
    reader = csv.reader(f)
    rows = list(reader)

print("Header:", rows[0])
print("Points:", len(rows) - 1)
print("\nFirst 5 rows:")
for r in rows[1:6]:
    print(" ", r)
print("\nLast row:")
print(" ", rows[-1])

# Check specific frequencies
print("\nKey frequencies:")
for r in rows[1:]:
    freq = float(r[0])
    if freq in [2.4, 5.8]:
        print(f"  {freq} GHz: S11={r[1]:.2f} dB, Gain={r[2]:.2f} dBi, Eff={r[3]:.1f}%")
