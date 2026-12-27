# Gate 1 status and joint action list

**Date:** 27 December 2026
**Reference workspace (Hassan + supervisor):** `C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE`
**Anwar's HFSS project:** `C:\Users\Administrator\Desktop\WWAA\tota.aedt` (WWAA_gain3 dual-band)
**Source of truth:** `git@github.com:casacoastje-lab/antenna-surrogate-uq.git` (`main`, commit `0e5a210`)

## 1. Software pipeline verification (27 Dec 2026)

Verified in the reference workspace with Python 3.10.11:

- `python -m unittest discover -s tests -v` → **41/41 tests pass** (0.80 s).
- `python scripts/01_validate_parameters.py` → **PASSED: 0 errors, 0 warnings** (9 active inputs, 14 fixed constants, 14 targets, 10 baseline metrics, 1 simulation row).
- `python scripts/02_generate_oat.py` → reproduces `design/oat_requests.csv` (19 provisional runs).
- `python scripts/03_parse_exports.py` → cleaned `BASE-000-NOMINAL.csv` (9 points, 2.35–6 GHz).
- `python scripts/04_qa_baseline.py --design-id BASE-000-NOMINAL` → baseline QA report generated.
- `python scripts/05_extract_targets.py` → 14 targets extracted for BASE-000-NOMINAL.

No OAT simulations run yet (only baseline). No ML/UQ analysis started (intentionally gated on Gate 1).

## 2. HFSS installation

HFSS 22.1 is installed at `D:\Program Files\AnsysEM\v221\Win64` (executable: `ansysedt.exe`). Cannot run HFSS from this agent — Anwar must open `tota.aedt` in HFSS to export CSVs and confirm settings.

## 3. Baseline export received (BASE-000-NOMINAL.csv)

**File:** `data/raw/BASE-000-NOMINAL.csv` — 9 frequency points:
- Lower band: 2.35, 2.40, 2.45, 2.50 GHz (S11: -18.27, -19.61, -17.91, -15.09 dB)
- Upper band: 5.60, 5.70, 5.80, 5.90, 6.00 GHz (S11: -9.51, -16.01, -27.47, -26.72, -20.16 dB)

**Solver_Settings.txt** received:
- HFSS driven solution, first-order basis
- Adaptive frequency: 5.8 GHz, max delta S: 0.02
- Adaptive passes: min 3, max 16, 2 converged
- Mesh refinement: 30% per pass, lambda refinement on
- Sweeps: 2.35–2.50 GHz (50 MHz step), 5.60–6.00 GHz (100 MHz step), 2–7 GHz interpolating (10 MHz step)
- Air domain: air box with 40mm padding, radiation boundary
- Port: lumped port, 50 ohm

**Still missing from HFSS solution data:** actual passes, final delta S, number of tetrahedra, mesh cells, runtime.

## 4. Baseline QA results (vs Anwar 2026 dual-band paper)

| Metric | Computed | Paper | Tolerance | Status |
|--------|----------|-------|-----------|--------|
| S11 at 2.4 GHz (dB) | -19.61 | -15.74 | ±1.0 | REVIEW (delta -3.87) |
| S11 at 5.8 GHz (dB) | -27.47 | -36.44 | ±3.0 | REVIEW (delta +8.97) |
| Band low edge lo (GHz) | MISSING | 2.24 | ±0.03 | NO_DATA |
| Band low edge hi (GHz) | MISSING | 2.96 | ±0.03 | NO_DATA |
| Band high edge lo (GHz) | 5.608 | 5.69 | ±0.03 | REVIEW (delta -0.082) |
| Band high edge hi (GHz) | MISSING | 5.93 | ±0.03 | NO_DATA |
| Efficiency 2.4 GHz (%) | 92.34 | 94.2 | ±2.0 | OK (provisional) |
| Efficiency 5.8 GHz (%) | 87.11 | 75.8 | ±2.0 | REVIEW (delta +11.31) |
| Gain 2.4 GHz (dBi) | 2.32 | 2.00 | ±0.3 | REVIEW (delta +0.32) |
| Gain 5.8 GHz (dBi) | 3.60 | 3.39 | ±0.3 | OK (provisional) |

