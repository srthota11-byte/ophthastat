"""Synthetic rehearsal of the protected evaluation. Every patient and outcome here is made up.

A rehearsal folder is new, holds a copy of the committed code, and has its own Git history and
synthetic namespace. One study is generated and fitted; each scenario then plants outcomes with a
known effect and runs the real orchestration. docs/PROTECTED_EVALUATION_SPECIFICATION.md, section 10.
"""

import json
import os
import shutil
import stat
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.special import ndtr

from . import confirm_models, confirmatory, gain_diagnostics, mixture
from .cohorts import UWHVF_COHORTS
from .config import Project
from .pipeline import write_table
from .protected_gate import INPUT_TABLES, SYNTHETIC, code_digests, file_digest, r_command, read_yaml, software
from .split import DEVELOPMENT, PROTECTED, assign, membership_hash, partition_of

COPIED = ("config", "r", "stan", "python/ophthastat", "docs/STATISTICAL_ANALYSIS_PLAN.md",
          "docs/FROZEN_HYPOTHESES.md", ".gitignore")  # fmt: skip
RISK_TIMES = np.array([0.6, 1.4, 2.3, 3.5])  # years after the landmark; mean 1.95


def settings_of(project: Project) -> dict:
    return read_yaml(project, "config/rehearsal.yaml")


def git(root, *args) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=rehearsal", "-c", "user.email=rehearsal@example.org",
         "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    return done.stdout.strip()


def remove(folder: Path) -> None:
    def writable(function, path, _):  # Git marks its object files read-only, which stops Windows
        os.chmod(path, stat.S_IWRITE)
        function(path)

    if folder.exists():
        shutil.rmtree(folder, onerror=writable)


# ---- Made-up patients --------------------------------------------------------------------------


def make_visits(rule: dict) -> pd.DataFrame:
    """Exams of made-up patients: skewed slopes that depend a little on age and damage."""
    rng = np.random.default_rng(rule["seed"])
    rows = []
    for i in range(rule["patients"]):
        patient = f"synthetic:{i:04d}"
        age = rng.uniform(35, 85)
        level = rule["level"] + rule["patient_level_sd"] * rng.normal()
        fast = rule["skew"] * (1 - rng.exponential()) + rule["patient_slope_sd"] * rng.normal()
        for eye in "RL"[: 1 + (rng.random() < rule["two_eye_share"])]:
            start = level + rule["eye_level_sd"] * rng.normal()
            slope = (
                rule["mean_slope"]
                + rule["age_effect"] * (age - 60) / 10
                + rule["damage_effect"] * (start + 6) / 5
            )
            slope += fast + rule["eye_slope_sd"] * rng.normal()
            years = np.r_[0, np.cumsum(rng.uniform(*rule["gap_years"], rng.integers(*rule["exams"])))].round(
                3
            )
            mtd = start + slope * years + rule["noise_sd"] * rng.normal(size=len(years))
            psd = np.clip(3 - 0.35 * mtd + rng.normal(0, 1.5, len(years)), 1, 16)
            for k, (t, y, p) in enumerate(zip(years, mtd, psd, strict=True), start=1):
                rows.append((patient, f"{patient}:{eye}", k, t, age + t, y, p))
    names = ["patient_id", "eye_id", "visit", "years", "age_years", "mtd_db", "psd_db"]
    return pd.DataFrame(rows, columns=names)


def write_study(project: Project, visits: pd.DataFrame) -> dict:
    """Split the made-up patients with the study's own rule and build its cohorts with its own code."""
    rule = project.study["split"]
    split = assign(visits.patient_id, rule["seed"], rule["protected_fraction"])
    root, sizes = project.root, {}
    write_table(split, root / SYNTHETIC.private / "uwhvf_split.parquet")
    links = pd.DataFrame({"patient_id": pd.Series(dtype=str), "person_id": pd.Series(dtype=str)})
    write_table(links, root / SYNTHETIC.private / "uwhvf_links.parquet")
    for build in UWHVF_COHORTS.values():
        for name, frame in build(visits, project.study)[1].items():
            side = partition_of(split, frame.patient_id)
            write_table(frame[side == DEVELOPMENT], root / SYNTHETIC.development / f"{name}.parquet")
            if not name.startswith("rate"):  # the evaluation has no use for these
                write_table(frame[side == PROTECTED], root / SYNTHETIC.protected / f"{name}.parquet")
            if name.endswith("landmarks"):
                part = frame[side == PROTECTED]
                cohort = "risk" if name.startswith("risk") else "forecasting"
                sizes[cohort] = [int(part.patient_id.nunique()), len(part)]
    return {
        "split_sha256": membership_hash(split),
        "protected_cohorts": {k: sizes[k] for k in ("forecasting", "risk")},
    }


