"""The scenarios of the synthetic rehearsal, run through the real orchestration.

docs/PROTECTED_EVALUATION_SPECIFICATION.md, section 10. ``rehearse`` writes one aggregate record.
"""

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from . import confirmatory, gain_diagnostics, rehearsal
from .access import ProtectedAccessError, _git, choose_output, uncommitted_code
from .config import Project
from .pipeline import write_csv
from .protected_gate import (
    REAL,
    SYNTHETIC,
    code_digest,
    code_digests,
    file_digest,
    preflight,
    read_log,
    read_yaml,
    software,
)

PLAN = "docs/STATISTICAL_ANALYSIS_PLAN.md"


class Failed(AssertionError):
    """A scenario did not behave as expected."""


def need(condition, text: str) -> None:
    if not condition:
        raise Failed(text)


def result_of(project: Project) -> dict:
    path = confirmatory.released(project) / "result.json"
    return json.loads(path.read_text(encoding="utf-8"))


def short(result: dict) -> dict:
    """The aggregate numbers worth keeping in the record."""
    out = {}
    for h in result["hypotheses"]:
        out[h["hypothesis"]] = {
            "status": h["status"],
            "gains": [round(c["gain"], 5) for c in h["comparisons"]],
            "intervals": [[round(c["gain_low"], 5), round(c["gain_high"], 5)] for c in h["comparisons"]],
            "p": h["p"],
            "p_holm": h["p_holm"],
            "conclusion": h["conclusion"],
        }
        if h["comparisons"] and "r2" in h["comparisons"][0]:
            out[h["hypothesis"]]["r2"] = round(h["comparisons"][0]["r2"], 5)
    return out


def conclusions(result: dict) -> list[str]:
    return [h["conclusion"] for h in result["hypotheses"]]


def seal_of(project: Project) -> dict:
    return [e for e in read_log(project, SYNTHETIC) if e["event"] == "predictions_sealed"][-1]["files"]


def run_and_check(project: Project, rule: dict) -> dict:
    """Evaluate, then recompute everything with the separate R program."""
    confirmatory.evaluate(project, SYNTHETIC)
    events = [e["event"] for e in read_log(project, SYNTHETIC)]
    wanted = ["granted", "inputs_opened", "predictions_sealed", "outcomes_opened", "releasing", "released"]
    need(events[-6:] == wanted, f"events in another order: {events}")
    result = result_of(project)
    difference = rehearsal.reference(project, result["run"])
    need(rehearsal.agrees(difference, rule["agreement"]), f"differs from the reference: {difference}")
    return {"result": short(result), "reference_difference": difference, "sealed": seal_of(project)}


def refused(project: Project, reason: str, space=SYNTHETIC) -> str:
    try:
        confirmatory.evaluate(project, space)
    except ProtectedAccessError as error:
        need(re.search(reason, str(error)), f"refused for another reason: {error}")
        need(not confirmatory.released(project).exists(), "a result exists after a refusal")
        return str(error)
    raise Failed("the run was not refused")


def stopped(project: Project, step: str, kind: str) -> dict:
    """The run must stop by itself at this step, for this reason, with no outcome read and no result."""
    try:
        confirmatory.evaluate(project, SYNTHETIC)
    except confirmatory.EvaluationError:
        last = read_log(project, SYNTHETIC)[-1]
        need((last["event"], last["stage"], last["reason"]) == ("stopped", step, kind), f"log says {last}")
        events = [e["event"] for e in read_log(project, SYNTHETIC)]
        need("outcomes_opened" not in events, "outcomes were opened")
        need(not confirmatory.released(project).exists(), "a result exists after a stop")
        return {"stopped_at": step, "reason": kind}
    raise Failed("the run did not stop")


