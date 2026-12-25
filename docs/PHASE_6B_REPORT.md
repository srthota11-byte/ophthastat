# Phase 6B report: enrichment in simulated glaucoma trials

25 December 2026. **Simulated: hypothetical treatment effect. Nothing here shows that a treatment works, and no size below is an enrolment requirement.** All tables and figures are in [PHASE_6B_RESULTS.md](PHASE_6B_RESULTS.md), which is generated from `results/phase6b/`. Unless stated otherwise: mixed model, 80% power, 30% proportional slowing, 9 exams in 24 months. Brackets are 95% intervals for simulation error only.

## 1. Executive summary

**Enrichment with the prediction accuracy found in Phase 5 makes the randomised trial smaller, but it does not make the whole trial cheaper in examinations.**

| Design | Randomised | Screened | Examinations | Against no enrichment |
|---|---:|---:|---:|---:|
| No enrichment | 910 | 910 | 9,600 | 1.00 |
| Weak score (Phase 5 accuracy), best 50% | 610 | 1,220 | 10,095 | 1.05 |
| Weak score, best 25% | 500 | 2,000 | 12,275 | 1.28 |
| Score without signal, "best" 25% | 900 | 3,600 | 22,094 | 2.30 |
| Worse baseline MD, 25% | 910 | 3,640 | 15,061 | 1.57 |
| 12-month run-in, steepest 25% | 510 | 2,040 | 24,761 | 2.58 |
| 24-month run-in, steepest 25% | 280 | 1,120 | 22,554 | 2.35 |

- **The weak score is an optimistic case.** The protected test did not show that the score predicts progression (H3, Holm p 0.081). The row without signal is an equally valid reading: no smaller trial, and more than twice the examinations.
- **The result depends on how the drug works.** If it gives every patient the same benefit in dB, choosing fast progressors makes the trial 18% **larger**. If fast progressors respond less often, enrolment stays the same. In both cases examinations rise.
- **A clearly better score would help.** Total examinations start to fall when a score explains somewhere between 9% and 15% of true variation. The weak score explains about 8%, and no score with more has been shown here.
- **Run-in selection cuts enrolment most, and costs the most** in examinations and time.
- **The mixed model is not safe when more treated fast progressors leave.** An inactive drug then looks effective in 10% to 13% of trials. Enrichment by a run-in or a weak score makes this slightly worse.
- **Clustered exams kept their advantage** in all conditions tested, with 14% to 32% fewer patients. The gain is smallest with persistent noise.

**A correction is part of this result.** The specification first counted one screening field for the risk score. The Phase 5 score needs two. With one field the same table would show a saving of 14% to 20% in examinations. The correction was made after the results were seen, and it goes against enrichment (section 13).

## 2. Phase C1 closure

Done before Phase 6B began, in commit `a70a0a6`. See the [closure record](PHASE_C1_CLOSURE.md). Execution commit `c427c13`, completion commit `bfb0830`. The five stored checksums match, the approval is recorded as used, and a further run is refused. H1 is supported with uncertain practical size (Holm p 0.0027). H2 (0.6636) and H3 (0.0814) are not shown. "Not shown" is not evidence of no effect. The README now calls M0 the mean of the eye's earlier exams.

## 3. Repository commit and CI status

