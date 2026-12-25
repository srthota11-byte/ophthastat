"""The gate of the one protected evaluation, and the only code that reads protected tables.

Two namespaces share this code. ``REAL`` is the study. ``SYNTHETIC`` exists only inside throwaway
rehearsal folders with made-up data. Each has its own authorisation, tag, tables and log, and
refuses the other's patients. docs/PROTECTED_EVALUATION_SPECIFICATION.md, sections 2 to 9.

This stops accidents. It cannot stop someone from reading the public raw files.
"""

import hashlib
import json
import os
import platform
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import pandas as pd
import yaml

from .access import ProtectedAccessError, _git
from .config import Project
from .single_run import RunInProgressError, log_access, only_run, opened_runs, record_opened
from .split import DEVELOPMENT, SplitError, assign, membership_hash

HYPOTHESES = ("H1", "H2", "H3")
INPUT_TABLES = ("forecast_landmarks", "forecast_history", "risk_landmarks", "risk_predictors")
OUTCOME_TABLES = ("forecast_targets", "risk_outcomes")
FROZEN_MANIFEST = "config/protected_run_manifest.yaml"
SETTINGS = "config/protected_evaluation.yaml"
REAL_DATA = ("data/raw", "data/processed", "data/private", "data/protected")
OPENED = "granted"  # the event that uses up the one evaluation


@dataclass(frozen=True)
class Namespace:
    """Where one kind of evaluation keeps its authorisation, data and log."""

    name: str
    prefix: str  # of every patient number
    access: str
    manifest: str
    development: str
    private: str
    protected: str
    log: str


REAL = Namespace(
    "real", "uwhvf:", "config/protected_access.yaml", "config/protected_execution_manifest.yaml",
    "data/processed/uwhvf/development", "data/private", "data/protected/uwhvf",
    "governance/protected_access_log.jsonl",
)  # fmt: skip
SYNTHETIC = Namespace(
    "synthetic", "synthetic:", "config/synthetic_access.yaml", "config/synthetic_execution_manifest.yaml",
    "data/synthetic/development", "data/synthetic/private", "data/synthetic/protected",
    "governance/synthetic_access_log.jsonl",
)  # fmt: skip


class SealError(ProtectedAccessError):
    """Outcomes were requested without valid stored predictions."""


# ---- Checksums ---------------------------------------------------------------------------------


def file_digest(path) -> str:
    """SHA-256 of a text file with line endings ignored, as in the frozen manifest."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def binary_digest(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frame_digest(frame: pd.DataFrame, columns) -> str:
    """SHA-256 of the values, whatever the row order or file format."""
    columns = list(columns)
    text = (
        frame[columns]
        .sort_values(columns)
        .to_csv(index=False, float_format="%.17g", lineterminator="\n", na_rep="NA")
    )
    return hashlib.sha256(text.encode()).hexdigest()


def list_digest(names) -> str:
    return hashlib.sha256("\n".join(sorted(map(str, names))).encode()).hexdigest()


def read_yaml(project: Project, name: str) -> dict:
    path = project.root / name
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.is_file() else {}


def evaluation_files(project: Project) -> list[str]:
    """Every file whose content can change the result: frozen files first, then the rest."""
    frozen = [n for files in read_yaml(project, FROZEN_MANIFEST)["frozen_code"].values() for n in files]
    return [*frozen, FROZEN_MANIFEST_RULES, *read_yaml(project, SETTINGS)["evaluation_code"]]


FROZEN_MANIFEST_RULES = "docs/FROZEN_HYPOTHESES.md"


def hypothesis_text(project: Project) -> str:
    """The tables that define H1, H2 and H3. The document's status notes may change."""
    text = (project.root / FROZEN_MANIFEST_RULES).read_text(encoding="utf-8")
    part = text[text.index("## H1 and H2") : text.index("## All three")]
    return "\n".join(line for line in part.splitlines() if line.startswith("|"))


def code_digests(project: Project) -> dict[str, str]:
    out = {}
    for name in evaluation_files(project):
        if name == FROZEN_MANIFEST_RULES:
            out[name] = hashlib.sha256(hypothesis_text(project).encode()).hexdigest()
        else:
            path = project.root / name
            out[name] = file_digest(path) if path.is_file() else "missing"
    return out


def code_digest(project: Project) -> str:
    """One checksum for all code and settings that a rehearsal covers."""
    return list_digest(f"{n} {d}" for n, d in code_digests(project).items())


# ---- Software ----------------------------------------------------------------------------------


def r_command() -> list[str]:
    text = os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript")
    if os.name != "nt":
        import shlex

        return shlex.split(text)
    return [text] if Path(text).exists() else text.split()


