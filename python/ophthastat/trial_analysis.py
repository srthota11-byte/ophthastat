"""Analyses of many simulated trials at once. Patients 0 to n-1 are controls, the rest are treated."""

from dataclasses import dataclass

import numpy as np
from scipy import optimize, stats

ITERATIONS = 40


@dataclass
class Fit:
    """One result per replicate. ``failed`` fits have no p-value and count as not significant."""

    estimate: np.ndarray
    se: np.ndarray
    df: np.ndarray
    p: np.ndarray
    failed: np.ndarray
    singular: np.ndarray | None = None
    unused: np.ndarray | None = None  # randomised patients that the method could not use

    def interval(self, alpha=0.05):
        half = stats.t.ppf(1 - alpha / 2, self.df) * self.se
        return self.estimate - half, self.estimate + half


def t_test(estimate, se, df, failed, **extra) -> Fit:
    with np.errstate(all="ignore"):
        p = 2 * stats.t.sf(np.abs(estimate / se), df)
    failed = failed | ~np.isfinite(p)
    return Fit(estimate, se, df, np.where(failed, np.nan, p), failed, **extra)


# Per-patient sums -------------------------------------------------------------------------------


@dataclass
class Sums:
    """What a line per patient needs: exams, sums of t, t squared, y, t times y and y squared."""

    n: np.ndarray
    t: np.ndarray
    tt: np.ndarray
    y: np.ndarray
    ty: np.ndarray
    yy: np.ndarray

    @property
    def sxx(self):
        return self.tt - self.t**2 / np.maximum(self.n, 1)


def sums(t, y, seen) -> Sums:
    """``y`` is (replicate, patient, exam)."""
    w = seen.astype(float)
    wy = np.where(seen, y, 0.0)
    if t.ndim == 1:
        return Sums(w.sum(-1), w @ t, w @ t**2, wy.sum(-1), wy @ t, np.einsum("rpj,rpj->rp", wy, wy))
    return Sums(
        w.sum(-1), (w * t).sum(-1), (w * t * t).sum(-1), wy.sum(-1), (wy * t).sum(-1), (wy * wy).sum(-1)
    )


def patient_slopes(s: Sums, minimum=3):
    """Least-squares slope per patient and whether it can be used."""
    usable = (s.n >= minimum) & (s.sxx > 1e-9)
    with np.errstate(all="ignore"):
        slope = np.where(usable, (s.ty - s.t * s.y / np.maximum(s.n, 1)) / np.where(usable, s.sxx, 1), 0.0)
    return slope, usable


# A. Two-stage -----------------------------------------------------------------------------------


def welch(values, usable) -> Fit:
    half = values.shape[1] // 2
    moments = []
    for arm in (slice(0, half), slice(half, None)):
        v, w = values[:, arm], usable[:, arm]
        n = w.sum(1)
        with np.errstate(all="ignore"):
            mean = (v * w).sum(1) / n
            var = (w * (v - mean[:, None]) ** 2).sum(1) / (n - 1)
        moments.append((n, mean, var))
    (n0, m0, v0), (n1, m1, v1) = moments
    with np.errstate(all="ignore"):
        a, b = v0 / n0, v1 / n1
        df = (a + b) ** 2 / (a**2 / (n0 - 1) + b**2 / (n1 - 1))
        se = np.sqrt(a + b)
    return t_test(m1 - m0, se, df, (n0 < 2) | (n1 < 2), unused=(~usable).sum(1))


def two_stage(t, y, seen) -> Fit:
    return welch(*patient_slopes(sums(t, y, seen)))


# B. Mixed model ---------------------------------------------------------------------------------
# y = X b + Z u + e with Z = (1, t), u ~ N(0, G), e ~ N(0, s2). Each arm has its own intercept and
# slope. With M = Z'Z, everything needs only K = (s2 I + M G)^-1, W = K M = Z' V^-1 Z and sums of y,
# so patients of one arm who share the same visits are handled as one group.

BASIS = np.array([[[1.0, 0], [0, 0]], [[0, 1.0], [1.0, 0]], [[0, 0], [0, 1.0]]])  # g11, g12, g22


def _matrix(a, b, c, d):
    return np.stack([np.stack([a, b], -1), np.stack([c, d], -1)], -2)


def _inverse(m):
    a, b, c, d = m[..., 0, 0], m[..., 0, 1], m[..., 1, 0], m[..., 1, 1]
    det = a * d - b * c
    return _matrix(d, -b, -c, a) / det[..., None, None], det