def killed(project: Project, where: str, first: str = "") -> None:
    """Run in another process that dies without warning when ``where`` is called."""
    code = first + (
        "import os, sys\n"
        "from ophthastat import confirmatory as c, protected_gate as g\n"
        "from ophthastat.config import Project\n"
        "die = lambda *a, **k: os._exit(9)\n"
        f"{where} = die\n"
        "c.evaluate(Project.load(sys.argv[1]), g.SYNTHETIC)\n"
    )
    done = subprocess.run([sys.executable, "-c", code, str(project.root)], capture_output=True, text=True)
    need(done.returncode == 9, f"the process was not killed: {done.stderr[-500:]}")
    need(not confirmatory.released(project).exists(), "a result exists after the kill")


def approve_rerun(project: Project, run: str, amendment: int, opened: bool) -> None:
    """What the owner would commit: an amendment, its checksum and a new approval."""
    path = project.root / PLAN
    row = f"| 1.0, amendment {amendment} | made up | Rerun after a stop | Rehearsal | No |\n"
    path.write_text(path.read_text(encoding="utf-8") + row, encoding="utf-8", newline="\n")
    rehearsal.update_manifest(project, plan_sha256=file_digest(path))
    rehearsal.authorise(project, rerun={"of": run, "amendment": amendment, "outcomes_opened": opened})
    rehearsal.commit(project, f"Approve rerun {amendment}")


