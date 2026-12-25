# Phase 2 report: frequentist forecasting models

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

23 December 2026. Development patients only. **H1 is neither confirmed nor rejected.** Tables and figures are in [PHASE_2_RESULTS.md](PHASE_2_RESULTS.md), which is generated from `results/phase2/`. Numbers in brackets are 95% intervals.

## 1. Executive summary

- **The nested mixed model (M3) forecast best among the four planned models.** Its mean absolute error (MAE) was 1.61 dB, against 1.70 for the mean of the eye's history (M0), 1.77 for a common slope (M2) and 2.31 for a line per eye (M1).
- **The gain over M0 is small:** 0.096 dB (0.048 to 0.146). The gain over M1 is 0.706 dB (0.579 to 0.839).
- **H1 could still fail in the protected run.** If the true gain were exactly 0.10 dB over both comparators, the chance that both succeed would be 8% to 10% unadjusted and 2% to 3% at the strictest Holm step. If the gains seen here are true, it would be 53% to 74%, depending on the threshold. That second figure is optimistic.
- **M3's 95% intervals cover 95.1% overall, but only 90% when early damage is worse than −6 dB.**
- **M3's noise assumptions do not hold.** The two eyes share good and bad test days, and noise is far larger in damaged eyes. Visit timing also follows the field, which may bias the slopes.
- **An individual slope from 2 to 3 years of exams is mostly noise.** Median reliability under M3 is 18%.
- No protected outcome was opened, and nothing was published.

## 2. Phase 1 closure

Phase 1 is closed. Its one open criterion, 1.14, is now met: `renv.lock` restores on Windows into an empty library. The first attempt **failed**, because two package versions no longer had ready-made Windows files. The lock now points to three dated package snapshots. No package version changed, and 14 packages needed for mixed models were added. See the [log](evidence/r-environment-windows.txt).

One item stays deferred, as agreed: a real-data run on the MacBook.

## 3. Repository, commits and CI

