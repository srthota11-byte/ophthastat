"""Phase 6B: candidates are screened, selected and only then randomised. All effects are hypothetical.

Time zero is the trial baseline. Screening exams lie before it. Selection sees only the scores made
from screening exams, or a risk score. Trial exams, including the baseline exam, are drawn afterwards.
Patients 0 to n-1 are controls and n to 2n-1 are treated, as in ``trial_data``.
"""

import copy
import itertools
import json
from dataclasses import dataclass
from functools import cache, lru_cache

import numpy as np
import yaml
from scipy import optimize, special

from . import trial_data as base

BLOCK = 50000  # people handled together when cut-offs and estimands are found


# Settings ---------------------------------------------------------------------------------------


def load_settings(root) -> dict:
    s = yaml.safe_load((root / "config" / "enrichment_scenarios.yaml").read_text(encoding="utf-8"))
    s["trials"] = base.load_settings(root)
    return s


DEFAULTS = {
    "population": "literature",
    "strategy": "none",
    "signal": None,
    "fraction": 1.0,
    "effect": "slowing_30",
    "missing": "random_10",
    "schedule": "even_9_24",
    "course": "linear",
}
SHOWN = ("population", "effect", "missing", "schedule", "course")


def design_name(d: dict) -> str:
    """A readable name that also seeds the random numbers. Base-case parts are left out."""
    part = d["strategy"] + (f"_{d['signal']}" if d["signal"] else "")
    if d["strategy"] != "none":
        part += f"_{round(100 * d['fraction'])}"
    return "/".join([part, *(d[k] for k in SHOWN if d[k] != DEFAULTS[k])])


def designs(settings) -> list[dict]:
    """Every design of the scenario matrix, once, with the groups that show it."""
    found = {}
    for block in settings["designs"]:
        every = {k: settings["fractions"] if v == "all" else v for k, v in block.items()}
        keys = [k for k in DEFAULTS if k in every]
        for values in itertools.product(
            *(every[k] if isinstance(every[k], list) else [every[k]] for k in keys)
        ):
            d = DEFAULTS | dict(zip(keys, values, strict=True))
            name = design_name(d)
            old = found.get(name)
            if old:
                old["groups"].append(block["group"])
                old["size"] |= block["size"]
                old["status"] = "sap" if "sap" in (old["status"], block["status"]) else "extension"
            else:
                found[name] = d | {"design": name, "groups": [block["group"]], "size": block["size"],
                                   "status": block["status"]}  # fmt: skip
    return list(found.values())


def resolve(settings, d: dict, null=False) -> dict:
    """Everything the generator needs. The keys that Phase 6A knows keep their Phase 6A meaning."""
    trials, population = settings["trials"], settings["populations"][d["population"]]
    spec = base._merge(trials["families"][population["family"]], population.get("set", {}))
    for part, key in (("effects", "effect"), ("missing", "missing")):
        spec = base._merge(spec, settings[part][d[key]].get("set", {}))
    spec["visits"] = {"schedule": d["schedule"]}
    spec = base.complete(spec, trials, d.get("design") or design_name(d))
    strategy = settings["strategies"][d["strategy"]]
    signal = settings["signals"][d["signal"]] if d["signal"] else None
    spec["screen"] = {
        "score": strategy["score"], "times": strategy["screening"], "fraction": d["fraction"],
        "eyes": settings["eyes"] | {"number": 2},
        "risk_correlation": latent_correlation(settings, spec, signal) if signal else 0.0,
        "risk_baseline_correlation": population.get("risk_baseline_correlation", 0.0),
        "people": settings["run"]["people"], "seed": settings["run"]["seed"],
    }  # fmt: skip
    spec["course"] = d["course"]
    if null:
        spec["effect"] = spec["effect"] | {"size": 0.0}
    return spec


# Accuracy of the risk score ---------------------------------------------------------------------


def observed_slope_noise(settings) -> tuple[np.ndarray, np.ndarray]:
    p = settings["phase5_outcome"]
    eyes = np.asarray(p["eyes"], float)
    return eyes / eyes.sum(), np.asarray(p["standard_error"])


def reliability(settings) -> float:
    """Share of the variance of Phase 5's later slopes that is true variation."""
    share, se = observed_slope_noise(settings)
    true = settings["phase5_outcome"]["slope_sd"] ** 2
    return float(true / (true + (share * se**2).sum()))


