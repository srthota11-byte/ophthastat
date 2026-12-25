"""The one protected evaluation of H1, H2 and H3: predict, seal, open outcomes, score, release.

docs/PROTECTED_EVALUATION_SPECIFICATION.md, section 5. The same code runs in rehearsals, on
made-up data in a separate namespace. Nothing about a result is printed or logged before release.
"""

import json
import os
import shutil
import traceback
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import confirm_models, confirm_report, gain_diagnostics, phase3_tables, risk_inputs, scoring
from .access import _git
from .cohorts import EPS
from .config import Project
from .forecast_inputs import model_settings
from .forecasting import ForecastTask
from .pipeline import write_table
from .protected_gate import (
    HYPOTHESES,
    REAL,
    SETTINGS,
    Gate,
    Namespace,
    ProtectedAccessError,
    Vault,
    binary_digest,
    open_protected,
    read_log,
    read_yaml,
    write_event,
)
from .risk_scoring import Resampler, continuous, summary
from .single_run import RunInProgressError, only_run

ALPHA = 0.05
OWN = "own_eye"
PREDICTIONS = {"H1": "point_forecasts", "H2": "distributions", "H3": "slopes"}


class EvaluationError(RuntimeError):
    """The run stopped. The message never contains a statistic."""


# ---- Statistics --------------------------------------------------------------------------------


def holm(p) -> np.ndarray:
    """Adjusted p-values of the whole family."""
    p = np.asarray(p, float)
    if np.isnan(p).any():
        raise ValueError("every hypothesis needs a p-value; use 1 if it cannot be evaluated")
    order = np.argsort(p, kind="stable")
    steps = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    out = np.empty(len(p))
    out[order] = np.minimum(steps, 1.0)
    return out


def comparison(name: str, d: pd.Series, interval, rule: dict, **extra) -> dict:
    """One paired comparison: gain, interval, t-test and sign-flip check."""
    if not np.isfinite(d.to_numpy(float)).all():
        raise EvaluationError(f"a patient-level gain against {name} is not finite")
    if len(d) < 2 or d.std() == 0:
        raise EvaluationError(f"the gains against {name} do not vary, so no test is possible")
    test = scoring.confirmatory_test(d, rule["sign_flips"], rule["seeds"]["sign_flips"])
    low, high = interval
    return {
        "comparator": name,
        "patients": int(test["patients"]),
        "gain": float(test["gain"]),
        "gain_low": float(low),
        "gain_high": float(high),
        "p": float(test["p"]),
        "p_sign_flip": float(test["p_sign_flip"]),
        **extra,
    }


def score_h1(point: pd.DataFrame, targets: pd.DataFrame, project: Project, rule: dict):
    rows = scoring.losses(point.assign(task="min3", use=OWN), targets.assign(task="min3"), levels=())
    settings = model_settings(project)["bootstrap"]
    boot = scoring.Bootstrap(settings["resamples"], settings["seed"])
    out = []
    for comparator in ("M0", "M1"):
        d = scoring.paired(rows, ("M3", OWN), (comparator, OWN), "absolute")
        out.append(comparison(comparator, d, boot.interval(d), rule))
    return out, rows[["model", "patient_id", "eye_id", "absolute"]].rename(columns={"absolute": "loss"})


def score_h2(components: pd.DataFrame, targets: pd.DataFrame, project: Project, rule: dict):
    rows = pd.concat(
        [phase3_tables.score(c, targets).assign(model=m, use=OWN) for m, c in components.groupby("model")]
    )
    settings = model_settings(project)["bootstrap"]
    boot = scoring.Bootstrap(settings["resamples"], settings["seed"])
    d = scoring.paired(rows, ("M4", OWN), ("M3", OWN), "crps")
    losses = rows.assign(model=rows.model + "_stan")[["model", "patient_id", "eye_id", "crps"]]
    return [comparison("M3", d, boot.interval(d), rule)], losses.rename(columns={"crps": "loss"})