def software(project: Project) -> dict[str, str]:
    """Versions that can affect the result. Starts R once."""
    wanted = read_yaml(project, SETTINGS)["software"]
    out = {"system": platform.system(), "python": platform.python_version()}
    out |= {name: version(name) for name in wanted["python"]}
    names = ", ".join(f"'{n}'" for n in wanted["r"])
    code = (
        "cat(paste0('R=', getRversion()), sep='\\n');"
        f"for (p in c({names})) cat(paste0(p, '=', packageVersion(p)), sep='\\n')"
    )
    try:
        done = subprocess.run([*r_command(), "-e", code], capture_output=True, text=True)
    except FileNotFoundError:
        return out | {"R": "not found"}
    found = dict(re.findall(r"^(\w+)=(\S+)$", done.stdout, re.M))
    return out | {n: found.get(n, "not found") for n in ("R", *wanted["r"])}


# ---- The access log ----------------------------------------------------------------------------


def read_log(project: Project, space: Namespace) -> list[dict]:
    """All events. Refuses a log in which a line was changed or removed."""
    path = project.root / space.log
    if not path.exists():
        return []
    with log_access(project, space.name):
        lines = path.read_text(encoding="utf-8").splitlines()
    events, last = [], ""
    for number, line in enumerate(lines, start=1):
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            raise ProtectedAccessError(f"line {number} of the access log cannot be read") from None
        if event.get("previous") != last:
            raise ProtectedAccessError(f"the access log was edited before line {number}")
        events.append(event)
        last = hashlib.sha256(line.encode()).hexdigest()
    return events


def write_event(project: Project, space: Namespace, **event) -> None:
    path = project.root / space.log
    path.parent.mkdir(parents=True, exist_ok=True)
    with log_access(project, space.name):  # the checksum and the new line belong together
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        event = {
            "time_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "namespace": space.name,
            **event,
            "commit": _git(project, "rev-parse", "HEAD"),
            "previous": hashlib.sha256(lines[-1].encode()).hexdigest() if lines else "",
        }
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(event) + "\n")
            f.flush()
            os.fsync(f.fileno())


# ---- Checks ------------------------------------------------------------------------------------
# Each returns None if it holds and a reason if it does not.


