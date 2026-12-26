# Phase 7 closure: robustness and sensitivity analysis

**Conditionally accepted by the owner at documentation-review level on 26 December 2026.** This page records what was accepted. It changes nothing in it.

## Commits

| What | Commit |
|---|---|
| Specification, settings, code and tests, before any new analysis | `6c0f3bc` |
| Post hoc table for three surprising rows | `f251ac4` |
| **Completion** | `59ee489` |
| Names the completion commit in the report | `cd18210` |

Full completion commit: `59ee4894228b4715ac8d62689770c9bd84020ee9`

GitHub Actions ended without starting a job at the completion commit, because of a billing limit on the account. No CI job is claimed to have passed. Linux tests passed locally.

## Findings that are kept, including unfavourable ones

| What | Where it is |
|---|---|
| All 24 labels: 7 robust, 10 sensitive, 5 reversed, 2 unresolved | [`conclusions.csv`](../results/phase7/conclusions.csv), [register](CONCLUSION_ROBUSTNESS_REGISTER.md) |
| Weighting for visit timing did not recover the truth on made-up data | [`validation.csv`](../results/phase7/validation.csv); shown, not counted |
| M5 (noise by level) failed simulation-based calibration, and M6 (pointwise) failed its feasibility test | [Phase 3 report](PHASE_3_REPORT.md); neither was refitted |
| H3 without the first two exams reached an R² of 0.145 | One exploratory subgroup. It does not support H3, which stays "not shown" |
| Three trial methods fail under some dropout | [`trial_dropout.csv`](../results/phase7/trial_dropout.csv) |

Tables, figures and the six manifests in `results/phase7/` are kept as they were committed.

## Checks made for this closure

| Check | Result |
|---|---|
| Every file in `results/` | 319 files. The 264 accepted before Phase 7 have the checksums listed at that time. All 319 are now in [`results_after_phase7.sha256`](../governance/results_after_phase7.sha256), and a test compares them on every run |
| Confirmatory result and access log | Same checksums as in the [Phase C1 closure](PHASE_C1_CLOSURE.md) |
| Approval for the protected run | Used up. `ophthastat confirm preflight`, which opens nothing, refuses a run for the same three reasons as before |
| H1, H2, H3 | Unchanged: H1 supported with uncertain practical size; H2 and H3 not shown |
| Repository | Private |

Phase 4B, which follows, uses synthetic data only and does not revise any of these numbers.
