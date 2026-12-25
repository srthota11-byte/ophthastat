"""Phase 6B: selection, separate baselines, dropout, two endpoints and burden. No real data."""

import copy
import json

import numpy as np
import pandas as pd
import pytest

from conftest import REPO
from ophthastat import enrichment_data as data
from ophthastat import enrichment_endpoints as endpoints
from ophthastat import enrichment_planning as planning
from ophthastat import enrichment_theory as theory
from ophthastat import enrichment_validation as validation
from ophthastat import phase6b
from ophthastat import trial_analysis as analysis
from ophthastat import trial_data as base


@pytest.fixture(scope="module")
def settings():
    s = data.load_settings(REPO)
    s["run"]["people"] = 200000
    return s


def spec_of(settings, null=False, **changes):
    return data.resolve(settings, data.DEFAULTS | changes, null)


def streams(label, count, per_arm=100):
    return [base.stream(99, "validation", label, per_arm, r) for r in range(count)]


# Settings and provenance


def test_the_weak_score_is_the_exported_development_accuracy(settings):
    export = json.loads((REPO / "results" / "phase5" / "enrichment_inputs.json").read_text(encoding="utf-8"))
    r2, auroc = export["accuracy"]["out_of_sample_r2"], export["accuracy"]["auroc_fast"]
    signals, outcome = settings["signals"], settings["phase5_outcome"]
    assert signals["weak"]["observed_r2"] == pytest.approx(r2["estimate"], abs=5e-6)
    assert signals["weak_low"]["observed_r2"] == pytest.approx(r2["low"], abs=5e-6)
    assert signals["weak_high"]["observed_r2"] == pytest.approx(r2["high"], abs=5e-6)
    assert outcome["observed_auroc"]["estimate"] == pytest.approx(auroc["estimate"], abs=1e-4)


def test_observed_accuracy_is_not_used_as_latent_accuracy(settings):
    d = validation.signal_accuracy(settings, 400000).set_index("signal")
    known = d[d.target_observed_r2.notna()]
    assert (known.observed_r2_error.abs() < 0.002).all()
    assert (known.simulated_latent_r2 > 1.8 * known.simulated_observed_r2).all()
    assert (d.latent_r2_error.abs() < 0.005).all()
    assert d.auroc_inside_phase5_interval["weak"]
    assert d.latent_r2_exponential_slopes.to_numpy() == pytest.approx(d.target_latent_r2.to_numpy(), abs=1e-6)


def test_the_scenario_matrix_is_complete_and_unique(settings):
    designs = data.designs(settings)
    names = [d["design"] for d in designs]
    assert len(names) == len(set(names)) == 176
    assert {d["strategy"] for d in designs} == set(settings["strategies"])
    assert {d["signal"] for d in designs if d["signal"]} == set(settings["signals"])
    assert {d["effect"] for d in designs} == set(settings["effects"])
    assert {d["missing"] for d in designs} == set(settings["missing"])
    for d in designs:
        data.resolve(settings, d)


# Selection


def test_simulated_selection_matches_the_normal_theory(settings):
    assert validation.selection_formulas(settings).within_3_mcse.all()


def test_selection_without_information_finds_nobody_faster(settings):
    d = validation.negative_controls(settings)
    assert d.within_3_mcse.mean() > 0.9 and (abs(d.found - d.setting) < 4.5 * d.mcse).all()


def test_better_scores_enrol_faster_patients(settings):
    rates = [data.enrolled(spec_of(settings, strategy="risk", signal=s, fraction=0.25))[0].mean()
             for s in ("none", "weak", "moderate", "strong", "oracle")]  # fmt: skip
    assert (np.diff(rates) < -0.05).all()


def test_the_number_screened_follows_the_share_enrolled(settings):
    spec = data.prepared(spec_of(settings, strategy="risk", signal="weak", fraction=0.25))
    t = data.simulate(spec, 100, streams("screened", 400))
    mean, sd = theory.screened_moments(200, 0.25)
    assert abs(t.screened.mean() - mean) < 4 * np.hypot(sd / 20, 0.005 * mean)
    assert t.screened.std() == pytest.approx(sd, rel=0.15)
    assert (t.screened >= 200).all()


def test_everyone_screened_is_randomised_without_enrichment(settings):
    t = data.simulate(data.prepared(spec_of(settings)), 50, streams("plain", 3))
    assert (t.screened == 100).all()


