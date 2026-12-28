# PROJECT MEMORY FILE
**Workspace:** `C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE`
**Do NOT work outside this folder.**
**GitHub repo:** `casacoastje-lab/antenna-surrogate-uq` (branch `main`)
**Date:** 29 December 2026

---

## PROJECT IDENTITY

**Topic:** Uncertainty-Calibrated ML Surrogate for Tolerance Analysis of a Dual-Band Glass-Substrate Antenna
**Base antenna:** WWAA / `tota.aedt` (WWAA_gain3) — dual-band 2.4/5.8 GHz
**HFSS project file:** `ourproject.aedt` (in this folder)
**Roles:** Hassan = software/ML/UQ/pipeline/writing. Anour = EM/HFSS/simulations/convergence.

---

## CURRENT STATUS (29 Dec 2026 — end of day)

**Gate 1 status:** MOSTLY COMPLETE ✅ (only Anour's GitHub username still missing)
**Pipeline steps 01–05:** ALL PASS ✅
**Baseline:** Complete with S11 + Gain + Efficiency (501 points, 2–7 GHz)

### Gate 1 items:
| Item | Status |
|------|--------|
| Convergence data (passes, ΔS, tetrahedra) | ✅ DONE — extracted from .profile files |
| mesh_cells = 51352 | ✅ DONE |
| runtime_min = 2.5 | ✅ DONE |
| convergence_ok = yes | ✅ DONE (ΔS: 0.013 → 0.006) |
| BASE-000-NOMINAL.csv (S11+Gain+Eff) | ✅ DONE — 501 points |
| Anour's GitHub username/email | ❌ STILL MISSING |

### Baseline QA: 3 OK, 6 REVIEW, 1 NO_DATA

---

## TOMORROW'S TASK: Run 18 OAT Simulations

### Step 1: Run HFSS scripts ONE AT A TIME

In HFSS: **Tools > Run Script** → select from `hfss_scripts_final\`

Order:
1. `run_OAT-001-Wf-LOW.py`
2. `run_OAT-001-Wf-HIGH.py`
3. `run_OAT-002-Wt-LOW.py`
4. `run_OAT-002-Wt-HIGH.py`
5. `run_OAT-003-a-LOW.py`
6. `run_OAT-003-a-HIGH.py`
7. `run_OAT-004-h_sub-LOW.py`
8. `run_OAT-004-h_sub-HIGH.py`
9. `run_OAT-005-eps_r-LOW.py`
10. `run_OAT-005-eps_r-HIGH.py`
11. `run_OAT-006-tan_delta-LOW.py`
12. `run_OAT-006-tan_delta-HIGH.py`
13. `run_OAT-007-Ls-LOW.py`
14. `run_OAT-007-Ls-HIGH.py`
15. `run_OAT-008-Ws-LOW.py`
16. `run_OAT-008-Ws-HIGH.py`
17. `run_OAT-009-t_metal-LOW.py`
18. `run_OAT-009-t_metal-HIGH.py`

**Wait for each to finish** (look for "=== DONE ===" in Messages panel) before running next.

Each script:
- Sets 11 parameters via ChangedProps
- Runs `oDesign.Analyze("Setup_S28")`
- Exports S11 + Gain24 + Gain58 + Eff24 + Eff58 to `data/raw/`
- Saves project as new `.aedt` to `hfss_projects/`

### Step 2: After ALL 18 done, run pipeline (one command at a time in cmd)

```cmd
cd /d C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE
python merge_oat_exports.py
python scripts\03_parse_exports.py
python scripts\05_extract_targets.py
python scripts\06_analyze_oat.py
```

### Step 3: Commit and push
```cmd
git add -A
echo OAT results: 18 designs merged and analyzed > commit_msg.txt
git commit -F commit_msg.txt
del commit_msg.txt
git push origin main
```

---

## KEY DISCOVERIES (29 Dec 2026)

### HFSS Far Fields export — SOLVED!
- HFSS Python API **cannot create** Far Field Sphere setups (GUI-only)
- **Solution:** Export from existing reports using `oReport.ExportToFile()`
- The project already has reports: `final_PeakGain_2p4/5p8`, `final_RadEff_2p4/5p8`, `S11`
- After each simulation, these reports auto-update with new data
- Export script pattern: `oReport.ExportToFile("report_name", filepath)`

### Convergence data extraction
- `.profile` files in `.aedtresults\Tuned.results\` contain ALL convergence data
- Parse `Max Mag. Delta S = X at adaptive pass N` for ΔS values
- Parse `N tetrahedra` for mesh counts
- Parse `Elapsed time : HH:MM:SS` for runtime
- Script: `extract_from_hfss.py`

### Working export pattern (in HFSS scripts)
```python
oReport = oDesign.GetModule("ReportSetup")
oReport.ExportToFile("S11", out_dir + "/DESIGN_ID_S11.csv")
oReport.ExportToFile("final_PeakGain_2p4", out_dir + "/DESIGN_ID_Gain24.csv")
oReport.ExportToFile("final_PeakGain_5p8", out_dir + "/DESIGN_ID_Gain58.csv")
oReport.ExportToFile("final_RadEff_2p4", out_dir + "/DESIGN_ID_Eff24.csv")
oReport.ExportToFile("final_RadEff_5p8", out_dir + "/DESIGN_ID_Eff58.csv")
```

---

## PIPELINE COMMANDS

```
Step 01: python scripts\01_validate_parameters.py        # ✅ PASSED
Step 02: python scripts\02_generate_oat.py               # ✅ 19 OAT runs
Step 03: python scripts\03_parse_exports.py              # ✅ PASSED
Step 04: python scripts\04_qa_baseline.py --design-id BASE-000-NOMINAL  # ✅ PASSED
Step 05: python scripts\05_extract_targets.py            # ✅ PASSED
Step 06: python scripts\06_analyze_oat.py                # After OAT runs
Step 07: python scripts\07_generate_lhs.py --factors ... # After OAT screening
```

---

## 9 CONFIRMED INPUT PARAMETERS

| Symbol | Parameter | Baseline | Low | High | Unit |
|--------|-----------|----------|-----|------|------|
| Wf | Feed line width | 2.4 | 2.35 | 2.45 | mm |
| Wt | Trunk width | 3.0 | 2.95 | 3.05 | mm |
| a | Meshed-ground aperture | 1.90 | 1.85 | 1.95 | mm |
| h_sub | Glass substrate thickness | 1.6 | 1.5 | 1.7 | mm |
| eps_r | Relative permittivity | 6.0 | 5.8 | 6.2 | – |
| tan_delta | Loss tangent | 0.01 | 0.008 | 0.012 | – |
| Ls | Substrate/radiator length | 56.25 | 55.75 | 56.75 | mm |
| Ws | Substrate/ground width | 34.0 | 33.5 | 34.5 | mm |
| t_metal | Copper thickness | 0.001 | 0.0008 | 0.0012 | mm |

**Mesh constraint:** pitch `p = 2.0 mm` fixed, spacing `s = p − a`
**Air domain:** 144 × 136.25 × 82.25 mm

---

## 14 OUTPUT TARGETS

Primary (10): f_res_low, S11_min_low, S11_worst_2g, f_res_high, S11_min_high, S11_worst_5g, f_5g_edge_lo, f_5g_edge_hi, margin_5g_lo_MHz, margin_5g_hi_MHz
Secondary (4): gain_low, gain_high, eff_low, eff_high

---

## IMPORTANT FILES

- `PROJECT_MEMORY.md` — this file
- `data/metadata/parameters.csv` — 9 confirmed input factors
- `data/metadata/simulations.csv` — simulation manifest (convergence data filled in)
- `data/raw/BASE-000-NOMINAL.csv` — baseline (501 pts, S11+Gain+Eff)
- `data/raw/components/` — component CSVs (S11, Gain24/58, Eff24/58)
- `hfss_scripts_final/` — 19 HFSS scripts (run via Tools > Run Script)
- `merge_oat_exports.py` — merges component CSVs into single design CSV
- `extract_from_hfss.py` — extracts convergence data from .profile files
- `export_baseline_components.py` — exports baseline components from HFSS

---

## GITHUB

**Repo:** https://github.com/casacoastje-lab/antenna-surrogate-uq
**Branch:** main
**Last commit:** 82f649b — "Complete baseline with gain/efficiency: 501 points, 14 targets, convergence data extracted"

---

## SCOPE GUARDRAILS

- Simulation-only: no fabricated prototypes, no VNA measurements
- Do NOT commit HFSS/CST binaries (.aedt, .aedtresults) to GitHub
- Only CSV exports belong in `data/raw/`
- Do NOT modify original `ourproject.aedt` — each run saves as new file

---

## THESIS NOTE (SEPARATE — DO NOT CONFUSE)

Hassan has a separate thesis at `C:\Users\Administrator\Desktop\these project` about "Natural-Language AI Agents vs. Traditional Workflow Automation". **This is NOT the antenna project.**

---

**If I forget anything, re-read this file first.**
