"""Enrichment if the score is better or worse than assumed, and baselines taken some time after screening.

Simulated trials with hypothetical effects. Accuracy against true progression is never observed: Phase 5
gives accuracy against noisy slopes, and the step from one to the other is an assumption.
"""

import copy
import itertools

import numpy as np
from scipy import optimize, stats

from . import enrichment_data as data
from . import enrichment_theory as theory
from . import trial_data as base
from .enrichment_validation import _auroc
from .phase6a import _summary
from .phase6b import analyse, reuse_block

FIELDS = 2  # the score needs the mean of two visual fields per eye


def settings_with(s6: dict, s7: dict) -> dict:
    """Phase 6B's settings with this phase's scores, slope shapes and seed. The original is not changed."""
    s, e = copy.deepcopy(s6), s7["enrichment"]
    s["run"] |= {"seed": s7["run"]["seed"], "people": e["people"]}
    for name, change in e["slopes"].items():
        if change:
            s["populations"][name] = {"family": "literature", "name": name, "set": change}
    return s


def latent(observed, reliability) -> float:
    return min(1.0, observed / reliability)


def _design(s, population, latent_r2, fraction, effect="slowing_30") -> dict:
    s["signals"]["phase 7"] = {"latent_r2": latent_r2}
    d = {"population": population, "strategy": "risk", "signal": "phase 7", "fraction": fraction}
    if latent_r2 is None:
        d = {"population": population, "strategy": "none", "fraction": 1.0, "signal": None}
    return data.resolve(s, data.DEFAULTS | d | {"effect": effect})


def planned(s, population, latent_r2, fraction, effect="slowing_30") -> dict:
    """Closed-form size and burden at 80% power. ``latent_r2`` None means no enrichment."""
    spec = _design(s, population, latent_r2, fraction, effect)
    size = theory.planning_size(spec, 0.8)
    t = np.asarray(spec["times"], float)
    attended = float(1 - spec["missing"]["dropout"] * np.mean(t / t.max()))
    fields = 1 if latent_r2 is None else FIELDS
    n = int(np.ceil(size))
    rate = data.estimands(spec)["enrolled_rate"]
    return {"size": size, "enrolled_rate": rate} | theory.burden(n, fraction, fields, len(t), attended)


def population_of(name) -> str:
    return "literature" if name == "exponential" else name


def calibration_block(s6, s7, shape) -> list[dict]:
    s, e, rows = settings_with(s6, s7), s7["enrichment"], []
    population = population_of(shape)
    plain = planned(s, population, None, 1.0)
    same = planned(s, population, None, 1.0, "constant")
    for fraction in e["fractions"]:
        for reliability in e["reliability"]:  # a benefit in dB that does not depend on the rate
            value = latent(e["observed_r2"]["main"], reliability)
            p = planned(s, population, value, fraction, "constant")
            rows.append(
                {
                    "slopes": shape,
                    "accuracy": "main, constant benefit",
                    "observed_r2": e["observed_r2"]["main"],
                    "reliability": reliability,
                    "latent_r2": value,
                    "fraction": fraction,
                }
                | _against(p, same)
            )
        for (name, seen), reliability in itertools.product(e["observed_r2"].items(), e["reliability"]):
            value = latent(seen, reliability)
            p = planned(s, population, value, fraction)
            rows.append(
                {
                    "slopes": shape,
                    "accuracy": name,
                    "observed_r2": seen,
                    "reliability": reliability,
                    "latent_r2": value,
                    "fraction": fraction,
                }
                | _against(p, plain)
            )
        for value in (0.25, 0.50):
            p = planned(s, population, value, fraction)
            rows.append(
                {
                    "slopes": shape,
                    "accuracy": "hypothetical",
                    "observed_r2": np.nan,
                    "reliability": np.nan,
                    "latent_r2": value,
                    "fraction": fraction,
                }
                | _against(p, plain)
            )
        rows.append(
            {
                "slopes": shape,
                "accuracy": "break-even: total exams",
                "fraction": fraction,
                "latent_r2": break_even(s, population, fraction, plain),
            }
        )
    return rows


def _against(p, plain) -> dict:
    keep = ("per_arm", "patients_randomised", "patients_screened", "total_exams_completed")
    return {k: p[k] for k in keep} | {
        "enrolled_rate": p["enrolled_rate"],
        "randomised_ratio": p["size"] / plain["size"],
        "exams_ratio": p["total_exams_completed"] / plain["total_exams_completed"],
        "plain_per_arm": plain["per_arm"],
        "plain_exams": plain["total_exams_completed"],
    }


def break_even(s, population, fraction, plain) -> float:
    """Latent R2 at which the enriched trial needs as many exams as the plain one. Missing if none does."""

    column = "total_exams_completed"

    def excess(value):
        return planned(s, population, value, fraction)[column] / plain[column] - 1

    low, high = 0.0, 0.9
    if excess(low) <= 0:
        return 0.0
    if excess(high) > 0:
        return np.nan
    return float(optimize.brentq(excess, low, high, xtol=1e-3))


