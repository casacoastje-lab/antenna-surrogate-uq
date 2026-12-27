# antenna-surrogate-uq

Software and reproducibility workspace for the conference paper:

**“When Can We Trust the Surrogate? Uncertainty-Calibrated ML for Tolerance Analysis of a Glass-Substrate Meshed-Ground Monopole Antenna”**

This repository is developed jointly by **Hassan** (software / ML / UQ workstream) and **Anwar Ennasim** (antenna design / HFSS-CST / EM workstream). The work is **simulation-only** at this stage: no VNA measurements, no fabricated prototypes, and no measurement-based claims.

> **Current status (18 December 2026):** the software pipeline and metadata contract are in place and tested. **Gate 1 has not started yet** because Anwar’s baseline model, simulator settings, convergence results, runtime check, and confirmed tolerance ranges are still pending. No real simulation data has been processed or committed.

An Arabic translation of this file is available in [arreadme.md](arreadme.md).

---

## 1. Project at a glance

| Item | Status / decision |
|---|---|
| Working title | *When Can We Trust the Surrogate? Uncertainty-Calibrated ML for Tolerance Analysis of a Glass-Substrate Meshed-Ground Monopole Antenna* |
| Base antenna | Anwar’s dual-band 2.4 / 5.8 GHz glass-substrate meshed-ground monopole (17 × 14 apertures, pitch 2.0 mm, aperture 1.5 mm, spacing 0.5 mm) |
| Journal extension (later) | Anwar’s quad-band Fibonacci-tree glass antenna; used only if the paper is expanded |
| First target | Simulation-only conference paper (IEEE AP-S/URSI, EuCAP, PIERS, or a regional IEEE venue) |
| Repository | Private GitHub repository: `git@github.com:casacoastje-lab/antenna-surrogate-uq.git` |
| Commit identity | `hassan <hassanoubihi@stu.cwnu.cn>` |
| Research question | Under joint geometry, meshed-ground, and glass-substrate variation, can an ML surrogate’s uncertainty estimates reliably identify untrustworthy predictions of resonance, matching, gain, and efficiency, including under out-of-distribution (OOD) conditions? |
| Planned contribution | A **reliability / calibration audit** plus a **selective-simulation rule**: accept the surrogate output only when its calibrated interval meets the tolerance requirement; otherwise run the EM simulator. Savings are reported as saved simulations / avoided runtime. |
| Not claimed | A new antenna, a new ML architecture, generic first use of surrogate modeling, or “sim-to-measurement calibration”. Final novelty wording remains tentative until the final literature check. |
| Scope split | **Hassan:** Python pipeline, data schema, sampling, ML/UQ, conformal prediction, reliability audit, splits, figures, repository, software-side writing. **Anwar:** antenna design, HFSS/CST projects, CAD, parameterization, tolerance ranges, simulations, convergence, EM interpretation. |
| Authorship | Proposed: **Hassan (first author), Anwar Ennasim (co-author)** with the role split above. Anwar agreed to the role division in writing; an explicit one-line confirmation of author order and contribution list is still pending before the main work. |

---

## 2. What has been built so far

Today’s work (18 December 2026) on the software side produced a complete, tested scaffold that can ingest Anwar’s exports as soon as the Gate 1 data arrives.

### 2.1 Environment and GitHub setup

- Verified **Git 2.56.1** at `C:\Program Files\Git\cmd\git.exe`.
- Installed **Python 3.12.10** (64-bit) with `pip 25.0.1` at `C:\Users\hassa\AppData\Local\Programs\Python\Python312\python.exe`. The installer was downloaded from the Huawei Cloud mirror because the direct python.org download timed out on this network.
- Generated an ed25519 SSH key in `~/.ssh/id_ed25519` and added `~/.ssh/config` so `github.com` is reached through `ssh.github.com:443` (normal HTTPS to github.com was timing out or resetting on this network, while SSH over port 443 works).
- Hassan added the public key to GitHub. SSH authentication was verified as `Hi casacoastje-lab!`.
- `git ls-remote` confirmed the GitHub repository exists (empty at the time) and is reachable via SSH.
- This scaffold was created, committed, and pushed to `origin/main` after the user switched to Build mode and supplied the commit name and email.
- No GitHub CLI (`gh`) is installed; collaborator access for Anwar must be added through the repository Settings → Collaborators page or with a future API token.

### 2.2 Metadata contract

