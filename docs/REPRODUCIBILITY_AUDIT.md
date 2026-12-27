# Reproducibility audit

**Section 1 was committed before the first rebuild on another machine.** Section 2, the results, was added afterwards.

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

## 2. Results

**Two rebuilds were made from fresh clones of commit `0ea4501`, on 27 December 2026.** **Data and cohort tables are exact on both machines. In the second Linux clone every rebuilt table is exact. On Windows every table made from real patients that was rebuilt agrees; a few cells of simulated data fall outside the limits and are listed.** No rebuilt number changes a conclusion.

### Machines

| | Production and second Linux clone | Windows desktop (second physical machine) |
|---|---|---|
| System | Linux container, 4 processor cores | Windows 11 Home, build 26300; AMD Ryzen 5 7600X; 31 GB of memory |
| Python, R | 3.13.18, 4.6.2 | 3.13.15, 4.6.2 |
| CmdStan, compiler | 2.39.0, GCC | 2.39.0, built with Rtools45, installed for the user only |
| Quarto | 1.11.10 | 1.11.10 |

### Set-up

| Check | Linux clone | Windows |
|---|---|---|
| Python packages from `uv.lock` | Restored in 6 s | Restored in 6 s |
| R packages from `renv.lock` | Production library reused, **not restored again** | 77 of 77 restored at the locked versions in 1.6 minutes, after installing `renv` by hand |
| CmdStan and compiler | Production copy reused | Installed and built |
| Raw data from their publishers | 21 files, checksums correct | 21 files, checksums correct |
| Split into development and protected people | Same checksum | Same checksum |
| 12 cohort and description tables | 12 exact | 12 exact |

### Full rebuilds of results

| Phase | Files | Linux clone | Windows |
|---|---|---|---|
| Data, cohorts, description | 12 | **Exact** | **Exact** |
| 2, mixed models on real data | 28 | **Exact** (24 minutes) | **27 of 28 agree**: 8 exact, 18 numerical, 1 statistical. **1 has cells outside** (82 minutes) |
| 4B, joint models, synthetic | 20 | **Exact** (33 minutes) | **17 of 20 agree**: 5 exact, 12 numerical. **3 have cells outside** (20 minutes) |
| 5, risk model | 24 | **Exact** (43 minutes) | **All 24 agree**: 12,293 cells exact, 2 numerical (about 2 hours, one core) |
| 6A, trial simulator | 18 | Untested in full in this clone | **All 18 agree**: 17 exact, 1 numerical (24 minutes) |
| 6B, enrichment | 24 | Untested in full in this clone | **All 24 agree**: 160,655 cells exact, 1 numerical (101 minutes) |
| 4A, baseline RNFL | | Untested in full | Untested in full |
| 7, robustness | | Untested in full | Untested in full |
| 3, Bayesian models (11.5 hours) | | Untested in full | Untested in full |
| Protected evaluation | | **Not rebuilt, on purpose** | **Not rebuilt, on purpose** |

**On Windows, 362,744 of 362,781 compared cells (126 tables) are within the limits, and 37 are not.** Some runs there overlapped, so the times are not clean benchmarks.

"Untested in full" does not mean untested code: the tests below run each of these phases in a shortened form (level 4, partial). **A shortened run shows that the code works. It does not show that the results are the same.**

### Cells outside tolerance on Windows

**Phase 2: 13 of 9,493 cells, all in `simulation_recovery.csv`, a table of simulated data.** Every table from real patients agrees. Of all 28, 8 are exact, 18 numerical and 1 statistical.

| Column | Cells | Difference |
|---|---|---|
| Share of simulated fits that were singular | 6 | 0.001 to 0.003 |
| Share that had to be simplified | 6 | 0.001 to 0.003 |
| Share with a warning | 1 | 0.002 against 0 |

**Phase 4B: 24 of 129,102 cells, in 3 of 20 tables.** 126,202 cells are exact, 2,872 numerical and 4 statistical.

| Table | Cells | Difference |
|---|---|---|
| `fits.csv`, fits that did not converge | 12 | 1 to 7 fits of 1,000 per setting; the largest is 20 against 13. In total 66 against 62 |
| `lei_fits.csv`, fits that converged | 3 | 499 against 500 (twice), 98 against 100 |
| `gains.csv`, share of cohorts in which one model is better | 7 | 0.001 each, one cohort of 1,000 |
| `gains.csv`, gain in percent | 2 | −7.700 against −7.686, computed from a gain that is itself within tolerance |

**No estimate, standard error or interval limit is among these cells, except for the two percentages, and no reported conclusion changes.** Most are counts of fits at the edge of a numerical limit. The likely cause, which was not tested, is a small difference in floating-point arithmetic between the systems. The second Linux clone shows none of these differences. The rules fixed in advance have no level for such counts, and they were not changed afterwards.

### Tests and rehearsal

| Check | Linux, final code | Windows, at `0ea4501` |
|---|---|---|
| Python tests without R | 537 passed, 0 failed, 0 skipped | 506 passed, 0 failed, 6 skipped before the data were present |
| End-to-end tests with R and CmdStan | 32 passed, 0 failed, 0 skipped | 25 passed; the 7 that need CmdStan were run later and passed |
| Tests on real data | In the first row | 2 passed; 1 skipped because it needs results of Phase 7 kept outside Git |
| R package tests | 247 passed (Phase 4B) | 247 passed, 0 failed, 0 skipped |
| Rehearsal of the protected evaluation on made-up data | 31 of 31 scenarios as expected (Phase C0) | 31 of 31 as expected, 7.9 minutes |
| Released confirmatory files | Checksums unchanged | Checksums unchanged |
| Output isolation | Shortened runs wrote only to `scratch/` | Same |

### What the second machine taught

- **The README was wrong.** `renv::restore` fails on a computer without `renv`. The README now installs it first.
- **Windows is slower.** R's parallel function uses one core there, so Phase 2 takes about 82 minutes instead of about half an hour. The README now says so. The code was left as it is.
- **Phase 7 cannot run on its own.** It reads patient-level files of Phases 2, 3 and 4A that are kept outside Git, so those phases, including the 11.5 hours of Phase 3, must run first. The README did not say so. It does now.
- **Three figures and one record differ as files** after `ophthastat all` on Windows: fonts and dates. The tables behind them are exact.

### Not verified

- **macOS.** The MacBook Air could not be reached. Nothing in this study has been run on it.
- **The full Bayesian run (Phase 3)** on any machine but the first. Its programs compile and pass their shortened tests on Windows.
- **Full runs** of the phases marked untested in the table. Phase 4A would take about 9 to 10 hours on Windows. Phase 7 also needs Phase 3.
- **Rendering on Windows.** The documents were rendered on Linux only.
- **The hosted checks.** GitHub starts no job.
- **The protected evaluation.** It was run once and cannot be repeated without a new approval. Only its files and its rehearsal were checked.
- **Independent people.** Both rebuilds used the same code. They would not find an error in that code.

### Commands used

```
git clone https://github.com/srthota11-byte/ophthastat.git && cd ophthastat
uv sync --locked
uv run ophthastat all
uv run ophthastat phase2
uv run ophthastat phase4b --workers 4      # 5 on Windows
uv run python -m ophthastat.reproduce --reference ACCEPTED_RESULTS --out OUTPUT --only phase2/
uv run pytest -m "not needs_r"
uv run pytest -m needs_r
uv run ophthastat confirm rehearse --output development
```
