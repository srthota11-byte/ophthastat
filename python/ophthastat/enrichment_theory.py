"""Closed forms for Phase 6B: selection, sample size, burden, two endpoints and dropout-adjusted slopes."""

import numpy as np
from scipy import stats

from . import enrichment_data as data
from . import trial_data as base
from . import trial_theory as theory
from .trial_analysis import Fit, t_test

# Selection --------------------------------------------------------------------------------------


def gaussian_selection(r, fraction) -> tuple[float, float]:
    """Shift and variance factor of a standard normal trait, selected on a score with correlation r."""
    limit = stats.norm.ppf(1 - fraction)
    height = stats.norm.pdf(limit) / fraction
    return r * height, 1 - r * r * height * (height - limit)


def screened_moments(randomised, fraction) -> tuple[float, float]:
    """Mean and SD of the number screened until enough are eligible (negative binomial)."""
    return randomised / fraction, np.sqrt(randomised * (1 - fraction)) / fraction


# Sample size ------------------------------------------------------------------------------------


def slope_variances(slope, spec) -> float:
    """Mean of the two arms' variances of true rates among enrolled patients."""
    e = spec["effect"]
    plain, active = data.rate_factors(spec)
    before = plain**2 * slope.var()
    if not e["size"]:
        return float(before)
    if e["form"].startswith("responders"):
        stop = np.maximum(-slope, 0)
        chance = np.full(len(slope), e["size"])
        if e["form"] == "responders_slow":
            u = (np.arange(200) + 0.5) / 200
            chance = np.mean([data.benefit(slope, spec, x) > 0 for x in u], 0)
        a, b = plain * slope, plain * slope + active * stop
        after = ((1 - chance) * a**2 + chance * b**2).mean() - ((1 - chance) * a + chance * b).mean() ** 2
    else:
        after = (plain * slope + active * base.benefit(slope, spec)).var()
    return float((before + after) / 2)


def noise_variance(spec, level, scale) -> float:
    """Average variance of one exam among enrolled patients."""
    serial = 1 - spec["noise"].get("serial_share", 0)
    return float(((base.noise_sd(level, spec) * scale) ** 2).mean() * serial)


def planning_sd(spec) -> float:
    """SD of one patient's estimated rate, with the average information under dropout."""
    slope, level, scale = data.enrolled(spec)
    both = [
        spec | {"missing": {"dropout": spec["missing"].get(k, spec["missing"]["dropout"])}}
        for k in ("dropout", "treated_dropout")
    ]
    information = np.mean([theory.mean_information(s) for s in both])
    return float(np.sqrt(slope_variances(slope, spec) + noise_variance(spec, level, scale) * information))


def planning_size(spec, power) -> float:
    return theory.per_arm_for_power(data.estimands(spec)["enrolled"], planning_sd(spec), power)


def burden(per_arm, fraction, screening_exams, trial_exams, completed_share, eyes=2) -> dict:
    """Counts for a design. One examination is one visual field of one eye.

    Both eyes are screened; only the study eye is followed. Eligible people all take part.
    """
    randomised = 2 * per_arm
    screened = int(np.ceil(randomised / fraction - 1e-9))
    before, planned = screened * screening_exams * eyes, randomised * trial_exams
    completed = round(planned * completed_share)
    return {"patients_screened": screened, "eyes_screened": screened * eyes, "patients_eligible": randomised,
            "patients_randomised": randomised, "per_arm": per_arm, "pre_randomisation_exams": before,
            "trial_exams_planned": planned, "trial_exams_completed": completed,
            "total_exams_planned": before + planned, "total_exams_completed": before + completed}  # fmt: skip


def pareto(table, columns) -> np.ndarray:
    """True where no other row is at least as good in every column and better in one."""
    x = table[list(columns)].to_numpy(float)
    return np.array([not ((x <= row).all(1) & (x < row).any(1)).any() for row in x])


# Slopes adjusted for the time of leaving (exploratory extension) ----------------------------------


