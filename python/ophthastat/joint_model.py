"""One small Gaussian model for repeated fields and repeated RNFL scans. Synthetic data only.

Every eye has a level and a rate in each modality. The four values vary between patients (covariance P)
and between the eyes of a patient (covariance E). Measurement noise has one SD per modality and one
correlation between the field and the scan of the same visit. The same code fits

* model B: fields only, patients and eyes pooled;
* model C: fields and scans. The link is the correlation of the two rates across eyes, from P + E.

All latent values are integrated out exactly. Variances are estimated by restricted maximum likelihood
with an exact gradient. There are no priors; a covariance matrix may become singular, and that is flagged.
"""

from dataclasses import dataclass, replace

import numpy as np
from scipy import linalg, optimize, stats

from .forecasting import PatientLeakageError, TemporalLeakageError

EPS = 1e-9
PENALTY = 1e12


@dataclass(frozen=True)
class Cohort:
    """Measurements only. One row per eye, one column per visit; missing visits are NaN."""

    patient: np.ndarray
    field: np.ndarray  # mean total deviation, dB
    scan: np.ndarray  # mean RNFL thickness, um
    field_t: np.ndarray  # years, shared by all eyes
    scan_t: np.ndarray

    @property
    def same_visits(self) -> bool:
        return np.array_equal(self.field_t, self.scan_t)

    def take(self, rows) -> "Cohort":
        return replace(self, patient=self.patient[rows], field=self.field[rows], scan=self.scan[rows])

    def until(self, landmark: float) -> "Cohort":
        """History at a landmark: every later field and scan is removed."""
        return replace(
            self,
            field=np.where(self.field_t <= landmark + EPS, self.field, np.nan),
            scan=np.where(self.scan_t <= landmark + EPS, self.scan, np.nan),
        )

    def keep(self, field_visits=None, scan_visits=None) -> "Cohort":
        """Only the listed visits (counted from 1). None keeps all."""

        def thin(values, visits):
            if visits is None:
                return values
            return np.where(np.isin(np.arange(1, values.shape[1] + 1), visits), values, np.nan)

        return replace(self, field=thin(self.field, field_visits), scan=thin(self.scan, scan_visits))


@dataclass(frozen=True)
class Parameters:
    """Units: dB, um, years. Order of the latent values: field level, field rate, scan level, scan rate."""

    beta: np.ndarray
    patient: np.ndarray
    eye: np.ndarray
    noise: np.ndarray  # SD of the field, SD of the scan
    noise_link: float = 0.0
    persistence: float = 0.0  # correlation of noise one year apart. Known truths only, never estimated.
    beta_cov: np.ndarray | None = None
    trained_on: frozenset = frozenset()

    @property
    def joint(self) -> bool:
        return len(self.beta) == 4

    @property
    def total(self) -> np.ndarray:
        return self.patient + self.eye

    def fields_only(self) -> "Parameters":
        """The exact model for the fields that this joint model implies."""
        return Parameters(
            self.beta[:2],
            self.patient[:2, :2],
            self.eye[:2, :2],
            self.noise[:1],
            0.0,
            self.persistence,
            None if self.beta_cov is None else self.beta_cov[:2, :2],
            self.trained_on,
        )


# Design ------------------------------------------------------------


@dataclass
class Group:
    """Patients with the same number of eyes and the same visits. They share one covariance matrix."""

    rows: np.ndarray  # patients x eyes, row numbers in the cohort
    y: np.ndarray  # patients x observations
    z: np.ndarray  # observations x (latent values * eyes)
    modality: np.ndarray
    eye: np.ndarray
    t: np.ndarray

    @property
    def eyes(self):
        return self.rows.shape[1]

    def x(self, k):
        return self.z.reshape(len(self.z), self.eyes, k).sum(axis=1)


