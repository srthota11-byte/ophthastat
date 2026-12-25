# Phase 6A report: simulated glaucoma trials

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

23 December 2026. **Simulated: hypothetical treatment effect. Nothing here shows that a treatment works, and no size below is an enrolment requirement.** All tables and figures are in [PHASE_6A_RESULTS.md](PHASE_6A_RESULTS.md), which is generated from `results/phase6a/`. Brackets are 95% intervals for simulation error only.

## 1. Executive summary

- **The simulator is validated and controls false positives.** Both slope methods had a Type I error of 4.6% to 5.5% in every design tested. Simulated power matched closed forms in all 48 comparisons, and 12 of 12 published detectable differences were reproduced.
- **Base case:** to detect a hypothetical 30% slowing with 80% power over 24 months takes **450 patients per arm** with a mixed model, and 625 with two-stage slopes. An event endpoint needs 1,275.
- **Measurement noise changes the answer more than any schedule.** At 1.97 dB instead of 0.94 dB, the mixed model needs 1,515 per arm.
- **Testing at the start and end helps.** With the same 9 exams, clustering cuts the size to 325 per arm. Fewer patients does not always mean fewer exams (section 13).
- **The mixed model is precise but fragile.** If fast progressors drop out, it underestimates the effect: by 21% with 10% such dropout and 28% with 20%. Two-stage slopes lose only 6% to 9% of the effect there, but are less precise when dropout is random.
- **UWHVF-informed designs would need 7,200 to 10,600 patients per arm.** That population declines slowly and is measured with much noise. It is a sensitivity analysis, not a trial plan.

## 2. Repository, commits and CI

