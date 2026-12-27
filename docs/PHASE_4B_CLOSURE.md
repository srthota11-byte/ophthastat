# Phase 4B closure: synthetic joint model

**Conditionally accepted by the owner at documentation-review level on 26 December 2026.** This page records what was accepted. It changes nothing in it. **All of Phase 4B is synthetic.** No real cohort in this study has repeated OCT.

| What | Commit |
|---|---|
| Specification, settings, code and tests, before the run | `6ba1d4e` |
| **Completion** | `ceb7194` |
| Names the completion commit in the report | `4d582d5` |

Full completion commit: `ceb719413c4d7a07a103ad79423de7abe6655528`. GitHub Actions started no job at it, because of a billing limit; no CI job is claimed to have passed.

## Kept, including failures

- 34 of 372 recovery checks are flagged in [`recovery.csv`](../results/phase4b/recovery.csv).
- Lasting shared noise creates a false link in more than half of the simulated cohorts: [`zero_link_controls.csv`](../results/phase4b/zero_link_controls.csv).
- On LEI-SFD the joint model does not improve on pooled fields: [`lei_gains.csv`](../results/phase4b/lei_gains.csv).

## Checks made for this closure

| Check | Result |
|---|---|
| Every file in `results/` | 347 files. The 319 accepted before Phase 4B are unchanged; the other 28 belong to Phase 4B. All are now in [`results_after_phase4b.sha256`](../governance/results_after_phase4b.sha256), and a test compares them |
| Confirmatory result and access log | Same checksums as in the [Phase C1 closure](PHASE_C1_CLOSURE.md) |
| Approval for the protected run | Used up (1 of 1). `ophthastat confirm preflight`, which opens nothing, refuses a run |
| H1, H2, H3 | Unchanged: H1 supported with uncertain practical size; H2 and H3 not shown |
| Initial integrated report | Unchanged, kept as a milestone |
| Repository | Private |

With this phase the planned statistical modelling is complete. Phase 9 reports and audits it; it adds no model.
