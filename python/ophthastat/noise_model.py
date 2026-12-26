"""One Gaussian mixed model with several forms of measurement noise, fitted by REML.

y = X beta + (patient line) + (eye line) + noise. With constant noise this is the plan's M3. Phase 7
uses the other forms as sensitivity checks only; none of them replaces M3.

``exams`` has patient_id, eye_id, t and y. ``visit`` (a time shared by the two eyes) is needed for noise
that both eyes share on one day. ``level`` (dB) sets the noise SD when noise depends on damage.
"""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import optimize

PARTS = {  # which components each noise name switches on
    "constant": (),
    "level": ("level",),
    "same_day": ("same_day",),
    "serial": ("serial",),
    "level_and_same_day": ("level", "same_day"),
    "heavy_tails": ("heavy_tails",),
}
FIXED = ("one", "t")
SAME_DAY = 0.0014  # years, half a day


@dataclass
class Noise:
    name: str = "constant"
    knots: tuple = (0.0, -6.0, -18.0, -30.0)
    serial_years: float = 1.0
    df: float = 5.0
    steps: int = 12

    @property
    def parts(self):
        return PARTS[self.name]


@dataclass
class Fitted:
    beta: np.ndarray
    cov: np.ndarray
    patient: np.ndarray
    eye: np.ndarray
    sigma: float
    noise: Noise
    extra: dict = field(default_factory=dict)  # level_slopes, same_day, serial_share
    loglik: float = np.nan
    converged: bool = True
    names: tuple = FIXED
    exams: int = 0

    @property
    def slope(self):
        return self.beta[list(self.names).index("t")]

    @property
    def slope_se(self):
        i = list(self.names).index("t")
        return float(np.sqrt(self.cov[i, i]))

    def row(self) -> dict:
        def r(m):
            return m[0, 1] / np.sqrt(m[0, 0] * m[1, 1]) if m[0, 0] * m[1, 1] > 0 else np.nan

        return {
            "intercept_db": self.beta[0],
            "slope_db_per_year": self.slope,
            "slope_se": self.slope_se,
            "patient_intercept_sd": np.sqrt(self.patient[0, 0]),
            "patient_slope_sd": np.sqrt(self.patient[1, 1]),
            "patient_correlation": r(self.patient),
            "eye_intercept_sd": np.sqrt(self.eye[0, 0]),
            "eye_slope_sd": np.sqrt(self.eye[1, 1]),
            "eye_correlation": r(self.eye),
            "residual_sd": self.sigma,
            "log_likelihood": self.loglik,
            "converged": self.converged,
            **{k: v for k, v in self.extra.items() if np.isscalar(v)},
        }


# Noise SD by level -------------------------------------------------------------------------------


def level_basis(level, knots) -> np.ndarray:
    """Piecewise linear in level, zero at the second knot, flat outside the knots."""
    x, k = np.clip(np.asarray(level, float), min(knots), max(knots)), np.sort(knots)
    zero = sorted(knots, reverse=True)[1]
    columns = [np.interp(x, k, (k == j).astype(float)) for j in k if j != zero]
    return np.stack(columns, -1)


def relative_sd(level, noise: Noise, slopes) -> np.ndarray:
    return np.exp(level_basis(level, noise.knots) @ np.asarray(slopes))


# Likelihood --------------------------------------------------------------------------------------


def _blocks(d: pd.DataFrame, x: np.ndarray, noise: Noise, groups: int):
    """Patients of similar size, padded to a common length."""
    order = np.argsort(d.patient_id.to_numpy(), kind="stable")
    people = pd.factorize(d.patient_id.to_numpy()[order])[0]
    start = np.flatnonzero(np.r_[True, people[1:] != people[:-1]])
    size = np.diff(np.r_[start, len(people)])
    eyes = pd.factorize(d.eye_id)[0]
    t, y, w = d.t.to_numpy(float), d.y.to_numpy(float), np.ones(len(d))
    visit = d["visit"].to_numpy(float) if "visit" in d else np.arange(len(d), dtype=float)
    basis = level_basis(d.level, noise.knots) if "level" in noise.parts else None
    ranked = np.argsort(size, kind="stable")
    for part in np.array_split(ranked, min(groups, len(ranked))):
        n = size[part].max()
        real = np.arange(n) < size[part][:, None]
        rows = np.where(real, order[np.minimum(start[part][:, None] + np.arange(n), len(d) - 1)], 0)
        both = real[:, :, None] & real[:, None, :]
        same = both & (eyes[rows][:, :, None] == eyes[rows][:, None, :])
        b = {
            "rows": rows,
            "real": real,
            "t": np.where(real, t[rows], 0.0),
            "same": same,
            "both": both,
            "w": np.where(real, w[rows], 1.0),
            "xy": np.where(real[..., None], np.concatenate([x[rows], y[rows][..., None]], -1), 0.0),
        }
        b["a"], b["ab"] = b["t"][:, :, None] + b["t"][:, None, :], b["t"][:, :, None] * b["t"][:, None, :]
        if "same_day" in noise.parts:
            near = np.abs(visit[rows][:, :, None] - visit[rows][:, None, :]) < SAME_DAY
            b["day"] = both & near
        if "serial" in noise.parts:
            gap = np.abs(t[rows][:, :, None] - t[rows][:, None, :])
            b["serial"] = same * np.exp(-gap / noise.serial_years)
        if basis is not None:
            b["basis"] = basis[rows] * real[..., None]
        yield b