@dataclass
class Groups:
    """Sums over patients who share arm and visits. Axes: (replicate, arm, group)."""

    count: np.ndarray
    n: np.ndarray
    m: np.ndarray  # Z'Z
    b: np.ndarray  # sum of Z'y
    bb: np.ndarray  # sum of Z'y y'Z
    yy: np.ndarray

    def take(self, rows):
        return Groups(*(getattr(self, k)[rows] for k in ("count", "n", "m", "b", "bb", "yy")))


def grouped(t, seen, s: Sums) -> Groups:
    replicates, patients = s.n.shape
    half = patients // 2
    parts = [s.y, s.ty, s.y * s.y, s.y * s.ty, s.ty * s.ty, s.yy]
    if t.ndim == 1:
        codes = seen @ (1 << np.arange(len(t)))
        found, index = np.unique(codes, return_inverse=True)
        index, kinds = index.reshape(codes.shape), len(found)
        if 2 * kinds < half:
            arm = (np.arange(patients) >= half).astype(int)
            place = ((np.arange(replicates)[:, None] * 2 + arm) * kinds + index).ravel()

            def total(x):
                return np.bincount(place, x.ravel(), replicates * 2 * kinds).reshape(replicates, 2, kinds)

            on = (found[:, None] >> np.arange(len(t))) & 1
            n, t1, t2 = on.sum(1), on @ t, on @ t**2
            m = np.broadcast_to(_matrix(n, t1, t1, t2).astype(float), (replicates, 2, kinds, 2, 2))
            y, ty, y2, yty, ty2, yy = (total(x) for x in parts)
            return Groups(total(np.ones_like(s.n)), np.broadcast_to(n.astype(float), y.shape), m,
                          np.stack([y, ty], -1), _matrix(y2, yty, yty, ty2), yy)  # fmt: skip

    def split(x):
        return x.reshape(replicates, 2, half)

    n, t1, t2 = split(s.n), split(s.t), split(s.tt)
    y, ty, y2, yty, ty2, yy = (split(x) for x in parts)
    return Groups(np.ones_like(n), n, _matrix(n, t1, t1, t2), np.stack([y, ty], -1),
                  _matrix(y2, yty, yty, ty2), yy)  # fmt: skip


def _solve(g: Groups, theta):
    """Fixed effects and building blocks at the variances (s2, g11, g12, g22)."""
    s2 = theta[:, 0][:, None, None]
    cov = _matrix(theta[:, 1], theta[:, 2], theta[:, 2], theta[:, 3])[:, None, None]
    k, det = _inverse(s2[..., None, None] * np.eye(2) + g.m @ cov)
    w = k @ g.m
    c = g.count[..., None, None]
    information = (c * w).sum(2)
    fixed_cov, information_det = _inverse(information)
    beta = np.einsum("raij,raj->rai", fixed_cov, np.einsum("ragij,ragj->rai", k, g.b))
    return s2, cov, k, det, w, information, fixed_cov, information_det, beta


def _residual_sums(g: Groups, beta):
    """Sums over patients of c c' and e'e, with e = y - Z beta and c = Z'e."""
    b = np.broadcast_to(beta[:, :, None], g.b.shape)
    mb = np.einsum("ragij,ragj->ragi", g.m, b)
    cross = mb[..., :, None] * g.b[..., None, :]
    cc = (
        g.bb
        - cross
        - np.swapaxes(cross, -1, -2)
        + g.count[..., None, None] * mb[..., :, None] * mb[..., None, :]
    )
    ee = g.yy - 2 * (b * g.b).sum(-1) + g.count * (b * mb).sum(-1)
    return cc, ee


def _trace(a, b):
    return np.einsum("...ij,...ji->...", a, b)


def reml(g: Groups, theta):
    """REML log-likelihood without its constant."""
    s2, cov, k, det, _, _, _, information_det, beta = _solve(g, theta)
    cc, ee = _residual_sums(g, beta)
    logdet = (g.count * ((g.n - 2) * np.log(s2) + np.log(det))).sum((1, 2))
    fit = ((ee - _trace(cov @ k, cc)) / s2).sum((1, 2))
    return -0.5 * (logdet + np.log(information_det).sum(1) + fit)


