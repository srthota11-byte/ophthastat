# Descriptive robustness diagnostics for the protected run: specification

**Status: written on 2026-12-25, before the code. No protected outcome has been opened for modelling or scoring.** These diagnostics are **post hoc with respect to the analysis plan**: a stress test in Phase C0 prompted them. They were chosen with development and made-up data only. They are fixed before the protected run.

## 1. Why

H2's test had a family-wise error of 7.4% when development gains were given the opposite skew ([rehearsal report](PROTECTED_REHEARSAL_REPORT.md), section 9). Nobody knows whether protected gains will have that shape. The owner kept the planned test and asked for a description of the shape next to the result.

## 2. What these diagnostics may not do

- The planned test, Holm's method, the useful sizes and the four conclusions stay as they are. The program decides them **before** it calculates any diagnostic.
- A diagnostic never changes, replaces or withdraws a decision, and never defines success another way.
- No patient is left out of any reported result. Two diagnostics recalculate a mean without extreme patients. They show influence and are labelled "not a result".
- They test no hypothesis. They authorise no second look at protected data.
- If a diagnostic cannot be calculated, the report says so. The run is released all the same and is not repeated.

## 3. Quantities

Calculated for each of the four comparisons (M3 with M0, M3 with M1, M4 with M3, H3 with the constant). The input is one gain per patient: loss of the comparator minus loss of the model. *n* is the number of patients, and *k* is 1% of *n* rounded up, but at least 3.

| Question | Quantity |
|---|---|
| Skewness | Third standardised moment, and the excess of the fourth |
| Asymmetry of the tails | (Q95 + Q5 − 2 × median) / (Q95 − Q5) |
| Asymmetry of the bulk | The same with Q90 and Q10 |
| Typical patient | Median gain; share of patients with a gain above zero |
| Extreme patients | Share of the total squared deviation from the *k* most extreme patients. Mean without the *k* largest gains, and mean without the *k* smallest (not results) |
| Concentration | Fewest patients, largest gains first, without whom the total gain would be zero or less. Only if the mean gain is positive |
| Test against sign-flip check | Both p-values and their difference |
| Unseen losses | "Break-even loss": how large the loss of **one more patient** would have to be for the unadjusted p-value to rise to 0.05. Only if it is below 0.05 now. Shown beside the 99th percentile of the absolute gains in development patients |

## 4. Does the shape resemble development, or the unfavourable stress test?

**Reference ranges.** For each comparison, 20,000 made-up studies of the protected size are resampled from development gains, and 20,000 from the same gains with their sign reversed ("mirrored"). The central 95% of the skewness and of the bulk asymmetry form the two ranges. They are stored in a file and checksummed before the run.

**Rule.** Each of the two measures lies in the development range only, the mirrored range only, both, or neither.

| Label | When |
|---|---|
| Unlike either | At least one measure lies in neither range |
| Mixed | One lies in the development range only, the other in the mirrored range only |
| Like development | At least one lies in the development range only, none in the mirrored range only |
| Like the unfavourable shape | At least one lies in the mirrored range only, none in the development range only |
| Undetermined | Both measures lie in both ranges |

## 5. Fixed interpretation

The program picks the text. Nobody writes it after seeing the result.

| Label | Text (with the simulated false-positive rates of that comparison) |
|---|---|
| Like development | The shape resembles development gains. With that shape, the test falsely found an improvement in *a*% of made-up studies; 2.5% is expected for symmetric gains |
| Like the unfavourable shape | The shape resembles the mirrored gains. With that shape the rate was *b*%. If *b* is above 2.5, any significant result for this comparison must be quoted together with this rate |
| Mixed, or undetermined | The shape fits both. The stress-test warning is neither confirmed nor ruled out |
| Unlike either | The shape was not covered by the simulations. How well the test holds its error rate here is unknown |

Added in every case:

- "A sample that looks harmless does not clear the warning. False positives arise when rare large losses exist but none is in the sample."
- If the total gain vanishes without *k* or fewer patients: "The average gain depends on very few patients."
- If the break-even loss is no larger than the development 99th percentile: "One more patient with a loss of a size seen in development would raise the unadjusted p-value above 0.05."
- "The sign-flip check assumes that gains are symmetric around zero if there is no effect. With skewed gains it can err in the same way as the t-test, so agreement between them is weak reassurance."

A result that is not significant stays "Not shown", whatever the diagnostics say.

## 6. What was tried before this was written