Files in `data/metadata/`:

| File | Contents |
|---|---|
| `parameters.csv` | 9 active candidate input factors for the initial OAT; all marked `provisional` |
| `fixed_parameters.csv` | 14 fixed constants and provisional air-domain dimensions |
| `outputs.csv` | 14 extraction targets (10 primary, 4 secondary) with windows, thresholds and definitions |
| `simulations.csv` | Simulation-run metadata manifest (header only; no runs yet) |
| `baseline_reference_paper.csv` | 10 paper-reported baseline metrics with **provisional** screening tolerances |

No threshold, band edge or search window is hard-coded in the extraction scripts; they are read from `outputs.csv`.

### 2.3 Scripts and test suite

Seven numbered pipeline scripts plus reusable helper modules are in `scripts/`; 41 automated tests in `tests/` pass on Python 3.12.10 using only the standard library.

### 2.4 Generated OAT request table

`design/oat_requests.csv` was generated from the provisional metadata and validated:

- **19 runs** = 1 nominal (`BASE-000-NOMINAL`) + 2 levels (low/high) × 9 active factors.
- The nominal design doubles as the baseline reproduction point (same geometry/material values as Anwar’s paper).
- Mesh constraint is encoded row by row: **pitch `p = 2.0 mm` fixed**, derived spacing **`s = p − a`**.
- Values are still **provisional** and must be regenerated after Anwar confirms realistic fabrication/material ranges.

### 2.5 Documentation

- `README.md` (this file) and its Arabic translation `arreadme.md`.
- `handover/ANWAR_HANDOVER_CHECKLIST.md` — concise checklist Anwar can follow to deliver the model, exports, convergence evidence and tolerance edits.

---

## 3. Research scope and agreements

### 3.1 Agreed decisions

1. The base antenna is the dual-band meshed-ground glass monopole from Anwar’s 2026 IEEE conference paper (`10.1109/EIEAI71155.2026.11794636`).
2. The quad-band Fibonacci-tree glass antenna (`10.1109/EIEAI71155.2026.11794862`) is reserved for a later journal extension.
3. The software-side contribution is a reliability/calibration audit and selective-simulation rule, not a new antenna or new ML architecture.
4. The mesh is parameterized with the 17 × 14 cells fixed at pitch `p = 2.0 mm`; aperture `a` varies and spacing is always `s = p − a`.
5. Gate 1 must pass before the larger dataset is generated: reproduce the baseline, verify simulator settings and mesh/boundary convergence, and run the OAT screening.
6. Feed and trunk lengths (`Lf = 15 mm`, `Lt = 15 mm`) stay fixed during the initial OAT.
7. Air-domain choice (original 90 × 90 × 45 mm vs. a larger box) stays pending until Anwar’s convergence check.
8. The first three simulation exports (nominal + two representative extremes) will estimate runtime for S11 + realized gain + radiation efficiency, which sets the final dataset size (target range 150–250 runs).

### 3.2 Simulation-only rule

Until further notice, every label must come from HFSS/CST simulation exports. No claims may refer to measurements, prototypes or fabrication. The transparent plastic/meshed-ground optical transmittance is not part of this study; Anwar’s paper already notes that geometric open area is not measured transmittance.

### 3.3 Cleaned data flow

```text
Anwar raw exports (one CSV per design, e.g. data/raw/BASE-000-NOMINAL.csv)
        │  scripts/03_parse_exports.py  (validate, sort, clean; raw stays untouched)
        ▼
data/processed/clean/<design_id>.csv + data/processed/export_index.csv
        │  scripts/05_extract_targets.py  (outputs.csv definitions)
        ▼
data/processed/targets.csv  (one row per design: 14 targets + qa_flags)
        │  scripts/06_analyze_oat.py  (after OAT runs)
        ▼
data/processed/oat_screening.csv + oat_screening_summary.csv
```

Baseline QA (`scripts/04_qa_baseline.py`) reads the cleaned baseline response and writes `data/processed/baseline_qa.csv` and `baseline_qa_summary.txt`.

---

## 4. Repository structure

