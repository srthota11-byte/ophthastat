import json

import pandas as pd
import pytest

from ophthastat import access, linkage, pipeline, readers, split
from ophthastat.access import load
from ophthastat.config import Project
from ophthastat.split import SplitError

IDS = [f"uwhvf:{i}" for i in range(1, 201)]


def test_split_is_deterministic_and_ignores_order():
    a = split.assign(IDS, 7, 0.3)
    b = split.assign(list(reversed(IDS)) + IDS[:5], 7, 0.3)
    assert a.equals(b) and (a.partition == "protected").sum() == 60
    assert split.membership_hash(a) == split.membership_hash(a.sample(frac=1, random_state=0))
    # A fixed value, so a platform that disagrees is noticed.
    assert split.membership_hash(a) == "85083ba882a00be243a97639d9e91e7f461f1e054fbc15739da5863e145ed8a8"


def test_split_depends_on_seed():
    assert not split.assign(IDS, 7, 0.3).equals(split.assign(IDS, 8, 0.3))


def test_split_cannot_see_outcomes(built, tmp_path):
    """Changing every measured value leaves the assignment alone (identical exams aside)."""
    visits = readers.read_uwhvf(built).visits
    people = {"uwhvf:4": "uwhvf:4", "uwhvf:5": "uwhvf:4"}
    before = split.frozen_assignment(built, visits.patient_id, people)
    changed = visits.assign(mtd_db=0.0, ms_db=0.0, psd_db=0.0)
    assert before.equals(split.frozen_assignment(built, changed.patient_id, people))


def test_changed_seed_or_patient_list_fails(built):
    visits = readers.read_uwhvf(built).visits
    people = linkage.link_people(readers.read_uwhvf(built).points, 20)
    with pytest.raises(SplitError, match="hash"):
        split.frozen_assignment(built, visits.patient_id[visits.patient_id != "uwhvf:9"], people)
    study = json.loads(json.dumps(built.study))
    study["split"]["seed"] += 1
    with pytest.raises(SplitError, match="hash"):
        split.frozen_assignment(
            Project(built.root, study, built.datasets, built.access), visits.patient_id, people
        )


def test_linked_record_numbers_share_a_side(built):
    links = pd.read_parquet(built.private / "uwhvf_links.parquet")
    assert dict(zip(links.patient_id, links.person_id, strict=True)) == {
        "uwhvf:4": "uwhvf:4",
        "uwhvf:5": "uwhvf:4",
    }
    sides = pd.read_parquet(built.private / "uwhvf_split.parquet").set_index("patient_id").partition
    assert sides["uwhvf:4"] == sides["uwhvf:5"]
    for seed in range(30):  # not a coincidence of one seed
        s = split.assign(IDS, seed, 0.3, {"uwhvf:4": "uwhvf:4", "uwhvf:5": "uwhvf:4"}).set_index("patient_id")
        assert s.partition["uwhvf:4"] == s.partition["uwhvf:5"]


def test_near_dark_fields_do_not_link_people():
    points = pd.DataFrame(
        [
            {
                "eye_id": f"uwhvf:{p}:R",
                "variant": "measured",
                "visit": 1,
                "location": k,
                "sensitivity_db": float(k == 1),
                "total_deviation_db": 0.0,
                "status": "observed",
            }
            for p in (1, 2)
            for k in range(1, 53)
        ]
    )
    assert linkage.link_people(points, 20) == {}


def test_chains_of_record_numbers_become_one_person():
    rows = []
    for patient, exams in {3: ["a"], 7: ["a", "b"], 12: ["b"]}.items():
        for visit, exam in enumerate(exams, start=1):
            rows += [
                {
                    "eye_id": f"uwhvf:{patient}:R",
                    "variant": "measured",
                    "visit": visit,
                    "location": k,
                    "sensitivity_db": 20.0 + (k % (3 if exam == "a" else 5)),
                    "total_deviation_db": 0.0,
                    "status": "observed",
                }
                for k in range(1, 53)
            ]
    assert set(linkage.link_people(pd.DataFrame(rows), 20).values()) == {"uwhvf:3"}


def test_partitions_do_not_overlap_in_any_table(built):
    dev_dir, held_dir = built.processed / "uwhvf" / "development", built.protected / "uwhvf"
    assert {p.stem for p in dev_dir.glob("*.parquet")} == {p.stem for p in held_dir.glob("*.parquet")}
    sides = pd.read_parquet(built.private / "uwhvf_split.parquet").set_index("patient_id").partition
    for table in access.UWHVF_TABLES:
        for folder, side in ((dev_dir, "development"), (held_dir, "protected")):
            eyes = pd.read_parquet(folder / f"{table}.parquet").eye_id
            assert set(eyes.str.rsplit(":", n=1).str[0].map(sides)) == {side}, table


def test_loader_returns_development_and_has_no_other_option(built):
    assert load(built, "uwhvf", "visits").patient_id.nunique() > 0
    with pytest.raises(TypeError):
        load(built, "uwhvf", "visits", partition="protected")
    with pytest.raises(KeyError):
        load(built, "uwhvf", "../../protected/uwhvf/visits")
    with pytest.raises(KeyError):
        load(built, "grape", "followup_derived_labels")


def test_injected_protected_row_is_caught(fresh):
    pipeline.run(fresh)
    path = fresh.processed / "uwhvf" / "development" / "rate_exams.parquet"
    leak = pd.read_parquet(fresh.protected / "uwhvf" / "rate_exams.parquet").head(1)
    pd.concat([pd.read_parquet(path), leak]).to_parquet(path, index=False)
    with pytest.raises(SplitError, match="protected patients"):
        load(fresh, "uwhvf", "rate_exams")


def test_patient_without_assignment_is_caught(built):
    with pytest.raises(SplitError, match="without an assignment"):
        access.assert_development(built, pd.DataFrame({"eye_id": ["uwhvf:9999:R"]}))
