# Phase 4B report: do repeated RNFL scans help forecast the visual field?

26 December 2026. **Synthetic data only, not clinical evidence.** Tables and figures: [PHASE_4B_RESULTS.md](PHASE_4B_RESULTS.md), generated from `results/phase4b/`. Rules: [specification](PHASE_4B_SPECIFICATION.md), committed before the run. Brackets are 95% intervals. For invented cohorts they are Monte Carlo intervals; for LEI-SFD they resample its synthetic people.

## 1. Executive summary

**Adding scans to a pooled field model brings nothing measurable on LEI-SFD, and little in invented cohorts.** On LEI-SFD, forecasts 1.5 years ahead change by −0.004 dB (−0.010 to 0.002), slightly for the worse. In invented cohorts the gain follows the strength of the link: −0.003 dB without a link, 0.004 at a correlation of 0.4 and 0.019 at 0.7. The plan's smallest useful gain is 0.10 dB, which even perfect knowledge of the model could not reach in these settings.

**Pooling patients is what helps.** The pooled field-only model beats a line per eye by 0.20 dB (0.15 to 0.24) on LEI-SFD. Comparing the joint model with separate lines would have credited the scans with that gain.

A: a line for each eye. B: pooled model, fields only. C: pooled joint model, fields and scans. **The question is C against B.** Gains are in mean absolute error (MAE), averaged over histories of 3, 5 and 7 visits; above zero favours C.

| Question | Answer |
|---|---|
| 1. Does C recover known structure-function relationships? | **Yes, if its assumptions hold.** Correlations of 0, 0.2, 0.4 and 0.7 are estimated as 0.002, 0.202, 0.402 and 0.699, with 94% to 96% coverage. **No, if noise lasts between visits:** 0.4 becomes 0.26, and 0 becomes 0.18 if the lasting noise is shared |
| 2. Does it avoid false gains with no useful relationship? | **Yes.** In all four zero-link controls C is slightly worse than B. With shared noise it gains up to 0.007 dB without any link between the rates, no more than theory allows |
| 3. Does it beat B when a relationship exists? | **Barely.** By 0.004 dB at 0.4 and 0.019 dB at 0.7. At 0.2 it is worse. LEI-SFD, true correlation 0.42, shows no gain |
| 4. Does the gain survive correlated or severity-dependent error? | **Mostly not under shared noise:** −0.003 dB at a link of 0.4. It stays, equally small, when field noise grows with damage (0.003) |
| 5. How does it depend on the number of observations? | None with 3 visits, 0.005 with 5 and 0.007 with 7 at a link of 0.4. Scans do not replace fields |
| 6. What is weakly identified? | How the variation divides between patients and eyes; the link when rates hardly differ; lasting noise against true change |
| 7. Where does the joint model fail? | Lasting noise, above all when shared; skewed rates (intervals of the spread); an RNFL floor (RNFL rate); small cohorts with weak links (it adds error) |

These statements describe the simulated mechanisms only. They do not show whether OCT helps real patients.

## 2. Completion commit and CI status