def _score(g: Groups, theta):
    """REML score, expected information, fixed-effect covariance and its derivatives."""
    s2, cov, k, _, w, _, c, _, beta = _solve(g, theta)
    count, kt = g.count, np.swapaxes(k, -1, -2)
    cc, ee = _residual_sums(g, beta)
    q = k @ g.m @ kt  # Z' V^-2 Z
    wide = c[:, :, None]
    m4 = count[..., None, None]

    # First derivatives
    left = m4 * (w - w @ wide @ w)  # Z' P Z
    outer = k @ cc @ kt  # sum of r r', r = Z'Py
    gk = cov @ k
    py2 = (ee - 2 * _trace(gk, cc) + _trace(np.swapaxes(gk, -1, -2) @ g.m @ gk, cc)) / s2**2
    trace_p = count * ((g.n - 2) / s2 + k[..., 0, 0] + k[..., 1, 1]) - _trace(wide, m4 * q)
    score = [0.5 * (py2 - trace_p).sum((1, 2))]
    total = (outer - left).sum((1, 2))
    score += [0.5 * _trace(total, e) for e in BASIS]

    # Expected information: tr(P Vk P Vl) / 2
    we = [w @ e for e in BASIS]
    s = [(m4 * q).sum(2)] + [(m4 * (x @ w)).sum(2) for x in we]  # X' V^-1 Vk V^-1 X per arm
    qe = [q @ e for e in BASIS]
    info = np.empty((len(theta), 4, 4))
    cs = [c @ x for x in s]
    for a in range(4):
        for b in range(a, 4):
            if a == 0 and b == 0:
                one = (g.n - 2) / s2**2 + _trace(k, k)
                three = k @ w @ kt
            elif a == 0:
                one = _trace(q, BASIS[b - 1])
                three = 0.5 * (qe[b - 1] @ w + np.swapaxes(qe[b - 1] @ w, -1, -2))
            else:
                one = _trace(we[a - 1], we[b - 1])
                three = we[a - 1] @ we[b - 1] @ w
            value = (count * (one - 2 * _trace(wide, three))).sum((1, 2)) + _trace(cs[a], cs[b]).sum(1)
            info[:, a, b] = info[:, b, a] = 0.5 * value
    slope_change = np.stack([(c @ x @ c)[..., 1, 1].sum(1) for x in s], -1)
    return np.stack(score, -1), info, beta, c, slope_change


def _start(s: Sums):
    """Moment estimates from the patients' own lines, moved inside the allowed region."""
    fits = (s.n >= 3) & (s.sxx > 1e-9)
    n = np.maximum(s.n, 1)
    sxx = np.where(fits, s.sxx, 1.0)
    sxy, syy = s.ty - s.t * s.y / n, s.yy - s.y**2 / n
    slope = np.where(fits, sxy / sxx, 0)
    level = (s.y - slope * s.t) / n
    rss = np.where(fits, syy - slope * sxy, 0).sum(1)
    s2 = np.maximum(rss / np.maximum(np.where(fits, s.n - 2, 0).sum(1), 1), 1e-6)
    half = s.n.shape[1] // 2
    count = fits.sum(1)

    def spread(a, b):
        total = 0
        for arm in (slice(0, half), slice(half, None)):
            w = fits[:, arm]
            k = np.maximum(w.sum(1), 1)[:, None]
            da = a[:, arm] - (a[:, arm] * w).sum(1)[:, None] / k
            db = b[:, arm] - (b[:, arm] * w).sum(1)[:, None] / k
            total = total + (w * da * db).sum(1)
        return total / np.maximum(count - 2, 1)

    v00, v01, v11 = spread(level, level), spread(level, slope), spread(slope, slope)
    k = np.maximum(count, 1)
    det = np.where(fits, n * s.tt - s.t**2, 1)
    g11 = np.maximum(v00 - s2 * np.where(fits, s.tt / det, 0).sum(1) / k, 0.1 * v00 + 1e-6)
    g22 = np.maximum(v11 - s2 * np.where(fits, n / det, 0).sum(1) / k, 0.05 * v11 + 1e-6)
    g12 = v01 + s2 * np.where(fits, s.t / det, 0).sum(1) / k
    limit = 0.9 * np.sqrt(g11 * g22)
    return np.stack([s2, g11, np.clip(g12, -limit, limit), g22], -1)


def _allowed(theta):
    return (theta[:, 0] > 0) & (theta[:, 1] > 0) & (theta[:, 1] * theta[:, 3] > theta[:, 2] ** 2)


