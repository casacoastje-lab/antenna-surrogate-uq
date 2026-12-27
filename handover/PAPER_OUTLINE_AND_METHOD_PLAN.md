# Paper outline and method plan (working draft)

**Working title:** *When Can We Trust the Surrogate? Uncertainty-Calibrated ML for Tolerance Analysis of a Glass-Substrate Meshed-Ground Monopole Antenna*

**Status:** planning draft (23 Dec 2026). Simulation-only; no real dataset yet. Gate 1 not started.

## 1. Contribution (what we claim / do not claim)

**Claim (tentative, to confirm after literature check):**
- A reliability/calibration audit of ML surrogates for antenna tolerance analysis under joint geometry, mesh, and glass-material variation.
- A selective-simulation rule: accept surrogate prediction only when calibrated uncertainty meets a tolerance requirement; otherwise run EM simulation. Report saved simulations / avoided runtime.

**Do not claim:** new antenna design, new ML architecture, generic first surrogate model, or sim-to-measurement calibration.

## 2. Data and scope (agreed)

- Base antenna: Anwar’s dual-band 2.4/5.8 GHz glass-substrate meshed-ground monopole (17×14 cells, pitch `p=2.0 mm` fixed, aperture `a` varies, `s=p-a`).
- Inputs (provisional, 9): `Ds, Hs, wr, Wf, Wt, a, h_sub, eps_r, tan_delta`.
- Outputs (14): resonance/min-S11/worst in-band S11 for 2.4/5.8 GHz windows, 5.8 GHz −10 dB edges/margins, realized gain and radiation efficiency at 2.4/5.8 GHz.
- Labels: HFSS/CST simulation exports only. Same sweep for all runs.

## 3. Study phases

| Phase | Goal | Owner | Exit criteria |
|---|---|---|---|
| Gate 1 (baseline + OAT) | Reproduce baseline, confirm settings/ranges, screen factors | Anwar (EM) + Hassan (QA) | Baseline within agreed tolerances; convergence documented; runtime measured; ranges confirmed; 19 OAT runs extracted/screened |
| Design (LHS) | Build training/evaluation dataset | Hassan generates table; Anwar simulates | 6–8 factors selected; 150–250 runs (runtime-based); manifest complete |
| Modeling | Train surrogate + uncertainty | Hassan | Models compared on fixed splits; calibrated intervals produced |
| Audit | Test trustworthiness | Hassan | ID/grouped/substrate-shift/geometry-shift evaluation; reliability maps; selective-simulation savings |

## 4. Modeling plan (after Gate 1)

- Baselines: Ridge / linear, Random Forest or Extra Trees, XGBoost, Gaussian Process or ensemble (size permitting).
- No DNN initially (sample size 150–250).
- Uncertainty: native (GP/ensemble) + conformal calibration where appropriate.
- Primary evaluation: calibration/reliability (coverage, interval width, error vs. uncertainty), not only RMSE/MAE/R2.

## 5. Evaluation protocol (to pre-register before training)

- Splits: random ID; grouped by factor regions; OOD substrate shift (`eps_r`/`tan_delta`/`h_sub` held-out region); OOD geometry shift (selected geometry factor held-out region).
- Metrics: MAE/RMSE/R2 per target; empirical coverage vs nominal; sharpness (interval width); selective-simulation curve (accepted fraction vs. error / saved EM runs).
- Rule: accept surrogate when calibrated interval satisfies tolerance; otherwise simulate. Report threshold sensitivity.

## 6. Paper structure (conference draft)

1. **Introduction** — transparent/glass meshed antenna tolerance problem; why surrogate trust matters; contribution + scope limits.
2. **Related work** — antenna surrogate modeling, UQ/calibration/conformal prediction, tolerance/yield analysis (narrow, only what supports the gap).
3. **Antenna case and parameterization** — base design, fixed mesh rule (`p` fixed, `s=p-a`), inputs/ranges, outputs/definitions, simulation setup.
4. **Dataset and QA** — Gate 1 baseline reproduction, OAT screening, LHS design, manifest/export contract.
5. **Surrogate + uncertainty calibration** — models, calibration method, selective-simulation rule.
6. **Results** — prediction accuracy; calibration/reliability; OOD shifts; selective-simulation savings/runtime.
7. **Discussion/limits** — simulation-only, single antenna family (extension = quad-band Fibonacci tree), provisional-to-confirmed range sensitivity.
8. **Conclusion** — when surrogate is trustworthy / when EM is required.

## 7. Figures/tables to prepare

- Fig. 1: antenna/mesh parameterization (Anwar).
- Fig. 2: workflow (design -> EM export -> QA/extract -> surrogate -> calibrated audit -> selective simulation).
- Table 1: input factors/ranges/status.
- Table 2: output definitions/windows.
- Fig. 3: baseline reproduction (simulated vs paper reference).
- Fig. 4: OAT factor ranking.
- Fig. 5: reliability/calibration plots (coverage, sharpness).
- Fig. 6: OOD reliability maps / shift results.
- Fig. 7: selective-simulation savings curve.

## 8. Immediate next actions (no EM data required)

- [ ] Hassan: confirm target venue + deadline.
- [ ] Hassan/Anwar: confirm author line in writing.
- [ ] Anwar: deliver Gate 1 package (see `handover/GATE1_STATUS_AND_ACTIONS.md`).
- [ ] Hassan: draft Related Work search plan and gap wording (careful, no overclaim).
- [ ] Hassan: prepare baseline-QA and OAT-report templates (scripts already ready).
- [ ] Joint: lock tolerance ranges and output windows before LHS.
