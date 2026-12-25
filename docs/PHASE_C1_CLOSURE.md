# Phase C1 closure: the confirmatory evaluation

**Accepted by the owner at documentation-review level on 25 December 2026.** This page records what was accepted. It changes nothing in it.

## Result, unchanged

| Hypothesis | Holm p | Conclusion |
|---|---|---|
| H1: M3 forecasts better than both M0 (mean of the eye's earlier exams) and M1 (a line per eye) | 0.0027 | Supported; practical size uncertain |
| H2: M4 forecasts better than M3 | 0.6636 | Not shown |
| H3: baseline age, MTD and PSD predict the later slope | 0.0814 | Not shown |

"Not shown" is not evidence that there is no effect. Full result: [REPORT.md](../results/confirmatory/REPORT.md).

## Commits

| What | Commit |
|---|---|
| Execution: the code, plan and approval that ran | `c427c136c2455bd97ddf41af4d14a38f957e1cd0`, tag `confirm-v1` |
| Result and access log committed | `bdede97` |
| Completion: documentation and tests | `bfb0830` |

The tag exists only on the machine that ran it, because that machine cannot push tags. The commit above identifies the same state.

## Checksums (SHA-256)

| File | Checksum |
|---|---|
| `results/confirmatory/REPORT.md` | `92055613eebeeb31b11bdb4c24389988538c8c3ad1735dbc172484513138e393` |
| `results/confirmatory/result.csv` | `d96016f173b9ea702828162a59a84f860bce531568367839c7da8dd0e959f8e3` |
| `results/confirmatory/result.json` | `7bef6c4ab8e73316cb86b72f6be4328701269886ad20b8896a5b4ff837b7532d` |
| `results/confirmatory/manifest.json` | `592008e1b2139d9d3c7c702b8f906d43ca1b904f6dead47389f3aed2c3a0ff60` |
| `governance/protected_access_log.jsonl` | `327601b6f2cfc48eb375086c8d845bd16a0d0dc0ec81ade85c51099c206ea937` |

The first three equal the entries in the result's own manifest, and the manifest equals the entry in the access log. A test compares all five on every run.

## Checks made for this closure

| Check | Result |
|---|---|
| Frozen models, hypotheses, evaluation code, patient split and plan | Unchanged: the gate's own comparison with the execution manifest passes |
| The approval for one run | Used up, and recorded so in [`protected_access.yaml`](../config/protected_access.yaml). The gate is closed again |
| A further run | Refused for three separate reasons: no approval; the set was already opened and released; the tag is at another commit. Shown with `ophthastat confirm preflight`, which opens nothing. The run command itself was not tried on the real data, because a refused attempt would be added to the log. Its refusal is tested on made-up studies |
| Protected data for this closure | No protected table was opened, and nothing was recalculated |

## Statements that stay in force

- **Access before the run.** Protected measurements were processed for structural verification. Protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md).
- **Reversed skew.** In a stress test with gains skewed the opposite way to development, the H2 test raised the family-wise error to 7.4%. The observed gains were shaped like development gains. That is weak reassurance only. The descriptive diagnostics are part of the released report and changed no decision.
- **Correction.** The README and a message of 25 December called M0 "the last value". M0 is the mean of the eye's earlier exams. The released files never had this error.