def test_the_score_never_sees_the_effect_or_the_trial(settings):
    """Changing the drug, the dropout or the schedule leaves the enrolled patients unchanged."""
    changes = ({}, {"effect": "slowing_50"}, {"missing": "latent_20"}, {"schedule": "clustered_9_24"})
    found = []
    for change in changes:
        spec = data.prepared(spec_of(settings, strategy="runin_12", fraction=0.25, **change))
        t = data.simulate(spec, 60, streams("same", 5))
        found.append((np.sort(t.slope), np.sort(t.screening[..., -1]), t.screened))
    for other in found[1:]:
        for a, b in zip(found[0], other, strict=True):
            np.testing.assert_array_equal(a, b)


# Separate baseline and regression to the mean


def test_screening_noise_favours_the_selected_and_baseline_noise_does_not(settings):
    spec = data.prepared(spec_of(settings, strategy="severity", fraction=0.10, population="noise_197"))
    t = data.simulate(spec, 200, streams("separate", 60))
    screening = t.screening[..., 0] - (t.level + t.slope * spec["screen"]["times"][0])
    baseline = t.y[..., 0] - t.level
    assert screening.mean() < -0.3  # chosen partly because the exam went badly
    assert abs(baseline.mean()) < 4 * 1.97 / np.sqrt(baseline.size)
    assert abs((screening * baseline).mean()) < 0.12


def test_reused_screening_values_distort_the_control_group(settings):
    s = copy.deepcopy(settings)
    s["reuse"]["per_arm"] = 200
    spec = data.prepared(spec_of(s, null=True, strategy="severity", fraction=0.10, population="noise_197"))
    rows = {r["analysis"]: r for r in phase6b.reuse_block(s, 0, spec, True, 0.0, 0, 60)}
    truth = data.enrolled(spec)[0].mean()
    right, wrong = (
        rows[k]["control_rate_sum"] / 60 for k in ("separate_baseline", "screening_exam_as_baseline")
    )
    assert abs(right - truth) < 0.05 < wrong - truth
    assert rows["single_arm_screening_to_baseline_change"]["rejected"] > 40
    assert rows["separate_baseline"]["rejected"] < 12


# Trials


def test_arms_are_balanced_and_effects_are_as_stated(settings):
    d = validation.effects(settings, 60)
    assert (abs(d.found - d.setting) < 4.5 * d.mcse + 1e-9).all()


def test_every_course_ends_at_the_same_change():
    t = np.linspace(0, 2, 9)
    for shape in ("linear", "accelerating", "decelerating"):
        used = data.progress(t, shape, 2.0)
        assert used[0] == 0 and used[-1] == pytest.approx(2) and (np.diff(used) > 0).all()
    assert data.progress(t, "episodic", 2.0, 0.9).tolist() == [0, 0, 0, 0, 2, 2, 2, 2, 2]


def test_a_late_effect_starts_late(settings):
    spec = spec_of(settings, effect="delayed_12", course="accelerating")
    t = np.array([0, 0.5, 1.0, 1.5, 2.0])
    assert data.treated_time(t, spec, 2.0).tolist() == pytest.approx([0, 0, 0, 0.625, 1.5])


def test_dropout_can_differ_between_arms(settings):
    spec = data.prepared(spec_of(settings, missing="random_10_30"))
    t = data.simulate(spec, 200, streams("arms", 60))
    gone = ~t.seen[..., -1]
    assert gone[:, :200].mean() == pytest.approx(0.10, abs=0.012)
    assert gone[:, 200:].mean() == pytest.approx(0.30, abs=0.018)
    assert t.seen[..., 0].all()


def test_an_enriched_trial_loses_more_when_fast_progressors_leave(settings):
    lost = []
    for change in ({}, {"strategy": "risk", "signal": "strong", "fraction": 0.25}):
        spec = data.prepared(spec_of(settings, missing="latent_20", **change))
        lost.append((~data.simulate(spec, 200, streams("fast", 40)).seen[:, :200, -1]).mean())
    assert lost[0] == pytest.approx(0.20, abs=0.02) and lost[1] > lost[0] + 0.05


def test_the_same_streams_give_the_same_trials(settings):
    spec = data.prepared(spec_of(settings, population="persistent", strategy="runin_12", fraction=0.25))
    a, b = (data.simulate(spec, 40, streams("again", 4)) for _ in range(2))
    np.testing.assert_array_equal(a.y, b.y)
    one = data.simulate(spec, 40, streams("again", 4)[2:3])
    np.testing.assert_array_equal(a.y[2], one.y[0])


# Analyses


def test_leaving_adjustment_changes_nothing_when_all_stay(settings):
    spec = data.prepared(spec_of(settings, missing="none"))
    t = data.simulate(spec, 60, streams("stay", 5))
    slope, usable = analysis.patient_slopes(analysis.sums(t.t, t.y, t.seen))
    plain, adjusted = analysis.welch(slope, usable), theory.leaving_adjusted(slope, usable, t.left)
    np.testing.assert_allclose(adjusted.estimate, plain.estimate)
    np.testing.assert_allclose(adjusted.se, plain.se, rtol=0.02)