def latent_r2(settings, signal: dict) -> float:
    """Share of true-slope variance explained by the best use of the score."""
    if "latent_r2" in signal:
        return float(signal["latent_r2"])
    return min(1.0, signal["observed_r2"] / reliability(settings))


@lru_cache
def _explained(slopes: str, r: float) -> float:
    """Variance share of E[slope | score] when score and slope have normal correlation r."""
    spec = {"slopes": json.loads(slopes)}
    x, w = np.polynomial.hermite_e.hermegauss(80)
    w = w / w.sum()
    # Beyond 8 SD the weights are below 1e-15, and a gamma quantile would be infinite.
    s = base.slopes_from_normal(np.clip(r * x[:, None] + np.sqrt(max(1 - r * r, 0)) * x, -8, 8), spec)
    mean = s @ w
    middle = w @ mean
    full = base.slopes_from_normal(np.clip(x, -8, 8), spec)
    return float((w @ (mean - middle) ** 2) / (w @ (full - w @ full) ** 2))


def latent_correlation(settings, spec, signal: dict) -> float:
    target = latent_r2(settings, signal)
    if target in (0.0, 1.0):
        return target
    text = json.dumps(spec["slopes"], sort_keys=True)
    return float(optimize.brentq(lambda r: _explained(text, r) - target, 0, 1))


def risk_weights(screen: dict, link: float) -> tuple[float, float, float]:
    """Loadings of the score on true slope, true baseline and its own error."""
    r, g = screen["risk_correlation"], screen["risk_baseline_correlation"]
    if r in (0.0, 1.0) and not (r == 0.0 and g and not link):
        g = r * link  # an uninformative or perfect score has no separate link to damage
    slope = (r - g * link) / (1 - link * link)
    level = g - slope * link
    error = 1 - (slope**2 + level**2 + 2 * slope * level * link)
    return slope, level, float(np.sqrt(max(error, 0)))


# Candidates -------------------------------------------------------------------------------------


def _pair(rng, people, r):
    z = rng.standard_normal((people, 2))
    z[:, 1] = r * z[:, 0] + np.sqrt(1 - r * r) * z[:, 1]
    return z


def true_md(baseline, slope, times, start):
    """Untreated course before randomisation. ``baseline`` is the level at the first screening exam."""
    return baseline[..., None] + slope[..., None] * (np.asarray(times) - start)


def exam_noise(rng, md, spec, scale, state=None, times=None):
    """Noise of one series of exams. ``state`` carries persistent noise from one series into the next."""
    noise = spec["noise"]
    unit = rng.standard_normal(md.shape)
    share = noise.get("serial_share", 0)
    if share:
        steady, z = np.empty(md.shape), rng.standard_normal(md.shape)
        value, last = state if state else (None, None)
        for j, t in enumerate(times):
            r = 0.0 if value is None else np.exp(-(t - last) / noise["serial_years"])
            value = z[..., j] if value is None else r * value + np.sqrt(1 - r * r) * z[..., j]
            steady[..., j], last = value, t
        unit = np.sqrt(1 - share) * unit + np.sqrt(share) * steady
        state = (value, last)
    return base.noise_sd(md, spec) * scale[..., None] * unit, state


def patient_scale(rng, people, spec):
    """Each patient's own noise level. The mean square over patients is one."""
    sd = spec["noise"].get("patient_log_sd", 0)
    if not sd:
        return np.ones((people, 1))
    return np.exp(sd * rng.standard_normal((people, 1)) - sd * sd)