def _constrained(g: Groups, theta):
    """One replicate on or near the boundary, through the Cholesky factor of G."""

    def unpack(v):
        a, b, c = v[1], v[2], v[3]
        return np.array([[np.exp(v[0]), a * a, a * b, b * b + c * c]])

    def loss(v):
        with np.errstate(all="ignore"):
            value = -reml(g, unpack(v))[0]
        return value if np.isfinite(value) else 1e12

    a = np.sqrt(theta[1])
    best = None
    for shrink in (1.0, 0.1):
        first = [
            np.log(theta[0]),
            a,
            theta[2] / a,
            shrink * np.sqrt(max(theta[3] - theta[2] ** 2 / theta[1], 1e-8)),
        ]
        found = optimize.minimize(loss, first, method="L-BFGS-B", options={"ftol": 1e-13, "gtol": 1e-7})
        found = optimize.minimize(loss, found.x, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-9})
        if best is None or found.fun < best.fun:
            best = found
    return unpack(best.x)[0], bool(best.success and best.fun < 1e12)


def mixed_model(t, y, seen) -> Fit:
    """REML by Fisher scoring, with a constrained optimiser for fits on the boundary."""
    s = sums(t, y, seen)
    groups = grouped(t, seen, s)
    theta = _start(s)
    replicates = len(theta)
    converged = np.zeros(replicates, bool)
    active = np.arange(replicates)
    for _ in range(ITERATIONS):
        score, info, *_ = _score(groups.take(active), theta[active])
        with np.errstate(all="ignore"):
            step = np.linalg.solve(info, score[..., None])[..., 0]
        done = (step * score).sum(1) < 1e-9
        converged[active[done]] = True
        size = np.ones(len(active))
        for _ in range(12):
            bad = ~_allowed(theta[active] + size[:, None] * step)
            if not bad.any():
                break
            size[bad] /= 2
        moved = theta[active] + size[:, None] * step
        ok = _allowed(moved)
        theta[active[ok]] = moved[ok]
        active = active[~done & ok]
        if not len(active):
            break
    failed = np.zeros(replicates, bool)
    for i in np.flatnonzero(~converged):
        theta[i], success = _constrained(groups.take([i]), theta[i])
        failed[i] = not success
    singular = theta[:, 1] * theta[:, 3] - theta[:, 2] ** 2 < 1e-5 * theta[:, 1] * np.maximum(
        theta[:, 3], 1e-3
    )

    _, info, beta, c, change = _score(groups, theta)
    variance = c[..., 1, 1].sum(1)
    df = np.full(replicates, np.nan)
    with np.errstate(all="ignore"):
        for i in range(replicates):  # Satterthwaite: 2 v^2 / var(v)
            spread = change[i] @ np.linalg.pinv(info[i], rcond=1e-12, hermitian=True) @ change[i]
            df[i] = 2 * variance[i] ** 2 / spread
        se = np.sqrt(variance)
    df = np.clip(df, 1, None)
    fit = t_test(beta[:, 1, 1] - beta[:, 0, 1], se, df, failed, singular=singular)
    fit.theta = theta
    return fit


# C. Event ---------------------------------------------------------------------------------------


def progression_exam(t, y, seen, alpha=0.05):
    """Index of the exam that confirms progression, or the number of exams if there is none.

    Wu 2019: a negative least-squares slope with two-sided P < alpha at two consecutive exams.
    ``seen`` must be monotone: once an exam is missing, all later ones are.
    """
    exams = len(t)
    k = np.arange(1, exams + 1)
    st, stt = np.cumsum(t), np.cumsum(t * t)
    sxx = stt - st**2 / k
    sy, sty, syy = np.cumsum(y, -1), np.cumsum(y * t, -1), np.cumsum(y * y, -1)
    can = (k >= 3) & (sxx > 1e-9)
    with np.errstate(all="ignore"):
        sxy = sty - st * sy / k
        slope = sxy / sxx
        rss = np.maximum(syy - sy**2 / k - slope * sxy, 0)
        ratio = slope / np.sqrt(rss / (k - 2) / sxx)
        limit = np.where(can, stats.t.ppf(alpha / 2, np.maximum(k - 2, 1)), -np.inf)
    falling = can & (ratio < limit) & seen
    confirmed = falling[..., 1:] & falling[..., :-1]
    return np.where(confirmed.any(-1), confirmed.argmax(-1) + 1, exams)


