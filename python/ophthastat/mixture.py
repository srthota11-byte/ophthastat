"""Scores of forecasts that are equal mixtures of normal distributions, one per posterior draw.

Every function takes arrays of shape (eyes, draws). Quantiles are found by bisection on the exact
distribution function. The CRPS uses E|X - y| in closed form and E|X - X'| by numerical integration.
"""

import numpy as np
from scipy.special import ndtr

SPREAD = 9.0  # standard deviations covered on each side
POINTS = 401


def cdf(x, mean, sd):
    """P(X <= x) for one x per eye."""
    return ndtr((np.asarray(x)[:, None] - mean) / sd).mean(axis=1)


def quantile(q, mean, sd, steps=60):
    low, high = (mean - SPREAD * sd).min(axis=1), (mean + SPREAD * sd).max(axis=1)
    for _ in range(steps):
        middle = (low + high) / 2
        below = cdf(middle, mean, sd) < q
        low, high = np.where(below, middle, low), np.where(below, high, middle)
    return (low + high) / 2


def _half_spread(mean, sd, block=64):
    """E|X - X'| / 2, which equals the integral of F (1 - F)."""
    out = np.empty(len(mean))
    for start in range(0, len(mean), block):
        m, s = mean[start : start + block], sd[start : start + block]
        # Quantile-based limits keep the grid fine when a few draws are far away.
        low, high = quantile(1e-7, m, s, 40), quantile(1 - 1e-7, m, s, 40)
        grid = low[:, None] + (high - low)[:, None] * np.linspace(0, 1, POINTS)
        f = np.stack([cdf(grid[:, k], m, s) for k in range(POINTS)], axis=1)
        out[start : start + block] = np.trapezoid(f * (1 - f), grid, axis=1)
    return out


def crps(y, mean, sd):
    z = (np.asarray(y)[:, None] - mean) / sd
    density = np.exp(-(z**2) / 2) / np.sqrt(2 * np.pi)
    return (sd * (z * (2 * ndtr(z) - 1) + 2 * density)).mean(axis=1) - _half_spread(mean, sd)


def pinball(y, forecast, q):
    e = np.asarray(y) - forecast
    return np.maximum(q * e, (q - 1) * e)