def candidates(rng, people, spec) -> dict:
    """Two eyes per person, their screening exams and the score that selection may use.

    A higher score is preferred. Nothing after the last screening exam exists yet.
    """
    screen, link = spec["screen"], spec["baseline"]["slope_correlation"]
    eyes, times = screen["eyes"], np.asarray(screen["times"])
    number = eyes["number"]
    z = _pair(rng, people, eyes["slope_correlation"])[:, :number]
    zb = _pair(rng, people, eyes["baseline_correlation"])[:, :number]
    zb = link * z + np.sqrt(1 - link * link) * zb
    slope, level = base.slopes_from_normal(z, spec), base.baseline_from_normal(zb, spec)
    scale = patient_scale(rng, people, spec)
    out = {"slope": slope, "level": level, "scale": np.broadcast_to(scale, slope.shape), "state": None}
    kind = screen["score"]
    persistent = bool(spec["noise"].get("serial_share"))
    if kind in ("severity", "runin", "variability") or persistent or screen.get("keep_exams"):
        md = true_md(level, slope, times, times[0])
        noise, out["state"] = exam_noise(rng, md, spec, out["scale"], None, times)
        out["exams"] = md + noise
    if kind == "none":
        score = np.zeros(slope.shape)
        score[:, 0] = 1.0  # the study eye is fixed in advance; the two eyes are exchangeable
    elif kind == "random":
        score = np.repeat(rng.random((people, 1)), number, 1)
    elif kind == "severity":
        score = -out["exams"].mean(-1)
    elif kind == "risk":
        a, b, c = risk_weights(screen, link)
        error = _pair(rng, people, eyes["predictor_error_correlation"])[:, :number]
        score = a * z + b * zb + c * error
    elif kind == "runin":
        t = times - times.mean()
        score = -(out["exams"] @ t) / (t @ t)
    elif kind == "variability":
        score = -out["exams"].std(-1, ddof=1)
    else:
        raise ValueError(f"unknown score {kind}")
    out["score"] = score
    return out


def study_eye(c: dict) -> dict:
    """One eye per person: the one with the higher score, and the first eye on a tie."""
    eye = c["score"].argmax(1)
    row = np.arange(len(eye))
    out = {k: c[k][row, eye] for k in ("slope", "level", "scale", "score")}
    if "exams" in c:
        out["exams"] = c["exams"][row, eye]
    if c["state"]:
        out["state"], out["state_time"] = c["state"][0][row, eye], c["state"][1]
    return out


def _key(spec) -> str:
    """The settings on which selection depends. The effect and the trial schedule are not among them."""
    keep = {k: spec[k] for k in ("slopes", "baseline", "noise", "screen", "severity") if k in spec}
    keep["screen"] = {k: v for k, v in spec["screen"].items() if k != "cutoff"}
    return json.dumps(keep, sort_keys=True)