def leaving_adjusted(slope, usable, left) -> Fit:
    """Linear regression of patients' slopes on the time they left, per arm, averaged over everyone.

    A simple form of the conditional linear model of Wu and Bailey 1989. It assumes that the mean slope
    changes linearly with leaving time, which the data can't show for those who leave before exam three.
    """
    half = slope.shape[1] // 2
    parts = []
    for arm in (slice(0, half), slice(half, None)):
        w, d, y = usable[:, arm].astype(float), left[:, arm], slope[:, arm]
        n = w.sum(1)
        middle = (w * d).sum(1) / n
        away = w * (d - middle[:, None])
        spread = (away * d).sum(1)
        varies = spread > 1e-9
        safe = np.where(varies, spread, 1.0)
        b = np.where(varies, (away * y).sum(1) / safe, 0.0)
        mean = (w * y).sum(1) / n
        shift = d.mean(1) - middle
        value = mean + b * shift
        weight = w / n[:, None] + (shift / safe * varies)[:, None] * away
        residual = y - mean[:, None] - b[:, None] * (d - middle[:, None])
        variance = (weight**2 * residual**2).sum(1) * n / (n - 2) + b**2 * d.var(1, ddof=1) / half
        parts.append((value, variance, n))
    (m0, v0, n0), (m1, v1, n1) = parts
    df = (v0 + v1) ** 2 / (v0**2 / (n0 - 2) + v1**2 / (n1 - 2))
    return t_test(m1 - m0, np.sqrt(v0 + v1), df, (n0 < 4) | (n1 < 4), unused=(~usable).sum(1))


# Two endpoints ----------------------------------------------------------------------------------


def holm(p1, p2, alpha=0.05):
    """Which of two hypotheses Holm's step-down procedure rejects."""
    p1, p2 = np.nan_to_num(p1, nan=1), np.nan_to_num(p2, nan=1)
    first = np.minimum(p1, p2) <= alpha / 2
    return first & (p1 <= alpha), first & (p2 <= alpha)


def exact_claims(shift_1, shift_2, r, alpha=0.05) -> dict:
    """Chance that each procedure claims endpoint 2, and claims anything, for correlated normal tests."""
    full, half = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(1 - alpha / 4)
    sd = np.sqrt(1 - r * r)

    def claims(first, second, rr, outer):
        """P(|z2| > half) + P(full < |z2| <= half and |z1| > outer)."""
        total = stats.norm.sf(half - second) + stats.norm.cdf(-half - second)
        x, w = np.polynomial.legendre.leggauss(64)
        for low, high in ((full, half), (-half, -full)):
            z = (high - low) / 2 * x + (high + low) / 2
            centre = first + rr * (z - second)
            tail = stats.norm.sf((outer - centre) / sd) + stats.norm.cdf((-outer - centre) / sd)
            total += (high - low) / 2 * (w * stats.norm.pdf(z - second) * tail).sum()
        return total

    joint = stats.multivariate_normal([shift_1, shift_2], [[1, r], [r, 1]])

    def outside(c):
        inside = joint.cdf([c, c]) - joint.cdf([-c, c]) - joint.cdf([c, -c]) + joint.cdf([-c, -c])
        return 1 - inside

    def one(shift, c):
        return stats.norm.sf(c - shift) + stats.norm.cdf(-c - shift)

    both = one(shift_1, full) + one(shift_2, full) - outside(full)
    any_half = outside(half)
    # Hochberg claims something if either passes the strict limit or both pass the full limit.
    both_not_half = both - (one(shift_1, half) + one(shift_2, full) - _either(joint, half, full)) - (
        one(shift_1, full) + one(shift_2, half) - _either(joint, full, half)) + (
        one(shift_1, half) + one(shift_2, half) - any_half)  # fmt: skip
    return {
        "unadjusted_2": one(shift_2, full), "holm_2": claims(shift_1, shift_2, r, half),
        "hochberg_2": claims(shift_1, shift_2, r, full), "unadjusted_any": outside(full),
        "holm_any": any_half, "hochberg_any": any_half + both_not_half, "both": both,
    }  # fmt: skip


def _either(joint, c1, c2):
    """P(|z1| > c1 or |z2| > c2)."""
    return 1 - (joint.cdf([c1, c2]) - joint.cdf([-c1, c2]) - joint.cdf([c1, -c2]) + joint.cdf([-c1, -c2]))