@dataclass(frozen=True)
class Gate:
    project: Project
    space: Namespace

    @property
    def rule(self) -> dict:
        return read_yaml(self.project, self.space.access)

    @property
    def manifest(self) -> dict:
        return read_yaml(self.project, self.space.manifest)

    def path(self, name) -> Path:
        return self.project.root / name

    def namespace(self):
        marked = self.rule.get("namespace", "real")
        if marked != self.space.name:
            return f"the authorisation is marked {marked}, not {self.space.name}"
        if self.space is not REAL and (found := [d for d in REAL_DATA if self.path(d).exists()]):
            return f"a rehearsal cannot run in a folder with study data: {', '.join(found)}"

    def approval(self):
        name = self.rule.get("authorised_by")
        if self.rule.get("authorised") is not True or not (isinstance(name, str) and name.strip()):
            return f"{self.space.access} does not authorise access"

    def hypotheses(self):
        frozen = self.rule.get("frozen_specifications") or {}
        if missing := [h for h in HYPOTHESES if not frozen.get(h)]:
            return f"specifications not frozen: {', '.join(missing)}"
        for name, commit in frozen.items():
            if _git(self.project, "merge-base", "--is-ancestor", str(commit), "HEAD") is None:
                return f"the frozen specification commit for {name} is not in this history"

    def first_use(self):
        try:
            events = read_log(self.project, self.space)
        except ProtectedAccessError as problem:
            return str(problem)
        runs = [e["run"] for e in events if e["event"] == OPENED]
        if unknown := sorted(set(opened_runs(self.project, self.space.name)) - set(runs)):
            return f"run {unknown[-1]} opened the protected set, and this log does not mention it"
        if not runs:
            if self.path("results/confirmatory").exists() or any(
                self.path("artifacts/confirm/runs").glob("*")
            ):
                return "files of an earlier run exist that the access log does not mention"
            return "a rerun is approved, but no run was ever opened" if self.rule.get("rerun") else None
        return self._rerun(events, runs)

    def _rerun(self, events, runs):
        """An earlier run exists. Only an approved rerun of a stopped run may follow it."""
        of = [e for e in events if e["run"] == runs[-1]]
        names = {e["event"] for e in of}
        if "released" in names or "releasing" in names:
            return "the protected set has already been opened once, and its result was released"
        rerun = self.rule.get("rerun")
        if not rerun:
            return f"the protected set has already been opened once (run {runs[-1]} did not finish)"
        if rerun.get("of") != runs[-1]:
            return f"the approved rerun names {rerun.get('of')}, but the last run is {runs[-1]}"
        if rerun.get("outcomes_opened") is not ("outcomes_opened" in names):
            return "the rerun approval must say correctly whether outcomes had been opened"
        number = rerun.get("amendment")
        used = [e.get("amendment") for e in events if e["event"] == OPENED]
        if number in used:
            return f"amendment {number} was already used for a rerun"
        plan = self.path("docs/STATISTICAL_ANALYSIS_PLAN.md").read_text(encoding="utf-8")
        if not isinstance(number, int) or not re.search(rf"^\| [\d.]+, amendment {number} \|", plan, re.M):
            return f"the plan has no amendment {number} that explains the rerun"

    def working_tree(self):
        if _git(self.project, "rev-parse", "HEAD") is None:
            return "not a Git repository with commits"
        lines = (_git(self.project, "status", "--porcelain", "-uall") or "").splitlines()
        if [line for line in lines if not line.endswith(self.space.log)]:
            return "the working tree has uncommitted changes"

    def tags(self):
        plan, run = self.rule.get("required_plan_tag"), self.rule.get("required_run_tag")
        if not plan or _git(self.project, "rev-parse", "--verify", f"{plan}^{{commit}}") is None:
            return f"tag {plan} does not exist"
        head = _git(self.project, "rev-parse", "HEAD")
        found = _git(self.project, "rev-parse", "--verify", f"{run}^{{commit}}") if run else None
        if found is None:
            return f"tag {run} does not exist"
        if found != head:
            return f"tag {run} is not at the current commit"

    def plan(self):
        recorded = self.manifest.get("plan_sha256")
        if not recorded:
            return f"{self.space.manifest} does not record the plan"
        if file_digest(self.path("docs/STATISTICAL_ANALYSIS_PLAN.md")) != recorded:
            return "the analysis plan is not the recorded one"

    def frozen_files(self):
        frozen = read_yaml(self.project, FROZEN_MANIFEST).get("frozen_code") or {}
        files = {n: d for part in frozen.values() for n, d in part.items()}
        if set(frozen) != {"shared", *HYPOTHESES} or not files:
            return f"{FROZEN_MANIFEST} does not list the frozen files"
        for name, digest in files.items():
            path = self.path(name)
            if not path.is_file() or file_digest(path) != digest:
                return f"frozen file {name} does not match its checksum"

    def evaluation_code(self):
        recorded = self.manifest.get("code") or {}
        found = code_digests(self.project)
        if bad := sorted(n for n in {*recorded, *found} if recorded.get(n) != found.get(n)):
            return f"evaluation code is not the recorded code: {', '.join(bad[:3])}"
        here = Path(__file__).parent
        for name in found:
            if name.startswith("python/ophthastat/"):
                running = here / Path(name).name
                if not running.is_file() or file_digest(running) != found[name]:
                    return f"the running program is not the code in this folder: {name}"

    def patient_split(self):
        path = self.path(self.space.private) / "uwhvf_split.parquet"
        expected = self.manifest.get("split_sha256")
        if not path.is_file():
            return "the patient split is not available"
        if self.space is REAL and expected != self.project.study["split"]["membership_sha256"]:
            return "the execution manifest and config/study.yaml name different splits"
        found = pd.read_parquet(path)
        links = pd.read_parquet(self.path(self.space.private) / "uwhvf_links.parquet")
        rule = self.project.study["split"]
        people = dict(zip(links.patient_id, links.person_id, strict=True))
        again = assign(found.patient_id, rule["seed"], rule["protected_fraction"], people)
        if membership_hash(found) != expected or membership_hash(again) != expected:
            return "the patient split does not match its recorded hash"

    def models(self):
        from .confirm_models import problems

        return problems(self.project, self.space, self.manifest.get("models") or {})

    def rehearsal(self):
        record = self.manifest.get("rehearsal") or {}
        if self.space is not REAL:
            return None  # this is the rehearsal
        path = self.path(record.get("file", "results/rehearsal/rehearsal.json"))
        if not path.is_file():
            return "no rehearsal is recorded"
        if file_digest(path) != record.get("sha256"):
            return "the rehearsal record is not the one in the execution manifest"
        found = json.loads(path.read_text(encoding="utf-8"))
        if found.get("passed") is not True:
            return "the recorded rehearsal did not pass"
        if found.get("code_sha256") != code_digest(self.project):
            return "the code has changed since the rehearsal"

    def software(self):
        allowed, found = self.manifest.get("software") or [], software(self.project)
        if found not in allowed:
            wrong = {k: v for k, v in found.items() if not any(a.get(k) == v for a in allowed)}
            return f"the software is not a rehearsed environment: {wrong or found}"

    def tables(self):
        names = (*INPUT_TABLES, *OUTCOME_TABLES)
        folder = self.path(self.space.protected)
        if missing := [n for n in names if not (folder / f"{n}.parquet").is_file()]:
            return f"protected tables are missing: {', '.join(missing)}"


