import os
import re

d = r'C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\hfss_projects\BASE-000-NOMINAL.aedtresults\Tuned.results'

# Find all profile files
profiles = [f for f in os.listdir(d) if f.endswith('.profile')]
print("Profile files found:", profiles)
print()

for prof in profiles:
    fpath = os.path.join(d, prof)
    print("=" * 60)
    print("FILE:", prof)
    print("=" * 60)
    
    with open(fpath, 'r', errors='replace') as fh:
        content = fh.read()
    
    # Extract key info
    # Elapsed time
    times = re.findall(r"Elapsed time : ([\d:]+)", content)
    if times:
        print("Elapsed times:", times)
    
    # Tetrahedra counts
    tets = re.findall(r"(\d+) tetrahedra", content)
    if tets:
        print("Tetrahedra counts:", tets)
    
    # Adaptive passes
    passes = re.findall(r"Adaptive Pass (\d+)", content)
    if passes:
        print("Adaptive passes:", passes)
    
    # Frequencies used
    freqs = re.findall(r"Frequency:\s+([\d.]+GHz)", content)
    if freqs:
        print("Frequencies:", freqs)
    
    # Delta S convergence
    deltas = re.findall(r"Delta S ([\d.e+-]+)", content, re.IGNORECASE)
    if deltas:
        print("Delta S values:", deltas)
    
    # Matrix size
    mats = re.findall(r"matrix size (\d+)", content)
    if mats:
        print("Matrix sizes:", mats)
    
    # Port info
    ports = re.findall(r"(\d+) lumped port", content)
    if ports:
        print("Lumped ports:", ports)
    
    print()

# Also check the .sd files for S-parameter data (binary, but check headers)
print("=" * 60)
print("Checking .sd files (first 200 bytes)...")
print("=" * 60)
sd_files = [f for f in os.listdir(d) if f.endswith('.sd') and 'S181' in f]
for sf in sd_files[:3]:
    fpath = os.path.join(d, sf)
    with open(fpath, 'rb') as fh:
        header = fh.read(500)
    print(f"\n{sf}:")
    print(repr(header[:300]))
