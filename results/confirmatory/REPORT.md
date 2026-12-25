# Confirmatory result of H1, H2 and H3

Run 20261225T040452182330 at commit `c427c136c2455bd97ddf41af4d14a38f957e1cd0`.

## Result

| Hypothesis | Evaluated cohort | Comparator | Loss improvement | 95% interval | Raw p | Holm p | Sign-flip check | Useful size | Statistical conclusion | Practical interpretation | Model status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | 323 patients, 556 eyes | M0 | 0.1614 dB | 0.0727 to 0.2601 | 0.0009 | 0.0027 | p 0.0003; agrees | 0.10 dB | Significant | Supported; practical size uncertain | evaluated |
| H1 | 323 patients, 556 eyes | M1 | 0.8749 dB | 0.6944 to 1.0647 | < 0.0001 | 0.0027 | p < 0.0001; agrees | 0.10 dB | Significant | Supported; practical size uncertain | evaluated |
| H2 | 323 patients, 556 eyes | M3 | 0.0080 dB | −0.0237 to 0.0474 | 0.6636 | 0.6636 | p 0.7183; agrees | 0.05 dB | Not significant | Not shown | evaluated |
| H3 | 205 patients, 337 eyes | development mean slope | 0.0360 (dB/year)²; R² 0.045 | 0.0016 to 0.0693; R² 0.002 to 0.107 | 0.0407 | 0.0814 | p 0.0368; agrees | R² of 0.05 | Not significant | Not shown | evaluated |

95% intervals resample test patients 10,000 times with the development models held fixed. They do not include uncertainty about the models. The decision follows the test, not the interval.

## Interpretation

**H1: M3 forecasts the next exam with a lower mean absolute error than both M0 and M1.** Supported; practical size uncertain. An improvement was detected and its estimate reaches the useful size, but the interval includes smaller values. Its practical size stays uncertain.

**H2: M4 (skewed slopes) forecasts with a lower CRPS than M3.** Not shown. The evaluation does not show the claimed improvement. This is not evidence that the models perform equally or that there is no predictive information: power was limited (see the power statement).

**H3: Baseline age, MTD and PSD predict the later slope better than the development mean slope.** Not shown. The evaluation does not show the claimed improvement. This is not evidence that the models perform equally or that there is no predictive information: power was limited (see the power statement).

## Shape of the gains (descriptive)

**These numbers test nothing and change no conclusion above.** They were added after a simulation showed that H2's test can be too lenient if gains are skewed the opposite way to development. The decisions were made first. No patient was left out of any result. Definitions and texts were fixed before the run (docs/GAIN_DIAGNOSTICS_SPECIFICATION.md).

| Quantity | H1 against M0 | H1 against M1 | H2 against M3 | H3 against development mean slope |
|---|---|---|---|---|
| Patients | 323 | 323 | 323 | 205 |
| Skewness | 4.50 | 2.12 | 7.81 | −1.25 |
| Asymmetry of the bulk (−1 to 1) | 0.05 | 0.35 | −0.08 | 0.28 |
| Asymmetry of the tails (−1 to 1) | 0.20 | 0.33 | −0.22 | 0.32 |
| Excess kurtosis | 33.6 | 13.0 | 119.9 | 30.2 |
| Median gain | 0.0691 | 0.5449 | 0.0047 | 0.0103 |
| Patients with a gain above zero | 58.5% | 74.0% | 55.7% | 59.0% |
| Number of patients counted as extreme (k) | 4 | 4 | 4 | 3 |
| Share of the variation from the k most extreme | 56.3% | 33.2% | 87.7% | 58.5% |
| Mean without the k largest gains (not a result) | 0.0923 | 0.7752 | −0.0178 | 0.0199 |
| Mean without the k smallest gains (not a result) | 0.1837 | 0.9315 | 0.0235 | 0.0513 |
| Fewest patients who carry the whole gain | 23 | 117 | 1 | 11 |
| p of the t-test minus p of the sign-flip check | 0.0006 | 0.0000 | −0.0547 | 0.0039 |
| Break-even loss of one more patient | 12.596 | 91.453 | not applicable | 0.286 |
| 99th percentile of absolute gains in development | 2.598 | 7.539 | 0.524 | 0.630 |
| Shape | Like development | Like development | Like development | Like development |

**H1 against M0.** The shape resembles development gains. With that shape the test falsely found an improvement in 1.5% of made-up studies; 2.5% is expected for symmetric gains.

**H1 against M1.** The shape resembles development gains. With that shape the test falsely found an improvement in 1.6% of made-up studies; 2.5% is expected for symmetric gains.

**H2 against M3.** The shape resembles development gains. With that shape the test falsely found an improvement in 0.3% of made-up studies; 2.5% is expected for symmetric gains. The average gain depends on very few patients.

**H3 against development mean slope.** The shape resembles development gains. With that shape the test falsely found an improvement in 2.4% of made-up studies; 2.5% is expected for symmetric gains. One more patient with a loss of a size seen in development would raise the unadjusted p-value above 0.05.

- A sample that looks harmless does not clear the warning. False positives arise when rare large losses exist but none is in the sample.
- The sign-flip check assumes that gains are symmetric around zero if there is no effect. With skewed gains it can err in the same way as the t-test, so agreement between them is weak reassurance.

## Limits

- H1 adds the larger of its two p-values to the family. Holm's method covers H1, H2 and H3 at 0.05. Holm p-values belong to a hypothesis, not to one comparison.
- UWHVF records no diagnosis or treatment. Changes are "under unrecorded care", and no patient is described as having confirmed glaucoma.
- The later slope of H3 is a noisy least-squares estimate, not a true rate.
- The useful sizes are pragmatic and not clinically validated. The result does not show clinical benefit.
