# ruff: noqa: E501 - the claim lists are a table, one row per line
"""Every number of the final manuscript, supplement, brief, portfolio and README, with its source.

The initial report keeps its own list in ``evidence.py``; claims from there are reused by id, so both
reports read the same rows. Each claim here also names its cohort, units and interpretation, and keeps
the value at the precision of its result file, so that rounding is checked and not assumed.
Nothing is fitted, simulated or recomputed from patients. Accepted result files are only read.
"""

import math
import re
import string
from dataclasses import dataclass, field, replace

import pandas as pd

from . import evidence
from .config import Project
from .evidence import EvidenceError

CONFIRMED = "Real data, UWHVF protected: confirmatory evaluation"
DEVELOPMENT = "Real data, UWHVF development: internal cross-validation or estimate"
DEV_SENSITIVITY = "Real data, UWHVF development: sensitivity analysis"
GRAPE = "Real data, GRAPE: observational association"
GRAPE_SENSITIVITY = "Real data, GRAPE: sensitivity analysis"
SYNTHETIC = "Synthetic data: method verification"
STRUCTURE = "Synthetic data: joint structure-function forecasting"
SIMULATION = "Simulated trials: hypothetical treatment effect"
DESIGN = "Study design and data description"
REGISTER = "Robustness register"
KINDS = (CONFIRMED, DEVELOPMENT, DEV_SENSITIVITY, GRAPE, GRAPE_SENSITIVITY, SYNTHETIC, STRUCTURE,
         SIMULATION, DESIGN, REGISTER)  # fmt: skip


@dataclass(frozen=True)
class Final:
    id: str
    kind: str
    cohort: str
    units: str
    reading: str  # how the number may be interpreted
    statement: str
    source: str
    show: str
    where: dict = field(default_factory=dict)
    at: str = ""  # dotted path inside a JSON file
    compute: object = None
    how: str = ""


def _fields(show: str) -> list[str]:
    return [name for _, name, _, _ in string.Formatter().parse(show) if name]


def _node(data, path: str) -> dict:
    for step in path.split("."):
        data = data[int(step)] if isinstance(data, list) else data[step]
    if not isinstance(data, dict):
        raise EvidenceError(f"{path} is not a JSON object")
    return data


def raw_values(project: Project, claim: Final) -> dict:
    """The values behind a claim, before rounding."""
    data = evidence._read(project, claim.source)
    if claim.compute:
        data = _node(data, claim.at) if claim.at else data
        values = claim.compute(data)
    else:
        values = _node(data, claim.at) if claim.at else evidence._one(data, claim.where)
    return {name: values[name] for name in _fields(claim.show)}


def _shown(value, spec: str) -> str:
    return re.sub(r"-(?=\d)", "\u2212", format(value, spec))


def rounding_problems(claim: Final, raw: dict) -> list[str]:
    """Each displayed number must lie within half a unit of its last decimal place."""
    problems = []
    for _, name, spec, _ in string.Formatter().parse(claim.show):
        if not name or isinstance(raw[name], str):
            continue
        value = float(raw[name])
        if not math.isfinite(value):
            problems.append(f"{claim.id}: {name} is missing")
            continue
        text = _shown(raw[name], spec or "").replace("\u2212", "-").replace(",", "")
        scale = 100 if text.endswith("%") else 1
        text = text.rstrip("%")
        places = len(text.partition(".")[2])
        if abs(float(text) - value * scale) > 0.5 * 10**-places * (1 + 1e-9):
            problems.append(f"{claim.id}: {name} = {value} is shown as {text}")
    return problems


def value_of(project: Project, claim: Final) -> tuple[str, dict]:
    try:
        raw = raw_values(project, claim)
        text = re.sub(r"-(?=\d)", "\u2212", claim.show.format(**raw))
    except (KeyError, IndexError, ValueError, OSError) as error:
        raise EvidenceError(f"{claim.id}: {error}") from error
    if re.search(r"\bnan\b", text.lower()):
        raise EvidenceError(f"{claim.id}: missing value in {claim.source}")
    return text, raw


def _selection(claim: Final) -> str:
    if claim.how:
        return claim.how
    if claim.at:
        return f"JSON key {claim.at}"
    return ", ".join(f"{k} = {v}" for k, v in claim.where.items()) or "computed"


def table(project: Project, claims=None) -> pd.DataFrame:
    rows, problems = [], []
    for c in claims or CLAIMS:
        text, raw = value_of(project, c)
        problems += rounding_problems(c, raw)
        original = "; ".join(f"{k} = {v if isinstance(v, str) else repr(_plain(v))}" for k, v in raw.items())
        columns = ", ".join(raw) if not c.compute else "computed from the rows named"
        rows.append((c.id, c.kind, c.cohort, c.statement, text, original, c.units, f"results/{c.source}",
                     _selection(c), columns, "yes", c.reading))  # fmt: skip
    if problems:
        raise EvidenceError("; ".join(problems))
    d = pd.DataFrame(rows, columns=["id", "evidence", "cohort", "statement", "value", "original", "units",
                                    "source", "selection", "columns", "rounding_verified",
                                    "interpretation"])  # fmt: skip
    if d.id.duplicated().any():
        raise EvidenceError(f"repeated claim: {d.id[d.id.duplicated()].tolist()}")
    return d


def _plain(value):
    """A plain Python number, whose text is the shortest that gives back the stored value."""
    return value.item() if hasattr(value, "item") else value


# ---- Claims reused from the initial report -------------------------------------------------------

DEV = "UWHVF development partition"
CV = "UWHVF development, 752 patients (1,301 eyes) with a forecast target"
GR = "GRAPE open-angle eyes, 128 patients (237 eyes)"
MADE = "Computer-generated data"
TRIAL = "Simulated trials, literature-based parameters"
_INTERNAL = "Internal development result, not confirmatory"
_ASSOCIATION = "Association in one observational dataset, not causal and not replicated"
_CHECK = "Shows how the method behaves on data with a known answer; says nothing about patients"
_HYPOTHETICAL = (
    "Depends on assumed trial parameters and a hypothetical effect; not an enrolment recommendation"
)
_DESCRIBES = "Describes the data or design"
_SENSITIVE = "Sensitivity analysis; does not replace the reported estimate"

_KIND = {
    evidence.DEVELOPMENT: (DEVELOPMENT, _INTERNAL),
    evidence.ASSOCIATION: (GRAPE, _ASSOCIATION),
    evidence.SYNTHETIC: (SYNTHETIC, _CHECK),
    evidence.SIMULATION: (SIMULATION, _HYPOTHETICAL),
    evidence.DESIGN: (DESIGN, _DESCRIBES),
}


def _old_cohort(c) -> str:
    if c.kind == evidence.DEVELOPMENT:
        return CV if "/cv_" in c.source else DEV
    if c.kind == evidence.DESIGN:
        return "GRAPE" if c.id.startswith("gr_") else "UWHVF"
    return {evidence.ASSOCIATION: GR, evidence.SYNTHETIC: MADE, evidence.SIMULATION: TRIAL}[c.kind]


def _old_units(c) -> str:
    if "%" in c.show:
        return "percent"
    for start, units in (
        (("mae_", "gain_", "bias_m", "older_"), "dB"),
        (("slope_mean", "fast_", "recovery_plan", "recovery_full", "post_hoc"), "dB/year"),
        (("beta_star", "b3", "later", "unadjusted", "floor_star", "mi_star", "loo_star", "adjust_gap"),
         "dB/year per 10 \u00b5m"),
        (("residual_sd", "noise_"), "dB"),
        (("size_",), "patients per arm"),
        (("b1",), "dB per 10 \u00b5m"),
    ):  # fmt: skip
        if c.id.startswith(start) and c.id not in {"size_checks", "recovery_replicates"}:
            return units
    if c.id.endswith("_exams"):
        return "exams"
    if c.id.endswith("_total") or c.id.endswith("_patients"):
        return "patients"
    return "count, ratio or years as stated"


def _reused(c) -> Final:
    kind, reading = _KIND[c.kind]
    return Final(c.id, kind, _old_cohort(c), _old_units(c), reading, c.statement, c.source, c.show,
                 c.where, "", c.compute, c.how)  # fmt: skip


# ---- Helpers for the new claims ------------------------------------------------------------------


