# Phase 5 report: can baseline data predict later progression?

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

24 December 2026. Development patients only. Nothing here is confirmatory, and nothing is clinically validated. The tables are in [PHASE_5_RESULTS.md](PHASE_5_RESULTS.md); the rules set in advance are in [PHASE_5_SPECIFICATION.md](PHASE_5_SPECIFICATION.md).

MTD is mean total deviation, the overall loss of a visual field in dB. PSD is pattern standard deviation, its unevenness. R² is the share of squared error removed, compared with predicting the average slope for everyone. Intervals are 95% intervals from 10,000 resamples of whole patients.

## 1. Executive summary

**Age and the first two fields predict later progression a little. The estimate is below what the plan calls useful.**

- **H3 regression:** out-of-sample R² 0.038 (0.004 to 0.075). The plan's practical threshold is 0.05. The interval includes values on both sides of it.
- **The signal is real within this dataset.** None of 1,000 runs with shuffled outcomes reached 0.038; the highest was 0.014.
- **It comes mostly from age.** Ten more years go with a slope 0.09 dB/year steeper (0.05 to 0.14). MTD alone has an R² of 0.004 (−0.007 to 0.014).
- **Fast progression is hard to spot.** AUROC is 0.65 (0.56 to 0.73). In the quarter of eyes with the highest predicted risk, 15% were fast, against 8% overall, and more than half of the fast eyes were missed.
- **Gradient boosting scored a little higher** (R² 0.056, 0.015 to 0.097). Its difference from H3 includes zero, so this shows no clear advantage. H3 stays the confirmatory model.
- **The outcome is noisy.** Under Phase 2's model, about a quarter of the eyes labelled fast would truly be fast.
- **The protected test of H3 has low power:** 17 to 31% if the development gain is the true one. A non-significant result would not show that baseline data are useless.
- **H3 is frozen. No protected outcome was opened.**
- **GitHub's automated checks did not run in this phase.** GitHub refuses to start them because of the account's billing or spending limit. The same tests passed on the Linux machine used here (section 22).

## 2. Commits and automated checks

| Milestone | Commit | GitHub checks |
|---|---|---|
| Phase 3 completion | `bdddcec` | All 6 passed |
| Specification, before any later slope was computed | `0c0572f` | Not started |
| Code that made the synthetic results | `970d034` | Not started |
| Synthetic results, before any real outcome | `5d1c340` | Not started |
| Code that made the final tables | `6ec4dce` | Not started |
| Development results | `1436063` | Pushed together with the next |
| **H3 frozen** | `2439229` | Not started |
| This report | the commit that adds this file | See the completion message |

"Not started" is GitHub's own message: recent account payments failed or the spending limit must be raised. No job ran a single step, so this is neither a pass nor a test failure. **Windows and macOS are untested for the Phase 5 code.**

## 3. Closure of Phase 3

- Completion commit `bdddcec87072a34f79fa4476bf9a88acdadfc85a`; all 6 checks passed.
- All Bayesian results, calibration results and the M5 and M6 failures are unchanged. No attempt was made to rescue those models.
- H1 and H2 stay frozen at `9e72e4d`. Tag `sap-v1.0` is at `3eca4b5`. The split hash is `7cee8496f378ecd34dd71f2d2de55bc34ce51d2618e112968115359b6776637a`.
- No M5 forecast is used here, and the skew of M4 is not treated as confirmed biology.

## 4. Cohort

| | Patients | Eyes |
|---|---|---|
| Development, used here | 456 | 769 |
| Protected, not opened | 205 | 337 |
| All | 661 | 1,106 |

The pipeline gives the numbers reported before, and the run stops if the development numbers differ. 313 patients have both eyes. The UWHVF records no diagnosis. "Patients" means record numbers; suspected repeated people are handled as before.

## 5. Predictors

Age at the first exam, and the mean MTD and mean PSD of the first two. The second exam is the landmark. **No value is missing, so nothing was imputed.** Each predictor carries its time of measurement, and code refuses one taken after the landmark, any other variable, and any precomputed slope. The benchmarks use the same three.

## 6. Outcome

The least-squares slope of MTD, in dB/year, over every retained exam after the landmark: at least 4 exams spanning at least 2 years. Baseline exams never enter it.

