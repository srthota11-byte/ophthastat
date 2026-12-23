"""Raw files to validated tables, partitions, cohorts and aggregate results."""

import json

import pandas as pd

from . import cohorts, quality, readers, schema
from .access import DEVELOPMENT, PROTECTED, UWHVF_TABLES
from .config import Project
from .linkage import duplicate_records, link_people
from .split import frozen_assignment, partition_of


class CountMismatchError(RuntimeError):
    """Observed counts differ from the audited ones."""


def counts(visits: pd.DataFrame) -> dict:
    return {
        "patients": int(visits.patient_id.nunique()),
        "eyes": int(visits.eye_id.nunique()),
        "exams": len(visits),
    }


def write_table(frame: pd.DataFrame, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.reset_index(drop=True).to_parquet(path, index=False)


def write_csv(frame: pd.DataFrame, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, lineterminator="\n", float_format="%.6g")


def ingest(project: Project) -> tuple[dict, dict]:
    """Validate all three datasets first, then write. A failure leaves no partial output."""
    tables = {
        "uwhvf": readers.read_uwhvf(project),
        "grape": readers.read_grape(project),
        "lei_sfd": readers.read_lei(project),
    }
    observed = {name: counts(t.visits) for name, t in tables.items()}
    if observed != project.study["expected_counts"]:
        raise CountMismatchError(f"observed {observed}, expected {project.study['expected_counts']}")
    uwhvf = tables["uwhvf"]
    people = link_people(uwhvf.points, project.study["linkage"]["minimum_nonzero_locations"])
    duplicates = duplicate_records(uwhvf.visits, people)
    assignment = frozen_assignment(project, uwhvf.visits.patient_id, people)
    write_table(assignment, project.private / "uwhvf_split.parquet")
    for name in ("grape", "lei_sfd"):
        t = tables[name]
        for label in ("visits", "points", "baseline", "structure"):
            if (frame := getattr(t, label)) is not None:
                write_table(frame, project.interim / name / f"{label}.parquet")
    write_table(
        tables["grape"].extra["followup_derived_labels"],
        project.private / "grape_followup_derived_labels.parquet",
    )
    links = pd.DataFrame(sorted(people.items()), columns=["patient_id", "person_id"]).astype("str")
    write_table(links, project.private / "uwhvf_links.parquet")
    _write_partitions(project, {"visits": uwhvf.visits, "points": uwhvf.points}, assignment)
    write_csv(
        quality.report(uwhvf, tables["grape"], tables["lei_sfd"], project.study, people, duplicates),
        project.results / "data_quality.csv",
    )
    write_csv(_availability(tables), project.results / "variable_availability.csv")
    write_csv(
        pd.DataFrame([{"dataset": k, **v} for k, v in observed.items()]), project.results / "counts.csv"
    )
    return tables, people


def _write_partitions(project, tables: dict, assignment) -> None:
    folders = {DEVELOPMENT: project.processed / "uwhvf" / DEVELOPMENT, PROTECTED: project.protected / "uwhvf"}
    for name, frame in tables.items():
        if name not in UWHVF_TABLES:
            raise KeyError(f"{name} is not a declared table")
        part = partition_of(assignment, frame.eye_id.str.rsplit(":", n=1).str[0])
        for label, folder in folders.items():
            write_table(frame[part == label], folder / f"{name}.parquet")


def _availability(tables) -> pd.DataFrame:
    rows = []
    variables = [
        "age_years",
        "sex",
        "mtd_db",
        "md_db",
        "ms_db",
        "psd_db",
        "iop_mmhg",
        "cct_um",
        "rnfl_mean_um",
    ]
    for name, t in tables.items():
        for variable in variables:
            frame = t.visits if variable in t.visits else t.baseline
            if frame is None:
                rows.append(
                    {
                        "dataset": name,
                        "variable": variable,
                        "unit": "",
                        "observed": 0,
                        "missing": 0,
                        "status": "not_collected",
                    }
                )
                continue
            status = schema.value_status(frame, name, variable)
            collected = (status != "not_collected").any()
            unit = "" if not collected else "exam" if variable in t.visits else "eye (baseline only)"
            rows.append(
                {
                    "dataset": name,
                    "variable": variable,
                    "unit": unit,
                    "observed": int((status == "observed").sum()),
                    "missing": int((status == "missing").sum()),
                    "status": "collected" if collected else "not_collected",
                }
            )
    return pd.DataFrame(rows)


def build_cohorts(project: Project, tables: dict, people: dict) -> None:
    """Build every cohort for both partitions and publish counts only."""
    visits = tables["uwhvf"].visits
    assignment = frozen_assignment(project, visits.patient_id, people)
    duplicates = duplicate_records(visits, people)
    protected = set(assignment.loc[assignment.partition == PROTECTED, "patient_id"])
    flows, sizes, exclusions, members = [], [], [], {}
    for name, build in cohorts.UWHVF_COHORTS.items():
        flow, outputs = build(visits, project.study, duplicates)
        _write_partitions(project, outputs, assignment)
        flows.append(flow.table())
        exclusions.append(flow.exclusions())
        members[name] = set(flow.current.eye_id)
        for label, inside in ((DEVELOPMENT, False), (PROTECTED, True)):
            part = flow.current[flow.current.patient_id.isin(protected) == inside]
            sizes.append({"cohort": name, "partition": label, **counts(part)})
    for label, inside in ((DEVELOPMENT, False), (PROTECTED, True)):
        sizes.append(
            {
                "cohort": "all exams",
                "partition": label,
                **counts(visits[visits.patient_id.isin(protected) == inside]),
            }
        )
    grape = tables["grape"]
    flow, eyes = cohorts.grape_cohort(grape.visits, grape.baseline, project.study)
    write_table(eyes, project.interim / "grape" / "association_eyes.parquet")
    flows.append(flow.table())
    exclusions.append(flow.exclusions())
    write_table(pd.concat(exclusions, ignore_index=True), project.private / "exclusion_log.parquet")
    write_csv(pd.concat(flows, ignore_index=True), project.results / "cohort_flow.csv")
    write_csv(pd.DataFrame(sizes), project.results / "partition_counts.csv")
    names = list(members)
    overlap = [{"cohort": a, **{b: len(members[a] & members[b]) for b in names}} for a in names]
    write_csv(pd.DataFrame(overlap), project.results / "cohort_overlap_eyes.csv")


def write_split_record(project: Project) -> None:
    rule = project.study["split"]
    record = {
        **rule,
        "unit": "person",
        "dataset": "uwhvf",
        "input": "record numbers, and links between record numbers that share an exam",
    }
    (project.results / "split.json").write_text(
        json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n"
    )


def run(project: Project) -> None:
    tables, people = ingest(project)
    build_cohorts(project, tables, people)
    write_split_record(project)