def groups(c: Cohort, joint: bool) -> list[Group]:
    values = [c.field, c.scan] if joint else [c.field]
    times = [c.field_t, c.scan_t]
    k = 2 * len(values)
    wide = np.hstack(values)
    modality = np.repeat(np.arange(len(values)), [v.shape[1] for v in values])
    t = np.concatenate(times[: len(values)])
    seen = np.isfinite(wide)
    found: dict = {}
    order = np.argsort(c.patient, kind="stable")
    names, first = np.unique(c.patient[order], return_index=True)
    for rows in np.split(order, first[1:]):
        if len(names):
            found.setdefault((len(rows), seen[rows].tobytes()), []).append(rows)
    out = []
    for (eyes, _), rows in found.items():
        rows = np.array(rows)
        mask = seen[rows[0]]
        if not mask.any():
            z = np.zeros((0, k * eyes))
        else:
            z = np.zeros((mask.sum(), k * eyes))
        e, column = np.nonzero(mask)
        for j, (a, b) in enumerate(zip(e, column, strict=True)):
            z[j, k * a + 2 * modality[b]] = 1.0
            z[j, k * a + 2 * modality[b] + 1] = t[b]
        out.append(Group(rows, wide[rows][:, mask], z, modality[column], e, t[column]))
    return out


def noise_matrix(g_eye, g_modality, g_t, h_eye, h_modality, h_t, p: Parameters) -> np.ndarray:
    """Covariance of measurement noise between two sets of observations."""
    gap = np.abs(np.subtract.outer(g_t, h_t))
    same = np.equal.outer(g_eye, h_eye)
    over_time = np.where(gap < EPS, 1.0, p.persistence**gap if p.persistence > 0 else 0.0)
    between = np.where(np.equal.outer(g_modality, h_modality), 1.0, p.noise_link)
    return same * over_time * between * np.outer(p.noise[g_modality], p.noise[h_modality])


def latent_covariance(p: Parameters, eyes: int) -> np.ndarray:
    return np.kron(np.ones((eyes, eyes)), p.patient) + np.kron(np.eye(eyes), p.eye)


# Estimation ------------------------------------------------------------


@dataclass
class Fit:
    parameters: Parameters
    loglik: float  # restricted, up to the same constant for every model of the same data
    converged: bool
    singular: bool
    iterations: int
    gradient: float
    theta: np.ndarray
    problem: "Problem"