| | |
|---|---|
| Later exams | 4,857; median 5 per eye |
| Years from first to last later exam | Median 5.2 |
| Mean slope, patients equal | −0.25 dB/year |
| SD, and 5th to 95th percentile | 0.61; −1.17 to 0.58 |
| Fast eyes, below −1.0 dB/year | 60 of 769, in 53 of 456 patients |

**The tails are heavy.** Five percent of patients cause 53% of the comparator's squared error. R² therefore depends strongly on a few people, which widens every interval. The slope is an estimate, not the true rate.

## 7. Models

| Model | Role | Form |
|---|---|---|
| Training mean | Comparator | Mean of patients' average slopes, recomputed in each training fold |
| **H3** | Confirmatory form | `slope ~ age + MTD + PSD + (1 | patient)`, REML. New patients get the fixed effects and a wider interval |
| MTD only | Simple baseline | The same with one predictor |
| Ridge | Exploratory | Adds squares and products |
| Gradient boosting | The plan's one benchmark | 10 settings, chosen inside the training folds |
| Two logistic regressions | Exploratory, fast label only | Three predictors; MTD only |

H3 fitted to all development patients:

| Term | Slope change, dB/year (95% interval) |
|---|---|
| 10 years older | −0.094 (−0.135 to −0.054) |
| 5 dB better MTD | −0.018 (−0.083 to 0.048) |
| 3 dB higher PSD | −0.065 (−0.129 to 0.000) |

MTD and PSD are strongly correlated (−0.78), so their separate effects are poorly determined. In simulation, intervals for these two were too narrow when noise grew with damage, as it does here (section 9). These are associations under unrecorded care.

## 8. Validation procedure

Ten folds of whole patients, repeated with five fold assignments; the first is the main result. Every model predicts the same 769 eyes. Tuning, scaling, comparator, prevalence and cut-offs use training patients only. Held-out outcomes are blanked before any model sees the data. Every score averages over a patient's eyes, then over patients.

## 9. Synthetic validation

13,000 made-up data sets in 13 scenarios, finished before real outcomes were used. **All conditions set in advance were met.**

| Check | Result |
|---|---|
| Bias of the coefficients | At most 1.6 Monte Carlo SEs (limit 3) |
| Coverage of their 95% intervals | 94.2 to 95.7% (allowed 92.5 to 97.5%) |
| R² without any signal | −0.004 to −0.008: no false gain |
| AUROC without any signal | 0.45 to 0.47: no false discrimination |
| False positives of the plan's test, 205 new patients | 0.2 to 0.8% (limit 5%) |

What it also showed:

- **A limit of H3.** When noise grows with damage, predictions stay sound but intervals for the MTD and PSD effects cover only 77% and 87%. This does not touch the test, which uses patient-level gains. The intervals in section 7 for these two terms should be read as too narrow.
- **The test is strict and weak.** Baseline data that explain 15% of true slope variance give an R² of about 0.07, and the test on 205 new patients detects that 52% of the time. At 5% of variance it does so 19% of the time.
- **Curved effects are partly missed by H3** (R² 0.033 against a possible 0.069). Ridge recovered more of it. Boosting did not beat H3 in any scenario.

## 10. Negative controls

Whole patients swapped outcomes, so the link between the two eyes stayed intact. All folds and tuning were repeated.

| Model | Shuffles | Mean R² ± Monte Carlo SE | Mean AUROC ± SE | Real R² / AUROC |
|---|---|---|---|---|
| H3 | 1,000 | −0.0047 ± 0.0002 | 0.456 ± 0.002 | 0.038 / 0.650 |
| MTD only | 1,000 | −0.0015 ± 0.0001 | 0.434 ± 0.002 | 0.004 / 0.615 |
| Ridge | 100 | −0.0017 ± 0.0003 | 0.426 ± 0.005 | 0.041 / 0.668 |
| Gradient boosting | 100 | −0.0033 ± 0.0005 | 0.428 ± 0.004 | 0.056 / 0.713 |

**All passed: no sign of leakage or of gains created by tuning.** Values slightly below zero, and AUROC below 0.5, are a known effect of cross-validation: a fold with high outcomes leaves a training set with a low mean. The real AUROCs are probably slightly too low for the same reason. The real MTD-only R² was reached by 5% of shuffles.

