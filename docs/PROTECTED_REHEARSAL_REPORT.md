# Phase C0 report: rehearsal of the protected evaluation

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

24 December 2026. **Everything here uses made-up patients, development patients, or published counts. No protected outcome was evaluated, the gate is closed, and nothing in this report says whether H1, H2 or H3 is true.**

## 1. Executive summary

- **The protected evaluation is built and rehearsed.** One command, `ophthastat confirm run`, tests H1, H2 and H3 together and releases all three results at once. It refuses to run today.
- **All 15 scenarios behaved as expected**, in 29 separate cases. A program written separately in R gave the same results.
- **The Holm procedure is implemented correctly.** In 920,000 simulated families under the planned conditions, the family-wise error was at most 2.6% (limit 5%).
- **One warning needs the owner's judgement before the real run.** If protected gains were strongly skewed in the opposite direction to those in development, the t-test of the plan could be too lenient: up to 7.4% in a stress test (section 9). I propose no plan change, because development data show the opposite, safe direction.
- **Power is low**, above all for H2 (section 10). "Not shown" is a likely result for one or more hypotheses.
- **GitHub's checks still do not start** because of the account's billing state. The same tests passed on Linux and on the Windows desktop, except those that need Stan on Windows. macOS was not tested.

## 2. Exact commits

| What | Commit |
|---|---|
| Phase 5 completion | `96b6fa5` |
| Specification, before any evaluation code | `c28ed51` |
| Code that produced every result here | `1fd45e4` |
| Phase C0 completion | the commit that adds this report |

## 3. Closure of Phase 5

Checked at `96b6fa5` before any new work, and again at the end:

| Item | Result |
|---|---|
| 15 frozen files against `config/protected_run_manifest.yaml` | All match |
| Plan 1.0 with amendment 1 | Unchanged (SHA-256 `c4c57295…`); differs from tag `sap-v1.0` only by that amendment |
| Patient split, recomputed | `7cee8496…`, unchanged |
| `authorised` | `false` |
| Access log, `confirm-v1` tag | Neither exists |
| Results of Phases 1 to 5, including weak and negative ones | Unchanged |
| Repository | Private |

## 4. Hosted checks and local verification

**No hosted check ran.** GitHub reports for each job: "The job was not started because recent account payments have failed or your spending limit needs to be increased." No billing setting was changed. The table shows what was run locally instead. Local runs are not hosted CI.

| Hosted job (not run) | Local equivalent | Result |
|---|---|---|
| python (ubuntu) | Same tests, Linux | Passed |
| python (windows) | Same command, Windows 11 desktop | 380 passed, 0 failed |
| python (macos) | **None.** The MacBook was not connected | **Not tested** |
| r | R package tests, Linux | 247 checks passed, none skipped |
| locked_r | Windows desktop, all 77 packages equal to `renv.lock` | R: 239 checks passed, 3 skipped (no Stan). Phases 2, 4A, 5, 6A: 25 passed |
| stan | Phase 3 and rehearsal tests, Linux | Passed |

| Software | Linux (cloud machine) | Windows 11 desktop |
|---|---|---|
| Python, numpy, pandas, scipy, pyarrow | 3.13.18, 2.5.5, 3.1.2, 1.18.1, 27.0.0 | 3.13.15, same packages |
| R, lme4, Matrix, arrow | 4.6.2, 2.1.0, 1.7.8, 26.0.1 | the same |
| CmdStan | 2.39.0 | not installed |

**Clean environment.** The full rehearsal was repeated in a fresh clone with a new Python environment and newly compiled Stan programs, on the same Linux machine and R installation. All scenarios passed, and every number equals the recorded run.

## 5. Frozen hypotheses

All 15 frozen files match. The tables that define H1, H2 and H3 have their own checksum. The two open steps in the run manifest (command, rehearsal) are now marked done. Approval and tag are not.

## 6. Development model files

`ophthastat confirm prepare` fitted all population models once, to development patients only. The run reads these files and fits nothing.

| Model | Training patients / eyes | Converged | Check |
|---|---|---|---|
| M3 (`lme4`), H1 | 1,423 / 2,486 | Yes, full model | Equals the Phase 2 estimates |
| M3 (Stan), H2 | 1,423 / 2,486 | No divergences, R-hat 1.001, lowest ESS 2,585 | Draws identical to Phase 3 |
| M4 (Stan), H2 | 1,423 / 2,486 | No divergences, R-hat 1.003, lowest ESS 1,630 | Draws identical to Phase 3 |
| Mixed regression, H3 | 456 / 769 | Yes | Equals the Phase 5 estimates |
| Constant for H3 | 456 / 769 | | −0.252 dB/year |

