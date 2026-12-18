# Gate 1 handover checklist — software side ready

**Project:** antenna-surrogate-uq — *When Can We Trust the Surrogate? Uncertainty-Calibrated ML for Tolerance Analysis of a Glass-Substrate Meshed-Ground Monopole Antenna*

**Date:** 18 December 2026

This checklist lists what the software-side pipeline needs from Anwar to start and pass Gate 1. All scripts are in the private repository `casacoastje-lab/antenna-surrogate-uq` (Hassan will add Anwar as a collaborator). No real simulations have been processed yet.

## 1. Metadata and tolerance confirmation

The nine candidate inputs below are encoded in `data/metadata/parameters.csv` with **provisional** ranges. Please edit the ranges in that file (or reply with the corrected values) based on realistic fabrication and glass-material specifications.

| Symbol | Parameter | Baseline | Provisional low | Provisional high | Unit | Notes |
|---|---|---:|---:|---:|---|---|
| `Ds` | Star-loop radiator span | 18.0 | 17.9 | 18.1 | mm | range provisional |
| `Hs` | Star-loop radiator height | 14.0 | 13.9 | 14.1 | mm | range provisional |
| `wr` | Radiator trace width | 0.5 | 0.45 | 0.55 | mm | range provisional |
| `Wf` | Feed line width | 3.0 | 2.95 | 3.05 | mm | range provisional |
| `Wt` | Trunk width | 4.0 | 3.95 | 4.05 | mm | range provisional |
| `a` | Meshed-ground aperture | 1.5 | 1.45 | 1.55 | mm | pitch `p = 2.0 mm` fixed; spacing `s = p − a` |
| `h_sub` | Glass substrate thickness | 1.6 | 1.5 | 1.7 | mm | range provisional |
| `eps_r` | Relative permittivity | 5.5 | 5.4 | 5.6 | – | range provisional |
| `tan_delta` | Loss tangent | 0.01 | 0.008 | 0.012 | – | range provisional |

Also please confirm:

- Feed and trunk lengths stay fixed during the initial OAT (`Lf = 15 mm`, `Lt = 15 mm`), or tell us to add them as factors.
- The 17 × 14 mesh cells and pitch `p = 2.0 mm` are fixed; only aperture `a` varies, with spacing `s = p − a` applied automatically in the design table.
- Whether any of the provisional output definitions in `data/metadata/outputs.csv` should change: search windows `[2.0, 3.2]` GHz and `[5.4, 6.2]` GHz, −10 dB edge definition, and secondary gain/efficiency evaluated at 2.4 and 5.8 GHz.
- The air-domain decision after the convergence comparison: original `90 × 90 × 45 mm` vs. a larger domain. Record the final choice in `data/metadata/fixed_parameters.csv` (`air_domain_x_mm`, `air_domain_y_mm`, `air_domain_z_mm`).

After ranges are confirmed, Hassan sets `status=confirmed` in `parameters.csv`, reruns `scripts/01_validate_parameters.py` and `scripts/02_generate_oat.py`, and sends the regenerated `design/oat_requests.csv`.

## 2. Baseline model package

Please provide when ready:

1. HFSS/CST project or CAD, including full star-loop coordinates and all geometry needed to rebuild the baseline.
2. Simulator name and version/edition, solver type, mesh settings (cell count or mesh operation), convergence criteria and convergence evidence.
3. Air-domain convergence comparison (original 90 × 90 × 45 mm vs. larger box) and recommended final domain.
4. Baseline responses for `BASE-000-NOMINAL`: `S11`, realized gain, radiation efficiency; complex `S11` if easy. Same frequency sweep as later runs.
5. Runtime check on the nominal design and two representative extreme designs for S11 + realized gain + radiation efficiency, so we can choose 150 vs. 200 vs. 250 runs.

## 3. Raw export format

- One CSV per design in `data/raw/<design_id>.csv` (for example `data/raw/BASE-000-NOMINAL.csv`).
- Required columns:

```text
freq_GHz,S11_dB,realized_gain_dBi,radiation_efficiency_pct
```

- Optional columns: `S11_real,S11_imag` (kept only if both are numeric and complete in every row).
- Units: frequency GHz, S11 dB, realized gain dBi, radiation efficiency percent (0–100).
- Use UTF-8, comma-separated, decimal point; sort rows by increasing frequency (the parser can sort if needed); no duplicate or blank values; at least two points.
- Keep one identical frequency sweep for all runs and make sure it covers the WLAN bands and the provisional search windows (at least `[2.0, 3.2]` and `[5.4, 6.2]` GHz).
- Raw files are kept read-only; cleaned copies are written to `data/processed/clean/`.

## 4. OAT request table (provisional, 19 runs)

File: `design/oat_requests.csv`. It contains 1 nominal (`BASE-000-NOMINAL`, which is also the baseline reproduction point) plus low/high runs for each factor:

```text
BASE-000-NOMINAL
OAT-001-Ds-LOW / HIGH
OAT-002-Hs-LOW / HIGH
OAT-003-wr-LOW / HIGH
OAT-004-Wf-LOW / HIGH
OAT-005-Wt-LOW / HIGH
OAT-006-a-LOW / HIGH
OAT-007-h_sub-LOW / HIGH
OAT-008-eps_r-LOW / HIGH
OAT-009-tan_delta-LOW / HIGH
```

The table includes the derived `s_derived_mm` and fixed `p_fixed_mm` columns, so every row can be checked before simulation.

## 5. Simulation manifest

For every simulated design, add a row to `data/metadata/simulations.csv` (or send the values to Hassan):

```text
design_id, stage, simulator, simulator_version, solver, mesh_cells, air_domain_mm, runtime_min, convergence_ok, run_date, operator, raw_file, notes
```

`convergence_ok` accepts `yes`, `no`, `unknown`, or blank. Gate 1 needs an explicit convergence confirmation (`yes`) for the baseline.

## 6. Gate 1 sequence

1. Anwar sends baseline package, convergence evidence, baseline exports, runtime check and corrected tolerance ranges.
2. Hassan runs: `01_validate_parameters.py` → update metadata → `02_generate_oat.py` → after exports `03_parse_exports.py` → `04_qa_baseline.py`.
3. Joint review: baseline QA vs. the published values (`S11(2.4) = −15.74 dB`, `S11(5.8) = −36.44 dB`; bands 2.24–2.96 GHz and 5.69–5.93 GHz; efficiency 94.2 % / 75.8 %; gain 2.00 / 3.39 dBi). Current tolerances in `baseline_reference_paper.csv` are provisional screening values only. Final acceptance thresholds will be agreed after seeing the baseline convergence run.
4. Anwar simulates the confirmed OAT table and sends raw exports + manifest.
5. Hassan runs `03_parse_exports.py`, `05_extract_targets.py`, `06_analyze_oat.py` and shares the factor ranking / per-target swings.
6. Joint decision on 6–8 factors, final tolerance ranges, and dataset size; then `07_generate_lhs.py` produces the LHS request table once parameters are marked `confirmed`.

## 7. Authorship confirmation (one line needed)

Proposed line for the first paper:

> Hassan (first author), Anwar Ennasim (co-author), with the contribution split we agreed.

Please reply explicitly that this author line and contribution split are acceptable before the main simulation and writing stages. A short confirmation email/message is enough.

## 8. Repository access

- Repo: `https://github.com/casacoastje-lab/antenna-surrogate-uq` (private).
- Hassan needs Anwar’s GitHub username or email to add him under **Settings → Collaborators → Add people → Write**.
- Anwar can then clone with `git clone https://github.com/casacoastje-lab/antenna-surrogate-uq.git` after accepting the invitation.