def block(kind, source, cohort, units, reading, rows, **common) -> list[Final]:
    """Claims that share a source. Each row is (id, statement, show, selection, extra where).

    A selection is a dict of column values, a JSON path, or a function with a description.
    """
    made = []
    for name, statement, show, pick in rows:
        c = Final(name, kind, cohort, units, reading, statement, source, show)
        if isinstance(pick, dict):
            c = replace(c, where={**common, **pick})
        elif isinstance(pick, str):
            c = replace(c, at=pick)
        else:
            c = replace(c, compute=pick[0], how=pick[1])
        made.append(c)
    return made


def _only(d, **where):
    return evidence._one(d, where)


def _count(column, wanted, name="n"):
    return (
        lambda d: {name: int((d[column] == wanted).sum()), "all": len(d)}
    ), f"rows with {column} = {wanted}"


def _rows(what="rows"):
    return (lambda d: {"n": len(d)}), f"number of {what}"


EST = "{estimate:.3f} ({low:.3f} to {high:.3f})"
EST2 = "{estimate:.2f} ({low:.2f} to {high:.2f})"
GAIN = "{gain:.3f} ({low:.3f} to {high:.3f})"
GAIN4 = "{gain:.4f} ({low:.4f} to {high:.4f})"

# ---- Confirmatory evaluation ----------------------------------------------------------------------

_J = "confirmatory/result.json"
_FC = "UWHVF protected partition, 323 patients (556 eyes)"
_RC = "UWHVF protected partition, 205 patients (337 eyes)"
_H = "hypotheses.{}"
_C = "hypotheses.{}.comparisons.{}"
_CG = "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})"
_CG4 = "{gain:.4f} ({gain_low:.4f} to {gain_high:.4f})"
_YES = "Supported; the interval contains the practical threshold, so the practical size is uncertain"
_NOT = "Not shown. This is not evidence of no effect or of equivalence"
_DESCRIPTIVE = "Descriptive diagnostic planned before the run; does not change the decision"


def _d(i):
    return f"diagnostics.{i}"


CONFIRMATORY = [
    *block(CONFIRMED, _J, _FC, "patients or eyes", _DESCRIBES, [
        ("c_patients", "Protected patients in H1 and H2", "{v}", (lambda d: {"v": d["cohorts"]["forecasting"][0]}, "cohorts.forecasting, first entry")),
        ("c_eyes", "Protected eyes in H1 and H2", "{v}", (lambda d: {"v": d["cohorts"]["forecasting"][1]}, "cohorts.forecasting, second entry")),
        ("c_risk_patients", "Protected patients in H3", "{v}", (lambda d: {"v": d["cohorts"]["risk"][0]}, "cohorts.risk, first entry")),
        ("c_risk_eyes", "Protected eyes in H3", "{v}", (lambda d: {"v": d["cohorts"]["risk"][1]}, "cohorts.risk, second entry")),
    ]),
    *block(CONFIRMED, _J, _FC, "dB, mean absolute error", _YES, [
        ("h1_m0", "H1: gain of M3 over the historical mean (M0)", _CG4, _C.format(0, 0)),
        ("h1_m0_short", "H1: gain of M3 over the historical mean (M0)", _CG, _C.format(0, 0)),
        ("h1_m0_only", "H1: gain of M3 over the historical mean, estimate", "{gain:.3f}", _C.format(0, 0)),
        ("h1_m1", "H1: gain of M3 over a line per eye (M1)", _CG4, _C.format(0, 1)),
        ("h1_m1_short", "H1: gain of M3 over a line per eye (M1)", _CG, _C.format(0, 1)),
        ("h1_m1_only", "H1: gain of M3 over a line per eye, estimate", "{gain:.3f}", _C.format(0, 1)),
        ("h1_threshold", "H1: gain fixed in advance as practically useful", "{threshold:.2f}", _H.format(0)),
    ]),
    *block(CONFIRMED, _J, _FC, "p-value", _YES, [
        ("h1_p", "H1: unadjusted p, the larger of the two comparisons", "{p:.5f}", _H.format(0)),
        ("h1_holm", "H1: Holm-adjusted p", "{p_holm:.4f}", _H.format(0)),
        ("h1_flip", "H1: Holm-adjusted p of the sign-flip test", "{p_sign_flip_holm:.4f}", _H.format(0)),
    ]),
    *block(CONFIRMED, _J, _FC, "dB, CRPS", _NOT, [
        ("h2_gain", "H2: gain of the skewed-slope model (M4) over M3", _CG4, _C.format(1, 0)),
        ("h2_gain_short", "H2: gain of M4 over M3", _CG, _C.format(1, 0)),
        ("h2_threshold", "H2: gain fixed in advance as practically useful", "{threshold:.2f}", _H.format(1)),
    ]),
    *block(CONFIRMED, _J, _FC, "p-value", _NOT, [
        ("h2_holm", "H2: Holm-adjusted p (equal to the unadjusted p)", "{p_holm:.4f}", _H.format(1)),
        ("h2_flip", "H2: Holm-adjusted p of the sign-flip test", "{p_sign_flip_holm:.4f}", _H.format(1)),
    ]),
    *block(CONFIRMED, _J, _RC, "R\u00b2", _NOT, [
        ("h3_r2", "H3: R\u00b2 of the baseline model for later slopes", "{r2:.3f} ({r2_low:.3f} to {r2_high:.3f})", _C.format(2, 0)),
        ("h3_r2_only", "H3: R\u00b2 of the baseline model, estimate", "{r2:.3f}", _C.format(2, 0)),
        ("h3_threshold", "H3: R\u00b2 fixed in advance as practically useful", "{threshold:.2f}", _H.format(2)),
    ]),
    *block(CONFIRMED, _J, _RC, "p-value", _NOT, [
        ("h3_p", "H3: unadjusted p", "{p:.4f}", _H.format(2)),
        ("h3_holm", "H3: Holm-adjusted p", "{p_holm:.4f}", _H.format(2)),
        ("h3_flip", "H3: Holm-adjusted p of the sign-flip test", "{p_sign_flip_holm:.4f}", _H.format(2)),
    ]),
    *block(CONFIRMED, _J, _FC, "dB, mean absolute error", _DESCRIPTIVE, [
        ("d_m0_without", "Gain over M0 without the 1% of patients with the largest gains", "{mean_without_largest_gains:.3f}", _d(0)),
        ("d_m1_without", "Gain over M1 without the 1% of patients with the largest gains", "{mean_without_largest_gains:.3f}", _d(1)),
        ("d_m0_median", "Median patient gain over M0", "{median_gain:.3f}", _d(0)),
        ("d_m0_break", "Loss of one further patient at which H1 against M0 would lose p < 0.05", "{break_even_loss:.1f}", _d(0)),
        ("d_m0_loss99", "99th percentile of absolute patient gains over M0 in development", "{development_absolute_gain_p99:.1f}", _d(0)),
    ]),
    *block(CONFIRMED, _J, _FC, "see statement", _DESCRIPTIVE, [
        ("d_m0_share", "Patients whose forecast improved on M0", "{share_with_gain:.0%}", _d(0)),
        ("d_m1_share", "Patients whose forecast improved on M1", "{share_with_gain:.0%}", _d(1)),
        ("d_h2_share", "Patients whose forecast improved with M4", "{share_with_gain:.0%}", _d(2)),
        ("d_m0_extreme", "Share of the variation in the gain over M0 from the 4 most extreme patients", "{extreme_share_of_variation:.0%}", _d(0)),
        ("d_h2_extreme", "Share of the variation in the H2 gain from the 4 most extreme patients", "{extreme_share_of_variation:.0%}", _d(2)),
        ("d_m0_zero", "Patients with the largest gains whose removal brings the gain over M0 to zero", "{patients_to_zero}", _d(0)),
        ("d_m1_zero", "Patients with the largest gains whose removal brings the gain over M1 to zero", "{patients_to_zero}", _d(1)),
        ("d_h2_zero", "Patients whose removal brings the H2 gain to zero", "{patients_to_zero}", _d(2)),
        ("d_h2_without", "H2 gain without the 1% of patients with the largest gains, dB CRPS", "{mean_without_largest_gains:.3f}", _d(2)),
        ("d_skew_m0", "Skewness of patient gains over M0", "{skewness:.1f}", _d(0)),
        ("d_skew_h2", "Skewness of patient gains in H2", "{skewness:.1f}", _d(2)),
    ]),
    *block(CONFIRMED, _J, _RC, "see statement", _DESCRIPTIVE, [
        ("d_h3_share", "Patients whose later slope was better predicted by H3", "{share_with_gain:.0%}", _d(3)),
        ("d_h3_zero", "Patients whose removal brings the H3 gain to zero", "{patients_to_zero}", _d(3)),
        ("d_h3_break", "Loss of one further patient that would raise the unadjusted H3 p above 0.05, (dB/year)\u00b2", "{break_even_loss:.2f}", _d(3)),
        ("d_h3_loss99", "99th percentile of absolute patient gains in development for H3, (dB/year)\u00b2", "{development_absolute_gain_p99:.2f}", _d(3)),
        ("d_skew_h3", "Skewness of patient gains in H3", "{skewness:.1f}", _d(3)),
    ]),
]  # fmt: skip