# ---- Rehearsal folders -------------------------------------------------------------------------


def new_folder(source: Project, root: Path) -> Project:
    """A folder with the code of this project, no data of this project, and its own Git history."""
    remove(root)
    root.mkdir(parents=True)
    for name in COPIED:
        here, there = source.root / name, root / name
        there.parent.mkdir(parents=True, exist_ok=True)
        if here.is_dir():
            shutil.copytree(here, there, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy2(here, there)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Plan and code")
    git(root, "tag", "rehearsal-plan")
    return Project.load(root)


def dump(project: Project, name: str, content: dict) -> None:
    text = yaml.safe_dump(content, sort_keys=False, allow_unicode=True)
    (project.root / name).write_text(text, encoding="utf-8", newline="\n")


def write_manifest(project: Project, study: dict, models: dict, versions: list[dict]) -> None:
    dump(project, SYNTHETIC.manifest, {
        "status": "synthetic rehearsal; grants no access to real data", **study,
        "plan_sha256": file_digest(project.root / "docs/STATISTICAL_ANALYSIS_PLAN.md"),
        "software": versions, "code": code_digests(project), "models": models,
    })  # fmt: skip


def authorise(project: Project, **changes) -> None:
    """The temporary, synthetic authorisation. It lives only in this folder."""
    first = git(project.root, "rev-list", "--max-parents=0", "HEAD")
    dump(project, SYNTHETIC.access, {
        "namespace": "synthetic", "authorised": True, "authorised_by": "rehearsal program",
        "required_plan_tag": "rehearsal-plan", "required_run_tag": "rehearsal-v1",
        "frozen_specifications": {h: first for h in ("H1", "H2", "H3")}, **changes,
    })  # fmt: skip


def commit(project: Project, message: str, tag: bool = True) -> None:
    git(project.root, "add", "-A")
    if git(project.root, "status", "--porcelain"):
        git(project.root, "commit", "-q", "-m", message)
    if tag:
        git(project.root, "tag", "-f", "rehearsal-v1")


def build(source: Project, root: Path, rule: dict | None = None, sampling=()) -> Project:
    """A rehearsal folder that is ready to run: study, fitted models, manifest, authorisation, tag."""
    rule = rule or settings_of(source)["study"]
    project = new_folder(source, root)
    os.environ.setdefault("OPHTHASTAT_STAN_BUILD", str(source.root / "scratch" / "stan"))
    study = write_study(project, make_visits(rule))
    models = confirm_models.prepare(project, SYNTHETIC, sampling)
    write_manifest(project, study, models, [software(project)])
    authorise(project)
    commit(project, "Synthetic manifest and authorisation")
    return project


def copy(project: Project, root: Path) -> Project:
    remove(root)
    shutil.copytree(project.root, root)
    return Project.load(root)


def update_manifest(project: Project, **changes) -> None:
    dump(project, SYNTHETIC.manifest, read_yaml(project, SYNTHETIC.manifest) | changes)


# ---- Outcomes with a known effect --------------------------------------------------------------


def protected(project: Project, table: str) -> pd.DataFrame:
    return pd.read_parquet(project.root / SYNTHETIC.protected / f"{table}.parquet")


def replace(project: Project, table: str, frame: pd.DataFrame) -> None:
    write_table(frame, project.root / SYNTHETIC.protected / f"{table}.parquet")


def pilot(project: Project, work: Path) -> dict:
    """Predictions for the made-up protected eyes. They depend on inputs only, never on outcomes."""
    remove(work)
    (work / "inputs").mkdir(parents=True)
    manifest = read_yaml(project, SYNTHETIC.manifest)
    tables = {n: protected(project, n) for n in INPUT_TABLES}
    inputs = confirmatory.prediction_inputs(tables, project, SYNTHETIC, manifest["protected_cohorts"])
    confirmatory.predict(project, inputs, manifest["models"], work)
    out = {
        n: pd.read_parquet(work / "predictions" / f"{n}.parquet") for n in confirmatory.PREDICTIONS.values()
    }
    constant = json.loads((work / "models" / "comparator.json").read_text(encoding="utf-8"))
    return out | {"constant": constant["mean_slope_db_per_year"]}


def _crps_at(y, mean, sd) -> np.ndarray:
    """CRPS of each eye's forecast at several values. The part that ignores the value is computed once."""

    def distance(values):
        z = (values[:, None] - mean) / sd
        return (sd * (z * (2 * ndtr(z) - 1) + 2 * np.exp(-(z**2) / 2) / np.sqrt(2 * np.pi))).mean(axis=1)

    constant = distance(y[:, 0]) - mixture.crps(y[:, 0], mean, sd)
    return np.column_stack([distance(y[:, k]) for k in range(y.shape[1])]) - constant[:, None]


def options(predictions: dict, points: int = 161, reach: float = 5.0) -> dict:
    """For every eye: possible target values, and the gains each would give for H1 and H2."""
    wide = predictions["point_forecasts"].pivot(index="eye_id", columns="model", values="mean")
    parts = {}
    for model, d in predictions["distributions"].groupby("model"):
        d = d.sort_values(["eye_id", "draw"])
        eyes = d.eye_id.unique()
        parts[model] = [d[c].to_numpy().reshape(len(eyes), -1) for c in ("mean", "sd")]
    wide = wide.loc[eyes]
    low, high = wide.min(axis=1).to_numpy() - reach, wide.max(axis=1).to_numpy() + reach
    y = low[:, None] + (high - low)[:, None] * np.linspace(0, 1, points)
    crps = {m: _crps_at(y, *v) for m, v in parts.items()}
    error = {m: np.abs(y - wide[m].to_numpy()[:, None]) for m in ("M0", "M1", "M3")}
    gains = np.stack([error["M0"] - error["M3"], error["M1"] - error["M3"], crps["M3"] - crps["M4"]], axis=2)
    return {"eyes": eyes, "y": y, "gains": gains}


def plant_targets(
    project: Project, choice: dict, goal, spread, seed: int, pull=1.0, weight=(1, 1, 4)
) -> None:
    """Pick each target so that the average gains approach ``goal`` (None: free) with some variation."""
    rng, weight = np.random.default_rng(seed), np.array(weight)
    wanted = np.array([np.nan if g is None else g for g in goal], float)
    use = ~np.isnan(wanted)
    total, picked = np.zeros(3), {}
    patients = pd.Series(choice["eyes"]).str.rsplit(":", n=1).str[0].to_numpy()
    for number, patient in enumerate(dict.fromkeys(patients)):
        rows = np.flatnonzero(patients == patient)
        correction = wanted * (number + 1) - total - wanted
        aim = (wanted + np.clip(correction, -pull, pull) + np.array(spread) * rng.choice([-1, 1]))[use]
        reached = np.zeros(3)
        for r in rows:
            miss = (((choice["gains"][r][:, use] - aim) * weight[use]) ** 2).sum(axis=1)
            k = int(np.argmin(miss))
            picked[choice["eyes"][r]] = choice["y"][r, k]
            reached += choice["gains"][r, k] / len(rows)
        total += reached
    targets = protected(project, "forecast_targets")
    replace(project, "forecast_targets", targets.assign(target_mtd_db=targets.eye_id.map(picked)))


def plant_slopes(
    project: Project, predictions: dict, share: float, noise: float, seed: int, floor=0.02
) -> None:
    """Later slopes of (H3 prediction + constant) / 2 + share x half their gap + noise. Share 1 without noise is perfect."""
    rng, c = np.random.default_rng(seed), predictions["constant"]
    p = predictions["slopes"].sort_values("eye_id")
    gap = p["mean"].to_numpy() - c
    sign = np.where(np.argsort(np.argsort(rng.random(len(p)))) % 2, 1, -1)
    # Noise of this form changes every squared-error gain by plus or minus the same amount.
    error = sign * noise / np.sign(gap) / np.maximum(np.abs(gap), floor)
    write_slopes(project, dict(zip(p.eye_id, c + gap * (1 + share) / 2 + error, strict=True)))


def write_slopes(project: Project, slopes: dict) -> None:
    """Later exams that lie exactly on a line with the wanted slope."""
    landmarks = protected(project, "risk_landmarks")
    rows = [
        (r.patient_id, r.eye_id, 3 + k, r.landmark_t + t, -8 + slopes[r.eye_id] * (t - 1.95))
        for r in landmarks.itertuples()
        for k, t in enumerate(RISK_TIMES)
    ]
    replace(
        project, "risk_outcomes", pd.DataFrame(rows, columns=["patient_id", "eye_id", "visit", "t", "mtd_db"])
    )


# ---- Independent check -------------------------------------------------------------------------


def reference(project: Project, run: str) -> dict:
    """Recompute a finished rehearsal with r/confirm_reference.R and compare."""
    work = confirmatory.run_folder(project, run)
    place = work / "reference"
    place.mkdir(exist_ok=True)
    for f in (work / "predictions").glob("*.parquet"):
        shutil.copy2(f, place / f.name)
    for name in ("forecast_targets", "risk_outcomes"):
        write_table(protected(project, name), place / f"{name}.parquet")
    constant = json.loads((work / "models" / "comparator.json").read_text(encoding="utf-8"))
    write_table(pd.DataFrame([constant]), place / "comparator.parquet")
    if (work / "losses.parquet").exists():
        gains = confirmatory.patient_gains(pd.read_parquet(work / "losses.parquet"))
        rows = [pd.DataFrame({"comparison": k, "gain": v}) for k, v in gains.items()]
        write_table(pd.concat(rows), place / "gains.parquet")
    script = project.root / "r" / "confirm_reference.R"
    subprocess.run([*r_command(), str(script), str(place)], check=True)
    result = json.loads((confirmatory.released(project) / "result.json").read_text(encoding="utf-8"))
    return compare(result, place)


def compare(result: dict, place: Path) -> dict:
    """Largest differences between the released result and the reference."""
    family = pd.read_parquet(place / "reference_family.parquet").set_index("hypothesis")
    out = {
        "gain": 0.0,
        "p": 0.0,
        "p_holm": 0.0,
        "r2": 0.0,
        "interval_in_widths": 0.0,
        "sign_flip": 0.0,
        "diagnostics": 0.0,
    }
    path = place / "reference_comparisons.parquet"
    comparisons = pd.read_parquet(path).set_index(["hypothesis", "comparator"]) if path.exists() else None

    def keep(name, difference):
        out[name] = max(out[name], float(abs(difference)))

    for h in result["hypotheses"]:
        keep("p", h["p"] - family.p[h["hypothesis"]])
        keep("p_holm", h["p_holm"] - family.p_holm[h["hypothesis"]])
        for c in h["comparisons"]:
            r = comparisons.loc[(h["hypothesis"], c["comparator"])]
            keep("gain", c["gain"] - r.gain)
            keep("sign_flip", c["p_sign_flip"] - r.p_sign_flip)
            width = c["gain_high"] - c["gain_low"]
            keep("interval_in_widths", max(abs(c["gain_low"] - r.low), abs(c["gain_high"] - r.high)) / width)
            if "r2" in c:
                keep("r2", c["r2"] - r.r2)
    if (place / "reference_shapes.parquet").exists():
        shapes = pd.read_parquet(place / "reference_shapes.parquet").set_index("comparison")
        for d in result["diagnostics"]:
            r = shapes.loc[gain_diagnostics.name_of(d["hypothesis"], d["comparator"])]
            for field in shapes.columns if d["available"] else ():
                if (field in d) == pd.isna(r[field]):
                    keep("diagnostics", np.inf)  # one program has a value and the other has none
                elif field in d:
                    keep("diagnostics", (d[field] - r[field]) / max(1e-3, abs(r[field])))
    return out


def agrees(difference: dict, rule: dict) -> bool:
    return all(difference[k] <= rule[k] for k in difference)
