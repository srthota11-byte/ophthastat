"""The only supported ways to read analysis data.

``load`` returns development data and has no option for anything else. Protected
data come only through ``open_protected``, which refuses unless every condition
in SAP section 9 holds, and which records each attempt.

This stops accidents. It cannot stop someone from reading the public raw files.
"""

import json
import subprocess
from datetime import UTC, datetime

import pandas as pd

from .config import OutputError, Project
from .split import DEVELOPMENT, PROTECTED, SplitError, partition_of

HYPOTHESES = ("H1", "H2", "H3")
UWHVF_TABLES = {
    "visits",
    "points",
    "rate_eyes",
    "rate_exams",
    "forecast_landmarks",
    "forecast_history",
    "forecast_targets",
    "risk_landmarks",
    "risk_predictors",
    "risk_outcomes",
}
OTHER_TABLES = {
    "grape": {"visits", "points", "baseline", "association_eyes"},
    "lei_sfd": {"visits", "points", "structure"},
}


class ProtectedAccessError(PermissionError):
    """Protected data were requested without authorisation."""


def load(project: Project, dataset: str, table: str) -> pd.DataFrame:
    """Development data for UWHVF; everything for GRAPE and LEI-SFD, which have no hold-out."""
    if dataset != "uwhvf":
        if table not in OTHER_TABLES.get(dataset, ()):
            raise KeyError(f"no table {table!r} in {dataset!r}")
        return pd.read_parquet(project.interim / dataset / f"{table}.parquet")
    if table not in UWHVF_TABLES:
        raise KeyError(f"no table {table!r} in 'uwhvf'")
    frame = pd.read_parquet(project.processed / "uwhvf" / DEVELOPMENT / f"{table}.parquet")
    assert_development(project, frame)
    return frame


def assert_development(project: Project, frame: pd.DataFrame) -> None:
    assignment = pd.read_parquet(project.private / "uwhvf_split.parquet")
    patients = frame.eye_id.str.rsplit(":", n=1).str[0]
    if (partition_of(assignment, patients) != DEVELOPMENT).any():
        raise SplitError("protected patients found in a development table")


def _git(project, *args):
    done = subprocess.run(["git", "-C", str(project.root), *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def uncommitted_code(project) -> bool:
    """Whether code or settings differ from the last commit. False outside a Git checkout."""
    return bool(_git(project, "status", "--porcelain", "--", "python", "r", "config", "stan"))


def choose_output(project: Project, quick: bool, output: str | None = None) -> Project:
    """Decide where a run writes. Quick runs go to scratch, and can never be sent to production."""
    output = output or ("smoke" if quick else "production")
    if output == "production" and quick:
        raise OutputError("a run with fewer replicates cannot write to the production results")
    if output == "production" and uncommitted_code(project):
        raise OutputError(
            "code or settings are not committed; commit them, or use --output development to try them"
        )
    return project.writing_to(output)


def _refusal(project: Project, events: list) -> str | None:
    gate = project.access
    if gate.get("authorised") is not True or not gate.get("authorised_by"):
        return "config/protected_access.yaml does not authorise access"
    frozen = gate.get("frozen_specifications") or {}
    if missing := [h for h in HYPOTHESES if not frozen.get(h)]:
        return f"specifications not frozen: {', '.join(missing)}"
    if any(e["decision"] == "granted" for e in events):
        return "the protected set has already been opened once"
    head = _git(project, "rev-parse", "HEAD")
    if head is None:
        return "not a Git repository with commits"
    changed = [
        line
        for line in (_git(project, "status", "--porcelain") or "").splitlines()
        if not line.endswith("governance/protected_access_log.jsonl")
    ]
    if changed:
        return "the working tree has uncommitted changes"
    if _git(project, "rev-parse", "--verify", f"{gate['required_plan_tag']}^{{commit}}") is None:
        return f"tag {gate['required_plan_tag']} does not exist"
    if _git(project, "rev-parse", "--verify", f"{gate['required_run_tag']}^{{commit}}") != head:
        return f"tag {gate['required_run_tag']} is not at the current commit"
    for name, commit in frozen.items():
        if _git(project, "merge-base", "--is-ancestor", str(commit), "HEAD") is None:
            return f"the frozen specification commit for {name} is not in this history"
    return None


def open_protected(project: Project, purpose: str) -> dict[str, pd.DataFrame]:
    """All protected cohort tables, once, for the joint evaluation of H1, H2 and H3."""
    log = project.access_log
    events = (
        [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    )
    refusal = _refusal(project, events)
    event = {
        "time_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "purpose": purpose,
        "commit": _git(project, "rev-parse", "HEAD"),
        "decision": "refused" if refusal else "granted",
        "reason": refusal,
    }
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(event) + "\n")
    if refusal:
        raise ProtectedAccessError(refusal)
    folder = project.protected / "uwhvf"
    return {t: pd.read_parquet(folder / f"{t}.parquet") for t in sorted(UWHVF_TABLES)}


__all__ = ["DEVELOPMENT", "PROTECTED", "ProtectedAccessError", "assert_development", "load", "open_protected"]
