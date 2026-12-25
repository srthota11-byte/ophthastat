# Phase 3 report: Bayesian longitudinal models

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

24 December 2026. Development patients only. Nothing here is confirmatory. The tables are in [PHASE_3_RESULTS.md](PHASE_3_RESULTS.md); the rules set in advance are in [PHASE_3_SPECIFICATION.md](PHASE_3_SPECIFICATION.md).

MD is mean deviation, the overall loss of a visual field in dB. CRPS is an error score for a whole forecast distribution, in dB; lower is better. ESS is the effective number of posterior draws.

## 1. Executive summary

**The Bayesian models work, and they did not make forecasts clearly better.**

- **M3 in Stan reproduces the frequentist M3.** The mean slope is −0.140 dB/year in both; they differ by 0.0001 (limit 0.02).
- **Progression rates are skewed.** M4, which allows a long tail of fast eyes, describes the slopes better than M3. Its skew parameter is clearly above zero (0.376, 95% credible interval 0.326 to 0.423), as long as noise is assumed normal. A failed fit with heavy-tailed noise hints that extreme exams supply part of it.
- **That did not clearly improve forecasts.** M4's gain in CRPS over M3 is 0.003 dB (95% bootstrap interval −0.009 to 0.017). The plan asks for 0.05. H2 will probably end without a finding, and it stays unconfirmed until the protected run.
- **The mean slope depends on the model:** −0.140 under M3 and −0.169 under M4. We show both.
- **One eye's rate is very uncertain.** After about three exams, a 95% credible interval is 1.5 to 1.7 dB/year wide and includes zero for 98% of eyes.
- **Priors barely matter** for these results, with 1,423 patients.
- **M5 is not validated.** Letting noise depend on damage evens out interval coverage across severity, but M5 failed its calibration check in simulation and overstates the noise of damaged eyes.
- **M6 failed its feasibility test** and is deferred.
- **GRAPE:** adding priors gives an association of 0.165 dB/year per 10 µm (95% credible interval 0.055 to 0.276), against 0.178 in Phase 4A. The Phase 4A conclusion stands.
- **H1 and H2 are frozen. No protected outcome was opened.**

## 2. Commits and automated checks

| Milestone | Commit | GitHub checks |
|---|---|---|
| Initial integrated report, accepted and unchanged since | `c3c1844` | Passed |
| Specification, before any Bayesian code met real outcomes | `c5ff108` | Passed |
| Synthetic results, before any fit to real outcomes | `4e427c8` | Passed |
| M3 and M4 results; H1 and H2 frozen here | `9e72e4d` | Passed |
| Record of the freeze; code for the last runs | `21ac36a` | Passed |
| Final results and this report | the commit that adds this file | See the completion message |

A report cannot contain its own commit number, so the last one is given in the message that delivers it. Three earlier pushes failed in the new Stan job because of its set-up. They were repaired before the production runs.

## 3. Stan environment

| Part | Version |
|---|---|
| CmdStan | 2.39.0, built from source |
| `cmdstanr` / `posterior` | 1.0.0 / 1.8.1 |
| R / `lme4` | 4.6.2 / 2.1.0 |
| Compiler | g++ 13.3.0, Ubuntu 24.04 |
| Machine for all results | 4 processor cores, 15 GB of memory, Linux |

`renv.lock` now holds the 15 extra R packages. CmdStan is not an R package, so its version is checked and recorded at each run. A new job on GitHub installs both and runs every Stan model on made-up data. **Not tested:** Stan on the Windows desktop, which has no C++ toolchain yet, and on the MacBook.

Sampling repeats exactly on one machine with the same seed. Another compiler or processor gives slightly different draws, and results then agree within Monte Carlo error only.

## 4. Benchmarks

Four chains on four cores, 1,000 warm-up and 1,000 kept draws per chain.

| Data | Model | Seconds | Effective draws per second | Memory, all chains | Meets the rule |
|---|---|---|---|---|---|
| Synthetic, 200 patients | M3, effects integrated out | 6 | 227 | 32 MB | Yes |
| | M3, non-centred effects | 105 | 3.1 | 35 MB | No (ESS 328) |
| | M3, centred effects | 115 | 0.1 | 34 MB | No (R-hat 1.24) |
| | M5 | 98 | 2.2 | 50 MB | No (R-hat 1.02, ESS 97) |
| 300 development patients | M3 / M4 | 7 / 15 | 228 / 44 | 35 / 38 MB | Yes / no (tail ESS 241) |
| | M5 | 191 | 2.1 | 61 MB | No (R-hat 1.02, ESS 393) |
| **All 1,423 development patients** | **M3** | **28** | 66 | 57 MB | **Yes** |
| | **M4** | **67** | 22 | 74 MB | **Yes** |

