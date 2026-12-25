# Readiness for the protected evaluation (Phase C1)

**Later note:** the owner approved one run without an amendment, and it finished on 25 December 2026 (UTC) at `c427c13` ([result](../results/confirmatory/REPORT.md)). The text below describes the state before that and is unchanged. One correction: four tests guarded the closed gate, not two.

25 December 2026. **The gate is closed, nothing protected was evaluated, and Phase C1 is not authorised.** Everything here uses made-up patients, development patients, checksums or published counts.

**Summary**

- **Ready, pending the owner's decision.** 12 of 14 gate checks hold. The two that fail are the owner's approval and the run tag, as intended.
- **One real defect was found and fixed.** Two runs started at the same moment could both have passed the gate. Now exactly one can (section 8).
- **The frozen test stays.** Descriptive diagnostics with fixed texts will stand beside the result. They cannot change it.
- **The access audit found no protected result.** Protected measurements were processed for structural checks. No forecast, score or test exists for protected patients.
- **Power is low.** "Not shown" is a likely result for one or more hypotheses, above all H2 ([power statement](POWER_STATEMENT.md)).

## 1. Exact commit

| What | Commit |
|---|---|
| Phase C0, as reviewed | `4f26a5b` |
| Diagnostics specified, before their code | `2a05859` |
| **Final evaluation code**, used for all results below | `864f1bc` |
| Execution manifest and rehearsal record | `8f7a24a` |
| This report | the commit that adds it, on `main` |

The run takes place at a later commit that adds only the approval. The gate compares every checksum again there.

## 2. Frozen specifications

| Item | State |
|---|---|
| 15 frozen files of H1, H2 and H3 | Unchanged; every checksum matches |
| Tables that define the hypotheses | Unchanged; own checksum matches |
| Plan 1.0 with amendment 1 | Unchanged, `c4c57295…` |
| Patient split | Recomputed, `7cee8496…`, unchanged |
| Level, useful sizes, H1's two-part test, Holm's method | Unchanged |
| Prediction code, model code, scoring, seeds | Unchanged since C0 |
| Population models | The original files (section 7) |

`confirmatory.py` changed in two ways only: a lock around the run, and the diagnostics after the decisions. All 16 rehearsal cases that give a result repeat every number of Phase C0 exactly.

## 3. The statistical warning, and how it will be read

**Preserved result.** With development gains given the opposite skew, the family-wise error reached **7.4%** instead of 5% when only H2 is null. Development data do not have that shape. The stress test was post hoc.

**Decision taken:** the planned test stays, as the project planner recommended.

| Situation | Reading, fixed now |
|---|---|
| Not significant | "Not shown". Not evidence of equality or of no predictive information |
| Significant, shape like development | Conclusion as planned. The report quotes the simulated error rate of that shape |
| Significant, shape like the unfavourable one | Conclusion as planned, **always quoted with that shape's error rate** (H2: 7.4% false improvements where 2.5% is expected) |
| Significant, shape mixed, undetermined or not covered | Conclusion as planned, with the statement that the warning is not ruled out, or that the shape was not studied |
| Sign-flip check disagrees | Both p-values shown; the claim is weakened (plan, section 10) |

## 4. Audit of earlier access

Full detail: [audit](PROTECTED_DATA_AUDIT.md).

> Protected measurements were processed for structural verification. Protected predictive performance and confirmatory results were not examined.

- **One test read protected measurements.** `test_no_identical_exam_crosses_the_real_partition` loaded every light sensitivity of the kept protected exams, hashed each exam and compared the hashes with development. It gave pass or fail. It is removed. Another test reads eye numbers only and stays.
- **The data pipeline** processes all patients each time and publishes counts.
- **Before the split existed**, checks summarised all patients together: age and MTD at the first exam (in Git), and PSD and out-of-range MTD values over all exams (screen only). The plan already disclosed the second. These shaped eligibility limits, not models.
- **No protected score, slope, forecast or test statistic was found** in any commit, file or saved output. The condition to stop is not met.
- Limit: commands typed by hand were not all recorded.

## 5. Robustness diagnostics

[Specification and validation](GAIN_DIAGNOSTICS_SPECIFICATION.md). Post hoc with respect to the plan, and fixed before the run.

- **Reported for each of the four comparisons:** skewness, asymmetry of tails and bulk, share of variation from extreme patients, means without the most extreme patients (marked "not a result"), fewest patients who carry the whole gain, t-test against sign-flip p-value, and the loss of one more patient that would lift p above 0.05.
- **Resemblance:** a fixed rule compares the shape with development and with the unfavourable stress test, and picks one of five labels and its text.
- **No supplementary test or interval was added.** Two skewness-corrected methods were tried on made-up data and did worse for H2: 11.2% and 12.2% false improvements, against 7.7% for the planned test. The sign-flip check had 8.9%.
- **Validation passed.** The opposite label appeared in at most 3.0% of studies (limit 5%). A separate R program agrees.
- **They cannot interfere.** Decisions come first. If every diagnostic fails, the same decisions are released (rehearsal scenario 16).

