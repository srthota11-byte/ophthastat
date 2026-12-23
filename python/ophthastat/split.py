"""One person-level assignment for UWHVF, shared by every cohort and hypothesis.

People are ranked by SHA-256("<seed>:<person>") and the first 30% are protected.
A person is a record number, or a group of record numbers that linkage.py found
to share an exam; all of them go to the same side. The rule gives the same answer
on every platform and does not depend on a random number library.
"""

import hashlib

import pandas as pd

from .config import Project

DEVELOPMENT, PROTECTED = "development", "protected"


class SplitError(RuntimeError):
    """The patient assignment is missing, altered or violated."""


def assign(patient_ids, seed: int, fraction: float, people: dict | None = None) -> pd.DataFrame:
    people = people or {}
    patients = sorted(set(patient_ids))
    if not patients or not 0 < fraction < 1:
        raise SplitError("need at least one patient and a fraction between 0 and 1")
    ranked = sorted(
        {people.get(p, p) for p in patients}, key=lambda p: hashlib.sha256(f"{seed}:{p}".encode()).hexdigest()
    )
    protected = set(ranked[: round(len(ranked) * fraction)])
    return pd.DataFrame(
        {
            "patient_id": patients,
            "partition": [PROTECTED if people.get(p, p) in protected else DEVELOPMENT for p in patients],
        }
    )


def membership_hash(assignment: pd.DataFrame) -> str:
    lines = sorted(f"{p},{s}" for p, s in zip(assignment.patient_id, assignment.partition, strict=True))
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def frozen_assignment(project: Project, patient_ids, people: dict) -> pd.DataFrame:
    """Recompute the assignment and insist that it matches the committed hash."""
    rule = project.study["split"]
    if rule["algorithm"] != "sha256-rank-person-v1":
        raise SplitError(f"unknown split algorithm {rule['algorithm']!r}")
    assignment = assign(patient_ids, rule["seed"], rule["protected_fraction"], people)
    found, expected = membership_hash(assignment), rule["membership_sha256"]
    if found != expected:
        raise SplitError(f"split membership hash is {found}, but config/study.yaml records {expected}")
    return assignment


def partition_of(assignment: pd.DataFrame, patient_ids: pd.Series) -> pd.Series:
    partition = patient_ids.map(assignment.set_index("patient_id").partition)
    if partition.isna().any():
        raise SplitError(f"{int(partition.isna().sum())} rows belong to patients without an assignment")
    return partition
