# Gate 1 status and joint action list

**Date:** 23 December 2026
**Reference workspace (Hassan + supervisor):** `C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE`
**Anwar's workspace:** `C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_Project`
**Source of truth:** `git@github.com:casacoastje-lab/antenna-surrogate-uq.git` (`main`, commit `457a9c8`)

## 1. Software pipeline verification (23 Dec 2026)

Verified in the reference workspace with Python 3.10.11:

- `python -m unittest discover -s tests -v` → **41/41 tests pass** (0.80 s).
- `python scripts/01_validate_parameters.py` → **PASSED: 0 errors, 0 warnings** (9 active inputs, 14 fixed constants, 14 targets, 10 baseline metrics, 0 simulation rows).
- `python scripts/02_generate_oat.py` reproduces `design/oat_requests.csv` (19 provisional runs).

No EM simulation data exists in either workspace yet; no ML/UQ analysis has started (intentionally gated on Gate 1).

## 2. Workspace alignment — Anwar's folder vs. reference clone

Anwar's folder now contains the full scaffold copied manually, but differs from the actual repository:

| Item | Status |
| --- | --- |
| `scripts/` (15 files) | present, identical |
| `handover/ANWAR_HANDOVER_CHECKLIST.md`, `README.md`, `arreadme.md`, `requirements.txt`, `design/oat_requests.csv`, `data/metadata/*.csv` | present, content identical except CRLF line endings in `data/metadata/fixed_parameters.csv` |
| `tests/` (6 files) | **missing** — `python -m unittest discover -s tests` fails with `ImportError: Start directory is not importable: 'tests'` |
| `.gitattributes`, `.gitignore`, `data/raw/.gitkeep`, `data/processed/.gitkeep`, `figures/.gitkeep` | **missing** |
| `data/fixed_parameters.csv` (duplicate at `data/` root) | **extra leftover** — remove |
| `{data,design,scripts,handover,figures}` empty directory | **extra leftover** — remove |

**Recommended fix:** use the reference clone as the working copy (or copy `tests/` plus the `.git*` and `.gitkeep` files into Anwar's folder), and delete the two leftovers. Do not edit `data/fixed_parameters.csv` at the `data/` root.

## 3. Gate 1 — what Anwar must deliver (owner: Anwar)

1. HFSS/CST baseline project or CAD with full star-loop coordinates, simulator name/version/edition, solver and mesh settings, convergence criteria and evidence.
2. Air-domain convergence comparison: original `90 × 90 × 45 mm` vs. larger box; record final choice in `data/metadata/fixed_parameters.csv` (`air_domain_x_mm`, `air_domain_y_mm`, `air_domain_z_mm`).
3. Nominal baseline export at `data/raw/BASE-000-NOMINAL.csv` with columns `freq_GHz,S11_dB,realized_gain_dBi,radiation_efficiency_pct` (optional `S11_real,S11_imag`), one consistent sweep covering at least `[2.0, 3.2]` and `[5.4, 6.2]` GHz.
4. Row for `BASE-000-NOMINAL` in `data/metadata/simulations.csv` (simulator, version, solver, mesh cells, air domain, runtime, `convergence_ok = yes`, run date, operator, raw file, notes).
5. Runtime measurement for nominal + two representative extreme designs (sets final dataset size in the 150–250 range).
6. Confirmed realistic tolerance ranges for the 9 candidate inputs in `data/metadata/parameters.csv` (currently all `provisional`), confirmation of fixed lengths `Lf = 15 mm`, `Lt = 15 mm` and mesh `17 × 14`, `p = 2.0 mm`, `s = p − a`, and confirmation of target definitions/windows in `data/metadata/outputs.csv`.
7. Written one-line confirmation of author order and contribution split, plus GitHub username/email for collaborator access.

## 4. Gate 1 — Hassan's actions once exports arrive

1. `python scripts/01_validate_parameters.py` (after updating `parameters.csv` to `status=confirmed`).
2. `python scripts/02_generate_oat.py` → regenerate `design/oat_requests.csv` and send to Anwar.
3. After baseline export: `python scripts/03_parse_exports.py` → `python scripts/04_qa_baseline.py --design-id BASE-000-NOMINAL` → `python scripts/05_extract_targets.py`.
4. Joint review of `data/processed/baseline_qa.csv` against paper values (`S11(2.4) = −15.74 dB`, `S11(5.8) = −36.44 dB`, bands `2.24–2.96` and `5.69–5.93 GHz`, efficiency `94.2 / 75.8 %`, gain `2.00 / 3.39 dBi`) and agreement on final acceptance thresholds.
5. After 19 OAT exports + manifest: `03` → `05` → `python scripts/06_analyze_oat.py`; jointly select 6–8 factors and final dataset size.
6. Only after Gate 1 sign-off: `python scripts/07_generate_lhs.py --factors ... --n <150-250> --seed 42`, then build ML surrogate, calibrated/conformal uncertainty, reliability audit, and selective-simulation evaluation.

## 5. Scope guardrails (agreed)

- Simulation-only: no fabricated prototypes, no VNA measurements, no sim-to-measurement calibration claims.
- Contribution: reliability/calibration audit + selective-simulation rule; no new antenna, no new ML architecture claimed.
- Do not commit HFSS/CST binaries or unpublished IEEE PDFs to the repository.
