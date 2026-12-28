import os

d = r'C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE\hfss_projects\BASE-000-NOMINAL.aedtresults\Tuned.results'

# Check SU.txt file (S-parameter text export?)
f1 = os.path.join(d, 'DV1041_S190_V0_F779_SU.txt')
print("=== SU.txt ===")
with open(f1, 'r', errors='replace') as fh:
    lines = fh.readlines()
print('Total lines:', len(lines))
for i, l in enumerate(lines[:50]):
    print(i+1, repr(l[:200]))

print()
print("=== profile ===")
f2 = os.path.join(d, 'DV1041_S181_V0.profile')
with open(f2, 'r', errors='replace') as fh:
    lines = fh.readlines()
print('Total lines:', len(lines))
for i, l in enumerate(lines[:40]):
    print(i+1, repr(l[:200]))