def score_h3(predicted: pd.DataFrame, slopes: pd.DataFrame, constant: float, project: Project, rule: dict):
    if sorted(predicted.eye_id) != sorted(slopes.eye_id):
        raise scoring.UnpairedError("predicted and observed slopes cover different eyes")
    d = predicted.merge(slopes[["eye_id", "y"]], on="eye_id", validate="one_to_one").sort_values("eye_id")
    rows = pd.concat(
        [
            d.assign(model="H3", squared=(d["mean"] - d.y) ** 2),
            d.assign(model="mean_slope", squared=(constant - d.y) ** 2),
        ]
    ).assign(use=OWN)
    gains = scoring.paired(rows, ("H3", OWN), ("mean_slope", OWN), "squared")
    settings = risk_inputs.risk_settings(project)["bootstrap"]
    boot = Resampler(d.patient_id, settings["resamples"], settings["seed"])
    draws = continuous(d.y, d["mean"], np.full(len(d), constant), boot)
    gain, r2 = summary(draws["gain"]), summary(draws["r2"])
    if abs(gain["estimate"] - gains.mean()) > 1e-9 * max(1, abs(gains.mean())):
        raise EvaluationError("two calculations of the H3 gain disagree")
    one = comparison(
        "development mean slope", gains, (gain["low"], gain["high"]), rule,
        r2=r2["estimate"], r2_low=r2["low"], r2_high=r2["high"],
    )  # fmt: skip
    return [one], rows[["model", "patient_id", "eye_id", "squared"]].rename(columns={"squared": "loss"})


def practical_size(h: str, comparisons: list[dict]) -> tuple[float, float]:
    """The estimate and lower bound that are compared with the threshold. For H1, the weaker comparison."""
    if h == "H3":
        return comparisons[0]["r2"], comparisons[0]["r2_low"]
    return min(c["gain"] for c in comparisons), min(c["gain_low"] for c in comparisons)


def wording(significant: bool, estimate: float, low: float, threshold: float) -> str:
    """The table of the plan, section 10."""
    if not significant:
        return "not_shown"
    if estimate < threshold:
        return "too_small"
    return "relevant" if low > threshold else "uncertain_size"


def family(evaluated: dict[str, list[dict]], status: dict[str, str], thresholds: dict) -> list[dict]:
    """All three hypotheses with Holm's correction. A missing one keeps its place with p = 1."""
    if set(status) != set(HYPOTHESES):
        raise EvaluationError("every hypothesis needs a status before the family is tested")
    raw = {h: max((c["p"] for c in evaluated.get(h, [])), default=1.0) for h in HYPOTHESES}
    flip = {h: max((c["p_sign_flip"] for c in evaluated.get(h, [])), default=1.0) for h in HYPOTHESES}
    adjusted = dict(zip(HYPOTHESES, holm([raw[h] for h in HYPOTHESES]), strict=True))
    checked = dict(zip(HYPOTHESES, holm([flip[h] for h in HYPOTHESES]), strict=True))
    out = []
    for h in HYPOTHESES:
        comparisons = evaluated.get(h, [])
        significant = bool(adjusted[h] <= ALPHA)
        conclusion = "not_shown"
        if comparisons:
            conclusion = wording(significant, *practical_size(h, comparisons), thresholds[h])
        out.append(
            {
                "hypothesis": h,
                "status": status[h],
                "comparisons": comparisons,
                "p": float(raw[h]),
                "p_holm": float(adjusted[h]),
                "p_sign_flip_holm": float(checked[h]),
                "significant": significant,
                "sign_flip_agrees": bool((checked[h] <= ALPHA) == significant),
                "threshold": thresholds[h],
                "conclusion": conclusion,
                "conclusion_text": confirm_report.WORDING[conclusion],
            }
        )
    return out


# ---- Predictions -------------------------------------------------------------------------------


def check_eligibility(task: ForecastTask, rule: dict) -> None:
    """History length, history span and target window of the frozen cohort (plan, section 3)."""
    d = task.landmarks.set_index("eye_id")
    exams = task.history.groupby("eye_id").t.agg(["size", "max"]).loc[d.index]
    low, high = rule["target_window_years"]
    ahead = d.target_t - d.landmark_t
    if (exams["size"] < rule["minimum_history_fields"]).any() or (
        d.landmark_t < rule["minimum_history_years"] - EPS
    ).any():
        raise EvaluationError("an eye has less history than the plan requires")
    if ((exams["max"] - d.landmark_t).abs() > EPS).any():
        raise EvaluationError("a landmark is not the last exam of its history")
    if (ahead < low - EPS).any() or (ahead > high + EPS).any():
        raise EvaluationError("a target exam lies outside the window of the plan")


