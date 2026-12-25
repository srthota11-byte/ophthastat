# Protected evaluation: specification (Phase C0)

**Status: preparation only. The gate is closed. Protected measurements were processed for structural verification, but no protected forecast, score or test exists ([audit](PROTECTED_DATA_AUDIT.md)).** Version C0.2. The first version was written before the evaluation code and its rehearsal. The [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) and the [frozen hypotheses](FROZEN_HYPOTHESES.md) come first wherever this document differs from them. It changes no hypothesis, model, loss, test or threshold. Sections 12 and 13 list what was added after the first version.

## 1. What will be tested

| | H1 | H2 | H3 |
|---|---|---|---|
| Model | M3 (`lme4`) | M4 (Stan, skewed slopes) | Mixed regression on age, MTD, PSD |
| Comparator | M0 **and** M1 | M3 (Stan) | One constant: development patients' mean slope |
| Loss per eye | Absolute error | CRPS | Squared error of the later slope |
| Training patients | 1,423 development | 1,423 development | 456 development |
| Protected cohort | 323 patients, 556 eyes | the same | 205 patients, 337 eyes |
| Useful size | 0.10 dB | 0.05 dB | Out-of-sample R² of 0.05 |

Protected cohort sizes come from the counts published in Phase 1 (`results/partition_counts.csv`). No other model takes part.

## 2. Two namespaces

One program runs in two namespaces. They share the code and nothing else.

| | Real | Synthetic |
|---|---|---|
| Authorisation file | `config/protected_access.yaml` | `config/synthetic_access.yaml`, which exists only inside throwaway rehearsal folders |
| Run tag | `confirm-v1` | `rehearsal-v1` |
| Execution manifest | `config/protected_execution_manifest.yaml` | `config/synthetic_execution_manifest.yaml` |
| Protected tables | `data/protected/uwhvf` | `data/synthetic/protected` |
| Access log | `governance/protected_access_log.jsonl` | `governance/synthetic_access_log.jsonl` |
| Patient numbers | must start with `uwhvf:` | must start with `synthetic:` |

- The synthetic namespace **refuses to start in a folder that holds real data** (`data/raw`, `data/processed`, `data/private` or `data/protected`).
- The real namespace ignores the synthetic authorisation file, and refuses an authorisation marked synthetic.
- Each namespace refuses tables whose patient numbers belong to the other.
- Rehearsals run in a new folder with its own Git history. It holds a copy of the committed code and made-up data only.

## 3. Commands

| Command | What it does | Reads protected tables |
|---|---|---|
| `ophthastat confirm prepare` | Fits the population models on development patients | No |
| `ophthastat confirm rehearse` | Runs every synthetic scenario through the real orchestration | No (made-up data) |
| `ophthastat confirm multiplicity` | Simulates the family-wise error of the procedure | No |
| `ophthastat confirm reference` | Writes the development reference ranges of the [descriptive diagnostics](GAIN_DIAGNOSTICS_SPECIFICATION.md) | No |
| `ophthastat confirm diagnostics` | Validates those diagnostics on made-up studies | No |
| `ophthastat confirm manifest` | Writes the execution manifest | No |
| `ophthastat confirm preflight` | Checks every condition of the gate and changes nothing | No |
| `ophthastat confirm template` | Writes the [empty result report](PROTECTED_RESULT_TEMPLATE.md) | No |
| `ophthastat confirm run` | **The one protected evaluation.** Refused while the gate is closed | Only after every check passes |
| `ophthastat confirm finish-release` | Moves a finished result into place if the run was killed during its release. Calculates nothing | No |

## 4. Development models

Fitted once, before the run, to development patients only. The run reads the stored files and **never fits a model**. This agrees with section 7 of the plan: population parameters come from development patients, and only the conditioning on a new eye's own history happens at prediction time.

| File (outside Git) | Contents |
|---|---|
| `M3_lme4.rds` | Fixed effects and variances from `fit_population` |
| `M3_stan.rds`, `M4_stan.rds` | 1,000 thinned posterior draws from `fit_checked`, with the frozen priors, sampling rule and seeds |
| `H3.rds` | Coefficients and variances from `fit_risk` |
| `comparator.json` | The H3 constant |
| `models.json` | Training membership and data digests, seeds, software, convergence, and a SHA-256 for each file above |

The files hold population quantities, not patients. The manifest repeats their checksums, and the run stops if one differs. The Stan fits must also equal the Phase 3 fits, which used the same data, code and seeds.

## 5. Order of the run

1. **Gate.** All checks of section 6. Any failure is logged and stops the run.
2. **Inputs.** Only landmarks, histories and baseline predictors are read. The two outcome tables stay closed.
3. **Checks.** Cohort sizes, patient numbers, dates before the landmark, no patient shared with training.
4. **Predictions.** A separate R process gets a folder with inputs and models. No outcome exists in it.
5. **Seal.** Every prediction file is written, checksummed and logged.
6. **Outcomes.** Opened only against a valid seal, which is checked again.
7. **Scores.** All three hypotheses, from the sealed files.
8. **Shape of the gains.** Descriptive diagnostics, after all decisions. A failure here is reported and stops nothing.
9. **Release.** Every result file is written to a private folder, then moved into place in one step.

