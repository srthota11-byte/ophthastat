"""``ophthastat confirm <action>``: preparation, rehearsal, preflight and the one protected run."""

import json
import sys

import yaml

from . import confirm_models, confirm_report, confirmatory, gain_validation, multiplicity, rehearsal_scenarios
from .access import DEVELOPMENT, uncommitted_code
from .config import OutputError, Project
from .protected_gate import (
    FROZEN_MANIFEST,
    REAL,
    SYNTHETIC,
    Namespace,
    code_digest,
    code_digests,
    file_digest,
    preflight,
    read_yaml,
)
from .split import PROTECTED

ACTIONS = (
    "prepare",
    "rehearse",
    "multiplicity",
    "reference",
    "diagnostics",
    "manifest",
    "template",
    "preflight",
    "run",
    "finish-release",
)
REHEARSAL = "results/rehearsal/rehearsal.json"
TEMPLATE = "docs/PROTECTED_RESULT_TEMPLATE.md"


def protected_cohorts(project: Project) -> dict:
    """Sizes published in Phase 1. No protected table is read."""
    import pandas as pd

    d = pd.read_csv(project.production_results / "partition_counts.csv")
    d = d[d.partition == PROTECTED].set_index("cohort")
    return {
        name: [int(d.patients[cohort]), int(d.eyes[cohort])]
        for name, cohort in (("forecasting", "forecast"), ("risk", "risk"))
    }


def write_manifest(project: Project) -> None:
    """The record that the gate compares everything with."""
    if uncommitted_code(project):
        raise OutputError("commit the code before writing the execution manifest")
    record = json.loads((project.root / REHEARSAL).read_text(encoding="utf-8"))
    if not record["passed"] or record["code_sha256"] != code_digest(project):
        raise OutputError("the recorded rehearsal did not pass with this code")
    models = json.loads((confirm_models.folder(project) / "models.json").read_text(encoding="utf-8"))
    cohorts = protected_cohorts(project)
    frozen = read_yaml(project, FROZEN_MANIFEST)["cohorts"]["risk"]
    if cohorts["risk"] != [frozen["protected_patients"], frozen["protected_eyes"]]:
        raise OutputError("two records of the H3 cohort size disagree")
    content = {
        "status": "prepared, not authorised",
        "plan_sha256": file_digest(project.root / "docs" / "STATISTICAL_ANALYSIS_PLAN.md"),
        "split_sha256": project.study["split"]["membership_sha256"],
        "protected_cohorts": cohorts,
        "rehearsal": {
            "file": REHEARSAL,
            "sha256": file_digest(project.root / REHEARSAL),
            "commit": record["commit"],
        },
        "software": [record["software"]],
        "code": code_digests(project),
        "models": models,
    }
    head = (
        "# What the protected run will use: checksums, sizes and versions. It authorises nothing.\n"
        "# Written by `ophthastat confirm manifest`. The gate is config/protected_access.yaml.\n"
        f"# Models were fitted to {DEVELOPMENT} patients only. Their files stay outside Git.\n"
    )
    text = head + yaml.safe_dump(content, sort_keys=False, allow_unicode=True)
    (project.root / REAL.manifest).write_text(text, encoding="utf-8", newline="\n")


def show_preflight(project: Project, space: Namespace) -> int:
    checks = preflight(project, space)
    for name, problem in checks.items():
        print(f"{'FAIL' if problem else 'ok  '}  {name.replace('_', ' ')}{': ' + problem if problem else ''}")
    failed = sum(bool(p) for p in checks.values())
    print(
        f"preflight ({space.name}): {len(checks) - failed} of {len(checks)} checks hold; nothing was opened"
    )
    return 1 if failed else 0


def main(project: Project, action: str, synthetic: bool = False, output: str | None = None) -> int:
    space = SYNTHETIC if synthetic else REAL
    if action == "preflight":
        return show_preflight(project, space)
    if action == "prepare":
        record = confirm_models.prepare(project, space)
        for model, state in record["status"].items():
            print(f"{model}: {'usable' if state['usable'] else 'NOT usable'} {state}")
        return 0
    if action == "manifest":
        write_manifest(project)
        return 0
    if action == "template":
        text = confirm_report.render(None)
        (project.root / TEMPLATE).write_text(text, encoding="utf-8", newline="\n")
        return 0
    if action == "reference":
        gain_validation.write_reference(project)
        return 0
    studies = {
        "rehearse": rehearsal_scenarios.rehearse,
        "multiplicity": multiplicity.multiplicity,
        "diagnostics": gain_validation.validate,
    }
    if action in studies:
        passed = studies[action](project, output)
        print(f"{action}: {'passed' if passed else 'FAILED'}")
        return 0 if passed else 1
    run = confirmatory.evaluate if action == "run" else confirmatory.finish_release
    try:
        print(f"released: {run(project, space)}")
    except PermissionError as refusal:
        print(f"Refused: {refusal}", file=sys.stderr)
        return 1
    return 0