**Amendment to the plan: not needed, in our reading.** No planned analysis changes, and section 11 of the plan already allows other estimates without claims of significance. If the owner prefers a formal entry, this is the exact proposed row for the log. **It has not been entered:**

> | 1.0, amendment 2 | *date of approval* | **Descriptive additions only.** The protected report adds measures of the shape of the patient-level gains for each comparison (docs/GAIN_DIAGNOSTICS_SPECIFICATION.md), with fixed definitions and texts. The tests, Holm's method, thresholds, wording of conclusions and everything about H1 to H3 are unchanged. The measures support no claim of significance | A post hoc stress test found a family-wise error of 7.4% for H2 if gains are skewed the opposite way to development | Development and simulated data only. No protected forecast, loss or gain |

Entering it changes the plan's checksum, so the manifest would be written again before the run (one minute). The code would not change.

## 6. Execution environment

**Phase C1 would run on the Linux cloud machine that ran every rehearsal.** It is still available. It is temporary (section 15).

| Item | Found |
|---|---|
| System | Ubuntu 24.04.5, x86-64, 4 cores, 15 GB memory |
| Python | 3.13.18; numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, pyarrow 27.0.0 |
| R | 4.6.2; lme4 2.1.0, Matrix 1.7.8, arrow 26.0.1, yaml 2.3.12 |
| CmdStan, cmdstanr | 2.39.0, 1.0.0 |
| Compiler | g++ 13.3.0, GNU Make 4.3 |
| Python lock file | `uv lock --check` passes. All packages are as locked; only the project itself would be reinstalled |
| R packages | 97 installed; exact files in [`environment/linux_r_packages.txt`](environment/linux_r_packages.txt). The gate checks the four that matter |
| Raw data files | 21 of 21 match their published or recorded checksums |
| Development data and training patients | Match the digests stored with the models |
| Patient split, frozen files, evaluation code, plan | Match |
| Disk | 49 GB free. A run needs well under 1 GB |
| Protected input and outcome tables | All six present. Checked by name only, not opened |

The Windows desktop has no CmdStan and is not a candidate.

## 7. Model files

Five files, made in Phase C0 from development patients. Nothing was refitted. All match the manifest, here and in the copy in the project's private file folder.

| File | SHA-256 |
|---|---|
| `M3_lme4.rds` | `2fa25b2c…` |
| `M3_stan.rds` | `848822ce…` |
| `M4_stan.rds` | `5f17cd1e…` |
| `H3.rds` | `74c3db2a…` |
| `comparator.json` | `a876e39b…` |

## 8. Repeated rehearsal

Repeated because the code changed. **17 scenarios in 31 cases, all as expected.**

| Check | Result |
|---|---|
| 29 cases of Phase C0 | Passed; every reported number identical |
| 16. All diagnostics fail | Same decisions; diagnostics shown as not available |
| 17. Four processes start the same run | One completes. Three are refused and logged |
| Agreement with the separate R program | p-values within 7 × 10⁻⁷; diagnostics within 10⁻¹³ |
| Family-wise error, 1.32 million families | Identical to C0: at most 2.6% as planned, 7.4% in the stress test |
| The exact start command, on a made-up study, with lasting storage | Completed in 15 seconds; log and aggregates copied. A second start was refused |

**The defect.** The gate checked first and wrote its log entry afterwards. In a test with five processes on made-up data, two could open the tables, and the log was damaged. Working copies that share the data also had separate logs. The checks and the entry now happen under one lock, held until release and shared by all working copies.

**How each governance point was confirmed.** Read in the code and tried on made-up data:

| Requirement | Where it is enforced | Test |
|---|---|---|
| All three in one execution | `score`, `family` | Complete run |
| Predictions sealed before scoring | `Vault.seal`, `Vault.outcomes` | Order of log events; changed files stop the run |
| No intermediate result shown | Nothing is printed before release; errors name the step only | Stopped runs |
| Unavailable hypotheses keep p = 1 | `family` | Scenarios 8 and 9 |
| Holm covers all three | `holm`; a missing p-value is an error | Hand calculations; closed testing |
| Statistical and practical significance apart | `wording`; separate columns | Scenario 6 |
| No automatic rerun | `Gate.first_use` | Scenario 15 |
| Results cannot be overwritten | `publish` refuses an existing folder | Second run refused |
| Interrupted release finishes without recalculation | `finish_release` checks and moves files | Scenario 15; four at once, one completes |
| Complete access log | Chained checksums, second lock, list of opened runs | Edited or deleted log refused; 75 simultaneous entries kept |
| Two runs at once | `single_run.py` | Scenario 17; nine tests |

## 9. Hosted checks and local alternatives

**No hosted check has run.** GitHub starts no job: "recent account payments have failed or your spending limit needs to be increased". No billing setting was touched. Local runs are not hosted CI.