Nothing about size, direction or significance is printed or logged before step 9.

## 6. Gate

The run needs **every** item. `preflight` lists all of them and says which fail.

| Check | Passes if |
|---|---|
| Namespace | The authorisation belongs to this namespace; the folder is of the right kind |
| Approval | `authorised: true` and a named approver |
| Hypotheses | All three have a frozen commit, and each is in the history |
| First use | No other run is in progress. The log holds no earlier opening, or an approved rerun applies (section 9). No files of an unlogged run exist, and no working copy of this repository has opened the tables without this log saying so |
| Working tree | No uncommitted change, apart from the access log |
| Tags | The plan tag exists; the run tag is at the current commit |
| Plan | The plan's checksum is the recorded one |
| Frozen files | Every checksum in `config/protected_run_manifest.yaml` matches, and so do the H1 and H2 table and the H3 section |
| Evaluation code | Every checksum in the execution manifest matches, and the running program is the one in this folder |
| Patient split | The recomputed membership hash equals the plan's |
| Models | Every model file matches its checksum; training patients and data match their digests |
| Rehearsal | The recorded rehearsal passed with exactly this code |
| Software | R, Python and package versions equal a rehearsed environment |
| Tables | The protected files exist. They are not opened |

## 7. Details the plan leaves open

These had no fixed value. They are fixed here, before any protected outcome, in [`config/protected_evaluation.yaml`](../config/protected_evaluation.yaml). None changes a model or test.

| Detail | Choice | Reason |
|---|---|---|
| Random seed of the H2 forecasts | 20270401, eyes in order of eye number | `forecast_bayes` draws random numbers for M4 |
| Sign flips | 100,000, seed 20270402 | The plan names the check but no number |
| Bootstrap seeds | H1 and H2: `config/models.yaml`; H3: `config/risk_models.yaml` | The seeds already used in Phases 2 to 5 |
| When the sign-flip check "disagrees" | Holm's method is repeated with the sign-flip p-values. A different decision for a hypothesis is a disagreement | The plan compares conclusions about significance, and those follow Holm's method |
| Practical size of H1 | The weaker of the two comparisons decides | H1 needs both |
| M3 (Stan) not converged | H2 gets p = 1 | H2 needs both models |

## 8. Statistics and release

- **Gain:** loss of the comparator minus loss of the model, averaged over a patient's eyes. One value per patient.
- **Test:** `scoring.confirmatory_test`. **Interval:** 95% patient bootstrap with 10,000 resamples and fixed development parameters.
- **Family:** H1 (larger p), H2, H3 with Holm's method at 0.05. A hypothesis that cannot be evaluated stays in with p = 1.
- **Wording:** the four phrases of section 10 of the plan, chosen by the program.
- **Files:** `results/confirmatory/` appears as a whole or not at all: `result.json`, `result.csv`, `REPORT.md` and `manifest.json` (checksums, commit, seal, models). The fields are fixed in [`config/confirmatory_result_schema.json`](../config/confirmatory_result_schema.json).
- **A result that is not significant is "Not shown".** It is not evidence of equal performance or of no predictive information.

## 9. Failures and recovery

| Event | Result | Next step |
|---|---|---|
| A gate check fails | Refused and logged; nothing opened | Fix the cause and try again |
| A development model did not converge | Its hypothesis gets p = 1; the others continue | None |
| A baseline predictor is missing for a protected eye | H3 gets p = 1; the others continue | None |
| A table is missing, or sizes, dates or patient numbers are wrong | Stopped before outcomes | Rerun only as below |
| Interrupted or crashed before outcomes | Stopped; no result | Rerun only as below |
| Interrupted or crashed after outcomes were opened, before release | Stopped; no result and no statistic shown | Rerun only as below. The approver must state that outcomes had been opened |
| Killed after the last calculation, before the files were moved | The finished result waits, with its checksum in the log. A rerun is refused | `confirm finish-release` moves it if every checksum matches |
| Interrupted after release | The result stands | No rerun |

**Rerun.** The program never reruns itself. A stopped run keeps the gate shut. The plan allows a rerun after a crash if no score was seen and an amendment is logged first. So a rerun needs all of these:

1. A dated amendment in the plan that says what failed and what was fixed. The fix may not change a specification.
2. A new written approval in the authorisation file, naming the stopped run, the amendment, and whether outcomes had been opened:
   `rerun: {of: <run>, amendment: <number>, outcomes_opened: <true or false>}`
3. A new rehearsal, manifest and run tag if any code changed.

