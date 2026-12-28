import os
import struct

# Check the radfld directory for far field data
d = r'C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\hfss_projects\BASE-000-NOMINAL.aedtresults\mf_0\radfld'
print("=== radfld directory ===")
for f in os.listdir(d):
    fpath = os.path.join(d, f)
    size = os.path.getsize(fpath)
    print(f"  {f}: {size} bytes")
    # Try to read as text
    try:
        with open(fpath, 'r', errors='replace') as fh:
            head = fh.read(500)
        print(f"    Text preview: {head[:200]}")
    except:
        with open(fpath, 'rb') as fh:
            head = fh.read(200)
        print(f"    Binary preview: {head[:100]}")

# Check the .asol file
print("\n=== .asol file ===")
asol = r'C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\hfss_projects\BASE-000-NOMINAL.aedtresults\Tuned.asol'
size = os.path.getsize(asol)
print(f"Size: {size} bytes")
with open(asol, 'rb') as fh:
    head = fh.read(500)
print(f"Preview: {head[:300]}")

# Check the .results directory listing
print("\n=== Tuned.results directory (files only) ===")
rd = r'C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\hfss_projects\BASE-000-NOMINAL.aedtresults\Tuned.results'
for f in sorted(os.listdir(rd)):
    fpath = os.path.join(rd, f)
    if os.path.isfile(fpath):
        size = os.path.getsize(fpath)
        print(f"  {f}: {size} bytes")