CHECKS = ("namespace", "approval", "hypotheses", "first_use", "working_tree", "tags", "plan", "frozen_files",
          "evaluation_code", "patient_split", "models", "rehearsal", "software", "tables")  # fmt: skip


def preflight(project: Project, space: Namespace = REAL) -> dict[str, str | None]:
    """Every check with its reason for failing, or None. Reads no protected table and writes nothing."""
    gate, out = Gate(project, space), {}
    for name in CHECKS:
        try:
            out[name] = getattr(gate, name)()
        except (OSError, KeyError, ValueError, SplitError) as error:
            out[name] = f"could not be checked ({type(error).__name__}: {error})"
    return out


# ---- Opening -----------------------------------------------------------------------------------


class Vault:
    """Protected tables of one granted run, in two steps: inputs, then outcomes against a seal."""

    def __init__(self, project: Project, space: Namespace, run: str, earlier_seal: dict | None):
        self._project, self._space, self.run = project, space, run
        self._earlier, self._seal = earlier_seal, None

    def log(self, event: str, **details) -> None:
        write_event(self._project, self._space, run=self.run, event=event, **details)

    def _read(self, names) -> dict[str, pd.DataFrame]:
        folder, out = self._project.root / self._space.protected, {}
        for name in names:
            frame = pd.read_parquet(folder / f"{name}.parquet")
            if not frame.patient_id.str.startswith(self._space.prefix).all():
                raise ProtectedAccessError(f"{name} holds patients of another namespace")
            if (frame.eye_id.str.replace(r":[RL]$", "", regex=True) != frame.patient_id).any():
                raise ProtectedAccessError(f"{name}: patient and eye numbers disagree")
            out[name] = frame
        return out

    def inputs(self) -> dict[str, pd.DataFrame]:
        self.log("inputs_opened", tables=list(INPUT_TABLES))
        return self._read(INPUT_TABLES)

    def seal(self, files) -> dict[str, str]:
        """Record the checksum of every prediction file. After this the predictions are final."""
        if self._seal is not None:
            raise SealError("the predictions are already sealed")
        files = {Path(f).name: Path(f) for f in files}
        digests = {n: binary_digest(p) for n, p in files.items()}
        if self._earlier and self._earlier != digests:
            raise SealError("the predictions differ from those of the stopped run")
        self.log("predictions_sealed", files=digests)
        self._seal = (files, digests)
        return digests

    def verify_seal(self) -> None:
        if self._seal is None:
            raise SealError("outcomes open only after the predictions are sealed")
        files, digests = self._seal
        for name, path in files.items():
            if not path.is_file() or binary_digest(path) != digests[name]:
                raise SealError(f"{name} changed after it was sealed")

    def outcomes(self) -> dict[str, pd.DataFrame]:
        self.verify_seal()
        self.log("outcomes_opened", tables=list(OUTCOME_TABLES))
        return self._read(OUTCOME_TABLES)


def open_protected(project: Project, space: Namespace = REAL) -> Vault:
    """Open the protected set once, if every check passes. Every attempt is logged.

    The checks and the entry that uses up the run happen under one lock, so of several attempts at
    the same moment at most one can pass.
    """
    try:
        with only_run(project, space.name):
            return _open(project, space)
    except RunInProgressError as busy:
        write_event(project, space, run=None, event="refused", failed=["first_use"], reason=str(busy))
        raise


def _open(project: Project, space: Namespace) -> Vault:
    failed = {k: v for k, v in preflight(project, space).items() if v}
    if failed:
        reason = next(iter(failed.values()))
        if failed.get("first_use") is None or "access log" not in failed["first_use"]:
            write_event(project, space, run=None, event="refused", failed=sorted(failed), reason=reason)
        raise ProtectedAccessError("; ".join(failed.values()))
    events, rule = read_log(project, space), Gate(project, space).rule
    seals = [e["files"] for e in events if e["event"] == "predictions_sealed"]
    run = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
    details = {"approved_by": rule["authorised_by"]}
    if rerun := rule.get("rerun"):
        details |= {"rerun_of": rerun["of"], "amendment": rerun["amendment"]}
    write_event(project, space, run=run, event=OPENED, **details)
    record_opened(project, space.name, run)
    return Vault(project, space, run, seals[-1] if seals else None)


__all__ = ["DEVELOPMENT", "REAL", "SYNTHETIC", "Namespace", "ProtectedAccessError", "Vault", "open_protected"]