```text
antenna-surrogate-uq/
├── README.md
├── arreadme.md
├── requirements.txt
├── .gitignore
├── .gitattributes
├── data/
│   ├── raw/                         # Anwar's raw exports (currently empty)
│   ├── processed/                   # generated clean data, targets, QA, screening
│   └── metadata/
│       ├── parameters.csv
│       ├── fixed_parameters.csv
│       ├── outputs.csv
│       ├── simulations.csv
│       └── baseline_reference_paper.csv
├── design/
│   └── oat_requests.csv             # 19 generated provisional OAT runs
├── scripts/
│   ├── common.py                    # paths and CSV helpers
│   ├── metadata.py                  # load/validate metadata, mesh constraint
│   ├── designs.py                   # build/validate design tables
│   ├── responses.py                 # validate/clean raw exports
│   ├── targets.py                   # target-extraction engine
│   ├── screening.py                 # OAT screening analysis
│   ├── lhs.py                       # Latin hypercube generator + manifest
│   ├── baseline_qa.py               # baseline comparison logic
│   ├── 01_validate_parameters.py
│   ├── 02_generate_oat.py
│   ├── 03_parse_exports.py
│   ├── 04_qa_baseline.py
│   ├── 05_extract_targets.py
│   ├── 06_analyze_oat.py
│   └── 07_generate_lhs.py
├── tests/
│   ├── _helpers.py
│   ├── test_metadata_and_designs.py
│   ├── test_responses_and_targets.py
│   ├── test_baseline_qa.py
│   ├── test_oat_and_lhs.py
│   └── test_cli_pipeline.py
├── figures/                         # planned paper figures (empty)
└── handover/
    └── ANWAR_HANDOVER_CHECKLIST.md
```

Planned later (not created yet because they depend on real data): modeling/calibration/audit scripts (e.g. training, conformal calibration, reliability maps, selective-simulation evaluation), figure-generation scripts, and manuscript source. Heavy EM binaries (`*.aedt`, `*.cst`, etc.) are ignored by Git and should stay outside the repository; CSV exports belong in `data/raw/`.

---

## 5. Metadata details

### 5.1 `data/metadata/parameters.csv` — candidate inputs (all provisional)

| ID | Symbol | CSV column | Name | Group | Unit | Baseline | Low | High | Tolerance | Status |
|---|---|---|---|---|---|---:|---:|---:|---:|---|
| P01 | `Ds` | `Ds_mm` | Star-loop radiator span | geometry | mm | 18.0 | 17.9 | 18.1 | 0.10 | provisional |
| P02 | `Hs` | `Hs_mm` | Star-loop radiator height | geometry | mm | 14.0 | 13.9 | 14.1 | 0.10 | provisional |
| P03 | `wr` | `wr_mm` | Radiator trace width | geometry | mm | 0.5 | 0.45 | 0.55 | 0.05 | provisional |
| P04 | `Wf` | `Wf_mm` | Feed line width | geometry | mm | 3.0 | 2.95 | 3.05 | 0.05 | provisional |
| P05 | `Wt` | `Wt_mm` | Trunk width | geometry | mm | 4.0 | 3.95 | 4.05 | 0.05 | provisional |
| P06 | `a` | `a_mm` | Meshed-ground aperture | mesh | mm | 1.5 | 1.45 | 1.55 | 0.05 | provisional |
| P07 | `h_sub` | `h_sub_mm` | Glass substrate thickness | geometry | mm | 1.6 | 1.5 | 1.7 | 0.10 | provisional |
| P08 | `eps_r` | `eps_r` | Relative permittivity | material | – | 5.5 | 5.4 | 5.6 | 0.10 | provisional |
| P09 | `tan_delta` | `tan_delta` | Loss tangent | material | – | 0.01 | 0.008 | 0.012 | 0.002 | provisional |

Rules enforced by `scripts/01_validate_parameters.py`:

- `low < baseline < high`; unique IDs, symbols and columns; allowed groups/status values.
- `mesh_pitch_mm` must exist and be positive; mesh aperture must satisfy `0 < low` and `high < p`.
- Every active input column is present in generated design tables; values must stay within `[low, high]`.
- For every design row, `p_fixed_mm` must equal the fixed pitch and `s_derived_mm = p − a`.

### 5.2 `data/metadata/fixed_parameters.csv` — fixed constants