If the stopped run had sealed its predictions, the new predictions must have the same checksums. Otherwise the rerun stops before outcomes. One rerun per amendment.

The log is append-only. Each line holds the checksum of the line before it, so an edited log is detected.

## 10. Rehearsal

One made-up study is generated, passed through the real cohort code, and fitted. Predictions do not depend on outcomes, so each scenario then **plants outcomes with a known effect** and runs the full command. A program written separately in R recomputes the results.

| # | Scenario | Expected |
|---|---|---|
| 0 | Outcomes from the generating model, nothing planted | Completes; equals the reference |
| 1 | No improvement | Three times "Not shown" |
| 2 to 4 | Improvement for H1, H2 or H3 only | Only that one is supported |
| 5 | Improvement for all | Three supported |
| 6 | Improvement below the useful size, in two runs: H1 with H3, and H2 | "Detectable, too small to matter in practice" |
| 7 | Wrong direction | p = 1 for all |
| 8 | Missing inputs: a predictor value; a whole table; an eye | H3 gets p = 1; refused; stopped before outcomes |
| 9 | M4 does not converge | H2 gets p = 1; H1 and H3 as in scenario 5 |
| 10 | One patient with an extreme loss | Completes; equals the reference |
| 11 | Two eyes per patient, second eyes copied | Same patients, no gain in precision |
| 12 | Temporal leakage: a late history row; a late predictor; changed future values | Stopped twice; identical predictions |
| 13 | A frozen file, other code, a model or the patient split altered | Refused |
| 14 | Run tag missing or old; uncommitted file; no approval; synthetic approval used on the real gate | Refused |
| 15 | Killed before outcomes, after outcomes, and during release | No result; next attempt refused; one approved rerun, or the release, completes |
| 16 | Every diagnostic fails | Decisions unchanged; diagnostics reported as not available |
| 17 | Four processes start the same run together | One completes; three are refused and logged |

Planted effects test the program. They say nothing about patients.

**Family-wise error** is simulated separately with patient-level gains under global and partial nulls, correlated hypotheses, strongly correlated H1 comparisons, and one or three unavailable hypotheses. Gains are normal in one set. In another they are resampled from development differences centred at zero, which shows what skewed losses do to the t-test. **If the error exceeds 0.05 by more than simulation error, work stops and the problem is reported before anything else.**

## 11. What Phase C1 would need

Nothing below has been done, and Phase C0 does not authorise it. The [rehearsal report](PROTECTED_REHEARSAL_REPORT.md) gives the commands.

1. The owner reviews Phase C0 and approves the protected run in writing.
2. That approval is committed to `config/protected_access.yaml`.
3. `ophthastat confirm preflight` shows only the missing tag.
4. `confirm-v1` is created at that commit.
5. `ophthastat confirm run`, once.
6. All three results are committed with the access log and reported together, whatever they show.

The model files, the development and protected tables, and the rehearsed software must be on the machine that runs it.

## 12. Additions after the first version

The first version was committed before the code (`c28ed51`). Writing the code added these points. None concerns a hypothesis, model, loss, test, threshold or seed.

- The command `finish-release`, the log event `releasing`, and the row on a kill during release.
- Scenario 6 became two runs. In the made-up study, no single set of outcomes made the gains of H1, H2 and H3 all significant and below their useful sizes.
- Scenarios 8, 12, 13, 14 and 15 test more faults than first listed.
- A folder with files of an unlogged run is refused.
- Four more files are checksummed: two Python modules that the run imports, and the R package's `DESCRIPTION` and `NAMESPACE`.
- The simulation of the family-wise error got a stress test chosen afterwards (post hoc): development gains with their skew reversed. It is reported apart and does not count towards the pass rule above, because no data so far have that shape.
- One old test was removed. It hashed protected point values to show that no exam lies on both sides of the split. Tests may now read only eye and patient numbers from protected tables.

## 13. Version C0.2, after the review of Phase C0

None of these changes a hypothesis, model, loss, test, interval, threshold or seed.

- **One run at a time.** Synthetic tests showed that two runs started at the same moment could both pass the gate, because the checks and the log entry were separate steps. Both now happen under one lock, which is held until the release. The lock, and a list of opened runs, sit in the repository's shared Git folder, so they also cover other working copies (Git worktrees). The operating system frees the lock if the process dies. `preflight` may create the empty lock files.
- **Log entries** are written under a second lock, so simultaneous attempts cannot damage the log.
- **Descriptive diagnostics** of the gains, in [their own specification](GAIN_DIAGNOSTICS_SPECIFICATION.md). The result file has a new part, `diagnostics`, and the report a new section. The program decides everything else first.
- **A start script**, `scripts/protected_run.sh`, copies the access log to lasting storage while the run goes on.
- Scenarios 16 and 17.
- A separate clone, or another computer, cannot see the lock. The start script reserves a folder on shared storage for that reason.