- **Integrating the effects out made the study feasible.** It is exact, and gave 70 times as many effective draws per second as the better of the two usual forms.
- **Parallel chains** cut M3 from 111 to 28 seconds, 3.9 times.
- **Compilation** took 51 seconds for M3 and M4, 97 for M5 and 32 for M6, measured while other fits were running. The time in `benchmark.csv` is close to zero because the programs were already compiled.
- **The 12-hour rule was not triggered** for M3 and M4, so they use every development patient and all 30 folds.

The benchmark fits failing the rule were single attempts, made only to measure time. None is interpreted.

## 5. Model specifications

For eye *j* of patient *i*, *t* years after the first retained exam: `Y = (b0 + u0 + v0) + (b1 + u1 + v1 + λ(1 − w))·t + e`.

| Model | What it adds | Status |
|---|---|---|
| M3 | Normal patient and eye effects, constant normal noise; `λ = 0` | Prespecified |
| M4 | `w` is exponential with mean 1, one per patient; `λ ≥ 0` skews slopes towards fast loss | Prespecified (H2) |
| M5 | M4, plus a shift at the first retained exam and noise that depends on the true level | Named in the plan; details set in the specification |
| M6 | Pointwise sensitivities, censored at 0 dB | Named in the plan; feasibility only |
| Extensions, GRAPE | Student-t errors; shared visits; priors on the GRAPE covariance | Exploratory |

`b1` is the mean slope in both M3 and M4, because `w` has mean 1. The models differ in one parameter. The plan does not say at which level M4 is skewed. We chose the patient level before fitting ([specification](PHASE_3_SPECIFICATION.md), section 3), and tested eye-level skew on synthetic data.

## 6. Priors

| Parameter | Prior | Source |
|---|---|---|
| Mean slope | Normal(−0.3, 0.5) dB/year | Plan |
| Noise SD | half-Normal(2) dB | Plan |
| Slope SDs | half-Normal(0.5) dB/year | Plan |
| `λ` | half-Normal(0.5) dB/year | Added; same as the slope SDs |
| Mean level; level SDs | Normal(−7, 5); half-Normal(5) dB | Added |
| Correlations | LKJ(2) | Added |

Priors for M5 and the extensions are in the specification. **No prior was changed after a real outcome was seen,** and none was chosen to match the frequentist result.

## 7. Prior predictive checks

1,000 data sets of 200 patients per model were simulated and saved (commit `4e427c8`) before any Bayesian model met a real outcome.

- The median share of eyes losing faster than 3 dB/year is 0% in every model. The specification allowed 20%.
- A median 4% to 5% of exams fall outside −35 to +5 dB, because the models have no floor. The limit was 50%.
- **One prior was narrowed at this stage:** the curved part of M5's noise trend. Its first version gave exams with an SD near 100 dB. This is version 3.1 of the specification.

## 8. Simulation-based calibration

This asks whether the software and the model return correct uncertainty, averaged over the prior. It differs from section 9, which uses fixed known values.

| Model | Data sets | Flagged fits | Smallest adjusted p | Largest gap from uniform ranks | Result |
|---|---|---|---|---|---|
| M3 | 1,000 | 0 | 1.00 | 0.036 | **No material departure** |
| M4 | 1,000 | 1 | 1.00 | 0.043 | **No material departure** |
| M5 | 200 | 29 (14.5%) | 0.60 | 0.078 | **Fails:** more than 5% flagged |

- Ranks were thinned to 99 draws to remove autocorrelation. For 1,000 data sets, gaps below about 0.05 cannot be told from chance.
- M5's ranks look uniform, but 200 data sets show only gaps above about 0.12. Of the 29 flagged fits, 22 had R-hat above 1.05, 8 had divergent transitions and 2 gave no result. The hardest parameters were `λ` and the Gaussian patient slope SD, which are hard to separate with 60 patients.
- Flagged fits are kept in every number.

## 9. Synthetic parameter recovery

Twelve scenarios, 100 data sets each, 200 patients per set.

| M4 with skewed data | Result | Limit set in advance |
|---|---|---|
| Bias of the mean slope | −0.004 dB/year (Monte Carlo SE 0.004) | 2 SEs or 0.01 |
| 95% interval coverage of the mean slope | 93% | 90% to 99% |
| 95% interval coverage of `λ` | 96% | 90% to 99% |

**M4 is validated under these rules.** Other findings:

