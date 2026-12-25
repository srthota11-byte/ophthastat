# Confirmatory result of H1, H2 and H3 (empty template)

**This is a template. The protected evaluation has not been run and is not authorised.** The program fills the table and picks the matching text below. No text is written after the result is known.

## Result

| Hypothesis | Evaluated cohort | Comparator | Loss improvement | 95% interval | Raw p | Holm p | Sign-flip check | Useful size | Statistical conclusion | Practical interpretation | Model status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | to be filled by the run | M0 | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | 0.10 dB | to be filled by the run | to be filled by the run | to be filled by the run |
| H1 | to be filled by the run | M1 | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | 0.10 dB | to be filled by the run | to be filled by the run | to be filled by the run |
| H2 | to be filled by the run | M3 | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | 0.05 dB | to be filled by the run | to be filled by the run | to be filled by the run |
| H3 | to be filled by the run | development mean slope | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run | R² of 0.05 | to be filled by the run | to be filled by the run | to be filled by the run |

95% intervals resample test patients 10,000 times with the development models held fixed. They do not include uncertainty about the models. The decision follows the test, not the interval.

## Interpretation

One of these texts is used for each hypothesis:

- **Not shown.** The evaluation does not show the claimed improvement. This is not evidence that the models perform equally or that there is no predictive information: power was limited (see the power statement).
- **Detectable, too small to matter in practice.** An improvement was detected, but its estimate is below the size the plan calls useful.
- **Supported; practical size uncertain.** An improvement was detected and its estimate reaches the useful size, but the interval includes smaller values. Its practical size stays uncertain.
- **Supported and practically relevant.** An improvement was detected and the whole interval lies above the useful size set in the plan. That threshold is pragmatic and not clinically validated.

- **Sign-flip check disagrees.** The sign-flip check leads to a different decision than the t-test. Both p-values are shown, and under the plan any claim about this hypothesis is weakened.
- **Not evaluable.** The model could not be evaluated under the rule fixed in the plan. The hypothesis stays in the family with p = 1. This says nothing about the size of any effect.

## Shape of the gains (descriptive)

**These numbers test nothing and change no conclusion above.** They were added after a simulation showed that H2's test can be too lenient if gains are skewed the opposite way to development. The decisions were made first. No patient was left out of any result. Definitions and texts were fixed before the run (docs/GAIN_DIAGNOSTICS_SPECIFICATION.md).

| Quantity | H1 against M0 | H1 against M1 | H2 against M3 | H3 against development mean slope |
|---|---|---|---|---|
| Patients | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Skewness | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Asymmetry of the bulk (−1 to 1) | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Asymmetry of the tails (−1 to 1) | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Excess kurtosis | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Median gain | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Patients with a gain above zero | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Number of patients counted as extreme (k) | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Share of the variation from the k most extreme | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Mean without the k largest gains (not a result) | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Mean without the k smallest gains (not a result) | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Fewest patients who carry the whole gain | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| p of the t-test minus p of the sign-flip check | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Break-even loss of one more patient | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| 99th percentile of absolute gains in development | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |
| Shape | to be filled by the run | to be filled by the run | to be filled by the run | to be filled by the run |

One of these texts is used for each comparison:

- **Like development.** The shape resembles development gains. With that shape the test falsely found an improvement in a% of made-up studies; 2.5% is expected for symmetric gains.
- **Like the unfavourable shape.** The shape resembles development gains with their skew reversed. With that shape the test falsely found an improvement in b% of made-up studies; 2.5% is expected for symmetric gains.
- **Mixed.** The shape fits both references. The stress-test warning is neither confirmed nor ruled out.
- **Undetermined.** The shape fits both references. The stress-test warning is neither confirmed nor ruled out.
- **Unlike either.** The simulations did not cover this shape. How well the test holds its error rate here is unknown.

- **If they apply:** Any significant result for this comparison must be quoted together with this rate. The average gain depends on very few patients. One more patient with a loss of a size seen in development would raise the unadjusted p-value above 0.05.

- A sample that looks harmless does not clear the warning. False positives arise when rare large losses exist but none is in the sample.
- The sign-flip check assumes that gains are symmetric around zero if there is no effect. With skewed gains it can err in the same way as the t-test, so agreement between them is weak reassurance.

## Limits

- H1 adds the larger of its two p-values to the family. Holm's method covers H1, H2 and H3 at 0.05. Holm p-values belong to a hypothesis, not to one comparison.
- UWHVF records no diagnosis or treatment. Changes are "under unrecorded care", and no patient is described as having confirmed glaucoma.
- The later slope of H3 is a noisy least-squares estimate, not a true rate.
- The useful sizes are pragmatic and not clinically validated. The result does not show clinical benefit.