_T_TEST = {"method": "planned t-test"}
_M0 = "H1 against M0"
_RUNS = "Made-up gains, 20,000 studies per shape"
REHEARSED = [
    *block(SYNTHETIC, "rehearsal/diagnostics_tests.csv", _RUNS, "false-positive rate", _CHECK, [
        ("fp_m0_dev", "False improvement against M0 with development-shaped gains", "{false_improvement:.1%}", {"comparison": _M0, "shape": "development"}),
        ("fp_m0_mirror", "False improvement against M0 with reversed skew", "{false_improvement:.1%}", {"comparison": _M0, "shape": "mirrored"}),
        ("fp_h2_dev", "False improvement in H2 with development-shaped gains", "{false_improvement:.1%}", {"comparison": "H2 against M3", "shape": "development"}),
        ("fp_h2_mirror", "False improvement in H2 with reversed skew", "{false_improvement:.1%}", {"comparison": "H2 against M3", "shape": "mirrored"}),
        ("fp_h3_dev", "False improvement in H3 with development-shaped gains", "{false_improvement:.1%}", {"comparison": "H3 against development mean slope", "shape": "development"}),
    ], **_T_TEST),
    *block(SYNTHETIC, "rehearsal/multiplicity.csv", "Made-up gains, 40,000 studies per setting", "false-positive rate", _CHECK, [
        ("fw_normal", "Largest family-wise false-positive rate with normal gains, one-sided direction of benefit", "{v:.1%}", (lambda d: {"v": d[d.gains == "normal"].familywise_error.max()}, "gains = normal, largest familywise_error")),
        ("fw_dev", "Largest family-wise false-positive rate with development-shaped gains", "{v:.1%}", (lambda d: {"v": d[d.gains == "development shapes"].familywise_error.max()}, "gains = development shapes, largest familywise_error")),
        ("fw_mirror", "Largest family-wise false-positive rate with reversed skew", "{v:.1%}", (lambda d: {"v": d[d.gains.str.contains("mirrored")].familywise_error.max()}, "gains = development shapes, mirrored, largest familywise_error")),
        ("fw_mirror_over", "Reversed-skew settings above the limit", "{n} of {all}", (lambda d: {"n": int((~d[d.gains.str.contains("mirrored")].within_limit).sum()), "all": int(d.gains.str.contains("mirrored").sum())}, "gains mirrored and not within_limit")),
    ]),
    *block(SYNTHETIC, "rehearsal/scenarios.csv", MADE, "scenarios", _CHECK, [
        ("rehearsed", "Rehearsal scenarios passed on made-up data", "{n} of {all}", _count("passed", True)),
    ]),
]  # fmt: skip

# ---- Development: Bayesian models, risk model -----------------------------------------------------

_BAY = "Model-based estimate with priors; posterior credible interval, not a confidence interval"
_MIN3 = {"task": "min3", "use": "own_eye"}


def _param(model, quantity):
    return {"model": model, "quantity": quantity}