- **M3 cannot describe the tail when slopes are skewed.** Its interval for the share of eyes faster than −1 dB/year covered the truth in 81% of data sets, and with extreme rates in 3%. M4: 93% and 92%.
- **M4 costs little when slopes are not skewed.** Its CRPS was then within simulation error of M3's. It does overstate the tail when exams are few (by 3 percentage points).
- **The forecasting gain is small even when M4 is right:** 0.011 dB of CRPS with skewed data and 0.030 with extreme rates. **Both are below the plan's 0.05 dB threshold.**
- **With extreme rates M4's mean slope is biased by 0.022 dB/year,** 2.8 standard errors, and its slope SD by −0.028. A likely reason is that the priors are narrow for a mean of −1. We did not test this.
- Small slope SDs are overestimated by both models, as expected from their priors.
- One of 2,400 fits was flagged. It is kept.

## 10. MCMC diagnostics

Interpretation rule from the plan: R-hat below 1.01, bulk and tail effective sample sizes (ESS) above 400, no divergent transitions, and acceptable predictive checks.

| Fit | R-hat, worst | ESS, lowest | Divergences | Tree-depth hits | Lowest E-BFMI | Weakest parameter | Result |
|---|---|---|---|---|---|---|---|
| M3, all development patients | 1.001 | 2,585 | 0 | 0 | 1.02 | Mean slope (tail ESS) | **Meets the rule** |
| M4, all development patients | 1.003 | 1,630 | 0 | 0 | 0.98 | Patient correlation | **Meets the rule** |
| M5, all patients, first attempt | 1.026 | 206 | 0 | 0 | 0.77 | Gaussian patient slope SD | **Fails** |
| M5, all patients, repeat | 1.006 | 445 | 0 | 0 | 0.79 | Gaussian patient slope SD | Meets the rule; core check fails |
| M3 and M4, 100 fold fits (three fold assignments; two changes of prior) | 1.005 | 810 | 0 | 0 | 0.88 | | **All meet the rule** |
| M4, 10 folds on 300 patients | 1.006 | 576 | 0 | 0 | 0.87 | | **All meet the rule** |
| M5, 10 folds on 300 patients | 1.023 | 193 | 0 | 0 | 0.70 | | 5 need the repeat; **fold 6 fails it** |
| M5, 5 changes of prior | 1.017 | 275 | 0 | 0 | 0.76 | | 3 need the repeat; **1 fails it** |
| M5 with heavy tails, repeat | 1.018 | 169 | 0 | 0 | 0.48 | Skewness of slopes | **Fails** |
| M5 with a shared visit term | 1.004 | 738 | 0 | 0 | 0.82 | Skewness of slopes | Meets the rule; core checks fail |
| M6, 4 fits | 1.035 | 110 | 0 | 0 | 0.84 | Eye slope SD | **All fail** |
| GRAPE, 14 posterior fits | 1.007 | 561 | 0 | 0 | 0.86 | | **All meet the rule** |

Both pass every **core** predictive check, so they may be interpreted. Both fail most **shape** checks:

| Property of the data | Observed | M3 replicates, median | M4 replicates, median |
|---|---|---|---|
| Skewness of eyes' levels | −1.62 | −0.01 | −0.06 |
| Skewness of eyes' slopes | −0.42 | 0.01, **fails** | −0.38, passes |
| Slowest and fastest slopes: 1st percentile | −2.17 | −1.72, **fails** | −1.94, passes |
| Residual SD, mild eyes | 1.26 | 1.82 | 1.83 |
| Residual SD, damaged eyes | 2.23 | 1.82 | 1.83 |
| Kurtosis of residuals | 8.3 | 0.1 | 0.1 |
| Same-day correlation of the two eyes | 0.45 | 0.00 | 0.00 |

**M4 repairs the shape of the slopes and nothing else.** Noise is still wrong in both models. The correlation of 0.45 comes from per-eye least-squares residuals, so it is not the 0.36 of Phase 2.

## 11. Agreement of frequentist and Bayesian M3

| Quantity | `lme4` | Stan, posterior mean | Difference |
|---|---|---|---|
| **Mean slope, dB/year** | −0.1398 | −0.1399 | **−0.0001** (limit 0.02) |
| Mean level, dB | −6.937 | −6.940 | −0.003 |
| Patient SDs, level and slope | 4.020; 0.433 | 4.017; 0.432 | −0.003; −0.001 |
| Eye SDs, level and slope | 3.627; 0.183 | 3.633; 0.184 | 0.007; 0.001 |
| Correlations, patient and eye | 0.007; 0.117 | 0.010; 0.116 | 0.002; −0.001 |
| Noise SD, dB | 1.819 | 1.820 | 0.001 |
| Forecast error (MAE); CRPS, dB | 1.608; 1.239 | 1.608; 1.239 | 0.000; 0.000 |

