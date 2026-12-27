# Paper outline and method plan (working draft)

**Working title:** *When Can We Trust the Surrogate? Uncertainty-Calibrated ML for Tolerance Analysis of a Dual-Band Glass-Substrate Antenna (WWAA_gain3 / tota.aedt)*

**Status:** planning draft (27 Dec 2026). Simulation-only; baseline export received; Gate 1 in progress.

## 1. Contribution (what we claim / do not claim)

**Claim (tentative, to confirm after literature check):**
- A reliability/calibration audit of ML surrogates for antenna tolerance analysis under joint geometry, mesh, and glass-material variation.
- A selective-simulation rule: accept surrogate prediction only when calibrated uncertainty meets a tolerance requirement; otherwise run EM simulation. Report saved simulations / avoided runtime.

**Do not claim:** new antenna design, new ML architecture, generic first surrogate model, or sim-to-measurement calibration.

## 2. Data and scope (agreed)

**Base antenna:** WWAA_gain3 dual-band 2.4/5.8 GHz antenna from `tota.aedt` (HFSS project in `C:\Users\Administrator\Desktop\WWAA\`).

**Inputs (provisional, 9):**
| Symbol | Parameter | Baseline | Unit | Group | Note |
|--------|-----------|----------|------|-------|------|
| Wf | Feed line width | 2.4 | mm | geometry | Replaces nothing new; confirmed from CP58 script |
| Wt | Trunk width | 3.0 | mm | geometry | Confirmed from CP58 script |
| a | Meshed-ground aperture | 1.90 | mm | mesh | Replaces nothing new; ~1.97×1.80mm hole size; p=2.0mm fixed, s=p-a |
| h_sub | Glass substrate thickness | 1.6 | mm | geometry | Confirmed from CP58 script |
| eps_r | Relative permittivity | 6.0 | – | material | glass_sodalime er=6 |
| tan_delta | Loss tangent | 0.01 | – | material | Confirmed from CP58 script |
| Ls | Substrate/radiator length | 45.0 | mm | geometry | Replaces star-loop span Ds |
| Ws | Substrate/ground width | 34.0 | mm | geometry | Replaces star-loop height Hs |
| t_metal | Copper thickness | 0.035 | mm | geometry | Replaces trace width wr; T_METAL=0.035mm |

**Outputs (14):** resonance/min-S11/worst in-band S11 for 2.4/5.8 GHz windows, 5.8 GHz −10 dB edges/margins, realized gain and radiation efficiency at 2.4/5.8 GHz.

**Labels:** HFSS simulation exports only. Same sweep for all runs.

## 3. Baseline QA status

Baseline `BASE-000-NOMINAL.csv` exported and processed. QA vs Anwar 2026 dual-band paper:
- **2 OK (provisional):** eff_2g4_pct (92.34 vs 94.2), gain_5g8_dBi (3.60 vs 3.39)
- **5 REVIEW:** s11_at_2g4_dB (-19.61 vs -15.74), s11_at_5g8_dB (-27.47 vs -36.44), band_high_edge_lo_GHz (5.608 vs 5.69), eff_5g8_pct (87.11 vs 75.8), gain_2g4_dBi (2.32 vs 2.00)
- **3 NO_DATA:** band_low_edge_lo/hi_GHz, band_high_edge_hi_GHz (sweep doesn't cover full search windows)

**Next:** Anwar to re-export with full 2–7 GHz sweep covering [2.0, 3.2] and [5.4, 6.2] GHz.

## 4. Study phases

| Phase | Goal | Owner | Exit criteria |
|-------|------|-------|---------------|
| Gate 1 (baseline + OAT) | Reproduce baseline, confirm settings/ranges, screen factors | Anwar (EM) + Hassan (QA) | Baseline within agreed tolerances; convergence documented; runtime measured; ranges confirmed; 19 OAT runs extracted/screened |
| Design (LHS) | Build training/evaluation dataset | Hassan generates table; Anwar simulates | 6–8 factors selected; 150–250 runs (runtime-based); manifest complete |
| Modeling | Train surrogate + uncertainty | Hassan | Models compared on fixed splits; calibrated intervals produced |
| Audit | Test trustworthiness | Hassan | ID/grouped/substrate-shift/geometry-shift evaluation; reliability maps; selective-simulation savings |

## 5. Modeling plan (after Gate 1)

- Baselines: Ridge / linear, Random Forest or Extra Trees, XGBoost, Gaussian Process or ensemble (size permitting).
- No DNN initially (sample size 150–250).
- Uncertainty: native (GP/ensemble) + conformal calibration where appropriate.
- Primary evaluation: calibration/reliability (coverage, interval width, error vs. uncertainty), not only RMSE/MAE/R2.

## 6. Evaluation protocol (to pre-register before training)

- Splits: random ID; grouped by factor regions; OOD substrate shift (`eps_r`/`tan_delta`/`h_sub` held-out region); OOD geometry shift (selected geometry factor held-out region).
- Metrics: MAE/RMSE/R2 per target; empirical coverage vs nominal; sharpness (interval width); selective-simulation curve (accepted fraction vs. error / saved EM runs).
- Rule: accept surrogate when calibrated interval satisfies tolerance; otherwise simulate. Report threshold sensitivity.

## 7. Paper structure (conference draft)

1. **Introduction** — dual-band glass-substrate antenna tolerance problem; why surrogate trust matters; contribution + scope limits.
2. **Related work** — antenna surrogate modeling, UQ/calibration/conformal prediction, tolerance/yield analysis (narrow, only what supports the gap).
3. **Antenna case and parameterization** — base design (tota.aedt / WWAA_gain3), fixed mesh rule (`p` fixed, `s=p-a`), inputs/ranges, outputs/definitions, simulation setup.
4. **Dataset and QA** — Gate 1 baseline reproduction, OAT screening, LHS design, manifest/export contract.
5. **Surrogate + uncertainty calibration** — models, calibration method, selective-simulation rule.
6. **Results** — prediction accuracy; calibration/reliability; OOD shifts; selective-simulation savings/runtime.
7. **Discussion/limits** — simulation-only, single antenna family, provisional-to-confirmed range sensitivity.
8. **Conclusion** — when surrogate is trustworthy / when EM is required.

## 8. Figures/tables to prepare

- Fig. 1: antenna/mesh parameterization (tota.aedt, Anwar).
- Fig. 2: workflow (design -> EM export -> QA/extract -> surrogate -> calibrated audit -> selective simulation).
- Table 1: input factors/ranges/status (9 parameters).
- Table 2: output definitions/windows.
- Fig. 3: baseline reproduction (simulated vs paper reference).
- Fig. 4: OAT factor ranking.
- Fig. 5: reliability/calibration plots (coverage, sharpness).
- Fig. 6: OOD reliability maps / shift results.
- Fig. 7: selective-simulation savings curve.

## 9. Immediate next actions

- [ ] Anwar: re-export BASE-000-NOMINAL.csv with full 2–7 GHz sweep; fill Solver_Settings.txt missing values; confirm air-domain convergence.
- [ ] Anwar: confirm 9 parameter ranges in `parameters.csv` (currently all provisional); set `status=confirmed`.
- [ ] Anwar: provide GitHub username/email for collaborator access.
- [ ] Hassan/Anwar: confirm author line in writing.
- [ ] Hassan: once full baseline arrives, re-run QA and agree final acceptance thresholds.
- [ ] Joint: lock tolerance ranges and output windows before LHS.
