"""Synthetic two-arm trials. Every treatment effect is hypothetical.

Arrays are indexed (replicate, patient, eye, exam). Patients 0 to n-1 are controls and n to 2n-1 are
treated. A replicate's random numbers depend only on its own key, never on the block it was run in.
"""

import copy
import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import yaml
from scipy import optimize, special

PURPOSES = {"type_i": 1, "recheck": 2, "estimation": 3, "power": 4, "verify": 5, "validation": 6, "truth": 7}
GRID = np.linspace(0, 1, 201)


# Settings ---------------------------------------------------------------------------------------


def load_settings(root) -> dict:
    return yaml.safe_load((root / "config" / "trial_scenarios.yaml").read_text(encoding="utf-8"))


def _merge(base: dict, changes: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in changes.items():
        out[key] = _merge(out[key], value) if isinstance(value, dict) and out.get(key) else value
    return out


def resolve(settings: dict, name: str) -> dict:
    """Everything the generator needs for one scenario, with the family defaults filled in."""
    entry = settings["scenarios"][name]
    spec = _merge(settings["families"][entry["family"]], entry.get("set", {}))
    return complete(spec, settings, name)


def complete(spec: dict, settings: dict, name: str) -> dict:
    spec["name"] = name
    schedule = spec["visits"]["schedule"]
    times = settings["schedules"][schedule] if isinstance(schedule, str) else schedule
    spec["times"] = [float(t) for t in times]
    if spec["noise"].get("shape") == "severity":
        spec["severity"] = settings["severity_noise"]
    return spec


def resolve_structure_function(settings: dict, name: str) -> dict:
    """MD from the literature base case, with an RNFL series beside it."""
    entry = settings["structure_function"][name]
    spec = complete(copy.deepcopy(settings["families"]["literature"]), settings, name)
    spec["effect"]["size"] = entry["effect"]["md"]
    spec["rnfl"] = _merge(settings["rnfl"], entry.get("set", {})) | {"effect": entry["effect"]["rnfl"]}
    return spec


def without_effect(spec: dict) -> dict:
    out = copy.deepcopy(spec)
    out["effect"]["size"] = 0.0
    if "rnfl" in out:
        out["rnfl"]["effect"] = 0.0
    return out


# Random numbers ---------------------------------------------------------------------------------


def scenario_key(name: str) -> int:
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], "big")


def stream(seed: int, purpose: str, name: str, per_arm: int, replicate: int) -> np.random.Generator:
    key = (PURPOSES[purpose], scenario_key(name), per_arm, replicate)
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed, spawn_key=key)))


def _draw(streams, wanted: dict) -> dict:
    """Fill one array per component, replicate by replicate, always in the same order."""
    out = {name: np.empty((len(streams), *shape)) for name, (_, shape) in wanted.items()}
    for i, rng in enumerate(streams):
        for name, (kind, shape) in wanted.items():
            if kind == "normal":
                rng.standard_normal(out=out[name][i])
            elif kind == "uniform":
                rng.random(out=out[name][i])
            else:  # chi-square with the given degrees of freedom
                out[name][i] = 2 * rng.standard_gamma(kind / 2, shape)
    return out


# Patients ---------------------------------------------------------------------------------------


def slopes_from_normal(z, spec: dict):
    """True slopes in units per year. A larger z always means faster decline."""
    s = spec["slopes"]
    mean, sd, shape = s["mean"], s.get("sd"), s["shape"]
    if shape == "exponential":
        return mean * -special.log_ndtr(-z)
    if shape == "gamma":
        k = (mean / sd) ** 2
        return mean / k * special.gammaincinv(k, special.ndtr(z))
    if shape == "gaussian":
        return mean - sd * z
    if shape == "log-gamma":
        k = s["k"]
        scale = sd / np.sqrt(special.polygamma(1, k))
        logs = np.log(special.gammaincinv(k, special.ndtr(-z)))
        return mean + scale * (logs - special.digamma(k))
    raise ValueError(f"unknown slope shape {shape}")


def baseline_from_normal(z, spec: dict):
    """Truncated exponential between the best and worst MD. A larger z means worse."""
    b = spec["baseline"]
    reach = 1 - np.exp((b["worst"] - b["best"]) / b["scale"])
    return b["best"] + b["scale"] * np.log1p(-reach * special.ndtr(z))


