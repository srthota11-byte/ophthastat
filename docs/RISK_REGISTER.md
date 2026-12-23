# Risk register

Phase 0, 23 December 2026. L = likelihood and I = impact (H high, M medium, L low). Review at the start of each phase.

| ID | Risk | L | I | Response | Trigger |
|---|---|---|---|---|---|
| D1 | No open real data with repeated OCT and VF, so RQ2 stays open | Certain | H | Synthetic verification; data request; say so plainly | Someone wants to claim OCT benefit |
| D2 | UWHVF has no diagnosis; results may not reflect glaucoma | Certain | H | Restrict to abnormal fields; word claims carefully; compare direction with GRAPE | Text says "glaucoma patients" for UWHVF |
| D3 | GRAPE is too small for prediction | Certain | H | At most three parameters; intervals first; no hold-out | Unstable coefficients across folds |
| D4 | Treatment is unrecorded and confounds progression | Certain | H | No causal claims; vary rates in simulation | Observational slopes called "natural history" |
| D5 | Sicker patients are tested more often | H | M | R3 analysis; simulate | Interval length follows recent change |
| D6 | Harvard-GDP licence breached | L | H | Excluded from MVP; never redistributed | Any of its files staged in Git |
| D7 | Hidden data errors | M | M | Contracts, plausibility rules, checksums | Count differs from the audit |
| D8 | A source is moved or changed | L | M | Record versions and checksums; keep a private copy | Checksum mismatch |
| S1 | Test-retest noise hides real change | H | H | Report reliability and a noise ceiling | Intervals span all plausible slopes |
| S2 | Patient or time leakage | M | H | Automated tests; a single loading path | Unexpectedly good performance |
| S3 | Test set reused after seeing results | M | H | Tag, log, amendment | Second protected run |
| S4 | Regression to the mean mistaken for enrichment | H | H | Measure selection and baseline separately | Large gain under no real prediction |
| S5 | Joint-model gain is only pooling | H | H | Pooled field-only comparator | Comparison lacks that model |
| S6 | Synthetic data favour the joint model | H | M | Add correlated noise; label | V1 quoted as patient evidence |
| S7 | Bayesian models do not converge | M | M | Simplification order; report failure | R-hat or divergences |
| S8 | Bayesian fits too slow | M | M | Timing test first; run a subset | Projected run over 12 hours |
| S9 | Simulator is wrong | M | H | Closed forms, published results, Type I error first | Type I error outside tolerance |
| S10 | Results depend on one noise value | H | H | Vary 0.94 to 1.97 dB; always show the range | One sample size quoted alone |
| S11 | Too many analyses | M | M | Three confirmatory tests; the rest estimation | New test without amendment |
| P1 | Scope grows | H | M | MVP; authorisation at each phase | New tools without a question |
| P2 | R, Stan and Python differ between machines | M | M | Lock files; tolerances; Windows first | Fits differ beyond tolerance |
| P3 | Work repeats published studies | H | M | State this; focus on comparison and transparency | "Novel" appears in a draft |
| P4 | Findings read as medical advice | L | H | Research-only notice; no individual predictions | Dashboard request for patient input |
| P5 | Re-identification | L | H | No linkage; small cells suppressed | Request to join datasets by person |

## Blockers

| Blocker | Blocks | Does not block |
|---|---|---|
| No paired longitudinal OCT and VF | RQ2 in patients | Everything else |
| Owner has not confirmed UWHVF as primary | Phase 1 cohort work | Documentation |

No blocker prevents the recommended minimum study once Phase 1 is authorised.