Key values recorded from Anwar’s paper and agreement: pitch `p = 2.0 mm`; mesh cells `Nx = 17`, `Ny = 14`; feed length `Lf = 15.0 mm`; trunk length `Lt = 15.0 mm`; substrate `50.0 × 50.0 mm`; copper thickness `0.035 mm`; copper conductivity `5.8 × 10^7 S/m`; wave port `4.0 × 1.6 mm`; original air domain `90 × 90 × 45 mm` (status `provisional` until the convergence comparison decides between original and larger domain). Other paper details (e.g. `εr = 5.5`, `tanδ = 0.01`, star-loop `Ds = 18 mm`, `Hs = 14 mm`, `wr = 0.5 mm`) are represented as parameter baselines in `parameters.csv`.

### 5.3 `data/metadata/outputs.csv` — extraction targets

All inputs are piecewise-linear in frequency; every crossing/frequency evaluation uses linear interpolation. Windows and threshold are provisional pending Anwar’s confirmation.

| Target | Unit | Role | Method | Definition / rule |
|---|---|---|---|---|
| `f_res_low` | GHz | primary | `min_s11_freq` | Frequency of minimum S11 inside lower search window `[2.0, 3.2]` GHz |
| `S11_min_low` | dB | primary | `min_s11_value` | Minimum S11 inside lower search window `[2.0, 3.2]` GHz |
| `S11_worst_2g` | dB | primary | `max_s11_in_band` | Worst (highest) S11 over the 2.4 GHz WLAN band `[2.400, 2.4835]` GHz; exact maximum of the piecewise-linear curve including band-edge interpolation; no threshold |
| `f_res_high` | GHz | primary | `min_s11_freq` | Frequency of minimum S11 inside upper search window `[5.4, 6.2]` GHz |
| `S11_min_high` | dB | primary | `min_s11_value` | Minimum S11 inside upper search window `[5.4, 6.2]` GHz |
| `S11_worst_5g` | dB | primary | `max_s11_in_band` | Worst (highest) S11 over the 5.8 GHz WLAN band `[5.725, 5.875]` GHz; exact piecewise-linear maximum; no threshold |
| `f_5g_edge_lo` | GHz | primary | `threshold_crossing_lower` | Lower −10 dB edge of the contiguous upper passband containing `f_res_high`; linear interpolation of the crossing; blank + QA flag if not crossed inside `[5.4, 6.2]` GHz |
| `f_5g_edge_hi` | GHz | primary | `threshold_crossing_upper` | Upper −10 dB edge of the contiguous upper passband containing `f_res_high`; same rules |
| `margin_5g_lo_MHz` | MHz | primary | `margin_below_bound` | `(5.725 − f_5g_edge_lo) × 1000`; positive means the edge lies below the WLAN lower edge |
| `margin_5g_hi_MHz` | MHz | primary | `margin_above_bound` | `(f_5g_edge_hi − 5.875) × 1000`; positive means the edge lies above the WLAN upper edge |
| `gain_low` | dBi | secondary | `interp_at_freq` | Realized gain interpolated at 2.4 GHz |
| `gain_high` | dBi | secondary | `interp_at_freq` | Realized gain interpolated at 5.8 GHz |
| `eff_low` | % | secondary | `interp_at_freq` | Radiation efficiency interpolated at 2.4 GHz |
| `eff_high` | % | secondary | `interp_at_freq` | Radiation efficiency interpolated at 5.8 GHz |

Extraction behavior and QA flags:

- Resonance = sample with minimum S11 in the search window (ties resolved by lower frequency). A search window not fully covered by the exported sweep adds `search_window_partially_outside_export`.
- A WLAN band not fully covered by the export gives a blank value and flag `band_partially_outside_export`.
- Threshold edges follow the contiguous passband containing the high-band resonance. If S11 at resonance is above the threshold, edges/margins are blank with `resonance_S11_above_threshold` / `source_target_unavailable`. If no crossing exists inside the search window, the value is blank and flagged (`lower_crossing_not_found_in_search_window` or `upper_crossing_not_found_in_search_window`).
- Gain/efficiency evaluation frequencies outside the export range give blank values with `evaluation_frequency_outside_export`.
- `targets.csv` has one column per target plus `qa_flags` (format `target=flag1|flag2; ...`). Blank cells mean missing/unreliable extraction and must be handled explicitly later, never silently dropped.

### 5.4 `data/metadata/simulations.csv` — run manifest

Header: `design_id, stage, simulator, simulator_version, solver, mesh_cells, air_domain_mm, runtime_min, convergence_ok, run_date, operator, raw_file, notes`.

