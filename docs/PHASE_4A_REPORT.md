# Phase 4A report: baseline RNFL and later visual field change in GRAPE

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

23 December 2026. **An observational association study. It shows no cause, and repeated OCT in patients was not analysed, because GRAPE measured RNFL once.** All tables and figures are in [PHASE_4A_RESULTS.md](PHASE_4A_RESULTS.md), which is generated from `results/phase4a/`. Brackets are 95% intervals.

## 1. Executive summary

- **At equal baseline sensitivity, eyes with thinner baseline RNFL lost sensitivity faster.** For each 10 µm of thicker RNFL, the yearly change in mean sensitivity was higher by **0.178 dB/year (0.063 to 0.307)**. This is the primary estimand.
- **The planned alternative adjustment agrees:** 0.140 (0.028 to 0.252).
- **Without adjusting for baseline sensitivity, the result is inconclusive:** 0.067 (−0.021 to 0.161). This does not show that there is no association.
- **The size is uncertain.** The primary interval includes values below and well above the reference size of 0.10 that was set before fitting. That size is not clinically validated.
- **Both adjusted estimates are "unstable" under the plan's rule,** because more than 5% of bootstrap refits were singular. We had expected this at GRAPE's size and said so before fitting.
- **The planned method failed its synthetic check and was amended before any real fit.** The change does not affect the main estimate: that fit was not singular, so both versions give the same number.
- Leaving out eyes near the RNFL floor, imputing missing RNFL, adding angle-closure eyes, or treating unseen locations differently changed the primary estimate by less than 0.01.

## 2. Phase 6A closure

Phase 6A was conditionally accepted on 23 December 2026 after a review of the documentation. Its specification, scenarios, results, manifests, original and repeated Type I checks, unresolved endpoint dispute and failed reproductions are unchanged, and no experiment was rerun. Five questions are recorded for later in the [roadmap](IMPLEMENTATION_ROADMAP.md) and were not started: combined endpoints when only one responds; clustered exams with persistent noise and curved progression; informative dropout and other estimators; dropout that differs between arms; and sample-size intervals that cover simulation error only.

## 3. Repository, commits and CI

