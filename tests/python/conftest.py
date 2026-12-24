"""Synthetic stand-ins for the raw files. Every value here is made up.

``make_project`` writes files with the same layouts as UWHVF, GRAPE and LEI-SFD,
pins their checksums, and returns a project that the real pipeline can run on.
"""

import hashlib
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from ophthastat import linkage, readers, split
from ophthastat.config import Project

REPO = Path(__file__).resolve().parents[2]
BLIND = (26, 35)


@pytest.fixture(autouse=True)
def no_real_protected_data(monkeypatch):
    """No test may read a real protected measurement. Eye and patient numbers alone may be read."""
    read, closed = pd.read_parquet, REPO / "data" / "protected"

    def guarded(path, *args, **kwargs):
        numbers_only = set(kwargs.get("columns") or ["all"]) <= {"eye_id", "patient_id"}
        if closed.resolve() in Path(path).resolve().parents and not numbers_only:
            raise AssertionError(f"a test tried to read real protected data: {path}")
        return read(path, *args, **kwargs)

    monkeypatch.setattr(pd, "read_parquet", guarded)


def fingerprint(folder) -> dict:
    """Every file under a folder with its checksum, to show that nothing was added, removed or changed."""
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(Path(folder).rglob("*"))
        if p.is_file()
    }


def uwhvf_frame(patients=60, seed=1) -> pd.DataFrame:
    """Made-up exams. Patients 1 to 3 are special cases the pipeline must handle."""
    rng = np.random.default_rng(seed)
    rows = []
    for patient in range(1, patients + 1):
        start = 12.0 if patient == 1 else rng.uniform(40, 80)
        for eye in ("Right", "Left"):
            level, times = rng.uniform(-9, -3), np.r_[0, np.cumsum(rng.uniform(0.4, 1.2, rng.integers(3, 9)))]
            for number, t in enumerate(times, start=1):
                sens = np.clip(np.round(30 + level + rng.normal(0, 4, 54)), 0, 50)
                shift = 22.0 if (patient, eye, number) == (2, "Right", 2) else 0.0  # implausible MTD
                td = np.round(sens - 30 + shift, 2)
                td[[b - 1 for b in BLIND]] = np.nan
                seen = [i for i in range(54) if i + 1 not in BLIND]
                rows.append(
                    {
                        "PatID": patient,
                        "Gender": np.nan if patient == 3 else "FM"[patient % 2],
                        "Eye": eye,
                        "FieldN": number,
                        "Age": start + t,
                        "Time_from_Baseline": t,
                        "MS": sens[seen].mean(),
                        "MTD": td[seen].mean(),
                        "PSD": 2.0,
                    }
                    | {f"Sens_{i + 1}": sens[i] for i in range(54)}
                    | {f"TD_{i + 1}": td[i] for i in range(54)}
                )
    frame = pd.DataFrame(rows)
    # Patients 4 and 5: the same person under two numbers, sharing one exam.
    copy = frame[(frame.PatID == 4) & (frame.Eye == "Right") & (frame.FieldN == 1)].iloc[0]
    target = frame.index[(frame.PatID == 5) & (frame.Eye == "Right") & (frame.FieldN == 1)][0]
    columns = [c for c in frame if c.startswith(("Sens_", "TD_")) or c in ("MS", "MTD")]
    frame.loc[target, columns] = copy[columns].to_numpy(float)
    return frame


def grape_sheets(patients=12, seed=2):
    rng = np.random.default_rng(seed)
    base, follow = [], []
    for subject in range(1, patients + 1):
        for eye in ("OD", "OS"):
            fields = []
            for visit in range(1, 5):
                values = np.round(rng.uniform(5, 28, 61))
                values[[21, 32]] = -1
                if visit == 2:
                    values[0] = -1
                fields.append(values.tolist())
                follow.append(
                    [subject, eye, visit, (visit - 1) * 0.7, 15 + visit, "/", "/", "/", *values.tolist()]
                )
            rnfl = ["/"] * 5 if subject == 1 else [55 if subject == 2 else 85, 90, 70, 88, 65]
            base.append(
                [
                    subject,
                    eye,
                    45,
                    "FM"[subject % 2],
                    16,
                    540,
                    4,
                    0,
                    0,
                    0,
                    "ACG" if subject == 3 else "OAG",
                    *rnfl,
                    "/",
                    "/",
                    "/",
                    *fields[0],
                ]
            )
    head = {
        80: {0: "Subject Number", 1: "Laterality", 2: "Age", 4: "IOP", 5: "CCT", 11: "OCT RNFL thickness"},
        69: {0: "Subject Number", 1: "Laterality", 2: "Visit Number", 3: "Interval Years", 4: "IOP"},
    }
    out = {}
    for sheet, rows in (("Baseline", base), ("Follow-up", follow)):
        width = len(rows[0])
        out[sheet] = pd.DataFrame([[head[width].get(i) for i in range(width)], [None] * width, *rows])
    return out