def test_leaving_adjustment_recovers_a_linear_link():
    rng = np.random.default_rng(3)
    left = np.where(rng.random((400, 200)) < 0.4, rng.uniform(0.4, 1, (400, 200)), 1.0)
    slope = -1 + 0.8 * left + 0.2 * rng.standard_normal(left.shape)
    usable = rng.random(left.shape) < 0.2 + 0.8 * left  # slow leavers are seen more often
    slope[:, 100:] += 0.1
    fit = theory.leaving_adjusted(np.where(usable, slope, 0), usable, left)
    assert fit.estimate.mean() == pytest.approx(0.1, abs=0.01)
    low, high = fit.interval()
    assert 0.92 < ((low < 0.1) & (0.1 < high)).mean() < 0.98


# Two endpoints


def test_holm_and_hochberg_differ_only_when_both_are_moderate():
    a, b = np.array([0.04, 0.02, 0.01, 0.06]), np.array([0.045, 0.20, 0.04, 0.03])
    assert [x.tolist() for x in theory.holm(a, b)] == [
        [False, True, True, False],
        [False, False, True, False],
    ]
    assert [x.tolist() for x in analysis.hochberg(a, b)] == [
        [True, True, True, False],
        [True, False, True, False],
    ]


def test_exact_error_rates_match_independent_cases():
    e = theory.exact_claims(0.0, 0.0, 0.0)
    assert e["unadjusted_any"] == pytest.approx(1 - 0.95**2, abs=1e-5)
    assert e["holm_any"] == pytest.approx(1 - 0.975**2, abs=1e-5)
    assert e["hochberg_any"] == pytest.approx(0.05, abs=1e-5)  # Simes is exact here
    far = theory.exact_claims(12.0, 0.0, 0.3)
    assert far["hochberg_2"] == pytest.approx(0.05, abs=1e-4) == far["holm_2"]


def test_what_counts_as_a_false_claim():
    p = np.array([0.001]), np.array([0.40]), np.array([0.001])
    claims, only_md = endpoints.claims(*p), {"md": 0.3, "rnfl": 0.0}
    wrong = {k: bool(endpoints.false_claims(k, c, only_md)[0]) for k, c in claims.items()}
    assert wrong == {"hochberg": False, "holm": False, "co_primary": False, "joint": False,
                     "joint_closed": False, "unadjusted": False, "joint_names_both": True}  # fmt: skip
    nothing = {"md": 0.0, "rnfl": 0.0}
    assert endpoints.false_claims("joint", claims["joint"], nothing)[0]


# Burden and comparison


def test_burden_counts_add_up():
    b = theory.burden(100, 0.25, 5, 9, 0.9)
    assert b["patients_screened"] == 800 and b["patients_randomised"] == 200
    assert b["pre_randomisation_exams"] == 800 * 5 * 2
    assert b["trial_exams_planned"] == 1800 and b["trial_exams_completed"] == 1620
    assert b["total_exams_completed"] == 9620


def test_pareto_keeps_ties_and_drops_dominated_designs():
    d = pd.DataFrame({"a": [1, 2, 2, 3, 1], "b": [3, 2, 3, 1, 3]})
    assert theory.pareto(d, ["a", "b"]).tolist() == [True, True, False, True, True]


def test_an_uninformative_score_never_saves_examinations(settings):
    d = planning.burden_map(settings)
    none = d[(d.latent_r2 == 0) & (d.fraction < 1)]
    assert (none.total_exams_completed_ratio > 1).all()
    assert none.per_arm_ratio.to_numpy() == pytest.approx(1, abs=0.04)


def test_a_constant_effect_gains_nothing_from_selection_but_variance(settings):
    change = {"strategy": "risk", "signal": "strong", "fraction": 0.25, "effect": "constant"}
    a, b = spec_of(settings, effect="constant"), spec_of(settings, **change)
    assert data.estimands(a)["enrolled"] == pytest.approx(data.estimands(b)["enrolled"])
    assert theory.planning_size(b, 0.8) > theory.planning_size(a, 0.8)


def test_the_closed_form_agrees_with_simulation(settings):
    rejected = {}
    for case in (1, 3):
        spec = data.prepared(validation.closed_spec(settings, case)[0])
        rejected[case] = validation.closed_block(settings, case, spec, 0, 400)
    d = validation.closed_table(settings, rejected, 400)
    assert (abs(d.found - d.setting) < 4 * d.mcse).all()