def _unpack(v, noise, one_eye):
    def factor(a):
        root = np.array([[a[0], 0.0], [a[1], a[2]]])
        return root @ root.T

    patient = factor(v[:3])
    eye, k = (np.zeros((2, 2)), 3) if one_eye else (factor(v[3:6]), 6)
    extra = {}
    if "level" in noise.parts:
        m = len(noise.knots) - 1
        extra["level_slopes"], k = v[k : k + m], k + m
    for name in ("same_day", "serial"):
        if name in noise.parts:
            extra[f"{name}_share"], k = 1 / (1 + np.exp(-v[k])), k + 1
    return patient, eye, extra


def _covariance(b, patient, eye, extra):
    v = b["both"] * (patient[0, 0] + patient[0, 1] * b["a"] + patient[1, 1] * b["ab"])
    v = v + b["same"] * (eye[0, 0] + eye[0, 1] * b["a"] + eye[1, 1] * b["ab"])
    n = b["t"].shape[1]
    r = np.broadcast_to(np.eye(n), v.shape)
    for name, key in (("same_day", "day"), ("serial", "serial")):
        if f"{name}_share" in extra:
            s = extra[f"{name}_share"]
            r = (1 - s) * r + s * np.where(b["real"][:, :, None] & b["real"][:, None, :], b[key], np.eye(n))
    sd = 1 / np.sqrt(b["w"])
    if "level_slopes" in extra:
        sd = sd * np.exp(b["basis"] @ extra["level_slopes"])
    return v + r * sd[:, :, None] * sd[:, None, :]


def _reml(v, blocks, noise, one_eye):
    patient, eye, extra = _unpack(v, noise, one_eye)
    logdet, cross, n = 0.0, 0.0, 0
    for b in blocks:
        root = np.linalg.cholesky(_covariance(b, patient, eye, extra))
        z = np.linalg.solve(root, b["xy"])
        logdet += 2 * np.log(np.diagonal(root, axis1=1, axis2=2)).sum()
        cross, n = cross + np.einsum("ijk,ijl->kl", z, z), n + int(b["real"].sum())
    xx, xy, yy = cross[:-1, :-1], cross[:-1, -1], cross[-1, -1]
    beta = np.linalg.solve(xx, xy)
    df = n - len(beta)
    s2 = (yy - xy @ beta) / df
    value = -0.5 * (df * (1 + np.log(2 * np.pi * s2)) + logdet + np.linalg.slogdet(xx)[1])
    return value, beta, s2, patient, eye, extra, np.linalg.inv(xx) * s2, n


def _start(noise, one_eye):
    v = [2.0, 0.0, 0.2] if one_eye else [2.0, 0.0, 0.2, 2.0, 0.0, 0.2]
    if "level" in noise.parts:
        v += [0.0] * (len(noise.knots) - 1)
    return np.array(v + [-1.0] * (("same_day" in noise.parts) + ("serial" in noise.parts)))


def _maximise(blocks, noise, one_eye, start):
    def loss(v):
        try:
            value = -_reml(v, blocks, noise, one_eye)[0]
        except np.linalg.LinAlgError:
            return 1e12
        return value if np.isfinite(value) else 1e12

    return optimize.minimize(
        loss, start, method="L-BFGS-B", options={"maxiter": 400, "ftol": 1e-11, "gtol": 1e-5}
    )


def design(d: pd.DataFrame, covariates=(), plain=()) -> tuple[np.ndarray, tuple]:
    """Columns 1 and t, each covariate with its product with t, and plain columns without one."""
    t, columns, names = d.t.to_numpy(float), [np.ones(len(d)), d.t.to_numpy(float)], ["one", "t"]
    for c in covariates:
        value = d[c].to_numpy(float)
        columns += [value, value * t]
        names += [c, f"{c}:t"]
    for c in plain:
        columns.append(d[c].to_numpy(float))
        names.append(c)
    return np.column_stack(columns), tuple(names)