The repository is **private**: [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`.

| Commit | Content | CI |
|---|---|---|
| `8726dd1` | Phase 2 completion; its results were made by `5092eaa` | Passed |
| `9755835` | Phase 6A specification 1.0, scenario matrix and noise calibration, **before any trial was simulated** | Passed, all 5 jobs |
| `ce23a0b` | Simulator, tests and specification 1.2; **code that made all results** | Passed, all 5 jobs |
| Later | Results, report and registers | [Actions page](https://github.com/srthota11-byte/ophthastat/actions) |

CI covers Python on Linux, Windows and macOS, R on Linux, and R restored from the lock file on Windows. It uses synthetic data only.

**Phase 2 closure.** Phase 2 was accepted on 23 December 2026. The protected gate is closed and no access log exists. Tag `sap-v1.0` (`3eca4b5`) and the split hash (`7cee8496…`) are unchanged. These Phase 2 limits remain open: H1 has low power for a 0.10 dB gain, the noise assumptions of model M3 fail, visit timing depends on recent worsening, UWHVF has no diagnosis, some repeated people may be undetected, and no real-data run was done on the MacBook.

## 3. Statistical estimands

The target is the difference between arms in mean MD slope over the planned follow-up, for **all randomised patients**. Stopping the drug and surgery follow a treatment-policy strategy. Two sensitivity analyses target a trial without those events. Dropout and missed exams are missing data and never change the target. Details are in the [specification](PHASE_6A_SPECIFICATION.md#estimand).

## 4. Parameter sources

| Input | Value | Kind |
|---|---|---|
| Mean decline, literature family | −0.377 dB/year, exponential | [Montesano 2024](https://doi.org/10.1167/tvst.13.4.15), treated clinical cohort |
| Noise SD | 0.94 and 1.97 dB; 1.50 between | Same paper; 1.50 is our choice |
| UWHVF-informed family | Mean −0.140 dB/year, slope SD 0.470, noise 1.82 dB | Phase 2 development estimates; unrecorded care, **not** natural history |
| RNFL | −0.91 µm/year; noise 1.48 µm | [Montesano 2026](https://doi.org/10.1016/j.ogla.2026.01.010); [Proudfoot 2021](https://doi.org/10.1001/jamaophthalmol.2021.1812) |
| 30% slowing, 10% dropout, learning, surgery | See specification | **Assumed** |
| Shared visit noise 44%, persistent noise 50% | Set by simulation | Calibrated so that the Phase 2 model would show the correlation seen in Phase 2. The observed 0.36 is not used as a variance share |

The log-gamma shape and scale are our choice, because [Swaminathan 2022](https://doi.org/10.1167/tvst.11.2.16) does not print them.

## 5. Data-generating mechanisms

- **True rates:** exponential, Gaussian, log-gamma and gamma.
- **Effects:** proportional, constant shift, responders and delayed onset. A proportional effect slows decline only. A stable or improving patient is never made worse.
- **Noise:** constant, growing with true damage, heavy-tailed, persistent, and shared by both eyes on a day.
- **Course:** two eyes, learning, visit windows, drug stopping and surgery.
- **Missing exams:** none, random, after observed worsening, by true rate, and intermittent.
- **RNFL:** correlated true rates, correlated noise and a floor.

There are 46 field designs and 8 structure-function designs. Synthetic patients are random draws. None is copied from a real person.

## 6. Analysis methods

| Method | Status |
|---|---|
| Two-stage slopes with Welch's test | Implemented |
| Mixed model with time by treatment, REML, Satterthwaite | Implemented; matches `lme4` |
| Time to a published trend-based event, log-rank | Implemented for designs with monotone dropout |
| RNFL slope; Hochberg, both and joint tests | Implemented on synthetic data |
| Guided Progression Analysis, pointwise and UKGTS events | **Unresolved.** They need values at each test location, which this simulator does not make. No substitute was used |

Three deliberately wrong analyses act as controls.

## 7. Synthetic parameter recovery

35 of 36 generated quantities are within 3 Monte Carlo standard errors (MCSE) of their setting. The exception is dropout after observed worsening: 20.4% against a setting of 20%. Its starting chance was calibrated with 20,000 patients, which has an error of about 0.3 points of its own. The effect on results is negligible. All 8 slope-variance formulas also agree.

## 8. Type I error

| Method | Range over all designs, 10,000 null trials each |
|---|---|
| Two-stage and mixed model | 4.59% to 5.49% |
| Base case, 40,000 separate trials | 5.03% two-stage, 5.17% mixed, 5.18% event |
| Wrong: rate differences between patients ignored | 11.0% |
| Wrong: eyes counted as patients | 7.8% and 11.8% |
| Wrong: two endpoints, no correction | 9.5% to 10.0% |

One of all the checks fell outside 4.5% to 5.5%: the event endpoint with severity-dependent noise, 4.39%. The planned recheck with 40,000 new trials gave 5.02%, so it is recorded as "outside once, not confirmed". **No method is flagged, and none was adjusted.** Type I error ran before power.

These rates hold for effects that are truly absent in both arms with the same dropout. They do not cover dropout that differs between arms because of side effects, which was not simulated.

## 9. Analytical validation

- **Power:** 48 of 48 comparisons are within 3 MCSE. The largest gap is 2.7.
- **Known sample sizes:** 4 of 4 within one patient.
- **Mixed model:** 40 of 40 synthetic trials match `lme4`, including 2 with a slope variance of zero.

For exponential slopes the formula must average the slope variance of both arms, because a proportional effect narrows the spread in the treated arm. A small software run exposed this mistake in the first formula. It was corrected before the full run (specification 1.2).

## 10. Published-study reproduction

| Publication | Original target | Inputs available | Missing | Difference in method | Comparison |
|---|---|---|---|---|---|
| [Proudfoot 2021](https://doi.org/10.1001/jamaophthalmol.2021.1812) | Detectable differences and sizes for MD and RNFL slopes, two eyes | All variances | Schedule of the 3 sample sizes | We use a formula and simulated trials with their full covariances | **12 of 12 differences reproduced.** Sizes 227, 124 and 78 against 223, 125 and 80 |
| ACTRN12622000414718 | 180 per group | Difference, spread of rates, noise, visits, share with two eyes | Fields per visit | We use our formula for the mean of one or two eyes | 404, 246 or 193 for 1, 2 or 3 fields. **Not reproduced**, and no value was chosen to fit |
| [Wu 2019](https://doi.org/10.1038/s41598-019-55345-x) and [Montesano 2026](https://doi.org/10.1016/j.ogla.2026.01.010) | Size with a combined endpoint | Single-endpoint sizes | Correlation of the two tests | We take their single-endpoint sizes as given | Wu's sizes follow if the tests are unrelated (450 against 449). Montesano's follow at a correlation near 0.2 |
| [Wu 2019a](https://doi.org/10.1016/j.ogla.2019.01.004) | 277 per group by mixed model, 652 by formula | Summary values | Residuals and slopes | The same eyes were used in both arms | Reusing eyes explains only 4% to 18%. **The gap stays unexplained** |

The inputs for the older Quigley 2012 sizes could not be obtained.

## 11. Statistical power

At 400 patients per arm and a hypothetical 30% slowing, power in the base case is 75.5% for the mixed model, 62.4% for two-stage slopes and 35.3% for the event endpoint. With 1.97 dB noise it is 30.1%, 22.2% and 8.5%.

![Power by sample size](../results/phase6a/figures/power_curves.png)

## 12. Sample sizes and uncertainty

Patients per arm, literature-based, 24 months.

| Design | Mixed, 80% | Mixed, 90% | Two-stage, 80% | Two-stage, 90% |
|---|---|---|---|---|
| Base case: 30% slowing | 450 (445 to 460) | 605 (595 to 620) | 625 (615 to 640) | 840 (820 to 860) |
| 20% slowing | 1,060 (1,040 to 1,075) | 1,410 (1,380 to 1,435) | 1,440 (1,415 to 1,465) | 1,930 (1,885 to 1,975) |
| 50% slowing | 155 (155 to 160) | 210 (205 to 215) | 220 (215 to 225) | 295 (290 to 305) |
| Gaussian slopes, SD 0.416 | 545 (540 to 555) | 730 (715 to 745) | 700 (685 to 710) | 935 (915 to 960) |
| Gamma slopes, SD half the mean | 350 (340 to 355) | 465 (455 to 475) | 515 (505 to 525) | 695 (680 to 710) |
| Noise SD 1.50 dB | 940 (925 to 960) | 1,250 (1,225 to 1,280) | 1,380 (1,355 to 1,405) | 1,845 (1,800 to 1,890) |
| Noise SD 1.97 dB | 1,515 (1,485 to 1,540) | 2,065 (2,020 to 2,110) | 2,295 (2,255 to 2,335) | 3,095 (3,025 to 3,165) |
| 20% dropout at random | 490 (480 to 500) | 650 (635 to 660) | 825 (810 to 840) | 1,100 (1,075 to 1,125) |
| 20% dropout, more in true fast progressors | 835 (820 to 850) | 1,120 (1,095 to 1,145) | 910 (895 to 930) | 1,230 (1,195 to 1,260) |
| Two treated eyes, rates correlated 0.85 | 285 (280 to 290) | 380 (375 to 390) | 365 (360 to 370) | 490 (475 to 500) |
| Two treated eyes, 44% of noise shared on a day | 360 (355 to 370) | 485 (475 to 495) | 485 (475 to 495) | 655 (640 to 675) |
| Noise 1.50, severity-dependent, 20% latent dropout, 9 even | 1,940 (1,905 to 1,975) | 2,585 (2,525 to 2,650) | 2,160 (2,115 to 2,205) | 2,890 (2,815 to 2,960) |

The intervals cover simulation error only. The spread **between** rows is the real uncertainty. We checked 44 of these sizes with 2,000 new trials each. **43 gave 80% power within 3 MCSE and one did not:** 5 clustered exams gave 83.3%. A repeat with 40,000 trials gave 80.8%, so that size is about 10 patients too large, inside its interval. The base case gave 77.7% at first and 79.7% on a repeat.

## 13. Visit schedules

80% power, 30% slowing, 10% dropout, mixed model.

| Design | Months | Randomised, both arms | Planned exams | Expected completed | Power at 400 per arm |
|---|---|---|---|---|---|
| 9 exams, even (base) | 24 | 900 | 8,100 | 7,695 | 75.5% |
| 9 exams, clustered | 24 | 650 | 5,850 | 5,557 | 87.9% |
| 5 exams, even | 24 | 1,220 | 6,100 | 5,794 | 61.3% |
| 5 exams, clustered | 24 | 890 | 4,450 | 4,227 | 76.1% |
| 16 exams, UKGTS timing | 24 | 580 | 9,280 | 8,807 | 91.2% |
| 9 exams, even | 18 | 1,400 | 12,600 | 11,970 | 56.0% |
| 9 exams, clustered | 18 | 940 | 8,460 | 8,037 | 73.5% |
| 5 exams, even | 18 | 1,960 | 9,800 | 9,311 | 42.7% |
| 5 exams, clustered | 18 | 1,350 | 6,750 | 6,412 | 58.4% |

- **Fewest patients:** 16 exams on the UKGTS timetable, 580 in total. It needs twice the exams of the leanest design.
- **Fewest exams:** 5 clustered exams, 4,450 in total, with 890 patients.
- **In between:** 9 clustered exams, 650 patients and 5,850 exams.
- **18 months instead of 24** needs about 45% to 60% more patients and more exams in every pairing.

Exams at both ends cannot show whether decline was straight. This simulator assumes that it is, which favours clustering. Persistent noise was not combined with clustering here.

## 14. Measurement variability

| Noise | Mixed, 80% | Two-stage, 80% |
|---|---|---|
| 0.94 dB (base) | 450 (445 to 460) | 625 (615 to 640) |
| Noise SD 1.50 dB | 940 (925 to 960) | 1,380 (1,355 to 1,405) |
| Noise SD 1.97 dB | 1,515 (1,485 to 1,540) | 2,295 (2,255 to 2,335) |
| Noise depends on severity | 465 (455 to 470) | 630 (620 to 640) |
| Heavy-tailed noise, t with 5 df | 455 (445 to 460) | 610 (600 to 620) |
| Half of the noise persists between visits | 505 (495 to 515) | 605 (590 to 615) |

Noise that grows with damage changes little when its average size is held fixed. **The level of noise matters far more than its shape.** Persistent noise lowers power to 70.1% at 400 per arm and leaves coverage at 94.2%.

## 15. Dropout and missing data

400 per arm. The true difference is 0.113 dB/year.

| Dropout | Bias, mixed | Bias, two-stage | Coverage, mixed | Coverage, two-stage | Per arm for 80%, mixed | Two-stage |
|---|---|---|---|---|---|---|
| No dropout | +0.5% | +0.5% | 95.0% | 95.0% | 425 | 425 |
| 10% at random (base) | +0.5% | +0.6% | 95.1% | 95.2% | 450 | 625 |
| 20% dropout at random | +0.2% | +0.1% | 95.4% | 95.3% | 490 | 825 |
| 10% dropout and 10% of single visits missed | -0.5% | -0.7% | 95.2% | 94.7% | 480 | 640 |
| 20% dropout, more after observed worsening | -4.4% | +3.2% | 94.8% | 94.8% | 515 | 955 |
| 10% dropout, more in true fast progressors | -20.9% | -6.5% | 90.5% | 94.6% | 650 | 655 |
| 20% dropout, more in true fast progressors | -28.3% | -8.6% | 87.9% | 94.6% | 835 | 910 |

- **Random dropout:** both methods are unbiased. The mixed model keeps more power because it uses short records well.
- **Dropout by true rate:** the mixed model is badly biased and its 95% interval covers the truth only 88% to 91% of the time. The likely reason is that fast progressors have short records, which the model pulls towards the mean, and that more of them are lost in the untreated arm.
- **Dropout after observed worsening:** small biases in opposite directions, −4% and +3%. The mixed model's usual protection does not hold fully, probably because true rates here are not normal.
- **After surgery,** setting later exams aside underestimates the effect by 11%, probably because surgery happens more often in fast progressors.

Neither method is best in all cases. A real trial should plan both and collect exams after patients stop treatment.

![Dropout](../results/phase6a/figures/dropout.png)

## 16. Structural and functional endpoints

**Entirely synthetic.** At 400 per arm, with 30% slowing of both:

| Setting | MD | RNFL | At least one (Hochberg) | Joint test | Both |
|---|---|---|---|---|---|
| Rates correlated 0.75 | 62.0% | 85.7% | 87.3% | 87.6% | 55.3% |
| Noise also correlated 0.30 | 61.3% | 86.0% | 85.4% | 83.0% | 56.5% |
| Unrelated rates | 61.8% | 86.1% | 90.4% | 93.3% | 53.3% |
| Only MD responds | 62.5% | 5.1% | 52.7% | 54.4% | 2.9% |
| Only RNFL responds | 4.6% | 86.8% | 79.9% | 81.3% | 4.0% |

With strongly correlated rates **RNFL alone is almost as powerful as any combined test**, so combining adds little. It adds more when the two rates are unrelated. If only one endpoint responds, a combined test loses power. An RNFL result is not a clinical benefit, and nothing here shows that combined endpoints improve real trials.

## 17. Failed models and scenarios

- **Failed fits: 0** of 5.47 million analyses in the three main stages.
- **Boundary fits: 4,420** mixed-model fits had a slope variance of zero. They are kept and counted.
- **No size found:** 66 of 326 combinations of design, method and target power need more patients than were simulated. 49 of them are the event endpoint. The tables say so and give no number.
- **Outside tolerance:** one dropout setting (section 7) and one size check (section 12).

Not run or not available: endpoints that need test locations (section 6), and dropout that differs between arms because of side effects.

## 18. Computational performance

The full run took **39 minutes** on 4 processor cores, using up to 816 MB per process: validation 2.4, Type I error 6.3, bias 6.0, power 24.1 and figures 0.2 minutes. It used free software only. The largest trials had 35,675 patients per arm. Settings, seed, code version and package versions are in [`manifest.json`](../results/phase6a/manifest.json).

## 19. Tests

- **Python:** 227 tests pass, of which 92 are new.
- They include wrong versions that must be caught, equal results for one and several workers, streams that never overlap, and a full small run from settings to figures.
- **CI:** all five jobs.

## 20. Protected test set

**Sealed.** `config/protected_access.yaml` says `authorised: false`, and no access was attempted. The simulator reads no patient file. The optional noise calibration used the development visit pattern only.

## 21. SAP amendments and deviations

**There are no amendments and no deviations.** SAP 1.0 is unchanged. The extensions beyond section 13 of the plan, such as extra noise models, schedules and missing-data patterns, were listed in the specification before any run and are marked `extension` in the scenario file. The specification changed twice before the full run. Its [change log](PHASE_6A_SPECIFICATION.md#change-log) gives the reasons and says what had been seen, including one software test at 2.5% scale. The seed was changed after that test.

**After seeing the results,** we did two things. Three results were repeated once with new trials ([script](../scripts/phase6a_rechecks.py), [table](../results/phase6a/rechecks.csv)), and the first results stand in all tables. We also fixed label positions in the figures. No number, method or design was changed.

## 22. Scientific limitations

1. **Effects are hypothetical,** and a 30% slowing is an assumption.
2. **Decline is straight** within each patient, except for delayed onset and surgery.
3. **The literature family comes from treated clinic patients,** not trial volunteers. Trials may enrol slower or steadier patients.
4. **The noise range is wide** (0.94 to 1.97 dB), and the right value for a trial is not known.
5. **Dropout, learning and surgery values are assumed.** The strength of dropout by true rate cannot be checked in any dataset.
6. **MD only.** Local loss, which event methods target, is not simulated.
7. **RNFL results rest on published summaries.** No open dataset has repeated OCT with fields.
8. **The published reproduction covers one paper** with a similar model. It checks the arithmetic, not whether the model is true.
9. **Screening is not modelled.** Real costs depend on it.

## 23. Acceptance criteria

All criteria for this phase are met, with one qualification: one of four published sources was reproduced fully, and the others are documented. See [acceptance criteria](ACCEPTANCE_CRITERIA.md#phase-6a). The criterion on enrichment belongs to Phase 6B.

## 24. Reproduce it

```
uv sync
Rscript -e "renv::restore(prompt = FALSE)"
uv run ophthastat phase6a
uv run python scripts/phase6a_rechecks.py
quarto render report/phase6a.qmd --output-dir ../docs
uv run pytest
```

Set `OPHTHASTAT_RSCRIPT` if `Rscript` is not on the path. `--scale 0.02` runs a quick software test, which since the initial report writes to `scratch/smoke/`, and `--stages` runs selected steps. No download is needed. Results do not depend on the number of workers.

## 25. Recommended Phase 4A scope

**Phase 4A is not started.** We recommend this scope:

1. **E1:** the association of baseline RNFL with later MD slope in GRAPE, with all three planned estimands side by side and patient-level bootstrap intervals.
2. **E2** and the floor and category sensitivity analyses in the plan.
3. **A simulation check first:** known baseline confounding, using this phase's generator, to show that β\* is recovered.
4. **Expected precision, stated before fitting.** The planned cohort has 128 patients and noisy slopes, so wide intervals are likely.
5. **Plain limits:** not causal, and it says nothing about repeated OCT.

The initial research report would follow. Phase 6B, the protected run, Bayesian models and publication all need separate authorisation.