def prediction_inputs(tables: dict, project: Project, space: Namespace, expected: dict) -> dict:
    """What R may see. Refuses wrong sizes, late rows and patients used for training."""
    landmarks, history = tables["forecast_landmarks"], tables["forecast_history"]
    task = ForecastTask.build(history, landmarks)
    found = {
        "forecasting": [int(landmarks.patient_id.nunique()), len(landmarks)],
        "risk": [int(tables["risk_landmarks"].patient_id.nunique()), len(tables["risk_landmarks"])],
    }
    if found != expected:
        raise EvaluationError(f"the protected cohorts have sizes {found}, not {expected}")
    check_eligibility(task, project.study["forecast"])
    baseline = tables["risk_predictors"]
    incomplete = baseline.value.isna().any() or len(baseline) != 3 * len(tables["risk_landmarks"])
    if not incomplete:
        baseline = risk_inputs.baseline_table(
            baseline, tables["risk_landmarks"], risk_inputs.risk_settings(project)
        )[["patient_id", "eye_id", "age", "mtd", "psd"]]
    age = task.history.groupby("eye_id").age_years.max()
    own = task.history.rename(columns={"mtd_db": "y"}).assign(same_eye=True)
    trained = confirm_models.training(project, space)
    members = {"forecasting": trained["exams"], "risk": trained["risk_eyes"]}
    if any(set(d.patient_id) & set(landmarks.patient_id) for d in members.values()):
        raise EvaluationError("a patient is in both training and evaluation")
    pool = confirm_models.development(project, space, "forecast_history").rename(columns={"mtd_db": "y"})
    columns = ["patient_id", "eye_id", "t", "y", "age_years", "same_eye"]
    return {
        "landmarks": task.landmarks.assign(landmark_age=task.landmarks.eye_id.map(age)),
        "history": own[columns],
        "training_history": pool.assign(same_eye=True)[columns],
        "training_patients": pd.concat(
            [pd.DataFrame({"cohort": c, "patient_id": sorted(set(d.patient_id))}) for c, d in members.items()]
        ),
        "baseline": None if incomplete else baseline,
    }


def predict(project: Project, inputs: dict, models: dict, work: Path) -> tuple[list[Path], dict]:
    """Run R on a folder without outcomes. Returns the files to seal and each hypothesis's status."""
    source = confirm_models.folder(project) / "models"
    shutil.copytree(source, work / "models")
    status = {}
    for h in HYPOTHESES:
        bad = confirm_models.usable(models, h)
        status[h] = (
            f"not evaluable: {', '.join(bad)} did not converge on development data" if bad else "evaluated"
        )
    baseline = inputs["baseline"]
    if baseline is None and status["H3"] == "evaluated":
        status["H3"] = "not evaluable: a baseline predictor is missing"
    if baseline is None:  # R then finds blank predictors and makes no H3 prediction
        eyes = inputs["landmarks"][["patient_id", "eye_id"]].head(1)
        baseline = eyes.assign(age=np.nan, mtd=np.nan, psd=np.nan)
    for name, frame in (inputs | {"baseline": baseline}).items():
        write_table(frame, work / "inputs" / f"{name}.parquet")
    confirm_models.run_r(project, "predict", work)
    files = sorted((work / "predictions").glob("*.parquet"))
    made = {f.stem for f in files}
    for h, name in PREDICTIONS.items():
        ok = name in made
        if h == "H1" and ok:
            ok = "M3" in set(pd.read_parquet(work / "predictions" / f"{name}.parquet").model)
        if ok != (status[h] == "evaluated"):
            raise EvaluationError(f"the predictions of {h} do not match its status ({status[h]})")
    for f in files:
        numbers = pd.read_parquet(f).select_dtypes("number")
        if not np.isfinite(numbers.to_numpy(float)).all():
            raise EvaluationError(f"{f.name} holds a value that is not finite")
    return [*files, work / "models" / "comparator.json"], status


