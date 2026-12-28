"""
extract_from_hfss.py — Extract all available data from HFSS result files.

What it extracts:
  1. Convergence data (Delta S per pass, tetrahedra counts) from .profile files
  2. Runtime from .profile files
  3. Mesh statistics from .su.txt files
  4. S11 data from exported CSV (already exists)

What it does NOT extract:
  - Gain/Efficiency (requires Far Fields setup — not present in this simulation)

Usage: python extract_from_hfss.py
"""

import os
import re
import csv
import glob

BASE = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE"
RESULTS_DIR = os.path.join(BASE, "hfss_projects", "BASE-000-NOMINAL.aedtresults", "Tuned.results")
SIM_CSV = os.path.join(BASE, "data", "metadata", "simulations.csv")

def parse_profile(filepath):
    """Extract convergence data from a .profile file."""
    with open(filepath, 'r', errors='replace') as f:
        content = f.read()
    
    data = {}
    
    # Elapsed time (total)
    times = re.findall(r"Elapsed time : ([\d:]+)", content)
    if times:
        # First one is the total
        parts = times[0].split(':')
        if len(parts) == 3:
            data['runtime_min'] = int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60.0
    
    # Delta S values
    delta_s_matches = re.findall(r"Max Mag\. Delta S = ([\d.]+) at adaptive pass (\d+)", content)
    data['delta_s'] = [(int(pass_num), float(ds)) for ds, pass_num in delta_s_matches]
    
    # Tetrahedra counts per pass
    # Pattern: 'N tetrahedra' near 'Adaptive Pass M'
    pass_sections = re.split(r"(Adaptive Pass \d+)", content)
    tet_by_pass = {}
    current_pass = None
    for section in pass_sections:
        pass_match = re.match(r"Adaptive Pass (\d+)", section)
        if pass_match:
            current_pass = int(pass_match.group(1))
        elif current_pass is not None:
            tets = re.findall(r"(\d+) tetrahedra", section)
            if tets and current_pass not in tet_by_pass:
                # Take the largest (final mesh for that pass)
                tet_by_pass[current_pass] = max(int(t) for t in tets)
    data['tet_by_pass'] = tet_by_pass
    
    # Converged?
    data['converged'] = 'Adaptive Passes converged' in content
    
    # Adaptive frequency
    freqs = re.findall(r"Frequency:\s+([\d.]+)GHz", content)
    if freqs:
        data['adaptive_freq_GHz'] = float(freqs[0])
    
    # Final tetrahedra
    all_tets = re.findall(r"(\d+) tetrahedra", content)
    if all_tets:
        data['final_tets'] = max(int(t) for t in all_tets)
    
    # Matrix size
    mats = re.findall(r"matrix size (\d+)", content)
    if mats:
        data['matrix_size'] = max(int(m) for m in mats)
    
    return data


def parse_su_txt(filepath):
    """Extract mesh stats from a .su.txt file."""
    data = {}
    with open(filepath, 'r', errors='replace') as f:
        for line in f:
            parts = line.strip().split(None, 1)
            if len(parts) == 2:
                key, val = parts
                if key == 'NumTets':
                    data['num_tets'] = int(val)
                elif key == 'Frequency':
                    data['frequency_Hz'] = float(val)
                elif key == 'BasisOrder':
                    data['basis_order'] = int(val)
                elif key == 'MatrixSize':
                    data['matrix_size'] = int(val)
                elif key == 'NumCores':
                    data['num_cores'] = int(val)
    return data