[`config/protected_execution_manifest.yaml`](../config/protected_execution_manifest.yaml) records checksums of every file, the training patients and data, code, settings, seeds, software and convergence. The files hold no patient numbers. They stay outside Git, with a copy in the project's private file folder.

## 7. How the command works

1. **Gate:** 14 checks, all required.
2. **Inputs only:** landmarks, histories, baseline predictors. Dates, sizes and patient numbers are checked.
3. **Predictions** in a separate R process whose folder holds no outcome.
4. **Seal:** prediction files are checksummed and logged.
5. **Outcomes** open only against a valid seal.
6. **Scores** for all three hypotheses, then Holm's method.
7. **Release** by one rename: result, table, report and manifest appear together or not at all.

The rehearsal uses the same code in a separate namespace with its own approval, tag, data and log. It refuses to run beside study data, and its approval opens nothing real. Details are in the [specification](PROTECTED_EVALUATION_SPECIFICATION.md).

## 8. Rehearsal results

One made-up study of 620 patients was fitted. Effects were then planted in its outcomes. **They test the program and say nothing about patients.**

| # | Scenario | Result |
|---|---|---|
| 0 | Nothing planted | Completed |
| 1 | No improvement | Three times "Not shown" |
| 2, 3, 4 | Improvement for one hypothesis | Only that one supported |
| 5 | Improvement for all | All supported |
| 6 | Below the useful size (two runs) | "Detectable, too small to matter in practice" |
| 7 | Wrong direction | p = 1 for all |
| 8 | Missing predictor; table; eye | H3 gets p = 1; refused; stopped before outcomes |
| 9 | M4 does not converge | H2 gets p = 1, others unchanged |
| 10 | One extreme patient | Completed. H3 not shown (p = 0.08) |
| 11 | Second eyes copied | p-values of H1 and H3 unchanged, so eyes do not count as patients |
| 12 | Late exam; late predictor | Stopped before outcomes |
| 13 | Altered file, code, model or split | Refused four times |
| 14 | Wrong tag, uncommitted file, no approval, crossed namespaces | Refused every time |
| 15 | Killed before outcomes, after outcomes, during release | No partial result. One approved rerun, or the release, completed |

- **Future values cannot reach the forecasts:** nine sets of outcomes gave byte-identical predictions.
- **Agreement with the separate R program:** gains within 1e-7, p-values within 1e-6, R² within 1e-14. Random parts agree as expected: sign-flip p-values within 0.003, interval limits within 5% of the interval's width.
- **One pattern to expect:** in scenario 10 the interval excludes zero although the test is not significant. The plan decides by the test, and the report template says so.
- **One bug was found and fixed:** in a trial run, a refused attempt blocked the completion of an interrupted release.

Tables: `results/rehearsal/scenarios.csv`, `rehearsal.json`.

## 9. Multiplicity

40,000 families per configuration, with 323 patients for H1 and H2 and 205 for H3. The Monte Carlo standard error is at most 0.1 percentage points. H1 enters with the larger of its two p-values, then Holm's method covers all three.

| Configuration | Normal gains | Development shapes |
|---|---|---|
| All null, independent | 1.6% | 0.7% |
| All null, correlated hypotheses | 1.5% | |
| All null, H1 comparisons almost identical | 2.3% | |
| H1 null in one comparison only | 2.4% | 1.1% |
| H1 false, H2 and H3 null | 2.6% | 1.2% |
| Only H1 / only H2 / only H3 null | 2.5% / 2.5% / 2.6% | 1.4% / 0.3% / 2.3% |
| H2 not evaluable | 0.9% | 0.7% |
| None evaluable | 0% | 0% |

- **Implementation:** no error found. Holm decisions equal those of closed testing, written separately, in every family. The p-values equal the frozen test to 2e-16.
- Values near 2.5% are expected: the test is two-sided, and a gain in the wrong direction never counts.
- "Development shapes" resamples development gains after centring them at zero.

**A departure caused by the test's assumption, not by the code.** Development gains of H2 are extremely skewed, with a few very large gains. The t-test is then too strict, which is safe. As a stress test chosen afterwards (post hoc), the skew was reversed. The family-wise error then reached **7.4%** when only H2 is null, and 5.3% to 5.6% in two other configurations.

