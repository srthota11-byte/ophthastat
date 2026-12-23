import itertools

import pandas as pd
import pytest

from ophthastat import cohorts, readers


def exams(eyes: dict) -> pd.DataFrame:
    """{eye: [(years, mtd), ...]} to a visit table. Ages start at 60 unless the eye name says otherwise."""
    rows = []
    for eye, fields in eyes.items():
        patient, side = eye.split(":")
        for visit, (years, mtd) in enumerate(fields, start=1):
            rows.append(
                {
                    "patient_id": f"uwhvf:{patient}",
                    "eye_id": f"uwhvf:{patient}:{side}",
                    "visit": visit,
                    "years": float(years),
                    "age_years": 60.0 + years,
                    "mtd_db": float(mtd),
                    "psd_db": 3.0,
                }
            )
    return pd.DataFrame(rows)


def steady(*years, mtd=-5):
    return [(y, mtd) for y in years]


@pytest.fixture(scope="module")
def study(built):
    return built.study


def kept(flow):
    return set(flow.current.eye_id)


def test_rate_boundaries_are_inclusive(study):
    flow, _ = cohorts.rate_cohort(
        exams(
            {
                "1:R": steady(0, 0.5, 1.0),
                "2:R": steady(0, 0.5, 0.999),
                "3:R": steady(0, 3),
                "4:R": steady(0, 1, 2, mtd=-2.0),
                "5:R": steady(0, 1, 2, mtd=-1.99),
            }
        ),
        study,
    )
    assert kept(flow) == {"uwhvf:1:R", "uwhvf:4:R"}


def test_baseline_rule_uses_the_mean_of_the_first_two_fields(study):
    flow, _ = cohorts.rate_cohort(
        exams({"1:R": [(0, -1), (1, -3), (2, 0)], "2:R": [(0, -1), (1, -1), (2, -20)]}), study
    )
    assert kept(flow) == {"uwhvf:1:R"}


def test_implausible_exam_is_removed_alone_and_time_restarts(study):
    flow, out = cohorts.rate_cohort(
        exams({"1:R": [(0, 9), (1, -5), (2, -5), (3, -5)], "2:R": steady(0, 1, 2, mtd=5)}), study
    )
    assert out["rate_exams"].t.tolist() == [0, 1, 2]
    assert out["rate_exams"].visit.tolist() == [2, 3, 4]
    log = flow.exclusions()
    assert log[log.rule.str.contains("dB \\(exam removed")].visit.tolist() == [1]


def test_child_is_excluded_with_both_eyes(study):
    visits = exams({"1:R": steady(0, 1, 2), "1:L": steady(0, 1, 2), "2:R": steady(0, 1, 2)})
    visits.loc[(visits.eye_id == "uwhvf:1:R") & (visits.visit == 1), "age_years"] = 17.9
    assert kept(cohorts.rate_cohort(visits, study)[0]) == {"uwhvf:2:R"}


def test_same_day_repeat_keeps_the_lower_number_but_next_day_stays(study):
    day = 1 / 365.25
    flow, out = cohorts.rate_cohort(exams({"1:R": steady(0, 0, 1, 1 + day, 2)}), study)
    assert out["rate_exams"].visit.tolist() == [1, 3, 4, 5]


def test_forecast_landmark_is_the_earliest_that_qualifies(study):
    _, out = cohorts.forecast_cohort(exams({"1:R": steady(0, 0.2, 0.4, 1.1, 1.9, 2.05, 3.0, 6)}), study)
    landmark = out["forecast_landmarks"].iloc[0]
    assert (landmark.history_fields, landmark.landmark_t) == (4, 1.1)
    assert out["forecast_history"].t.tolist() == [0, 0.2, 0.4, 1.1]
    assert out["forecast_targets"].t.tolist() == [3.0]  # 1.9 and 2.05 are too soon


@pytest.mark.parametrize("gap, eligible", [(0.99, False), (1.0, True), (3.0, True), (3.01, False)])
def test_forecast_window_is_inclusive(study, gap, eligible):
    flow, _ = cohorts.forecast_cohort(exams({"1:R": steady(0, 1, 2, 2 + gap)}), study)
    assert (len(kept(flow)) == 1) == eligible


def test_a_later_landmark_is_not_tried(study):
    """If the first landmark has no target in the window, the eye leaves; it is not given another chance."""
    flow, _ = cohorts.forecast_cohort(exams({"1:R": steady(0, 1, 2, 6, 7, 8)}), study)
    assert not kept(flow)


def test_risk_predictors_come_before_every_outcome(study):
    _, out = cohorts.risk_cohort(
        exams({"1:R": steady(0, 1, 2, 3, 3.5, 4), "2:R": steady(0, 1, 2, 2.5, 3, 3.9)}), study
    )
    assert set(out["risk_predictors"].eye_id) == {"uwhvf:1:R"}
    limit = out["risk_predictors"].landmark_t.max()
    assert (out["risk_predictors"].measured_at_t <= limit).all()
    assert (out["risk_outcomes"].t > limit).all()


@pytest.mark.parametrize("build", cohorts.UWHVF_COHORTS.values())
def test_cohorts_do_not_depend_on_row_order(built, build):
    visits = readers.read_uwhvf(built).visits
    a, b = build(visits, built.study)[1], build(visits.sample(frac=1, random_state=3), built.study)[1]
    for name in a:
        pd.testing.assert_frame_equal(a[name].reset_index(drop=True), b[name].reset_index(drop=True))


def test_flow_and_exclusion_log_account_for_every_exam(built):
    flow = pd.read_csv(built.results / "cohort_flow.csv")
    log = pd.read_parquet(built.private / "exclusion_log.parquet")
    for cohort, steps in flow.groupby("cohort"):
        for unit in ("patients", "eyes", "exams"):
            for before, after in itertools.pairwise(steps.to_dict("records")):
                assert before[unit] - after[f"{unit}_removed"] == after[unit]
        mine = log[log.cohort == cohort]
        assert len(mine) == steps.exams_removed.sum()
        assert not mine.duplicated(["eye_id", "visit"]).any()
        assert mine.rule.value_counts().to_dict() == {
            r.rule: r.exams_removed for r in steps.itertuples() if r.exams_removed
        }


def test_one_record_number_per_linked_person(built):
    flow = pd.read_csv(built.results / "cohort_flow.csv")
    step = flow[(flow.cohort == "rate") & flow.rule.str.startswith("One record number")]
    assert step.patients_removed.tolist() == [1]


def test_partition_counts_add_up(built):
    sizes = pd.read_csv(built.results / "partition_counts.csv")
    flow = pd.read_csv(built.results / "cohort_flow.csv").groupby("cohort").last()
    for cohort in cohorts.UWHVF_COHORTS:
        assert sizes[sizes.cohort == cohort].exams.sum() == flow.exams[cohort]


def test_grape_cohort_follows_category_and_rnfl(built):
    flow = pd.read_csv(built.results / "cohort_flow.csv")
    assert flow[flow.cohort == "grape_association"].eyes.tolist() == [24, 22, 20, 18]
