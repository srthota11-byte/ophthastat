# Power of the protected evaluation

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

Written on 24 December 2026, before any protected outcome was opened. **These are planning estimates from development patients, not protected results.** They change no test. All numbers come from earlier phases: `results/phase2/h1_power.csv`, `results/phase3/h2_projection.csv` and `results/phase5/power.csv`.

**In short:** the evaluation can easily miss real improvements. H1 has a fair chance only if the gains seen in development hold. H2 will probably not be shown. H3 has at most about a 48% chance even if its true effect equals the useful size.

Holm's method compares the smallest of the three p-values with 0.0167, the next with 0.025 and the largest with 0.05. The power of each hypothesis therefore lies between the first and last column below, depending on the other two.

## H1: M3 against both M0 and M1 (323 patients)

| Assumed true gains | Method | p below 0.05 | p below 0.025 | p below 0.0167 |
|---|---|---|---|---|
| 0.10 dB over both | normal | 9.8% | 4.6% | 3.0% |
| 0.10 dB over both | resampled patients | 8.1% | 3.4% | 1.9% |
| As seen in development | normal | 70% | 59% | 53% |
| As seen in development | resampled patients | 74% | 62% | 56% |

- **Both comparisons must succeed.** With true gains of 0.10 dB, the test against M0 alone succeeds 74% of the time and the test against M1 alone only 16%, because errors of single-eye regression vary so much.
- **The two loss differences are not independent.** Their correlation is about −0.27 in development data, so joint success is slightly rarer than independence would give (12%).
- **The two rows differ because the assumptions differ.** The development gain over M1 was far larger than 0.10 dB (mean error 2.31 against 1.61 dB). Development gains are optimistic as planning values.

## H2: M4 against M3 (323 patients)

| Assumed true gain | p below 0.05 | p below 0.0167 |
|---|---|---|
| 0.05 dB, the useful size | more than 99% | 99% |
| 0.003 dB, as seen in development | 5% | 2% |

- The development gain was 0.003 dB (95% interval −0.009 to 0.017). The whole interval lies below the useful size of 0.05 dB.
- H2 will therefore probably end as "Not shown". If a gain is detected, it will probably be too small to matter in practice.

## H3: age, MTD and PSD against the mean slope (205 patients)

| Assumed true R² | Method | p below 0.05 | p below 0.025 | p below 0.0167 |
|---|---|---|---|---|
| 0.038, as seen in development | normal | 30% | 21% | 17% |
| 0.038, as seen in development | resampled patients | 31% | 22% | 17% |
| 0.05, the useful size | normal | 47% | 36% | 31% |
| 0.05, the useful size | resampled patients | 48% | 37% | 32% |

The development R² of 0.038 has a 95% interval of 0.004 to 0.075. It is not an established true value.

## How to read a result that is not significant

It will be reported as "Not shown". It is **not** evidence that the models perform equally, and it is not proof that the predictors hold no information. With this power, a real gain of useful size can be missed.
