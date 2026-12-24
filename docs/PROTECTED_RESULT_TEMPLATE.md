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

## Limits

- H1 adds the larger of its two p-values to the family. Holm's method covers H1, H2 and H3 at 0.05. Holm p-values belong to a hypothesis, not to one comparison.
- UWHVF records no diagnosis or treatment. Changes are "under unrecorded care", and no patient is described as having confirmed glaucoma.
- The later slope of H3 is a noisy least-squares estimate, not a true rate.
- The useful sizes are pragmatic and not clinically validated. The result does not show clinical benefit.
