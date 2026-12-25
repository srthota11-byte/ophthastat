# Phase 6B specification: enrichment and advanced trial simulation

**Version 1.2, 25 December 2026. Version 1.0 was committed before any production run (`234447e`); the change log lists what was added after it.** Settings are in [`config/enrichment_scenarios.yaml`](../config/enrichment_scenarios.yaml), which holds the full scenario matrix. The [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0, section 13) takes precedence over everything here. This study is prespecified inside the project. It is not externally preregistered.

**Every treatment effect is hypothetical.** Every table and figure says "Simulated: hypothetical treatment effect." A result that enrichment does not help is as acceptable as any other.

## 1. Question

Can choosing patients who are likely to progress make a glaucoma trial more efficient, once the people screened and the examinations made before randomisation are counted? A smaller randomised trial is not by itself an efficient one.

## 2. ADEMP

| Part | Choice |
|---|---|
| **Aims** | Compare enrolment strategies on patients screened, patients randomised, examinations and duration. Then: dropout under enrichment, two endpoints when one responds, and clustered schedules outside the Phase 6A assumptions |
| **Data** | Phase 6A's trial population, extended with screening exams, a risk score, selection and nonlinear courses (sections 4 to 7) |
| **Estimands** | Difference between arms in mean MD slope over 24 months, in the patients **enrolled** by each strategy. The same difference in everyone screened is shown beside it (section 8) |
| **Methods** | Mixed model and two-stage slopes, as in Phase 6A. Slopes adjusted for leaving time: exploratory, dropout designs only |
| **Performance** | Type I error, power, bias, coverage, sample size, people screened, examinations before and after randomisation, months per patient |

## 3. What comes from the plan and what is added

| In SAP 1.0, section 13 | Added here as exploratory extension |
|---|---|
| Strategies: none, severity, predicted fast progression, run-in slope, low test-retest variability | Random selection as negative control; 24-month run-in |
| Accuracy of the prediction from development cross-validation, as a range | Moderate, strong and oracle scores; the uncorrected value; the published protected value as context |
| Selection data and trial baseline are separate measurements | Deliberate reuse of screening values, to measure the damage |
| Screened, randomised, tests and duration reported together | Undominated (Pareto) designs, map of the accuracy needed |
| 20%, 30%, 50% slowing; responders; delayed onset; dropout by true slope | Constant effect; response less likely in fast progressors; dropout that differs between arms |
| Clustered schedules | Clustered schedules with persistent noise, curved decline, delayed effects, noise that depends on damage and informative dropout |
| Co-primary with Hochberg; joint test | Holm, closed testing after the joint test, partial nulls |
| 10,000 and 2,000 replicates; band 4.5% to 5.5% | 40,000 fresh replicates for any method outside the band |

Two readings of the plan:

- **"Severity window"** is implemented as a cut-off: the worst 10% to 75% of observed screening MD inside the trial range of −3 to −18 dB.
- **"If H3 shows no useful prediction, that is the accuracy used."** The protected test did not show a useful prediction (R² 0.045, interval 0.002 to 0.107, Holm p 0.081; [record](PHASE_C1_CLOSURE.md)). "Not shown" is not "shown to be zero". So the no-signal score is a result of equal standing, not only a control, and every statement about the weak score must stand beside it. The weak score uses the development value, as the plan and the owner ask.

## 4. Where the numbers come from

| Quantity | Value | Source | Kind |
|---|---|---|---|
| True slopes, noise 0.94 dB, baseline MD, visits, 10% dropout, 30% effect | as Phase 6A | [Phase 6A specification](PHASE_6A_SPECIFICATION.md) | Published values and SAP assumptions |
| Accuracy of the weak score | R² 0.038 (0.004 to 0.075); AUROC 0.65 (0.56 to 0.73) against noisy later slopes | [`enrichment_inputs.json`](../results/phase5/enrichment_inputs.json) | Development cross-validation |
| Accuracy in more damaged eyes | R² 0.009 | [Phase 5 results](PHASE_5_RESULTS.md) | Development; one subgroup of several |
| Protected accuracy | R² 0.045 | Published aggregate only | Context. Not used to tune anything |
| Noise of the later slopes in Phase 5 | Median standard error 0.88, 0.63, 0.39, 0.16 dB/year in four follow-up groups | `results/phase5/reliability.csv` | Development aggregate |
| True slope SD in UWHVF | 0.470 dB/year | Phase 2, model M3 | Model estimate |
| Correlation of two eyes: slopes 0.870 (copula), baseline 0.5 | | Phase 6A | Phase 2 estimate; assumption |
| Correlation of the score's own errors between eyes | 0.5 | None | **Assumption** |
| Spread of noise between patients | SD of log noise 0.35 | None | **Assumption** |
| Damage linked to progression | copula 0.10 and 0.30 | Phase 6A used 0 and 0.30 | **Assumption** |
| Score linked to baseline damage, "linked" populations | 0.30 | The H3 model contains MTD and PSD; rounded | **Assumption** |

