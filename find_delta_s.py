import os
import re

d = r'C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\hfss_projects\BASE-000-NOMINAL.aedtresults\Tuned.results'

# Read the main profile file fully
fpath = os.path.join(d, 'DV1041_S181_V0.profile')
with open(fpath, 'r', errors='replace') as fh:
    content = fh.read()

# Search for convergence-related keywords
keywords = ['Delta', 'delta', 'Converge', 'converge', 'Pass', 'Error', 'error', 'S-Matrix', 'SMatrix', 's matrix']
for kw in keywords:
    matches = [(m.start(), content[max(0,m.start()-50):m.end()+100]) for m in re.finditer(re.escape(kw), content)]
    if matches:
        print(f"\n=== '{kw}' found {len(matches)} times ===")
        for pos, ctx in matches[:5]:
            print(f"  pos {pos}: ...{ctx}...")

# Also search for numbers that look like Delta S (small values like 0.0xxx)
print("\n=== Small decimal values (possible Delta S) ===")
small_vals = re.findall(r'([01]\.\d{3,})', content)
if small_vals:
    print("Found:", small_vals[:20])

# Print sections around 'Adaptive Pass' to see convergence info
print("\n=== Content around Adaptive Pass markers ===")
for m in re.finditer(r"Adaptive Pass \d+", content):
    start = m.start()
    section = content[start:start+500]
    # Look for numbers in this section
    nums = re.findall(r'[\d.]+', section)
    if nums:
        print(f"\n{m.group()}: numbers nearby = {nums[:15]}")