## 11. Continuous performance

| Model | R² | MSE | RMSE | MAE | Bias |
|---|---|---|---|---|---|
| Training mean | 0 | 0.394 | 0.628 | 0.413 | 0.000 |
| **H3** | **0.038 (0.004 to 0.075)** | 0.379 | 0.616 | 0.397 | 0.006 |
| MTD only | 0.004 (−0.007 to 0.014) | 0.393 | 0.627 | 0.410 | 0.008 |
| Ridge | 0.041 (−0.004 to 0.087) | 0.378 | 0.615 | 0.393 | 0.000 |
| Gradient boosting | 0.056 (0.015 to 0.097) | 0.372 | 0.610 | 0.393 | 0.001 |

- **H3's gain in MSE** over the training mean is 0.015 (0.002 to 0.029). In typical error it is small: MAE falls from 0.413 to 0.397 dB/year.
- **Stable over folds:** 0.036 to 0.042 in five assignments. Boosting ranged from 0.043 to 0.061, ridge from 0.019 to 0.054.
- **H3 minus boosting:** −0.018 (−0.044 to 0.010). H3 minus MTD only: 0.035 (0.002 to 0.069).

## 12. Fast progression (secondary)

Prevalence is 8.3% (6.1 to 10.6%), patients counted equally.

| Model | AUROC | Average precision (no skill: 0.083) | Brier gain over prevalence |
|---|---|---|---|
| **H3** | 0.65 (0.56 to 0.73) | 0.18 (0.11 to 0.27) | 0.001 (−0.002 to 0.004) |
| MTD only | 0.61 (0.52 to 0.71) | 0.13 (0.09 to 0.20) | 0.000 (−0.002 to 0.001) |
| Gradient boosting | 0.71 (0.63 to 0.79) | 0.21 (0.14 to 0.33) | 0.002 (−0.002 to 0.007) |
| Logistic, three predictors | 0.66 (0.58 to 0.74) | 0.19 (0.12 to 0.30) | 0.003 (−0.001 to 0.006) |
| Logistic, MTD only | 0.67 (0.59 to 0.75) | 0.15 (0.10 to 0.22) | 0.001 (−0.002 to 0.003) |

**No model's probabilities are clearly better than quoting the prevalence to everyone.** H3's riskiest quarter: sensitivity 45% (31 to 59%), specificity 77% (73 to 81%), PPV 15% (10 to 21%), NPV 94% (92 to 96%). At a predicted risk of 20% or more, H3 flags 2% of eyes and finds almost no fast one.

**Decision curve (exploratory).** Target: an observed slope below −1.0 dB/year. Action: flag the eye for closer follow-up or trial screening. Against flagging everyone or no one, H3 shows no clear net benefit at any threshold from 2 to 30%, and it is slightly worse at 20%. The logistic regressions show a small one between 7 and 10%. With 29 thresholds and several models, that may be chance. No agreed clinical threshold or cost is known to us, so this supports no recommendation.

## 13. Calibration

- **Slopes:** good on average. Calibration slope 0.91 (0.52 to 1.31), intercept −0.03 (−0.13 to 0.07).
- **Risk of a fast slope:** H3 overstates it, with an intercept of −0.33 (−0.65 to −0.06). It assumes a normal curve, while real slopes have a narrow centre and long tails. Logistic regression has no such offset (0.01).
- **Prediction intervals:** the 95% interval holds 94% of eyes. The 50% interval holds 68%, for the same reason. The 95% interval is 2.4 dB/year wide, far too wide to guide one patient.

## 14. Uncertainty

Whole patients are resampled, so both eyes stay together. Predictions are held fixed, and folds share training data, so intervals are approximate. No p-value is reported for development data.

## 15. Reliability of the outcome

