"""Descriptive diagnostics of the gains: hand calculations, fixed rules, and no effect on decisions."""

import copy
import json
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from ophthastat import confirm_report, confirmatory, gain_validation
from ophthastat import gain_diagnostics as gd
from ophthastat.config import Project
from ophthastat.protected_gate import SETTINGS, SYNTHETIC, read_yaml
from test_protected_gate import built, ready, without_r  # noqa: F401

REPO = Path(__file__).parents[2]
REFERENCE = json.loads((REPO / gd.REFERENCE).read_text(encoding="utf-8"))["comparisons"]
WIDE = {
    "ranges": {m: {"development": [-1, 5], "mirrored": [-5, 1]} for m in gd.MEASURES},
    "false_improvement": {"development": 0.01, "mirrored": 0.08},
    "absolute_gain_p99": 2.0,
}


def comparison(d):
    return {"p": stats.ttest_1samp(d, 0).pvalue if np.mean(d) > 0 else 1.0, "p_sign_flip": 0.02}


def test_quantities_by_hand():
    d = np.array([6.0, 1, 1, 1, 0, 0, 0, -1, -1, -2])
    out = gd.describe(d, comparison(d), WIDE)
    m2, m3 = np.mean((d - 0.5) ** 2), np.mean((d - 0.5) ** 3)
    assert out["skewness"] == pytest.approx(m3 / m2**1.5)
    assert out["median_gain"] == 0 and out["share_with_gain"] == 0.4 and out["extreme_patients"] == 3
    assert out["mean_without_largest_gains"] == pytest.approx(-3 / 7)
    assert out["mean_without_smallest_gains"] == pytest.approx(9 / 7)
    assert out["patients_to_zero"] == 1  # 5 in total, 6 from one patient
    assert "break_even_loss" not in out and gd.FEW in out["texts"]
    q10, q90 = np.quantile(d, [0.1, 0.9])
    assert out["bulk_asymmetry"] == pytest.approx((q90 + q10) / (q90 - q10))


def test_break_even_loss_brings_p_to_exactly_five_percent():
    d = np.random.default_rng(1).normal(0.3, 1, 150)
    loss = gd.break_even_loss(d)
    assert loss > 0 and stats.ttest_1samp(np.r_[d, -loss], 0).pvalue == pytest.approx(0.05, abs=1e-9)
    assert gd.break_even_loss(d - d.mean()) is None and gd.break_even_loss(-d) is None
    assert gd.patients_to_zero(-d) is None


def test_reversing_the_sign_reverses_both_measures():
    d = np.random.default_rng(2).exponential(size=(4, 300))
    for v, w in zip(gd.measures(d).values(), gd.measures(-d).values(), strict=True):
        assert np.allclose(v, -w)
    for reference in REFERENCE.values():
        for r in reference["ranges"].values():
            assert r["mirrored"] == [-r["development"][1], -r["development"][0]]


@pytest.mark.parametrize(
    ("places", "expected"),
    [
        (("both", "both"), "undetermined"),
        (("both", "development"), "development"),
        (("development", "development"), "development"),
        (("mirrored", "both"), "mirrored"),
        (("mirrored", "development"), "mixed"),
        (("neither", "development"), "neither"),
        (("neither", "both"), "neither"),
    ],
)
def test_the_label_follows_the_table_of_the_specification(places, expected):
    assert gd.label(places) == expected
    text = (REPO / "docs/GAIN_DIAGNOSTICS_SPECIFICATION.md").read_text(encoding="utf-8")
    assert f"| {gd.LABELS[expected]} |" in text


def test_fast_labels_equal_the_label_of_the_run():
    name = "H2 against M3"
    d = np.random.default_rng(3).standard_t(3, (60, 323)) * np.array([1, -1]).repeat(30)[:, None]
    d = np.where(d > 0, 2 * d, d)
    fast = gain_validation.labels(d, REFERENCE[name]["ranges"])
    assert list(fast) == [gd.describe(x, comparison(x), REFERENCE[name])["resemblance"] for x in d]


def test_the_unfavourable_shape_must_be_quoted_with_its_error_rate():
    d = -np.random.default_rng(4).exponential(size=300)
    narrow = copy.deepcopy(WIDE)
    narrow["ranges"] = {m: {"development": [0.5, 5], "mirrored": [-5, -0.05]} for m in gd.MEASURES}
    out = gd.describe(d, comparison(d), narrow)
    assert out["resemblance"] == "mirrored" and "8.0%" in out["texts"][0] and out["texts"][1] == gd.QUOTE
    narrow["false_improvement"]["mirrored"] = 0.02
    assert gd.QUOTE not in gd.describe(d, comparison(d), narrow)["texts"]


def test_the_reference_holds_aggregates_for_the_protected_sizes():
    assert set(REFERENCE) == set(gain_validation.COLUMNS)
    sizes = read_yaml(Project.load(REPO), SETTINGS)["multiplicity"]["patients"]
    for name, r in REFERENCE.items():
        assert r["studied_patients"] == sizes[gain_validation.COLUMNS[name][0]]
    assert "uwhvf:" not in (REPO / gd.REFERENCE).read_text(encoding="utf-8")


# In the run


def result_of(project):
    folder = confirmatory.evaluate(project, SYNTHETIC)
    text = (folder / "REPORT.md").read_text(encoding="utf-8")
    return json.loads((folder / "result.json").read_text(encoding="utf-8")), text


def test_decisions_are_the_same_with_failing_and_with_extreme_diagnostics(ready, tmp_path, monkeypatch):  # noqa: F811
    from ophthastat import rehearsal

    copies = [rehearsal.copy(ready, tmp_path / n) for n in "ab"]
    normal, text = result_of(ready)
    assert [d["hypothesis"] for d in normal["diagnostics"]] == ["H1", "H1", "H2", "H3"]
    assert (
        all(d["available"] for d in normal["diagnostics"]) and "test nothing and change no conclusion" in text
    )

    def fails(*_):
        raise ZeroDivisionError

    monkeypatch.setattr(gd, "describe", fails)
    broken, text = result_of(copies[0])
    assert broken["hypotheses"] == normal["hypotheses"] and "Not available (ZeroDivisionError)" in text
    monkeypatch.setattr(
        gd, "describe", lambda *_: {"resemblance": "mirrored", "texts": [gd.QUOTE], "patients": 9}
    )
    other, _ = result_of(copies[1])
    assert other["hypotheses"] == normal["hypotheses"]


def test_a_diagnostic_outside_the_schema_is_dropped_and_does_not_stop_the_run(ready, monkeypatch):  # noqa: F811
    monkeypatch.setattr(gd, "asymmetry", lambda d, tail: np.float64(1.5))
    result, text = result_of(ready)
    assert not any(d["available"] for d in result["diagnostics"]) and "SchemaMismatchError" in text


def test_the_template_lists_every_text_before_the_run():
    text = confirm_report.render(None)
    for t in (*gd.ALWAYS, gd.QUOTE, gd.FEW, gd.FRAGILE, gd.TEXTS["neither"], gd.BOTH):
        assert t in text