Resampled development gains and their mirror images, protected sample sizes, 20,000 made-up studies (3,000 for the two slow methods).

**Which measures tell the two shapes apart.** Skewness does for H1. For H2 it is weak (area under the ROC curve 0.78), because one or two patients decide its value. Bulk asymmetry at Q10 and Q90 separates the shapes well for H2 and H3. So the rule uses both.

**Other procedures.** None protects H2, so **no supplementary test or interval is added**:

| False improvement in H2, mirrored shape (2.5% wanted) | Rate |
|---|---|
| Planned t-test | 7.7% |
| Sign-flip check | 8.8% |
| Skewness-adjusted t-test (Johnson) | 11.0% |
| Bootstrap-t interval | 11.9% |

The two skewness corrections do worse, because the rare losses that cause the problem are missing from the sample.

These numbers come from an exploratory script. The validation below repeats them with committed code.

## 7. Validation, on development and made-up data only

1. The decisions, p-values, gains and intervals of every rehearsal scenario equal those without diagnostics, also when a diagnostic fails on purpose.
2. A separate R program gives the same quantities within 10⁻⁶ (relative).
3. For each comparison, the wrong label ("like development" for mirrored gains, or the reverse) appears in at most 5% of made-up studies.
4. Reported, with no pass mark: how often each label appears for development, mirrored and normal gains, and among false positives alone. If false positives often carry a harmless label, the report says so.
5. The rates of section 6 are repeated.

## 8. Is an amendment to the analysis plan needed?

**No, in our reading.** The plan fixes the tests and conclusions, and none changes. Its section 11 already allows other quantities as estimates without claims of significance. These are recorded here and in the [execution specification](PROTECTED_EVALUATION_SPECIFICATION.md) instead. The owner may still want an entry in the amendment log. The [readiness report](PROTECTED_EXECUTION_READINESS.md) holds a proposed text for that. It has not been entered.

## 9. Validation results (added 25 December 2026)

Sections 1 to 8 are as committed before the code (`2a05859`). The validation ran at `c1c4741` and again, with the same numbers, at the final code `864f1bc`.

| Check of section 7 | Result |
|---|---|
| 1. Decisions unchanged | **Passed.** Every number of the C0 rehearsal is identical in all 16 cases that give a result. With failing diagnostics the decisions are identical too |
| 2. Separate R program | **Passed.** Largest relative difference 8 × 10⁻¹⁴ |
| 3. Opposite label in at most 5% of studies | **Passed.** At most 3.0% (H3); 1.4% for H2 |

**How often each label appears for H2** (20,000 made-up studies without any effect; 1,541 false improvements)

| Label | Development shape | Mirrored shape | Mirrored, false improvements only |
|---|---|---|---|
| Like development | 85.3% | 1.4% | 0.1% |
| Like the unfavourable shape | 1.4% | 85.3% | 76.8% |
| Mixed or undetermined | 8.3% | 8.3% | 12.2% |
| Unlike either | 4.9% | 4.9% | 10.9% |

- **For H2 the label is informative.** A false improvement under the mirrored shape almost never looked harmless.
- **It is weaker for the others.** Under the mirrored shape, 9.8% of false improvements of H1 against M0 looked "like development". For H3 it was 49%, but there the shape costs nothing: 2.6% false improvements.
- **Symmetric gains have no label of their own.** Normal gains count as "Unlike either" in 74% (H1 against M0) and 100% (H1 against M1) of studies, although the t-test is exact for them. So that label means "not covered", not "bad".
- **The references have no effect in them.** A real improvement can change the shape itself, not only the average. The label compares shapes and cannot say why they differ.

**False improvements in studies without effect** (planned test: 20,000 studies, others 3,000 or 20,000; 2.5% wanted)

| Mirrored shape | Planned t-test | Sign-flip check | Skewness-adjusted t-test | Bootstrap-t interval |
|---|---|---|---|---|
| H1 against M0 | 3.7% | 3.8% | 3.2% | 3.4% |
| H1 against M1 | 3.6% | 3.1% | 2.9% | 2.7% |
| H2 | **7.7%** | 8.9% | 11.2% | 12.2% |
| H3 | 2.6% | 2.1% | 3.1% | 2.6% |

This confirms section 6: no alternative helps H2, and none was added. The rates quoted by the program come from the reference file, whose independent draws give 7.4% for H2. The family-wise figure of 7.4% in the rehearsal report is a separate simulation that happens to agree.

Tables: `results/rehearsal/diagnostics_labels.csv`, `diagnostics_tests.csv`.