class Rehearsal:
    """One generated study, and every scenario on its own copy."""

    def __init__(self, source: Project, place: Path):
        self.source, self.place, self.rule = source, place, rehearsal.settings_of(source)
        self.base = rehearsal.build(source, place / "base")
        self.predictions = rehearsal.pilot(self.base, place / "pilot")
        self.choice = rehearsal.options(self.predictions)
        self.all = self.planted("all_three", place / "with_effects")
        self.with_diagnostics = self.copy("with_diagnostics", self.all)
        confirmatory.evaluate(self.with_diagnostics, SYNTHETIC)

    def copy(self, name: str, of: Project | None = None) -> Project:
        return rehearsal.copy(of or self.base, self.place / name)

    def planted(self, name: str, root: Path | None = None) -> Project:
        rule = self.rule["planted"][name]
        project = rehearsal.copy(self.base, root or self.place / name)
        rehearsal.plant_targets(project, self.choice, seed=1, **rule["target"])
        rehearsal.plant_slopes(project, self.predictions, seed=2, **rule["slope"])
        return project

    def change(self, project: Project, **manifest) -> Project:
        if manifest:
            rehearsal.update_manifest(project, **manifest)
        rehearsal.commit(project, "Scenario")
        return project

    # Scenarios 0 to 7

    def generated(self):
        return run_and_check(self.copy("generated"), self.rule)

    def effect(self, name):
        project = self.planted(name)
        out = run_and_check(project, self.rule)
        result, expected = result_of(project), self.rule["planted"][name]["expected"]
        need(conclusions(result) == expected, f"concluded {conclusions(result)}, expected {expected}")
        if name == "wrong_direction":
            need(all(h["p"] == h["p_holm"] == 1 for h in result["hypotheses"]), "a wrong direction has p < 1")
        return out

    # 8 and 9: missing inputs, no convergence

    def missing_predictor(self):
        project = self.copy("missing_predictor", self.all)
        d = rehearsal.protected(project, "risk_predictors")
        d.loc[d.index[d.predictor == "baseline_psd_db"][0], "value"] = float("nan")
        rehearsal.replace(project, "risk_predictors", d)
        out = run_and_check(project, self.rule)
        h3 = result_of(project)["hypotheses"][2]
        need(h3["p"] == h3["p_holm"] == 1 and not h3["comparisons"], "H3 was evaluated")
        need("predictor is missing" in h3["status"], h3["status"])
        need(conclusions(result_of(project)) == ["relevant", "relevant", "not_shown"], "H1 or H2 changed")
        return out

    def missing_table(self):
        project = self.copy("missing_table", self.all)
        (project.root / SYNTHETIC.protected / "risk_predictors.parquet").unlink()
        return {"refused": refused(project, "tables are missing: risk_predictors")}

    def missing_eye(self):
        project = self.copy("missing_eye", self.all)
        d = rehearsal.protected(project, "forecast_landmarks")
        gone = d.eye_id.iloc[0]
        for name in ("forecast_landmarks", "forecast_history"):
            d = rehearsal.protected(project, name)
            rehearsal.replace(project, name, d[d.eye_id != gone])
        return stopped(project, "inputs", "EvaluationError")

    def no_convergence(self):
        place = self.place / "no_convergence"
        project = rehearsal.build(self.source, place, sampling=self.rule["sampling_that_fails"])
        for name in ("forecast_targets", "risk_outcomes"):
            rehearsal.replace(project, name, rehearsal.protected(self.all, name))
        out = run_and_check(project, self.rule)
        h1, h2, h3 = result_of(project)["hypotheses"]
        need(h2["p"] == h2["p_holm"] == 1 and not h2["comparisons"], "H2 was evaluated")
        need("did not converge" in h2["status"], h2["status"])
        need([h1["conclusion"], h3["conclusion"]] == ["relevant", "relevant"], "H1 or H3 changed")
        return out

    # 10 and 11: extreme losses, two eyes

    def extreme_loss(self):
        project = self.copy("extreme_loss", self.all)
        p = self.predictions["slopes"]
        eye = p.eye_id[(p["mean"] - self.predictions["constant"]).idxmin()]
        d = rehearsal.protected(project, "risk_outcomes")
        hit = d.eye_id == eye
        d.loc[hit, "mtd_db"] = -5 - 40.0 * (d.t[hit] - d.t[hit].min())
        rehearsal.replace(project, "risk_outcomes", d)
        d = rehearsal.protected(project, "forecast_targets")
        d.loc[d.index[0], "target_mtd_db"] = -90.0
        rehearsal.replace(project, "forecast_targets", d)
        out = run_and_check(project, self.rule)
        need(conclusions(result_of(project)) == ["relevant", "relevant", "not_shown"], "other conclusions")
        return out

    def two_eyes(self):
        """Second eyes that repeat the first add no information, so nothing may change."""
        done = {}
        for name in ("one_eye", "copied_eye"):
            project, sizes = self.copy(name, self.all), {}
            for table in (*rehearsal.INPUT_TABLES, "forecast_targets", "risk_outcomes"):
                d = rehearsal.protected(project, table)
                first = d[d.eye_id == d.patient_id.map(d.groupby("patient_id").eye_id.min())]
                if name == "copied_eye":
                    side = first.eye_id.str[-1].map({"R": "L", "L": "R"})
                    first = pd.concat([first, first.assign(eye_id=first.patient_id + ":" + side)])
                rehearsal.replace(project, table, first)
                if table.endswith("landmarks"):
                    cohort = "risk" if table.startswith("risk") else "forecasting"
                    sizes[cohort] = [int(first.patient_id.nunique()), len(first)]
            self.change(project, protected_cohorts=sizes)
            done[name] = run_and_check(project, self.rule)
        one, two = (done[n]["result"] for n in ("one_eye", "copied_eye"))
        for h, limit in (("H1", 1e-9), ("H2", 5e-3), ("H3", 1e-9)):  # M4 forecasts use random draws
            gap = max(abs(a - b) for a, b in zip(one[h]["gains"], two[h]["gains"], strict=True))
            need(gap <= limit, f"{h} changed by {gap} when eyes were copied")
            need(h == "H2" or abs(one[h]["p"] - two[h]["p"]) <= 1e-9, f"the p-value of {h} changed")
        return {"result": two, "one_eye_result": one}

    # 12: temporal leakage. Changed future values are compared in ``rehearse``.

    def late_history(self):
        project = self.copy("late_history", self.all)
        d = rehearsal.protected(project, "forecast_history")
        target = rehearsal.protected(project, "forecast_targets").iloc[0]
        late = d[d.eye_id == target.eye_id].tail(1).assign(t=target.t, mtd_db=target.target_mtd_db)
        rehearsal.replace(project, "forecast_history", pd.concat([d, late]))
        return stopped(project, "inputs", "TemporalLeakageError")

    def late_predictor(self):
        project = self.copy("late_predictor", self.all)
        d = rehearsal.protected(project, "risk_predictors")
        row = d.index[d.predictor == "baseline_mtd_db"][0]
        d.loc[row, "measured_at_t"] = d.landmark_t[row] + 1
        rehearsal.replace(project, "risk_predictors", d)
        return stopped(project, "inputs", "RiskInputError")

    # 13 and 14: altered files, wrong tags and approvals

    def altered(self, name, file, reason):
        project = self.copy(name)
        path = project.root / file
        path.write_bytes(path.read_bytes() + b"\n")
        if _git(project, "status", "--porcelain"):
            rehearsal.commit(project, "Altered")
        return {"refused": refused(project, reason)}

    def altered_split(self):
        project = self.copy("altered_split")
        path = project.root / SYNTHETIC.private / "uwhvf_split.parquet"
        d = pd.read_parquet(path)
        d.loc[0, "partition"] = "development" if d.partition[0] == "protected" else "protected"
        d.to_parquet(path, index=False)
        return {"refused": refused(project, "patient split does not match")}

    def no_tag(self):
        project = self.copy("no_tag")
        rehearsal.git(project.root, "tag", "-d", "rehearsal-v1")
        return {"refused": refused(project, "rehearsal-v1 does not exist")}

    def old_tag(self):
        project = self.copy("old_tag")
        (project.root / "note.txt").write_text("x", encoding="utf-8")
        rehearsal.commit(project, "One more commit", tag=False)
        return {"refused": refused(project, "not at the current commit")}

    def dirty_tree(self):
        project = self.copy("dirty_tree")
        (project.root / "note.txt").write_text("x", encoding="utf-8")
        return {"refused": refused(project, "uncommitted changes")}

    def no_approval(self):
        project = self.copy("no_approval")
        rehearsal.authorise(project, authorised=False)
        rehearsal.commit(project, "Withdraw approval")
        return {"refused": refused(project, "does not authorise")}

    def isolation(self):
        """A synthetic approval opens nothing real, and a rehearsal cannot start beside study data."""
        project = self.copy("isolation")
        real = refused(project, "protected_access.yaml does not authorise", REAL)
        (project.root / "data" / "protected").mkdir()
        beside = refused(project, "folder with study data")
        here = preflight(self.source, SYNTHETIC)
        need(here["approval"], "the synthetic namespace is authorised in the study folder")
        need(preflight(self.source, REAL)["approval"], "the real gate is open")
        return {"real_namespace": real, "beside_study_data": beside}

    # 15: interruptions

    def interrupted(self, name, where, opened):
        project = self.copy(name, self.all)
        killed(project, where)
        events = read_log(project, SYNTHETIC)
        run = events[-1]["run"]
        need(("outcomes_opened" in {e["event"] for e in events}) is opened, "outcomes in another state")
        first = refused(project, "did not finish")
        rehearsal.commit(project, "Log")
        approve_rerun(project, run, 2, not opened)
        refused(project, "whether outcomes had been opened")
        approve_rerun(project, run, 3, opened)
        out = run_and_check(project, self.rule)
        need(seal_of(project) == seal_of_first(project), "the rerun made other predictions")
        try:
            confirmatory.evaluate(project, SYNTHETIC)
        except ProtectedAccessError as error:
            return out | {"after_the_kill": first, "after_the_rerun": str(error)}
        raise Failed("a third run was possible")

    def interrupted_release(self):
        """Killed after the last calculation. The finished result is moved, not recalculated."""
        project = self.copy("interrupted_release", self.all)
        killed(project, "c.publish")
        first = refused(project, "result was released")
        confirmatory.finish_release(project, SYNTHETIC)
        need(conclusions(result_of(project)) == ["relevant"] * 3, "other conclusions")
        return {"result": short(result_of(project)), "after_the_kill": first}

    # 16 and 17: added after Phase C0

    def failed_diagnostics(self):
        """Without its reference file no diagnostic works. The decisions must not notice."""
        project = self.copy("failed_diagnostics", self.all)
        (project.root / gain_diagnostics.REFERENCE).write_text("not a reference", encoding="utf-8")
        self.change(project, code=code_digests(project))
        confirmatory.evaluate(project, SYNTHETIC)
        found, normal = result_of(project), result_of(self.with_diagnostics)
        need(not any(d["available"] for d in found["diagnostics"]), "a diagnostic was calculated")
        need(all(d["available"] for d in normal["diagnostics"]), "the comparison run has no diagnostics")
        need(found["hypotheses"] == normal["hypotheses"], "a decision depends on the diagnostics")
        return {"result": short(found), "diagnostics": [d["reason"] for d in found["diagnostics"]]}

    def simultaneous(self):
        """Four processes start the same run together. One may open the tables; the others open nothing."""
        project, start = self.copy("simultaneous", self.all), self.place / "simultaneous_start"
        code = (
            "import sys, time\nfrom pathlib import Path\n"
            "from ophthastat import confirmatory as c, protected_gate as g\n"
            "from ophthastat.config import Project\n"
            "print('ready', flush=True)\n"
            "while not Path(sys.argv[2]).exists(): time.sleep(0.001)\n"
            "try: c.evaluate(Project.load(sys.argv[1]), g.SYNTHETIC); print('done')\n"
            "except g.ProtectedAccessError as e: print('refused')\n"
        )
        processes = [
            subprocess.Popen([sys.executable, "-c", code, str(project.root), str(start)], stdout=subprocess.PIPE, text=True)
            for _ in range(4)
        ]  # fmt: skip
        for p in processes:
            need(p.stdout.readline().strip() == "ready", "a process did not start")
        start.touch()
        said = sorted(p.communicate()[0].strip() for p in processes)
        need(said == ["done", "refused", "refused", "refused"], f"the processes said {said}")
        events = [e["event"] for e in read_log(project, SYNTHETIC)]
        need(events.count("granted") == events.count("outcomes_opened") == 1, "opened more than once")
        need(events.count("refused") == 3, "a refused attempt was not logged")
        return {"result": short(result_of(project)), "processes": said}


