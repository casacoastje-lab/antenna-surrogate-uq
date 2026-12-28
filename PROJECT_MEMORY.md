# PROJECT MEMORY FILE
**Workspace:** `C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE`
**Do NOT work outside this folder.**
**GitHub repo:** `casacoastje-lab/antenna-surrogate-uq` (branch `main`)
**Date:** 28 December 2026

---

## PROJECT IDENTITY

**Topic:** Uncertainty-Calibrated ML Surrogate for Tolerance Analysis of a Dual-Band Glass-Substrate Antenna
**Base antenna:** WWAA / `tota.aedt` (WWAA_gain3) — dual-band 2.4/5.8 GHz
**HFSS project file:** `ourproject.aedt` (in this folder)
**Roles:** Hassan = software/ML/UQ/pipeline/writing. Anour = EM/HFSS/simulations/convergence.

---

## CURRENT STATUS

**Gate 1 status:** IN PROGRESS (blocked waiting on Anour's HFSS convergence data)
**Pipeline steps completed:** 01–05 all pass ✅
**Baseline QA results:** 3 OK, 6 REVIEW, 1 NO_DATA
- OK: band_low_edge_lo (2.244 vs 2.24), eff_2g4 (92.34 vs 94.2), gain_5g8 (3.60 vs 3.39)
- REVIEW: S11 both bands, band edges, eff_5g8, gain_2g4
- NO_DATA: band_high_edge_hi (S11 stays below -10 dB past 6.2 GHz)

---

## PIPELINE COMMANDS (RUN IN ORDER)

Run all from: `C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE`

```
Step 01: python scripts\01_validate_parameters.py        # Validate metadata CSVs ✅ PASSED
Step 02: python scripts\02_generate_oat.py               # Generate 19-run OAT table ✅ DONE
Step 03: python scripts\03_parse_exports.py              # Parse raw CSVs from data/raw/ ✅ PASSED
Step 04: python scripts\04_qa_baseline.py --design-id BASE-000-NOMINAL   # Baseline QA vs paper ✅ PASSED
Step 05: python scripts\05_extract_targets.py            # Extract 14 targets per design ✅ PASSED
Step 06: python scripts\06_analyze_oat.py                # OAT factor ranking (after 19 OAT runs)
Step 07: python scripts\07_generate_lhs.py --factors Wf Wt a h_sub eps_r tan_delta Ls Ws t_metal --n 200 --seed 42   # LHS dataset (Gate 1 only)
```

---

## GATE 1 — WHAT'S NEEDED FROM ANOUR (BLOCKER)

| Item | Status | What to send |
|------|--------|--------------|
| Convergence data (actual passes, final delta S, tetrahedra count, mesh cells) | ❌ Missing | From HFSS solution data |
| `runtime.csv` | ❌ Missing | Runtime for nominal + 2 extreme designs |
| `convergence_ok = yes` in `simulations.csv` | ❌ Missing | Only if ΔS ≤ 0.02 for 2 consecutive passes |
| Anour's GitHub username/email | ❌ Missing | For collaborator Write access |
| Full `BASE-000-NOMINAL.csv` with gain/efficiency at all frequencies | ✅ Done (501 points, 2–7 GHz) | Already in `data/raw/` |

**Once Anour sends these:** Update `data/metadata/simulations.csv`, set `convergence_ok = yes`, then proceed to OAT (19 simulations).

---

## 9 CONFIRMED INPUT PARAMETERS (parameters.csv — all `confirmed`)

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

**Mesh constraint:** pitch `p = 2.0 mm` fixed, spacing `s = p − a`, mesh cells `17 × 14`

**Air domain (confirmed):** 144 × 136.25 × 82.25 mm (from `airbox information.txt`)

---

## 14 OUTPUT TARGETS (outputs.csv — all `provisional`)

Primary (10): f_res_low, S11_min_low, S11_worst_2g, f_res_high, S11_min_high, S11_worst_5g, f_5g_edge_lo, f_5g_edge_hi, margin_5g_lo_MHz, margin_5g_hi_MHz
Secondary (4): gain_low, gain_high, eff_low, eff_high

**Search windows:** [2.0, 3.2] GHz and [5.4, 6.2] GHz
**WLAN bands:** 2.400–2.4835 GHz and 5.725–5.875 GHz
**Threshold:** −10 dB

---

## NEXT ACTIONS (IN ORDER)

1. **Wait for Anour** to send: convergence data, runtime.csv, GitHub username
2. **Update** `data/metadata/simulations.csv` with convergence_ok = yes, mesh_cells, runtime_min, run_date
3. **Send** `design/oat_requests.csv` (19 runs) to Anour for HFSS simulation
4. **After Anour sends 19 OAT CSVs:** put in `data/raw/`, run `03` → `05` → `06`
5. **Select 6–8 factors** from OAT screening summary
6. **Run `07`** to generate LHS dataset (150–250 runs)
7. **Anour simulates LHS designs**, sends CSVs
8. **Train surrogate models** (Ridge, Random Forest, XGBoost, Gaussian Process + conformal calibration)
9. **Reliability audit + selective-simulation rule** + paper writing

---

## SCOPE GUARDRAILS

- Simulation-only: no fabricated prototypes, no VNA measurements, no sim-to-measurement claims
- Contribution: reliability/calibration audit + selective-simulation rule; no new antenna, no new ML architecture
- Do NOT commit HFSS/CST binaries (.aedt, .aedtresults) or unpublished IEEE PDFs to GitHub
- Only CSV exports belong in `data/raw/`

---

## IMPORTANT FILES IN THIS WORKSPACE

- `data/metadata/parameters.csv` — 9 confirmed input factors
- `data/metadata/fixed_parameters.csv` — 14 fixed constants + air domain
- `data/metadata/simulations.csv` — simulation manifest (1 row: BASE-000-NOMINAL, needs completion)
- `data/metadata/outputs.csv` — 14 target definitions
- `data/metadata/baseline_reference_paper.csv` — paper reference values
- `data/raw/BASE-000-NOMINAL.csv` — baseline export (501 points, 2–7 GHz)
- `design/oat_requests.csv` — 19-run OAT table
- `data/processed/clean/BASE-000-NOMINAL.csv` — cleaned baseline
- `data/processed/baseline_qa.csv` — baseline QA report
- `data/processed/targets.csv` — 14 extracted targets
- `handover/GATE1_STATUS_AND_ACTIONS.md` — full Gate 1 checklist
- `handover/PAPER_OUTLINE_AND_METHOD_PLAN.md` — paper outline draft
- `Solver_Settings.txt` — HFSS solver settings from Anour
- `Nine confirmed ranges.txt` — Anour's confirmed parameter baselines
- `airbox information.txt` — air box dimensions from Anour
- `build_baseline_from_existing.py` — script that built baseline CSV from existing data
- `merge_all_designs.py` — script to merge S11+Gain+Eff into single CSVs

---

## GITHUB

**Repo:** https://github.com/casacoastje-lab/antenna-surrogate-uq
**Branch:** main
**Last commit:** ebcf268 — "Complete baseline pipeline: 501-point sweep, 14 targets extracted, QA report generated"
**Remote URL:** https://github.com/casacoastje-lab/antenna-surrogate-uq.git

**To push:** `git push origin main`
**To pull:** `git pull origin main`

---

## THESIS NOTE (SEPARATE — DO NOT CONFUSE)

Hassan also has a separate thesis project at `C:\Users\Administrator\Desktop\these project` about "Natural-Language AI Agents vs. Traditional Workflow Automation". Defence is 28 December 2026. **This is NOT the antenna project. Do not mix them.**

---

## HFSS SCRIPTS (for running 19 OAT simulations)

In `hfss_scripts_standalone/`:
- `run_BASE-000-NOMINAL.py` through `run_OAT-009-t_metal-HIGH.py`
- Each script sets one parameter, runs Setup_S28, exports S11/Gain/Eff
- **Keep HFSS open** with ourproject.aedt loaded, run each via Tools > Run Script
- **One at a time**, wait for each to finish

---

**If I forget anything, re-read this file first.**