def main():
    print("=" * 60)
    print("HFSS RESULT EXTRACTION")
    print("=" * 60)
    
    # Find all profile files
    profile_files = glob.glob(os.path.join(RESULTS_DIR, "*.profile"))
    print(f"\nFound {len(profile_files)} profile file(s):")
    
    all_data = {}
    for pf in profile_files:
        basename = os.path.basename(pf)
        print(f"\n--- {basename} ---")
        data = parse_profile(pf)
        all_data[basename] = data
        
        if 'runtime_min' in data:
            print(f"  Runtime: {data['runtime_min']:.1f} min ({data['runtime_min']*60:.0f} sec)")
        if 'delta_s' in data:
            print(f"  Delta S values:")
            for pass_num, ds in data['delta_s']:
                flag = " <=" if ds <= 0.02 else " >"
                print(f"    Pass {pass_num}: {ds:.5f}{flag} 0.02")
        if 'tet_by_pass' in data:
            print(f"  Tetrahedra per pass:")
            for p in sorted(data['tet_by_pass'].keys()):
                print(f"    Pass {p}: {data['tet_by_pass'][p]:,}")
        if 'final_tets' in data:
            print(f"  Final tetrahedra: {data['final_tets']:,}")
        if 'converged' in data:
            print(f"  Converged: {data['converged']}")
        if 'adaptive_freq_GHz' in data:
            print(f"  Adaptive frequency: {data['adaptive_freq_GHz']} GHz")
        if 'matrix_size' in data:
            print(f"  Matrix size: {data['matrix_size']:,}")
    
    # Parse .su.txt files
    su_files = glob.glob(os.path.join(RESULTS_DIR, "*_SU.txt"))
    print(f"\n\nFound {len(su_files)} .su.txt file(s)")
    if su_files:
        su_data = parse_su_txt(su_files[0])
        print(f"  First file ({os.path.basename(su_files[0])}):")
        for k, v in su_data.items():
            print(f"    {k}: {v}")
    
    # Determine convergence status for Gate 1
    print("\n" + "=" * 60)
    print("GATE 1 CONVERGENCE SUMMARY")
    print("=" * 60)
    
    # Use the main profile (DV1041_S181_V0.profile is the Setup_S28 solution)
    main_profile = None
    for pf in profile_files:
        if 'DV1041_S181' in os.path.basename(pf):
            main_profile = pf
            break
    
    if main_profile:
        data = parse_profile(main_profile)
        
        # Check convergence: last 2 delta S values both <= 0.02
        if 'delta_s' in data and len(data['delta_s']) >= 2:
            last_two = data['delta_s'][-2:]
            converged = all(ds <= 0.02 for _, ds in last_two)
            print(f"  Last 2 Delta S: {[f'{ds:.5f}' for _, ds in last_two]}")
            print(f"  Both <= 0.02: {converged}")
            print(f"  -> convergence_ok = {'yes' if converged else 'no'}")
        
        if 'final_tets' in data:
            print(f"  mesh_cells = {data['final_tets']}")
        if 'runtime_min' in data:
            print(f"  runtime_min = {data['runtime_min']:.1f}")
    
    # Update simulations.csv
    print("\n" + "=" * 60)
    print("UPDATING simulations.csv")
    print("=" * 60)
    
    if os.path.exists(SIM_CSV):
        with open(SIM_CSV, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            fieldnames = reader.fieldnames
        
        print(f"  Current columns: {fieldnames}")
        print(f"  Current rows: {len(rows)}")
        
        if rows and main_profile:
            data = parse_profile(main_profile)
            
            # Update the BASE-000-NOMINAL row
            for row in rows:
                if row.get('design_id') == 'BASE-000-NOMINAL':
                    if 'final_tets' in data:
                        row['mesh_cells'] = str(data['final_tets'])
                    if 'runtime_min' in data:
                        row['runtime_min'] = f"{data['runtime_min']:.1f}"
                    if 'delta_s' in data and len(data['delta_s']) >= 2:
                        last_two = data['delta_s'][-2:]
                        converged = all(ds <= 0.02 for _, ds in last_two)
                        row['convergence_ok'] = 'yes' if converged else 'no'
                    
                    print(f"  Updated row: {row}")
                    break
            
            # Write back
            with open(SIM_CSV, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            print(f"  Saved: {SIM_CSV}")
    
    print("\nDone!")


if __name__ == '__main__':
    main()