| Suite, on the final code | Result |
|---|---|
| Linux, Python without R | 398 passed, 0 failed, 0 skipped |
| Linux, rehearsal test with R and Stan | 1 passed |
| Linux, R package; Phases 2 to 6A on made-up data | Not repeated: their code has not changed since they passed in C0 (247 checks; 31 tests) |
| Windows | Passed on the C0 code. **Not repeated on the new code** |
| macOS | **Never tested** |

None of these gaps affects the run, which takes place on Linux.

## 10. Final preflight

12 of 14 checks hold.

| Fails | Reason |
|---|---|
| Approval | `config/protected_access.yaml` has `authorised: false` |
| Tags | `confirm-v1` does not exist |

There is no `governance/` folder and no `results/confirmatory/`.

## 11. Remaining blockers

1. **The owner's written approval of Phase C1.** Nothing else stands in the way of the run.
2. **The machine is temporary.** If it is replaced first, it must be rebuilt and rehearsed again before the run (section 15).

Not blockers: hosted checks, Windows, macOS.

## 12. What authorisation must say

1. That Phase C1, the one protected evaluation of H1, H2 and H3, is approved.
2. The name to record as `authorised_by`.
3. That the diagnostics are accepted as described, **without** an amendment (our reading) or **with** the row in section 5.

Approval covers one run. A rerun after a failure needs a new one. Once outcomes are open, this cannot be undone, and all three results will be reported whatever they show.

## 13. Exact commands, after approval

**Not to be run before then.**

```
cd /home/user/ophthastat
export OPHTHASTAT_RSCRIPT="/opt/mm/micromamba run -r /opt/mm/root -n r Rscript"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CMDSTAN=/opt/cmdstan/cmdstan-2.39.0
export OPHTHASTAT=".venv/bin/python -m ophthastat.cli"

# 1. Record the approval: authorised: true, authorised_by: "<name>" in config/protected_access.yaml.
#    Two tests guard the closed gate and are updated in the same commit.
git commit -am "Authorise the protected evaluation, approved by the owner"
git push origin main

# 2. Only the tag may be missing.
$OPHTHASTAT confirm preflight

# 3. The one run. The folder must not exist; creating it reserves the run.
git tag confirm-v1
scripts/protected_run.sh /mnt/project-files/phase_c1

# 4. Commit the aggregates and the log.
git add results/confirmatory governance/protected_access_log.jsonl
git commit -m "Protected evaluation of H1, H2 and H3"
git push origin main
```

With the amendment, its row and a new manifest (`$OPHTHASTAT confirm manifest`) are committed before step 1. This machine may push commits but not tags, so the tag is pushed from the owner's desktop.

## 14. What comes out

In `results/confirmatory/`, all at once or not at all:

| File | Content |
|---|---|
| `REPORT.md` | The [template](PROTECTED_RESULT_TEMPLATE.md), filled: result table, fixed interpretation, shape of the gains, limits |
| `result.csv` | One row per comparison: cohort, gain, 95% interval, raw p, Holm p, sign-flip check, useful size, conclusions, model status |
| `result.json` | The same with full precision, and the diagnostics |
| `manifest.json` | Checksums, commit, sealed predictions |

Aggregates only. Patient-level predictions and losses stay in `artifacts/`, outside Git. The run takes about a minute.

## 15. Interruption and recovery

The start script copies the log to lasting storage every half second.

| What happened | What to do |
|---|---|
| Refused by a check | Nothing was opened. Fix the cause. Start again with approval still valid |
| Stopped or killed before release | **Do not start again.** Tell the owner. A rerun needs an amendment, a new approval that says whether outcomes were open, and a new tag |
| Killed while files were being moved (`releasing` in the log) | `$OPHTHASTAT confirm finish-release`. It checks and moves the finished files. It calculates nothing |
| Machine lost before the run started | Rebuild (below), rehearse, write the manifest, then ask again whether to proceed |
| Machine lost during the run | Rebuild. Put the copied log back into `governance/`. It shows how far the run got. If in doubt, treat outcomes as opened. Then as for a stopped run; the new predictions must have the sealed checksums |
| Machine lost between `releasing` and `released` | The finished result is lost and the gate refuses a rerun. The owner decides. This window lasts a fraction of a second |
| Machine lost after release | Use the copy in `phase_c1/confirmatory` and compare it with its manifest |

**Rebuild.** Clone the repository. Install R from `docs/environment/linux_r_packages.txt` with micromamba, then cmdstanr 1.0.0 and CmdStan 2.39.0. Run `uv sync --locked` and `ophthastat all` (downloads the data and rebuilds the tables; structural processing only). Copy the model files from the private folder to `artifacts/confirm/development/models`. The gate then checks split, models, code and software. This was tried in a fresh clone on this machine, not on a second machine.

**What the lock cannot do.** It covers this repository and its working copies. Another clone or computer cannot see it. The reserved folder and the pushed approval commit guard against that, together with the rule that only one person starts the run.