Forecasts of single eyes differ by at most 0.012 dB. **Including parameter uncertainty changes nothing here,** because 1,423 patients fix the population parameters well. No prior was adjusted.

## 12. Slope distribution under M4

These are model quantities for development patients. They are not observed or recovered true rates.

| Quantity, 95% credible interval | M3 | M4 |
|---|---|---|
| Mean slope, dB/year | −0.140 (−0.173 to −0.108) | −0.169 (−0.201 to −0.136) |
| SD of eye slopes, dB/year | 0.470 (0.435 to 0.503) | 0.455 (0.415 to 0.496) |
| `λ`, dB/year | 0 by definition | **0.376 (0.326 to 0.423)** |
| Skewness of eye slopes | 0 by definition | −1.14 (−1.44 to −0.79) |
| Share of eyes faster than −1 dB/year | 3.4% (2.3% to 4.5%) | **5.1% (3.9% to 6.4%)** |

- **The data support skewed slopes.** `λ` is far from zero, and most of the variation between patients moves into the skewed part.
- **This rests on normal noise.** A failed fit with heavy-tailed noise suggests that extreme exams supply part of the skew (section 17).
- **The mean slope depends on the model.** M4 gives 0.03 dB/year faster loss than M3, almost two posterior SDs. A likely reason is that a normal curve treats the long tail of fast eyes as partly noise. We did not test this. Neither value is a treatment-free rate.
- The Gaussian patient slope SD and the patient correlation are poorly determined in M4 (section 16).

## 13. Development forecasting

752 patients and 1,301 eyes, the same eyes, folds and permitted histories as in Phase 2. **These are internal cross-validation results. H2 remains unconfirmed.**

| Own eye, 3 or more exams | M3 | M4 | Gain of M4 (95% bootstrap interval) |
|---|---|---|---|
| **CRPS, dB** | 1.239 | 1.237 | **0.003 (−0.009 to 0.017)** |
| Mean absolute error, dB | 1.608 | 1.623 | −0.014 (−0.031 to 0.005) |
| RMSE, dB | 2.434 | 2.438 | |
| Bias, dB | 0.077 | 0.041 | |
| Pinball loss at the 5th percentile, dB | 0.325 | 0.320 | 0.006 (0.000 to 0.013) |
| 95th percentile of absolute errors, dB | 4.72 | 4.79 | |

The two other fold assignments give gains of 0.002 (−0.010 to 0.017) and 0.003 (−0.010 to 0.019).

- **A better slope distribution did not give clearly better forecasts.** The gain is about a twentieth of the 0.05 dB threshold, and the interval stays below that threshold.
- **Subgroups point both ways** and were not adjusted for multiplicity. M4 was better between −12 and −6 dB (0.031, −0.006 to 0.078) and worse at −12 dB or below (−0.039, −0.072 to −0.007). We draw no conclusion from them.
- **With 4 exams or more** the gain was 0.014 (0.004 to 0.024); with 5 or more it was −0.012 (−0.035 to 0.008). The patients differ between these tasks, so the rows cannot be compared with each other.
- **Adding the other eye's history made both models slightly worse:** −0.009 (−0.022 to 0.004) for M3 and −0.022 (−0.044 to −0.003) for M4. Both models leave out the shared same-day error.
- **Expected power of H2.** If the true gain is 0.05 dB, the protected run would detect it with probability above 0.99. If it is what we saw here, the probability is about 0.05 or less. A null result is therefore likely, and we say so before the run.

## 14. Predictive calibration

| Coverage of forecast intervals | 50% | 80% | 95% |
|---|---|---|---|
| M3 | 67% | 87% | 95% |
| M4 | 65% | 87% | 95% |

The 95% level is right on average and wrong within groups. Coverage is **98% in mild eyes and 90% in eyes at −6 dB or worse**, for both models. Intervals are about 9.4 dB wide in every group, because the models assume constant noise. Intervals for mild eyes are too wide, and those for damaged eyes too narrow.

## 15. Uncertainty of individual progression rates

**On development patients,** after a median of 2.3 years and usually three exams, the 95% credible interval of one eye's slope is 1.7 dB/year wide under M3 and 1.5 under M4. It includes zero for 98% of eyes. Fewer than 1% of eyes reach a probability above one half of losing more than 1 dB/year. With more than 3 years of history the width falls to 1.4 and 1.2. True rates are unknown, so these numbers cannot be checked in patients.

**On synthetic data,** where the true slopes are known:

| Skewed slopes, 5% fastest eyes | Bias, dB/year | RMSE | Coverage of 95% interval |
|---|---|---|---|
| Line per eye | 0.00 | 0.60 | 92% |
| M3, `lme4` | +0.63 | 0.74 | 47% |
| M3, Stan | +0.63 | 0.74 | 48% |
| M4, Stan | +0.51 | 0.68 | 72% |

- **Models pull the fastest eyes strongly toward the average.** Their intervals are right on average over all eyes (94%) and far too optimistic for the eyes that matter most.
- M4 reduces this but does not remove it. With normal slopes it offers no advantage.
- Over all eyes, shrinkage halves the error: 0.32 against 0.61 for a line per eye.
- Eyes faster than −1 dB/year are ranked almost equally well by every method (area under the curve 0.92). M4 finds 37% of them at a probability of one half, against 30% for M3.

## 16. Prior sensitivity

Every prior scale was doubled and halved, and the correlation prior was made flat and tighter: 11 changes, 22 refits. **All met the convergence rule.**

| Quantity | Main priors | Range over all changed priors |
|---|---|---|
| Mean slope, M3 / M4, dB/year | −0.140 / −0.169 | −0.140 to −0.140 / −0.170 to −0.169 |
| `λ`, dB/year | 0.376 | 0.374 to 0.378 |
| SD of eye slopes, M3 / M4 | 0.470 / 0.455 | 0.468 to 0.471 / 0.454 to 0.455 |
| Share faster than −1 dB/year, M3 / M4 | 3.4% / 5.1% | 3.3% to 3.4% / 5.1% |
| Patient correlation of level and slope, M4 | −0.32 | **−0.36 to −0.28** |

- With 1,423 patients the data dominate every quantity that we interpret.
- **The patient correlation in M4 is weakly identified.** Its interval runs from about −0.86 to −0.07 with a flat prior. We do not interpret it.
- **The forecast comparison does not depend on the priors.** With every scale doubled the gain of M4 is 0.003 dB (−0.010 to 0.017), and with every scale halved 0.003 (−0.009 to 0.017).

**M5, on the 300 patients of the timing test.** Doubling and halving the scales of the first-exam shift and of the noise trend changes the mean slope only between −0.189 and −0.182 dB/year, `λ` between 0.286 and 0.299, and the first-exam shift between 0.371 and 0.384 dB. The noise trend moves most, from 0.99 to 1.11, and stays inside its interval. **One of the five fits missed the convergence rule after its repeat** (noise trend scale doubled, R-hat 1.011).

## 17. M5 and M6

**M5: completed, exploratory, and not validated.** The first attempt on all development patients missed the convergence rule (R-hat 1.03, ESS 206, 43 minutes). The one planned repeat met it (R-hat 1.006, ESS 445, no divergences, 111 minutes). That is not enough for interpretation:

- M5 failed simulation-based calibration, because 14.5% of its fits were flagged (section 8).
- It fails one **core** predictive check: replicated residuals have an SD of 2.20 dB, and the real ones 1.77.

| Quantity | M3 | M4 | M5 (not validated) |
|---|---|---|---|
| Mean slope, dB/year | −0.140 (−0.173 to −0.108) | −0.169 (−0.201 to −0.136) | −0.194 (−0.222 to −0.166) |
| SD of eye slopes, dB/year | 0.470 | 0.455 | 0.322 (0.293 to 0.353) |
| Share faster than −1 dB/year | 3.4% | 5.1% | 2.4% (1.6 to 3.5) |
| Patient correlation of level and slope | 0.01 | −0.32 | 0.11 (−0.17 to 0.35) |

- **Noise depends strongly on damage.** The fitted SD is 0.5 dB at a level of 0 dB, 1.9 at −7, 3.4 at −15 and 1.9 at −25. The peak is overstated: in damaged eyes, replicates have a residual SD of 3.2 dB against 2.2 observed.
- **First retained exam:** 0.39 dB worse than the later trend (0.32 to 0.47). That direction fits a learning effect. The data do not say whether an exam was the first in a patient's life, so other causes remain possible.
- **The spread of slopes depends on the noise model.** M5 gives a smaller SD and half the share of fast eyes that M4 gives, because it assigns more of the variation in damaged eyes to noise. No share of "fast progressors" from these data should be quoted without its model.

**M5's own intervals are too narrow.** Among the ten training groups of 300 patients, the main noise parameter ranges from 1.08 to 1.45, a spread of 0.12. Each fit claims an SD of about 0.05. A likely reason is the heavy tails of the residuals, which M5 does not model. This comparison was made after seeing the results (post hoc).

**Extensions of M5.** Both were fitted once to 300 patients, for exploration only.