**Summary:** 2 OK (provisional), 5 REVIEW, 3 NO_DATA.

**Issues:**
- Sweep only covers 2.35–2.50 and 5.60–6.00 GHz; search windows [2.0, 3.2] and [5.4, 6.2] not fully covered → missing band-edge crossings
- `convergence_ok` is `unknown` for BASE-000-NOMINAL; Gate 1 requires explicit convergence check

## 5. Gate 1 — what Anwar must deliver (owner: Anwar)

1. Confirm which HFSS project is the baseline: `tota.aedt` in `C:\Users\Administrator\Desktop\WWAA\` (WWAA_gain3 dual-band).
2. Re-export `BASE-000-NOMINAL.csv` with the full 2–7 GHz interpolating sweep (10 MHz step) so search windows [2.0, 3.2] and [5.4, 6.2] GHz are fully covered.
3. Fill `Solver_Settings.txt` missing values from HFSS solution data: actual passes, final delta S, tetrahedra count, mesh cells, runtime.
4. Air-domain convergence comparison (current: 40mm padding air box vs alternatives); record final choice in `data/metadata/fixed_parameters.csv`.
5. Row for `BASE-000-NOMINAL` in `data/metadata/simulations.csv` (already present but needs `convergence_ok = yes`, mesh cells, runtime, run date).
6. Runtime measurement for nominal + two representative extreme designs (sets final dataset size in 150–250 range).
7. Confirmed tolerance ranges for the 9 inputs in `data/metadata/parameters.csv` (currently all `provisional`):
   - `Wf` (feed width): 2.4mm, low 2.35, high 2.45
   - `Wt` (trunk width): 3.0mm, low 2.95, high 3.05
   - `a` (mesh aperture): 1.90mm, low 1.85, high 1.95 (p=2.0mm fixed, s=p-a)
   - `h_sub` (substrate thickness): 1.6mm, low 1.5, high 1.7
   - `eps_r` (permittivity): 6.0, low 5.8, high 6.2
   - `tan_delta` (loss tangent): 0.01, low 0.008, high 0.012
   - `Ls` (substrate/radiator length): 45.0mm, low 44.5, high 45.5 (replaces star-loop span Ds)
   - `Ws` (substrate/ground width): 34.0mm, low 33.5, high 34.5 (replaces star-loop height Hs)
   - `t_metal` (copper thickness): 0.035mm, low 0.030, high 0.040 (replaces trace width wr)
8. Confirm target definitions/windows in `data/metadata/outputs.csv` (currently [2.0, 3.2] and [5.4, 6.2] GHz search windows, 2.4/5.8 GHz WLAN bands).
9. GitHub username/email for collaborator access (Write).
10. Written one-line confirmation of author order and contribution split.

## 6. Gate 1 — Hassan's actions once exports arrive

1. `python scripts/01_validate_parameters.py` (after updating `parameters.csv` to `status=confirmed`).
2. `python scripts/02_generate_oat.py` → regenerate `design/oat_requests.csv` and send to Anwar.
3. After full baseline export: `python scripts/03_parse_exports.py` → `python scripts/04_qa_baseline.py --design-id BASE-000-NOMINAL` → `python scripts/05_extract_targets.py`.
4. Joint review of baseline QA vs paper values; agree final acceptance thresholds.
5. After 19 OAT exports + manifest: `03` → `05` → `python scripts/06_analyze_oat.py`; jointly select 6–8 factors and final dataset size.
6. Only after Gate 1 sign-off: `python scripts/07_generate_lhs.py --factors ... --n <150-250> --seed 42`, then build ML surrogate, calibrated/conformal uncertainty, reliability audit, and selective-simulation evaluation.

## 7. Scope guardrails (agreed)

- Simulation-only: no fabricated prototypes, no VNA measurements, no sim-to-measurement calibration claims.
- Contribution: reliability/calibration audit + selective-simulation rule; no new antenna, no new ML architecture claimed.
- Do not commit HFSS/CST binaries (.aedt, .aedtresults) or unpublished IEEE PDFs to the repository; CSV exports belong in `data/raw/`.