- One row per simulated design is required before Gate 1 sign-off; Anwar fills simulator/solver/mesh/air-domain/runtime/convergence data (Hassan can transcribe if Anwar provides the values).
- `convergence_ok` accepts `yes`, `no`, `unknown`, or blank; baseline QA warns unless it is `yes`.
- No rows exist yet.

### 5.5 Raw export contract (for Anwar)

- Place one CSV per design at `data/raw/<design_id>.csv`, where `<design_id>` exactly matches the request table (for example `BASE-000-NOMINAL.csv`).
- Required columns: `freq_GHz`, `S11_dB`, `realized_gain_dBi`, `radiation_efficiency_pct` (radiation efficiency in percent, 0–100; realized gain in dBi).
- Optional columns: `S11_real`, `S11_imag`; retained only if both are numeric and complete in every row.
- UTF-8, comma-separated, decimal point; at least 2 frequency points; positive, unique frequencies; rows are sorted by the parser if needed. Keep the same sweep for all runs and cover the extraction windows (at minimum the WLAN bands plus the provisional search windows `[2.0, 3.2]` and `[5.4, 6.2]` GHz).
- The parser rejects missing columns, blank/non-numeric/non-finite values, duplicate frequencies and single-row files. It flags unsorted input, efficiency outside 0–100 %, S11 above 0 dB, and incomplete optional complex columns.
- Raw files are never modified; cleaned copies go to `data/processed/clean/` and `export_index.csv` summarizes every cleaned export.

### 5.6 `data/metadata/baseline_reference_paper.csv` — paper comparison

Reference values from Anwar’s dual-band paper (simulated results) with **provisional screening tolerances** (not final acceptance criteria):

| Metric | Paper value | Provisional tolerance | Computation |
|---|---:|---:|---|
| `s11_at_2g4_dB` | −15.74 dB | ±1.0 dB | interpolate S11 at 2.4 GHz |
| `s11_at_5g8_dB` | −36.44 dB | ±3.0 dB | interpolate S11 at 5.8 GHz |
| `band_low_edge_lo_GHz` | 2.24 GHz | ±0.03 GHz | −10 dB lower crossing in `[2.0, 3.2]` around `f_res_low` |
| `band_low_edge_hi_GHz` | 2.96 GHz | ±0.03 GHz | −10 dB upper crossing in `[2.0, 3.2]` around `f_res_low` |
| `band_high_edge_lo_GHz` | 5.69 GHz | ±0.03 GHz | target `f_5g_edge_lo` |
| `band_high_edge_hi_GHz` | 5.93 GHz | ±0.03 GHz | target `f_5g_edge_hi` |
| `eff_2g4_pct` | 94.2 % | ±2.0 % | target `eff_low` |
| `eff_5g8_pct` | 75.8 % | ±2.0 % | target `eff_high` |
| `gain_2g4_dBi` | 2.00 dBi | ±0.3 dBi | target `gain_low` |
| `gain_5g8_dBi` | 3.39 dBi | ±0.3 dBi | target `gain_high` |

Baseline QA reports each comparison as `OK (provisional tolerance)`, `REVIEW` or `NO_DATA`. These tolerances are for gross-error screening only; final Gate 1 acceptance thresholds are to be agreed with Anwar after seeing his convergence run.

---

## 6. Script-by-script reference and quick start

Run from the repository root with Python 3.12. The core pipeline uses only the standard library; `requirements.txt` lists optional modeling packages for the later phase (not installed yet).

| Step | Command | Purpose / output |
|---|---|---|
| 01 | `python scripts/01_validate_parameters.py` | Validate all metadata CSVs, mesh constraint, target definitions; prints summary, warnings, errors. |
| 02 | `python scripts/02_generate_oat.py` | Generate `design/oat_requests.csv` (19 rows) from `parameters.csv` and `fixed_parameters.csv`. Rerun after tolerance edits. |
| 03 | `python scripts/03_parse_exports.py` | Validate raw CSVs in `data/raw/`, cross-check design IDs against `design/oat_requests.csv` / `lhs_requests.csv`, write `data/processed/clean/<design_id>.csv` and `export_index.csv`. |
| 04 | `python scripts/04_qa_baseline.py --design-id BASE-000-NOMINAL` | Compare baseline export with paper metrics; writes `data/processed/baseline_qa.csv` and `baseline_qa_summary.txt`; includes simulation manifest fields and warnings. |
| 05 | `python scripts/05_extract_targets.py` | Extract all 14 targets for every cleaned response; writes `data/processed/targets.csv`. |
| 06 | `python scripts/06_analyze_oat.py` | OAT screening on `targets.csv`; writes `data/processed/oat_screening.csv` and `oat_screening_summary.csv`; prints factor ranking. |
| 07 | `python scripts/07_generate_lhs.py --factors Ds Hs a h_sub eps_r tan_delta --n 200 --seed 42` | **Locked until ranges are confirmed and OAT screening is done.** Generates `design/lhs_requests.csv` + `.manifest.json`. Refuses unconfirmed parameters unless `--allow-provisional` (dry run only). Example factor list is illustrative. |
| Tests | `python -m unittest discover -s tests -v` | Runs all 41 automated tests (synthetic curves and fixtures only). |

