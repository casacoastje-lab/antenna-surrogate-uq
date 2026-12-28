import csv
import os
import bisect

base_dir = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE"

# Load S11 full sweep (501 points, 2-7 GHz)
s11 = {}
with open(os.path.join(base_dir, "S11.csv")) as f:
    r = csv.reader(f)
    header = next(r)
    for row in r:
        s11[float(row[0])] = float(row[1])

print("S11 points: " + str(len(s11)))
print("S11 range: " + str(min(s11)) + " to " + str(max(s11)) + " GHz")

# Load gain data (combine 2p4 and 5p8)
gain = {}
for fname in ["final_PeakGain_2p4.csv", "final_PeakGain_5p8.csv"]:
    with open(os.path.join(base_dir, fname)) as f:
        r = csv.reader(f)
        header = next(r)
        freq_idx = header.index("Freq [GHz]")
        gain_idx = header.index("dB(PeakRealizedGain) []")
        for row in r:
            freq = float(row[freq_idx])
            g = float(row[gain_idx])
            gain[freq] = g

print("Gain points: " + str(len(gain)))
print("Gain freqs: " + str(sorted(gain.keys())))

# Load efficiency data
eff = {}
for fname in ["final_RadEff_2p4.csv", "final_RadEff_5p8.csv"]:
    with open(os.path.join(base_dir, fname)) as f:
        r = csv.reader(f)
        header = next(r)
        freq_idx = header.index("Freq [GHz]")
        eff_idx = header.index("RadiationEfficiency []")
        for row in r:
            freq = float(row[freq_idx])
            e = float(row[eff_idx]) * 100.0  # convert to percent
            eff[freq] = e

print("Eff points: " + str(len(eff)))
print("Eff freqs: " + str(sorted(eff.keys())))

# Linear interpolation helper
def interpolate(freq, known_freqs, known_vals):
    if freq in known_vals:
        return known_vals[freq]
    if freq <= known_freqs[0]:
        return known_vals[known_freqs[0]]
    if freq >= known_freqs[-1]:
        return known_vals[known_freqs[-1]]
    i = bisect.bisect_left(known_freqs, freq)
    f0, f1 = known_freqs[i-1], known_freqs[i]
    v0, v1 = known_vals[f0], known_vals[f1]
    t = (freq - f0) / (f1 - f0)
    return v0 + t * (v1 - v0)

gain_freqs = sorted(gain.keys())
eff_freqs = sorted(eff.keys())

# Build BASE-000-NOMINAL.csv
common_freqs = sorted(s11.keys())
output_path = os.path.join(base_dir, "data", "raw", "BASE-000-NOMINAL.csv")
with open(output_path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["freq_GHz", "S11_dB", "realized_gain_dBi", "radiation_efficiency_pct"])
    count = 0
    for freq in common_freqs:
        g = interpolate(freq, gain_freqs, gain)
        e = interpolate(freq, eff_freqs, eff)
        w.writerow([freq, s11[freq], g, e])
        count += 1

print("\nBASE-000-NOMINAL.csv: " + str(count) + " points written")
print("Range: " + str(common_freqs[0]) + " to " + str(common_freqs[-1]) + " GHz")
print("\nSample rows:")
print("freq_GHz,S11_dB,realized_gain_dBi,radiation_efficiency_pct")
with open(output_path) as f:
    for i, line in enumerate(f):
        if i <= 5:
            print(line.strip())
        else:
            break
print("...")
print("Last row:")
with open(output_path) as f:
    lines = f.readlines()
    print(lines[-1].strip())