def benefit(true_slope, spec: dict, responder=None):
    """Decline prevented per year. Zero for a stable or improving patient unless the effect is a shift."""
    e = spec["effect"]
    if e["size"] == 0:
        return np.zeros_like(true_slope)
    if e["form"] == "shift":
        return np.full_like(true_slope, e["size"] * abs(spec["slopes"]["mean"]))
    prevented = np.maximum(-true_slope, 0)
    if e["form"] == "proportional":
        return e["size"] * prevented
    if e["form"] == "responders":
        return prevented * responder
    raise ValueError(f"unknown effect form {e['form']}")


def course(t, true_slope, gain, onset=0.0, stop=np.inf, surgery=np.inf, slowing=0.0):
    """True change since baseline at time t."""

    def before_surgery(t):
        return true_slope * t + gain * np.maximum(np.minimum(t, stop) - onset, 0)

    if slowing == 0:
        return before_surgery(t)
    at_surgery = before_surgery(np.minimum(t, surgery))
    return at_surgery + (1 - slowing) * (before_surgery(t) - at_surgery)


# Noise ------------------------------------------------------------------------------------------


@lru_cache
def _severity_scale(md: tuple, sd: tuple, best: float, worst: float, scale: float) -> float:
    """Root mean square of the raw noise shape over the trial baseline."""
    spec = {"baseline": {"best": best, "worst": worst, "scale": scale}}
    u = (np.arange(20000) + 0.5) / 20000
    return float(np.sqrt(np.mean(np.interp(baseline_from_normal(special.ndtri(u), spec), md, sd) ** 2)))


def noise_sd(true_md, spec: dict):
    """Noise SD at the true MD. It never uses an observed value."""
    noise = spec["noise"]
    if noise.get("shape") != "severity":
        return noise["sd"]
    s, b = spec["severity"], spec["baseline"]
    raw = _severity_scale(tuple(s["md"]), tuple(s["sd"]), b["best"], b["worst"], b["scale"])
    return noise["sd"] / raw * np.interp(true_md, s["md"], s["sd"])


def _serial(z, times, years):
    """Stationary noise of unit variance whose correlation fades with time."""
    out = z.copy()
    for j in range(1, len(times)):
        r = np.exp(-(times[j] - times[j - 1]) / years)
        out[..., j] = r * out[..., j - 1] + np.sqrt(1 - r * r) * z[..., j]
    return out


# Missing data -----------------------------------------------------------------------------------


def _cached(function):
    """Cache on the JSON form of a settings dictionary."""

    @lru_cache
    def inner(text):
        return function(json.loads(text))

    return lambda spec: inner(json.dumps(spec, sort_keys=True))


def _overall_chance(intercept, log_odds, slopes, mean):
    return special.expit(intercept + log_odds * (-slopes / abs(mean)))


@_cached
def _latent_intercept(key: dict) -> float:
    u = (np.arange(20000) + 0.5) / 20000
    slopes = slopes_from_normal(special.ndtri(u), key)
    mean = key["slopes"]["mean"]
    return optimize.brentq(
        lambda a: _overall_chance(a, key["log_odds"], slopes, mean).mean() - key["overall"], -20, 20
    )


def latent_chance(true_slope, spec, overall, log_odds):
    """Chance of an event that is more likely in patients who truly decline faster."""
    key = {"slopes": spec["slopes"], "overall": overall, "log_odds": log_odds}
    return _overall_chance(_latent_intercept(key), log_odds, true_slope, spec["slopes"]["mean"])


def _observed_dropout(y, seen, u, intercept, log_odds):
    """Leave after an attended exam, more often if MD has been seen to fall since baseline."""
    here = np.ones(seen.shape[:-1], bool)
    for j in range(1, seen.shape[-1] - 1):
        loss = np.maximum(y[..., 0] - y[..., j], 0)
        here = here & (u[..., j] >= special.expit(intercept + log_odds * loss))
        seen[..., j + 1] &= here
    return seen


@_cached
def _observed_intercept(spec: dict) -> float:
    """Fixed-seed calibration on 20,000 controls, so that the control arm reaches the stated dropout."""
    control = without_effect(spec) | {"missing": {"dropout": 0.0, "mechanism": "random"}}
    trial = simulate(control, 10000, [stream(0, "truth", "observed dropout", 10000, 0)])
    u = np.random.default_rng(1).random(trial.y.shape[:2] + trial.y.shape[3:])
    y, all_seen = trial.y[:, :, 0], np.ones_like(trial.seen)

    def gap(a):
        left = _observed_dropout(y, all_seen.copy(), u, a, spec["missing"]["log_odds"])
        return (~left[..., -1]).mean() - spec["missing"]["dropout"]

    low, high = -12.0, 0.0
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if gap(middle) < 0 else (low, middle)
    return (low + high) / 2


