"""Family-wise error of the confirmatory procedure, by simulation of patient-level gains.

Everything is simulated. One set of shapes is resampled from development gains centred at zero, so
that their skewness and heavy tails are kept; no development effect enters the results.
"""

import json

import numpy as np
import pandas as pd
from scipy import stats

from . import scoring
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .confirmatory import ALPHA, HYPOTHESES, holm
from .pipeline import write_csv
from .protected_gate import SETTINGS, code_digest, read_yaml

EFFECT = 0.6  # of a false null, in SDs: detected almost always
CONFIGURATIONS = {
    # name: (true effects of [H1 vs M0, H1 vs M1, H2, H3] in SDs, correlation between H1's two gains,
    #        correlation between hypotheses, hypotheses that cannot be evaluated)
    "all null, independent": ((0, 0, 0, 0), 0.3, 0.0, ()),
    "all null, correlated hypotheses": ((0, 0, 0, 0), 0.3, 0.6, ()),
    "all null, H1 comparisons almost the same": ((0, 0, 0, 0), 0.99, 0.0, ()),
    "H1 null in one comparison only": ((0, EFFECT, 0, 0), 0.3, 0.0, ()),
    "H1 null in one comparison only, correlated": ((0, EFFECT, 0, 0), 0.9, 0.6, ()),
    "H1 false, H2 and H3 null": ((EFFECT, EFFECT, 0, 0), 0.3, 0.0, ()),
    "H2 false, H1 and H3 null": ((0, 0, EFFECT, 0), 0.3, 0.0, ()),
    "H3 false, H1 and H2 null": ((0, 0, 0, EFFECT), 0.3, 0.0, ()),
    "only H1 null": ((0, EFFECT, EFFECT, EFFECT), 0.3, 0.3, ()),
    "only H2 null": ((EFFECT, EFFECT, 0, EFFECT), 0.3, 0.3, ()),
    "only H3 null": ((EFFECT, EFFECT, EFFECT, 0), 0.3, 0.3, ()),
    "all null, H2 not evaluable": ((0, 0, 0, 0), 0.3, 0.3, ("H2",)),
    "all null, none evaluable": ((0, 0, 0, 0), 0.3, 0.3, HYPOTHESES),
}
MIRRORED = "development shapes, mirrored"  # a stress test: skewed the other way than any gain seen so far
COLUMNS = {"H1": (0, 1), "H2": (2,), "H3": (3,)}


def p_values(gains: np.ndarray) -> np.ndarray:
    """The plan's test for many data sets at once: (sets, patients) to p, with 1 in the wrong direction."""
    n = gains.shape[1]
    mean, sd = gains.mean(axis=1), gains.std(axis=1, ddof=1)
    p = 2 * stats.t.sf(np.abs(mean) / sd * np.sqrt(n), n - 1)
    return np.where(mean > 0, p, 1.0)


def closed_testing(p: np.ndarray) -> np.ndarray:
    """Rejections by the closure principle: j is rejected if every group that contains j is.

    A group of m is rejected if its smallest p-value is at most 0.05 / m. In theory this equals
    Holm's method, so it checks ``holm`` without sharing its steps.
    """
    k = p.shape[1]
    out = np.ones(p.shape, bool)
    for mask in range(1, 1 << k):
        group = [j for j in range(k) if mask >> j & 1]
        rejected = p[:, group].min(axis=1) <= ALPHA / len(group)
        out[:, group] &= rejected[:, None]
    return out


def correlation(within: float, between: float) -> np.ndarray:
    c = np.full((4, 4), between)
    c[0, 1] = c[1, 0] = within
    np.fill_diagonal(c, 1.0)
    return c


def draw_normal(rng, sets, n, c):
    return rng.standard_normal((sets, n, 4)) @ np.linalg.cholesky(c).T


def development_gains(project: Project) -> dict[str, np.ndarray]:
    """Development gains per patient from cross-validation. They stay in memory."""
    phase2, phase3, phase5 = (project.production_artifacts / f"phase{k}" for k in (2, 3, 5))
    rows = pd.read_parquet(phase2 / "scored.parquet")
    rows = rows[rows.task == "min3"]
    m3 = ("M3", "own_eye")
    gains = [scoring.paired(rows, m3, (c, "own_eye")) for c in ("M0", "M1")]
    rows = pd.read_parquet(phase3 / "scored.parquet")
    rows = rows[(rows.task == "min3") & (rows.repeat == 1)] if "repeat" in rows else rows[rows.task == "min3"]
    gains.append(scoring.paired(rows, ("M4", "own_eye"), m3, "crps"))
    forecasting = pd.concat(gains, axis=1, join="inner").to_numpy()
    eyes = pd.read_parquet(phase5 / "inputs" / "eyes.parquet")
    eyes = eyes[eyes.run == "repeat_1"]
    predicted = pd.read_parquet(phase5 / "r" / "development_predictions.parquet")
    predicted = predicted[(predicted.run == "repeat_1") & (predicted.model == "H3") & (predicted.fold > 0)]
    d = eyes.merge(predicted[["eye_id", "mean"]], on="eye_id", validate="one_to_one")
    outside = {f: d[d.fold != f].groupby("patient_id").y.mean().mean() for f in d.fold.unique()}
    gain = (d.fold.map(outside) - d.y) ** 2 - (d["mean"] - d.y) ** 2
    risk = gain.groupby(d.patient_id).mean().to_numpy()[:, None]
    return {"forecasting": forecasting, "risk": risk}