def lei_frames(people=5, seed=3):
    rng = np.random.default_rng(seed)
    person = pd.DataFrame(
        [
            {"person": p, "eye": e, "age": 60, "sex": "F", "oct_scan": 1}
            for p in range(1, people + 1)
            for e in "LR"
        ]
    )
    frames = {}
    for variant in readers.LEI_VARIANTS:
        rows = []
        for k, who in enumerate(person.itertuples(), start=1):
            for visit in range(1, 11):
                rows.append(
                    [
                        k,
                        who.person,
                        who.eye,
                        visit,
                        *rng.uniform(-1 if variant == "true" else 0, 30, 52),
                        *rng.uniform(-10, 1, 52),
                        *rng.uniform(50, 120, 6),
                    ]
                )
        columns = [
            "id",
            "person",
            "eye",
            "visit",
            *(f"vf.{i}" for i in range(1, 53)),
            *(f"td.{i}" for i in range(1, 53)),
            *(f"oct.{s}" for s in readers.LEI_SECTORS),
        ]
        frames[variant] = pd.DataFrame(rows, columns=columns)
    return person, frames


def pin(root: Path) -> Project:
    """Point the fixture's configuration at whatever its raw files now contain."""
    path = root / "config" / "datasets.yaml"
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    for name, dataset in config["datasets"].items():
        for spec in dataset["files"]:
            data = (root / "data" / "raw" / name / spec["path"]).read_bytes()
            spec["bytes"], spec["sha256"] = len(data), hashlib.sha256(data).hexdigest()
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    return Project.load(root)


def make_project(root: Path, uwhvf=None, grape=None, freeze=True) -> Project:
    shutil.copytree(REPO / "config", root / "config")
    raw = root / "data" / "raw"
    config = yaml.safe_load((root / "config" / "datasets.yaml").read_text(encoding="utf-8"))
    for name, dataset in config["datasets"].items():
        for spec in dataset["files"]:
            target = raw / name / spec["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("SYNTHETIC TEST FIXTURE\n", encoding="utf-8")
    grid = pd.DataFrame({"LocID": range(1, 55), "Cluster": [0 if i in BLIND else 1 for i in range(1, 55)]})
    grid.to_csv(raw / "uwhvf/CSV/Coord_242.csv", index=False)
    (uwhvf_frame() if uwhvf is None else uwhvf).to_csv(raw / "uwhvf/CSV/VF_Data.csv", index=False)
    with pd.ExcelWriter(raw / "grape/VF and clinical information.xlsx") as book:
        for sheet, frame in (grape or grape_sheets()).items():
            frame.to_excel(book, sheet_name=sheet, header=False, index=False)
    person, frames = lei_frames()
    person.to_csv(raw / "lei_sfd/LEI_SFD1/person.csv", index=False)
    for variant, frame in frames.items():
        frame.to_csv(raw / f"lei_sfd/LEI_SFD1/{variant}.csv", index=False)
    project = pin(root)
    if freeze:
        project = freeze_expectations(project)
    return project


def freeze_expectations(project: Project) -> Project:
    """Record the fixture's own counts and split hash, as Phase 1 did for the real data."""
    from ophthastat.pipeline import counts

    study = project.study
    tables = {
        "uwhvf": readers.read_uwhvf(project),
        "grape": readers.read_grape(project),
        "lei_sfd": readers.read_lei(project),
    }
    study["expected_counts"] = {k: counts(t.visits) for k, t in tables.items()}
    people = linkage.link_people(tables["uwhvf"].points, study["linkage"]["minimum_nonzero_locations"])
    rule = study["split"]
    assignment = split.assign(
        tables["uwhvf"].visits.patient_id, rule["seed"], rule["protected_fraction"], people
    )
    rule["membership_sha256"] = split.membership_hash(assignment)
    (project.root / "config" / "study.yaml").write_text(yaml.safe_dump(study), encoding="utf-8")
    return Project.load(project.root)


@pytest.fixture(scope="session")
def built(tmp_path_factory) -> Project:
    """A complete run on synthetic files. Tests must not modify it."""
    from ophthastat import pipeline
    from ophthastat.explore import explore

    project = make_project(tmp_path_factory.mktemp("built"))
    pipeline.run(project)
    explore(project)
    return project


@pytest.fixture
def fresh(tmp_path) -> Project:
    return make_project(tmp_path / "project")


@pytest.fixture(scope="session")
def real() -> Project:
    project = Project.load(REPO)
    if not (project.private / "uwhvf_split.parquet").is_file():
        pytest.skip("real data not built here; run `ophthastat all` first")
    return project