No patient-level data are read, protected or not. The simulator needs settings files and published aggregates.

### From observed to true accuracy

Phase 5 measured accuracy against slopes that contain measurement noise. An observed R² of 0.038 is therefore **not** 3.8% of the variance of true progression. With independent noise of variance `v` in the later slopes:

`latent R² = observed R² × (true variance + mean v) / true variance`

The groups above give a share of true variance (reliability) of 0.454, so the weak score explains about 8.4% of true variation. This correction rests on a constant noise model and on the Phase 2 estimate of true spread. Phase 5 warned against dividing its R² by a reliability to report a better model. Here the corrected value is only a generator setting, and three checks surround it:

1. The generator is run through a copy of Phase 5's follow-up pattern and must return the observed R², and an AUROC inside Phase 5's interval.
2. `weak_uncorrected` uses 0.038 as if it were latent. It bounds the effect of the correction from below.
3. `weak_low` and `weak_high` use the limits of the Phase 5 interval.

A score is tied to true slopes by a normal copula. For the skewed literature population the copula value is chosen so that the best use of the score explains the stated share of variance.

## 5. Order of events in each simulated trial

1. **Screen** people one after another. Both eyes get the strategy's screening exams.
2. **Score** each eye from those exams or with the risk score. The study eye is the eye with the higher score. With no enrichment the study eye is fixed in advance.
3. **Select** a person if the score passes a cut-off that was fixed before the trial, from 1,000,000 simulated people, so that the stated share passes. Screening stops when `2n` people are eligible, so the number screened varies.
4. **Randomise** patients 1:1. Allocation is by patient and comes after selection.
5. **New trial baseline exam**, then follow-up. The baseline never reuses a screening exam.
6. **Analyse** all randomised patients.

Selection sees nothing from step 4 or later. With persistent noise, the last screening exam and the baseline share short-term variation, as they would in a clinic one month apart.

| Strategy | Screening exams per eye | Months before baseline | Score |
|---|---|---|---|
| None | 1 | 1 | None |
| Random (control) | 1 | 1 | Random number |
| Worse baseline MD | 1 | 1 | Observed screening MD |
| Predicted fast progression | 1 (**corrected in 1.2:** the Phase 5 score needs 2) | 1 | Risk score with stated accuracy |
| Run-in, 12 months | 5 | 12 | Least-squares slope of the run-in |
| Run-in, 24 months | 9 | 24 | Same |
| Low variability | 4 | 1 | SD of four repeat exams |

Shares enrolled: 10%, 25%, 50%, 75% and 100% of people screened. "100%" still chooses the study eye by score. Everyone eligible takes part, which flatters every strategy equally and is optimistic.

## 6. Accuracy of the risk score

| Name | True variance explained | Status |
|---|---|---|
| none | 0 | Negative control, and the SAP's fallback |
| pessimistic | 0.020 (observed 0.009) | Damaged eyes in Phase 5 |
| weak | 0.084 (observed 0.038) | **The realistic case** |
| moderate, strong | 0.25, 0.50 | Hypothetical. No such score has been shown |
| oracle | 1 | Benchmark. True progression can't be known, so this is not achievable |

## 7. Treatment effects

| Form | Benefit of a treated patient | Same average as the base case? |
|---|---|---|
| Proportional (base, 30%; also 20%, 50%) | A share of their own decline | - |
| Constant | 0.113 dB/year for everyone | Yes, in unselected people |
| Responders | 30% fully halted, unrelated to rate | Yes, in unselected people |
| Responders, fewer among fast progressors | 30% fully halted, odds fall by e per 0.377 dB/year | No, smaller |
| Delayed 6 or 12 months | 30% slowing afterwards | No, smaller |

