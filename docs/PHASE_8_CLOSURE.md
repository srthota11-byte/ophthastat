# Phase 8 closure: results website

**Conditionally accepted by the owner at documentation-review level on 27 December 2026.** This page records what was accepted.

| What | Commit |
|---|---|
| Closure of Phase 9 and specification of the site | `cb6de74` |
| Site | `7e12b26` |
| Documentation | `90c53fb` |
| **Completion** | `3a2e5f5` |
| Names the completion commit in the report | `d05be65` |

## Accepted state

| Item | Value |
|---|---|
| Pages | 7: overview, forecasting, retinal biomarker, trial explorer, robustness, methods, documents |
| Simulated combinations in the explorer | 577, all computed in Phases 6A and 6B |
| Unit tests (Vitest) | 50 passed |
| Browser tests (Playwright, Chromium, five emulated sizes) | 105 passed |
| Python tests | 588 passed |
| Acceptance criteria | 15 of 15 met: [list](ACCEPTANCE_CRITERIA.md#phase-8) |

All checks ran on one Linux computer. GitHub Actions started no job, because of a billing limit, so no hosted check is claimed.

## Limits that stay in force

- Real phones, Safari and screen readers were not tested. Automated accessibility checks find only part of all problems.
- The slowest filter change on an emulated slow phone took 267 ms, against a target of 200 ms. The median was 139 ms.
- The site shows existing aggregate results only. It makes no prediction for a person and simulates nothing new.

Phase 10 changed the site for publication without touching any result: see the [Phase 10 report](PHASE_10A_REPORT.md).