- **By follow-up** (Phase 2's model, noise 1.82 dB): reliability is 22% at 2 to 3 years, 36% at 3 to 5, 59% at 5 to 8 and 89% beyond. With 4 later exams it is 28%, with 7 or more 89%. The last figures are probably too high: slopes of eyes followed for 8 years or more spread less than the model assumes.
- **Labels:** 23% of observed fast eyes would truly be fast at that noise, 45% at 0.94 dB. A repeat of the same schedule would label 35% and 49% of them fast again.
- **From the data alone,** in 209 eyes with 8 or more later exams: slopes from odd and even exams correlate at 0.45 (0.16 to 0.78). **Regression to the mean:** the fastest quarter by odd exams averaged −0.95 dB/year, and −0.69 in the even ones. Of eyes fast by odd exams, 42% (14 to 76%) were fast by even exams.
- **A perfect rule would not reach R² 1.** In made-up data of this kind, knowing every true slope gives about 0.47. That describes the simulation. **No result here is divided by it.**

## 16. Sensitivity and subgroups (descriptive)

| Analysis | R² of H3 |
|---|---|
| Main | 0.038 (0.004 to 0.075) |
| One random eye per patient | 0.054 (0.006 to 0.101) |
| Linked record numbers removed (446 patients) | 0.043 (0.007 to 0.080) |
| **Baseline MTD −4 dB or worse (319 patients)** | **0.009 (−0.025 to 0.045)** |
| First exam dropped (314 patients) | 0.041 (−0.006 to 0.087) |
| Exams above +5 dB kept | 0.038 (0.004 to 0.075) |
| Fit weighted by precision | 0.038 (0.007 to 0.072) |
| Weighted for returning | 0.043 (0.008 to 0.079) |
| Comparator: mean over eyes | 0.039 (0.004 to 0.075) |

- **Unfavourable:** with a stricter entry rule for damage, almost nothing is left. That group is closer to the usual idea of glaucoma, and to many trial populations.
- **More precise outcomes, higher R²:** 0.10 (0.01 to 0.18) with 7 or more later exams, 0.00 (−0.05 to 0.05) with 4. This fits a noisy target, but the groups also differ in other ways, and intervals overlap.
- **Returning patients:** 3,606 other eligible eyes lack enough later exams. Their baseline values are similar (standardised differences up to 0.13). Unmeasured differences cannot be excluded.
- No subgroup was tested, and none changes the main cohort.

## 17. Inputs for enrichment (Phase 6B not started)

One study eye per patient, the one with the faster *predicted* slope, chosen without outcomes.

| Aim | Mean predicted slope | Mean observed slope | Difference from all patients | Fast among selected | Share of all fast captured |
|---|---|---|---|---|---|
| Fastest 10% | −0.47 | −0.62 (−0.81 to −0.45) | −0.37 (−0.55 to −0.20) | 24% | 28% (14 to 42%) |
| 25% | −0.42 | −0.42 (−0.55 to −0.30) | −0.17 (−0.28 to −0.06) | 16% | 45% (30 to 61%) |
| 50% | −0.37 | −0.36 (−0.45 to −0.27) | −0.10 (−0.16 to −0.05) | 12% | 70% (55 to 84%) |
| 75% | −0.32 | −0.31 (−0.38 to −0.25) | −0.06 (−0.09 to −0.03) | 10% | 85% (73 to 95%) |
| All | −0.26 | −0.25 (−0.31 to −0.20) | 0 | 9% | 100% |

The fractions were fixed in advance and all are shown. [`enrichment_inputs.json`](../results/phase5/enrichment_inputs.json) holds these with the accuracy actually found, for patients and for eyes. **This does not show that selecting patients makes a trial smaller.** Screening more people, noise in the outcome and unknown treatment response all work against it. Results in people with more damage (section 16) suggest a pessimistic case for Phase 6B: no useful prediction.

## 18. Failures and limitations

**What went wrong**

1. **GitHub checks have not run since Phase 3** (section 2).
2. **A synthetic scenario ran away** in a timing trial: with three times the real effect of worsening on visit timing, some gaps became extreme. Gaps are now limited to 0.02 to 10 years, recorded in the change log before any real outcome was used.
3. **The first tables contained p-values for development data,** which the specification rules out. The columns were removed and a test added. No decision used them, and every other table is byte-identical.
4. **The first figures had clipped notes** and were redrawn.
5. No model fit failed: 242 development fits and 22,000 fits to shuffled outcomes converged with the first optimiser.

**What limits the findings**

- One clinic, no diagnosis, no treatment recorded. Eyes that worsened may have been treated, which hides progression.
- Only people who returned at least four more times over two years are studied.
- Three predictors. Eye pressure, corneal thickness, OCT and family history are not in the data.
- Squared error is ruled by few patients.
- The specification was committed before any later slope was computed, but it is not an external preregistration. Phase 2 had already modelled slopes in a cohort that contains these patients.

## 19. H3 freeze

**Frozen at `2439229ff2d5f9a5b672f2a59d432a2465f8ccb7`**, in [FROZEN_HYPOTHESES.md](FROZEN_HYPOTHESES.md): model code, predictors, outcome, training, comparator, loss, test, threshold and failure rules. It is the form fixed in the plan. The results did not change it, although boosting scored higher.

[`protected_run_manifest.yaml`](../config/protected_run_manifest.yaml) lists what the single run needs, with a checksum for each frozen file. A test fails if one of them changes.

## 20. H1 and H2

Unchanged. The table in `FROZEN_HYPOTHESES.md` is identical to the one at `9e72e4d`, and so are the code and settings behind it. Only the text around it now mentions H3.

## 21. Protected data

**Unopened.** `authorised` is `false`, no access log exists, and the tag `confirm-v1` does not exist. Of protected patients, only counts were used.

## 22. Tests

| Suite | Result, Linux machine used here |
|---|---|
| Python, all phases | 354 passed, none skipped or failed |
| R package | 247 checks passed |
| Integrated report against its sources | 0 problems |
| GitHub: Linux, Windows, macOS, R, locked R, Stan | **Not started** (section 2) |

Tests cover every item of the request: predictors before outcomes, baseline exams kept out of the slope, changed future outcomes leaving predictors unchanged, both eyes in one fold, training-only preprocessing, refusal of precomputed slopes and of protected patients, shuffled outcomes, patient-weighted scores and calibration against independent calculations, whole-patient resampling, and quick runs that cannot touch production results. Deliberately corrupted inputs are refused.

## 23. Computing

4 processor cores, Linux, no GPU, no paid service.

| Stage | Time |
|---|---|
| 13,000 synthetic data sets | 30 min |
| Benchmarks and scoring of synthetic data | 3 min |
| All development models | 22 s |
| 1,000 and 100 shuffles | 6 min |
| Tables and figures | 75 s |

New Python packages: scikit-learn for the boosting benchmark, and `threadpoolctl`, which it needs and which limits its threads.

## 24. Plan amendments and deviations

**No amendment to the plan.** Choices the plan left open were fixed in the specification beforehand:

- The comparator gives each patient equal weight. The mean over eyes gives the same answer (section 16).
- Ridge and logistic regression are added as exploratory benchmarks.
- Plan check R1 (shifted unobserved values) does not apply, because H3 has no unobserved exams.

## 25. Acceptance criteria

All 15 are met; see [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md#phase-5). Reproduction was checked on one Linux machine only.

## 26. Reproduction

```
uv sync
Rscript -e "renv::restore(prompt = FALSE)"
uv run ophthastat all                    # data and cohorts
uv run ophthastat phase5                 # all stages, about 40 minutes on 4 cores
quarto render report/phase5.qmd --output-dir ../docs
uv run pytest
Rscript -e "pkgload::load_all('r/ophthastat'); testthat::test_dir('r/ophthastat/tests/testthat', load_package = 'none')"
```

`--stages` runs a part and `--scale 0.02` a quick trial, which writes to `scratch/`. Settings and seeds are in `config/risk_models.yaml`. `results/phase5/manifest.json` gives the commit of each stage.

## 27. Recommended protected evaluation

**Not authorised, and not started.** Recommended scope:

1. **First, without opening anything:** write one command that evaluates H1, H2 and H3 together, and rehearse it on synthetic data with a known answer. This needs its own authorisation.
2. **Then one run**, exactly as frozen: 1,423 development patients for H1 and H2, 456 for H3. All three results are released together, with Holm's correction.
3. **State the power beforehand.** H3 has 31% power without correction and 17% at the strictest Holm step if the development gain is true, and 47% and 31% if the true R² is 0.05. H2 will probably end without a finding (Phase 3), and H1's power depends on its true gains (Phase 2).
4. **Report R² with its interval whatever the p-value.** With this power, "not shown" is the likely result for H3 even if the small effect is real.
5. **Leave out** boosting, the fast label, subgroups and decision curves. They were not frozen and belong to development.

The protected data can be used only once, so the rehearsal should come first.