**A proportional effect favours enrichment by construction**, because fast progressors then gain most in dB. Whether they respond better is unknown. The other forms show what follows if they do not.

## 8. Estimands

For the enrolled patients: the difference in mean rate over 24 months, all randomised, whatever happens after randomisation (treatment policy; no intercurrent events are simulated here). Dropout is missing data, not a change of estimand. A patient's rate is the least-squares line through the true course on a fine grid.

Selection changes the population, so each strategy has its **own** estimand. The effect in everyone screened is reported beside it. A larger effect among enrolled patients is not a larger effect of the drug and does not transfer to the patients left out.

## 9. Counting resources

One examination is one visual field of one eye.

- Screening counts both eyes of everyone screened. The trial counts the study eye.
- Totals are given before randomisation, planned in the trial and completed after dropout.
- Months per patient: screening plus 24. Calendar recruitment time is not simulated; at a fixed screening rate it grows with the number screened.
- Counts only. No costs are assumed.

A design is **undominated** if no other sized design, under the same assumptions, needs no more randomised patients, screened people, total examinations and months, and less of at least one. It is computed twice: among all designs, and among those that could be run today (no moderate, strong or oracle score). No single best design is named, because the weights are not ours to choose.

## 10. Regression to the mean

The same trials are analysed with the separate baseline, with the last screening exam used as baseline, and with run-in exams kept in the slope. Uncontrolled before-and-after comparisons are added. All but the first are wrong on purpose. Reported: error in the control group's rate, bias of the treatment effect, and false claims for an inactive drug. Between randomised arms the reuse error may cancel; the control group's rate is where it should show.

## 11. Dropout

None; 10% and 20% at random; 20% more often after observed worsening; 20% more often in true fast progressors; 10% against 30% between arms, at random and by true rate. Shares refer to unselected controls, so an enriched trial can lose more. Run without enrichment, with a 12-month run-in, and with weak and strong scores. Effective size: patients per arm that would give the same precision without dropout.