`scripts/00` does not exist; modules `common.py`, `metadata.py`, `designs.py`, `responses.py`, `targets.py`, `screening.py`, `lhs.py`, `baseline_qa.py` contain the reusable logic.

### 6.1 OAT screening method

- For each active factor and each target: `delta = target(high) − target(low)`; `abs_delta = |delta|`.
- Within a target: `normalized_strength = abs_delta / max_factor(|delta|)` (0 to 1); `rank_in_target` ranks factors by `abs_delta` (ties share a rank). Targets with zero swing across all factors are noted `no_variation_in_target_across_OAT`.
- Factor summary ranks by mean normalized strength over **primary** targets, then max primary strength, then mean over all targets. It also reports `n_primary_rank1` (number of primary targets where the factor has the largest swing) and the number of scored primary targets.
- Missing target values yield blank normalized strength/rank with a note and do not crash the analysis.

### 6.2 LHS generator (post-Gate-1)

- Seeded Latin hypercube (`random.Random(seed)`) with one sample per 1/n stratum per selected factor; rounding is done on a decimal grid while keeping each rounded value strictly inside its stratum, so the Latin hypercube property survives CSV rounding.
- Selected factors are sampled within `[low, high]` from `parameters.csv`; non-selected active inputs stay at baseline; `s = p − a` is derived for every row.
- The manifest (`design/lhs_requests.manifest.json`) records `n`, `seed`, factor ranges/status, fixed inputs, mesh constraint, Python version, UTC generation time, dry-run/confirmation status, and validation warnings.
- Guard: if any selected factor has `status != confirmed`, the script exits with an error unless `--allow-provisional` is supplied (manifest then marked `dry_run_provisional_factors`). The default is `n = 200`, `seed = 42`; final dataset size (150–250) depends on Anwar’s runtime measurements.

---

## 7. Gate 1 workflow (next phase)

Gate 1 is mandatory before generating the larger dataset.

1. **Anwar:** provide HFSS/CST project or CAD, full star-loop coordinates, simulator version, solver/mesh settings, and convergence evidence.
2. **Anwar:** run the original `90 × 90 × 45 mm` air domain versus a larger domain; choose one configuration from convergence and keep it fixed for all runs. Update `fixed_parameters.csv` air-domain rows and status after agreement.
3. **Anwar:** export nominal baseline response (`BASE-000-NOMINAL.csv`), fill the `BASE-000-NOMINAL` row in `simulations.csv`, and send runtime estimates for nominal plus two extreme designs (S11 + realized gain + radiation efficiency).
4. **Hassan:** run steps 01–04 on the baseline; compare `S11(2.4)`, `S11(5.8)`, both −10 dB bands, efficiency and gain against Anwar’s paper values; record flags and convergence notes. Agree final acceptance thresholds with Anwar.
5. **Anwar & Hassan:** finalize tolerance ranges (edit `parameters.csv`, set `status=confirmed`) and any target-definition changes (edit `outputs.csv`), then rerun steps 01 and 02. Regenerate and revalidate the OAT table before sending it.
6. **Anwar:** simulate the 19 OAT designs (or the revised count after any metadata change) using the confirmed geometry/material setup; deliver `data/raw/<design_id>.csv` for every run and complete `simulations.csv`.
7. **Hassan:** run steps 03, 05, 06; report factor ranking and per-target swings to Anwar.
8. **Joint decision:** select 6–8 factors for the LHS dataset, choose final sample size from measured runtime, confirm ranges, then generate LHS with step 07 and send the request table.

