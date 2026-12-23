# Phase 6A specification: core trial simulator

**Version 1.2, 23 December 2026. Version 1.0 was committed before any production run.** Settings are in [`config/trial_scenarios.yaml`](../config/trial_scenarios.yaml), which is the versioned scenario matrix. The [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0, section 13) is unchanged and takes precedence.

**Every treatment effect in this phase is hypothetical.** No simulation shows that a treatment works. Every table and figure carries "Simulated: hypothetical treatment effect."

## Five kinds of numbers, kept apart

| Kind | Where it comes from | Used as |
|---|---|---|
| Observational estimates | UWHVF development patients, Phase 2 | Sensitivity family B. Unrecorded care, no confirmed glaucoma, **not** untreated natural history |
| Literature values | Papers listed below | Family A, the main trial population |
| Hypothetical effects | Chosen by us | Size and form of slowing |
| Synthetic observations | Random numbers | Simulated patients. No real patient is copied or resampled |
| Simulated trial outcomes | This simulator | Type I error, power, bias, sample size |

No protected data are read. The simulator needs only the settings file and published numbers. One optional step uses the Phase 2 development visit pattern to set two noise shares (see Noise); its aggregate output is stored.

## ADEMP summary

| Part | Choice |
|---|---|
| **Aims** | Compare endpoints and analysis methods (S1, S4) and visit schedules (S2) for a two-arm, 1:1 trial. Enrichment (S3) is Phase 6B and is not implemented |
| **Data** | Linear latent decline per patient, changed by a hypothetical effect; noise, schedule, dropout and events as below |
| **Estimands** | Difference between arms in mean MD slope over follow-up, all randomised patients (below) |
| **Methods** | Two-stage slopes; mixed model with time by treatment; event-based; RNFL slope; combined tests |
| **Performance** | Type I error, power, bias, empirical and estimated SE, coverage, wrong-direction results, failed fits, sample size with uncertainty, patient and test burden |

## Estimand

Adults with treated open-angle glaucoma, MD −3 to −18 dB; hypothetical add-on drug against placebo; one study eye. The target is the difference in mean slope over the planned follow-up, where a patient's slope is the least-squares line through the *true* MD course on a uniform fine grid. For straight courses this is the ordinary slope. For delayed onset or surgery it is the average rate over follow-up. It is computed from the data-generating model with the same patients under both arms: exactly for straight courses, otherwise with 200,000 patients.

| Event | Main strategy | Sensitivity |
|---|---|---|
| Stopping the study drug | Treatment policy: all exams kept, effect ends at stopping | Hypothetical: exams after stopping set aside; target is the effect without stopping |
| Surgery | Treatment policy: all exams kept | Exams after surgery set aside; target is the effect without surgery |
| Pressure drug change | Treatment policy; not simulated separately, because the parameters come from cohorts whose care changed over time | None |
| Death | While alive; not simulated in 24 months | None |
| Missed visits, withdrawal | Missing data, **not** a change of estimand | Section Missing data |

## Parameters and sources

### Family A: literature