- No data so far have that reversed shape.
- The sign-flip check does not remove this risk, because it assumes symmetry too.
- **My reading:** no amendment is needed. But the choice is the owner's, and it must be made before any protected outcome is opened. The alternative is an amendment that adds a warning rule for gains with a long lower tail.

## 10. Power

The [power statement](POWER_STATEMENT.md) has the details. These are planning estimates, not protected results. The range runs from Holm's strictest step to no adjustment.

| Hypothesis | If the useful size is true | If the development gain is true |
|---|---|---|
| H1, both comparisons | 2% to 10% | 53% to 74% |
| H2 | 99% or more | 2% to 5% |
| H3 | 31% to 48% | 17% to 31% |

A result that is not significant will not mean equal performance or no predictive information.

## 11. Failures and interruptions

- **A model did not converge, or a predictor is missing:** that hypothesis gets p = 1 and stays in the family.
- **Any other failure:** the run stops, logs the step, and shows no statistic. It never restarts by itself.
- **Rerun:** only for a run that released nothing, with a logged plan amendment and a new written approval that says whether outcomes had been opened. Its predictions must have the same checksums.
- **Killed during release:** `confirm finish-release` moves the finished files and recalculates nothing.

Section 9 of the [specification](PROTECTED_EVALUATION_SPECIFICATION.md) has the full table.

## 12. Tests

| Suite | Passed | Failed | Skipped |
|---|---|---|---|
| Linux, Python, tests without R | 382 | 0 | 0 |
| Linux, Python, full phases on made-up data with R and Stan | 32 | 0 | 0 |
| Linux, R package (checks) | 247 | 0 | 0 |
| Windows, Python without R | 380 | 0 | 0 |
| Windows, Python with R | 25 | 0 | 1 (needs Stan) |
| Windows, R package (checks) | 239 | 0 | 3 (need Stan) |

All 20 required topics are covered in `test_protected_gate.py`, `test_confirmatory.py` and `test_rehearsal_run.py`. The two `real_data` tests run on Linux only, where the data are. Phase 3 on Windows was not run.

## 13. Reproduction

```
uv sync --locked
uv run ophthastat confirm prepare        # development models; needs the data, R and CmdStan 2.39.0; 3 minutes
uv run ophthastat confirm rehearse       # 8 minutes on 4 cores; needs R and CmdStan
uv run ophthastat confirm multiplicity   # 2 minutes
uv run ophthastat confirm manifest       # after the results above are in place
uv run ophthastat confirm preflight      # read-only
uv run pytest
```

## 14. State of the gate

`confirm preflight` on the committed code: 12 of 14 checks hold. **Approval** and **tags** fail, as they must. There is no access log, because nobody has tried to open the protected set.

**One disclosure.** Two Phase 1 tests (`real_data`) read protected tables whenever the full test suite ran on real data in earlier phases. One read eye numbers only. The other loaded sensitivity values and compared hashed exams between the two sides, to show that no exam is on both. Neither calculated or displayed a value, forecast or loss. I removed the second. A new guard stops any test that tries to read more than eye and patient numbers from protected tables.

## 15. Remaining blockers

1. **Owner's review** of this phase and of the warning in section 9.
2. **Written approval** and the `confirm-v1` tag.
3. **Where to run.** The gate accepts only the rehearsed Linux software. The Windows desktop has no CmdStan and cannot take its place without its own rehearsal. The cloud machine is temporary. If it is replaced, the data must be rebuilt, the same versions installed and the model files copied back. The gate checks all three.
4. **GitHub's checks** and **macOS** are untested. Neither is needed for the run.

## 16. Steps for Phase C1

**None of these is authorised yet.**

1. The owner decides on the warning in section 9. A change to the plan needs a dated amendment and a new rehearsal and manifest.
2. The owner approves Phase C1 in writing and says what name to record.
3. In `config/protected_access.yaml`, set `authorised: true` and `authorised_by: <name>`. Commit. Two tests that guard the closed gate (`test_the_run_is_not_authorised` and `test_the_real_gate_is_closed_and_looking_at_it_changes_nothing`) then fail on purpose and are updated in the same commit.
4. `uv run ophthastat confirm preflight` must show only the missing tag.
5. `git tag confirm-v1` at that commit.
6. `uv run ophthastat confirm run`, **once**.
7. Commit `results/confirmatory/` and `governance/protected_access_log.jsonl`, push them with the tag, and report all three results together, whatever they show.
8. If the run stops, do nothing further. Follow section 9 of the specification.
