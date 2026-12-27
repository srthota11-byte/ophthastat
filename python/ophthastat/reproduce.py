"""Compares rebuilt result tables with the committed ones, cell by cell.

    python -m ophthastat.reproduce --reference FOLDER --rebuilt results --out FOLDER

The tolerances below were committed before the first rebuild on another machine. Every cell gets the
first level that fits, and a file gets the worst level among its cells:

* ``exact``: the same text.
* ``numerical``: a difference of at most 0.0005, or 0.1% of the value. The study shows three decimals.
* ``statistical``: a difference of at most 4 Monte Carlo standard errors of a difference between two
  runs, or 10% of the width of the interval in the same row.
* ``outside``: anything else, a changed word or a missing row included. Needs an explanation.

Running times, memory and sampler diagnostics describe a run, not a result, and are left out. Figures and
manifests are not compared. Confirmatory results are never rebuilt, so they are left out too.
"""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

LEVELS = ("exact", "numerical", "statistical", "outside")
ABSOLUTE, RELATIVE = 5e-4, 1e-3
MONTE_CARLO_ERRORS, SHARE_OF_INTERVAL = 4 * np.sqrt(2), 0.10
RUN_COLUMNS = re.compile(
    r"seconds|memory|iterations|steps|^ess|_ess_|lowest_ess|rhat|ebfmi|divergen|treedepth|commit|_in_mcse$"
)
LEFT_OUT = (
    "confirmatory/",
    "report/",
    "reproduction/",
    "final/",
    "phase3/benchmark",
    "phase3/python_versions",
)


def _numbers(x: pd.Series) -> np.ndarray:
    return pd.to_numeric(x, errors="coerce").to_numpy(float)


def _allowance(d: pd.DataFrame, column: str) -> np.ndarray:
    """What sampling alone may change in this column, by row; zero where the row does not say."""
    size = np.zeros(len(d))
    stem = re.sub(r"_(low|high)$", "", column)
    for name in (f"{column}_mcse", f"{stem}_mcse", "mcse"):
        if name in d and name != column:
            size = np.fmax(size, MONTE_CARLO_ERRORS * np.abs(_numbers(d[name])))
            break
    for low, high in ((f"{stem}_low", f"{stem}_high"), ("low", "high")):
        if low in d and high in d:
            size = np.fmax(size, SHARE_OF_INTERVAL * np.abs(_numbers(d[high]) - _numbers(d[low])))
            break
    return size


def compare_tables(reference: pd.DataFrame, rebuilt: pd.DataFrame) -> pd.DataFrame:
    """One row for each compared cell: level, both values and their difference."""
    if list(reference.columns) != list(rebuilt.columns) or len(reference) != len(rebuilt):
        shape = f"{reference.shape} against {rebuilt.shape}, or other columns"
        return pd.DataFrame([("", -1, shape, "", np.nan, "outside")], columns=CELLS)
    parts = []
    for column in reference.columns:
        if RUN_COLUMNS.search(column):
            continue
        a, b = reference[column].fillna(""), rebuilt[column].fillna("")
        x, y = _numbers(a), _numbers(b)
        difference = np.abs(x - y)
        same = (a == b).to_numpy()
        near = difference <= np.maximum(ABSOLUTE, RELATIVE * np.abs(x))
        sampled = difference <= _allowance(reference, column)
        level = np.select([same, near, sampled], LEVELS[:3], LEVELS[3])
        parts.append(
            pd.DataFrame(
                {"column": column, "row": range(len(a)), "reference": a.to_numpy(), "rebuilt": b.to_numpy(),
                 "difference": np.where(same, 0.0, difference), "level": level}
            )
        )  # fmt: skip
    return pd.concat(parts, ignore_index=True)


CELLS = ["column", "row", "reference", "rebuilt", "difference", "level"]


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def compare(reference: Path, rebuilt: Path, only: tuple = ()) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The level of every table, and every cell outside the tolerances."""
    files, outside = [], []
    for path in sorted(reference.rglob("*.csv")):
        name = path.relative_to(reference).as_posix()
        if name.startswith(LEFT_OUT) or (only and not name.startswith(only)):
            continue
        other = rebuilt / name
        if not other.is_file():
            files.append({"file": name, "level": "not rebuilt"})
            continue
        cells = compare_tables(_read(path), _read(other))
        counts = cells.level.value_counts().reindex(LEVELS, fill_value=0)
        worst = max(LEVELS.index(x) for x in cells.level.unique())
        files.append({"file": name, "level": LEVELS[worst], "cells": len(cells), **counts})
        outside.append(cells[cells.level == "outside"].assign(file=name))
    return pd.DataFrame(files), pd.concat(outside or [pd.DataFrame(columns=CELLS)], ignore_index=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--rebuilt", type=Path, default=Path("results"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", nargs="*", default=[], help="folders or files, for example phase2/")
    args = parser.parse_args(argv)
    files, outside = compare(args.reference, args.rebuilt, tuple(args.only))
    args.out.mkdir(parents=True, exist_ok=True)
    files.to_csv(args.out / "tables.csv", index=False, lineterminator="\n")
    outside.to_csv(args.out / "outside.csv", index=False, lineterminator="\n")
    print(files.assign(phase=files.file.str.split("/").str[0]).groupby(["phase", "level"]).size().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