- **Student-t errors: failed.** R-hat was 1.018 and ESS 169 after the repeat, so its numbers are not results. The attempt still gives a warning: with heavy-tailed noise allowed (about 3 degrees of freedom), the interval of `λ` widened to 0.03 to 0.33 and that of the skewness reached zero. **Part of the evidence for skewed slopes may therefore come from extreme exams.** This stays unresolved.
- **A noise term shared by both eyes on one day: converged** (R-hat 1.004, ESS 738). The shared SD is 0.93 dB (0.84 to 1.01), beside 1.38 dB of separate noise at a level of −7 dB. Replicates then show a same-day correlation of 0.27, against 0.43 in the data and none without the term. The model fails two core checks and is not interpreted further.

**M5 as a forecaster.** M5 and M4 were each trained on the same 300 patients per fold and scored on all 1,301 eyes. Five of ten M5 folds missed the convergence rule at the first attempt. Four met it on the repeat. **Fold 6 did not** (ESS 385 against 400) and is kept in the scores.

| Own eye, 3 or more exams | M4, 300 patients | M5, 300 patients | Gain of M5 (95% bootstrap interval) |
|---|---|---|---|
| CRPS, dB | 1.237 | 1.224 | 0.014 (−0.013 to 0.039) |
| Mean absolute error, dB | 1.630 | 1.661 | −0.030 (−0.063 to 0.004) |
| Pinball loss at the 5th percentile, dB | 0.319 | 0.302 | 0.017 (0.002 to 0.033) |

| Coverage of 95% intervals (mean width) by baseline level | M4 | M5 |
|---|---|---|
| −6 to −2 dB | 98% (9.2 dB) | 93% (6.5 dB) |
| −12 to −6 dB | 91% (9.4 dB) | 93% (11.0 dB) |
| −12 dB or worse | 90% (9.6 dB) | 96% (14.0 dB) |

- **Letting noise depend on damage evens out the coverage across severity.** Its cost and gain nearly cancel in the overall score. CRPS improves in the mildest eyes (0.056, 0.037 to 0.074) and is not clearly different in the others.
- M5 is not better at the typical forecast, and it overpredicts by 0.16 dB on average.
- **Training on 300 patients costs M4 almost nothing** compared with all patients (−0.001 dB of CRPS, −0.009 to 0.007), so the reduced design is a fair stand-in.
- This is an exploratory comparison of an unvalidated model. It does not enter H2.

**M6: tested for feasibility, failed, and deferred.** The model describes the sensitivity of each of 52 locations and treats values at 0 dB as censored. It was fitted to 60 random development patients with at least five exams (104 eyes, 39,312 values), and to one synthetic data set of similar size, each with and without censoring.

| Data | Censoring | R-hat, worst | ESS, lowest | Minutes | Weakest parameter |
|---|---|---|---|---|---|
| Synthetic | Yes | 1.014 | 299 | 5 | Eye slope SD |
| Synthetic | No | 1.015 | 536 | 5 | Patient level SD |
| Development | Yes | 1.035 | 110 | 8 | Eye slope SD |
| Development | No | 1.012 | 265 | 7 | Eye slope SD |

- **All four fits miss the convergence rule**, so we report no pointwise result as a finding. The parameter values are kept in `pointwise_parameters.csv`, marked as failed.
- In the synthetic data the interval of the mean slope contained the truth, with and without censoring. One data set shows that the program runs and is not grossly wrong, no more.
- 9.1% of the real values are at the floor, so censoring may matter. A validated M6 needs longer chains, calibration in simulation, and a spatial correlation between locations. That is beyond this phase.
- Only 60 patients were used. The numbers cannot be compared with those of the other models.

## 18. GRAPE with a regularised covariance (exploratory, association only)

**Completed.** Same 128 patients, 237 eyes and measurements as Phase 4A; same three estimands. The slopes' covariance has priors, so no fit ends at a boundary. All 14 posterior fits met the convergence rule (R-hat at most 1.007, no divergences).

Difference in slope of mean sensitivity, dB/year, per 10 µm thicker baseline RNFL:

| Estimand | Phase 4A estimate (95% **confidence** interval) | Bayesian posterior mean (95% **credible** interval) |
|---|---|---|
| Equal true baseline sensitivity (primary) | 0.178 (0.063 to 0.307) | 0.165 (0.055 to 0.276) |
| Equal age and IOP only | 0.067 (−0.021 to 0.161) | 0.068 (−0.028 to 0.161) |
| Later exams, equal observed baseline | 0.140 (0.028 to 0.252) | 0.140 (0.010 to 0.263) |

The two kinds of interval answer different questions. They are shown side by side to compare size, not to be pooled or to confirm each other: both use the same patients.