def shapes(project: Project) -> dict[str, np.ndarray]:
    """The same gains, centred at zero and scaled to SD 1."""
    return {k: (x - x.mean(axis=0)) / x.std(axis=0, ddof=1) for k, x in development_gains(project).items()}


def simulate(name: str, how: str, rule: dict, resampled: dict | None, seed: int) -> dict:
    effects, within, between, missing = CONFIGURATIONS[name]
    n, n_risk = rule["patients"]["forecasting"], rule["patients"]["risk"]
    rng, size = np.random.default_rng([rule["seed"], seed]), 500
    null = {h: h not in missing and any(effects[c] == 0 for c in COLUMNS[h]) for h in HYPOTHESES}
    families, rejections, raw = 0, np.zeros(3), np.zeros(3)
    any_false = 0
    for _ in range(rule["replicates"] // size):
        if how == "normal":
            gains = draw_normal(rng, size, n, correlation(within, between))
        else:
            sign = -1 if how == MIRRORED else 1
            f, r = sign * resampled["forecasting"], sign * resampled["risk"]
            gains = np.concatenate(
                [f[rng.integers(0, len(f), (size, n))], r[rng.integers(0, len(r), (size, n))]], axis=2
            )
        gains = gains + np.array(effects)
        p = np.column_stack(
            [
                np.max([p_values(gains[:, : n_risk if h == "H3" else n, c]) for c in COLUMNS[h]], axis=0)
                if h not in missing
                else np.ones(size)
                for h in HYPOTHESES
            ]
        )
        adjusted = np.array([holm(row) for row in p])
        rejected = adjusted <= ALPHA
        if not np.array_equal(rejected, closed_testing(p)):
            raise AssertionError("Holm's method and closed testing disagree")
        wrong = rejected & np.array([null[h] for h in HYPOTHESES])
        any_false += int(wrong.any(axis=1).sum())
        rejections += rejected.sum(axis=0)
        raw += (p <= ALPHA).sum(axis=0)
        families += size
    error = any_false / families
    se = np.sqrt(max(error * (1 - error), 1 / families) / families)
    return {
        "configuration": name,
        "gains": how,
        "true_nulls": ", ".join(h for h in HYPOTHESES if null[h]) or "none",
        "not_evaluable": ", ".join(missing) or "none",
        "families": families,
        "familywise_error": error,
        "mcse": se,
        "within_limit": bool(error - 1.96 * se <= ALPHA),
        **{f"rejected_{h}": rejections[i] / families for i, h in enumerate(HYPOTHESES)},
        **{f"raw_p_below_0.05_{h}": raw[i] / families for i, h in enumerate(HYPOTHESES)},
    }


def same_as_the_plan(rng, resampled: dict | None, n: int) -> float:
    """Largest difference between the fast p-values and ``scoring.confirmatory_test``."""
    gains = [rng.standard_normal((100, n))]
    if resampled:
        gains.append(resampled["forecasting"][rng.integers(0, len(resampled["forecasting"]), (100, n)), 0])
    x = np.concatenate(gains)
    one = np.array([scoring.confirmatory_test(pd.Series(g), 1, 0)["p"] for g in x])
    return float(np.abs(one - p_values(x)).max())


def multiplicity(project: Project, output: str | None = None, scale: float = 1.0) -> bool:
    """Write ``results/rehearsal/multiplicity.csv``. Returns whether every error rate is within 0.05."""
    project = choose_output(project, scale != 1, output)
    rule = dict(read_yaml(project, SETTINGS)["multiplicity"])
    rule["replicates"] = max(500, round(rule["replicates"] * scale))
    resampled = shapes(project) if (project.production_artifacts / "phase5" / "r").exists() else None
    rows = []
    for how in ("normal", *(["development shapes", MIRRORED] if resampled else [])):
        for name in CONFIGURATIONS:
            if how != "normal" and ("correlated" in name or "almost" in name):
                continue  # resampled patients keep the correlation they have
            rows.append(simulate(name, how, rule, resampled, len(rows)))
            print(f"multiplicity, {how}: {name}: {rows[-1]['familywise_error']:.4f}", flush=True)
    table = pd.DataFrame(rows)
    folder = project.results / "rehearsal"
    write_csv(table, folder / "multiplicity.csv")
    planned = table[table.gains != MIRRORED]
    passed = bool(planned.within_limit.all())
    difference = same_as_the_plan(
        np.random.default_rng(rule["seed"]), resampled, rule["patients"]["forecasting"]
    )
    record = {
        "passed": passed and difference < 1e-9,
        "largest_familywise_error": float(planned.familywise_error.max()),
        "largest_in_the_mirrored_stress_test": float(table.familywise_error[table.gains == MIRRORED].max())
        if resampled
        else None,
        "limit": ALPHA,
        "largest_difference_from_the_frozen_test": difference,
        "holm_equals_closed_testing_in_every_family": True,
        "families": int(table.families.sum()),
        "commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
        "code_sha256": code_digest(project),
    }
    text = json.dumps(record, indent=1) + "\n"
    (folder / "multiplicity.json").write_text(text, encoding="utf-8", newline="\n")
    return record["passed"]