def score(project: Project, work: Path, outcomes: dict, inputs: dict, status: dict):
    """All three hypotheses, from the sealed files."""
    rule = read_yaml(project, SETTINGS)

    def read(name):
        return pd.read_parquet(work / "predictions" / f"{name}.parquet")

    targets = outcomes["forecast_targets"].rename(columns={"target_mtd_db": "y"})
    promised = inputs["forecast_landmarks"].set_index("eye_id").target_t
    if sorted(targets.eye_id) != sorted(promised.index) or targets.y.isna().any():
        raise EvaluationError("the target exams are not those that were forecast")
    if (targets.t - targets.eye_id.map(promised)).abs().max() > 1e-9:
        raise EvaluationError("a target exam has another date than the one forecast")
    slopes = risk_inputs.later_slopes(
        outcomes["risk_outcomes"], inputs["risk_landmarks"], project.study["risk"]
    )
    evaluated, losses = {}, []
    if status["H1"] == "evaluated":
        evaluated["H1"], rows = score_h1(read("point_forecasts"), targets, project, rule)
        losses.append(rows.assign(hypothesis="H1"))
    if status["H2"] == "evaluated":
        evaluated["H2"], rows = score_h2(read("distributions"), targets, project, rule)
        losses.append(rows.assign(hypothesis="H2"))
    if status["H3"] == "evaluated":
        constant = json.loads((work / "models" / "comparator.json").read_text(encoding="utf-8"))
        evaluated["H3"], rows = score_h3(
            read("slopes"), slopes, constant["mean_slope_db_per_year"], project, rule
        )
        losses.append(rows.assign(hypothesis="H3"))
    return evaluated, pd.concat(losses, ignore_index=True) if losses else None


def patient_gains(losses: pd.DataFrame) -> dict[str, np.ndarray]:
    """One gain per patient for each comparison, from the losses that were scored."""
    pairs = {"H1": ("M3", {"M0": "M0", "M1": "M1"}), "H2": ("M4_stan", {"M3": "M3_stan"}),
             "H3": ("H3", {"development mean slope": "mean_slope"})}  # fmt: skip
    out = {}
    for h, rows in losses.assign(use=OWN).groupby("hypothesis"):
        model, comparators = pairs[h]
        for shown, comparator in comparators.items():
            d = scoring.paired(rows, (model, OWN), (comparator, OWN), "loss")
            out[gain_diagnostics.name_of(h, shown)] = d.to_numpy(float)
    return out


def shape_of_gains(project: Project, hypotheses: list[dict], losses: pd.DataFrame | None) -> list[dict]:
    """The descriptive diagnostics. Never raises: the decisions stand with or without them."""
    try:
        gains = patient_gains(losses) if losses is not None else {}
    except Exception:
        gains = {}  # each diagnostic is then reported as not available
    return confirm_report.usable_diagnostics(
        gain_diagnostics.all_comparisons(project, hypotheses, gains), project
    )


# ---- The run -----------------------------------------------------------------------------------


def run_folder(project: Project, run: str) -> Path:
    return project.artifacts / "confirm" / "runs" / run


def released(project: Project) -> Path:
    return project.results / "confirmatory"


def stage(project: Project, space: Namespace, vault: Vault, work: Path, body: dict) -> Path:
    """Write every result file to a private folder. Nothing is visible yet."""
    folder = work / "release"
    folder.mkdir()
    confirm_report.validate(body, project)
    text = json.dumps(body, indent=2, allow_nan=False) + "\n"
    (folder / "result.json").write_text(text, encoding="utf-8", newline="\n")
    confirm_report.table(body).to_csv(folder / "result.csv", index=False, lineterminator="\n")
    (folder / "REPORT.md").write_text(confirm_report.render(body), encoding="utf-8", newline="\n")
    seal = [
        e for e in read_log(project, space) if e["event"] == "predictions_sealed" and e["run"] == vault.run
    ]
    manifest = {
        "run": vault.run,
        "namespace": space.name,
        "commit": body["commit"],
        "execution_manifest_sha256": binary_digest(project.root / space.manifest),
        "sealed_predictions": seal[-1]["files"],
        "files": {p.name: binary_digest(p) for p in sorted(folder.iterdir())},
    }
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return folder