- **The estimates do not depend on the covariance prior.** Over six changes of prior, the primary estimate ranges from 0.154 to 0.168, the second from 0.066 to 0.070 and the third from 0.132 to 0.143. No interval changes its sign.
- **Priors alone say nothing about the association:** without data, the primary estimate has a 95% range of −1.10 to 1.21.
- **What the data determine.** With all exams the slope SDs are informed by the data: 0.68 dB/year between patients (0.46 to 0.89) and 0.47 between eyes (0.24 to 0.69). The correlation of level and slope between eyes of one patient is not: its interval is −0.45 to 0.22. With later exams only, the patient slope SD runs from 0.10 to 0.82, so zero spread is nearly compatible with the data. This is why the frequentist fits were singular.
- **Regularisation removes the singular fits. It does not add information.** Convergence here does not show that the covariance is identified.
- **Recovery on 500 synthetic data sets of the same design,** where the true primary association is zero: 95% coverage is 95% to 96% for all three estimands. Of the matching `lme4` fits 26% are singular, and no Bayesian fit has a divergence. The primary estimate has a **small bias of 0.012 dB/year** (Monte Carlo SE 0.002), where `lme4` has none (−0.001). The prior pulls the correlation of level and slope towards zero, and so pulls the primary estimate towards the second one. In the real data that direction is down, which fits 0.165 against 0.178. The other two estimands show no material bias.
- We therefore keep the Phase 4A estimate as the main one. The Bayesian model gives steadier fits at the price of a small bias.

**The conclusion of Phase 4A stands unchanged:** the association is suggestive, depends on which question is asked, and is statistically unstable. It is not causal, and it says nothing about repeated OCT.

## 19. Failed, unresolved and deferred

| Item | Status | What happened |
|---|---|---|
| M5, first full fit | **Failed**, repeated once as planned | R-hat 1.03, ESS 206; the repeat converged |
| M5, calibration in simulation | **Failed** | 29 of 200 fits flagged. M5 stays exploratory |
| M5, noise of damaged eyes | **Failed check** | Replicates have a residual SD of 3.2 dB, data 2.2 |
| M5, fold 6 of the forecasts | **Failed** after its repeat | ESS 385 against 400; kept in the scores and marked |
| M5, prior sensitivity with a doubled noise-trend scale | **Failed** after its repeat | R-hat 1.011 against 1.01 |
| M6 | **Failed, deferred** | All four fits missed the rule (section 17) |
| Shared visit effect | **Converged, fails core checks** | It explains part of the same-day correlation (section 17) |
| Student-t errors | **Failed** after its repeat | R-hat 1.018, ESS 169 |
| Student-t forecasts in cross-validation | **Deferred** | Ten more folds of the slowest model, for a question outside the plan |
| Correlation of level and slope between patients | **Unresolved** | It is −0.32 in M4 and 0.11 in M5, and wide in both |
| Cause of the skewed slopes | **Unresolved** | Real fast progression, curved decline and noise in damaged eyes are not separable here |
| Informative visit timing | Documented only | No model in this phase corrects it |

## 20. Statistical limitations

- **One clinic, people who returned, no diagnosis and no treatment data.** Nothing here describes glaucoma patients in general or untreated progression.
- **The noise model of M3 and M4 is wrong,** as Phase 2 showed: noise grows with damage, has heavy tails, and is shared by the two eyes on one day. This affects interval coverage by severity and may affect the slope distribution.
- **A credible interval is conditional on its model.** M3 and M4 give mean slopes 0.03 dB/year apart, with intervals that hardly know of each other.
- **Skewed slopes and other causes of a long tail cannot be fully separated.** Curved decline, surgery and informative visits could each produce a similar picture.
- **Exam times are assumed to carry no information** given the modelled outcomes. Phase 2 found shorter waits after worsening. No model here corrects that.
- **The models have no floor,** although the scale has one.
- Bootstrap intervals for forecast differences treat the fitted parameters as fixed, and subgroups were not adjusted for multiplicity.
- The priors and scenarios were written with knowledge of Phase 2.
- Simulation-based calibration covers data drawn from the model. It says nothing about data that break the model.
- Convergence shows that the computation worked. It does not show that a parameter is identified by the data.

## 21. Tests

| Suite | Passed | Failed | Skipped |
|---|---|---|---|
| Python, this machine with R and Stan | 297 | 0 | 0 |
| R, checks | 227 | 0 | 0 |
| GitHub, Windows, macOS, Linux, R, locked R and Stan jobs | See the completion message | | |

New tests cover:

- **Leakage:** changing a future target value or a held-out outcome leaves the forecast identical.
- **Protected data:** the Stan data builder refuses protected patients and mismatched patient and eye numbers.
- **Mathematics:** without skew, forecasts equal the closed form used for `lme4`; conditioning with skew agrees with brute force; importance sampling for M5 agrees with the closed form when noise is even; scores of mixtures agree with large samples.
- **Honest failure:** fits that break the convergence rule are marked, and a sampler that fails is reported.
- **Isolation:** a shortened run cannot write to `results/`.
- **Stan programs:** all compile and run on made-up data on GitHub.

## 22. Plan amendments and deviations

**No amendment.** SAP 1.0 with its one amendment (E1 and E2, Phase 4A) is unchanged, and H2 is tested as planned.

| Difference from the plan's wording | Reason |
|---|---|
| Custom Stan programs in place of `brms` | `brms` cannot integrate out the skewed part or let noise follow the true level. The models are the planned ones |
| Level of the skew, and definition of "acceptable" checks | The plan leaves both open. They were fixed in the specification before any fit |
| M5 trained on 300 patients per fold | The plan's 12-hour rule. M5 is exploratory |

Five changes to the specification after its first version are dated in its section 14, with what had been seen at the time.

## 23. Protected data

- **No protected outcome was opened.** `config/protected_access.yaml` has `authorised: false`, and `governance/` does not exist, so no access was attempted.
- The split hash is unchanged: `7cee8496f378ecd34dd71f2d2de55bc34ce51d2618e112968115359b6776637a`.
- Every step that loads real exams refuses protected patients. A new test found a gap in this guard: a table whose patient and eye numbers disagreed could pass. No real table had this fault. The guard now refuses such tables.
- **H1 and H2 are frozen** in [FROZEN_HYPOTHESES.md](FROZEN_HYPOTHESES.md), commit `9e72e4d`. H3 is not frozen, so the protected run cannot start.

## 24. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| 1 | Prior predictive checks saved before fitting | Met |
| 2 | Interpreted models converge | Met for M3 and M4. M5 is reported and not interpreted |
| 3 | Calibration in simulation without material departure | Met for M3 and M4. **Not met for M5** |
| 4 | M3 slopes agree within 0.02 dB/year | Met: 0.0001 |
| 5 | Prior sensitivity reported | Met |
| 6 | H1 and H2 frozen, protected outcomes unopened | Met |
| 7 | Feasibility documented before full experiments | Met |
| 8 | M4 parameterisation validated | Met |
| 9 | Forecasts carry posterior uncertainty, no leakage | Met |
| 10 | Same observations for compared models | Met |
| 11 | Failed convergence and weak identifiability disclosed | Met, sections 16, 17 and 19 |
| 12 | Existing production results unchanged | Met |
| 13 | Reproducible | Met on one machine; untested on Windows and macOS |
| 14 | No protected outcomes used | Met |
| 15 | No patient-level information committed | Met |

M5 completed but not validated; M6 failed and deferred; GRAPE completed.

## 25. Reproduction commands

```
uv sync
Rscript -e "renv::restore(prompt = FALSE)"
Rscript -e "cmdstanr::install_cmdstan(version = '2.39.0')"      # needs a C++ compiler
uv run ophthastat acquire && uv run ophthastat build             # public data, checked against recorded sums
uv run ophthastat phase2                                         # writes the forecasts that section 11 compares with
uv run ophthastat phase3                                         # all stages, about 11.5 hours on 4 cores
quarto render report/phase3.qmd --output-dir ../docs
```

`--stages` runs single steps, for example `--stages fit tables`. `--scale 0.01` makes a quick trial in `scratch/smoke/` and cannot touch `results/`. `crossval_extensions` is part of the full command but was not run here (section 19).

Settings: `config/bayesian_models.yaml`, specification 3.3. Seeds are in the same file. `results/phase3/manifest.json` gives the commit of each stage, all from committed code.

## 26. Recommended scope of Phase 4B

Phase 4B is **not started and needs separate authorisation**. We suggest:

1. A joint structure-function model on LEI-SFD, which is **synthetic**, against a pooled field-only model, so that a gain from pooling is not mistaken for a gain from OCT.
2. The same after adding correlated and level-dependent noise, because Phase 3 shows both matter.
3. Recovery with zero and non-zero structure-function correlation, and calibration in simulation before any comparison.
4. A time limit from the start: effects should be integrated out wherever possible, since sampling them made M5 about 40 times slower than M4 for the same number of draws (2,600 seconds against 67).
5. No claim about patients. A result on LEI-SFD can only show that a method works on data built to contain the link.

An alternative is Phase 5 first, because the protected run waits for the H3 specification and not for Phase 4B. That order is the owner's choice.
