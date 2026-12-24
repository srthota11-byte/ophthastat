"""Headline numbers of the integrated report, each read from one committed aggregate table.

``CLAIMS`` says where every number comes from and how it is shown. ``build`` writes them to
``results/report/claims.csv`` for the Quarto documents, which hold no typed results. ``check`` computes
them again and compares, and ``check_document`` looks for them in a finished document.
No raw, processed or protected data are opened here, and nothing is fitted or simulated.
"""

import hashlib
import html
import json
import re
from dataclasses import dataclass, field

import pandas as pd

from . import report_figures
from .access import _git, choose_output
from .config import Project

DEVELOPMENT = "A. Real data, UWHVF: internal development cross-validation"
ASSOCIATION = "B. Real data, GRAPE: observational association"
SYNTHETIC = "C. Synthetic data: estimator verification"
SIMULATION = "D. Simulated trials: hypothetical treatment effect"
DESIGN = "Study design"
KINDS = (DEVELOPMENT, ASSOCIATION, SYNTHETIC, SIMULATION, DESIGN)


class EvidenceError(ValueError):
    """A number has no single source, or does not match it."""


@dataclass(frozen=True)
class Claim:
    id: str
    kind: str
    statement: str
    source: str
    show: str  # a format string for the values below
    where: dict = field(default_factory=dict)  # exactly one row must match
    compute: object = None  # used when the number is a count, range or ratio
    how: str = ""  # says in words what compute does


def _read(project: Project, source: str):
    path = project.production_results / source
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def _one(d: pd.DataFrame, where: dict) -> dict:
    keep = pd.Series(True, index=d.index)
    for column, value in where.items():
        keep &= d[column] == value
    if keep.sum() != 1:
        raise EvidenceError(f"{where} matches {keep.sum()} rows, not one")
    return d[keep].iloc[0].to_dict()


def value_of(project: Project, claim: Claim) -> str:
    try:
        data = _read(project, claim.source)
        values = claim.compute(data) if claim.compute else _one(data, claim.where)
        text = claim.show.format(**values)
    except (KeyError, ValueError, OSError) as error:
        raise EvidenceError(f"{claim.id}: {error}") from error
    if "nan" in text.lower():
        raise EvidenceError(f"{claim.id}: missing value in {claim.source}")
    return re.sub(r"-(?=\d)", "\u2212", text)


def claims_table(project: Project) -> pd.DataFrame:
    rows = []
    for c in CLAIMS:
        how = c.how or ", ".join(f"{k} = {v}" for k, v in c.where.items())
        rows.append((c.id, c.kind, c.statement, value_of(project, c), f"results/{c.source}", how))
    d = pd.DataFrame(rows, columns=["id", "evidence", "statement", "value", "source", "selection"])
    if d.id.duplicated().any():
        raise EvidenceError(f"repeated claim: {d.id[d.id.duplicated()].tolist()}")
    return d


# ---- The claims --------------------------------------------------------------------------------

MAIN = {"task": "min3", "use": "own_eye"}
E1 = {"analysis": "main", "predictor": "rnfl"}
EFFECT = "{estimate:+.3f} ({low:+.3f} to {high:+.3f})"
P2, P4, P6 = "phase2/", "phase4a/", "phase6a/"


def _gain(comparator):
    return {"task": "min3", "model": "M3 own_eye", "comparator": comparator, "loss": "MAE"}


def _between(d, **values):
    return {"low": d.min(), "high": d.max(), "n": len(d), **values}


def _shorter(d, term):
    r = d[(d.term == term) & (d.outcome == "wait for next exam")].iloc[0]
    return {
        "v": 100 * (1 - 1 / r.ratio_estimate),
        "low": 100 * (1 - 1 / r.ratio_low),
        "high": 100 * (1 - 1 / r.ratio_high),
    }


def _dataset(name, what):
    return lambda d: {"v": int(d.loc[d.dataset == name, what].iloc[0])}


def _partition(cohort, partition, what):
    return lambda d: {"v": int(d.loc[(d.cohort == cohort) & (d.partition == partition), what].iloc[0])}


def _mean_md_methods(d):
    return d[d.method.isin(["two_stage", "mixed"])]


def _size(scenario, method="mixed", power=0.8, column="per_arm"):
    where = {"scenario": scenario, "method": method, "target_power": power}
    return where


SIZE = "{per_arm:,.0f} ({per_arm_low:,.0f} to {per_arm_high:,.0f})"


def _count(d, column, wanted=True):
    return {"yes": int((d[column] == wanted).sum()), "all": len(d)}


def _uwhvf_sizes(d):
    named = ["uwhvf", "uwhvf_clustered", "uwhvf_structure", "uwhvf_two_eyes"]
    part = d[d.scenario.isin(named[:2]) & (d.method == "mixed") & (d.target_power == 0.8)]
    return _between(part.per_arm)


_D, _A, _S, _T, _P = DEVELOPMENT, ASSOCIATION, SYNTHETIC, SIMULATION, DESIGN