def publish(project: Project, space: Namespace, run: str, folder: Path) -> None:
    """Move the finished folder into place. A rename shows all files at once or none."""
    target = released(project)
    if target.exists():
        raise EvaluationError(f"{target} already exists; a released result is never replaced")
    target.parent.mkdir(parents=True, exist_ok=True)
    os.replace(folder, target)
    write_event(project, space, run=run, event="released", manifest=binary_digest(target / "manifest.json"))


def evaluate(project: Project, space: Namespace = REAL) -> Path:
    """The whole evaluation, once. Returns the folder with the released result."""
    try:
        with only_run(project, space.name):
            return _evaluate(project, space)
    except RunInProgressError as busy:
        write_event(project, space, run=None, event="refused", failed=["first_use"], reason=str(busy))
        raise


def _evaluate(project: Project, space: Namespace) -> Path:
    if released(project).exists():
        raise ProtectedAccessError("a confirmatory result has already been released")
    vault = open_protected(project, space)
    work, reached = run_folder(project, vault.run), "gate"
    try:
        manifest = Gate(project, space).manifest
        (work / "inputs").mkdir(parents=True)
        reached = "inputs"
        tables = vault.inputs()
        inputs = prediction_inputs(tables, project, space, manifest["protected_cohorts"])
        reached = "predictions"
        files, status = predict(project, inputs, manifest["models"], work)
        vault.seal(files)
        reached = "outcomes"
        outcomes = vault.outcomes()
        reached = "scores"
        evaluated, losses = score(project, work, outcomes, tables, status)
        vault.verify_seal()
        thresholds = read_yaml(project, "config/protected_run_manifest.yaml")["evaluation"]
        body = {
            "namespace": space.name,
            "run": vault.run,
            "finished_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "commit": manifest_commit(project),
            "cohorts": manifest["protected_cohorts"],
            "hypotheses": family(
                evaluated,
                status,
                {"H1": thresholds["h1"]["practical_threshold"], "H2": thresholds["h2"]["practical_threshold"],
                 "H3": thresholds["h3"]["practical_r2"]},
            ),
            "interval_note": confirm_report.INTERVAL_NOTE,
        }  # fmt: skip
        # Descriptive. The decisions above are final, and a failure here is reported, not raised.
        body["diagnostics"] = shape_of_gains(project, body["hypotheses"], losses)
        reached = "release"
        folder = stage(project, space, vault, work, body)
        if losses is not None:
            write_table(losses, work / "losses.parquet")
        vault.log("releasing", manifest=binary_digest(folder / "manifest.json"))
    except BaseException as error:
        vault.log("stopped", stage=reached, reason=type(error).__name__)
        work.mkdir(parents=True, exist_ok=True)
        (work / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        shutil.rmtree(work / "release", ignore_errors=True)
        if isinstance(error, Exception):
            raise EvaluationError(
                f"the evaluation stopped at step '{reached}' ({type(error).__name__}). Nothing was released. "
                f"It does not rerun by itself; see docs/PROTECTED_EVALUATION_SPECIFICATION.md, section 9. "
                f"Details: {work / 'error.txt'}"
            ) from None
        raise
    publish(project, space, vault.run, folder)
    return released(project)


def manifest_commit(project: Project) -> str:
    return _git(project, "rev-parse", "HEAD")


def finish_release(project: Project, space: Namespace = REAL) -> Path:
    """Complete a release that was interrupted between the last calculation and the rename."""
    with only_run(project, space.name):
        return _finish(project, space)


def _finish(project: Project, space: Namespace) -> Path:
    events = [e for e in read_log(project, space) if e["event"] != "refused"]  # attempts in between
    if not events or events[-1]["event"] != "releasing":
        raise ProtectedAccessError("no release is waiting to be completed")
    last = events[-1]
    target, folder = released(project), run_folder(project, last["run"]) / "release"
    place = target if target.exists() else folder
    if not place.is_dir() or binary_digest(place / "manifest.json") != last["manifest"]:
        raise ProtectedAccessError("the waiting result is not the one in the log")
    files = json.loads((place / "manifest.json").read_text(encoding="utf-8"))["files"]
    if any(binary_digest(place / n) != d for n, d in files.items()):
        raise ProtectedAccessError("a file of the waiting result was changed")
    if place is folder:
        publish(project, space, last["run"], folder)
    else:
        write_event(project, space, run=last["run"], event="released", manifest=last["manifest"])
    return target
