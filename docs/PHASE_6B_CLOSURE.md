# Phase 6B closure: enrichment and advanced trial simulation

**Conditionally accepted by the owner at documentation-review level on 26 December 2026 (UTC).** This page records what was accepted. It changes nothing in it.

## Commits

| What | Commit |
|---|---|
| Specification and code, before the main run | `234447e` |
| Main results | `dd5778e` |
| Repeats of the failed checks | `d5a3676` |
| Correction of the screening burden (second field) | `d36b0fc` |
| **Completion** | `d5b3c0d833488fcd3be1c737e4a28d2b256427ee` |

GitHub Actions ended without starting a job at the completion commit, because of a billing limit on the account. No CI job is claimed to have passed. Linux tests passed locally.

## Findings that are kept, including unfavourable ones

| What | Where it is |
|---|---|
| Original screening burden (one field) and the corrected one (two fields) | [`efficiency.csv`](../results/phase6b/efficiency.csv) and [`two_field_screening.csv`](../results/phase6b/two_field_screening.csv), both unchanged |
| Validation checks that failed, and their repeats | [`validation.csv`](../results/phase6b/validation.csv), [`rechecks.csv`](../results/phase6b/rechecks.csv), [`size_rechecks.csv`](../results/phase6b/size_rechecks.csv) |
| Four designs in which the mixed model's Type I error is 10.9%, 12.8%, 13.5% and 10.9% | [`type_i_error.csv`](../results/phase6b/type_i_error.csv), marked "FLAGGED" |
| The endpoint setting in which every correction for two endpoints fails (6.1% to 6.3%) | [`endpoint_multiplicity.csv`](../results/phase6b/endpoint_multiplicity.csv) |
| Monte Carlo uncertainty (445 to 460 per arm) apart from uncertainty of the clinical inputs (327 to 2,600) | [`sample_size.csv`](../results/phase6b/sample_size.csv) and [`uncertainty.csv`](../results/phase6b/uncertainty.csv) |

## Checks made for this closure

| Check | Result |
|---|---|
| Every file in `results/` | 264 files. The 228 from before Phase 6B have the same joint checksum as before it. All 264 are now listed in [`results_after_phase6b.sha256`](../governance/results_after_phase6b.sha256), and a test compares them on every run |
| Confirmatory result and access log | Same checksums as in the [Phase C1 closure](PHASE_C1_CLOSURE.md) |
| Approval for the protected run | Used up. `ophthastat confirm preflight`, which opens nothing, refuses a run for three reasons: no approval, the set was already opened and released, and the tag is at another commit |
| H1, H2, H3 | Unchanged: H1 supported with uncertain practical size; H2 and H3 not shown |
| Repository | Private |

Later sensitivity analyses do not revise these numbers, even where they disagree. Differences are recorded in the Phase 7 documents.