Gate 1 sign-off criteria (to be finalized with Anwar): baseline reproduced within agreed tolerances, convergence documented for mesh and air domain, runtime measured, tolerance ranges confirmed, OAT complete and valid. Only then proceed to the 150–250-run dataset, ML models (Ridge, Random Forest/Extra Trees, XGBoost, Gaussian process/ensemble), conformal/calibrated intervals, ID/grouped/substrate-shift/geometry-shift evaluation, reliability maps, and selective-simulation rule. No DNN is planned initially at this sample size.

---

## 8. Results so far

- **No EM simulations have been run or received**; no real dataset exists yet.
- **No ML training, calibration or reliability analysis has been performed**; those stages are intentionally not implemented before Gate 1.
- **Software verification:** 41/41 unit and CLI tests pass (`python -m unittest discover -s tests -v`, ~1.2 s, Python 3.12.10).
- **Generated and validated:** metadata tables, 19-run OAT request table (`design/oat_requests.csv`).
- **Baseline QA:** not yet run on real data (no raw exports yet). The QA script, reference table and report formats are ready; baseline paper values and provisional tolerances are listed in Section 5.6.
- **Authoring:** README (English) and Arabic translation completed; handover checklist completed.

---

## 9. Open items (waiting on Anwar / joint confirmation)

| Item | Owner | Status |
|---|---|---|
| HFSS/CST baseline project or CAD, star-loop coordinates, simulator version/edition | Anwar | pending |
| Solver, mesh settings, convergence evidence | Anwar | pending |
| Air-domain convergence test (original 90 × 90 × 45 mm vs. larger) and final choice | Anwar → joint | pending |
| Nominal baseline exports (S11, realized gain, efficiency; complex S11 if possible) and consistent sweep | Anwar | pending |
| Runtime test on nominal + two representative extreme designs | Anwar | pending |
| Updated realistic tolerance ranges for the 9 candidate inputs and any extra/rejected factors; confirm fixed lengths | Anwar → joint | pending (current ranges provisional) |
| Confirm search windows and target definitions in `outputs.csv` | Joint | pending |
| Explicit written confirmation of author line and contributions | Hassan & Anwar | pending (roles agreed; order wording still to be confirmed in one line) |
| Anwar invited as GitHub collaborator | Hassan | pending (needs Anwar’s GitHub username or email; must be done from GitHub Settings if no token) |
| Gate 1 sign-off | Joint | not started |

---

## 10. Authorship and contribution record (proposed, to be confirmed explicitly)

- **Hassan** — first author (proposed): software pipeline, data schema, sampling design, ML/UQ and conformal calibration, reliability audit, evaluation splits, figures, repository, software-side manuscript text.
- **Anwar Ennasim** — co-author (proposed): antenna concept and design, HFSS/CST modeling and scripts, CAD and parameterization, tolerance ranges, simulation campaign, convergence studies, EM interpretation and antenna-side manuscript text.
- Both authors jointly own the research question, methodology, discussion, interpretation, and final writing.

---

## 11. Reproducibility and environment notes

- Local path: `C:\Users\hassa\Documents\Default Project\antenna-surrogate-uq`.
- Python: `C:\Users\hassa\AppData\Local\Programs\Python\Python312\python.exe` (`Python 3.12.10`, pip 25.0.1).
- Git: `C:\Program Files\Git\cmd\git.exe` (`git version 2.56.1.windows.2`), not on PATH of the agent shell; use the full path if necessary.
- Git remote: `origin = git@github.com:casacoastje-lab/antenna-surrogate-uq.git`; default branch `main`; local commit identity configured as `hassan <hassanoubihi@stu.cwnu.cn>`.
- SSH config: `~/.ssh/config` maps `github.com` → `ssh.github.com:443` with identity `~/.ssh/id_ed25519` because direct HTTPS to github.com fails on this network.
- Core scripts do not require third-party packages; `pip install -r requirements.txt` is only for the planned modelling phase.
- Anwar can clone with `git clone https://github.com/casacoastje-lab/antenna-surrogate-uq.git` after accepting the private-repo invitation (or over SSH if he adds a key). Do not commit unpublished IEEE PDFs, HFSS/CST project binaries, or credentials.

---

## 12. Changelog

- **2026-12-18** — Installed Python 3.12.10 and set up SSH access to GitHub; created and pushed initial scaffold; added metadata CSVs, seven pipeline scripts, helper modules, 41 passing tests, generated provisional OAT request table, handover checklist, README and Arabic `arreadme.md`.