Private repository [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`.

| Commit | Content |
|---|---|
| `6f682df` | Phase 7 closed; checksums of all accepted results listed |
| `6ba1d4e` | Specification, settings, code and tests, **before the production run**, which used this commit |
| `ceb7194` | **Completion commit**: results, reports and updated documents |

**GitHub Actions ran no test.** All six jobs for `ceb7194` were marked failed within seconds, with the message that recent account payments have failed or the spending limit needs to be increased. No billing setting was touched. The tests in section 15 ran locally on Linux only.

## 3. Phase 7 closure

Closed first: [closure](PHASE_7_CLOSURE.md). Phase 7 is recorded as conditionally accepted at documentation-review level, completion commit `59ee489`. All 319 accepted result files are listed with checksums, and a test compares them.

## 4. The synthetic data and their origin

- **Source:** LEI-SFD at commit `65e41aad`, 14 files, all matching their recorded SHA-256. The files were not changed. See [data sources](DATA_SOURCES.md).
- **Content:** 114 synthetic people, 162 eyes, 10 visits half a year apart, fields and RNFL scans at each visit, and the noise-free truth. Four files with progression and four stable ones differ in field error.
- **Truth of the progressing eyes:** field rate −0.26 dB/year (SD 0.33, skewness −3.5); RNFL rate −0.63 µm/year (SD 0.85). The rates correlate at 0.42, but at only 0.18 by rank: a few fast eyes carry much of the link.
- **It favours the joint model.** Its makers started from eyes with a structure-function relationship and gave fields and scans independent errors. A gain here would say little about patients; the absence of one says that a built-in link is not enough.
- **Not pooled** with UWHVF or GRAPE, and no real patient record was read.

Invented cohorts of the same size (114 people, 162 eyes) add what LEI-SFD can't: a known link of any strength, and other kinds of noise. Their settings are assumptions, not clinical measurements.

## 5. Models

| | A | B | C |
|---|---|---|---|
| Fields | Yes | Yes | Yes |
| Scans | No | No | Yes |
| Pools people | No | Yes | Yes |
| Random level and rate | | Patient and eye | Patient and eye, field and RNFL together |
| Noise | Independent | Independent | Independent between visits; field and scan of one visit may correlate |

B and C are fitted by restricted maximum likelihood without priors, on the same training people, and forecast the same held-out visits. Known truth is used only to score. The "link" is the correlation between the field rate and the RNFL rate. The code agrees with R's `nlme` on 15 estimates (largest difference 0.0003).

## 6. Parameter recovery

25 scenarios, 1,000 cohorts each. **338 of 372 checks were met and 34 flagged**; every flagged one is in the results, section 2.

| Link in model C | Known | Mean estimate | Coverage of 95% intervals | Verdict |
|---|---:|---:|---:|---|
| No link | 0 | 0.002 | 94.4% | met |
| Weak, moderate, strong | 0.2, 0.4, 0.7 | 0.202, 0.402, 0.699 | 94% to 96% | met |
| Shared noise, link 0 and 0.4 | 0, 0.4 | −0.001, 0.399 | About 95% | met |
| Lasting noise, not shared | 0.4 | 0.257 | 57.5% | **flagged** |
| Shared lasting noise, no link | 0 | 0.175 | 47.5% | **flagged** |
| Skewed rates | 0.4 | 0.402 | 88.5% | **flagged** |
| Rates hardly differ | 0.4 | 0.312 | 97.3%, median width 1.18 | **flagged** |

On LEI-SFD (few field errors) the estimate is 0.37 (0.20 to 0.52) against a true 0.42.

## 7. Zero-link controls

**All four controls without shared information were met.** C was slightly worse than B in each, for MAE and CRPS, at both targets. This is the price of estimating parameters that bring nothing.

| Control | Gain 1.5 years ahead, dB | Gain at the last visit, dB | False alarms for a link |
|---|---:|---:|---:|
| No link | −0.0029 (−0.0031 to −0.0026) | −0.0052 (−0.0057 to −0.0047) | 5.6% |
| Scans on other days | −0.0025 (−0.0028 to −0.0023) | −0.0046 (−0.0051 to −0.0042) | 5.4% |
| Skewed rates | −0.0025 (−0.0027 to −0.0022) | −0.0048 (−0.0052 to −0.0043) | 4.8% |
| 500 people | −0.0006 (−0.0007 to −0.0005) | −0.0012 (−0.0014 to −0.0010) | 5.9% |
| LEI-SFD, scans dealt out again, 200 deals | −0.0010 (−0.0013 to −0.0008) | −0.0014 (−0.0019 to −0.0009) | |

**Three further controls share something other than the rates:** visit noise, lasting noise, or the starting levels. There C gains 0.002 to 0.008 dB, within what theory allows, because a scan then tells how wrong that day's field was, or how healthy the eye is. Such a gain is not evidence that the two *rates* are linked.

**Lasting shared noise fools the joint model.** In 52.5% of cohorts without any link it reports one. If the model leaves out correlated noise, ordinary shared noise also does so, in 33.2%.

## 8. Functional forecasts

LEI-SFD, held-out synthetic people, 1.5 years ahead:

| File | MAE of A, dB | B | C | Coverage of 95% intervals, C |
|---|---:|---:|---:|---:|
| Few field errors | 0.618 | 0.421 | 0.425 | 95.4% |
| Few field errors, one visit shifted by 2 dB | 1.137 | 0.694 | 0.704 | 93.0% |
| More field errors | 0.782 | 0.516 | 0.513 | 95.5% |
| More field errors, one visit shifted by 2 dB | 1.294 | 0.723 | 0.726 | 93.7% |

B and C both pull fast eyes toward the average: the rate of the fastest tenth is underestimated by about 0.3 dB/year or more. A has much less of this bias but larger errors overall. RMSE, CRPS, bias, interval width and detection of fast eyes are in the results, section 4. So are the four stable files, where B and C do not differ either.

## 9. Joint against pooled field-only

| Data | 1.5 years ahead, dB | Last visit, dB |
|---|---:|---:|
| LEI-SFD, few field errors | −0.004 (−0.010 to 0.002) | −0.001 (−0.013 to 0.011) |
| LEI-SFD, few errors, one shifted visit | −0.010 (−0.023 to 0.003) | −0.001 (−0.021 to 0.021) |
| LEI-SFD, more field errors | 0.003 (−0.008 to 0.014) | 0.009 (−0.008 to 0.026) |
| LEI-SFD, more errors, one shifted visit | −0.003 (−0.013 to 0.007) | −0.011 (−0.027 to 0.005) |

All eight intervals include zero. With 114 people this does not prove that the gain is exactly zero, but every interval lies well below 0.10 dB.

The other two comparisons show why the baseline matters. On the first file, B beats A by 0.197 dB (0.151 to 0.243) and C beats A by 0.193 dB (0.146 to 0.239). Both come from pooling.

## 10. Strength of the link

| True correlation of the rates | Gain, 1.5 years ahead, dB | Best possible | Gain, last visit, dB | Lower squared error of the rate |
|---:|---:|---:|---:|---:|
| 0 | −0.0029 | 0 | −0.0052 | −2.0% |
| 0.2 | −0.0012 | 0.0015 | −0.0028 | −1.0% |
| 0.4 | 0.0038 | 0.0063 | 0.0045 | 2.0% |
| 0.7 | 0.0189 | 0.0207 | 0.0262 | 10.9% |

"Best possible" is the gain with every parameter known. With 114 people, C begins to pay between 0.2 and 0.4. With 500 people the gain at 0.4 rises to 0.0059, close to the limit.

The benefit is clearer for the hidden rate than for the next exam, because most forecast error is noise of that exam. At 0.7, C finds 44% of the fastest tenth of eyes against 40% for B.

## 11. Measurement noise

Invented cohorts, link 0.4, 1.5 years ahead (0.0038 dB with independent noise):

| Noise | Gain, dB | Reading |
|---|---:|---|
| Shared by field and scan of one visit | −0.0027 | The link is still found (0.399), but the shared noise cancels its use for forecasting |
| Lasting, not shared | 0.0047 | Similar gain, but the link is underestimated |
| Lasting and shared | −0.0005 | No gain. The link looks nearly right (0.43) only because two errors offset each other |
| Field noise grows with damage | 0.0030 | Slightly smaller |
| RNFL floor at 65 µm | 0.0025 | Slightly smaller |
| Quiet fields; noisy fields | 0.0022; 0.0023 | Smaller |
| Noisy scans (5 µm) | −0.0006 | No gain |

With noise added to LEI-SFD, shared noise gives C 0.007 dB (0.002 to 0.013) for the small size and 0.011 (0.003 to 0.021) for the large one. For shared lasting noise the figures are 0.001 (−0.002 to 0.004) and 0.007 (0.005 to 0.010). These gains appear only once the errors are shared, so they reflect **shared error, not shared progression**. Added independent noise gives none. Whether shared error helps or hurts C depends on its size against the biological link: in the invented cohorts with a link of 0.4 the two cancel.

Lasting noise also lowers the coverage of 95% forecast intervals to 87% to 88% for A, B and C alike.

## 12. Number of observations (secondary, exploratory)

| Visits in the history | Gain at link 0.4, dB | Gain at link 0.7, dB |
|---:|---:|---:|
| 3 | −0.0001 (−0.0005 to 0.0004) | 0.0042 |
| 5 | 0.0047 (0.0041 to 0.0054) | 0.0210 |
| 7 | 0.0068 (0.0060 to 0.0075) | 0.0315 |

More visits help C more, not less: a change in RNFL must itself be measured before it can inform.

**Scans do not replace fields.** With four fields instead of seven, B loses 0.057 dB. Seven scans give back 0.008 dB of it at a link of 0.4 and 0.037 at 0.7. On LEI-SFD they give back nothing (−0.001). Two scans keep two thirds to three quarters of the small gain of seven. This says nothing about costs or the size of a trial.

## 13. Failures and weak identification

- **Patient or eye:** the split of the variation between patients and their eyes often lies on the boundary: 11% of cohorts without a link, 47% with a strong one, 70% with noisy fields. Their sum, used for the link and forecasts, is well estimated in those settings.
- **Rates that hardly differ:** the link cannot be estimated (98% on the boundary). The same holds in the four stable files, whose link has no true value and whose intervals span nearly everything.
- **Lasting noise looks like progression.** The spread of field rates comes out as 0.45 in place of 0.35 dB/year and noise a third too small, in B as well as C. Data at half-yearly visits don't warn of this unless the model is changed.
- **Skewed rates:** average estimates hold, but 95% intervals for the spread of rates cover only 64% to 73%.
- **RNFL floor:** the mean RNFL rate looks 0.10 µm/year slower than it is.
- **Convergence:** C failed in at most 1 of 1,000 cohorts per scenario. Without the noise term it failed in up to 20 of 1,000. On LEI-SFD, C converged in all but 1 of its 4,800 fits. Failed fits stay in the averages.

No model was enlarged or rescued after these failures. A joint model with lasting noise was not attempted.

## 14. Computing

| Item | Value |
|---|---|
| Production run | 38 minutes, 4 cores, one attempt |
| One invented cohort, all models | 0.27 to 0.79 s |
| Memory | At most about 2 GB for the main process and 0.2 GB for each worker. The specification expected under 0.5 GB per process, which the main process exceeded |
| GPU, paid services | None |

## 15. Tests

| Suite, on Linux | Passed | Failed | Skipped |
|---|---:|---:|---:|
| Python, methods and checks | 501 | 0 | 0 |
| Python, end-to-end trial runs of Phases 2 to 7 and the rehearsal on made-up data | 39 | 0 | 0 |
| `report --check`, numbers of the integrated report | 0 problems | | |

During development one test failed because it imported an error class from the wrong module; the test was corrected before the production run. The separate R test suite was not run again, since the R package did not change.

New tests cover the exact likelihood gradient, agreement with a direct calculation, recovery, the zero-link case, patient-separated folds, equal eligible visits for all models, failures that stay in the tables, labels, and the ban on reading real patient files.

## 16. Protected evaluation

Untouched. No protected file was opened; the access log still has one granted entry. The gate refuses a second run. Checksums of the confirmatory files equal those of the Phase C1 closure. H1, H2 and H3 stand as reported.

## 17. Acceptance criteria

All 16 are met, 4B.6 with flagged scenarios and 4B.16 on Linux only: [acceptance criteria](ACCEPTANCE_CRITERIA.md#phase-4b).

## 18. Commands

```
uv sync
uv run ophthastat acquire      # downloads LEI-SFD and checks it
uv run ophthastat phase4b      # about 40 minutes on 4 cores; needs R with nlme
quarto render report/phase4b.qmd --output-dir ../docs
uv run pytest tests/python/test_joint_model.py tests/python/test_phase4b.py
```

`--scale 0.02` makes a short trial run in `scratch/smoke/`, which can't replace these results. Windows and macOS are untested.

## 19. Limitations

- **Nothing here is clinical evidence.** The question about real patients stays open: no open dataset has repeated scans and fields.
- Forecasts use one number per field and one per scan. Local patterns, which might carry more, were not studied.
- Straight lines are assumed. A delay between RNFL loss and field loss was not simulated.
- Noise sizes, the shared fraction and how long noise lasts are assumptions.
- LEI-SFD has one set of 114 people; its intervals do not cover the choices of its makers.
- All scenarios share random numbers, so they are comparable but not independent.
- **What was seen beforehand** is listed in the specification, section 9: one test fit, the theoretical gains, and trial runs with 2% of the repeats. The theory already suggested gains far below 0.10 dB.
- In the control with scans on other days, correlated noise is fixed at zero because no visit has both measurements. It is therefore not counted as recovered.

## 20. Recommended next step: Phase 9

Not started; it needs authorisation. It would:

1. Write the final integrated report. Phase 4B should be one short section: a synthetic method check with a mostly null result.
2. Update the earlier documents that lack the protected result, keeping the initial report as it is.
3. Check every number and reference against its file.
4. Rebuild everything on a second machine, which would also test Windows or macOS.

No new modelling is recommended before that report.