The repository is **private**: [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`. Tag `sap-v1.0` has not moved.

| Commit | Content |
|---|---|
| `9580d6a` | End of Phase 1 |
| `505f93c` | Phase 2 specification, before any model was fitted |
| `249fba3` | R lock file fixed and verified on Windows |
| `d54ed71` | Models, scoring and tests, **before any fit to real outcomes** |
| `5092eaa` | Residual checks added **after** the first results; code that made the committed results |
| Later | Results, reports and registers |

CI passed at `5092eaa` on all five jobs: Python on Linux, Windows and macOS, R on Linux, and R restored from the lock file on Windows. At `d54ed71` the Windows Python job failed, because its machine has R but not the packages. The tests that need R now run in the job that restores them. The first results commit, `26a2e20`, failed one Python check because of a table's name (section 19). The table was renamed and the check was left as strict as before. CI uses synthetic data only. The status of later commits is on the [Actions page](https://github.com/srthota11-byte/ophthastat/actions).

## 4. R environment

| Check | Windows desktop | Linux |
|---|---|---|
| R 4.6.2 and Quarto 1.11.10 | Installed for the user account only | Present |
| `renv::restore()` into an empty library | **Passed**, 62 packages locked | Not run. The same `lme4`, `nlme` and `Matrix` versions are used |
| Parquet round trip, R tests, Quarto, synthetic `lme4` fit | Passed | Passed |
| Phase 2 on real data | Passed. 25 synthetic studies per scenario, not 1,000, and the three R steps were started side by side and not by the single command | Passed, twice |

## 5. Development cohorts

| Set | Patients | Eyes | Exams |
|---|---|---|---|
| Training (rate cohort) | 1,423 | 2,486 | 12,992 |
| Main forecasts, 3 or more earlier exams | 752 | 1,301 | 3,974 as history |
| 4 or more | 548 | 934 | 3,749 as history |
| 5 or more | 370 | 623 | 3,118 as history |

"Patients" are record numbers, after one of each suspected repeated pair is set aside. They are not verified unique people, and UWHVF records no diagnosis. With all suspected repeated record numbers removed, 744 patients remain and the gains are 0.098 and 0.708 dB.

## 6. Models

Time *t* is years since the eye's first exam, and *y* is MTD in dB.

| Model | Specification | Forecast |
|---|---|---|
| M0 | Mean of the eye's permitted exams | That mean |
| M1 | Least-squares line through the eye's permitted exams | Extended to the target date |
| M2 | `y ~ t + (1 \| eye)` | Conditional on that eye's exams |
| M3 | `y ~ t + (1 + t \| patient) + (1 + t \| eye)`, REML | Conditional on the permitted exams |
| M7 (exploratory) | M3 with an added population term in *t*² | As M3 |

**How new patients are forecast.** Population parameters are learned from training patients only, then frozen. The new patient's permitted earlier exams update that patient's own effects. The target value never enters. Forecasts with those effects set to zero are reported separately, as "population only". Formulas are in the [specification](PHASE_2_SPECIFICATION.md), section 2.

## 7. Synthetic validation

There were 8 scenarios with 1,000 studies each. **No fit failed.**

- Base scenario: slope bias −0.0018 dB/year (Monte Carlo error 0.0009), and interval coverage 93.9%. Both are inside the criterion. The bias is 1.9 Monte Carlo errors, just under the limit of 2.
- Every scenario met both limits, including the two where the model is wrong on purpose.
- Forecast intervals for new patients covered 94.6% to 95.0%, and 93.5% when noise grew with damage.
- **Weak point:** when true variances are small, 86% of fits had to be simplified, and intervals for one eye's *true slope* covered only 68%.

## 8. Independent implementations

`lme4`, `nlme` and a separate REML likelihood in Python agree. The mean slope differs by less than 0.0000001 dB/year on development data, against a target of 0.01. A second Python calculation repeated every M2 and M3 forecast to within 10⁻¹³ dB.

## 9 and 10. Cross-validation, with patient-clustered intervals

*Internal development results.* There are 10 folds of patients. Every model is scored on the same 1,301 eyes, and patients have equal weight.

| Model | MAE (dB) | RMSE | Bias | CRPS | 80% coverage | 95% coverage |
|---|---|---|---|---|---|---|
| M0 | 1.70 (1.58 to 1.83) | 2.61 | +0.49 | 1.30 | 82% | 90.8% |
| M1 | 2.31 (2.15 to 2.49) | 3.52 | +0.21 | 1.77 | 83% | 92.9% |
| M2 | 1.77 (1.65 to 1.89) | 2.57 | −0.04 | 1.32 | 86% | 94.5% |
| **M3** | **1.61 (1.50 to 1.72)** | **2.43** | +0.08 | **1.24** | 87% | 95.1% |
| M7 | 1.61 (1.50 to 1.73) | 2.44 | +0.10 | 1.24 | 87% | 94.9% |
| M3, population only | 4.77 | | | | | |

- Bias is predicted minus observed. M0 is too optimistic, because it ignores decline.
- Across five fold assignments, the gain over M0 ran from 0.095 to 0.097 dB.
- **M7 is no better than M3.**
- **Adding the other eye's exams did not help.** The gain is −0.019 dB (−0.039 to 0.000).
- M3's calibration slope is 0.999 (0.968 to 1.029).
- Intervals come from 10,000 resamples of patients, with models held fixed.

### H1 power

| Quantity | Estimate |
|---|---|
| SD of patient differences, M0 minus M3 | 0.69 dB (0.57 to 0.82) |
| SD of patient differences, M1 minus M3 | 1.83 dB (1.59 to 2.08) |
| Correlation | −0.27 (−0.37 to −0.17) |

Power with 323 protected patients and a **true gain of 0.10 dB over each comparator**. The first figure assumes normal differences. The second resamples patients.

| Threshold | M3 beats M0 | M3 beats M1 | **Both (H1)** |
|---|---|---|---|
| 0.05, unadjusted | 74% / 77% | 16% / 14% | **9.8% / 8.1%** |
| 0.025, second Holm step | 64% / 67% | 10% / 8% | **4.6% / 3.4%** |
| 0.0167, strictest Holm step | 58% / 61% | 8% / 5% | **3.0% / 1.9%** |

The gain over M1 looks much larger than 0.10 dB, so M0 is the comparison likely to decide H1. This assumes that protected patients resemble development patients. The partition, significance level and threshold are unchanged.

## 11. History length and forecast horizon

| Horizon | Patients | M0 MAE | M1 MAE | M3 MAE | M3 95% coverage |
|---|---|---|---|---|---|
| 1 to 1.5 years | 431 | 1.50 | 2.01 | 1.46 | 96% |
| 1.5 to 2 years | 191 | 1.88 | 2.65 | 1.76 | 93% |
| 2 to 3 years | 156 | 2.11 | 2.86 | 1.90 | 94% |

**History length (secondary).** Changing the minimum number of exams also changes the patients, the landmark and the horizon. M3's MAE of 1.61, 1.48 and 1.50 dB for 3, 4 and 5 exams is therefore not a fair test. With patient, landmark, target and horizon all fixed (370 patients), using the last 5 exams and not only the last 3 changed the error as follows:

- M1 improved by 0.78 dB (0.44 to 1.27).
- **M3 did not improve:** −0.024 dB (−0.053 to 0.005).

## 12. Population parameters

M3 on 1,423 development patients, with intervals from 500 patient resamples:

| Parameter | Estimate |
|---|---|
| Mean level at the first exam | −6.94 dB (−7.20 to −6.70) |
| Mean slope | −0.140 dB/year (−0.174 to −0.101) |
| Slope SD between patients | 0.433 dB/year (0.364 to 0.513) |
| Slope SD between eyes of one patient | 0.183 dB/year (0.121 to 0.245) |
| Level SD between patients; between eyes | 4.02 dB; 3.63 dB |
| Residual SD | 1.82 dB (1.74 to 1.92) |

These describe a clinic population under unrecorded care. They are **not** untreated natural history and **not** treatment effects.

## 13. Diagnostics and convergence

**Convergence.** All 130 cross-validation fits, 3 full fits and 500 bootstrap refits converged. None was singular or simplified, and none gave a warning. In synthetic data, simplification was needed in 2% to 86% of studies, depending on the scenario. Every case is counted in `results/phase2/`.

**Diagnostics.** Residual SD rises from 0.85 dB in the mildest group to 2.34 dB between −24 and −18 dB. It falls to 1.36 dB below −24 dB, near the floor of the scale. Residuals have heavy tails (excess kurtosis 10.8). Residuals of the two eyes on one day correlate at 0.36, where M3 expects −0.06.

That shared visit effect is a likely reason why the other eye did not help. The check was added after the results were seen, so it is a lead for later models and not a finding.

**Visit timing.** A field 5 dB worse than the previous one went with a wait about 14% shorter. A level 5 dB worse went with one about 6% shorter. There was no clear link with having any later exam. These are associations, and the reason for them is unknown. Under the rule set beforehand, timing is treated as possibly informative and M3's slopes as possibly biased by it.

## 14. Progression-rate reliability

| Follow-up | Eyes | SD of observed slopes | SD of model slopes | Median reliability under M3 |
|---|---|---|---|---|
| 1 to 2 years | 359 | 2.48 | 0.29 | 8% |
| 2 to 3 years | 416 | 1.34 | 0.32 | 18% |
| 3 to 5 years | 737 | 0.83 | 0.37 | 39% |
| 5 to 8 years | 405 | 0.57 | 0.37 | 60% |
| Over 8 years | 569 | 0.39 | 0.32 | 90% |

- Slopes from odd and even exams of one eye had a rank correlation of 0.49 (0.42 to 0.55) in eyes with 6 or more exams.
- **Shrinkage hides fast decline.** In synthetic data, the fastest 5% of eyes truly lost 0.92 dB/year on average. M3 estimated 0.56.
- True slopes are known only in synthetic data. No person's true rate has been recovered.

## 15. Leakage tests

All pass. The tests plant each fault and require a refusal or an unchanged forecast:

- changing the target value or any later exam changes no forecast;
- training and predicted patients never overlap, and both eyes share a fold;
- the R code never receives target values and refuses inputs that contain them;
- the other eye's exams after the landmark are refused;
- protected patients are refused by both languages.

## 16. Protected test set

**Sealed.** The gate is closed, no access log exists, and the split hash `7cee8496f378…` is unchanged.

## 17. Export for trial simulation

[`trial_simulation_parameters.json`](../results/phase2/trial_simulation_parameters.json) holds fixed effects, covariances, residual SD, visit spacing, intervals and warnings about use. It holds aggregates only. **No simulator was built.**

## 18. Tests

| Environment | Suite | Passed | Failed | Skipped |
|---|---|---|---|---|
| Linux, R 4.6.2, Python 3.13, real data | pytest | 135 | 0 | 0 |
| Linux, same | testthat checks | 46 | 0 | 0 |
| Windows 11 desktop, real data | pytest | 135 | 0 | 0 |
| Windows 11 desktop, real data | testthat checks | 46 | 0 | 0 |
| CI, five jobs, synthetic data only | pytest and testthat | All passed at `5092eaa` | 0 | Tests that need real data or R packages are left out where those are missing |

During development several tests failed because of mistakes in the tests, which were corrected. Python 3.11 and 3.12 were not tested.

## 19. Runtime and resources

| Run | Time | Notes |
|---|---|---|
| Linux, 4 cores, full command | 28 minutes | 23 synthetic checks, 1 cross-validation, 3.5 full fit and bootstrap |
| Windows desktop, 25 synthetic studies per scenario | 9 minutes | R steps side by side |

Memory in use on the Linux machine peaked at 2.0 GB, of which 0.6 GB was in use at the quietest moment. No GPU or paid service was used.

**Reproducibility.** A second full run on Linux matched every table and figure exactly. Afterwards, overlapping axis labels in one figure (`residual_diagnostics.png`) were fixed and it was redrawn from the same data. One table was renamed `slope_half_agreement.csv`, because the check that keeps the patient split list out of Git refuses any table with "split" in its name. On Windows, the main tables match to at least five significant figures: forecast error, H1 spread, M3 parameters, residual links and visit timing.

## 20. Deviations from the analysis plan

**None.** SAP 1.0 is unchanged. Two kinds of choices are recorded in the [specification](PHASE_2_SPECIFICATION.md):

- **Details the plan leaves open** (sections 1 to 9), such as 10 folds and a common scoring interval for M0 and M1. They were fixed before any fit to real outcomes.
- **Descriptive additions made after seeing results** (section 10): residual links between eyes and exams, and an interval for the planned history comparison. They change no model, cohort, loss or hypothesis.

## 21. Acceptance criteria

All 12 of the owner's Phase 2 conditions and all 6 planned criteria are met. Evidence is in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md). **Unresolved:** Phase 0 criteria 0.3 and 0.9 remain partly met. The first concerns image files that this study does not use, and the second a Stan timing test that belongs to Phase 3.

## 22. Scientific limitations

1. These are development results from one clinic, without diagnosis, treatment, pressure or test strategy.
2. Forecasts are scored only for people who returned 1 to 3 years later.
3. M3's assumptions of equal, normal and independent noise are contradicted. Its standard errors and reliability figures depend on them.
4. Visit timing may bias the slopes.
5. Bootstrap intervals for forecast error leave out the variation from refitting.
6. The power estimates come from the same patients that shaped the models.
7. Regression to the mean and learning cannot be separated for the first exams, because eyes were selected on their first two.
8. Suspected repeated people are inferred. The dataset's authors have not confirmed them, and others may remain.
9. No finding here is clinically validated.

## 23. Reproduce

```
uv sync
uv run ophthastat all
Rscript -e "renv::restore(prompt = FALSE)"
uv run ophthastat phase2
uv run pytest
quarto render report/phase2.qmd --output-dir ../docs
```

If `Rscript` is not on the path, set `OPHTHASTAT_RSCRIPT` to its location. `ophthastat phase2 --replicates 25` shortens the synthetic checks. Since the initial report, such a run writes to `scratch/smoke/` and leaves these results alone.

## 24. Files

**Created**

- `config/models.yaml`; `docs/PHASE_2_SPECIFICATION.md`; this report; `docs/PHASE_2_RESULTS.md` and `.html`; `docs/evidence/r-environment-windows.txt`
- `python/ophthastat/`: `forecast_inputs`, `reference_model`, `scoring`, `visit_timing`, `reliability`, `phase2`, `phase2_figures`
- `r/phase2.R`; `r/ophthastat/R/`: `population`, `forecast`, `crossval`, `simulate`, `reference`, with tests
- `tests/python/`: `test_phase2_inputs`, `test_phase2_statistics`, `test_phase2_run`
- `report/phase2.qmd`; `results/phase2/`: aggregate tables, 8 figures, parameter export, manifest

**Changed:** `renv.lock`, `.github/workflows/checks.yml`, `cli.py`, R package files, `README.md`, and in `docs/` the acceptance criteria, risk register, roadmap, architecture and leakage prevention. Phase 1 results and reports are kept as they were.

Patient-level predictions stay in `artifacts/`, outside Git.

## 25. Recommended next phase (**not authorised**)

Follow the agreed order: **Phase 6A**, the core trial simulator, and then Phase 4A. Three findings should shape them:

1. The simulator should include noise that varies with damage and a shared visit effect between eyes. Leaving them out could misstate power.
2. H1's low joint power should be stated beside its result, whatever that is. If the owner wants to reconsider H1, that needs a dated plan amendment **before** the protected set is opened.
3. M4 to M6 in Phase 3 already target the failed assumptions, so no new confirmatory test is needed.
