# Acceptance criteria

Phase 0, 23 December 2026. A criterion is met only with the evidence named. **A negative or null scientific result never fails a phase.** Missing, hidden or unreproducible work does.

## Phase 0

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 0.1 | Literature covers all nine requested topics, with depth of reading marked | **Met** | [Review](LITERATURE_REVIEW.md), [references](REFERENCES.md) |
| 0.2 | Every cited paper matched to a PubMed, Crossref or publisher record | **Met** | [References](REFERENCES.md) |
| 0.3 | Both named datasets inspected from actual files | **Partly met** | Tables inspected in full. GRAPE images and the 9.5 GB Harvard-GDP archive were not opened |
| 0.4 | Access, licence, cohort, visits, IDs, missingness and suitability recorded | **Met** | [Audit](DATASET_AUDIT.md) |
| 0.5 | Alternatives identified | **Met** | Audit, sections 4 to 6 |
| 0.6 | Testable and untestable hypotheses separated | **Met** | [SAP](STATISTICAL_ANALYSIS_PLAN.md), section 1 |
| 0.7 | Architecture, roadmap, risks and criteria written | **Met** | `docs/` |
| 0.8 | Proposal critically reviewed, with alternatives | **Met** | [Specification](PROJECT_SPEC.md), section 3 |
| 0.9 | Compute feasibility checked | **Partly met** | Simulation and one mixed model timed; Stan was not |
| 0.10 | No production model or dashboard built | **Met** | Only audit, planning and timing scripts exist |
| 0.11 | Owner reviews the plan and authorises Phase 1 | **Pending** | |

## Phase 1

1. All audited counts reproduce from raw files with one command.
2. Every exclusion is counted in a flow table that adds up.
3. No patient appears in both splits, and the split hash is committed.
4. Leakage and data contract tests pass on Windows and macOS.
5. Exploration uses development patients only.
6. SAP version 1.0 is tagged before any outcome model.
7. No patient-level data are in Git history.

## Phase 2

1. On simulated data, bias in the mean slope is within 2 Monte Carlo standard errors of zero, and 95% interval coverage is between 93% and 97%.
2. `lme4` and a second implementation agree on the mean slope within 0.01 dB/year on the same model.
3. M0 to M3 are compared on the same eyes and folds.
4. Every convergence warning is recorded.
5. The protected set is unopened.

## Phase 3

1. Prior predictive checks are saved before fitting.
2. Every interpreted model meets the SAP convergence rule. Others are listed as failed.
3. Simulation-based calibration shows no material departure from uniform ranks.
4. M3 in Stan and in `lme4` agree on the mean slope within 0.02 dB/year under weak priors.
5. Prior sensitivity is reported.
6. The protected run for H1 and H2 happens once, from a tag, with a log.

## Phase 4

1. The joint model is compared with a pooled field-only model.
2. With no built-in structure-function link, the joint model shows no false gain beyond Monte Carlo error.
3. The E1 estimate has a patient-clustered interval and results without floor-affected eyes.
4. Every LEI-SFD output is labelled synthetic.
5. The report states that repeated OCT in patients was not tested.

## Phase 5

1. Predictors predate outcomes, as proved by an automated test.
2. Shuffled outcomes give out-of-sample R² no better than zero.
3. Calibration is reported, not only discrimination.
4. GRAPE models have at most three parameters and are labelled exploratory.
5. The protected run for H3 happens once.

## Phase 6

1. Type I error is within 4.5% to 5.5%, or the method is flagged.
2. Simulated power agrees with the closed form within 3 Monte Carlo standard errors where the formula applies.
3. At least one published result with full inputs is reproduced, or the failure is explained.
4. Selection and baseline measurements are separate in every enrichment design.
5. Screened, randomised, tests and duration appear together.
6. Every table and figure carries the hypothetical-effect label.

## Phase 7

1. R1 to R6 are complete, or an omission is justified.
2. Each main conclusion is marked robust, sensitive or reversed.
3. No conclusion is dropped because it changed.

## Phase 8 (optional)

1. A named audience and need are recorded.
2. Displayed values match `results/` in an automated test.
3. There is no patient data entry, and a research-only notice is visible.

## Phase 9

1. The report rebuilds from raw data on the second machine within tolerance.
2. Every number traces to a file in `results/`.
3. All SAP deviations and failed models are listed.
4. TRIPOD+AI and ADEMP items are completed.

## Phase 10

1. The licence of every included file is confirmed.
2. A scan finds no patient-level data or secrets.
3. A clean install works from the README alone.
4. The release is authorised by the owner.
