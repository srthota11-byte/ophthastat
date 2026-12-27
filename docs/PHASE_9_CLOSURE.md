# Phase 9 closure: final report and reproducibility audit

**Conditionally accepted by the owner at documentation-review level on 27 December 2026.** This page records what was accepted. It changes nothing in it.

| What | Commit |
|---|---|
| Rules for the audit, fixed before any rebuild | `0ea4501` |
| Final report, supplement, brief, portfolio and claim register | `727e549`, `cd288bf`, `2d22c0b` |
| **Completion** | `9341123` |
| Names the completion commit in the audit | `8e5def8` |
| Reproducibility update: Windows rebuilds of Phases 5 and 6B | `ba6ec7b` |

GitHub Actions started no job at any of these commits, because of a billing limit; no CI job is claimed to have passed.

## Kept, including failures

- H2 and H3 were not shown. The [released result](../results/confirmatory/REPORT.md) is unchanged.
- 7 conclusions are robust, 10 sensitive, 5 reversed and 2 unresolved: [register](CONCLUSION_ROBUSTNESS_REGISTER.md).
- **37 of 362,781 table cells rebuilt on Windows fall outside the tolerances fixed beforehand.** All are in simulated data: 13 in `phase2/simulation_recovery.csv` and 24 in Phase 4B tables. They stay listed in the [reproducibility audit](REPRODUCIBILITY_AUDIT.md).
- **The full project has not been independently reproduced.** Phases 3, 4A and 7 were not rebuilt in full on another machine, macOS is untested, and the protected evaluation was never rebuilt.
- The first count of screening exams in Phase 6B stays in `results/phase6b/efficiency.csv`, beside its correction in `two_field_screening.csv`.

## Checks made for this closure

| Check | Result |
|---|---|
| Every file in `results/` | 360 files. The 347 accepted before Phase 9 are unchanged; the other 13 hold the claims and figures of Phase 9. All are now in [`results_after_phase9.sha256`](../governance/results_after_phase9.sha256), and a test compares them |
| Final documents, audits, phase reports and access log | 30 files, now in [`phase9_documents.sha256`](../governance/phase9_documents.sha256), and a test compares them |
| Confirmatory result and access log | Same checksums as in the earlier lists |
| Approval for the protected run | Used up (1 of 1). `ophthastat confirm preflight`, which opens nothing, refuses a run |
| H1, H2, H3 | Unchanged: H1 supported with uncertain practical size; H2 and H3 not shown |
| Initial integrated report | Unchanged, kept as a milestone |
| Repository | Private |

The planned statistical research is complete. Phase 8 presents these results on a website; it adds no analysis.