BAYES = [
    *block(DEVELOPMENT, "phase3/agreement.csv", DEV + ", 1,423 patients (2,486 eyes)", "dB/year", _BAY, [
        ("b_slope", "Mean slope, M3 in Stan", "{stan_mean:.3f} ({stan_low:.3f} to {stan_high:.3f})", {"quantity": "slope_db_per_year"}),
        ("b_slope_lme4", "Mean slope, M3 in lme4", "{lme4:.3f}", {"quantity": "slope_db_per_year"}),
        ("b_slope_gap", "Difference in the mean slope, Stan minus lme4", "{difference:.4f}", {"quantity": "slope_db_per_year"}),
        ("b_slope_limit", "Difference between Stan and lme4 accepted in advance", "{target:.2f}", {"quantity": "slope_db_per_year"}),
        ("m_tau_patient", "SD of slopes between patients, M3", "{lme4:.2f}", {"quantity": "patient_slope_sd"}),
        ("m_tau_eye", "SD of slopes between eyes of a patient, M3", "{lme4:.2f}", {"quantity": "eye_slope_sd"}),
    ]),
    *block(DEVELOPMENT, "phase3/parameters.csv", DEV + ", 1,423 patients (2,486 eyes)", "dB/year unless stated", _BAY, [
        ("m4_rate", "Mean slope, M4", "{mean:.3f} ({q2_5:.3f} to {q97_5:.3f})", (lambda d: _quantiles(d, "M4", "rate"), "model = M4, quantity = rate; mean, q2.5, q97.5")),
        ("m4_skew", "Skewness of true slopes, M4", "{mean:.2f} ({q2_5:.2f} to {q97_5:.2f})", (lambda d: _quantiles(d, "M4", "slope_skewness"), "model = M4, quantity = slope_skewness; mean, q2.5, q97.5")),
        ("m4_lambda", "Skew parameter \u03bb, M4", "{mean:.2f} ({q2_5:.2f} to {q97_5:.2f})", (lambda d: _quantiles(d, "M4", "lambda"), "model = M4, quantity = lambda; mean, q2.5, q97.5")),
        ("m3_slope_sd", "Total SD of true slopes, M3", "{mean:.2f}", {"model": "M3", "quantity": "total_slope_sd"}),
    ]),
    *block(DEVELOPMENT, "phase3/cv_performance.csv", CV, "dB, CRPS or coverage", _INTERNAL, [
        ("crps_m3", "CRPS of M3", "{crps:.3f}", {**_MIN3, "model": "M3"}),
        ("crps_m4", "CRPS of M4", "{crps:.3f}", {**_MIN3, "model": "M4"}),
        ("mae_b3", "Mean absolute error of M3 in Stan", "{mae:.3f}", {**_MIN3, "model": "M3"}),
        ("mae_b4", "Mean absolute error of M4", "{mae:.3f}", {**_MIN3, "model": "M4"}),
        ("b_cover50", "Coverage of 50% forecast intervals, M3", "{coverage50:.0%}", {**_MIN3, "model": "M3"}),
        ("b_cover80", "Coverage of 80% forecast intervals, M3", "{coverage80:.0%}", {**_MIN3, "model": "M3"}),
        ("b_cover95", "Coverage of 95% forecast intervals, M3", "{coverage95:.0%}", {**_MIN3, "model": "M3"}),
        ("b_width95", "Mean width of 95% forecast intervals, M3, dB", "{width95:.1f}", {**_MIN3, "model": "M3"}),
    ]),
    *block(DEVELOPMENT, "phase3/cv_differences.csv", CV, "dB, CRPS", _INTERNAL, [
        ("dev_h2", "CRPS gain of M4 over M3 in development", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", {"task": "min3", "model": "M4 own_eye", "comparator": "M3 own_eye", "loss": "CRPS"}),
        ("dev_h2_sd", "SD of patient CRPS gains of M4 over M3", "{sd:.2f}", {"task": "min3", "model": "M4 own_eye", "comparator": "M3 own_eye", "loss": "CRPS"}),
    ]),
    *block(DEVELOPMENT, "phase3/slope_uncertainty.csv", CV, "dB/year or share", _BAY, [
        ("slope_width", "Median width of the 95% interval for one eye's slope, M3", "{median_width95:.2f}", {"model": "M3", "years_of_history": "all"}),
        ("slope_zero", "Eyes whose 95% slope interval includes zero, M3", "{interval_includes_zero:.0%}", {"model": "M3", "years_of_history": "all"}),
    ]),
    *block(DEVELOPMENT, "phase3/h2_projection.csv", "Projection from development gains to 323 patients", "power", "Power calculated before the protected run", [
        ("h2_power_seen", "Power of H2 at the gain seen in development", "{power:.1%}", {"meaning": "the gain seen in development", "step": "unadjusted"}),
        ("h2_power_limit", "Power of H2 at a gain of 0.05 dB", "{power:.0%}", {"meaning": "the practical threshold", "step": "unadjusted"}),
    ]),
    *block(SYNTHETIC, "phase3/sbc.csv", MADE, "data sets or p-value", _CHECK, [
        ("sbc_m3", "M3: calibration data sets and failed fits", "{n:,} data sets, {failed} failed", (lambda d: _sbc(d, "M3"), "model = M3")),
        ("sbc_m4", "M4: calibration data sets and failed fits", "{n:,} data sets, {failed} failed", (lambda d: _sbc(d, "M4"), "model = M4")),
        ("sbc_m5", "M5: calibration data sets and failed fits", "{n:,} data sets, {failed} failed", (lambda d: _sbc(d, "M5"), "model = M5")),
        ("sbc_m5_share", "M5: share of failed fits", "{share:.1%}", (lambda d: _sbc(d, "M5"), "model = M5, failed_share")),
        ("sbc_p34", "Smallest Holm-adjusted p of the rank tests, M3 and M4", "{p:.2f}", (lambda d: {"p": d[d.model.isin(["M3", "M4"])].p_holm.min()}, "models M3 and M4, smallest p_holm")),
        ("sbc_p5", "Smallest Holm-adjusted p of the rank tests, M5", "{p:.2f}", (lambda d: _sbc(d, "M5"), "model = M5, smallest p_holm")),
    ]),
    *block(SYNTHETIC, "phase3/recovery_gains.csv", MADE, "dB, CRPS", _CHECK, [
        ("skew_gain", "Average CRPS gain of M4 when slopes really are skewed", "{gain_of_m4:.3f}", {"scenario": "skewed", "score": "crps"}),
        ("skew_gain_extreme", "Average CRPS gain of M4 with extreme rates", "{gain_of_m4:.3f}", {"scenario": "extreme_rates", "score": "crps"}),
        ("skew_gain_none", "Average CRPS gain of M4 with normal slopes", "{gain_of_m4:.4f}", {"scenario": "gaussian", "score": "crps"}),
    ]),
    *block(SYNTHETIC, "phase3/slope_recovery.csv", MADE + ", skewed slopes", "coverage", _CHECK, [
        ("fast_cover_m3", "Coverage of 95% slope intervals in the fastest 5% of eyes, M3", "{coverage95:.0%}", {"scenario": "skewed", "method": "M3, Stan", "group": "fastest 5%"}),
        ("fast_cover_m4", "Coverage of 95% slope intervals in the fastest 5% of eyes, M4", "{coverage95:.0%}", {"scenario": "skewed", "method": "M4, Stan", "group": "fastest 5%"}),
        ("fast_cover_m1", "Coverage of 95% slope intervals in the fastest 5% of eyes, line per eye", "{coverage95:.0%}", {"scenario": "skewed", "method": "Line per eye", "group": "fastest 5%"}),
    ]),
    *block(SYNTHETIC, "phase3/pointwise_attempts.csv", "60 patients, synthetic and development", "attempts", "A model that could not be fitted reliably; no result is drawn from it", [
        ("m6_attempts", "Attempts to fit the pointwise model that met the computational criteria", "{n} of {all}", _count("computation_ok", True)),
    ]),
    *block(GRAPE_SENSITIVITY, "phase3/grape_estimates.csv", GR, "dB/year per 10 \u00b5m", "Bayesian sensitivity analysis of the same patients, not a replication; credible interval", [
        ("bg_star", "\u03b2*, Bayesian model", "{mean:.3f} ({low:.3f} to {high:.3f})", {"condition": "main", "exams": "all exams", "source": "posterior", "quantity": "beta_star"}),
        ("bg_b3", "\u03b23, Bayesian model", "{mean:.3f} ({low:.3f} to {high:.3f})", {"condition": "main", "exams": "all exams", "source": "posterior", "quantity": "b3"}),
        ("bg_later", "Later-exam estimand, Bayesian model", "{mean:.3f} ({low:.3f} to {high:.3f})", {"condition": "main", "exams": "later exams", "source": "posterior", "quantity": "later"}),
    ]),
]  # fmt: skip


def _quantiles(d, model, quantity):
    row = _only(d, model=model, quantity=quantity)
    return {"mean": row["mean"], "q2_5": row["q2.5"], "q97_5": row["q97.5"]}


def _sbc(d, model):
    p = d[d.model == model]
    return {"n": int(p.data_sets.iloc[0]), "failed": int(p.failed.iloc[0]), "share": p.failed_share.iloc[0],
            "p": p.p_holm.min()}  # fmt: skip


_RISK = "UWHVF development, 456 patients (769 eyes) with a later slope"


def _perf(model, measure):
    return {"model": model, "measure": measure}


RISK = [
    *block(DEVELOPMENT, "phase5/outcome_summary.csv", _RISK, "see statement", _INTERNAL, [
        ("r_patients", "Patients with a later slope", "{value:.0f}", {"quantity": "patients"}),
        ("r_eyes", "Eyes with a later slope", "{value:.0f}", {"quantity": "eyes"}),
        ("r_mean", "Mean later slope, patients equal, dB/year", "{value:.3f}", {"quantity": "mean later slope, patients equal"}),
        ("r_sd", "SD of later slopes, dB/year", "{value:.2f}", {"quantity": "SD of later slopes"}),
        ("r_fast", "Share of fast eyes (below \u22121 dB/year), patients equal", "{value:.1%}", {"quantity": "share fast, patients equal"}),
        ("r_loss", "Share of the comparator's squared error from the 5% of patients with the largest error", "{value:.0%}", {"quantity": "share of comparator loss from the 5% of patients with the largest loss"}),
    ]),
    *block(DEVELOPMENT, "phase5/performance.csv", _RISK, "R\u00b2 or dB/year", _INTERNAL, [
        ("r2_dev", "R\u00b2 of H3 in development cross-validation", EST, _perf("H3", "r2")),
        ("r2_severity", "R\u00b2 of baseline severity alone", EST, _perf("severity_only", "r2")),
        ("r2_boost", "R\u00b2 of gradient boosting", EST, _perf("boosting", "r2")),
        ("r2_ridge", "R\u00b2 of ridge regression", EST, _perf("ridge", "r2")),
        ("r2_boost_gap", "R\u00b2 of H3 minus R\u00b2 of gradient boosting", EST, _perf("boosting", "r2_of_H3_minus_this")),
        ("r_calibration", "Calibration slope of H3", EST2, _perf("H3", "calibration_slope")),
        ("r_mae", "Mean absolute error of the H3 slope forecast", "{estimate:.3f}", _perf("H3", "mae")),
        ("r_mae_mean", "Mean absolute error of the average slope", "{estimate:.3f}", _perf("training_mean", "mae")),
    ]),
    *block(DEVELOPMENT, "phase5/classification.csv", _RISK, "AUROC", _INTERNAL, [
        ("auroc", "AUROC of H3 for fast loss", EST2, _perf("H3", "auroc")),
    ]),
    *block(DEVELOPMENT, "phase5/coefficients.csv", _RISK, "dB/year", _INTERNAL, [
        ("r_age", "Coefficient of age, per 10 years", EST, {"analysis": "main", "model": "H3", "term": "age"}),
        ("r_mtd", "Coefficient of baseline MTD, per SD", EST, {"analysis": "main", "model": "H3", "term": "mtd"}),
        ("r_psd", "Coefficient of baseline PSD, per SD", EST, {"analysis": "main", "model": "H3", "term": "psd"}),
    ]),
    *block(DEVELOPMENT, "phase5/power.csv", "Projection from development gains to 205 patients", "power", "Power calculated before the protected run", [
        ("h3_power_seen", "Power of H3 at the R\u00b2 seen in development", "{low:.0%} to {high:.0%}", (lambda d: _power(d, "gain as estimated in development"), "development gain; range over Holm steps and both methods")),
        ("h3_power_limit", "Power of H3 at a true R\u00b2 of 0.05", "{low:.0%} to {high:.0%}", (lambda d: _power(d, "true R2 equal to 0.05"), "R2 = 0.05; range over Holm steps and both methods")),
    ]),
    *block(DEVELOPMENT, "phase5/negative_controls.csv", _RISK, "R\u00b2", _CHECK, [
        ("r_shuffle", "Largest R\u00b2 of H3 among 1,000 shuffles of the outcome", "{maximum:.3f}", {"model": "H3", "measure": "r2"}),
        ("r_shuffles", "Shuffles of the outcome", "{shuffles:,.0f}", {"model": "H3", "measure": "r2"}),
    ]),
]  # fmt: skip


def _power(d, assumption):
    v = d[d.assumption == assumption][["power_normal", "power_resampled"]].to_numpy()
    return {"low": v.min(), "high": v.max()}


# ---- Robustness -----------------------------------------------------------------------------------

_SLOPE, _GAIN0, _GAIN1 = "Mean slope (dB/year)", "MAE gain over M0 (dB)", "MAE gain over M1 (dB)"
_WHOLE = "whole follow-up"


def _label(name):
    return _count("classification", name)


def _drop(purpose, pattern, method):
    return {"purpose": purpose, "pattern": pattern, "method": method}


ROBUST = [
    *block(REGISTER, "phase7/conclusions.csv", "24 conclusions of Phases 2 to 6", "conclusions", "Label given by a rule fixed before the analysis; does not change a confirmatory decision", [
        ("n_conclusions", "Conclusions tested", "{n}", _rows("conclusions")),
        ("n_robust", "Robust conclusions", "{n}", _label("robust")),
        ("n_sensitive", "Sensitive conclusions", "{n}", _label("sensitive")),
        ("n_reversed", "Conclusions reversed in at least one relevant scenario", "{n}", _label("reversed")),
        ("n_unresolved", "Unresolved conclusions", "{n}", _label("unresolved")),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r1_forecasts.csv", DEV + ", unrecorded exams imputed", "dB, mean absolute error", _SENSITIVE, [
        ("s_gain_centred3", "Gain over M0 if unrecorded exams follow M3", EST, {"part": "H1", "kind": "shift", "centre": "M3", "measure": _GAIN0, "value": 0.0}),
        ("s_gain_centred0", "Gain over M0 if unrecorded exams equal the eye's past mean", EST, {"part": "H1", "kind": "shift", "centre": "M0", "measure": _GAIN0, "value": 0.0}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r1_tipping.csv", DEV + ", unrecorded exams imputed", "dB", _SENSITIVE, [
        ("s_tip5", "Shift of unrecorded exams at which the mean slope is zero, 5-year horizon", "{value:.1f}", {"horizon_years": 5, "kind": "shift", "measure": "mean slope is zero"}),
        ("s_tip8", "Shift of unrecorded exams at which the mean slope is zero, 8-year horizon", "{value:.1f}", {"horizon_years": 8, "kind": "shift", "measure": "mean slope is zero"}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r2_patterns.csv", DEV, "dB/year", _SENSITIVE, [
        ("s_early", "Mean slope of early leavers", EST, {"analysis": _WHOLE, "group": "early leaver"}),
        ("s_late", "Mean slope of late leavers", EST, {"analysis": _WHOLE, "group": "late leaver"}),
        ("s_average", "Mean slope averaged over both groups", EST, {"analysis": _WHOLE, "group": "average over groups (2 groups)"}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r2_within.csv", "Eyes with 5 years or more, 314 patients (526 eyes)", "dB/year", _SENSITIVE, [
        ("s_halves", "Slope in the second half of follow-up minus the first half", EST, {"analysis": "same eyes, 5 years or more", "group": "second minus first half"}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r5_cohorts.csv", DEV + ", cohort changed as stated", "dB/year, dB or R\u00b2", _SENSITIVE, [
        ("s_first1", "Mean slope without the first exam", EST, {"variant": "first_dropped", "measure": _SLOPE}),
        ("s_first2", "Mean slope without the first two exams", EST, {"variant": "first_two_dropped", "measure": _SLOPE}),
        ("s_first2_r2", "R\u00b2 of H3 without the first two exams", EST, {"variant": "first_two_dropped", "measure": "R2 of H3"}),
        ("s_first2_n", "Patients in that H3 analysis", "{patients:.0f}", {"variant": "first_two_dropped", "measure": "R2 of H3"}),
        ("s_cut4_r2", "R\u00b2 of H3 in eyes at \u22124 dB or worse", EST, {"variant": "cutoff_4", "measure": "R2 of H3"}),
        ("s_first1_gain", "Gain over M0 without the first exam", EST, {"variant": "first_dropped", "measure": _GAIN0}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r6_one_eye.csv", DEV + ", one random eye per patient, 20 draws", "dB/year, dB or R\u00b2", _SENSITIVE, [
        ("s_one_slope", "Mean slope with one eye per patient", EST, {"measure": _SLOPE}),
        ("s_one_gain", "Gain over M0 with one eye per patient", EST, {"measure": _GAIN0}),
        ("s_one_gain1", "Gain over M1 with one eye per patient", EST, {"measure": _GAIN1}),
        ("s_one_r2", "R\u00b2 of H3 with one eye per patient", EST, {"measure": "R2 of H3"}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r4_noise.csv", DEV + ", noise model changed", "dB/year, dB or coverage", _SENSITIVE, [
        ("s_noise_gain", "Smallest and largest gain over M0 across noise models", "{low:.3f} to {high:.3f}", (lambda d: _span(d, _GAIN0), "MAE gain over M0, range over noise models")),
        ("s_noise_gain1", "Smallest and largest gain over M1 across noise models", "{low:.2f} to {high:.2f}", (lambda d: _span(d, _GAIN1), "MAE gain over M1, range over noise models")),
        ("s_noise_slope", "Mean slope across noise models, least and most negative", "{high:.3f} to {low:.3f}", (lambda d: _span(d, _SLOPE), "mean slope, range over noise models")),
        ("s_noise_reliability", "Median reliability of a slope from 2 to 3 years across noise models", "{low:.0%} to {high:.0%}", (lambda d: _span(d, "Median reliability of a slope from 2 to 3 years"), "range over noise models")),
        ("s_noise_cover", "Coverage of 95% forecast intervals across noise models", "{low:.0%} to {high:.0%}", (lambda d: _span(d, "Coverage of 95% forecast intervals"), "range over noise models")),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r4_parameters.csv", DEV, "dB", _SENSITIVE, [
        ("s_level_noise", "Noise SD at \u221224 dB and at \u22122 dB", "{noise_sd_at_24:.1f} and {noise_sd_at_2:.1f}", {"noise": "level"}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/r3_visit_model.csv", DEV, "hazard ratio per 5 dB", _SENSITIVE, [
        ("s_visit_level", "Hazard of a next exam for a 5 dB higher last MTD", "{hazard_ratio:.2f} ({hazard_ratio_low:.2f} to {hazard_ratio_high:.2f})", {"term": "last_mtd", "predictors": "plan"}),
    ]),
    *block(SYNTHETIC, "phase7/validation.csv", MADE, "dB/year or coverage", "Weighting for visit timing failed this check and was not counted", [
        ("s_weight_bias", "Bias of the weighted population line, moderate visit link, truth \u22120.14", "{bias:+.2f}", {"check": "R3, visits follow the last recorded values, moderate link", "method": "population line, weighted"}),
        ("s_weight_cover", "Coverage of its 95% interval", "{coverage:.0%}", {"check": "R3, visits follow the last recorded values, moderate link", "method": "population line, weighted"}),
    ]),
    *block(DEV_SENSITIVITY, "phase7/risk_errors.csv", _RISK, "R\u00b2", _SENSITIVE, [
        ("s_h3_trim", "R\u00b2 of H3 without the 5% of patients with the largest errors", EST, {"analysis": "without the 5% of patients with the largest errors"}),
    ]),
    *block(SYNTHETIC, "phase7/risk_ceiling.csv", "Invented outcomes with cohort-like follow-up", "R\u00b2", _CHECK, [
        ("s_ceiling", "Largest R\u00b2 that any predictor could reach against noisy later slopes", "{low:.2f} to {high:.2f}", (lambda d: _ceiling(d), "case = cohort_like, range over noise growth")),
    ]),
    *block(GRAPE_SENSITIVITY, "phase7/rnfl_checks.csv", GR, "dB/year per 10 \u00b5m", _SENSITIVE, [
        ("g_level", "\u03b2* with noise that grows with damage", EST, {"check": "R4", "case": "level", "estimand": "beta_star"}),
        ("g_heavy", "\u03b2* with heavy-tailed noise", EST, {"check": "R4", "case": "heavy_tails", "estimand": "beta_star"}),
        ("g_serial", "\u03b2* with noise that lasts", EST, {"check": "R4", "case": "serial", "estimand": "beta_star"}),
        ("g_one_eye", "\u03b2* with one random eye per patient", EST, {"check": "R6", "case": "one random eye", "estimand": "beta_star"}),
        ("g_imputed", "\u03b2* with unrecorded exams imputed", EST, {"check": "R1", "case": "shift 0 dB", "estimand": "beta_star"}),
    ]),
    *block(GRAPE_SENSITIVITY, "phase7/rnfl_intervals.csv", GR, "dB/year per 10 \u00b5m", "Post hoc: interval widened to reach 95% coverage in synthetic data", [
        ("g_wide", "\u03b2*, widened interval", EST, {"estimand": "beta_star", "interval": "widened to 95% coverage in synthetic data"}),
        ("g_wide_b3", "\u03b23, widened interval", EST, {"estimand": "b3", "interval": "widened to 95% coverage in synthetic data"}),
        ("g_wide_later", "Later-exam estimand, widened interval", EST, {"estimand": "later", "interval": "widened to 95% coverage in synthetic data"}),
    ]),
    *block(GRAPE_SENSITIVITY, "phase7/rnfl_simex.csv", GR, "dB/year per 10 \u00b5m", "Correction for an assumed scan error; the true error in GRAPE is unknown", [
        (f"g_simex{n}", f"\u03b2* corrected for a scan error of {e} \u00b5m", EST.replace("estimate", "corrected"), {"error_sd_um": e, "estimand": "beta_star"})
        for n, e in ((1, 1.7), (2, 2.5), (5, 5.0))
    ]),
    *block(SYNTHETIC, "phase7/rnfl_coverage.csv", "240 synthetic data sets on GRAPE visit times", "coverage", _CHECK, [
        ("g_cover", "Coverage of the nominal 95% patient bootstrap interval for \u03b2*", "{coverage:.1%}", {"estimand": "beta_star", "nominal": 0.95}),
    ]),
]  # fmt: skip


def _span(d, measure):
    v = d[d.measure == measure].estimate
    return {"low": v.min(), "high": v.max()}


def _ceiling(d):
    v = d[d["case"] == "cohort_like"].largest_r2
    return {"low": v.min(), "high": v.max()}


# ---- Simulated trials -----------------------------------------------------------------------------

_MIX80 = {"method": "mixed", "target_power": 0.8}
_TF = "phase6b/two_field_screening.csv"
PLAIN_PATIENTS = 910  # randomised without enrichment; a test compares it with claim e_plain


def _effect(design, effect="slowing_30"):
    return {"design": design, "effect": effect}


def _plain_size(d):
    return _only(d, design="none", population="literature", effect="slowing_30", missing="random_10",
                 schedule="even_9_24", course="linear", **_MIX80)  # fmt: skip


def _saving(design):
    """Fewer patients randomised than without enrichment."""

    def compute(d):
        return {"v": 1 - _only(d, **_effect(design), **_MIX80)["patients_randomised"] / PLAIN_PATIENTS}

    return compute, f"design = {design}; 1 minus patients_randomised over {PLAIN_PATIENTS} (claim e_plain)"


def _wrong(d):
    v = [1 - _only(d, **_effect(f"risk_weak_{f}"), **_MIX80)["ratio_one_field"] for f in (25, 50)]
    return {"low": min(v), "high": max(v)}


def _source(name):
    return {"design": "none", "target_power": 0.8, "source": name}


def _flags(d):
    v = d[(d.verdict.str.startswith("FLAGGED"))].type_i_error
    return {"low": v.min(), "high": v.max(), "n": len(v)}


def _settings(d, procedures=("hochberg",)):
    p = d[d.procedure.isin(procedures)]
    flagged = p.verdict.str.startswith("FLAGGED")
    return {"n": int((~flagged).sum()), "all": len(p), "rate": p[flagged].false_claim_rate.max()}


ENRICHMENT = [
    *block(SIMULATION, "phase6b/sample_size.csv", TRIAL, "patients or exams", _HYPOTHETICAL, [
        ("e_plain_arm", "Patients per arm without enrichment, mixed model, 80% power", "{v:,.0f}", (lambda d: {"v": _plain_size(d)["per_arm"]}, "design = none, literature population, 30% slowing, mixed model, 80% power")),
        ("e_plain", "Patients randomised without enrichment", "{v:,.0f}", (lambda d: {"v": 2 * _plain_size(d)["per_arm"]}, "twice the patients per arm of the same row")),
        ("e_plain_exams", "Exams completed without enrichment", "{v:,.0f}", (lambda d: {"v": _plain_size(d)["total_exams_completed"]}, "total_exams_completed of the same row")),
    ]),
    *block(SIMULATION, "phase6b/efficiency.csv", TRIAL, "patients", _HYPOTHETICAL, [
        ("e_const_none", "Patients randomised without enrichment, same benefit in dB for everyone", "{patients_randomised:,.0f}", {"design": "none/constant", "method": "mixed", "target_power": 0.8}),
    ]),
    *block(SIMULATION, _TF, TRIAL, "patients", _HYPOTHETICAL, [
        ("e_w50", "Patients randomised, best 50% on the weak score", "{patients_randomised:,.0f}", _effect("risk_weak_50")),
        ("e_w50_screened", "Patients screened, best 50% on the weak score", "{patients_screened:,.0f}", _effect("risk_weak_50")),
        ("e_w25", "Patients randomised, best 25% on the weak score", "{patients_randomised:,.0f}", _effect("risk_weak_25")),
        ("e_w25_screened", "Patients screened, best 25% on the weak score", "{patients_screened:,.0f}", _effect("risk_weak_25")),
        ("e_n25", "Patients randomised, best 25% on a score without information", "{patients_randomised:,.0f}", _effect("risk_none_25")),
        ("e_n25_screened", "Patients screened, best 25% on a score without information", "{patients_screened:,.0f}", _effect("risk_none_25")),
        ("e_const", "Patients randomised, best 25%, same benefit in dB for everyone", "{patients_randomised:,.0f}", _effect("risk_weak_25/constant", "constant")),
        ("e_w50_fewer", "Fewer patients randomised, best 50%", "{v:.0%}", _saving("risk_weak_50")),
        ("e_w25_fewer", "Fewer patients randomised, best 25%", "{v:.0%}", _saving("risk_weak_25")),
    ], **_MIX80),
    *block(SIMULATION, _TF, TRIAL, "ratio of total exams, screening included, to the trial without enrichment", _HYPOTHETICAL, [
        ("x_w50", "Exams with the best 50% on the weak score", "{ratio_two_fields:.2f}", _effect("risk_weak_50")),
        ("x_w25", "Exams with the best 25% on the weak score", "{ratio_two_fields:.2f}", _effect("risk_weak_25")),
        ("x_n25", "Exams with the best 25% on a score without information", "{ratio_two_fields:.2f}", _effect("risk_none_25")),
        ("x_strong", "Exams with the best 25% on a hypothetical strong score", "{ratio_two_fields:.2f}", _effect("risk_strong_25")),
        ("x_const", "Exams with the best 25% when the benefit is the same for everyone", "{ratio_two_fields:.2f}", _effect("risk_weak_25/constant", "constant")),
        ("x_wrong", "Apparent saving in exams from the superseded count of one screening field", "{low:.0%} to {high:.0%}", (_wrong, "weak score, best 25% and 50%; 1 minus ratio_one_field")),
    ], **_MIX80),
    *block(SIMULATION, "phase6b/uncertainty_sources.csv", TRIAL + ", no enrichment", "patients per arm", _HYPOTHETICAL, [
        ("u_mc", "Range of the sample size from simulation error alone", "{low:,.0f} to {high:,.0f}", _source("Monte Carlo (simulation effort only)")),
        ("u_model", "Range over analysis, noise and population models", "{low:,.0f} to {high:,.0f}", _source("Model (analysis, noise and population structure; range)")),
        ("u_effect", "Central 95% over the assumed treatment effect", "{low:,.0f} to {high:,.0f}", _source("Inputs: treatment effect (closed form, central 95%)")),
        ("u_all", "Central 95% over all inputs together", "{low:,.0f} to {high:,.0f}", _source("Inputs: all together (closed form, central 95%)")),
    ]),
    *block(SIMULATION, "phase6b/type_i_error.csv", "Simulated trials of an inactive drug", "false-positive rate", _HYPOTHETICAL, [
        ("t_flag", "Mixed model when more treated fast progressors leave, across four designs", "{low:.0%} to {high:.0%}", (_flags, "verdict flagged, range of type_i_error")),
    ]),
    *block(SIMULATION, "phase6b/baseline_reuse.csv", TRIAL + ", worst 25% of baseline MTD", "percent or share", _HYPOTHETICAL, [
        ("rtm_reuse", "Error in the control decline when the screening exam is reused as baseline", "{v:.0f}%", (lambda d: {"v": _only(d, design="severity_25", effect="none", analysis="screening_exam_as_baseline")["control_rate_bias_percent"]}, "severity_25, no effect, screening_exam_as_baseline")),
        ("rtm_single", "Single-arm comparisons with screening that wrongly show success", "{rejected_share:.0%}", {"design": "severity_25", "effect": "none", "analysis": "single_arm_screening_to_baseline_change"}),
    ]),
    *block(SIMULATION, "phase6b/schedules.csv", TRIAL, "comparisons", _HYPOTHETICAL, [
        ("sched_ratio", "Size with exams clustered at both ends relative to even exams", "{ratio:.2f} ({low:.2f} to {high:.2f})", {"population": "literature", "effect": "slowing_30", "missing": "random_10", "course": "linear", "exams": 9, **_MIX80}),
        ("sched_good", "Comparisons at 80% power in which clustering needs fewer patients", "{n} of {all}", (lambda d: {"n": int(((d.target_power == 0.8) & (d.verdict == "beneficial")).sum()), "all": int((d.target_power == 0.8).sum())}, "target_power = 0.8, verdict beneficial")),
    ]),
    *block(SIMULATION, "phase6b/endpoint_multiplicity.csv", TRIAL, "settings", _HYPOTHETICAL, [
        ("mult_ok", "Settings in which Hochberg's procedure kept false claims at 5.5% or less", "{n} of {all}", (_settings, "procedure = hochberg, verdict not flagged")),
    ]),
    *block(SIMULATION, "phase6b/two_field_uncertainty.csv", TRIAL, "share of draws", _HYPOTHETICAL, [
        ("x_fewer25", "Draws of all inputs in which the best 25% needs fewer exams", "{share_with_fewer_total_exams:.0%}", {"source": "all together", "fraction": 0.25, "target_power": 0.8}),
        ("x_fewer50", "Draws of all inputs in which the best 50% needs fewer exams", "{share_with_fewer_total_exams:.0%}", {"source": "all together", "fraction": 0.5, "target_power": 0.8}),
    ]),
    *block(SIMULATION, "phase6b/signal_accuracy.csv", TRIAL, "R\u00b2", _HYPOTHETICAL, [
        ("weak_latent", "R\u00b2 of the weak score against true slopes assumed in the trials", "{target_latent_r2:.3f}", {"signal": "weak"}),
    ]),
    *block(SIMULATION, "phase7/enrichment_calibration.csv", TRIAL, "R\u00b2 against true slopes", _HYPOTHETICAL, [
        ("even25", "Accuracy at which selecting the best 25% needs as many exams as no enrichment", "{latent_r2:.0%}", {"slopes": "exponential", "accuracy": "break-even: total exams", "fraction": 0.25}),
        ("even50", "Accuracy at which selecting the best 50% needs as many exams as no enrichment", "{latent_r2:.0%}", {"slopes": "exponential", "accuracy": "break-even: total exams", "fraction": 0.5}),
    ]),
    *block(SIMULATION, "phase7/trial_dropout.csv", "Simulated trials of an inactive drug, 40,000 repeats", "false-positive rate", _HYPOTHETICAL, [
        ("f_obs_two", "Two-stage slopes when more treated patients leave after an observed loss", "{rejected_share:.1%}", _drop("recheck", "observed_10_30", "two_stage")),
        ("f_obs_mixed", "Mixed model, same dropout", "{rejected_share:.1%}", _drop("recheck", "observed_10_30", "mixed")),
        ("f_lat_mixed", "Mixed model when more treated fast progressors leave", "{rejected_share:.1%}", _drop("recheck", "latent_10_30", "mixed")),
        ("f_lat_two", "Two-stage slopes, same dropout", "{rejected_share:.1%}", _drop("recheck", "latent_10_30", "two_stage")),
        ("f_opp_mixed", "Mixed model when fast treated and slow control patients leave", "{rejected_share:.1%}", _drop("recheck", "latent_opposed", "mixed")),
        ("f_opp_two", "Two-stage slopes, same dropout", "{rejected_share:.1%}", _drop("recheck", "latent_opposed", "two_stage")),
        ("f_strong_mixed", "Mixed model with a stronger link to the true rate", "{rejected_share:.1%}", _drop("recheck", "latent_strong", "mixed")),
    ]),
    *block(SIMULATION, "phase7/trial_dropout.csv", "Simulated trials, 30% slowing, 10,000 repeats", "percent of the true effect", _HYPOTHETICAL, [
        ("k_lat_mixed", "Bias of the mixed model, 20% dropout linked to the true rate", "{v:.0f}%", (lambda d: _bias(d, "latent_20", "mixed"), "estimation, latent_20, mixed")),
        ("k_obs_two", "Bias of two-stage slopes, more treated patients leave after an observed loss", "{v:.0f}%", (lambda d: _bias(d, "observed_10_30", "two_stage"), "estimation, observed_10_30, two_stage")),
        ("k_opp_mixed", "Bias of the mixed model, opposite dropout in the two arms", "{v:+.0f}%", (lambda d: _bias(d, "latent_opposed", "mixed"), "estimation, latent_opposed, mixed")),
    ]),
    *block(SIMULATION, "phase7/trial_endpoints.csv", "Simulated trials, effect on MD only", "false-positive rate", _HYPOTHETICAL, [
        ("f_rnfl", "False RNFL effect with the mixed model when dropout depends on the true rate", "{rejected_share:.0%}", {"missing": "latent_20", "endpoint": "RNFL", "method": "mixed"}),
    ]),
]  # fmt: skip


def _bias(d, pattern, method):
    return {"v": _only(d, purpose="estimation", pattern=pattern, method=method)["bias_percent"]}


# ---- Synthetic structure and function --------------------------------------------------------------

_ONE = "1.5 years ahead"
_LEI = "LEI-SFD, 114 synthetic people (162 eyes), few field errors"
_INVENTED = "Invented cohorts of 114 people (162 eyes), 1,000 per setting"
_JOINT = "Synthetic only; no evidence about repeated scans in patients"


def _lei(comparison, variant="reliable"):
    return {
        "variant": variant,
        "change": "none",
        "comparison": comparison,
        "measure": "absolute",
        "visit": "all three",
        "target": _ONE,
    }


def _inv(scenario, measure="absolute", target=_ONE):
    return {
        "scenario": scenario,
        "comparison": "C against B",
        "measure": measure,
        "visit": "all three",
        "target": target,
    }


def _lei_files(d):
    p = d[(d.change == "none") & (d.comparison == "C against B") & (d.measure == "absolute")
          & (d.visit.astype(str) == "all three") & (d.target == _ONE)]  # fmt: skip
    return {"n": int((p.low > 0).sum()), "all": len(p), "high": p.high.max()}


def _checks(d):
    p = d[d.model.isin(["B", "C"]) & d.verdict.isin(["met", "flagged"])]
    p = p[~((p.scenario == "none_other_days") & (p.quantity == "noise_link"))]  # fixed at zero, not estimated
    return {
        "n": int((p.verdict == "met").sum()),
        "all": len(p),
        "flagged": int((p.verdict == "flagged").sum()),
    }


def _link(scenario):
    return {"scenario": scenario, "model": "C", "quantity": "rate_link"}


_FALSE = "false alarms for a rate link, model C"
JOINT = [
    *block(STRUCTURE, "phase4b/dataset.csv", _LEI, "see statement", _JOINT, [
        ("j_people", "Synthetic people in LEI-SFD", "{value:.0f}", {"quantity": "People"}),
        ("j_eyes", "Synthetic eyes in LEI-SFD", "{value:.0f}", {"quantity": "Eyes"}),
        ("j_visits", "Visits per synthetic eye", "{value:.0f}", {"quantity": "Visits per eye"}),
        ("j_corr", "True correlation of field and RNFL rates in LEI-SFD", "{value:.2f}", {"quantity": "True correlation of field and RNFL rates"}),
        ("j_rank", "True rank correlation of field and RNFL rates in LEI-SFD", "{value:.2f}", {"quantity": "True rank correlation of field and RNFL rates"}),
    ]),
    *block(STRUCTURE, "phase4b/lei_gains.csv", _LEI, "dB, mean absolute error", _JOINT, [
        ("j_cb", "Joint model (C) against pooled fields (B), LEI-SFD", GAIN, _lei("C against B")),
        ("j_ba", "Pooled fields (B) against a line per eye (A), LEI-SFD", GAIN, _lei("B against A")),
        ("j_ca", "Joint model (C) against a line per eye (A), LEI-SFD", GAIN, _lei("C against A")),
        ("j_files", "LEI-SFD files whose interval for C against B lies above zero", "{n} of {all}", (_lei_files, "change = none, C against B, absolute, all three visits, 1.5 years ahead; low > 0")),
        ("j_files_high", "Largest upper limit of those intervals", "{high:.3f}", (_lei_files, "same rows, largest high")),
    ]),
    *block(STRUCTURE, "phase4b/gains.csv", _INVENTED, "dB, mean absolute error", _JOINT, [
        ("j_0", "C against B when the rates are not linked", GAIN4, _inv("none")),
        ("j_2", "C against B at a correlation of 0.2", GAIN4, _inv("weak")),
        ("j_4", "C against B at a correlation of 0.4", GAIN4, _inv("moderate")),
        ("j_7", "C against B at a correlation of 0.7", GAIN4, _inv("strong")),
        ("j_shared", "C against B at 0.4 with noise shared by field and scan", GAIN4, _inv("moderate_shared_noise")),
        ("j_lasting", "C against B at 0.4 with shared noise that lasts", GAIN4, _inv("moderate_lasting_noise")),
        ("j_noisy", "C against B at 0.4 with noisy scans", GAIN4, _inv("moderate_noisy_scans")),
        ("j_7_rate", "Lower squared error of the hidden rate at 0.7, percent", "{percent:.0f}%", _inv("strong", "rate_squared")),
        ("j_4_rate", "Lower squared error of the hidden rate at 0.4, percent", "{percent:.0f}%", _inv("moderate", "rate_squared")),
    ]),
    *block(STRUCTURE, "phase4b/zero_link_controls.csv", _INVENTED, "share of cohorts", _JOINT, [
        ("j_controls", "Checks without shared information that were met", "{n} of {all}", (lambda d: {"n": int(((d.control == "no_information") & (d.verdict == "met")).sum()), "all": int((d.control == "no_information").sum())}, "control = no_information, verdict met")),
        ("j_false", "False links with independent noise", "{value:.1%}", {"scenario": "none", "check": _FALSE}),
        ("j_false_lasting", "False links when lasting noise is shared", "{value:.1%}", {"scenario": "none_lasting_noise", "check": _FALSE}),
        ("j_false_ignored", "False links with shared noise that the model ignores", "{value:.1%}", {"scenario": "none_shared_noise", "check": _FALSE + ", noise link ignored"}),
    ]),
    *block(STRUCTURE, "phase4b/recovery.csv", _INVENTED, "correlation or checks", _JOINT, [
        ("j_met", "Recovery checks met", "{n} of {all}", (_checks, "models B and C with a true value; the noise link fixed at zero is left out")),
        ("j_flagged", "Recovery checks flagged", "{flagged}", (_checks, "same rows, verdict flagged")),
        ("j_r2", "Estimated correlation, truth 0.2", "{mean_estimate:.2f}", _link("weak")),
        ("j_r4", "Estimated correlation, truth 0.4", "{mean_estimate:.2f}", _link("moderate")),
        ("j_r7", "Estimated correlation, truth 0.7", "{mean_estimate:.2f}", _link("strong")),
        ("j_r_lasting", "Estimated correlation, truth 0.4, with noise that lasts", "{mean_estimate:.2f}", _link("moderate_lasting")),
        ("j_r_shared", "Estimated correlation, truth 0, with shared noise that lasts", "{mean_estimate:.2f}", _link("none_lasting_noise")),
        ("j_r_range", "Coverage of 95% intervals for the correlation at 0.2, 0.4 and 0.7", "{low:.0%} to {high:.0%}", (lambda d: _cover(d), "model C, rate_link, scenarios weak, moderate, strong")),
    ]),
    *block(STRUCTURE, "phase4b/schedules.csv", _INVENTED, "dB, mean absolute error", _JOINT, [
        ("j_four", "Loss when four fields replace seven, pooled fields", "{v:.3f}", (lambda d: {"v": -_sched(d, "B")}, "moderate, fields_4_scans_7, model B; sign changed")),
        ("j_back", "Part of that loss given back by seven scans at a correlation of 0.4", "{v:.3f}", (lambda d: {"v": _sched(d, "C") - _sched(d, "B")}, "moderate, fields_4_scans_7, model C minus model B")),
    ]),
]  # fmt: skip


def _cover(d):
    p = d[(d.model == "C") & (d.quantity == "rate_link") & d.scenario.isin(["weak", "moderate", "strong"])]
    return {"low": p.coverage95.min(), "high": p.coverage95.max()}


def _sched(d, model):
    row = _only(d, scenario="moderate", schedule="fields_4_scans_7", model=model)
    return row["gain_over_b_with_7_fields"]


# ---- Cohorts and totals ----------------------------------------------------------------------------


def _step(cohort, step, what="patients"):
    return lambda d: {"v": int(_only(d, cohort=cohort, step=step)[what])}


def _flow(ident, statement, cohort, step, what="patients"):
    return (
        ident,
        statement,
        "{v:,}",
        (_step(cohort, step, what), f"cohort = {cohort}, step = {step}, {what}"),
    )


COHORTS = [
    *block(DESIGN, "cohort_flow.csv", "UWHVF, both partitions", "patients, eyes or exams", _DESCRIBES, [
        _flow("f_1", "Record numbers after keeping one per suspected repeated person", "rate", 1),
        _flow("f_2", "Record numbers aged 18 or over", "rate", 2),
        _flow("f_6", "Record numbers with mean baseline MTD at or below \u22122 dB", "rate", 6),
        _flow("f_8", "Rate cohort, record numbers", "rate", 8),
        _flow("f_8_eyes", "Rate cohort, eyes", "rate", 8, "eyes"),
        _flow("f_forecast", "Forecasting cohort, record numbers", "forecast", 8),
        _flow("f_forecast_eyes", "Forecasting cohort, eyes", "forecast", 8, "eyes"),
        _flow("f_risk", "Risk cohort, record numbers", "risk", 8),
        _flow("f_risk_eyes", "Risk cohort, eyes", "risk", 8, "eyes"),
    ]),
    *block(DESIGN, "partition_counts.csv", "UWHVF", "patients, eyes or exams", _DESCRIBES, [
        ("dev_exams", "Exams in the development partition", "{exams:,}", {"cohort": "all exams", "partition": "development"}),
        ("protected_exams", "Exams in the protected partition", "{exams:,}", {"cohort": "all exams", "partition": "protected"}),
    ]),
    *block(SIMULATION, "phase6b/type_i_error.csv", "Simulated trials", "simulated trials of an inactive drug", _HYPOTHETICAL, [
        ("n_null", "Combinations of design and method checked for false positives in Phase 6B", "{n}", _rows("rows")),
    ]),
    *block(SIMULATION, "phase6b/manifest.json", "Simulated trials", "statistical analyses, not unique trials", _HYPOTHETICAL, [
        ("n_6b", "Analyses of simulated trials in Phase 6B, in millions", "{v:.1f} million", (lambda d: {"v": sum(x["replicates"] for x in d["fits"].values()) / 1e6}, "sum of fits.*.replicates")),
        ("n_6b_failed", "Failed analyses in Phase 6B", "{v}", (lambda d: {"v": sum(x["failed"] for x in d["fits"].values())}, "sum of fits.*.failed")),
    ]),
]  # fmt: skip

NEW = [*CONFIRMATORY, *REHEARSED, *BAYES, *RISK, *ROBUST, *ENRICHMENT, *JOINT, *COHORTS]
CLAIMS = [*(_reused(c) for c in evidence.CLAIMS), *NEW]