def with_levels(d: pd.DataFrame, noise: Noise) -> pd.DataFrame:
    """The level of an eye is the mean of the exams supplied, so a forecast never sees its target."""
    if "level" in noise.parts and "level" not in d:
        d = d.assign(level=d.groupby("eye_id").y.transform("mean"))
    return d


def fit(
    d: pd.DataFrame, noise: Noise | str = "constant", covariates=(), plain=(), one_eye=None, start=None
) -> Fitted:
    noise = Noise(noise) if isinstance(noise, str) else noise
    d = with_levels(d, noise)
    if one_eye is None:
        one_eye = d.groupby("patient_id").eye_id.nunique().max() == 1
    x, names = design(d, covariates, plain)
    groups = 1 if len(d) < 400 else 6
    blocks = list(_blocks(d, x, noise, groups))
    v = _start(noise, one_eye) if start is None else np.asarray(start, float)
    if "heavy_tails" not in noise.parts:
        best = _maximise(blocks, noise, one_eye, v)
        return _finish(best, blocks, noise, one_eye, names)
    # Student noise: weights from the expected squared residuals, then an ordinary fit, repeated.
    old = np.inf
    for _ in range(noise.steps):
        best = _maximise(blocks, noise, one_eye, v)
        v = best.x
        value, beta, s2, patient, eye, extra, *_ = _reml(v, blocks, noise, one_eye)
        for b in blocks:
            cov = _covariance(b, patient, eye, extra)
            e = b["xy"][..., -1] - b["xy"][..., :-1] @ beta
            inverse = np.linalg.inv(cov)
            own = 1 / b["w"]  # noise variance over sigma squared
            left = own * np.einsum("ijk,ik->ij", inverse, e)
            spread = own - own * np.diagonal(inverse, axis1=1, axis2=2) * own
            squares = left**2 / s2 + spread
            b["w"] = np.where(b["real"], (noise.df + 1) / (noise.df + squares), 1.0)
        if abs(old - beta[1]) < 1e-5:
            break
        old = beta[1]
    out = _finish(best, blocks, noise, one_eye, names)
    out.loglik = np.nan  # the working likelihood can't be compared with the others
    return out


def _finish(best, blocks, noise, one_eye, names) -> Fitted:
    value, beta, s2, patient, eye, extra, cov, n = _reml(best.x, blocks, noise, one_eye)
    out = Fitted(
        beta,
        cov,
        patient * s2,
        eye * s2,
        float(np.sqrt(s2)),
        noise,
        extra,
        value,
        bool(best.success and best.fun < 1e11),
        names,
        n,
    )
    out.start = best.x
    return out


def best_serial(d, noise: Noise, years) -> Fitted:
    """Serial noise with the duration chosen by likelihood on a fixed grid."""
    fits = [fit(d, Noise(noise.name, noise.knots, y, noise.df, noise.steps)) for y in years]
    best = max(fits, key=lambda f: f.loglik)
    best.extra = best.extra | {"serial_years": best.noise.serial_years}
    return best


# Use of a fit ------------------------------------------------------------------------------------


def noise_covariance(f: Fitted, t, level=None) -> np.ndarray:
    """Noise of one eye's exams. Within one eye, same-day noise is ordinary noise."""
    n = len(t)
    r = np.eye(n)
    if "serial_share" in f.extra:
        s = f.extra["serial_share"]
        gap = np.abs(np.subtract.outer(t, t))
        r = (1 - s) * r + s * np.exp(-gap / f.noise.serial_years)
    sd = f.sigma * (
        relative_sd(level, f.noise, f.extra["level_slopes"]) if "level_slopes" in f.extra else 1.0
    )
    if "heavy_tails" in f.noise.parts:
        sd = sd * np.sqrt(f.noise.df / (f.noise.df - 2))
    return r * np.multiply.outer(np.ones(n) * sd, np.ones(n) * sd)