def log_rank(event_exam, last_exam, exams) -> Fit:
    """Log-rank test over exam numbers. The estimate is the difference in the share with an event."""
    half = event_exam.shape[1] // 2
    has = event_exam < exams
    end = np.where(has, event_exam, last_exam)
    observed = expected = variance = 0.0
    for j in range(exams):
        risk, event = end >= j, has & (event_exam == j)
        n, n1 = risk.sum(1), risk[:, half:].sum(1)
        d, d1 = event.sum(1), event[:, half:].sum(1)
        with np.errstate(all="ignore"):
            e = np.where(n > 0, d * n1 / n, 0)
            v = np.where(n > 1, d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1), 0)
        observed, expected, variance = observed + d1, expected + e, variance + v
    with np.errstate(all="ignore"):
        z = (observed - expected) / np.sqrt(variance)
    share0, share1 = has[:, :half].mean(1), has[:, half:].mean(1)
    failed = ~np.isfinite(z)
    p = np.where(failed, np.nan, 2 * stats.norm.sf(np.abs(z)))
    se = np.sqrt((share0 * (1 - share0) + share1 * (1 - share1)) / half)
    return Fit(share1 - share0, se, np.full(len(p), np.inf), p, failed)


def event_test(t, y, seen) -> Fit:
    return log_rank(progression_exam(t, y, seen), seen.sum(-1) - 1, len(t))


# D. Two endpoints -------------------------------------------------------------------------------


def hochberg(p1, p2, alpha=0.05):
    """Which of two hypotheses Hochberg's step-up procedure rejects."""
    p1, p2 = np.nan_to_num(p1, nan=1), np.nan_to_num(p2, nan=1)
    both = np.maximum(p1, p2) <= alpha
    return both | (p1 <= alpha / 2), both | (p2 <= alpha / 2)


def joint_test(a, b, usable):
    """Hotelling's T-squared on two slopes per patient. Returns the p-value."""
    half = a.shape[1] // 2
    x = np.stack([a, b], -1)
    means, scatter, sizes = [], 0, []
    for arm in (slice(0, half), slice(half, None)):
        w = usable[:, arm]
        n = w.sum(1)
        mean = np.einsum("rpk,rp->rk", x[:, arm], w) / n[:, None]
        d = (x[:, arm] - mean[:, None]) * w[..., None]
        scatter = scatter + np.einsum("rpi,rpj->rij", d, d)
        means.append(mean)
        sizes.append(n)
    n0, n1 = sizes
    total = n0 + n1
    d = means[1] - means[0]
    inverse, _ = _inverse(scatter / (total - 2)[:, None, None])
    t2 = n0 * n1 / total * np.einsum("ri,rij,rj->r", d, inverse, d)
    return stats.f.sf(t2 * (total - 3) / (2 * (total - 2)), 2, total - 3)


# Deliberately wrong analyses --------------------------------------------------------------------


def eyes_as_patients(t, y, seen) -> Fit:
    """WRONG on purpose: treats the two eyes of a patient as two patients."""
    replicates, patients, eyes, exams = y.shape
    half = patients // 2
    order = [y[:, a, e] for a in (slice(0, half), slice(half, None)) for e in range(eyes)]
    masks = [seen[:, a] for a in (slice(0, half), slice(half, None)) for _ in range(eyes)]
    return two_stage(t, np.concatenate(order, 1), np.concatenate(masks, 1))


def pooled_regression(t, y, seen) -> Fit:
    """WRONG on purpose: ignores differences in rate between patients (random intercept only).

    Each patient's own mean is removed and all exams are treated as independent.
    """
    s = sums(t, y, seen)
    half = s.n.shape[1] // 2
    n = np.maximum(s.n, 1)
    sxy, syy = s.ty - s.t * s.y / n, s.yy - s.y**2 / n
    parts = [
        (s.sxx[:, a].sum(1), sxy[:, a].sum(1), syy[:, a].sum(1)) for a in (slice(0, half), slice(half, None))
    ]
    slopes = [b / a for a, b, _ in parts]
    rss = sum(c - b * b / a for a, b, c in parts)
    df = s.n.sum(1) - s.n.shape[1] - 2
    se = np.sqrt(rss / df * sum(1 / a for a, _, _ in parts))
    return t_test(slopes[1] - slopes[0], se, df, np.zeros(len(df), bool))