def seal_of_first(project: Project) -> dict:
    return [e for e in read_log(project, SYNTHETIC) if e["event"] == "predictions_sealed"][0]["files"]


def scenarios(r: Rehearsal) -> list[tuple]:
    """Number, name, what is expected, and the function that runs it."""
    planted = [
        (1, "no_improvement", "Not shown for all three"),
        (2, "h1_only", "Only H1 supported"),
        (3, "h2_only", "Only H2 supported"),
        (4, "h3_only", "Only H3 supported"),
        (5, "all_three", "All three supported"),
        (6, "small_h1_h3", "H1 and H3 detectable, below the useful size"),
        (6, "small_h2", "H2 detectable, below the useful size; practical size of H1 uncertain"),
        (7, "wrong_direction", "p = 1 for all three"),
    ]
    frozen, code = "config/models.yaml", "r/confirm.R"
    model = "artifacts/confirm/development/models/M4_stan.rds"
    return [
        (0, "generated", "Completes and equals the reference", r.generated),
        *((n, name, text, lambda name=name: r.effect(name)) for n, name, text in planted),
        (8, "missing_predictor", "H3 gets p = 1; H1 and H2 continue", r.missing_predictor),
        (8, "missing_table", "Refused", r.missing_table),
        (8, "missing_eye", "Stopped before outcomes", r.missing_eye),
        (9, "no_convergence", "H2 gets p = 1; H1 and H3 continue", r.no_convergence),
        (10, "extreme_loss", "Completes; one patient does not make H3 significant", r.extreme_loss),
        (11, "two_eyes", "Copied second eyes change nothing", r.two_eyes),
        (12, "late_history", "Stopped before outcomes", r.late_history),
        (12, "late_predictor", "Stopped before outcomes", r.late_predictor),
        (13, "altered_frozen_file", "Refused", lambda: r.altered("altered_frozen_file", frozen, "frozen file")),
        (13, "altered_code", "Refused", lambda: r.altered("altered_code", code, "evaluation code")),
        (13, "altered_model", "Refused", lambda: r.altered("altered_model", model, "M4_stan.rds does not match")),
        (13, "altered_split", "Refused", r.altered_split),
        (14, "no_tag", "Refused", r.no_tag),
        (14, "old_tag", "Refused", r.old_tag),
        (14, "dirty_tree", "Refused", r.dirty_tree),
        (14, "no_approval", "Refused", r.no_approval),
        (14, "isolation", "Neither namespace opens the other", r.isolation),
        (15, "killed_before_outcomes", "No result; refused; one approved rerun completes",
         lambda: r.interrupted("killed_before_outcomes", "g.Vault.outcomes", False)),
        (15, "killed_after_outcomes", "No result; refused; one approved rerun completes",
         lambda: r.interrupted("killed_after_outcomes", "c.score", True)),
        (15, "killed_during_release", "The finished result is completed, not recalculated", r.interrupted_release),
        (16, "failed_diagnostics", "Decisions unchanged; diagnostics reported as not available", r.failed_diagnostics),
        (17, "simultaneous", "One run completes; three are refused and logged", r.simultaneous),
    ]  # fmt: skip


