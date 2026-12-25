"""The gate and the whole evaluation, tried on made-up patients in throwaway repositories.

A stand-in replaces R here, so these tests run on every system. The real models take part in
``test_rehearsal_run.py`` and in ``ophthastat confirm rehearse``.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ophthastat import cli, confirm_models, confirmatory, protected_gate, rehearsal
from ophthastat.access import ProtectedAccessError
from ophthastat.config import Project
from ophthastat.pipeline import write_table
from ophthastat.protected_gate import (
    CHECKS,
    OUTCOME_TABLES,
    REAL,
    SYNTHETIC,
    SealError,
    open_protected,
    preflight,
    read_log,
    read_yaml,
)

REPO = Path(__file__).parents[2]
VERSIONS = {"system": "test", "R": "none"}


def stand_in(project, step, work, *extra):
    """What r/confirm.R would write, from simple rules that see only the inputs."""
    if step == "prepare":
        good = {"M3_lme4": True, "M3_stan": True, "M4_stan": not extra, "H3": True}
        for name, usable in good.items():
            if usable:
                (work / "models" / f"{name}.rds").write_text(name)
        status = [{"model": m, "usable": u, "attempts": 1, "messages": ""} for m, u in good.items()]
        write_table(pd.DataFrame(status), work / "status.parquet")
        write_table(pd.DataFrame({"item": ["R"], "value": ["none"]}), work / "versions.parquet")
        return
    read = lambda name: pd.read_parquet(work / "inputs" / f"{name}.parquet")  # noqa: E731
    eyes = read("landmarks")[["eye_id", "patient_id"]].sort_values("eye_id")
    past = read("history").groupby("eye_id").y.agg(["last", "mean"])
    guess = {"M0": past["last"], "M1": past["last"] - 1, "M3": 0.7 * past["last"] + 0.3 * past["mean"] - 0.2}
    point = [eyes.assign(model=m, mean=eyes.eye_id.map(g), sd=2.0) for m, g in guess.items()]
    write_table(pd.concat(point), work / "predictions" / "point_forecasts.parquet")
    if (work / "models" / "M4_stan.rds").exists():
        rows = [eyes.assign(model=m, draw=k, mean=eyes.eye_id.map(guess["M3"]) + shift * k, sd=1.5)
                for m, shift in (("M3", 0.1), ("M4", -0.1)) for k in range(4)]  # fmt: skip
        write_table(pd.concat(rows), work / "predictions" / "distributions.parquet")
    base = read("baseline")
    if not base.isna().any().any():
        slope = -0.2 - 0.01 * (base.age - 60)
        write_table(
            base[["eye_id", "patient_id"]].assign(mean=slope), work / "predictions" / "slopes.parquet"
        )


@pytest.fixture(autouse=True)
def without_r(monkeypatch):
    monkeypatch.setattr(confirm_models, "run_r", stand_in)
    monkeypatch.setattr(protected_gate, "software", lambda project: dict(VERSIONS))
    monkeypatch.setattr(rehearsal, "software", lambda project: dict(VERSIONS))


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """One small made-up study that is ready to run."""
    with pytest.MonkeyPatch.context() as m:
        m.setattr(confirm_models, "run_r", stand_in)
        m.setattr(protected_gate, "software", lambda project: dict(VERSIONS))
        m.setattr(rehearsal, "software", lambda project: dict(VERSIONS))
        source = Project.load(REPO)
        rule = rehearsal.settings_of(source)["study"] | {"patients": 160}
        return rehearsal.build(source, tmp_path_factory.mktemp("rehearsal") / "base", rule)


@pytest.fixture
def ready(built, tmp_path):
    return rehearsal.copy(built, tmp_path / "study")


def events(project) -> list[str]:
    return [e["event"] for e in read_log(project, SYNTHETIC)]


def failing(project, space=SYNTHETIC) -> dict:
    return {k: v for k, v in preflight(project, space).items() if v}


def refusal(project, space=SYNTHETIC) -> str:
    with pytest.raises(ProtectedAccessError) as caught:
        confirmatory.evaluate(project, space)
    assert "outcomes_opened" not in events(project)
    return str(caught.value)


# The study's own gate


def test_looking_at_the_real_gate_changes_nothing(capsys):
    project = Project.load(REPO)
    places = [REPO / "governance", REPO / "results" / "confirmatory"]
    before = [sorted((f, f.stat().st_mtime_ns) for f in p.rglob("*")) for p in places]
    checks = preflight(project)
    assert set(checks) == set(CHECKS)
    assert checks["frozen_files"] is None and checks["hypotheses"] is None
    assert "does not authorise" in checks["approval"] and "already been opened" in checks["first_use"]
    assert cli.main(["--root", str(REPO), "confirm", "preflight"]) == 1
    assert "nothing was opened" in capsys.readouterr().out
    assert before == [sorted((f, f.stat().st_mtime_ns) for f in p.rglob("*")) for p in places]


def test_the_real_files_grant_nothing_to_a_rehearsal():
    assert not (REPO / SYNTHETIC.access).exists() and not (REPO / SYNTHETIC.manifest).exists()
    assert failing(Project.load(REPO), SYNTHETIC)["approval"]


# A complete run


def test_a_complete_run_writes_predictions_before_it_opens_outcomes(ready):
    assert not failing(ready) and events(ready) == []
    folder = confirmatory.evaluate(ready, SYNTHETIC)
    order = ["granted", "inputs_opened", "predictions_sealed", "outcomes_opened", "releasing", "released"]
    assert events(ready) == order
    assert {p.name for p in folder.iterdir()} == {"result.json", "result.csv", "REPORT.md", "manifest.json"}
    result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    assert result["namespace"] == "synthetic" and len(result["hypotheses"]) == 3
    assert not any(
        "synthetic:" in p.read_text(encoding="utf-8") for p in folder.iterdir()
    )  # no patient numbers
    sealed = read_log(ready, SYNTHETIC)[2]["files"]
    assert set(sealed) == {
        "point_forecasts.parquet",
        "distributions.parquet",
        "slopes.parquet",
        "comparator.json",
    }


def test_a_second_run_is_refused(ready):
    confirmatory.evaluate(ready, SYNTHETIC)
    assert "already been released" in refusal_after_release(ready)
    with pytest.raises(ProtectedAccessError, match="opened once, and its result was released"):
        open_protected(ready, SYNTHETIC)
    # Deleting the log does not reset the count while files of the run exist.
    (ready.root / SYNTHETIC.log).unlink()
    assert "does not mention" in failing(ready)["first_use"]


def refusal_after_release(project) -> str:
    with pytest.raises(ProtectedAccessError) as caught:
        confirmatory.evaluate(project, SYNTHETIC)
    return str(caught.value)


def test_other_outcomes_cannot_change_the_predictions(ready, built, tmp_path):
    confirmatory.evaluate(ready, SYNTHETIC)
    other = rehearsal.copy(built, tmp_path / "other")
    for table, column in (("forecast_targets", "target_mtd_db"), ("risk_outcomes", "mtd_db")):
        d = rehearsal.protected(other, table)
        rehearsal.replace(
            other, table, d.assign(**{column: d[column].sample(frac=1, random_state=1).to_numpy() - 3})
        )
    confirmatory.evaluate(other, SYNTHETIC)
    first, second = (read_log(p, SYNTHETIC)[2]["files"] for p in (ready, other))
    assert first == second
    read = lambda p: json.loads((confirmatory.released(p) / "result.json").read_text())["hypotheses"]  # noqa: E731
    assert [h["p"] for h in read(ready)] != [h["p"] for h in read(other)]


# Reasons to refuse


@pytest.mark.parametrize("change", [{"authorised": False}, {"authorised": "true"}, {"authorised_by": None}, {"authorised_by": " "}])  # fmt: skip
def test_refused_without_a_written_approval(ready, change):
    rehearsal.authorise(ready, **change)
    rehearsal.commit(ready, "x")
    assert "does not authorise access" in refusal(ready)
    assert events(ready) == ["refused"]  # the attempt itself is on record


def test_a_synthetic_approval_opens_nothing_real(ready):
    closed = read_yaml(ready, REAL.access) | {"authorised": False, "authorised_by": None}
    rehearsal.dump(ready, REAL.access, closed)
    assert "protected_access.yaml does not authorise" in refusal(ready, REAL)
    # The same approval under the real name is refused because it is marked synthetic.
    rule = read_yaml(ready, SYNTHETIC.access)
    rehearsal.dump(ready, REAL.access, rule)
    rehearsal.commit(ready, "x")
    assert "marked synthetic, not real" in failing(ready, REAL)["namespace"]


def test_a_rehearsal_cannot_run_beside_study_data(ready):
    (ready.root / "data" / "protected").mkdir(parents=True)
    assert "folder with study data" in refusal(ready)


def test_tables_of_the_other_namespace_are_refused(ready):
    d = rehearsal.protected(ready, "forecast_landmarks")
    d["patient_id"] = d.patient_id.str.replace("synthetic:", "uwhvf:")
    rehearsal.replace(ready, "forecast_landmarks", d)
    with pytest.raises(confirmatory.EvaluationError, match="'inputs' .ProtectedAccessError"):
        confirmatory.evaluate(ready, SYNTHETIC)
    assert "outcomes_opened" not in events(ready)


def test_tags(ready):
    rehearsal.git(ready.root, "tag", "-d", "rehearsal-v1")
    assert "rehearsal-v1 does not exist" in refusal(ready)
    (ready.root / "note.txt").write_text("x")
    rehearsal.git(ready.root, "tag", "rehearsal-v1")
    rehearsal.commit(ready, "later", tag=False)
    assert "not at the current commit" in refusal(ready)
    rehearsal.git(ready.root, "tag", "-d", "rehearsal-plan")
    assert "rehearsal-plan does not exist" in refusal(ready)


def test_uncommitted_files(ready):
    (ready.root / "note.txt").write_text("x")
    assert "uncommitted changes" in refusal(ready)


@pytest.mark.parametrize(
    ("file", "check", "reason"),
    [
        ("config/models.yaml", "frozen_files", "does not match its checksum"),
        ("stan/core.stan", "frozen_files", "does not match its checksum"),
        ("r/confirm.R", "evaluation_code", "not the recorded code"),
        ("docs/STATISTICAL_ANALYSIS_PLAN.md", "plan", "not the recorded one"),
        ("artifacts/confirm/development/models/M3_lme4.rds", "models", "does not match its checksum"),
        ("artifacts/confirm/development/models/extra.rds", "models", "unrecorded model files"),
    ],
)
def test_altered_files(ready, file, check, reason):
    with open(ready.root / file, "ab") as f:
        f.write(b"\n# changed\n")
    rehearsal.commit(ready, "x")
    assert reason in failing(ready)[check]
    assert reason in refusal(ready)


def test_a_changed_hypothesis_table_is_noticed_but_a_status_note_is_not(ready):
    path = ready.root / "docs/FROZEN_HYPOTHESES.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(text + "\nA later note.\n", encoding="utf-8")
    assert "evaluation_code" not in failing(ready)
    path.write_text(text.replace("| ", "| changed ", 1), encoding="utf-8")
    assert "FROZEN_HYPOTHESES" in failing(ready)["evaluation_code"]


def test_changed_split_training_data_or_software(ready, monkeypatch):
    path = ready.root / SYNTHETIC.private / "uwhvf_split.parquet"
    d = pd.read_parquet(path)
    flipped = d.assign(partition=np.where(d.index == 0, "protected", d.partition))
    if flipped.equals(d):
        flipped = d.assign(partition=np.where(d.index == 0, "development", d.partition))
    write_table(flipped, path)
    assert "split does not match" in failing(ready)["patient_split"]
    write_table(d, path)
    table = ready.root / SYNTHETIC.development / "rate_exams.parquet"
    exams = pd.read_parquet(table)
    write_table(exams.assign(mtd_db=exams.mtd_db + 0.01), table)
    assert "not those the models were fitted to" in failing(ready)["models"]
    write_table(exams, table)
    monkeypatch.setattr(protected_gate, "software", lambda project: VERSIONS | {"R": "9.9"})
    assert set(failing(ready)) == {"software"}


def test_missing_table_and_edited_log(ready):
    (ready.root / SYNTHETIC.protected / "forecast_targets.parquet").unlink()
    assert "tables are missing: forecast_targets" in refusal(ready)
    refusal(ready)
    log = ready.root / SYNTHETIC.log
    log.write_text(log.read_text().replace("refused", "ignored", 1))
    assert "edited before line 2" in failing(ready)["first_use"]


# Time order


def leak(ready, table, change):
    rehearsal.replace(ready, table, change(rehearsal.protected(ready, table)))
    with pytest.raises(confirmatory.EvaluationError, match="step 'inputs'"):
        confirmatory.evaluate(ready, SYNTHETIC)
    assert "outcomes_opened" not in events(ready) and events(ready)[-1] == "stopped"
    assert not confirmatory.released(ready).exists()


def test_a_target_exam_in_the_history_stops_the_run(ready):
    target = rehearsal.protected(ready, "forecast_targets").iloc[0]

    def add(d):
        late = d[d.eye_id == target.eye_id].tail(1).assign(t=target.t, mtd_db=target.target_mtd_db)
        return pd.concat([d, late])

    leak(ready, "forecast_history", add)


def test_a_predictor_measured_after_the_landmark_stops_the_run(ready):
    leak(ready, "risk_predictors", lambda d: d.assign(measured_at_t=d.landmark_t + 0.5))


def test_a_history_that_is_too_short_stops_the_run(ready):
    leak(ready, "forecast_history", lambda d: d.groupby("eye_id").tail(2))


def test_an_eye_filed_under_another_patient_stops_the_run(ready):
    leak(ready, "forecast_landmarks", lambda d: d.assign(patient_id=d.patient_id.iloc[0]))


def test_no_input_of_the_predictions_holds_an_outcome(ready):
    confirmatory.evaluate(ready, SYNTHETIC)
    (work,) = (ready.artifacts / "confirm" / "runs").iterdir()
    target = rehearsal.protected(ready, "forecast_targets").set_index("eye_id")
    history = pd.read_parquet(work / "inputs" / "history.parquet")
    assert (history.t < history.eye_id.map(target.t)).all()
    names = {c for p in (work / "inputs").glob("*.parquet") for c in pd.read_parquet(p).columns}
    assert not {"target_mtd_db", "mtd_db", "slope", "y_target"} & names


# The seal


def test_outcomes_need_an_unchanged_seal(ready, tmp_path):
    vault, file = open_protected(ready, SYNTHETIC), tmp_path / "p.parquet"
    vault.inputs()
    with pytest.raises(SealError, match="only after"):
        vault.outcomes()
    file.write_bytes(b"1")
    vault.seal([file])
    with pytest.raises(SealError, match="already sealed"):
        vault.seal([file])
    file.write_bytes(b"2")
    with pytest.raises(SealError, match="changed after"):
        vault.outcomes()
    file.write_bytes(b"1")
    assert set(vault.outcomes()) == set(OUTCOME_TABLES)


# Models and inputs that are not available


def test_a_bayesian_model_that_did_not_converge(built, tmp_path):
    rule = rehearsal.settings_of(built)["study"] | {"patients": 160}
    project = rehearsal.build(Project.load(REPO), tmp_path / "failed", rule, sampling=(1, 1))
    confirmatory.evaluate(project, SYNTHETIC)
    h1, h2, h3 = json.loads((confirmatory.released(project) / "result.json").read_text())["hypotheses"]
    assert h2["p"] == h2["p_holm"] == 1 and "M4_stan did not converge" in h2["status"]
    assert h1["status"] == h3["status"] == "evaluated" and not h2["comparisons"]


def test_a_missing_predictor_makes_only_h3_unavailable(ready):
    d = rehearsal.protected(ready, "risk_predictors")
    d.loc[d.index[0], "value"] = np.nan
    rehearsal.replace(ready, "risk_predictors", d)
    confirmatory.evaluate(ready, SYNTHETIC)
    status = [
        h["status"]
        for h in json.loads((confirmatory.released(ready) / "result.json").read_text())["hypotheses"]
    ]
    assert status == ["evaluated", "evaluated", "not evaluable: a baseline predictor is missing"]


# Interruptions and release


@pytest.mark.parametrize(("where", "opened"), [("predict", False), ("score", True), ("stage", True)])
def test_an_interrupted_run_releases_nothing_and_does_not_restart(ready, monkeypatch, where, opened):
    with monkeypatch.context() as m:
        m.setattr(confirmatory, where, lambda *a: (_ for _ in ()).throw(KeyboardInterrupt))
        with pytest.raises(KeyboardInterrupt):
            confirmatory.evaluate(ready, SYNTHETIC)
    assert events(ready)[-1] == "stopped" and ("outcomes_opened" in events(ready)) is opened
    assert not confirmatory.released(ready).exists()
    assert "did not finish" in refusal_after_release(ready)
    run = read_log(ready, SYNTHETIC)[0]["run"]
    rerun = {"of": run, "amendment": 2, "outcomes_opened": opened}
    rehearsal.authorise(ready, rerun=rerun)
    assert "no amendment 2" in failing(ready)["first_use"]
    plan = ready.root / "docs/STATISTICAL_ANALYSIS_PLAN.md"
    with open(plan, "a", encoding="utf-8", newline="\n") as f:
        f.write("| 1.0, amendment 2 | made up | Rerun | Test | No |\n")
    rehearsal.update_manifest(ready, plan_sha256=protected_gate.file_digest(plan))
    rehearsal.authorise(ready, rerun=rerun | {"outcomes_opened": not opened})
    assert "whether outcomes had been opened" in failing(ready)["first_use"]
    rehearsal.authorise(ready, rerun=rerun)
    rehearsal.commit(ready, "Approve one rerun")
    assert confirmatory.evaluate(ready, SYNTHETIC).exists()


def test_an_error_message_holds_no_statistic(ready, monkeypatch):
    monkeypatch.setattr(confirmatory, "stage", lambda *a: 1 / 0)
    with pytest.raises(confirmatory.EvaluationError) as caught:
        confirmatory.evaluate(ready, SYNTHETIC)
    assert "ZeroDivisionError" in str(caught.value) and "p =" not in str(caught.value)
    assert "Traceback" not in (ready.root / SYNTHETIC.log).read_text()


def test_release_is_one_rename_and_can_be_completed(ready, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(confirmatory, "publish", lambda *a: (_ for _ in ()).throw(SystemExit))
        with pytest.raises(SystemExit):
            confirmatory.evaluate(ready, SYNTHETIC)
    assert events(ready)[-1] == "releasing" and not confirmatory.released(ready).exists()
    assert "result was released" in refusal_after_release(ready)  # logged, and must not block the release
    (waiting,) = (ready.artifacts / "confirm" / "runs").glob("*/release")
    text = (waiting / "result.csv").read_bytes()
    (waiting / "result.csv").write_bytes(text + b"x")
    with pytest.raises(ProtectedAccessError, match="was changed"):
        confirmatory.finish_release(ready, SYNTHETIC)
    (waiting / "result.csv").write_bytes(text)
    folder = confirmatory.finish_release(ready, SYNTHETIC)
    assert len(list(folder.iterdir())) == 4 and events(ready)[-1] == "released"
    with pytest.raises(ProtectedAccessError, match="no release is waiting"):
        confirmatory.finish_release(ready, SYNTHETIC)


def test_a_released_result_is_never_replaced(ready):
    (ready.results / "confirmatory").mkdir(parents=True)
    with pytest.raises(ProtectedAccessError, match="already been released"):
        confirmatory.evaluate(ready, SYNTHETIC)
    assert events(ready) == []


def test_a_rehearsal_leaves_the_study_folder_alone(ready):
    before = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain"], capture_output=True, text=True
    ).stdout
    results = sorted((REPO / "results").rglob("*"))
    confirmatory.evaluate(ready, SYNTHETIC)
    after = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain"], capture_output=True, text=True
    ).stdout
    assert before == after and results == sorted((REPO / "results").rglob("*"))


def test_real_models_cannot_be_fitted_with_shortened_sampling():
    with pytest.raises(RuntimeError, match="frozen"):
        confirm_models.prepare(Project.load(REPO), REAL, sampling=(10, 10))


def test_only_the_gate_reads_protected_tables():
    """No other module names the protected folder, apart from the pipeline that wrote it."""
    allowed = {"protected_gate.py", "pipeline.py", "access.py"}
    for path in (REPO / "python/ophthastat").glob("*.py"):
        if path.name not in allowed:
            assert "data/protected" not in path.read_text(encoding="utf-8"), path.name


def test_the_command_reports_a_refusal(ready, capsys):
    rehearsal.authorise(ready, authorised=False)
    rehearsal.commit(ready, "x")
    assert cli.main(["--root", str(ready.root), "confirm", "run", "--synthetic"]) == 1
    assert "Refused" in capsys.readouterr().err
    assert sys.version_info >= (3, 11)