def auroc_table(s6, s7) -> list[dict]:
    """The latent accuracy that Phase 5's AUROC would imply, beside the one that its R2 implies."""
    p, e, rows = s6["phase5_outcome"], s7["enrichment"], []
    share, se = data.observed_slope_noise(s6)
    rng = np.random.default_rng([s7["run"]["seed"], 15])
    n = e["people"]
    z, error, noise = rng.standard_normal((3, n))
    noise = se[rng.choice(len(se), n, p=share)] * noise
    for shape in e["outcome_shapes"]:
        fast = z if shape == "gaussian" else stats.expon.isf(stats.norm.sf(z)) - 1
        true = p["slope_mean"] - p["slope_sd"] * fast
        seen = true + noise
        event = seen < p["fast_below"]

        def auroc(r, event=event):
            return _auroc(r * z + np.sqrt(1 - r * r) * error, event)

        for name in ("low", "estimate", "high"):
            target = e["auroc"][name]
            r = (
                optimize.brentq(lambda r, target=target: auroc(r) - target, 0, 1, xtol=1e-4)
                if auroc(1.0) > target
                else 1.0
            )
            score = r * z + np.sqrt(1 - r * r) * error
            rows.append(
                {
                    "slopes": shape,
                    "auroc": target,
                    "which": name,
                    "share_fast": event.mean(),
                    "latent_r2": np.corrcoef(score, true)[0, 1] ** 2,
                    "observed_r2_implied": np.corrcoef(score, seen)[0, 1] ** 2,
                    "largest_auroc": auroc(1.0),
                }
            )
        weak = s6["signals"]["weak"]["observed_r2"]
        r = np.sqrt(weak / np.corrcoef(z, seen)[0, 1] ** 2)
        rows.append(
            {
                "slopes": shape,
                "auroc": auroc(r),
                "which": "implied by observed R2 0.038",
                "share_fast": event.mean(),
                "latent_r2": (r * np.corrcoef(z, true)[0, 1]) ** 2,
                "observed_r2_implied": weak,
                "largest_auroc": auroc(1.0),
            }
        )
    return rows


def check_specs(s6, s7) -> list[dict]:
    """Designs whose closed-form size is tried in full simulated trials, under the null and the effect."""
    s, e, out = settings_with(s6, s7), s7["enrichment"], []
    for name, reliability, fraction in e["checks"]["designs"]:
        value = latent(e["observed_r2"][name], reliability)
        spec = _design(s, "literature", value, fraction)
        n = int(np.ceil(theory.planning_size(spec, 0.8)))
        for effect in (0.30, 0.0):
            one = data.prepared(spec | {"effect": spec["effect"] | {"size": effect}})
            truth = data.estimands(one)["enrolled"]
            out.append(
                {
                    "accuracy": name,
                    "reliability": reliability,
                    "latent_r2": value,
                    "fraction": fraction,
                    "per_arm": n,
                    "effect": effect,
                    "truth": truth,
                    "spec": one,
                }
            )
    return out


def check_block(s7, case: dict, first, count) -> list[dict]:
    label = f"phase 7 enrichment {case['accuracy']} {case['reliability']} {case['fraction']}"
    streams = [
        base.stream(s7["run"]["seed"], "verify" if case["effect"] else "type_i", label, case["per_arm"], r)
        for r in range(first, first + count)
    ]
    fits = analyse(data.simulate(case["spec"], case["per_arm"], streams))
    key = {k: v for k, v in case.items() if k != "spec"}
    return [key | {"method": m, "replicates": count} | _summary(f, case["truth"]) for m, f in fits.items()]


# Time between screening and the trial baseline ----------------------------------------------------------


def gap_cases(s7) -> list[dict]:
    g = s7["gap"]
    centre = {"serial_share": 0.5, "serial_years": 2.0}
    grid = [
        {"serial_share": a, "serial_years": b}
        for a, b in itertools.product(g["serial_share"], g["serial_years"])
    ]
    grid += [{"serial_share": 0.0, "serial_years": 2.0}] + [centre | {"sd": v} for v in g["noise_sd"]]
    return [
        noise | {"months": m, "strategy": k}
        for noise, m, k in itertools.product(grid, g["months"], g["strategies"])
    ]


def gap_spec(s6, s7, case: dict, null: bool) -> dict:
    """Screening exams keep their spacing. The last one falls ``months`` before the trial baseline."""
    s = settings_with(s6, s7)
    times = np.asarray(s["strategies"][case["strategy"]]["screening"], float)
    moved = np.round(times - times[-1] - case["months"] / 12, 4)
    s["strategies"]["phase 7"] = s["strategies"][case["strategy"]] | {"screening": moved.tolist()}
    noise = {k: case[k] for k in ("serial_share", "serial_years", "sd") if k in case}
    s["populations"]["phase 7"] = {"family": "literature", "name": "gap", "set": {"noise": noise}}
    d = data.DEFAULTS | {"population": "phase 7", "strategy": "phase 7", "fraction": s7["gap"]["fraction"]}
    d["design"] = f"gap {case}"
    return data.resolve(s, d, null)


def gap_truth(s6, s7, case, null) -> tuple[dict, dict]:
    """The settings with their cut-off, and the true rates among those selected. Slow, so done once."""
    spec = data.prepared(gap_spec(s6, s7, case, null))
    e = data.estimands(spec)
    before = np.asarray(spec["screen"]["times"])
    return spec, {
        "truth": e["enrolled"],
        "true_control_rate": e["enrolled_rate"],
        "added_months": case["months"],
        "screening_months": round(-12 * before[0], 1),
        "screening_exams": len(before) * FIELDS,
    }


def gap_block(s7, case, spec, null, about, first, count) -> list[dict]:
    settings = {"run": s7["run"], "reuse": {"per_arm": s7["gap"]["per_arm"]}}
    rows = reuse_block(settings, 0, spec, null, about["truth"], first, count)
    keep = ("separate_baseline", "screening_exam_as_baseline")
    return [case | about | {k: v for k, v in r.items() if k != "case"} for r in rows if r["analysis"] in keep]