def rehearse(project: Project, output: str | None = None, workers: int = 3, only=None) -> bool:
    """Run every scenario and write ``results/rehearsal``. Returns whether all behaved as expected."""
    project = choose_output(project, bool(only), output)
    place = project.root / "scratch" / "rehearsal"
    rehearsal.remove(place)
    r = Rehearsal(project, place)

    def one(row):
        number, name, expected, run = row
        try:
            record = {"passed": True, "detail": run()}
        except Exception as error:  # a failed scenario is recorded, never dropped
            record = {"passed": False, "detail": {"error": f"{type(error).__name__}: {error}"}}
        print(
            f"rehearsal {number:>2} {name}: {'as expected' if record['passed'] else record['detail']}",
            flush=True,
        )
        return {"scenario": number, "name": name, "expected": expected, **record}

    rows = [s for s in scenarios(r) if not only or s[1] in only]
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(one, rows))
    # Eight sets of future values, one set of predictions: outcomes cannot have reached the forecasts.
    sealed = [
        json.dumps(x["detail"]["sealed"], sort_keys=True)
        for x in records
        if x["scenario"] <= 7 and x["passed"]
    ]
    same = len(set(sealed)) == 1
    passed = same and all(x["passed"] for x in records)
    body = {
        "passed": bool(passed and not only),
        "made_up_data_only": True,
        "predictions_identical_for_all_outcomes": {"outcome_sets": len(sealed), "identical": same},
        "commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
        "code_sha256": code_digest(project),
        "software": software(project),
        "protected_cohorts": read_yaml(r.base, SYNTHETIC.manifest)["protected_cohorts"],
        "scenarios": records,
    }
    folder = project.results / "rehearsal"
    folder.mkdir(parents=True, exist_ok=True)
    text = json.dumps(body, indent=1).replace(str(project.root), ".") + "\n"
    (folder / "rehearsal.json").write_text(text, encoding="utf-8", newline="\n")
    write_csv(summary(records), folder / "scenarios.csv")
    return passed


def summary(records: list[dict]) -> pd.DataFrame:
    rows = []
    for x in records:
        row = {"scenario": x["scenario"], "name": x["name"], "expected": x["expected"], "passed": x["passed"]}
        for h, v in x["detail"].get("result", {}).items():
            row |= {f"{h}_gain": min(v["gains"], default=None), f"{h}_p_holm": v["p_holm"], f"{h}_conclusion": v["conclusion"]}  # fmt: skip
        rows.append(row)
    return pd.DataFrame(rows)