CLAIMS = [
    # Data and design
    Claim("uw_records", _P, "UWHVF record numbers", "counts.csv", "{v:,}", compute=_dataset("uwhvf", "patients"), how="dataset = uwhvf, patients"),
    Claim("uw_eyes", _P, "UWHVF eyes", "counts.csv", "{v:,}", compute=_dataset("uwhvf", "eyes"), how="dataset = uwhvf, eyes"),
    Claim("uw_exams", _P, "UWHVF exams", "counts.csv", "{v:,}", compute=_dataset("uwhvf", "exams"), how="dataset = uwhvf, exams"),
    Claim("gr_patients", _P, "GRAPE patients with follow-up", "counts.csv", "{v:,}", compute=_dataset("grape", "patients"), how="dataset = grape, patients"),
    Claim("gr_eyes", _P, "GRAPE eyes with follow-up", "counts.csv", "{v:,}", compute=_dataset("grape", "eyes"), how="dataset = grape, eyes"),
    Claim("gr_exams", _P, "GRAPE exams", "counts.csv", "{v:,}", compute=_dataset("grape", "exams"), how="dataset = grape, exams"),
    Claim("uw_pairs", _P, "Suspected repeated people in UWHVF", "cohort_flow.csv", "{patients_removed:.0f}", {"cohort": "rate", "step": 1}),
    Claim("dev_records", _P, "UWHVF record numbers in development", "partition_counts.csv", "{v:,}", compute=_partition("all exams", "development", "patients"), how="all exams, development"),
    Claim("protected_records", _P, "UWHVF record numbers in the protected partition", "partition_counts.csv", "{v:,}", compute=_partition("all exams", "protected", "patients"), how="all exams, protected"),
    Claim("train_patients", _P, "Patients that train the models", "phase2/cohorts.csv", "{patients:,.0f}", {"data": "training exams (rate cohort)"}),
    Claim("train_eyes", _P, "Eyes that train the models", "phase2/cohorts.csv", "{eyes:,.0f}", {"data": "training exams (rate cohort)"}),
    Claim("train_exams", _P, "Exams that train the models", "phase2/cohorts.csv", "{exams:,.0f}", {"data": "training exams (rate cohort)"}),
    Claim("cv_patients", _P, "Patients with a scored forecast", "phase2/cohorts.csv", "{patients:,.0f}", {"data": "min3"}),
    Claim("cv_eyes", _P, "Eyes with a scored forecast", "phase2/cohorts.csv", "{eyes:,.0f}", {"data": "min3"}),
    Claim("protected_forecast", _P, "Protected patients reserved for H1", "partition_counts.csv", "{v:,}", compute=_partition("forecast", "protected", "patients"), how="forecast, protected"),
    # A. Forecasting
    *[
        Claim(f"mae_{m.lower()}", _D, f"Mean absolute error of {m} (dB)", P2 + "cv_performance.csv", "{mae:.2f} ({mae_low:.2f} to {mae_high:.2f})", {**MAIN, "model": m})
        for m in ("M0", "M1", "M2", "M3", "M7")
    ],
    *[
        Claim(f"mae_{m.lower()}_only", _D, f"Mean absolute error of {m} (dB), point estimate", P2 + "cv_performance.csv", "{mae:.2f}", {**MAIN, "model": m})
        for m in ("M0", "M1", "M2", "M3")
    ],
    Claim("mae_population", _D, "Error of M3 without the eye's own history (dB)", P2 + "cv_performance.csv", "{mae:.2f}", {"task": "min3", "use": "population", "model": "M3"}),
    Claim("bias_m0", _D, "Mean error of M0, predicted minus observed (dB)", P2 + "cv_performance.csv", "{bias:+.2f}", {**MAIN, "model": "M0"}),
    Claim("bias_m3", _D, "Mean error of M3, predicted minus observed (dB)", P2 + "cv_performance.csv", "{bias:+.2f}", {**MAIN, "model": "M3"}),
    Claim("cover_m3", _D, "Coverage of M3's 95% prediction interval", P2 + "cv_performance.csv", "{v:.1f}%", compute=lambda d: {"v": 100 * _one(d, {**MAIN, "model": "M3"})["coverage95"]}, how="task = min3, use = own_eye, model = M3, coverage95"),
    Claim("cover_m3_damaged", _D, "Lowest coverage of M3's 95% interval among baseline MTD groups worse than \u22126 dB", P2 + "cv_subgroups.csv", "{v:.0f}%", compute=lambda d: {"v": 100 * d[(d.by == "baseline MTD (dB)") & (d.model == "M3") & (d.use == "own_eye") & d.group.isin(["-40 to -12", "-12 to -6"])].coverage95.min()}, how="baseline MTD groups below \u22126 dB, M3 own_eye, smallest coverage95"),
    Claim("gain_m0", _D, "Gain of M3 over the mean of the eye's history, M0 (dB)", P2 + "cv_differences.csv", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", _gain("M0 own_eye")),
    Claim("gain_m0_only", _D, "Gain of M3 over M0 (dB), point estimate", P2 + "cv_differences.csv", "{gain:.3f}", _gain("M0 own_eye")),
    Claim("gain_m1", _D, "Gain of M3 over a separate line per eye, M1 (dB)", P2 + "cv_differences.csv", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", _gain("M1 own_eye")),
    Claim("gain_m1_only", _D, "Gain of M3 over M1 (dB), point estimate", P2 + "cv_differences.csv", "{gain:.2f}", _gain("M1 own_eye")),
    Claim("gain_m2", _D, "Gain of M3 over a common slope, M2 (dB)", P2 + "cv_differences.csv", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", _gain("M2 own_eye")),
    Claim("gain_m7", _D, "Gain of M3 over curved time, M7 (dB)", P2 + "cv_differences.csv", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", _gain("M7 own_eye")),
    Claim("gain_other_eye", _D, "Gain from adding the other eye's exams (dB)", P2 + "cv_differences.csv", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", {"task": "min3", "model": "M3 both_eyes", "comparator": "M3 own_eye", "loss": "MAE"}),
    Claim("gain_m0_repeats", _D, "Gain over M0 across five fold assignments (dB)", P2 + "cv_repeats_and_linked.csv", "{low:.3f} to {high:.3f}", compute=lambda d: _between(d[(d.variant == "main") & (d.model == "M0")].m3_gain), how="variant = main, model = M0, smallest and largest m3_gain"),
    Claim("gain_m0_unlinked", _D, "Gain over M0 without any suspected repeated record number (dB)", P2 + "cv_repeats_and_linked.csv", "{m3_gain:.3f}", {"variant": "linked_removed", "model": "M0"}),
    Claim("older_m1", _D, "Gain of M1 from 5 exams and not 3, same target (dB)", P2 + "cv_older_exams.csv", "{gain:.2f} ({gain_low:.2f} to {gain_high:.2f})", {"model": "M1", "comparison": "last 5 exams instead of last 3"}),
    Claim("older_m3", _D, "Gain of M3 from 5 exams and not 3, same target (dB)", P2 + "cv_older_exams.csv", "{gain:.3f} ({gain_low:.3f} to {gain_high:.3f})", {"model": "M3", "comparison": "last 5 exams instead of last 3"}),
    Claim("h1_power", _D, "Power to show both parts of H1 if each true gain is 0.10 dB, unadjusted", P2 + "h1_power.csv", "{low:.0f}% to {high:.0f}%", compute=lambda d: _between(100 * d[(d.assumption == "true gain 0.10 dB in both") & (d.threshold == "unadjusted")].joint_power_H1), how="true gain 0.10 dB in both, unadjusted, both methods"),
    Claim("h1_power_strict", _D, "Power to show both parts of H1 if each true gain is 0.10 dB, at the strictest Holm step", P2 + "h1_power.csv", "{low:.0f}% to {high:.0f}%", compute=lambda d: _between(100 * d[(d.assumption == "true gain 0.10 dB in both") & (d.threshold == "holm_strictest_step")].joint_power_H1), how="true gain 0.10 dB in both, strictest Holm step, both methods"),
    Claim("h1_power_seen", _D, "Joint power if the gains seen in development are true (optimistic)", P2 + "h1_power.csv", "{low:.0f}% to {high:.0f}%", compute=lambda d: _between(100 * d[d.assumption == "gains as estimated (optimistic)"].joint_power_H1), how="gains as estimated, all thresholds and methods"),
    Claim("slope_mean", _D, "Mean slope of the development population (dB/year)", P2 + "trial_simulation_parameters.json", "{estimate:.3f} ({low:.3f} to {high:.3f})", compute=lambda d: d["parameters"]["slope_db_per_year"], how="parameters, slope_db_per_year"),
    Claim("residual_sd", _D, "Residual SD of M3 (dB)", P2 + "trial_simulation_parameters.json", "{estimate:.2f} ({low:.2f} to {high:.2f})", compute=lambda d: d["parameters"]["residual_sd"], how="parameters, residual_sd"),
    Claim("noise_mild", _D, "Residual SD in the mildest group (dB)", P2 + "residual_checks.csv", "{residual_sd:.2f}", {"by": "fitted level (dB)", "group": "-3 to 10"}),
    Claim("noise_severe", _D, "Residual SD between \u221224 and \u221218 dB (dB)", P2 + "residual_checks.csv", "{residual_sd:.2f}", {"by": "fitted level (dB)", "group": "-24 to -18"}),
    Claim("kurtosis_uw", _D, "Excess kurtosis of M3's residuals", P2 + "distribution_shapes.csv", "{excess_kurtosis:.1f}", {"quantity": "residuals"}),
    Claim("same_day", _D, "Rank correlation of the two eyes' residuals on one day", P2 + "residual_links.csv", "{observed_spearman:.2f}", {"link": "two eyes, same day"}),
    Claim("same_day_expected", _D, "Rank correlation of the two eyes' residuals on one day, if M3 were true", P2 + "residual_links.csv", "{expected_if_m3_true:.2f}", {"link": "two eyes, same day"}),
    Claim("timing_drop", _D, "How much shorter the wait is after a field 5 dB worse than the one before", P2 + "visit_timing_model.csv", "{v:.0f}% ({low:.0f}% to {high:.0f}%)", compute=lambda d: _shorter(d, "last_change"), how="1 minus 1/ratio for last_change, wait for next exam"),
    Claim("timing_level", _D, "How much shorter the wait is at a level 5 dB worse", P2 + "visit_timing_model.csv", "{v:.0f}% ({low:.0f}% to {high:.0f}%)", compute=lambda d: _shorter(d, "last_mtd"), how="1 minus 1/ratio for last_mtd, wait for next exam"),
    *[
        Claim(f"reliability_{k}", _D, f"Median reliability of an eye's slope, {label} of follow-up", P2 + "slope_reliability_observed.csv", "{v:.0f}%", compute=lambda d, g=group: {"v": 100 * _one(d, {"by": "years", "group": g})["median_reliability"]}, how=f"by = years, group = {group}, median_reliability")
        for k, group, label in (("1", "1-2", "1 to 2 years"), ("2", "2-3", "2 to 3 years"), ("3", "3-5", "3 to 5 years"), ("5", "5-8", "5 to 8 years"), ("8", ">8", "over 8 years"))
    ],
    Claim("split_half", _D, "Rank correlation of slopes from odd and even exams, 6 or more exams", P2 + "slope_half_agreement.csv", "{spearman:.2f} ({low:.2f} to {high:.2f})", {"minimum_exams": 6}),
    # B. GRAPE
    Claim("e1_patients", _A, "Patients in the main RNFL analysis", P4 + "estimates.csv", "{patients}", {**E1, "estimand": "beta_star"}),
    Claim("e1_eyes", _A, "Eyes in the main RNFL analysis", P4 + "estimates.csv", "{eyes}", {**E1, "estimand": "beta_star"}),
    Claim("e1_exams", _A, "Exams in the main RNFL analysis", P4 + "estimates.csv", "{exams:,}", {**E1, "estimand": "beta_star"}),
    Claim("e1_resamples", _A, "Patient resamples in the main RNFL analysis", P4 + "estimates.csv", "{resamples:,}", {**E1, "estimand": "beta_star"}),
    Claim("e1_followup", _A, "Median follow-up (years)", P4 + "characteristics.csv", "{median:.1f}", {"group": "main cohort", "measure": "follow-up (years)"}),
    Claim("e1_age", _A, "Mean age (years)", P4 + "characteristics.csv", "{mean:.0f}", {"group": "main cohort", "measure": "age (years)"}),
    Claim("beta_star", _A, "RNFL association at equal true baseline sensitivity, primary (dB/year per 10 \u00b5m)", P4 + "estimates.csv", EFFECT, {**E1, "estimand": "beta_star"}),
    Claim("beta_star_only", _A, "RNFL association at equal true baseline sensitivity, point estimate", P4 + "estimates.csv", "{estimate:+.3f}", {**E1, "estimand": "beta_star"}),
    Claim("b3", _A, "RNFL association at equal age and IOP only (dB/year per 10 \u00b5m)", P4 + "estimates.csv", EFFECT, {**E1, "estimand": "b3"}),
    Claim("later", _A, "RNFL association in later exams at equal observed baseline sensitivity (dB/year per 10 \u00b5m)", P4 + "estimates.csv", EFFECT, {**E1, "estimand": "later"}),
    Claim("later_only", _A, "RNFL association in later exams, point estimate", P4 + "estimates.csv", "{estimate:+.3f}", {**E1, "estimand": "later"}),
    Claim("unadjusted", _A, "RNFL association without any adjustment (dB/year per 10 \u00b5m)", P4 + "estimates.csv", EFFECT, {**E1, "estimand": "unadjusted"}),
    Claim("beta_star_se", _A, "Bootstrap standard error of the primary estimate", P4 + "estimates.csv", "{bootstrap_se:.3f}", {**E1, "estimand": "beta_star"}),
    Claim("singular_star", _A, "Singular bootstrap refits, primary estimate", P4 + "bootstrap_stability.csv", "{v:.1f}%", compute=lambda d: {"v": 100 * _one(d, {"analysis": "main", "model": "all exams"})["singular"]}, how="analysis = main, model = all exams, singular"),
    Claim("singular_later", _A, "Singular bootstrap refits, later-exams estimate", P4 + "bootstrap_stability.csv", "{v:.1f}%", compute=lambda d: {"v": 100 * _one(d, {"analysis": "main", "model": "later exams"})["singular"]}, how="analysis = main, model = later exams, singular"),
    Claim("adjust_gap", _A, "Difference between the two baseline-adjusted estimates", P4 + "adjustment_agreement.csv", "{difference:.3f}", {**E1}),
    Claim("structure_function", _A, "Correlation of baseline RNFL and baseline mean sensitivity", P4 + "baseline_structure_function.csv", "{correlation_with_baseline_mean_sensitivity:.2f}", {"with": "RNFL, one value per eye"}),
    Claim("b1", _A, "Difference in baseline sensitivity for 10 \u00b5m of RNFL (dB)", P4 + "model_parameters.csv", "{estimate:.1f}", {"analysis": "main", "model": "all exams", "kind": "fixed effect", "term": "rnfl"}),
    Claim("floor_star", _A, "Primary estimate in eyes with RNFL above 60 \u00b5m", P4 + "estimates.csv", EFFECT, {"analysis": "above_floor", "predictor": "rnfl", "estimand": "beta_star"}),
    Claim("floor_eyes", _A, "Eyes with RNFL above 60 \u00b5m", P4 + "estimates.csv", "{eyes}", {"analysis": "above_floor", "predictor": "rnfl", "estimand": "beta_star"}),
    Claim("mi_star", _A, "Primary estimate with missing RNFL imputed", P4 + "imputation.csv", EFFECT, {"estimand": "beta_star"}),
    Claim("missing_eyes", _A, "Open-angle eyes without baseline RNFL", P4 + "cohort_flow.csv", "{eyes}", {"step": "of these, no baseline RNFL (left out of E1)"}),
    Claim("loo_star", _A, "Range of the primary estimate when any one patient is left out", P4 + "diagnostic_influence.csv", "{lowest:.3f} to {highest:.3f}", {"estimand": "beta_star"}),
    Claim("kurtosis_gr", _A, "Excess kurtosis of residuals in GRAPE", P4 + "diagnostic_shape.csv", "{excess_kurtosis:.1f}", {"quantity": "residuals"}),
    Claim("cct_star", _A, "Corneal thickness, exploratory (dB/year per 30 \u00b5m)", P4 + "estimates.csv", EFFECT, {"analysis": "e2_all_open_angle", "predictor": "cct", "estimand": "beta_star"}),
    Claim("iop_star", _A, "IOP, exploratory (dB/year per 5 mmHg)", P4 + "estimates.csv", EFFECT, {"analysis": "e2_all_open_angle", "predictor": "iop", "estimand": "beta_star"}),
    # C. Synthetic verification
    Claim("p2_failed", _S, "Failed fits in the synthetic check of the forecasting models", P2 + "simulation_recovery.csv", "{failed} of {all:,}", compute=lambda d: {"failed": int(d.failed_fits.sum()), "all": int(d.replicates.sum())}, how="failed_fits and replicates, summed over scenarios"),
    Claim("p2_scenarios", _S, "Scenarios within both limits for the mean slope", P2 + "simulation_recovery.csv", "{yes} of {all}", compute=lambda d: {"yes": int((d.bias_within_2_mcse & d.coverage_93_to_97).sum()), "all": len(d)}, how="bias_within_2_mcse and coverage_93_to_97"),
    Claim("p2_simplified", _S, "Largest share of fits that had to be simplified", P2 + "simulation_recovery.csv", "{v:.0f}%", compute=lambda d: {"v": 100 * d.simplified.max()}, how="largest value of simplified"),
    Claim("p2_slope_cover", _S, "Lowest coverage of intervals for one eye's true slope", P2 + "simulation_recovery.csv", "{v:.0f}%", compute=lambda d: {"v": 100 * d.conditional_slope_coverage.min()}, how="smallest value of conditional_slope_coverage"),
    Claim("fast_true", _S, "True mean slope of the fastest 5% of synthetic eyes (dB/year)", P2 + "simulation_slope_shrinkage.csv", "{true_mean:.2f}", {"scenario": "base", "group": "fastest 5% by true slope"}),
    Claim("fast_model", _S, "Mean slope M3 gives to the same eyes (dB/year)", P2 + "simulation_slope_shrinkage.csv", "{model_mean:.2f}", {"scenario": "base", "group": "fastest 5% by true slope"}),
    Claim("recovery_plan", _S, "Bias of the original estimator in the acceptance scenario (dB/year per 10 \u00b5m)", P4 + "validation_recovery.csv", "{bias:+.4f}", {"scenario": "confounded", "estimand": "beta_star", "structure": "plan"}),
    Claim("recovery_plan_mcse", _S, "Bias of the original estimator in the acceptance scenario, in Monte Carlo standard errors", P4 + "validation_recovery.csv", "{bias_in_mcse:.1f}", {"scenario": "confounded", "estimand": "beta_star", "structure": "plan"}),
    Claim("recovery_full", _S, "Bias of the amended estimator in the acceptance scenario (dB/year per 10 \u00b5m)", P4 + "validation_recovery.csv", "{bias:+.4f}", {"scenario": "confounded", "estimand": "beta_star", "structure": "full"}),
    Claim("recovery_full_mcse", _S, "Bias of the amended estimator in the acceptance scenario, in Monte Carlo standard errors", P4 + "validation_recovery.csv", "{bias_in_mcse:.1f}", {"scenario": "confounded", "estimand": "beta_star", "structure": "full"}),
    Claim("recovery_replicates", _S, "Synthetic data sets in the acceptance scenario", P4 + "validation_recovery.csv", "{replicates:,}", {"scenario": "confounded", "estimand": "beta_star", "structure": "full"}),
    Claim("recovery_simplified", _S, "Share of those data sets in which the original order simplified the model", P4 + "validation_recovery.csv", "{v:.0f}%", compute=lambda d: {"v": 100 * _one(d, {"scenario": "confounded", "estimand": "beta_star", "structure": "plan"})["simplified"]}, how="confounded, beta_star, plan, simplified"),
    Claim("cover_star", _S, "Coverage of the primary estimate's 95% bootstrap interval", P4 + "validation_bootstrap.csv", "{low:.1f}% and {high:.1f}%", compute=lambda d: _between(100 * d[d.estimand == "beta_star"].coverage), how="estimand = beta_star, both scenarios, coverage"),
    Claim("cover_b3", _S, "Coverage of the 95% interval for b3", P4 + "validation_bootstrap.csv", "{low:.1f}% and {high:.1f}%", compute=lambda d: _between(100 * d[d.estimand == "b3"].coverage), how="estimand = b3, both scenarios, coverage"),
    Claim("cover_later", _S, "Coverage of the 95% interval for the later-exams estimate", P4 + "validation_bootstrap.csv", "{low:.1f}% and {high:.1f}%", compute=lambda d: _between(100 * d[d.estimand == "later"].coverage), how="estimand = later, both scenarios, coverage"),
    Claim("cover_replicates", _S, "Synthetic data sets in each coverage check", P4 + "validation_bootstrap.csv", "{low}", compute=lambda d: _between(d.replicates), how="replicates"),
    Claim("post_hoc_bias", _S, "Largest bias of the primary estimate in the post hoc GRAPE-like check (dB/year per 10 \u00b5m)", P4 + "validation_post_hoc.csv", "{v:.3f}", compute=lambda d: {"v": d[(d.estimand == "beta_star") & (d.structure == "full")].bias.abs().max()}, how="beta_star, full structure, largest absolute bias"),
    Claim("closed_form", _S, "Comparisons of simulated and closed-form power within 3 Monte Carlo standard errors", P6 + "closed_form_power.csv", "{yes} of {all}", compute=lambda d: _count(d, "within_3_mcse"), how="within_3_mcse"),
    Claim("lme4_match", _S, "Synthetic trials in which the batched mixed model equals lme4", P6 + "mixed_model_reference.csv", "{yes} of {all}", compute=lambda d: _count(d, "agrees"), how="agrees"),
    Claim("recovery_sim", _S, "Generated quantities within 3 Monte Carlo standard errors of their setting", P6 + "recovery.csv", "{yes} of {all}", compute=lambda d: _count(d, "within_3_mcse"), how="within_3_mcse"),
    Claim("proudfoot", _S, "Published detectable differences reproduced (one publication)", P6 + "published_proudfoot.csv", "{yes} of {all}", compute=lambda d: _count(d[d.what == "detectable difference"], "agrees_after_rounding"), how="what = detectable difference, agrees_after_rounding"),
    Claim("registry", _S, "Computed size of a registered trial for 1, 2 or 3 fields per visit (published: 180 per arm)", P6 + "published_registry_design.csv", "{a:.0f}, {b:.0f} or {c:.0f}", compute=lambda d: dict(zip("abc", d.sort_values("assumed_tests_per_visit").computed_per_arm, strict=True)), how="computed_per_arm"),
    Claim("type_i_range", _S, "Type I error of both slope methods over all designs", P6 + "type_i_error.csv", "{low:.1f}% to {high:.1f}%", compute=lambda d: _between(100 * _mean_md_methods(d).type_i_error), how="methods two_stage and mixed, smallest and largest type_i_error"),
    Claim("type_i_exception", _S, "Type I error of the one check outside 4.5% to 5.5%, first run", P6 + "type_i_error.csv", "{v:.2f}%", compute=lambda d: {"v": 100 * d[d.verdict == "outside once, not confirmed"].type_i_error.item()}, how="verdict = outside once, not confirmed"),
    Claim("type_i_recheck", _S, "Type I error of that check when repeated with new trials", P6 + "type_i_error.csv", "{v:.2f}%", compute=lambda d: {"v": 100 * d[d.verdict == "outside once, not confirmed"].recheck_error.item()}, how="verdict = outside once, not confirmed, recheck_error"),
    Claim("type_i_replicates", _S, "Null trials in each first check of Type I error", P6 + "type_i_error.csv", "{low:,}", compute=lambda d: _between(d.replicates), how="replicates"),
    Claim("type_i_recheck_replicates", _S, "New null trials in the repeat", P6 + "type_i_error.csv", "{v:,.0f}", compute=lambda d: {"v": d[d.verdict == "outside once, not confirmed"].recheck_replicates.item()}, how="verdict = outside once, not confirmed, recheck_replicates"),
    Claim("type_i_wrong", _S, "Type I error when eyes are counted as patients", P6 + "type_i_error.csv", "{low:.1f}% and {high:.1f}%", compute=lambda d: _between(100 * d[d.method == "eyes_as_patients"].type_i_error), how="method = eyes_as_patients"),
    Claim("type_i_base", _S, "Type I error in the base case, three methods, 40,000 separate null trials", P6 + "type_i_error.csv", "{low:.1f}% to {high:.1f}%", compute=lambda d: _between(100 * d[(d.scenario == "base") & d.method.isin(["mixed", "two_stage", "event"])].recheck_error), how="scenario = base, three valid methods, recheck_error"),
    # D. Trials
    Claim("analyses", _T, "Statistical analyses of simulated trials (not patients, and not distinct trials)", P6 + "manifest.json", "{v:.2f} million", compute=lambda d: {"v": sum(f["replicates"] for f in d["fits"].values()) / 1e6}, how="fits, replicates summed over three stages"),
    Claim("analyses_failed", _T, "Failed fits among them", P6 + "manifest.json", "{v}", compute=lambda d: {"v": sum(f["failed"] for f in d["fits"].values())}, how="fits, failed summed"),
    Claim("analyses_singular", _T, "Fits with a slope variance of zero among them", P6 + "manifest.json", "{v:,}", compute=lambda d: {"v": sum(f["singular"] for f in d["fits"].values())}, how="fits, singular summed"),
    Claim("designs", _T, "Trial designs simulated", P6 + "scenarios.csv", "{n}", compute=lambda d: {"n": d.scenario.nunique()}, how="number of scenarios"),
    Claim("no_size", _T, "Combinations of design, method and power that need more patients than were simulated", P6 + "sample_size.csv", "{n} of {all}", compute=lambda d: {"n": int(d.per_arm.isna().sum()), "all": len(d)}, how="per_arm is empty"),
    Claim("size_checks", _T, "Sample sizes confirmed at 80% power by new trials", P6 + "sample_size_checks.csv", "{yes} of {all}", compute=lambda d: _count(d, "within_3_mcse"), how="within_3_mcse"),
    Claim("size_base", _T, "Patients per arm, base case, mixed model", P6 + "sample_size.csv", SIZE, _size("base")),
    Claim("size_base_only", _T, "Patients per arm, base case, mixed model, point estimate", P6 + "sample_size.csv", "{per_arm:,.0f}", _size("base")),
    Claim("size_base_two_stage", _T, "Patients per arm, base case, two-stage slopes", P6 + "sample_size.csv", SIZE, _size("base", "two_stage")),
    Claim("size_base_event", _T, "Patients per arm, base case, event endpoint", P6 + "sample_size.csv", SIZE, _size("base", "event")),
    Claim("size_20", _T, "Patients per arm for 20% slowing, mixed model", P6 + "sample_size.csv", SIZE, _size("effect_20")),
    Claim("size_50", _T, "Patients per arm for 50% slowing, mixed model", P6 + "sample_size.csv", SIZE, _size("effect_50")),
    Claim("size_150", _T, "Patients per arm at 1.50 dB noise, mixed model", P6 + "sample_size.csv", SIZE, _size("noise_150")),
    Claim("size_197", _T, "Patients per arm at 1.97 dB noise, mixed model", P6 + "sample_size.csv", SIZE, _size("noise_197")),
    Claim("size_197_only", _T, "Patients per arm at 1.97 dB noise, mixed model, point estimate", P6 + "sample_size.csv", "{per_arm:,.0f}", _size("noise_197")),
    Claim("size_clustered", _T, "Patients per arm with 9 clustered exams, mixed model", P6 + "sample_size.csv", SIZE, _size("visits_clustered_9_24")),
    Claim("size_clustered_only", _T, "Patients per arm with 9 clustered exams, mixed model, point estimate", P6 + "sample_size.csv", "{per_arm:,.0f}", _size("visits_clustered_9_24")),
    *[
        Claim(f"{k}_{what}", _T, f"{text}, {name}", P6 + "sample_size.csv", f"{{{column}:,.0f}}", _size(s))
        for k, s, name in (("base", "base", "9 even exams"), ("five", "visits_clustered_5_24", "5 clustered exams"), ("ukgts", "visits_ukgts", "16 exams, UKGTS timing"), ("nine", "visits_clustered_9_24", "9 clustered exams"))
        for what, column, text in (("total", "total_randomised", "Patients in both arms"), ("exams", "planned_exams", "Planned exams"))
    ],
    Claim("size_uwhvf", _T, "Patients per arm with UWHVF-informed parameters, mixed model, clustered and even exams", P6 + "sample_size.csv", "{low:,.0f} to {high:,.0f}", compute=_uwhvf_sizes, how="uwhvf and uwhvf_clustered, mixed, 80% power"),
    *[
        Claim(f"{k}_{m}", _T, f"{text}, {name}", P6 + "estimation.csv", show, compute=lambda d, s=s, m=m, c=c, f=f: {"v": f * _one(d, {"scenario": s, "method": m})[c]}, how=f"scenario = {s}, method = {m}, {c}")
        for k, s, text, c, f, show in (
            ("drop10", "missing_latent_10", "Bias with 10% dropout, more in true fast progressors", "bias_percent", 1, "{v:.1f}%"),
            ("drop20", "missing_latent_20", "Bias with 20% dropout, more in true fast progressors", "bias_percent", 1, "{v:.1f}%"),
            ("cover10", "missing_latent_10", "Coverage with 10% dropout, more in true fast progressors", "coverage", 100, "{v:.1f}%"),
            ("cover20", "missing_latent_20", "Coverage with 20% dropout, more in true fast progressors", "coverage", 100, "{v:.1f}%"),
            ("dropseen", "missing_observed_20", "Bias with 20% dropout, more after observed worsening", "bias_percent", 1, "{v:+.1f}%"),
            ("droprandom", "missing_random_20", "Bias with 20% random dropout", "bias_percent", 1, "{v:+.1f}%"),
        )
        for m, name in (("mixed", "mixed model"), ("two_stage", "two-stage slopes"))
    ],
    Claim("size_latent", _T, "Patients per arm with 20% dropout, more in true fast progressors, mixed model", P6 + "sample_size.csv", SIZE, _size("missing_latent_20")),
    *[
        Claim(f"sf_{m}", _T, f"Power at 400 per arm, both endpoints slowed, rates correlated 0.75: {name}", P6 + "estimation.csv", "{v:.0f}%", compute=lambda d, m=m: {"v": 100 * _one(d, {"scenario": "sf_equal", "method": m})["power"]}, how=f"scenario = sf_equal, method = {m}, power")
        for m, name in (("md", "MD alone"), ("rnfl", "RNFL alone"), ("hochberg", "at least one, Hochberg"))
    ],
]  # fmt: skip


# ---- The consolidated table --------------------------------------------------------------------

EVIDENCE = [
    # question, dataset, sample, method, result, uncertainty, validation, limitation
    (DEVELOPMENT, "How well can a later field be forecast?", "UWHVF, development partition",
     "{cv_patients} patients, {cv_eyes} eyes; models trained on {train_exams} exams",
     "Nested linear mixed model (M3) against the mean of the eye's history (M0) and a line per eye (M1)",
     "Error {mae_m3_only} dB; gain {gain_m0_only} dB over M0 and {gain_m1_only} dB over M1",
     "95% intervals: {gain_m0} and {gain_m1}; 10,000 patient resamples",
     "Development cross-validation, 10 folds of patients. Protected test unopened",
     "Gain over M0 is below the 0.10 dB reference. No diagnosis or treatment recorded"),
    (DEVELOPMENT, "How reliable is one eye's slope?", "UWHVF, development partition",
     "{train_patients} patients, {train_eyes} eyes",
     "Reliability implied by M3",
     "{reliability_2} at 2 to 3 years; {reliability_8} beyond 8 years",
     "Model-based medians; no interval. Slopes from odd and even exams correlate {split_half}",
     "Development estimate. True slopes are never observed",
     "Depends on noise assumptions that fail"),
    (ASSOCIATION, "Is thinner baseline RNFL associated with faster later loss?", "GRAPE, open-angle eyes",
     "{e1_patients} patients, {e1_eyes} eyes, {e1_exams} exams",
     "Mixed model; three estimands that differ in how baseline sensitivity is held fixed",
     "{beta_star_only} (equal true baseline); {later_only} (equal observed baseline) dB/year per 10 \u00b5m",
     "95% intervals: {beta_star}; {later}. Without baseline adjustment: {b3}",
     "Observational association in one dataset; no replication",
     "Unstable: {singular_star} and {singular_later} of refits singular. RNFL measured once. Not causal"),
    (SYNTHETIC, "Does the RNFL estimator recover a known answer?", "Synthetic outcomes on GRAPE visit times",
     "{recovery_replicates} data sets in the acceptance scenario",
     "Original and amended model structure",
     "Bias {recovery_plan} (original, failed) and {recovery_full} (amended, passed)",
     "{recovery_plan_mcse} and {recovery_full_mcse} Monte Carlo standard errors",
     "Synthetic verification. Estimator amended before real outcomes were fitted",
     "Interval coverage {cover_star}, below 95%"),
    (SYNTHETIC, "Does the trial simulator control false positives?", "Simulated null trials",
     "{type_i_replicates} trials for each design and method",
     "Mixed model and two-stage slopes",
     "Type I error {type_i_range}",
     "One other check at {type_i_exception}; {type_i_recheck} when repeated",
     "Synthetic verification; {closed_form} closed forms and {proudfoot} published differences matched",
     "Published match covers one paper. Unequal dropout between arms not tested"),
    (SIMULATION, "How many patients would a trial need?", "Simulated trials, literature-based parameters",
     "{analyses} analyses of simulated trials",
     "Mixed model, 80% power, hypothetical 30% slowing over 24 months",
     "{size_base_only} per arm at 0.94 dB noise; {size_197_only} at 1.97 dB",
     "Simulation error only: {size_base}; {size_197}",
     "Hypothetical trial simulation; {size_checks} sizes confirmed",
     "Every effect is hypothetical. Clinical assumptions add far more uncertainty"),
    (SIMULATION, "Does the timing of exams matter?", "Simulated trials, literature-based parameters",
     "9 exams in 24 months, 30% slowing",
     "Even against clustered at the start and end, mixed model",
     "{size_base_only} against {size_clustered_only} per arm",
     "Simulation error only: {size_base}; {size_clustered}",
     "Hypothetical trial simulation",
     "Assumes straight-line decline, which favours clustering"),
    (SIMULATION, "What does dropout do to the estimate?", "Simulated trials, literature-based parameters",
     "10,000 trials of 400 per arm for each pattern",
     "Mixed model against two-stage slopes",
     "Bias {drop20_mixed} and {drop20_two_stage} with 20% dropout, more in fast progressors",
     "95% interval covers the truth {cover20_mixed} and {cover20_two_stage} of the time",
     "Hypothetical trial simulation",
     "The strength of such dropout cannot be checked in data"),
]  # fmt: skip
COLUMNS = ["evidence", "question", "dataset", "sample", "method", "result", "uncertainty", "validation", "limitation"]  # fmt: skip


def evidence_table(claims: pd.DataFrame) -> pd.DataFrame:
    values = dict(zip(claims.id, claims.value, strict=True))
    return pd.DataFrame(
        [[row[0], *(cell.format(**values) for cell in row[1:])] for row in EVIDENCE], columns=COLUMNS
    )


# ---- Writing and checking ----------------------------------------------------------------------


def folder(project: Project):
    return project.results / "report"


def checksum(path) -> str:
    """Of the text with uniform line endings, so Windows and Linux agree."""
    return hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest()


def manifest(project: Project, figure_sources: list[str]) -> dict:
    """Which code, data versions and result files stand behind the report."""
    data = _read(project, "provenance.json")
    phases = {p: _read(project, f"{p}/manifest.json") for p in ("phase2", "phase4a", "phase6a")}
    plan = project.root / "docs" / "STATISTICAL_ANALYSIS_PLAN.md"
    files = {c.source for c in CLAIMS} | set(figure_sources) | {"provenance.json", "split.json"}
    files |= {f"{p}/manifest.json" for p in phases}
    return {
        "report_code_commit": _git(project, "rev-parse", "HEAD"),
        "datasets": {
            k: {f: v.get(f) for f in ("title", "version", "commit", "data_license", "is_synthetic")}
            for k, v in data.items()
        },
        "result_code_commits": {
            "phase2": phases["phase2"]["git_commit"],
            "phase4a": {k: v["commit"] for k, v in phases["phase4a"]["stages"].items()},
            "phase6a": phases["phase6a"]["git_commit"],
        },
        "analysis_plan": {
            "version": phases["phase4a"]["sap_version"],
            "amendments": 1,
            "tag": "sap-v1.0",
            "sha256": checksum(plan),
        },
        "split_sha256": _read(project, "split.json")["membership_sha256"],
        "protected_uwhvf_outcomes": "not opened",
        "result_files": {f"results/{f}": checksum(project.production_results / f) for f in sorted(files)},
    }


def report(project: Project, output: str | None = None) -> None:
    """Write the claims, the evidence table, the figures and the manifest of the integrated report."""
    project = choose_output(project, False, output)
    out = folder(project)
    out.mkdir(parents=True, exist_ok=True)
    claims = claims_table(project)
    claims.to_csv(out / "claims.csv", index=False, lineterminator="\n")
    evidence_table(claims).to_csv(out / "evidence_table.csv", index=False, lineterminator="\n")
    used = report_figures.draw(project)
    text = json.dumps(manifest(project, used), indent=2, sort_keys=True, ensure_ascii=False)
    (out / "manifest.json").write_text(text + "\n", encoding="utf-8")


def check(project: Project) -> list[str]:
    """Problems found when every number is computed again. Empty means that all agree."""
    out, problems = project.production_results / "report", []
    fresh = claims_table(project)
    saved = pd.read_csv(out / "claims.csv", dtype=str)
    both = fresh.merge(saved, on="id", how="outer", suffixes=("", "_saved"), indicator="found")
    for r in both.itertuples():
        if r.found != "both":
            problems.append(f"{r.id}: only in the {'code' if r.found == 'left_only' else 'saved table'}")
        elif r.value != r.value_saved:
            problems.append(f"{r.id}: saved {r.value_saved}, but {r.source} gives {r.value}")
    table = pd.read_csv(out / "evidence_table.csv", dtype=str)
    if not table.equals(evidence_table(fresh).astype(table.dtypes.to_dict())):
        problems.append("evidence_table.csv is out of date")
    saved_manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    for name, saved_sum in saved_manifest["result_files"].items():
        if checksum(project.root / name) != saved_sum:
            problems.append(f"{name} changed after the report was made")
    for template, finished in DOCUMENTS.items():
        text = (project.root / "report" / template).read_text(encoding="utf-8")
        for name in finished:
            made = (project.root / "docs" / name).read_text(encoding="utf-8")
            problems += [f"{name}: {p}" for p in check_document(text, made, fresh)]
    return problems


DOCUMENTS = {
    "integrated.qmd": ("INITIAL_RESEARCH_REPORT.md", "INITIAL_RESEARCH_REPORT.html"),
    "brief.qmd": ("RESEARCH_BRIEF.md",),
    "portfolio.qmd": ("PORTFOLIO_SUMMARY.md",),
}
INLINE = re.compile(r"`r v\(\"(\w+)\"\)`")


def _plain(text: str) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    text = re.sub(r"\\([^\w\s])", r"\1", text)  # Markdown escapes
    return re.sub(r"\s+", " ", text.replace("\u00a0", " "))


def check_document(template: str, finished: str, claims: pd.DataFrame) -> list[str]:
    """Each line of a Quarto file that shows claims must appear, with today's values, in the result."""
    values = dict(zip(claims.id, claims.value, strict=True))
    if finished.lstrip().lower().startswith("<!doctype html"):
        finished = re.sub(r"(?s)<(script|style).*?</\1>", "", finished)
        finished = re.sub(r"\s+", " ", finished)
        finished = re.sub(r"</(p|li|td|th|tr|h\d|figcaption|div)>", "\n", finished)
    paragraphs = [_plain(p) for p in finished.splitlines() if p.strip()]
    problems = []
    for number, line in enumerate(template.splitlines(), start=1):
        used = INLINE.findall(line)
        if not used:
            continue
        if unknown := [u for u in used if u not in values]:
            problems.append(f"line {number}: unknown claims {unknown}")
            continue
        wanted = re.compile(r".*?".join(rf"(?<![\d.,]){re.escape(values[u])}(?![\d])" for u in used))
        if not any(wanted.search(p) for p in paragraphs):
            problems.append(f"line {number}: {', '.join(f'{u} = {values[u]}' for u in used)} not found")
    return problems
