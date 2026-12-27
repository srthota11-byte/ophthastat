# Reproducibility audit

**Section 1 was committed before the first rebuild on another machine.** The results are added below it afterwards.

## 1. Rules fixed in advance

### What is rebuilt, and where

| Machine | What |
|---|---|
| Windows desktop, a second physical machine | Fresh clone; packages from the lock files; raw data from their publishers; cohorts and partitions; tests; full runs of as many phases as time allows, the quick ones first; CmdStan if it can be installed without changing the system; the protected-run rehearsal on made-up data |
| Linux container, where the results were made | A second fresh clone, to separate "another run" from "another machine" |
| MacBook Air | Only if it can be reached |

**Never rebuilt:** the protected evaluation. Its released files are compared by checksum only.

### Five levels

| Level | Meaning |
|---|---|
| 1. Exact | The table has the same text |
| 2. Numerical | Every number differs by at most 0.0005, or by at most 0.1% of its value. The study never shows more than four decimals, and mostly three |
| 3. Statistical | Every remaining difference is at most 4 Monte Carlo standard errors of a difference between two runs, or 10% of the width of the interval in the same row |
| 4. Partial | A shortened run finished without an error. **It shows that the code works, not that the results are the same** |
| 5. Untested | |

A cell that fits none of the first three is **outside** and is listed and explained, never dropped. A table gets the worst level among its cells. Text and yes-or-no cells must be equal. Running times, memory and sampler diagnostics are not compared, and neither are image files. The rules are in [`reproduce.py`](../python/ophthastat/reproduce.py).

**Stan is not expected to give identical draws** with another compiler or processor. For Bayesian tables level 3 is the goal, and level 4 is reported as such if the full run of about 12 hours is not made.