The repository is **private**: [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`.

| Commit | Content | CI |
|---|---|---|
| `1269633` | Phase 6A completion | Passed, all 5 jobs |
| `f7c8495` | Phase 4A specification 1.0, settings, precision | **Failed**: four lines of code were too long. No test failed. Fixed in the next commit |
| `8af2bdd` | Models and tests; ran the recovery and imputation checks | Passed |
| `9e87694` | Plan amendment 1; ran the interval check | Passed |
| `38ac6c0` | Validation results; **code that fitted GRAPE** | Passed |
| `f577f96` | Post hoc recovery check | No run of its own; pushed together with the next commit |
| `484f798` | Results, report and registers | Passed, all 5 jobs |
| Later | Wording of this report only | [Actions page](https://github.com/srthota11-byte/ophthastat/actions) |

## 4. GRAPE cohort

| Set | Patients / eyes / exams |
|---|---|
| **E1 main:** open-angle glaucoma with baseline RNFL | **128 / 237 / 1,021** |
| E1, RNFL above 60 µm | 115 / 201 / 864 |
| E1, angle-closure eyes added | 132 / 244 / 1,052 |
| E2 and imputation: all open-angle eyes | 139 / 254 / 1,078 |

All sizes match the plan. Median follow-up is 2.4 years, with 3 to 9 exams per eye. 109 patients contribute both eyes, whose RNFL correlates 0.70. Mean age is 41 years, which is young for glaucoma. "Open-angle" is GRAPE's own label; its criteria cannot be checked here.

## 5. Outcome and units

The outcome is **mean sensitivity in dB**, from Octopus 900 G1 fields with 59 locations. It is **not** MD or MTD, has no age correction, and was not combined with UWHVF. Locations recorded as "not seen" count as 0 dB; they are censored values, not missing ones. Every estimate is in dB/year for each 10 µm of thicker RNFL. **Positive means slower loss with thicker RNFL.**

## 6. E1 estimands

| Estimand | Question | Holds fixed |
|---|---|---|
| **β\*, primary** | Do eyes with the same **true** baseline sensitivity but different RNFL decline at different rates? | Age, IOP, true baseline sensitivity |
| **b3** | The same, whatever the baseline sensitivity | Age, IOP |
| **Later exams** | As β\*, using the **observed** first exam and only later outcomes | Age, IOP, observed baseline sensitivity |

β\* = b3 − γ·b1. Here b1 is the baseline structure-function link, and γ says how decline goes with true baseline level.

## 7. Models

Linear mixed models in `lme4`, fitted by REML in continuous time. Fixed effects are RNFL, age and IOP, each with its product with time. Patients and eyes within patients both have random intercepts and slopes, with correlation. There was no variable selection. Details are in the [specification](PHASE_4A_SPECIFICATION.md).

## 8. Precision before fitting

The assumed base case gave an SE of 0.036 for b3 and 78% power at 0.10 dB/year. An association of 0.05 could not be separated from zero. **This was too optimistic.** The slopes in GRAPE vary more than assumed (total SD 0.86 and not 0.45 dB/year). The SE turned out as 0.046 for b3 and 0.063 for β\*.

## 9. Synthetic recovery

There were 12 scenarios of 2,000 data sets (300 for the largest) on GRAPE's visit times, with random outcomes and RNFL.

| β\* in the acceptance scenario, truth 0 | Bias | In Monte Carlo SEs | Verdict |
|---|---|---|---|
| After the plan's simplification order | +0.0192 | 16.5 | **Failed** |
| Full structure, kept even if singular | +0.0011 | 1.1 | **Passed** |

- **Why the plan's version failed.** In 29% of data sets the full fit is singular. The plan then removes the link between level and slope, which is what β\* needs, so β\* turns into b3.
- **Where the full structure is still biased:** noise that grows with damage (−0.005), an RNFL floor (+0.004) and very small slope variance (+0.003). These are small beside an SE of 0.06.
- **Failures:** none of the fits failed to converge.
- **Post hoc check.** The GRAPE fit has a negative γ, which no planned scenario had. With settings like the real fit, the method recovers β\* within 0.004, and it does not create an association where there is none.
- **The later-exams estimate** has no exact target. It sits 0.000 to 0.007 above its approximate formula in the planned scenarios, and 0.011 to 0.015 above it in the GRAPE-like ones.

## 10. Main E1 results

| Estimand | Estimate | 95% interval |
|---|---|---|
| **β\*: equal true baseline (primary)** | **+0.178** | **+0.063 to +0.307** |
| b3: equal age and IOP only | +0.067 | −0.021 to +0.161 |
| Later exams: equal observed baseline | +0.140 | +0.028 to +0.252 |
| Supplement: no adjustment | +0.066 | −0.013 to +0.151 |

![The three estimands](../results/phase4a/figures/estimands.png)

**Dependence on the adjustment.** β\* and the later-exams estimate have the same sign and differ by 0.038, less than one SE of β\* (0.063). The plan's rule therefore does **not** label the result as dependent on the adjustment method. The rule compares only those two. Whether to adjust for baseline at all does matter, as b3 shows.

**Stability.** 28.6% of β\* refits and 89.5% of later-exams refits were singular, against a limit of 5%. β\* is therefore labelled **unstable**, and the plan turns to the later-exams estimate to describe the adjusted association. That estimate is itself singular.

## 11. E2, exploratory

All 254 open-angle eyes. Corneal thickness per 30 µm, IOP per 5 mmHg.

| Predictor | β\* | b3 | Later exams |
|---|---|---|---|
| Corneal thickness | +0.181 (+0.036 to +0.331) | +0.141 (−0.015 to +0.295) | +0.118 (−0.064 to +0.286) |
| IOP | −0.133 (−0.262 to +0.074) | −0.126 (−0.261 to +0.084) | −0.113 (−0.302 to +0.048) |

The signs agree across methods, but only one of six intervals excludes zero, and nothing is corrected for looking at several. These results suggest questions. They are not findings.

## 12. Patient-level uncertainty

Intervals come from 10,000 resamples of patients (2,000 in the sensitivity analyses). Both eyes and all visits of a patient stay together, and each copy counts as a new patient. No refit failed in the main cohort. In synthetic checks the interval for β\* covered the truth in 92% to 93% of 250 data sets, and that for b3 in 90% to 96%. **The intervals may be slightly too narrow.**

## 13. Missing RNFL

17 of 254 open-angle eyes have no RNFL, and 11 patients have none in either eye. Twenty imputed data sets gave β\* **+0.179 (+0.054 to +0.305)**, b3 +0.070 (−0.021 to +0.162) and later exams +0.134 (+0.023 to +0.246). The imputation showed no trend over its 20 rounds. Missing values account for under 2% of the variance. This assumes that RNFL is missing at random given everything modelled, which cannot be checked.

## 14. RNFL floor

Removing the 36 eyes at or below 60 µm (26 patients, 13 of whom leave entirely) raises mean RNFL from 80 to 84 µm and mean baseline sensitivity from 20.9 to 22.0 dB. β\* is **+0.172 (+0.037 to +0.285)**, b3 +0.071 (−0.071 to +0.172) and later exams +0.176 (+0.034 to +0.309). Eyes at the floor do not drive the result. No other limit was tried, and 60 µm is not claimed to be a universal floor.

## 15. Diagnostics

- **Residuals have heavy tails** (excess kurtosis 5.1). A post hoc simulation with heavy tails gave a bias of 0.004.
- **Noise is larger in damaged eyes:** 1.50 dB in the lowest quarter of baseline sensitivity, 1.00 to 1.11 elsewhere. The model assumes equal noise.
- **No single patient drives the result.** Leaving out any one keeps every sign; β\* stays between 0.153 and 0.189.
- **The straight line should not be read at its ends.** At the thickest RNFL it implies improving fields, which is more likely learning, noise or a wrong shape than recovery.

## 16. Convergence and failures

All 16 point-estimate fits converged at the first attempt, and 9 were singular: all eight later-exams fits and the one above 60 µm. In the bootstrap, 3 of 2,000 refits failed in one sensitivity analysis. The interval check ran as a separate stage, because its first process would have reached the machine's time limit. It used the same seeds.

## 17. Interpretation

- **What can be said.** Among open-angle eyes in this one dataset, thinner baseline RNFL went with faster later loss of sensitivity when eyes with equal baseline sensitivity are compared.
- **Why adjustment matters so much.** Eyes with thicker RNFL started 1.9 dB higher per 10 µm, and eyes that started higher declined faster. The two effects partly hide each other in b3. Of the 0.178, 0.111 comes from this adjustment.
- **Why eyes that started higher declined faster is unknown.** Damaged eyes have less left to lose, the dB scale is not linear, and sicker eyes may be treated harder. β\* inherits this uncertainty.
- **What cannot be said.** RNFL thinning causes field loss; repeated OCT helps forecasting; a combined endpoint is valid; the result holds in other clinics or for all glaucoma; any treatment works; or GRAPE confirms anything about UWHVF.

## 18. Tests

**244 Python tests passed, none failed and none were skipped. 150 R checks passed.** The full suite was run on the final code, with R and the real data present.

They show that RNFL comes only from the first visit, only mean sensitivity can be the outcome, resampling keeps both eyes and all visits, known values are recovered, only the planned covariates enter, missing and censored values stay apart, imputation matches a numerical calculation, no identifier reaches a result, and real fits stop if the validation has not passed.

## 19. Computing

Four processor cores: recovery 58 minutes, imputation check 28, interval check 79, GRAPE fits 24, post hoc check 5. That is about 3.2 hours. The specification had estimated 2.5.

## 20. Plan amendments and deviations

- **Amendment 1,** in the [plan's log](STATISTICAL_ANALYSIS_PLAN.md#17-amendment-log): β\* uses the full structure even if singular. It affects E1 and E2 only. The problem and the remedy were written down before the simulation, and the change was committed before any real fit. In the main analysis both versions give +0.178, because that fit is not singular. They can differ in the bootstrap and in the analysis above 60 µm.
- **Disclosure.** A baseline table showed first-exam sensitivity by RNFL group before the validation had finished. No later outcome was involved and nothing was changed because of it.
- **Correction.** The specification predicted that an RNFL floor shrinks the estimate. The simulation showed a slight increase.
- **Not run:** the plan's cross-validation for GRAPE concerns predictions, and none is made here. Checks R1 to R6 stay in Phase 7.
- **Post hoc:** one recovery check, labelled wherever it appears.

## 21. Protected UWHVF outcomes

Unopened. The gate says `authorised: false`, there is no access log, and this phase reads no UWHVF table. The tag `sap-v1.0`, the split and `config/study.yaml` are unchanged.

## 22. Acceptance criteria

| | Criterion | Result |
|---|---|---|
| 1 | Three estimands reported together | **Met** |
| 2 | Patient-level bootstrap intervals | **Met** |
| 3 | Synthetic confounding check within tolerance (2 Monte Carlo SEs) | **Met** by the amended estimator (1.1). **The original failed** (16.5) |
| 4 | Results without floor-affected eyes | **Met** |
| 5 | Conclusions are not causal | **Met** |
| 6 | Says that repeated OCT in patients was not analysed | **Met** |
| 7 | Precision assessed before fitting | **Met**; it proved optimistic |
| 8 | Every estimate has a clear estimand | **Met** |
| 9 | Model failures recorded | **Met** |
| 10 | Missing-data limits and sensitivity reported | **Met** |
| 11 | Leakage and statistical tests pass | **Met** |
| 12 | Reproducible from documented commands | **Met** on Linux; not rerun on the owner's computers |
| 13 | Protected outcomes unopened | **Met** |

## 23. Reproduce it

```
uv sync
uv run ophthastat all          # downloads and builds the data
uv run ophthastat phase4a      # about 3.2 hours on 4 cores; needs R
quarto render report/phase4a.qmd --output-dir ../docs
uv run pytest
```

`--stages fit figures` skips the validation, whose committed result still acts as the gate. `--scale 0.01` gives a quick trial. Since the initial report, quick runs write to `scratch/smoke/` and leave these results alone.

## 24. Limitations

- **Observational, small and short:** 128 patients, a median of 2.4 years, one dataset, and no second dataset to confirm the result.
- **Treatment is not recorded.** Doctors may treat eyes with thin RNFL harder, which could hide or distort an association.
- **Other causes are not measured,** such as eye length, disc size, refraction and other disease.
- **RNFL has measurement error,** which usually weakens an association. It also has a floor.
- **Mean sensitivity is not MD.** Normal ageing is part of the decline; age is adjusted for, but normal values are not subtracted.
- **Model assumptions are partly violated:** heavy tails, noise that varies with damage, and straight lines.
- **Visit timing and dropout** are assumed uninformative. This is tested only in Phase 7.

## 25. Recommended scope for the initial integrated report

Not started; it needs separate authorisation.

1. **Forecasting in UWHVF** (Phase 2), labelled as internal development cross-validation.
2. **Baseline RNFL in GRAPE** (Phase 4A): the three estimands side by side, with the stability label and the amendment.
3. **Simulated trials** (Phase 6A), under their own heading and labelled hypothetical.
4. **One methods section** on what the checks caught: the failed estimator here, and the dropout bias in Phase 6A.
5. **A limits page:** no repeated OCT, no treatment data, no confirmatory test yet.

Before it is shared, the references should be checked for retractions. The code licence is needed only for a public release.
