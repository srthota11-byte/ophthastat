import hashlib
import json
import re
import subprocess

import pandas as pd
import pytest

from conftest import REPO, make_project, uwhvf_frame
from ophthastat import access, explore, pipeline
from ophthastat.cli import main
from ophthastat.config import Project


def digests(folder):
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


def test_end_to_end_run_is_reproducible(built, tmp_path):
    again = make_project(tmp_path / "again")
    assert main(["--root", str(again.root), "build"]) == 0
    assert main(["--root", str(again.root), "explore"]) == 0
    assert digests(built.results) == digests(again.results)


def test_results_have_the_same_line_endings_on_every_system(built):
    for path in built.results.rglob("*"):
        if path.suffix in {".csv", ".json"}:
            assert b"\r" not in path.read_bytes(), path.name


def test_wrong_counts_stop_the_run_before_anything_is_written(fresh):
    fresh.study["expected_counts"]["uwhvf"]["exams"] += 1
    with pytest.raises(pipeline.CountMismatchError):
        pipeline.run(fresh)
    assert not fresh.interim.exists() and not fresh.processed.exists() and not fresh.protected.exists()


def test_command_line_reports_failure(fresh, capsys):
    raw = fresh.raw / "uwhvf" / "CSV" / "VF_Data.csv"
    raw.write_bytes(raw.read_bytes() + b"\n")
    assert main(["--root", str(fresh.root), "build"]) == 1
    assert "Stopped" in capsys.readouterr().err


def test_results_hold_no_patient_or_eye_identifiers(built):
    for path in built.results.rglob("*"):
        if path.suffix in {".csv", ".json"}:
            text = path.read_text(encoding="utf-8")
            assert not re.search(r"(uwhvf|grape|lei_sfd):\d", text), path.name


def test_exploration_ignores_protected_patients(tmp_path):
    """Changing protected measurements must not change a single exploration output."""
    project = make_project(tmp_path / "a")
    pipeline.run(project)
    explore.explore(project)
    before = digests(project.results / "development") | digests(project.results / "figures")
    for path in (project.protected / "uwhvf").glob("*.parquet"):
        path.unlink()
    explore.explore(project)
    assert before == digests(project.results / "development") | digests(project.results / "figures")


def test_exploration_code_has_no_route_to_protected_data():
    source = (REPO / "python/ophthastat/explore.py").read_text(encoding="utf-8")
    assert "open_protected" not in source and "read_parquet" not in source and "readers" not in source
    assert "forecast_targets" not in source and "risk_outcomes" not in source


def test_small_groups_are_suppressed():
    assert [explore.suppress(n) for n in (0, 1, 9, 10)] == [0, "<10", "<10", 10]


def test_synthetic_rows_are_labelled_in_results(built):
    table = pd.read_csv(built.results / "development" / "distributions.csv")
    assert table[table.source.str.contains("LEI")].source.str.startswith("SYNTHETIC").all()
    quality = pd.read_csv(built.results / "data_quality.csv")
    assert quality[quality.dataset == "lei_sfd"].check.str.startswith("SYNTHETIC").all()


def test_quality_report_finds_the_planted_anomalies(built):
    q = pd.read_csv(built.results / "data_quality.csv").set_index("check")
    assert q.patients["Patient first recorded before age 18"] == 1
    assert q.records["Exam MTD above +5 dB"] == 1
    assert q.patients["Sex not recorded"] == 1
    assert q.patients["Record number linked to another"] == 2


def test_linked_people_are_found_without_the_partition(tmp_path):
    frame = uwhvf_frame()
    project = make_project(tmp_path / "p", uwhvf=frame[frame.PatID != 5])
    pipeline.run(project)
    assert pd.read_parquet(project.private / "uwhvf_links.parquet").empty


# Checks on this repository and on the real data.


def tracked():
    done = subprocess.run(["git", "-C", str(REPO), "ls-files"], capture_output=True, text=True)
    if done.returncode or not done.stdout:
        pytest.skip("not a Git checkout")
    return done.stdout.splitlines()