The leaving-time adjustment is a simple form of [Wu and Bailey 1989](https://doi.org/10.2307/2531694) (abstract read, full text not available): each arm's slopes are regressed on leaving time and averaged over everyone. It assumes a linear relation that the data can't confirm for early leavers. **No method here solves dropout that depends on unseen values without such an assumption.**

## 12. Two endpoints

MD and RNFL slopes, both synthetic, with Phase 6A's rates and noise. Truths: neither responds; only MD (30% slowing, or fully halted); only RNFL (same); both; unequal. Four correlation patterns, including one strongly opposed. Dropout patterns, including RNFL missing more often.

| Procedure | Claim |
|---|---|
| Hochberg ([1988](https://doi.org/10.1093/biomet/75.4.800)), Holm | A named endpoint |
| Both required (co-primary) | Both endpoints |
| Joint test | Something responds; **no** endpoint is named |
| Joint test, then each at 5% (closed testing) | A named endpoint |
| No correction; joint test read as proof for both | Wrong on purpose |

The family-wise error is the chance of **any** untrue claim, under each truth. Hochberg rests on Simes' inequality, which holds for two-sided tests of two correlated normal statistics ([Sarkar and Chang 1997](https://doi.org/10.1080/01621459.1997.10473682)) but not for every dependence. A numerical table covers correlations from −0.99 to 0.99 and effects up to 10 standard errors. Holm needs no such condition and is the documented alternative. A result that holds under the global null is not taken as control under other truths.

## 13. Clustered schedules

Clustered against even, for 5 and 9 exams over 24 months, with the same patients and endpoint. Conditions: Phase 6A's; persistent noise; noise that grows with damage; accelerating, decelerating and episodic decline; effects delayed 6 and 12 months; informative dropout. All curved courses reach the same true MD at 24 months without treatment. The verdict uses the ratio of sample sizes: beneficial if the 95% Monte Carlo interval lies below 0.95, harmful if it lies above 1.05, otherwise neutral or unclear.

## 14. Order of the run, and its gates

1. **Validation** (table below).
2. **Type I error** of every design, 10,000 replicates at 400 per arm. A method outside 4.5% to 5.5% gets 40,000 fresh replicates. Outside twice: flagged. A flagged method stays in every table with its flag, and its power is not presented as valid.
3. Reuse of screening values, 10,000. Bias and coverage, 10,000.
4. **Power** at ten sizes, 2,000 replicates each; sizes for 80% and 90% from a probit line in the square root of the size, with a bootstrap interval; the 80% size of the mixed model is tested again with 2,000 fresh replicates.
5. Two endpoints, 10,000; 40,000 fresh for a rate above 5.5%.
6. Uncertainty and the map of accuracy needed.

| Check | Must hold |
|---|---|
| Risk scores | Reproduce observed and true R²; AUROC of the weak score inside Phase 5's interval |
| Selection | Mean and SD of enrolled slopes match the normal-theory result |
| Negative controls: random selection, no-signal score, severity without a link, variability | Mean true slope of the enrolled equals everyone's |
| Study eye | No faster than the fellow eye if the score knows nothing |
| Randomisation | True slope and level balanced |
| Separation | Noise of the last screening exam and of the baseline uncorrelated; baseline noise averages zero among the selected |
| Independence | Neighbouring patients' slopes unrelated |
| People screened | Negative binomial mean |
| Effects and courses | MD kept at 24 months as stated |
| Dropout | Stated shares |
| Closed-form power | Within 3 Monte Carlo SE, two-stage slopes without dropout |
| Phase 6A | Same estimate and power in six shared cases |

About one check in 370 falls outside 3 standard errors by chance. A failure is investigated and reported, and the run is not interpreted until it is explained. Sizes that cannot be bracketed are listed as such. Failed fits count as "no effect found" and are reported.

## 15. Uncertainty, by source

| Source | How |
|---|---|
| Monte Carlo | Bootstrap interval of the simulated size. Says only how long the computer ran |
| Model | Range of sizes over analysis method, noise structure and population |
| Inputs | 2,000 draws of the trial population (mean slope from its published interval; spread, noise and dropout from ranges we chose) and of the score's accuracy (Phase 5 interval), closed form |
| Effect of the drug | 20% to 40%, drawn separately, because it is an assumption and not an estimate |

These are shown side by side and never combined into one clinical interval. A Monte Carlo interval alone is not the uncertainty of a sample size.

## 16. Computing

Same architecture as Phase 6A. Every trial has its own random stream, fixed by seed, purpose, design, size and replicate, so the number of processes changes nothing. Production seed 20270615; software trial runs used other seeds. About 7 million trials, about 1 to 2 hours on 4 processors, no GPU and no paid service. Quick runs (`--scale`) write to `scratch/smoke` and cannot reach `results/`. Phase 6A and confirmatory results are read-only here.

## 17. Limits known in advance

1. The literature population comes from one treated cohort, with all slopes negative and exponential. That gives a selection rule much to find.
2. Real scores may not follow a normal copula, and accuracy found in UWHVF may not hold in a trial population.
3. Screening is optimistic: no refusals, no screen failures for other reasons, no learning effect in the run-in.
4. No treatment changes during a run-in, although an ethical trial would treat a fast progressor. A 24-month run-in is a benchmark more than a proposal.
5. Persistent noise is one simple form.

## 18. Change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-25 | First version. Written after software trial runs with at most 2.5% of the replicates and other seeds, which checked code and speed. Closed-form sizes and rough simulated ones were visible in them. The scenario matrix was fixed before and has not changed |
| 1.1 | 2026-12-25 | **Post hoc, written after the results were seen.** Added a stage `rechecks`: the two validation checks that missed (40,000 and 10,000 new trials), the sample sizes whose independent check missed 80% power (10,000 new trials each), and the direction of the false effect of the flagged method (10,000 new trials for each design). The first results stand and stay in their tables. No setting, scenario, method or rule changed |
| 1.2 | 2026-12-25 | **Correction, made after the results were seen.** Version 1.0 counted one screening field per eye for the risk score. The Phase 5 score averages the first **two** fields, so its accuracy can't be had from one. Stage `two_fields` counts the second field for every risk-score design, repeats the 2,000 input draws of section 15 for it, and is the count that the report interprets for scores with Phase 5 accuracy. The first count stays in the tables as "one field". Sizes, Type I error, power, bias and coverage do not change, because the simulator gives the score a stated accuracy. The correction goes **against** enrichment. Screening would also take longer than one month if the two fields are taken on separate days; that is not counted |
