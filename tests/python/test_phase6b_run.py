"""Phase 6B from the command line, with very few trials."""

import json
import shutil

import pandas as pd
import pytest

from conftest import REPO, fingerprint
from ophthastat.cli import main
from ophthastat.phase6b_figures import FIGURES

TABLES = (
    "signal_accuracy",
    "validation",
    "type_i_error",
    "baseline_reuse",
    "estimation",
    "agreement_with_phase6a",
    "power",
    "sample_size",
    "sample_size_checks",
    "efficiency",
    "schedules",
    "endpoint_exact",
    "endpoint_multiplicity",
    "uncertainty",
    "uncertainty_sources",
    "burden_map",
    "uwhvf_sizes",
    "rechecks",
    "flagged_direction",
    "size_rechecks",
    "two_field_screening",
    "two_field_map",
    "two_field_uncertainty",
    "scenarios",
)
QUICK = ("phase6b", "--scale", "0.005", "--workers")


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    root = tmp_path_factory.mktemp("phase6b")
    for folder in ("config", "results"):
        shutil.copytree(REPO / folder, root / folder)
    before = fingerprint(root / "results")
    assert main(["--root", str(root), *QUICK, "4"]) == 0
    assert fingerprint(root / "results") == before, "a quick run changed the production results"
    return root / "scratch" / "smoke" / "results" / "phase6b"


def test_every_table_is_written_and_labelled(finished):
    assert {p.stem for p in finished.glob("*.csv")} == set(TABLES)
    for name in set(TABLES) - {"signal_accuracy"}:
        d = pd.read_csv(finished / f"{name}.csv")
        assert (d.label == "Simulated: hypothetical treatment effect.").all(), name


def test_every_design_is_accounted_for(finished):
    designs = set(pd.read_csv(finished / "scenarios.csv").design)
    d = pd.read_csv(finished / "estimation.csv")
    assert set(d.design) == designs and len(designs) == 176
    assert (d.replicates == 50).all() and d.failed.notna().all()
    size = pd.read_csv(finished / "sample_size.csv")
    assert size.design.nunique() == 150  # also those whose size was not bracketed


def test_screened_randomised_tests_and_duration_stand_together(finished):
    d = pd.read_csv(finished / "sample_size.csv")
    d = d[d.per_arm.notna()]
    together = [
        "patients_screened",
        "patients_randomised",
        "pre_randomisation_exams",
        "trial_exams_completed",
        "total_exams_completed",
        "screening_months",
        "trial_months",
    ]
    assert len(d) and d[together].notna().all().all()
    assert (d.patients_screened >= d.patients_randomised).all()


def test_the_manifest_says_it_was_only_a_trial_run(finished):
    m = json.loads((finished / "manifest.json").read_text(encoding="utf-8"))
    assert m["status"].startswith("trial run") and m["patient_level_data_read"] == "none"
    assert len(list((finished / "figures").glob("*.png"))) == len(FIGURES)


def test_workers_do_not_change_results(finished, tmp_path):
    shutil.copytree(REPO / "config", tmp_path / "config")
    assert main(["--root", str(tmp_path), *QUICK, "1", "--stages", "reuse", "multiplicity"]) == 0
    for name in ("baseline_reuse", "endpoint_multiplicity"):
        again = tmp_path / "scratch" / "smoke" / "results" / "phase6b" / f"{name}.csv"
        assert again.read_bytes() == (finished / f"{name}.csv").read_bytes()


def test_a_second_screening_field_adds_one_exam_of_each_screened_eye(finished):
    """Phase 5's score averages two fields. Only the count of examinations may change."""
    d = pd.read_csv(finished / "two_field_screening.csv")
    assert len(d) and d.design.str.startswith("risk_").all()
    added = d.total_two_fields - d.total_one_field
    assert (added == 2 * d.patients_screened).all()
    assert (d.before_two_fields == 4 * d.patients_screened).all()
    assert (
        d.ratio_two_fields / d.ratio_one_field - d.total_two_fields / d.total_one_field
    ).abs().max() < 1e-4