Private repository [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`.

| Commit | Content |
|---|---|
| `a70a0a6` | Phase C1 closure |
| `234447e` | Specification 1.0, scenario matrix, code and tests, **before any production run**. Made all main results |
| `dd5778e` | Main results recorded; code for post hoc repeats of missed checks |
| `d36b0fc` | Specification 1.2: second screening field counted |
| Later | Report, registers |

**CI: no job has run for any Phase 6B commit.** GitHub reports: "The job was not started because recent account payments have failed or your spending limit needs to be increased." Nothing was bought or changed. Tests passed on Linux in the working environment. Windows and macOS are **not tested** for this code.

## 4. Parameter provenance

| Input | Value | Source |
|---|---|---|
| Trial population, noise, dropout, 30% effect | As Phase 6A | [Phase 6A](PHASE_6A_SPECIFICATION.md) |
| Weak score | Observed R² 0.038, AUROC 0.65 | `results/phase5/enrichment_inputs.json`, development cross-validation |
| More damaged eyes | Observed R² 0.009 | Phase 5, one subgroup |
| Protected result | R² 0.045 | Published aggregate; one labelled sensitivity scenario; nothing tuned to it |
| Moderate, strong, oracle scores | True R² 0.25, 0.50, 1 | Hypothetical. The oracle is not achievable |
| Spread of noise, correlation of score errors between eyes, damage-progression link | See [specification](PHASE_6B_SPECIFICATION.md) | **Assumed** |

No patient-level data of any kind were read. The run manifest records this.

**Observed against true accuracy.** Phase 5 scored predictions against noisy slopes. By our estimate 45% of the variance of those slopes is true variation. An observed R² of 0.038 therefore corresponds to about 0.084 of true variation. This rests on a noise model and is a simulator setting, not a better result for H3.

## 5. Enrichment strategies

No enrichment; worse baseline MD; predicted risk; observed run-in slope over 12 or 24 months; low test-retest variability; random selection as control. Shares enrolled: 10%, 25%, 50%, 75% and 100% of people screened. Patients, not eyes, are enrolled and randomised. Both eyes are screened. The study eye is the one with the higher score, chosen from screening data only.

## 6. Prediction mechanisms

A score is tied to true slopes through a normal copula. The generator was run through a copy of Phase 5's follow-up pattern:

| Score | Observed R², target | Simulated | True R² | AUROC, fast decline |
|---|---:|---:|---:|---:|
| No signal | 0 | 0.000 | 0.000 | 0.50 |
| Damaged eyes | 0.009 | 0.009 | 0.020 | 0.55 |
| **Weak** | 0.038 | 0.039 | 0.085 | 0.60 |
| Protected value | 0.045 | 0.045 | 0.099 | 0.61 |

The simulated AUROC of 0.60 is below Phase 5's 0.65 but inside its interval (0.56 to 0.73). R² was matched, not AUROC.

## 7. Screening and baseline separation

Screening comes first, then selection with a fixed cut-off, then random allocation, then a **new** baseline exam. In simulation, the noise of the last screening exam and of the baseline is uncorrelated, and baseline noise averages zero among the selected. With persistent noise the two share noise by design, as they would a month apart in a clinic.

## 8. Statistical validation

- **91 of 93 checks** were within 3 Monte Carlo standard errors: selection formulas, randomisation, independence of patients, study-eye choice, effect sizes, dropout shares, screened counts and closed-form power.
- **Two missed**, and each was repeated once with new random numbers. Closed-form power: 0.8896 expected, 0.9003 found, 0.8911 on repeat. Slopes of neighbouring patients: covariance −0.0020 found, −0.0004 on repeat. Both repeats are within limits, so chance is the likely reason.
- **24 of 24 comparisons with Phase 6A** agree.
- **144 of 150 sample sizes** were confirmed by new trials. On repeat with 10,000 trials, two of the other six gave 80% to 81% power. Four designs with 25 to 85 patients per arm gave 82% to 85%: **these very small sizes are slightly too large.** All four use the strong or oracle score.

## 9. Negative controls

All passed. Random selection, the score without signal and severity without a link to progression left the mean true slope of the enrolled at −0.375 to −0.378 dB/year, against −0.377 for everyone. The study eye was no faster than its fellow when the score knew nothing. Without a drug effect, tests rejected at the nominal rate, apart from the cases in section 10. Unrelated MD and RNFL are in section 18, and screening reuse in section 15.

## 10. Type I error

Evaluated before power: 10,000 trials for each of 314 combinations of design and method, with 40,000 new trials for any outside 4.5% to 5.5%.

| Method | Within | Outside once, not confirmed | **Flagged** |
|---|---:|---:|---:|
| Two-stage slopes | 145 | 0 | 0 |
| Mixed model | 137 | 4 | **4** |
| Adjusted for leaving time (exploratory) | 23 | 1 | 0 |

The four flags share one condition: 10% of controls and 30% of treated patients leave, mostly true fast progressors. Type I error is 11% without enrichment, 13% with the weak score, 14% with the run-in and 11% with the strong score. A post hoc check showed the direction: nearly all false claims say that the drug **works**, because the treated patients who stay look healthier.

## 11. Statistical power

At 400 patients per arm: 75% without enrichment, 75% with random selection or the score without signal, 74% with worse baseline MD, 94% with the weak score at 25% and 94% with the 12-month run-in. Bias was under 1% and coverage 94.8% to 95.5% in these designs with random dropout.

**This gain is a property of selection, not of a drug.** The enrolled patients decline faster (−0.54 against −0.38 dB/year), so a proportional effect is larger in dB: 0.163 against 0.113. Each strategy has its own population and estimand. The larger effect does not apply to the patients left out.

## 12. Sample-size estimates

Patients per arm:

| Design | 80% power | 90% power |
|---|---:|---:|
| No enrichment | 455 (445 to 460) | 610 (600 to 625) |
| Weak score, 50% | 305 (300 to 310) | 405 (400 to 415) |
| Weak score, 25% | 250 (245 to 255) | 335 (330 to 345) |
| No signal, 25% | 450 (440 to 455) | 595 (585 to 610) |
| 12-month run-in, 25% | 255 (250 to 260) | 340 (335 to 345) |

**The brackets are only computing error. The real uncertainty is far larger.** At 80% power without enrichment:

| Source | Range |
|---|---:|
| Simulation error | 445 to 460 |
| Analysis method, noise and population structure | 450 to 2,285 |
| Trial population parameters | 459 to 1,552 |
| Assumed treatment effect of 20% to 40% | 252 to 985 |
| All inputs together | 327 to 2,600 |

We chose the input ranges, so these are not confidence intervals.

## 13. Screening burden

A share of 25% means about four people screened for each one enrolled. With the weak score this gives 2.2 times as many people screened as without enrichment. Everyone eligible is assumed to take part, which is optimistic. Calendar time for recruitment is not simulated, but at a fixed screening rate it grows with the number screened. No costs are assumed.

**The second field.** Phase 5's score averages the first two fields of each eye. Version 1.0 of the specification counted one. Its count stays in the tables as "one field". The table in section 1 uses two for all scores with Phase 5 accuracy or no signal. If two recent and comparable fields were already in the clinic's records, the burden of screening would be lower. The simulation does not test whether such fields are as good.

## 14. Total examination burden

- **Weak score:** 1.04 to 1.28 times the examinations of a trial without enrichment, for shares of 75% to 25%. At 10% it is 2.12.
- **Over the uncertainty of its accuracy:** 1.05 (0.92 to 1.38) at 50%, and 1.25 (1.03 to 1.93) at 25%. A saving appeared in 25% and 1% of the draws. These shares are not probabilities that enrichment works.
- **Hypothetical moderate score:** 0.83 at 50%, even with two fields.
- **Run-in:** 1.7 to 4.5 times. Counting only one eye in the 12-month run-in at 25% would still give 1.5 times, by arithmetic.
- **Low variability:** if noise differs between patients, enrolling the steadiest 25% cuts enrolment by 28% and takes 2.8 times the examinations.
- **Severity:** no gain when damage and progression are unlinked. When noise grows with damage and the link is weak, enrolling the worst 25% needs 26% **more** patients. With a clear link it needs 15% fewer, and 1.34 times the examinations.

Several designs are undominated: no other needs no more of anything and less of something. They range from 900 randomised with 9,495 examinations in 25 months to 160 randomised with 30,168 in 48 months. Which is best depends on what a patient, an examination and a month are worth, so none is named.

## 15. Regression-to-the-mean effects

Fields that happen to be bad select patients who then "improve".

- **Separate baseline:** the control group's decline is right to within 0.5%.
- **Screening exam reused as baseline:** decline looks 21% too slow when the worst 25% are chosen. With noise of 1.97 dB, it looks 73% to 143% too slow, and controls can seem to improve.
- **Run-in exams kept in the slope:** decline looks 24% to 74% too fast, and the treatment effect is underestimated.
- **No control group:** an inactive drug seems to work in 96% to 100% of studies.
- **Between randomised arms** the error cancels, and Type I error stays near 5%.
- **Persistent noise:** even a separate baseline one month later leaves the control rate 12% too slow. A longer gap would be needed.

## 16. Treatment-effect heterogeneity

Weak score, best 25%, against the same drug without enrichment:

| Assumed effect | Randomised | Examinations, two fields |
|---|---:|---:|
| Proportional, 20% to 50% | 0.53 to 0.56 | 1.24 to 1.31 |
| 30% slowing that starts after 6 months | 0.57 | 1.32 |
| 30% of patients fully halted, unrelated to rate | 0.56 | 1.31 |
| Same benefit for everyone, 0.113 dB/year | **1.18** | 2.75 |
| Halting less likely in fast progressors | 0.97 | 2.27 |

Even the oracle doesn't help in the last two cases. Whether fast progressors respond better is unknown. Assuming a proportional effect assumes much of the benefit of enrichment.

## 17. Informative and differential dropout

The target is all randomised patients, whatever happens afterwards (treatment policy). Dropout is missing data. At 400 per arm, bias as a share of the true effect, and coverage:

| Dropout | Mixed, no enrichment | Mixed, weak 25% | Mixed, run-in 25% | Two-stage, weak 25% |
|---|---:|---:|---:|---:|
| 20% at random | 0%, 95% | 0%, 95% | 0%, 95% | 0%, 95% |
| 20%, after observed worsening | −5%, 95% | −4%, 95% | −5%, 95% | +4%, 95% |
| 20%, true fast progressors | **−28%, 88%** | **−31%, 79%** | **−35%, 74%** | −9%, 94% |
| 10% and 30% by arm, fast progressors | −3%, **false claims 11%** | −8%, **13%** | −10%, **14%** | −3%, 5% |

- **Enriched trials lose more patients.** Where 20% of ordinary controls leave because of fast decline, 27% leave with the weak score, 29% with the run-in and 40% with a strong score.
- **The small bias in the last row is not reassuring.** Two errors happen to cancel at a 30% effect. Without an effect they do not.
- **Two-stage slopes are safer here but less precise.** With 20% random dropout, 400 patients carry the information of about 200 to 220, against 330 to 350 for the mixed model.
- **Adjusting for leaving time** (exploratory) turned the bias to +7% to +9% and left the information of 90 to 110 patients. It assumes a straight-line relation that the data can't confirm. **No method here solves dropout that depends on unseen values without such an assumption.**

## 18. Partial-null multiplicity

Both endpoints are synthetic. A false claim is any untrue statement, tested under 7 truths, 4 correlations and 3 dropout patterns.

- **Hochberg, Holm, and the joint test followed by each endpoint** kept false claims at or below 5.5% in 83 of 84 settings. A large-sample calculation gives 5.0% at most for Hochberg and Holm over correlations from −0.99 to 0.99.
- **One setting failed: 6.1%, and 6.3% on recheck.** MD is fully halted, RNFL is not, and true fast progressors leave. The drug then changes who stays, which biases the RNFL comparison. The fault is in the endpoint's own test. No multiplicity method can repair it, so Holm fails equally.
- **The joint test only says that something responds.** Reading it as proof for both endpoints gave false claims in 22% to 100% of trials when one responded.
- **Requiring both endpoints** is strict when neither responds (0.2% to 2%) but close to 5% when one responds strongly.
- **Holm** cost at most 1.6 points of power against Hochberg and needs no condition on dependence. It is the safer default here.

Control was checked in these settings only.

## 19. Clustered schedule robustness

Same patients, endpoint and number of exams. Mixed model with 9 exams, clustered against even:

| Condition | Ratio of patients |
|---|---:|
| Phase 6A assumptions | 0.70 (0.69 to 0.72) |
| Half of the noise persists between visits | 0.86 (0.84 to 0.88) |
| Effect starts after 6 months | 0.83 (0.81 to 0.85) |
| Fast progressors leave | 0.78 (0.76 to 0.80) |
| Noise grows with damage | 0.71 (0.69 to 0.73) |
| Accelerating, decelerating, sudden loss | 0.72, 0.68, 0.69 |
| Effect starts after 12 months | 0.73 (0.71 to 0.75) |

Clustering was beneficial in 35 of 36 comparisons over both methods and 5 or 9 exams. One was unclear: two-stage slopes, 9 exams, effect after 6 months. None was harmful.

**Fewer patients is not the only criterion.** With an effect delayed by 6 months, the slope underestimates it by 10% with clustering and by 4% without. When fast progressors leave, bias grows from −28% to −33%. The power is then for a biased estimate. Schedules with very few exams at each end, learning effects and missed clusters were not tested.

## 20. Failed methods

Kept in all tables:

1. The mixed model, when more treated fast progressors leave (section 10). Its power there is not a valid advantage.
2. The mixed model's bias and coverage when fast progressors leave (section 17).
3. The leaving-time adjustment: valid tests, but too imprecise to be useful. Its size for 90% power could not be found within the tested range.
4. All named-endpoint procedures in one dropout setting (section 18).
5. On purpose: screening reuse, no control group, no multiplicity correction, joint test read as proof for both.
6. Our own first count of the risk score's screening fields (section 13).

## 21. Computational performance

The main run took 85 minutes on 4 processors, with up to 2.9 GB of memory per process. It made 12.9 million analyses in its three main stages. No fit failed. In 5,631 mixed-model fits the slope variance was at zero; they are kept. Post hoc stages took 4 minutes. No GPU and no paid service.

## 22. Statistical and engineering tests

33 new tests, plus extended output tests. All 432 fast tests and the 6 tests of a complete quick run pass on Linux. The slow run tests of earlier phases were not repeated, because their code did not change. They cover selection without outcomes, separate baselines, controls without signal, closed forms, estimands, dropout, multiplicity procedures, burden counts including the second field, identical results for any number of processes, and quick runs that can't reach production results. The frozen confirmatory files are unchanged, and the checksum of every result outside `results/phase6b/` is the same before and after.

## 23. Scientific limitations

1. All effects are assumed.
2. The base population comes from one treated cohort in which every eye declines and rates are exponential. That gives a selection rule much to find.
3. The weak score's accuracy comes from development data without recorded diagnoses. It may not hold in a trial, and the protected test did not confirm it.
4. The step from observed to true accuracy rests on a noise model. Without it, the weak score needs 1.19 times the examinations at 50% and 1.56 at 25%.
5. There are no refusals, screen failures or learning during a run-in. No one is treated during a run-in, although an ethical trial would treat a fast progressor. A 24-month run-in is a benchmark, not a proposal.
6. In UWHVF-like patients the size falls from 2,830 to 1,260 per arm with the weak score, with about 1.04 times the examinations by arithmetic. That population is under unrecorded care, so this is not a trial plan.
7. The scenarios were fixed before the run, but the second-field count and the repeats came after it. This study is not externally preregistered.

## 24. Acceptance criteria

All 19 are met; four carry a qualification. See [the list](ACCEPTANCE_CRITERIA.md#phase-6b). The qualifications: the mixed model is flagged in four designs; closed-form power agreed in 9 of 10 cases at first and in the tenth on repeat; Windows and macOS are untested; and the owner's review is pending.

## 25. Reproduction commands

```
uv sync
uv run ophthastat phase6b                       # about 90 minutes on 4 processors; needs no data
quarto render report/phase6b.qmd --output-dir ../docs
uv run pytest tests/python/test_enrichment.py tests/python/test_phase6b_run.py
uv run ophthastat phase6b --scale 0.005         # quick check, about a minute; writes to scratch/ only
```

Full runs need committed code. The seed is 20270615. The number of processes does not change results.

## 26. Recommended scope

**Phase 7 (robustness) before Phase 4B.** It bears on conclusions already reported. Suggested scope: analyses R1 to R6 of the plan; dropout that depends on unseen values, with an explicit sensitivity parameter instead of one preferred estimator; and a longer gap between screening and baseline under persistent noise.

**Phase 4B** (synthetic joint model) would test a method on made-up data and would not change any finding so far. It can be small or left out.

Neither has started. Both need the owner's authorisation.