# Trials -----------------------------------------------------------------------------------------


@dataclass
class Trials:
    """A block of simulated trials. ``t`` is (exam,) or, with visit windows, (replicate, patient, exam)."""

    per_arm: int
    t: np.ndarray
    y: np.ndarray  # (replicate, patient, eye, exam)
    seen: np.ndarray  # (replicate, patient, exam)
    before_event: np.ndarray | None  # exams before stopping the drug or surgery
    true_slope: np.ndarray
    baseline: np.ndarray
    rnfl: np.ndarray | None = None  # (replicate, patient, exam)


def simulate(spec: dict, per_arm: int, streams: list) -> Trials:
    times = np.asarray(spec["times"])
    patients, exams, last = 2 * per_arm, len(times), times.max()
    noise, missing, effect = spec["noise"], spec["missing"], spec["effect"]
    events, eyes = spec.get("events", {}), spec.get("eyes", {"number": 1})
    window, rnfl, number = spec["visits"].get("window_years", 0), spec.get("rnfl"), eyes["number"]
    shape = (patients, number, exams)

    wanted = {"slope": ("normal", (patients, number)), "baseline": ("normal", (patients, number))}
    if effect["form"] == "responders":
        wanted["responder"] = ("uniform", (patients, 1))
    wanted["noise"] = ("normal", shape)
    if noise["shape"] == "t":
        wanted["mix"] = (noise["df"], shape)
    if noise.get("serial_share"):
        wanted["serial"] = ("normal", shape)
    if noise.get("visit_share"):
        wanted["visit"] = ("normal", (patients, 1, exams))
    if window:
        wanted["window"] = ("uniform", (patients, exams))
    if events.get("stopping"):
        wanted["stop"] = ("uniform", (patients, 2))
    if events.get("surgery"):
        wanted["surgery"] = ("uniform", (patients, 2))
    if missing["dropout"]:
        observed = missing["mechanism"] == "observed"
        wanted["dropout"] = ("uniform", (patients, exams if observed else 2))
    if missing.get("skipped"):
        wanted["skipped"] = ("uniform", (patients, exams))
    if rnfl:
        wanted |= {"r_slope": ("normal", (patients,)), "r_baseline": ("normal", (patients,)),
                   "r_floor": ("normal", (patients,)), "r_noise": ("normal", (patients, exams))}  # fmt: skip
    raw = _draw(streams, wanted)

    # Patients
    z, zb = raw["slope"], raw["baseline"]
    if number == 2:
        for values, r in ((z, eyes["slope_correlation"]), (zb, eyes["baseline_correlation"])):
            values[..., 1] = r * values[..., 0] + np.sqrt(1 - r * r) * values[..., 1]
    link = spec["baseline"]["slope_correlation"]
    if link:
        zb = link * z + np.sqrt(1 - link * link) * zb
    true_slope, baseline = slopes_from_normal(z, spec), baseline_from_normal(zb, spec)
    treated = np.arange(patients) >= per_arm
    responder = raw["responder"] < effect["size"] if "responder" in raw else None
    gain = benefit(true_slope, spec, responder) * treated[:, None]

    # Visits
    t = times
    if window:
        t = times + (times > 0) * window * (2 * raw["window"] - 1)
    at = t if t.ndim == 1 else t[:, :, None, :]

    # Events and true course
    never = np.full((len(streams), patients, 1, 1), np.inf)
    stop, surgery = never, never
    if "stop" in raw:
        u = raw["stop"]
        stop = np.where(u[..., 0] < events["stopping"], u[..., 1] * last, np.inf)[:, :, None, None]
    if "surgery" in raw:
        u = raw["surgery"]
        chance = latent_chance(true_slope[..., 0], spec, events["surgery"], events["surgery_log_odds"])
        surgery = np.where(u[..., 0] < chance, u[..., 1] * last, np.inf)[:, :, None, None]
    md = baseline[..., None] + course(
        at, true_slope[..., None], gain[..., None], effect["onset_years"], stop, surgery,
        events.get("surgery_slowing", 0.0) if "surgery" in raw else 0.0,
    )  # fmt: skip

    # Noise
    unit = raw["noise"]
    if "mix" in raw:
        unit = unit * np.sqrt((noise["df"] - 2) / raw["mix"])
    if "serial" in raw:
        share = noise["serial_share"]
        steady = _serial(raw["serial"], times, noise["serial_years"])
        unit = np.sqrt(1 - share) * unit + np.sqrt(share) * steady
    if "visit" in raw:
        share = noise["visit_share"]
        unit = np.sqrt(1 - share) * unit + np.sqrt(share) * raw["visit"]
    y = md + noise_sd(md, spec) * unit
    if "learning" in spec:
        y = y - spec["learning"]["first_exam_db"] * spec["learning"]["fade"] ** np.arange(exams)

    # Missing exams
    seen = np.ones((len(streams), patients, exams), bool)
    if missing["dropout"]:
        u = raw["dropout"]
        if missing["mechanism"] == "observed":
            key = {k: v for k, v in spec.items() if k not in ("name", "effect", "description")}
            intercept = _observed_intercept(key | {"effect": {"size": 0, "form": "shift", "onset_years": 0}})
            seen = _observed_dropout(y[:, :, 0], seen, u, intercept, missing["log_odds"])
        else:
            chance = missing["dropout"]
            if missing["mechanism"] == "latent":
                realised = true_slope[..., 0] + gain[..., 0]
                chance = latent_chance(realised, spec, missing["dropout"], missing["log_odds"])
            leaves = np.where(u[..., 0] < chance, u[..., 1] * last, np.inf)
            seen = (t if t.ndim == 3 else times[None, None]) <= leaves[..., None]
            seen[..., times == 0] = True
    if "skipped" in raw:
        seen = seen & ((raw["skipped"] >= missing["skipped"]) | (times == 0))

    before_event = None
    if events:
        before_event = seen & (times <= np.minimum(stop, surgery)[:, :, 0])

    out = Trials(per_arm, t, y, seen, before_event, true_slope, baseline)
    if rnfl:
        out.rnfl = _rnfl(rnfl, raw, z[..., 0], unit[:, :, 0], times, treated)
    return out