class Problem:
    """Restricted likelihood in scaled units, with its exact gradient."""

    def __init__(self, cohort: Cohort, joint: bool, noise_link: bool = True):
        self.joint, self.k = joint, 4 if joint else 2
        self.noise_link = joint and noise_link and cohort.same_visits
        values = [cohort.field, cohort.scan][: self.k // 2]
        self.unit = np.array([np.nanstd(v) for v in values])
        self.years = max(float(cohort.field_t.max()), 1.0)
        scaled = replace(
            cohort,
            field=cohort.field / self.unit[0],
            scan=cohort.scan / self.unit[-1],
            field_t=cohort.field_t / self.years,
            scan_t=cohort.scan_t / self.years,
        )
        self.groups = groups(scaled, joint)
        self.trained_on = frozenset(cohort.patient.tolist())
        self.lower = np.tril_indices(self.k)
        self.nl = len(self.lower[0])
        self.data = []
        for g in self.groups:
            same = np.equal.outer(g.eye, g.eye) & (np.abs(np.subtract.outer(g.t, g.t)) < EPS)
            cross = same & np.not_equal.outer(g.modality, g.modality)
            self.data.append((len(g.y), g.y.T @ g.y, g.y.sum(axis=0), g.x(self.k), cross))

    def split(self, theta):
        a, b = np.zeros((self.k, self.k)), np.zeros((self.k, self.k))
        a[self.lower], b[self.lower] = theta[: self.nl], theta[self.nl : 2 * self.nl]
        sd = np.exp(theta[2 * self.nl : 2 * self.nl + self.k // 2])
        return a, b, sd, np.tanh(theta[-1]) if self.noise_link else 0.0

    def __call__(self, theta, extra=False):
        a, b, sd, link = self.split(theta)
        p = Parameters(np.zeros(self.k), a @ a.T, b @ b.T, sd, link)
        solved, m, xy = [], np.zeros((self.k, self.k)), np.zeros(self.k)
        value = 0.0
        for g, (n, _, total, x, _) in zip(self.groups, self.data, strict=True):
            r = noise_matrix(g.eye, g.modality, g.t, g.eye, g.modality, g.t, p)
            v = g.z @ latent_covariance(p, g.eyes) @ g.z.T + r
            factor, info = linalg.lapack.dpotrf(v, lower=True)
            if info != 0:
                return PENALTY, np.zeros_like(theta)
            inverse, _ = linalg.lapack.dpotri(factor, lower=True)
            inverse = np.tril(inverse) + np.tril(inverse, -1).T
            ax = inverse @ x
            m += n * x.T @ ax
            xy += ax.T @ total
            value += n * np.log(np.diag(factor)).sum()
            solved.append((inverse, ax))
        try:
            m_inverse = np.linalg.inv(m)
        except np.linalg.LinAlgError:
            return PENALTY, np.zeros_like(theta)
        beta = m_inverse @ xy
        value += 0.5 * np.linalg.slogdet(m)[1]
        gp, ge = np.zeros((self.k, self.k)), np.zeros((self.k, self.k))
        gs, gl = np.zeros(self.k // 2), 0.0
        for g, (n, yy, total, x, cross), (inverse, ax) in zip(self.groups, self.data, solved, strict=True):
            mean = x @ beta
            s = yy - np.outer(total, mean) - np.outer(mean, total) + n * np.outer(mean, mean)
            inverse_s = inverse @ s
            value += 0.5 * np.trace(inverse_s)
            d = 0.5 * (n * inverse - inverse_s @ inverse - n * ax @ m_inverse @ ax.T)
            blocks = (g.z.T @ d @ g.z).reshape(g.eyes, self.k, g.eyes, self.k)
            gp += blocks.sum(axis=(0, 2))
            ge += np.einsum("eiej->ij", blocks)
            for q in range(self.k // 2):
                at = g.modality == q
                gs[q] += 2 * sd[q] ** 2 * np.diag(d)[at].sum()
            if self.k == 4:
                crossed = (d * cross).sum() * sd[0] * sd[1]
                gs += link * crossed
                gl += crossed
        grad = [(2 * gp @ a)[self.lower], (2 * ge @ b)[self.lower], gs]
        if self.noise_link:
            grad.append([gl * (1 - link**2)])
        grad = np.concatenate(grad)
        return (value, grad, beta, m_inverse) if extra else (value, grad)

    def natural(self, theta) -> Parameters:
        a, b, sd, link = self.split(theta)
        *_, beta, beta_cov = self(theta, extra=True)
        unit = np.repeat(self.unit, 2) / np.tile([1.0, self.years], self.k // 2)
        scale = np.outer(unit, unit)
        return Parameters(
            beta * unit,
            a @ a.T * scale,
            b @ b.T * scale,
            sd * self.unit,
            float(link),
            0.0,
            beta_cov * scale,
            self.trained_on,
        )


def _start(k, noise_link, share=0.5) -> np.ndarray:
    lower = np.tril_indices(k)
    factor = np.diag(np.tile([np.sqrt(share), 0.3], k // 2))[lower]
    return np.concatenate([factor, factor, np.full(k // 2, np.log(0.3)), np.zeros(int(noise_link))])


def _combine(field, scan, noise_link):
    """Start of the joint model: the two separate fits, without any link."""
    out = []
    for pick in (0, 1):
        whole = np.zeros((4, 4))
        for at, f in ((0, field), (2, scan)):
            whole[at : at + 2, at : at + 2] = f.problem.split(f.theta)[pick]
        out.append(whole[np.tril_indices(4)])
    return np.concatenate([*out, field.theta[6:7], scan.theta[6:7], np.zeros(int(noise_link))])


def fit(cohort: Cohort, joint: bool, noise_link: bool = True, start=None, tolerance: float = 1e-3) -> Fit:
    """Fit model B (``joint=False``) or model C. A fit that does not converge is returned and says so."""
    problem = Problem(cohort, joint, noise_link)
    if start is None and joint:
        only_field = fit(cohort, False)
        mirrored = replace(cohort, field=cohort.scan, scan=cohort.field, field_t=cohort.scan_t)
        only_scan = fit(mirrored, False)
        start = _combine(only_field, only_scan, problem.noise_link)
    starts = [start] if start is not None else []
    starts += [_start(problem.k, problem.noise_link), _start(problem.k, problem.noise_link, 0.15)]
    best, steps = None, 0
    for s in starts:
        done = optimize.minimize(problem, s, jac=True, method="BFGS", options={"maxiter": 500, "gtol": 1e-4})
        steps += done.nit
        size = float(np.abs(done.jac).max())
        if done.fun < PENALTY:
            gain = np.inf if best is None else best[1].fun - done.fun
            # Starts at the same optimum differ only by rounding: keep the one with the smaller gradient.
            if gain > 1e-6 or (gain > -1e-6 and size < best[0]):
                best = (size, done)
        if best is not None and best[0] < tolerance:
            break
    if best is None:
        raise ArithmeticError("the likelihood could not be evaluated at any start")
    size, done = best
    a, b, sd, link = problem.split(done.x)
    edge = min(np.linalg.eigvalsh(m)[0] / np.linalg.eigvalsh(m)[-1] for m in (a @ a.T, b @ b.T))
    return Fit(
        problem.natural(done.x),
        -float(done.fun),
        size < tolerance,
        bool(edge < 1e-5 or abs(link) > 0.999),
        steps,
        size,
        done.x,
        problem,
    )


# Reported quantities ------------------------------------------------------------


def quantities(p: Parameters) -> dict:
    """Interpretable numbers. SDs and correlations are across eyes: patient part plus eye part."""
    sd = np.sqrt(np.diag(p.total))
    out = {
        "field_rate_mean": p.beta[1],
        "field_rate_sd": sd[1],
        "field_level_sd": sd[0],
        "field_noise_sd": p.noise[0],
    }
    if p.joint:
        out |= {
            "scan_rate_mean": p.beta[3],
            "scan_rate_sd": sd[3],
            "scan_level_sd": sd[2],
            "scan_noise_sd": p.noise[1],
            "rate_link": p.total[1, 3] / max(sd[1] * sd[3], 1e-300),
            "level_link": p.total[0, 2] / max(sd[0] * sd[2], 1e-300),
            "noise_link": p.noise_link,
        }
    return out


BOUNDED = ("rate_link", "level_link", "noise_link")


def _free(name, x):
    if name in BOUNDED:
        return np.arctanh(np.clip(x, -1 + 1e-12, 1 - 1e-12))
    return np.log(max(x, 1e-300)) if name.endswith("_sd") else x


def _back(name, x):
    return np.tanh(x) if name in BOUNDED else np.exp(x) if name.endswith("_sd") else x


def intervals(f: Fit, level: float = 0.95) -> dict:
    """Estimate, low and high of every quantity, from the observed information and the delta method."""
    n, h = len(f.theta), 1e-4
    info = np.empty((n, n))
    for j in range(n):
        step = np.zeros(n)
        step[j] = h
        info[j] = (f.problem(f.theta + step)[1] - f.problem(f.theta - step)[1]) / (2 * h)
    size, vectors = np.linalg.eigh((info + info.T) / 2)
    # Flat directions of a singular covariance change no reported quantity; negative curvature is a failure.
    use = size > 1e-5 * size[-1]
    ok = size[0] > -1e-3 * size[-1]
    cov = (vectors[:, use] / size[use]) @ vectors[:, use].T
    names = list(quantities(f.parameters))
    centre = np.array([_free(k, v) for k, v in quantities(f.parameters).items()])
    slope = np.empty((len(names), n))
    for j in range(n):
        step = np.zeros(n)
        step[j] = h
        ends = [quantities(f.problem.natural(f.theta + s * step)) for s in (1, -1)]
        slope[:, j] = [(_free(k, ends[0][k]) - _free(k, ends[1][k])) / (2 * h) for k in names]
    variance = np.einsum("ij,jk,ik->i", slope, cov, slope)
    for name, at in (("field_rate_mean", 1), ("scan_rate_mean", 3)):
        if name in names:
            variance[names.index(name)] = f.parameters.beta_cov[at, at]
    half = stats.norm.ppf(0.5 + level / 2) * np.sqrt(np.maximum(variance, 0))
    out = {}
    for name, mid, w in zip(names, centre, half, strict=True):
        good = ok and np.isfinite(w)
        out[name] = (
            _back(name, mid),
            _back(name, mid - w) if good else np.nan,
            _back(name, mid + w) if good else np.nan,
        )
    return out


# Forecasts ------------------------------------------------------------


@dataclass
class Forecast:
    """Rows follow the cohort. ``mean`` and ``sd`` are for a field measured at each target time."""

    mean: np.ndarray
    sd: np.ndarray
    state: np.ndarray  # expected noise-free value
    rate: np.ndarray
    rate_sd: np.ndarray


def check_history(p: Parameters, history: Cohort, landmark: float) -> None:
    for values, t in ((history.field, history.field_t), (history.scan, history.scan_t)):
        if np.isfinite(values[:, t > landmark + EPS]).any():
            raise TemporalLeakageError("the history holds a measurement from after the landmark")
    if shared := p.trained_on & set(history.patient.tolist()):
        raise PatientLeakageError(f"{len(shared)} patients are in both training and prediction")


def forecast(p: Parameters, history: Cohort, landmark: float, targets) -> Forecast:
    """Later fields of new patients, from their own history and the population parameters."""
    check_history(p, history, landmark)
    targets = np.asarray(targets, float)
    if (targets <= landmark + EPS).any():
        raise TemporalLeakageError("a target does not follow the landmark")
    n, k = len(history.patient), len(p.beta)
    mean, sd, state = (np.empty((n, len(targets))) for _ in range(3))
    rate, rate_sd = np.empty(n), np.empty(n)
    for g in groups(history, p.joint):
        prior, x = latent_covariance(p, g.eyes), g.x(k)
        v = g.z @ prior @ g.z.T + noise_matrix(g.eye, g.modality, g.t, g.eye, g.modality, g.t, p)
        gain = np.linalg.solve(v, g.z @ prior).T
        residual = g.y - p.beta @ x.T
        effect = residual @ gain.T
        spread = prior - gain @ g.z @ prior
        fixed = np.tile(np.eye(k), (g.eyes, 1)) - gain @ x
        if p.beta_cov is not None:
            spread = spread + fixed @ p.beta_cov @ fixed.T
        for e in range(g.eyes):
            at, rows = slice(k * e, k * e + k), g.rows[:, e]
            own, s = p.beta + effect[:, at], spread[at, at]
            rate[rows], rate_sd[rows] = own[:, 1], np.sqrt(max(s[1, 1], 0))
            for j, target in enumerate(targets):
                h = np.zeros(k)
                h[:2] = 1.0, target
                state[rows, j] = mean[rows, j] = own @ h
                variance = h @ s @ h + p.noise[0] ** 2
                if p.persistence > 0:
                    # Noise that persists carries over from the history to the target.
                    c = noise_matrix(g.eye, g.modality, g.t, np.array([e]), np.zeros(1, int),
                                     np.array([target]), p)[:, 0]  # fmt: skip
                    w = np.linalg.solve(v, c)
                    mean[rows, j] += residual @ w
                    variance -= c @ w + 2 * h @ (gain @ c)[at]
                sd[rows, j] = np.sqrt(variance)
    return Forecast(mean, sd, state, rate, rate_sd)


# Model A ------------------------------------------------------------


def line_noise(cohort: Cohort) -> float:
    """Pooled residual SD of straight lines per eye. The only thing model A takes from other patients."""
    total, df = 0.0, 0
    for y in cohort.field:
        at = np.isfinite(y)
        if at.sum() > 2:
            x = np.column_stack([np.ones(at.sum()), cohort.field_t[at]])
            r = y[at] - x @ np.linalg.lstsq(x, y[at], rcond=None)[0]
            total, df = total + r @ r, df + at.sum() - 2
    return float(np.sqrt(total / df))


def forecast_lines(noise: float, history: Cohort, landmark: float, targets) -> Forecast:
    """Model A: a least-squares line for each eye from its own fields."""
    targets = np.asarray(targets, float)
    if np.isfinite(history.field[:, history.field_t > landmark + EPS]).any():
        raise TemporalLeakageError("the history holds a measurement from after the landmark")
    n = len(history.patient)
    mean, sd = np.full((n, len(targets)), np.nan), np.full((n, len(targets)), np.nan)
    rate, rate_sd = np.full(n, np.nan), np.full(n, np.nan)
    seen = np.isfinite(history.field)
    for mask in np.unique(seen, axis=0):
        if mask.sum() < 2:
            continue
        rows = (seen == mask).all(axis=1)
        x = np.column_stack([np.ones(mask.sum()), history.field_t[mask]])
        inverse = np.linalg.inv(x.T @ x)
        b = history.field[rows][:, mask] @ x @ inverse
        h = np.column_stack([np.ones(len(targets)), targets])
        mean[rows] = b @ h.T
        sd[rows] = noise * np.sqrt(1 + np.einsum("ij,jk,ik->i", h, inverse, h))
        rate[rows], rate_sd[rows] = b[:, 1], noise * np.sqrt(inverse[1, 1])
    return Forecast(mean, sd, mean.copy(), rate, rate_sd)