def test_no_data_files_are_tracked_by_git():
    files = tracked()
    assert not [f for f in files if f.startswith(("data/", "artifacts/"))]
    assert not [f for f in files if f.endswith((".parquet", ".xlsx", ".feather", ".rds", ".zip"))]
    assert not [f for f in files if "split" in f and f.endswith(".csv")]


def test_no_patient_identifiers_in_published_results():
    for path in (REPO / "results").rglob("*"):
        if path.suffix in {".csv", ".json"}:
            assert not re.search(r"(uwhvf|grape|lei_sfd):\d", path.read_text(encoding="utf-8")), path.name


def test_protected_data_are_closed_in_this_repository():
    project = Project.load(REPO)
    assert project.access["authorised"] is False
    if project.access_log.exists():
        events = [json.loads(line) for line in project.access_log.read_text(encoding="utf-8").splitlines()]
        assert not [e for e in events if e["decision"] == "granted"]


@pytest.mark.real_data
def test_audited_counts_are_reproduced(real):
    audit = json.loads((REPO / "audit/results/dataset_audit.json").read_text(encoding="utf-8"))
    counts = pd.read_csv(real.results / "counts.csv").set_index("dataset")
    assert counts.loc["uwhvf"].tolist() == [audit["uwhvf"][k] for k in ("patients", "eyes", "fields")]
    assert counts.loc["grape", "patients"] == audit["grape"]["patients"] == 144
    assert counts.loc["grape", ["eyes", "exams"]].tolist() == [263, 1115]
    flow = pd.read_csv(real.results / "cohort_flow.csv")
    baseline = pd.read_csv(real.results / "development" / "grape_structure.csv").set_index("group")
    assert baseline.eyes["Baseline RNFL recorded"] == 244
    assert flow[(flow.cohort == "rate") & (flow.step == 0)].exams.item() == 28943


@pytest.mark.real_data
def test_real_partitions_are_disjoint_in_every_table(real):
    sides = pd.read_parquet(real.private / "uwhvf_split.parquet").set_index("patient_id").partition
    links = pd.read_parquet(real.private / "uwhvf_links.parquet")
    assert (links.patient_id.map(sides) == links.person_id.map(sides)).all()
    for table in access.UWHVF_TABLES:
        for folder, side in (
            (real.processed / "uwhvf" / "development", "development"),
            (real.protected / "uwhvf", "protected"),
        ):
            eyes = pd.read_parquet(folder / f"{table}.parquet", columns=["eye_id"]).eye_id
            assert set(eyes.str.rsplit(":", n=1).str[0].map(sides)) == {side}, table


@pytest.mark.real_data
def test_no_identical_exam_crosses_the_real_partition(real):
    """Identity check only: exams are hashed and compared, never summarised."""

    def fingerprints(folder):
        points = pd.read_parquet(
            folder / "points.parquet", columns=["eye_id", "visit", "location", "sensitivity_db"]
        )
        wide = points.dropna().pivot(index=["eye_id", "visit"], columns="location", values="sensitivity_db")
        wide = wide[(wide > 0).sum(axis=1) >= real.study["linkage"]["minimum_nonzero_locations"]]
        return set(pd.util.hash_pandas_object(wide, index=False))

    assert not fingerprints(real.processed / "uwhvf" / "development") & fingerprints(real.protected / "uwhvf")


def test_plan_quotes_the_published_cohort_counts():
    plan = (REPO / "docs/STATISTICAL_ANALYSIS_PLAN.md").read_text(encoding="utf-8")
    sizes = pd.read_csv(REPO / "results/partition_counts.csv")
    for cohort in ("rate", "forecast", "risk"):
        for side in ("development", "protected"):
            row = sizes[(sizes.cohort == cohort) & (sizes.partition == side)].iloc[0]
            assert f"| {row.patients:,} / {row.eyes:,} |" in plan, (cohort, side)


def test_plan_configuration_and_gate_name_the_same_version():
    project = Project.load(REPO)
    assert "**Version 1.0" in (REPO / "docs/STATISTICAL_ANALYSIS_PLAN.md").read_text(encoding="utf-8")
    assert project.study["sap_version"] == "1.0"
    assert project.access["required_plan_tag"] == "sap-v1.0"
