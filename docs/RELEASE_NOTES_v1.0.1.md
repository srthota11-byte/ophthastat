# OphthaStat 1.0.1

A correction of one fault in the code. **No analysis was run again, and all accepted results, the report and the website are the same as in [1.0.0](https://github.com/srthota11-byte/ophthastat/releases/tag/v1.0.0).** For research only: not peer reviewed, not clinically validated, and every treatment effect in it is hypothetical.

## What changed

- **Fitting the joint model.** The program tries several starting points when a fit stops just above the convergence limit. It discarded a later start that reached the same solution and met the limit. It now keeps that one. The limit is unchanged, and a new test covers the case.
- **Hosted checks.** This fault made one test fail on macOS in 1.0.0. All tests now pass on Linux, Windows and macOS.
- The README, the portfolio summary and the [Phase 10 report](https://github.com/srthota11-byte/ophthastat/blob/v1.0.1/docs/PHASE_10_REPORT.md#hosted-checks) describe the correction.

## Effect on results

The joint model was fitted to synthetic data only. The accepted results come from the code of 1.0.0. The correction can only affect fits stored there as not converged: 66 of 75,000 in the simulations and 21 of 14,400 on the synthetic LEI-SFD data. If Phase 4B is run again, some of them may be counted as converged, with estimates that differ only by rounding. The confirmatory evaluation does not use this code.

## Known limits

The limits listed in the [notes for 1.0.0](https://github.com/srthota11-byte/ophthastat/blob/v1.0.1/docs/RELEASE_NOTES_v1.0.0.md) still apply, except the failure on macOS. The hosted checks use made-up data and do not repeat the study.