| Quantity | Value | Source, checked in the full text | Note |
|---|---|---|---|
| Mean true slope | −0.377 dB/year | [Montesano 2024](https://doi.org/10.1167/tvst.13.4.15): exponential mean, 95% CI −0.396 to −0.359 | Treated clinical cohort |
| Shape of slopes | Exponential, all ≤ 0 | Same paper; a gamma shape came out slightly below 1 | Gaussian model there: mean −0.285, SD 0.416 |
| Noise SD | 0.94 dB | Same paper, test-retest | Higher in worse eyes |
| Noise SD, high | 1.97 dB | Same paper, mean residual SE of clinical series | Includes real short-term change |
| Noise SD, middle | 1.50 dB | Our choice between the two (SAP) | |
| Baseline MD | −3 to −18 dB, median −6.44 | Range: SAP. Median: same paper, reproduced with a truncated exponential, scale 5.45 | IQR in the paper reaches outside the trial range |
| Visits | 9 over 24 months | SAP | |
| Dropout | 10% | SAP assumption, not an estimate | |
| Effect | 30% slowing | SAP assumption | Hypothetical |
| Log-gamma slopes | mean −0.377, SD 0.416, shape 1 | [Swaminathan 2022](https://doi.org/10.1167/tvst.11.2.16) supports the shape but does not print its scale and shape values | Values are our choice, matched to the mean and SD above |

### Family B: UWHVF-informed sensitivity

From [`results/phase2/trial_simulation_parameters.json`](../results/phase2/trial_simulation_parameters.json): mean slope −0.140 dB/year (95% interval −0.174 to −0.101), patient slope SD 0.433, eye slope SD 0.183, so 0.470 for one study eye; residual SD 1.82; correlation of the two eyes' true slopes 0.848; intercept and slope essentially uncorrelated. The full covariance matrices are in that file. Median clinic spacing is 1.03 years, hence one scenario with yearly exams.

These values describe a mixed clinic population under unrecorded care. They **do not replace** family A and are never described as untreated progression. The slope SDs are model estimates with noise already removed.

## Data-generating model

For patient *i*, eye *e*, at time *t* in years:

`MD(t) = B + S·t + r·h(t)`, observed as `MD(t) + learning + noise`.

- **B**, baseline: truncated exponential as above. **S**, true yearly slope. B and S are independent, or linked through a normal copula where stated.
- **h(t)**: time spent under an active effect, from onset to stopping of the drug.
- **r**, benefit in dB/year, only in the treated arm:

| Effect form | Benefit r | Meaning of "30%" | Used with |
|---|---|---|---|
| Proportional | 0.30 × max(−S, 0) | Each patient's true decline is 30% slower. **A stable or improving patient is unchanged, never worsened** | Exponential and gamma slopes |
| Shift | 0.30 × \|mean S\| | Everyone gains the same dB/year, equal to 30% of the mean decline | Gaussian and log-gamma slopes, which include positive values |
| Responders | −S with chance 0.30, else 0 | 30% of patients are fully halted | One scenario |

All three give the same mean difference, 0.113 dB/year in family A. "Delayed onset" starts the effect at 6 months. Under the null every benefit is zero and both arms use identical code and distributions.

- **Randomisation** is 1:1 with equal arms. **Two eyes** is a separate sensitivity analysis: both eyes are treated and their true rates and baselines are correlated through a normal copula. The slope correlations given in scenario names are between rates; the settings file holds the matching copula value.
- **Learning**: the first exam is 0.5 dB too low and the deficit halves at each exam. Same in both arms. The size is assumed.
- **Surgery**: 10% overall, more often in true fast progressors (log-odds 1 per 0.377 dB/year), at a uniform time; afterwards the remaining decline is 50% slower in either arm. Assumed values.
- **Visit windows**: each exam after baseline moves by a uniform amount up to 30 days either way.

### Noise

| Model | Definition | Basis |
|---|---|---|
| Gaussian | Constant SD | SAP |
| Severity-dependent | SD follows the shape seen in Phase 2 across six MD bands, rescaled so its root mean square over the trial baseline equals the stated SD | [`residual_checks.csv`](../results/phase2/residual_checks.csv). The SD depends on the **true latent** MD, never on the noisy value, so there is no circularity |
| Heavy tails | t with 5 df, rescaled to the same SD | Phase 2 residuals had heavy tails; 5 is our choice |
| Persistent | Half of the variance is an autocorrelated process, correlation time 2 years | Calibrated, below |
| Shared visit effect | 44% of the variance is common to both eyes on one day | Calibrated, below |

**Calibration.** Phase 2 found a correlation of 0.36 between same-day residuals of the two eyes. That number is *not* a variance share: fitting the model distorts residual correlations, and with no shared noise it would be −0.05. We simulated exams on the development visit pattern with known shares and found the share that returns 0.36: **0.44**. The same method for neighbouring exams of one eye gives 0.44 to 0.64 when a 2-year correlation time is assumed; we use 0.5. Two years was chosen because the correlation did not fade between gaps under one year and gaps of one to two years. See [`noise_calibration.csv`](../results/phase6a/noise_calibration.csv). Both are exploratory. A persistent error cannot be told apart from true curvature in the course.

**No MD floor** is used: within 24 months few eyes in this range could reach one. RNFL has a floor in one scenario.

### Missing data

| Pattern | Mechanism | Class |
|---|---|---|
| None, 10%, 20% | Fixed chance, uniform time over follow-up, all later exams missing | MCAR |
| Observed worsening | Chance of not returning after each visit has log-odds 0.5 per dB of *observed* loss since baseline | MAR |
| Latent progression | Overall chance has log-odds 1.0 per 0.377 dB/year of the patient's *realised true* rate, treatment included | MNAR |
| Intermittent | 10% of single exams after baseline skipped, plus 10% dropout | MCAR |

Intercepts are set by a fixed-seed calibration so that the control arm reaches the stated overall percentage. Patients with fewer than three exams cannot give a slope in the two-stage method; they are counted, and the main estimand is unchanged. They stay in the mixed model.

### Structure and function

MD follows family A. RNFL rates are exponential with mean −0.91 µm/year and a correlation of 0.75 with MD rates ([Montesano 2026](https://doi.org/10.1016/j.ogla.2026.01.010)); noise SD 1.48 µm ([Proudfoot 2021](https://doi.org/10.1001/jamaophthalmol.2021.1812), error variance 2.18); baseline 75 ± 18 µm ([Wu 2019](https://doi.org/10.1038/s41598-019-55345-x)); optional floor 56.7 ± 12.1 µm (Montesano 2026), and an eye that starts at its floor does not thin. Noise of the two tests is independent, or correlated 0.30 as a sensitivity analysis. These endpoints are entirely synthetic. **An RNFL result is never called a clinical benefit, and a combined endpoint is not claimed to improve real trials.**

## Random numbers

Each replicate has its own generator from NumPy's `SeedSequence` with the key (seed, purpose, scenario, patients per arm, replicate). The scenario part is a hash of its name, so adding a scenario changes no other. Purpose separates power, Type I error, rechecks, verification and validation. Workers receive fixed blocks, so the number of workers cannot change a result; a test checks this.

## Statistical analysis for each endpoint

All tests are two-sided at 0.05.

| Endpoint | Method | Details |
|---|---|---|
| MD slope | **A. Two-stage** | Least-squares slope per patient with ≥3 exams at ≥2 distinct times, then Welch's t-test |
| MD slope | **B. Mixed model** | `MD ~ time × arm + (1 + time \| patient)`, REML, residual variance constant, all patients with any exam. Test and interval for time × arm with Satterthwaite df |
| MD slope, two eyes | A and B on the mean of both eyes per visit | Valid because the patient is the unit. Treating eyes as separate patients is run only as a **deliberately wrong** control |
| Event | **C. Log-rank** on time to progression | Progression as published by Wu 2019: a negative least-squares MD slope with two-sided P < 0.05 at two consecutive visits, dated at the second. **Not a clinically validated threshold.** Only where dropout is monotone |
| RNFL slope | A | As for MD, in µm/year |
| Combined, Hochberg | Reject at least one of MD, RNFL: both P ≤ 0.05, or the smaller ≤ 0.025 | Family-wise error under the global null and each partial null |
| Combined, both | Both P ≤ 0.05 | Reported beside Hochberg because the claim differs |
| Combined, joint | Hotelling's T² on the two slopes | Global null only. It does not say which endpoint differs |

The mixed model assumes normal random effects and constant noise. The data often break this. **The data-generating model and the fitted model are separate on purpose**; how well B behaves then is a result.

**Mixed-model fitting.** A Python REML routine fits thousands of trials at once from per-patient sums. It is an approved speed-up only if it matches `lme4` in R on 40 data sets covering balanced, dropout, intermittent, jittered and near-singular cases: estimates and standard errors within 0.0001 dB/year. Fits on the boundary (zero slope variance) are kept and counted as singular. Non-converged fits are kept as **not significant** and counted.

**Unresolved endpoints.** Guided Progression Analysis, pointwise and cluster events and the UKGTS criterion need values at each test location. This simulator produces MD only, so they are **not** implemented and no substitute is offered.

## Order of work and gates

1. **Tests** of every part, including deliberately wrong versions that must be caught.
2. **Parameter recovery**: generated slopes, noise, correlations, severity shape, dropout and events against their settings.
3. **Closed forms**: slope variance on regular and irregular schedules, expected slope, two-group power, known sample sizes. Simulated power must be within 3 Monte Carlo standard errors (MCSE) where the formula applies.
4. **Published design.**
5. **Type I error** in every scenario, **before** power is run.
6. Bias and coverage; power and sample size.

### Type I error rule

Each scenario runs 10,000 null trials at 400 per arm (MCSE 0.22 points at 5%). The base case is also run at 100 per arm and repeated with separate streams.

- A rate from 4.5% to 5.5% passes.
- A rate outside is **flagged** and run once more with 40,000 new trials (MCSE 0.11 points). Both rates are shown. If the second is inside, the row reads "outside once, not confirmed". With about 100 checks, about 2 would fall outside by chance alone.
- A method confirmed outside is flagged in every power table and not compared as if valid.
- No method is adjusted after seeing these results. Any correction would need new streams and an entry below.

### Performance measures and precision

| Measure | Replicates | Worst-case MCSE |
|---|---|---|
| Type I error | 10,000 (40,000 on recheck) | 0.22 (0.11) points |
| Bias, SE ratio, coverage | 10,000 at 400 per arm | About 1% of the SE; 0.22 points |
| Power, each size | 2,000 | 1.1 points |

Intervals for proportions are Wilson intervals. Failed fits are always in the denominator.

### Sample-size search

1. A closed form gives a planning size for 80% power, allowing for expected dropout.
2. Trials are simulated at 0.55, 0.75, 0.9, 1.0, 1.15, 1.35, 1.6, 2.0, 2.6 and 3.4 times that size, 2,000 each, with separate streams.
3. Probit(power) is fitted as a line in √n by maximum likelihood to the sizes with simulated power from 30% to 98.5%, and solved for 80% and 90%. The 95% interval comes from 2,000 parametric bootstrap draws.
4. At the size found for 80% with the mixed model, 2,000 new trials check the power. A check more than 3 MCSE from 80% is reported as a failure of the search.
5. If a target lies outside the simulated range, the table says so and gives no number.

Sizes are reported per arm and in total, rounded up to 5, with intervals. They are planning approximations under stated assumptions, not enrolment requirements.

### Burden

For each design the tables show together: patients randomised, planned exams, expected completed exams, duration and power. Patients screened are not modelled in this phase, because no selection is applied, and the tables say so. Fewer patients is not the same as less burden.

## Published results

| Source | What is checked | Status before running |
|---|---|---|
| [Proudfoot 2021](https://doi.org/10.1001/jamaophthalmol.2021.1812) | 12 detectable differences and 3 sample sizes for MD and RNFL, two eyes per patient. Closed form and simulation | **Main reproduction.** All variance inputs are printed. The 3 sample sizes need a schedule that the paper only implies (quarterly for 2 years) |
| ACTRN12622000414718 (nicotinamide trial) | 180 per group | Partial: the number of repeated fields per visit is not given. Results are bracketed for 1, 2 and 3, and none is chosen to fit |
| Wu 2019 and Montesano 2026, combined endpoint | How much a combined endpoint saves | Partial: neither gives all inputs. We test whether the published *single-endpoint* sizes and an assumed correlation of the two test statistics predict the published *combined* size |
| Wu 2018 and 2019, same eyes in both arms | Whether reusing the same eyes in both simulated arms lowers the size found | Exploratory. Their residuals and slopes are not public |

## Documented exploratory extensions

These are not in SAP section 13. They were added here before any run, they are not confirmatory, and the SAP file is unchanged: gamma slope shapes; severity noise with a baseline-slope correlation; heavy-tailed, persistent and shared-visit noise in trials; MAR and intermittent missing data; extra schedules (5 clustered, all 18-month variants except 9 even, UKGTS timing, visit windows, yearly exams); UWHVF variants; weaker or no correlation of structural and functional rates; the matched-arms check. In the settings file they have `status: extension`.

**Deviations from the SAP: none planned.** Later ones are logged at the end of this file.

## Computing plan

Python generates and analyses the data in arrays; R with `lme4` is the reference for the mixed model. Free software only, no cloud services, on a 4-core machine with 16 GB. The plan is about 1 million null trials and 1.5 million others. A benchmark of a single scenario comes first. If the full run would exceed 6 hours, scenarios are not dropped silently: the change is logged here. Replicate-level synthetic results stay in `artifacts/`, outside Git. Runtime, memory and failed fits are recorded in `results/phase6a/`.

## Change log

| Date | Change | Reason | Results seen |
|---|---|---|---|
| 2026-12-23 | Version 1.0 | First version | None. Closed-form planning numbers and the noise calibration only |
| 2026-12-23 | Version 1.1: three larger sizes in the search grid, and the fit limited to power from 30% to 98.5% | While the code was being written, speed checks with 250 trials per scenario showed that the two-stage and event methods need larger trials than the closed form suggests. The first grid would have left them without a size | Speed checks only, from other random streams. No Type I error result |
| 2026-12-23 | Version 1.2: closed forms use the mean of the two arms' slope variances; a proportional effect also narrows the spread of rates in the treated arm. Values without a size say whether the size lies below or above the simulated range | A software run with 2.5% of the trials showed simulated power slightly but consistently above the closed form for exponential slopes only. The formula, not the simulator, was wrong. No design, method, threshold or trial generator was changed | Yes: a run with 2.5% of the trials (250 null and 50 power trials per scenario) through all stages, to test the software. The seed was then changed, so the full run uses new random streams |