def _people(spec, purpose):
    """Fixed candidates for cut-offs and estimands, in blocks."""
    total, first = spec["screen"]["people"], 0
    while first < total:
        rng = base.stream(spec["screen"]["seed"], "truth", purpose, BLOCK, first // BLOCK)
        yield rng, min(BLOCK, total - first)
        first += BLOCK


@cache
def _cutoff(key: str) -> float:
    spec = json.loads(key)
    fraction = spec["screen"]["fraction"]
    if fraction >= 1:
        return -np.inf
    scores = [study_eye(candidates(rng, n, spec))["score"] for rng, n in _people(spec, "cut-off")]
    return float(np.quantile(np.concatenate(scores), 1 - fraction))


def cutoff(spec) -> float:
    """The score that the stated share of candidates reaches. Fixed before any trial starts."""
    return _cutoff(_key(spec))


def prepared(spec) -> dict:
    """The same settings with the cut-off filled in, so that workers need not find it again."""
    return spec | {"screen": spec["screen"] | {"cutoff": cutoff(spec)}}


def recruit(rng, wanted, spec) -> tuple[dict, int]:
    """Screen people one after another until ``wanted`` are eligible.

    Returns the enrolled patients and the number screened.
    """
    limit, share = spec["screen"].get("cutoff"), spec["screen"]["fraction"]
    if limit is None:
        limit = cutoff(spec)
    batch = int(np.ceil(wanted / share + (4 * np.sqrt(wanted * (1 - share)) / share if share < 1 else 0)))
    kept, screened, have = [], 0, 0
    while have < wanted:
        c = study_eye(candidates(rng, batch, spec))
        index = np.flatnonzero(c["score"] >= limit)[: wanted - have]
        kept.append({k: v[index] if isinstance(v, np.ndarray) else v for k, v in c.items()})
        have += len(index)
        screened += int(index[-1]) + 1 if have == wanted else batch
        batch = max(100, batch // 5)
    out = {k: np.concatenate([p[k] for p in kept]) if isinstance(v, np.ndarray) else v
           for k, v in kept[0].items()}  # fmt: skip
    return out, screened


# Treatment --------------------------------------------------------------------------------------


@lru_cache
def _responder_intercept(slopes: str, share: float, log_odds: float) -> float:
    spec = {"slopes": json.loads(slopes)}
    s = base.slopes_from_normal(special.ndtri((np.arange(20000) + 0.5) / 20000), spec)
    x = -s / abs(spec["slopes"]["mean"])
    return optimize.brentq(lambda a: special.expit(a + log_odds * x).mean() - share, -30, 30)


def benefit(slope, spec, u):
    """Decline prevented per year for a treated patient. ``u`` decides who responds."""
    e = spec["effect"]
    if e["size"] and e["form"] == "responders_slow":
        text = json.dumps(spec["slopes"], sort_keys=True)
        a = _responder_intercept(text, e["size"], e["log_odds"])
        chance = special.expit(a + e["log_odds"] * -slope / abs(spec["slopes"]["mean"]))
        return np.maximum(-slope, 0) * (u < chance)
    return base.benefit(slope, spec, u < e["size"])


def progress(t, shape: str, last: float, moment=None):
    """Years of average decline used up by time t. Every shape reaches ``last`` at the end."""
    if shape == "linear":
        return t
    if shape == "accelerating":
        return np.where(t > 0, t * np.abs(t) / last, t)
    if shape == "decelerating":
        return last * (1 - np.exp(-2 * t / last)) / (1 - np.exp(-2.0))
    if shape == "episodic":
        return last * (t > moment)
    raise ValueError(f"unknown course {shape}")


def treated_time(t, spec, last, moment=None):
    """Decline time under an active effect."""
    onset, shape = spec["effect"]["onset_years"], spec["course"]
    if not onset:
        return progress(t, shape, last, moment)
    gone = progress(t, shape, last, moment) - progress(np.asarray(onset), shape, last, moment)
    return np.where(t > onset, gone, 0.0)


# Trials -----------------------------------------------------------------------------------------


@dataclass
class Trials:
    per_arm: int
    t: np.ndarray
    y: np.ndarray  # (replicate, patient, exam), one study eye
    seen: np.ndarray
    screened: np.ndarray  # people screened per trial
    slope: np.ndarray
    level: np.ndarray
    left: np.ndarray  # share of follow-up reached, from the attended exams
    screening: np.ndarray | None = None  # (replicate, patient, screening exam)


def _observed_log_intercept(spec):
    """Phase 6A's calibration, in unselected controls."""
    keep = {
        k: copy.deepcopy(spec[k])
        for k in ("slopes", "baseline", "noise", "visits", "missing", "times", "severity")
        if k in spec
    }
    keep["noise"].pop("patient_log_sd", None)
    keep["missing"].pop("treated_dropout", None)
    return base._observed_intercept(keep | {"effect": {"size": 0, "form": "shift", "onset_years": 0}})


def dropout(rng, spec, y, realised, treated, times):
    """Which exams are attended. Everyone attends the trial baseline."""
    m, patients, last = spec["missing"], len(realised), times.max()
    seen = np.ones((patients, len(times)), bool)
    shares = {False: m["dropout"], True: m.get("treated_dropout", m["dropout"])}
    if not any(shares.values()):
        return seen
    if m["mechanism"] == "observed":
        u = rng.random((patients, len(times)))
        return base._observed_dropout(y, seen, u, _observed_log_intercept(spec), m["log_odds"])
    u = rng.random((patients, 2))
    chance = np.empty(patients)
    for arm, share in shares.items():
        rows = treated == arm
        chance[rows] = (base.latent_chance(realised[rows], spec, share, m["log_odds"])
                        if m["mechanism"] == "latent" else share)  # fmt: skip
    leaves = np.where(u[:, 0] < chance, u[:, 1] * last, np.inf)
    return (times <= leaves[:, None]) | (times == 0)


def simulate_one(rng, per_arm, spec) -> dict:
    """One trial: screen and select, then randomise, then examine."""
    times, last = np.asarray(spec["times"]), max(spec["times"])
    patients, screen = 2 * per_arm, spec["screen"]
    p, screened = recruit(rng, patients, spec)
    order = rng.permutation(patients)  # random 1:1 allocation, after selection
    p = {k: v[order] if isinstance(v, np.ndarray) else v for k, v in p.items()}
    treated = np.arange(patients) >= per_arm
    gain = benefit(p["slope"], spec, rng.random(patients)) * treated
    moment = rng.random((patients, 1)) * last if spec["course"] == "episodic" else None
    start = p["level"] - p["slope"] * screen["times"][0]  # true level at the trial baseline
    md = (start[:, None] + p["slope"][:, None] * progress(times, spec["course"], last, moment)
          + gain[:, None] * treated_time(times, spec, last, moment))  # fmt: skip
    state = (p["state"], p["state_time"]) if "state" in p else None
    noise, _ = exam_noise(rng, md, spec, p["scale"], state, times)
    y = md + noise
    seen = dropout(rng, spec, y, p["slope"] + gain, treated, times)
    return {"y": y, "seen": seen, "screened": screened, "slope": p["slope"], "level": start,
            "screening": p.get("exams")}  # fmt: skip


def simulate(spec, per_arm, streams) -> Trials:
    done = [simulate_one(rng, per_arm, spec) for rng in streams]
    stacked = {k: np.stack([d[k] for d in done]) for k in ("y", "seen", "slope", "level")}
    times = np.asarray(spec["times"])
    screening = np.stack([d["screening"] for d in done]) if done[0]["screening"] is not None else None
    return Trials(per_arm, times, stacked["y"], stacked["seen"], np.array([d["screened"] for d in done]),
                  stacked["slope"], stacked["level"], (times * stacked["seen"]).max(-1) / times.max(),
                  screening)  # fmt: skip


# Estimands --------------------------------------------------------------------------------------


def average_slope_weight(spec, points=201):
    """Least-squares slope on a fine even grid, Phase 6A's definition of a patient's rate."""
    last = max(spec["times"])
    t = np.linspace(0, last, points)
    return t, (t - t.mean()) / ((t - t.mean()) ** 2).sum()


def rate_factors(spec, draws=20001) -> tuple[float, float]:
    """Average rate per unit of slope, and per unit of benefit, over follow-up."""
    last = max(spec["times"])
    t, w = average_slope_weight(spec)
    moment = (np.arange(draws)[:, None] + 0.5) / draws * last if spec["course"] == "episodic" else None
    plain = np.atleast_2d(progress(t, spec["course"], last, moment)) @ w
    active = np.atleast_2d(treated_time(t, spec, last, moment)) @ w
    return float(plain.mean()), float(active.mean())


@cache
def _enrolled(key: str) -> tuple:
    """Moments of true slopes and noise levels among those selected, and among everyone."""
    spec = json.loads(key)
    limit = _cutoff(key)
    parts = [study_eye(candidates(rng, n, spec)) for rng, n in _people(spec, "enrolled")]
    c = {k: np.concatenate([p[k] for p in parts]) for k in ("slope", "level", "scale", "score")}
    use = c["score"] >= limit
    return tuple(c[k][use] for k in ("slope", "level", "scale"))


def enrolled(spec) -> tuple:
    """True slope, true level at first screening and noise scale of simulated enrolled patients."""
    return _enrolled(_key(spec))


def everyone(spec) -> np.ndarray:
    """True slopes in the population that is screened."""
    rng = base.stream(spec["screen"]["seed"], "truth", "everyone", BLOCK, 0)
    return base.slopes_from_normal(rng.standard_normal(spec["screen"]["people"]), spec)


def mean_benefit(slope, spec) -> float:
    e = spec["effect"]
    if not e["size"]:
        return 0.0
    if e["form"] == "responders":
        return float(e["size"] * np.maximum(-slope, 0).mean())
    if e["form"] == "responders_slow":
        text = json.dumps(spec["slopes"], sort_keys=True)
        a = _responder_intercept(text, e["size"], e["log_odds"])
        chance = special.expit(a + e["log_odds"] * -slope / abs(spec["slopes"]["mean"]))
        return float((np.maximum(-slope, 0) * chance).mean())
    return float(base.benefit(slope, spec, None).mean())


def estimands(spec) -> dict:
    """Difference in mean rate between arms for enrolled patients, and for everyone screened."""
    slope, level, scale = enrolled(spec)
    plain, active = rate_factors(spec)
    whole = everyone(spec)
    return {
        "enrolled": mean_benefit(slope, spec) * active,
        "screened": mean_benefit(whole, spec) * active,
        "enrolled_rate": float(slope.mean()) * plain,
        "screened_rate": float(whole.mean()) * plain,
        "enrolled_slope_sd": float(slope.std()),
        "enrolled_level": float(level.mean()),
        "enrolled_noise": float(np.sqrt((scale**2).mean())),
        "selected_people": len(slope),
    }