def _rnfl(settings, raw, md_z, md_noise, times, treated):
    r, c, b = settings["slope_correlation"], settings["noise_correlation"], settings["baseline"]
    slope = slopes_from_normal(r * md_z + np.sqrt(1 - r * r) * raw["r_slope"], settings)
    slope = slope * (1 - settings["effect"] * treated)
    start = b["mean"] + b["sd"] * raw["r_baseline"]
    floor = -np.inf
    if settings["floor"]:
        floor = settings["floor"]["mean"] + settings["floor"]["sd"] * raw["r_floor"]
        start = np.maximum(start, floor)
        floor = floor[..., None]
    truth = np.maximum(start[..., None] + slope[..., None] * times, floor)
    return truth + settings["noise_sd"] * (c * md_noise + np.sqrt(1 - c * c) * raw["r_noise"])


# Estimands --------------------------------------------------------------------------------------


def true_difference(spec: dict, seed: int = 0, patients: int = 200000, ignore_events: bool = False) -> float:
    """Difference in mean slope of the true courses over the whole follow-up, all patients.

    The same patients are taken under both arms. Straight courses have an exact answer.
    """
    effect, events = spec["effect"], spec.get("events", {})
    if effect["size"] == 0:
        return 0.0
    exact = effect["size"] * abs(spec["slopes"]["mean"])
    one_signed = spec["slopes"]["shape"] in ("exponential", "gamma")
    straight = effect["onset_years"] == 0 and (not events or ignore_events)
    if straight and (one_signed or effect["form"] == "shift"):
        return exact
    rng = stream(seed, "truth", spec["name"], patients, 0)
    z, u, v = rng.standard_normal(patients), rng.random((patients, 2)), rng.random((patients, 2))
    slope, last = slopes_from_normal(z, spec), max(spec["times"])
    gain = benefit(slope, spec, rng.random(patients) < effect["size"])
    stop = surgery = np.full(patients, np.inf)
    if events.get("stopping") and not ignore_events:
        stop = np.where(u[:, 0] < events["stopping"], u[:, 1] * last, np.inf)
    if events.get("surgery") and not ignore_events:
        chance = latent_chance(slope, spec, events["surgery"], events["surgery_log_odds"])
        surgery = np.where(v[:, 0] < chance, v[:, 1] * last, np.inf)
    t = GRID * last
    weight = (t - t.mean()) / ((t - t.mean()) ** 2).sum()
    slowing = events.get("surgery_slowing", 0.0) if not ignore_events else 0.0
    shared = (effect["onset_years"], stop[:, None], surgery[:, None], slowing)
    total = 0.0
    for arm, sign in ((gain, 1), (np.zeros(patients), -1)):
        for rows in np.array_split(np.arange(patients), 20):
            part = [x[rows] if isinstance(x, np.ndarray) else x for x in shared]
            total += sign * (course(t, slope[rows, None], arm[rows, None], *part) @ weight).sum()
    return float(total / patients)
