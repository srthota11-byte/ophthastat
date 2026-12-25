"""Reference ranges of the gain diagnostics, and their validation. Development and made-up data only.

docs/GAIN_DIAGNOSTICS_SPECIFICATION.md, sections 4, 6 and 7. This is not part of the protected run.
"""

import json

import numpy as np
import pandas as pd
from scipy import stats

from . import gain_diagnostics as gd
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .multiplicity import development_gains, p_values
from .pipeline import write_csv
from .protected_gate import SETTINGS, read_yaml

COLUMNS = {
    "H1 against M0": ("forecasting", 0),
    "H1 against M1": ("forecasting", 1),
    "H2 against M3": ("forecasting", 2),
    "H3 against development mean slope": ("risk", 0),
}
WRONG_LABEL_LIMIT = 0.05


def studies(rule: dict, patients: dict, project: Project, salt: int):
    """For each comparison: its development gains and made-up studies of the protected size without effect."""
    gains = development_gains(project)
    for i, (name, (cohort, column)) in enumerate(COLUMNS.items()):
        own = gains[cohort][:, column]
        rng = np.random.default_rng([rule["seed"], salt, i])
        centred = own - own.mean()
        yield name, own, centred[rng.integers(0, len(own), (rule["studies"], patients[cohort]))], rng


def rounded(values) -> list[float]:
    return [float(f"{v:.4g}") for v in np.atleast_1d(values)]


def write_reference(project: Project) -> dict:
    """Write config/gain_shape_reference.json: aggregates that the protected run compares with."""
    settings = read_yaml(project, SETTINGS)
    rule, patients, out = settings["diagnostics"], settings["multiplicity"]["patients"], {}
    for name, own, drawn, _ in studies(rule, patients, project, salt=1):
        ranges = {
            m: {"development": rounded(np.quantile(v, [0.025, 0.975]))} for m, v in gd.measures(drawn).items()
        }
        for v in ranges.values():  # reversing the sign of every gain reverses the sign of both measures
            v["mirrored"] = [-v["development"][1], -v["development"][0]]
        out[name] = {
            "studied_patients": patients[COLUMNS[name][0]],
            "development_patients": len(own),
            "ranges": ranges,
            "false_improvement": {
                "development": rounded((p_values(drawn) <= gd.ALPHA).mean())[0],
                "mirrored": rounded((p_values(-drawn) <= gd.ALPHA).mean())[0],
            },
            "absolute_gain_p99": rounded(np.quantile(np.abs(own), 0.99))[0],
        }
    body = {
        "about": "Aggregates of development gains (cross-validation), resampled to the protected size. "
        "Written by `ophthastat confirm reference`. docs/GAIN_DIAGNOSTICS_SPECIFICATION.md, section 4.",
        "studies": rule["studies"],
        "comparisons": out,
    }
    text = json.dumps(body, indent=1) + "\n"
    (project.root / gd.REFERENCE).write_text(text, encoding="utf-8", newline="\n")
    return body


def labels(drawn: np.ndarray, ranges: dict) -> np.ndarray:
    """``gain_diagnostics.label`` for many studies."""
    places = []
    for m, v in gd.measures(drawn).items():
        inside = [(v >= ranges[m][k][0]) & (v <= ranges[m][k][1]) for k in ("development", "mirrored")]
        places.append(
            np.select([inside[0] & inside[1], *inside], ["both", "development", "mirrored"], "neither")
        )
    return np.array([gd.label(p) for p in zip(*places, strict=True)])


def skewness_adjusted(d: np.ndarray) -> np.ndarray:
    """Johnson's t-test for skewed data: whether each study finds an improvement."""
    n = d.shape[1]
    mean, sd = d.mean(axis=1), d.std(axis=1, ddof=1)
    third = ((d - mean[:, None]) ** 3).mean(axis=1)
    t = np.sqrt(n) * (mean + third / (6 * sd**2 * n) + third * mean**2 / (3 * sd**4)) / sd
    return t > stats.t.ppf(1 - gd.ALPHA / 2, n - 1)


def slow_methods(d: np.ndarray, resamples: int, rng) -> dict[str, np.ndarray]:
    """The sign-flip check and a bootstrap-t interval that lies above zero."""
    n, flip, boot = d.shape[1], [], []
    for x in d:
        signs = rng.integers(0, 2, (resamples, n), dtype=np.int8) * 2 - 1
        more = np.abs(signs @ x) >= abs(x.sum())
        flip.append(x.mean() > 0 and (more.sum() + 1) / (resamples + 1) <= gd.ALPHA)
        again = x[rng.integers(0, n, (resamples, n))]
        t = (again.mean(axis=1) - x.mean()) / again.std(axis=1, ddof=1)
        boot.append(x.mean() > np.quantile(t, 1 - gd.ALPHA / 2) * x.std(ddof=1))
    return {"sign-flip check": np.array(flip), "bootstrap-t interval": np.array(boot)}


def validate(project: Project, output: str | None = None, scale: float = 1.0) -> bool:
    """Sections 7.3 to 7.5. Writes ``diagnostics_labels.csv``, ``diagnostics_tests.csv`` and a record."""
    settings = read_yaml(project, SETTINGS)
    rule, patients = dict(settings["diagnostics"]), settings["multiplicity"]["patients"]
    project = choose_output(project, scale != 1, output)
    for k in ("studies", "slow_studies"):
        rule[k] = max(200, round(rule[k] * scale))
    reference = json.loads((project.root / gd.REFERENCE).read_text(encoding="utf-8"))["comparisons"]
    label_rows, test_rows = [], []
    for name, _, drawn, rng in studies(rule, patients, project, salt=2):  # other draws than the reference
        normal = rng.standard_normal(drawn.shape)
        for shape, d in (("development", drawn), ("mirrored", -drawn), ("normal", normal)):
            wrong = p_values(d) <= gd.ALPHA
            found = labels(d, reference[name]["ranges"])
            for studies_used, keep in (("all", np.ones(len(d), bool)), ("false improvements only", wrong)):
                shares = {k: float((found[keep] == k).mean()) for k in gd.LABELS}
                label_rows.append({"comparison": name, "shape": shape, "among": studies_used, "studies": int(keep.sum()), **shares})  # fmt: skip
            slow = slow_methods(d[: rule["slow_studies"]], rule["resamples"], rng)
            every = {"planned t-test": wrong, "skewness-adjusted t-test": skewness_adjusted(d), **slow}
            for method, hit in every.items():
                rate = float(hit.mean())
                test_rows.append({"comparison": name, "shape": shape, "method": method, "studies": len(hit),
                                  "false_improvement": rate, "mcse": float(np.sqrt(rate * (1 - rate) / len(hit)))})  # fmt: skip
        print(f"diagnostics: {name}", flush=True)
    table = pd.DataFrame(label_rows)
    everyone = table[table["among"] == "all"].set_index(["comparison", "shape"])
    worst = max(
        *(float(everyone.development[(c, "mirrored")]) for c in COLUMNS),
        *(float(everyone.mirrored[(c, "development")]) for c in COLUMNS),
    )
    folder = project.results / "rehearsal"
    write_csv(table, folder / "diagnostics_labels.csv")
    write_csv(pd.DataFrame(test_rows), folder / "diagnostics_tests.csv")
    record = {
        "passed": worst <= WRONG_LABEL_LIMIT,
        "largest_share_of_the_opposite_label": worst,
        "limit": WRONG_LABEL_LIMIT,
        "commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
    }
    text = json.dumps(record, indent=1) + "\n"
    (folder / "diagnostics.json").write_text(text, encoding="utf-8", newline="\n")
    return record["passed"]
