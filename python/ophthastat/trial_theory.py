"""Exact and closed-form results that the simulator is checked against."""

import numpy as np
from scipy import integrate, optimize, stats

from .trial_data import baseline_from_normal, benefit, noise_sd, slopes_from_normal


def sxx(times) -> float:
    t = np.asarray(times, float)
    return float(((t - t.mean()) ** 2).sum())


def t_test_power(difference, sd, per_arm, alpha=0.05) -> float:
    """Power of a two-sided two-sample t-test with equal arms and equal SD (noncentral t)."""
    df = 2 * per_arm - 2
    shift = abs(difference) / (sd * np.sqrt(2 / per_arm))
    limit = stats.t.ppf(1 - alpha / 2, df)
    return float(stats.nct.sf(limit, df, shift) + stats.nct.cdf(-limit, df, shift))


def per_arm_for_power(difference, sd, power, alpha=0.05) -> float:
    """Smallest arm size, as a real number, that reaches the power."""
    first = per_arm_normal(sd**2, difference, power, alpha)
    if first > 5000:  # the t correction is below one patient
        return first
    return optimize.brentq(lambda n: t_test_power(difference, sd, n, alpha) - power, first, first + 5)


def detectable_difference(variance, per_arm, power, alpha=0.05) -> float:
    """Normal approximation, as used in planning papers. ``variance`` is per patient."""
    z = stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)
    return float(z * np.sqrt(2 * variance / per_arm))


def per_arm_normal(variance, difference, power, alpha=0.05) -> float:
    z = stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)
    return float(2 * variance * (z / difference) ** 2)


def slope_variance(spec: dict) -> float:
    """Variance of true slopes, by quadrature over the generating distribution."""
    return integrate.quad(
        lambda z: (slopes_from_normal(np.array(z), spec) - spec["slopes"]["mean"]) ** 2 * stats.norm.pdf(z),
        -8, 8, epsabs=1e-10,
    )[0]  # fmt: skip


def average_arm_variance(spec: dict) -> float:
    """Mean of the two arms' true-slope variances. A proportional effect also shrinks the spread."""
    u = stats.norm.ppf((np.arange(200000) + 0.5) / 200000)
    slope = slopes_from_normal(u, spec)
    if spec["effect"]["form"] == "responders" and spec["effect"]["size"]:
        share, prevented = spec["effect"]["size"], np.maximum(-slope, 0)
        treated = (1 - share) * slope, (1 - share) * slope**2 + share * (slope + prevented) ** 2
        after = treated[1].mean() - treated[0].mean() ** 2
    else:
        after = (slope + benefit(slope, spec)).var()
    return slope_variance(spec) + 0.5 * (after - slope.var())


def mean_information(spec: dict) -> float:
    """One over the expected Sxx under random dropout, for a planning size only."""
    times, chance = np.asarray(spec["times"]), spec["missing"]["dropout"]
    total = (1 - chance) * sxx(times)
    for low, high in zip(np.unique(times)[:-1], np.unique(times)[1:], strict=True):
        total += chance * (high - low) / times.max() * sxx(times[times <= low])
    return 1 / total


def planning_size(spec: dict, difference: float, power: float) -> float:
    """Rough arm size: true-slope variance plus noise over the average information."""
    noise = spec["noise"]["sd"] ** 2 * (1 - spec["noise"].get("serial_share", 0))
    slope = average_arm_variance(spec)
    if spec.get("eyes", {}).get("number") == 2:
        slope *= (1 + spec["eyes"]["slope_correlation"]) / 2
        noise *= (1 + spec["noise"].get("visit_share", 0)) / 2
    if spec["noise"].get("shape") == "severity":
        u = stats.norm.ppf((np.arange(4000) + 0.5) / 4000)
        noise = float(np.mean(noise_sd(baseline_from_normal(u, spec), spec) ** 2))
    return per_arm_for_power(difference, np.sqrt(slope + noise * mean_information(spec)), power)


def combined_power(shift_1, shift_2, correlation, alpha=0.05) -> dict:
    """Two correlated z-tests: Hochberg (at least one) and both. Favourable direction only."""
    joint = stats.multivariate_normal([shift_1, shift_2], [[1, correlation], [correlation, 1]])
    full, half = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(1 - alpha / 4)

    def above(a, b):
        return 1 - stats.norm.cdf(a - shift_1) - stats.norm.cdf(b - shift_2) + joint.cdf([a, b])

    one, two = stats.norm.sf(half - shift_1), stats.norm.sf(half - shift_2)
    both = above(full, full)
    either_half = one + two - above(half, half)
    either_and_both = above(half, full) + above(full, half) - above(half, half)
    return {"hochberg": float(either_half + both - either_and_both), "either_half_alpha": float(either_half),
            "both": float(both)}  # fmt: skip