def forecast(f: Fitted, tasks: pd.DataFrame, histories: pd.DataFrame) -> pd.DataFrame:
    """Mean and SD of the target exam from the eye's own earlier exams."""
    g, rows = f.patient + f.eye, []
    own = histories[histories.same_eye] if "same_eye" in histories else histories
    parts = {k: (h.t.to_numpy(float), h.y.to_numpy(float)) for k, h in own.groupby("eye_id")}
    robust = "heavy_tails" in f.noise.parts
    for eye, when in zip(tasks.eye_id, tasks.target_t, strict=True):
        t, y = parts[eye]
        level = np.full(len(t) + 1, y.mean())
        z = np.column_stack([np.ones(len(t)), t])
        s = noise_covariance(f, np.r_[t, when], level)
        z1 = np.array([1.0, when])
        residual, k = y - z @ f.beta[:2], z @ g @ z1 + s[:-1, -1]
        noise = s[:-1, :-1]
        if robust:  # the same weights as in the fit
            scale, w = f.sigma**2, np.ones(len(t))
            for _ in range(20):
                inverse = np.linalg.inv(z @ g @ z.T + np.diag(scale / w))
                own_var = scale / w
                left = own_var * (inverse @ residual)
                squares = (left**2 + own_var - own_var**2 * np.diag(inverse)) / scale
                w = (f.noise.df + 1) / (f.noise.df + squares)
            noise = np.diag(scale / w)
        weight = np.linalg.solve(z @ g @ z.T + noise, k)
        variance = z1 @ g @ z1 + s[-1, -1] - k @ weight
        rows.append((eye, z1 @ f.beta[:2] + weight @ residual, np.sqrt(variance)))
    return pd.DataFrame(rows, columns=["eye_id", "mean", "sd"])


# Synthetic exams on given visit times --------------------------------------------------------------


def random_lines(rng, d: pd.DataFrame, p: dict, shape="normal") -> tuple[np.ndarray, np.ndarray]:
    """True level and slope of the eye behind every row."""

    def pair(level, n, skew):
        a, b, r = p[f"{level}_intercept_sd"], p[f"{level}_slope_sd"], p.get(f"{level}_correlation") or 0.0
        r = 0.0 if np.isnan(r) else r
        z = rng.standard_normal((n, 2))
        if skew:  # a long tail of fast loss, same mean and SD
            tail = p.get("tail_sd", b) / b
            z[:, 1] = tail * (1 - rng.exponential(size=n)) + np.sqrt(max(1 - tail**2, 0)) * z[:, 1]
        return np.column_stack([a * z[:, 0], b * (r * z[:, 0] + np.sqrt(1 - r * r) * z[:, 1])])

    person, people = pd.factorize(d.patient_id)
    eye, eyes = pd.factorize(d.eye_id)
    effect = pair("patient", len(people), shape == "skewed")[person] + pair("eye", len(eyes), False)[eye]
    return p["intercept_db"] + effect[:, 0], p["slope_db_per_year"] + effect[:, 1]


def random_noise(rng, d: pd.DataFrame, p: dict, true_md, kind: dict) -> np.ndarray:
    """Noise of one of the studied forms. ``kind`` holds the settings of each part."""
    n = len(d)
    unit = rng.standard_normal(n)
    if kind.get("df"):
        unit = unit * np.sqrt((kind["df"] - 2) / rng.chisquare(kind["df"], n))
    if kind.get("same_day_share"):
        s = kind["same_day_share"]
        key = pd.factorize(
            d.patient_id.astype(str) + "/" + np.round(d.visit * 365.25).astype(int).astype(str)
        )[0]
        unit = np.sqrt(1 - s) * unit + np.sqrt(s) * rng.standard_normal(key.max() + 1)[key]
    if kind.get("serial_share"):
        s, eye, t = kind["serial_share"], pd.factorize(d.eye_id)[0], d.t.to_numpy()
        z, steady = rng.standard_normal(n), np.empty(n)
        for i in range(n):  # rows of one eye are neighbours, in time order
            r = np.exp(-(t[i] - t[i - 1]) / kind["serial_years"]) if i and eye[i] == eye[i - 1] else 0.0
            steady[i] = r * steady[i - 1] + np.sqrt(1 - r * r) * z[i] if r else z[i]
        unit = np.sqrt(1 - s) * unit + np.sqrt(s) * steady
    sd = p["residual_sd"]
    if kind.get("level_slopes") is not None:
        sd = sd * np.exp(level_basis(true_md, kind["knots"]) @ np.asarray(kind["level_slopes"]))
    if kind.get("residuals") is not None:  # draw from the residuals of exams at a similar level
        cuts, pools = kind["residuals"]
        band = np.digitize(true_md, cuts)
        out = np.empty(n)
        for j in np.unique(band):
            rows = band == j
            out[rows] = rng.choice(pools[j], rows.sum())
        return out
    return sd * unit


def synthetic(rng, d: pd.DataFrame, p: dict, shape="normal", kind=None) -> pd.DataFrame:
    """Invented outcomes on the visit times of ``d``."""
    d = d.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True)
    level, slope = random_lines(rng, d, p, shape)
    true = level + slope * d.t.to_numpy()
    return d.assign(y=true + random_noise(rng, d, p, true, kind or {}), true_slope=slope)
