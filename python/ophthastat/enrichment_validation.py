"""Phase 6B checks of the generator and of selection, before any power is calculated."""

import json

import numpy as np
import pandas as pd
from scipy import stats

from . import enrichment_data as data
from . import enrichment_theory as theory
from . import trial_analysis as analysis
from . import trial_data as base
from . import trial_theory
from .trial_validation import _mean


def _rng(settings, label):
    return base.stream(settings["run"]["seed"], "validation", label, 0, 0)


def _streams(settings, label, per_arm, first, count):
    seed = settings["run"]["seed"]
    return [base.stream(seed, "validation", label, per_arm, r) for r in range(first, first + count)]


def _row(part, design, quantity, setting, found, mcse):
    return {"part": part, "design": design, "quantity": quantity, "setting": setting, "found": found,
            "mcse": mcse, "within_3_mcse": bool(abs(found - setting) <= 3 * mcse + 1e-12)}  # fmt: skip


def spec_of(settings, **changes):
    return data.resolve(settings, data.DEFAULTS | changes)


# Accuracy of the risk score ---------------------------------------------------------------------


def _auroc(score, event) -> float:
    ranks = stats.rankdata(score)
    n1, n0 = event.sum(), (~event).sum()
    return float((ranks[event].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def signal_accuracy(settings, people=2000000) -> pd.DataFrame:
    """Phase 5's setting rebuilt: noisy later slopes, and what each score then achieves against them."""
    p, rows = settings["phase5_outcome"], []
    share, se = data.observed_slope_noise(settings)
    for name, signal in settings["signals"].items():
        rng = _rng(settings, f"signal {name}")
        uwhvf = spec_of(settings, population="uwhvf", strategy="risk", signal=name)
        r = uwhvf["screen"]["risk_correlation"]
        z, error = rng.standard_normal((2, people))
        score = r * z + np.sqrt(1 - r * r) * error
        true = p["slope_mean"] - p["slope_sd"] * z
        seen = true + se[rng.choice(len(se), people, p=share)] * rng.standard_normal(people)
        observed = np.corrcoef(score, seen)[0, 1] ** 2
        exponential = spec_of(settings, strategy="risk", signal=name)["screen"]["risk_correlation"]
        text = json.dumps(settings["trials"]["families"]["literature"]["slopes"], sort_keys=True)
        rows.append({
            "signal": name, "basis": signal["basis"], "target_observed_r2": signal.get("observed_r2"),
            "simulated_observed_r2": observed, "target_latent_r2": data.latent_r2(settings, signal),
            "simulated_latent_r2": np.corrcoef(score, true)[0, 1] ** 2,
            "latent_r2_exponential_slopes": data._explained(text, exponential) if exponential < 1 else 1.0,
            "simulated_auroc_fast": _auroc(score, seen < p["fast_below"]),
            "share_fast_observed": (seen < p["fast_below"]).mean(), "reliability": data.reliability(settings),
        })  # fmt: skip
    d = pd.DataFrame(rows)
    d["observed_r2_error"] = d.simulated_observed_r2 - d.target_observed_r2
    d["latent_r2_error"] = d.simulated_latent_r2 - d.target_latent_r2
    # Phase 5 measured AUROC 0.65 (0.56 to 0.73) for the weak score.
    low, high = p["observed_auroc"]["low"], p["observed_auroc"]["high"]
    d["auroc_inside_phase5_interval"] = np.where(
        d.signal == "weak", d.simulated_auroc_fast.between(low, high), None
    )
    return d


# Selection --------------------------------------------------------------------------------------


def selection_formulas(settings) -> pd.DataFrame:
    """One eye, normal slopes: simulated selection against the textbook result."""
    rows = []
    for signal in ("weak", "strong"):
        for fraction in (0.1, 0.25, 0.5):
            spec = spec_of(settings, population="uwhvf", strategy="risk", signal=signal, fraction=fraction)
            spec["screen"]["eyes"] = spec["screen"]["eyes"] | {"number": 1}
            slope = data.enrolled(spec)[0]
            mean, sd, n = spec["slopes"]["mean"], spec["slopes"]["sd"], len(slope)
            shift, factor = theory.gaussian_selection(spec["screen"]["risk_correlation"], fraction)
            label = f"{signal} score, {fraction:.0%} selected, one eye"
            limit_error = np.sqrt(fraction * (1 - fraction) / spec["screen"]["people"]) / fraction
            rows.append(_row("selection", label, "mean true slope (dB/year)", mean - shift * sd, slope.mean(),
                             np.hypot(slope.std() / np.sqrt(n), sd * shift * limit_error)))  # fmt: skip
            rows.append(
                _row(
                    "selection",
                    label,
                    "SD of true slopes (dB/year)",
                    sd * np.sqrt(factor),
                    slope.std(),
                    slope.std() / np.sqrt(2 * n) + sd * limit_error * 0.1,
                )
            )
    return pd.DataFrame(rows)


def negative_controls(settings) -> pd.DataFrame:
    """Selection that knows nothing about progression must not find faster patients."""
    rows = []
    wanted = [
        ("random", None, "literature"),
        ("risk", "none", "literature"),
        ("severity", None, "literature"),
        ("low_variability", None, "unequal_noise"),
        ("low_variability", None, "literature"),
    ]
    for strategy, signal, population in wanted:
        for fraction in settings["fractions"]:
            spec = spec_of(
                settings, strategy=strategy, signal=signal, fraction=fraction, population=population
            )
            slope = data.enrolled(spec)[0]
            rows.append(
                _row(
                    "negative control",
                    data.design_name(
                        data.DEFAULTS
                        | {
                            "strategy": strategy,
                            "signal": signal,
                            "fraction": fraction,
                            "population": population,
                        }
                    ),
                    "mean true slope of the enrolled (dB/year)",
                    spec["slopes"]["mean"],
                    *_mean(slope),
                )
            )
    # The study eye is chosen without the outcome: with no score, both eyes are equally likely to be faster.
    spec = spec_of(settings, strategy="risk", signal="none")
    c = data.candidates(_rng(settings, "study eye"), 200000, spec)
    row = np.arange(200000)
    chosen = c["score"].argmax(1)
    gap = c["slope"][row, chosen] - c["slope"][row, 1 - chosen]
    rows.append(
        _row(
            "negative control",
            "study eye, no signal",
            "study eye minus fellow eye, true slope",
            0,
            *_mean(gap),
        )
    )
    return pd.DataFrame(rows)


# Trials -----------------------------------------------------------------------------------------


def separation(settings, count=300, per_arm=400) -> pd.DataFrame:
    """Randomisation, screening counts, and independence of screening and trial baseline noise."""
    rows = []
    cases = [("severity", None, 0.25, "noise_197"), ("runin_12", None, 0.25, "noise_197"),
             ("risk", "strong", 0.25, "literature"), ("runin_12", None, 0.25, "persistent")]  # fmt: skip
    for strategy, signal, fraction, population in cases:
        d = data.DEFAULTS | {
            "strategy": strategy,
            "signal": signal,
            "fraction": fraction,
            "population": population,
        }
        name, spec = data.design_name(d), data.prepared(data.resolve(settings, d, null=True))
        t = data.simulate(spec, per_arm, _streams(settings, f"separation {name}", per_arm, 0, count))
        arm = lambda x: x[:, per_arm:].mean(1) - x[:, :per_arm].mean(1)  # noqa: E731
        rows.append(_row("randomisation", name, "true slope, treated minus control", 0, *_mean(arm(t.slope))))
        rows.append(
            _row("randomisation", name, "true baseline MD, treated minus control", 0, *_mean(arm(t.level)))
        )
        mean, sd = theory.screened_moments(2 * per_arm, fraction)
        # The cut-off comes from finitely many people, so the true share differs slightly from the stated one.
        limit_error = mean * np.sqrt((1 - fraction) / (fraction * spec["screen"]["people"]))
        rows.append(
            _row(
                "screening",
                name,
                "people screened per trial",
                mean,
                t.screened.mean(),
                np.hypot(sd / np.sqrt(count), limit_error),
            )
        )
        near = t.slope - t.slope.mean(1, keepdims=True)
        rows.append(
            _row(
                "independence",
                name,
                "covariance of true slopes of neighbouring patients",
                -near.var() / (2 * per_arm - 1),
                *_mean((near[:, 1:] * near[:, :-1]).mean(1)),
            )
        )
        if t.screening is not None:
            times = np.asarray(spec["screen"]["times"])
            before = t.screening[..., -1] - (t.level + t.slope * times[-1])
            noise = t.y[..., 0] - t.level
            wanted = 0.0
            if population == "persistent":
                n = spec["noise"]
                wanted = n["serial_share"] * n["sd"] ** 2 * np.exp(times[-1] / n["serial_years"])
                found, mcse = _mean((before * noise).mean(1))
                rows.append(
                    {
                        **_row(
                            "separation",
                            name,
                            "noise shared by last screening and baseline exam (dB^2)",
                            wanted,
                            found,
                            mcse,
                        ),
                        "within_3_mcse": None,
                    }
                )
            else:
                rows.append(
                    _row(
                        "separation",
                        name,
                        "noise shared by last screening and baseline exam (dB^2)",
                        wanted,
                        *_mean((before * noise).mean(1)),
                    )
                )
                rows.append(_row("separation", name, "mean noise of the trial baseline exam (dB)", 0,
                                 *_mean(noise.mean(1))))  # fmt: skip
    return pd.DataFrame(rows)


def effects(settings, count=300, per_arm=400) -> pd.DataFrame:
    """Does the treated arm keep the MD that the stated effect implies? Same for dropout shares."""
    rows = []
    cases = [{}, {"strategy": "risk", "signal": "strong", "fraction": 0.25},
             {"strategy": "risk", "signal": "strong", "fraction": 0.25, "effect": "constant"},
             {"strategy": "risk", "signal": "strong", "fraction": 0.25, "effect": "responders_slow"},
             {"effect": "delayed_12"}, {"course": "accelerating"}, {"course": "decelerating"},
             {"course": "episodic"}, {"course": "accelerating", "effect": "delayed_6"}]  # fmt: skip
    for change in cases:
        d = data.DEFAULTS | change
        name, spec = data.design_name(d), data.resolve(settings, d)
        slope = data.enrolled(spec)[0]
        last = max(spec["times"])
        moment = (np.arange(20001) + 0.5) / 20001 * last if spec["course"] == "episodic" else None
        kept = np.mean(data.treated_time(np.asarray(last), spec, last, moment))
        t = data.simulate(
            data.prepared(spec), per_arm, _streams(settings, f"effect {name}", per_arm, 0, count)
        )
        change_md = t.y[..., -1] - t.level  # the true level removes baseline noise
        gain = change_md[:, per_arm:].mean(1) - change_md[:, :per_arm].mean(1)
        rows.append(
            _row(
                "effect",
                name,
                "extra MD kept at 24 months (dB)",
                data.mean_benefit(slope, spec) * kept,
                *_mean(gain),
            )
        )
        rows.append(_row("course", name, "MD change of controls at 24 months (dB)", slope.mean() * last,
                         *_mean(change_md[:, :per_arm].mean(1))))  # fmt: skip
    for missing in settings["missing"]:
        spec = data.prepared(spec_of(settings, missing=missing))
        t = data.simulate(spec, per_arm, _streams(settings, f"dropout {missing}", per_arm, 0, count))
        gone = ~t.seen[..., -1]
        rows.append(_row("dropout", missing, "unselected controls who left", spec["missing"]["dropout"],
                         *_mean(gone[:, :per_arm].mean(1))))  # fmt: skip
    return pd.DataFrame(rows)


# Closed-form power --------------------------------------------------------------------------------

CLOSED = [
    ({}, 400),
    ({"strategy": "random", "fraction": 0.25}, 400),
    ({"strategy": "risk", "signal": "weak", "fraction": 0.25}, 300),
    ({"strategy": "risk", "signal": "strong", "fraction": 0.25}, 150),
    ({"strategy": "runin_24", "fraction": 0.25}, 200),
    ({"schedule": "clustered_9_24"}, 400),
    ({"population": "uwhvf"}, 2000),
    ({"population": "uwhvf", "strategy": "risk", "signal": "strong", "fraction": 0.25}, 800),
    ({"effect": "constant", "strategy": "risk", "signal": "strong", "fraction": 0.25}, 400),
    ({"effect": "responders"}, 400),
]


def closed_spec(settings, case):
    change, per_arm = CLOSED[case]
    return data.resolve(settings, data.DEFAULTS | change | {"missing": "none"}), per_arm


def closed_block(settings, case, spec, first, count) -> int:
    per_arm = CLOSED[case][1]
    t = data.simulate(spec, per_arm, _streams(settings, f"closed form {case}", per_arm, first, count))
    fit = analysis.two_stage(t.t, t.y, t.seen)
    return int((fit.p < 0.05).sum())


def closed_table(settings, rejected: dict, count) -> pd.DataFrame:
    """Two-stage slopes without dropout, where the two-sample t-test formula applies."""
    rows = []
    for case, k in rejected.items():
        spec, per_arm = closed_spec(settings, case)
        power = trial_theory.t_test_power(data.estimands(spec)["enrolled"], theory.planning_sd(spec), per_arm)
        found = k / count
        rows.append(_row("closed-form power", spec["name"], f"{per_arm} per arm", power, found,
                         np.sqrt(power * (1 - power) / count)))  # fmt: skip
    return pd.DataFrame(rows)


# Phase 6A in the case that both simulators share --------------------------------------------------


def against_phase6a(settings, estimation: pd.DataFrame, old: pd.DataFrame) -> pd.DataFrame:
    """No enrichment is Phase 6A's base case: standard errors and power must agree."""
    rows = []
    pairs = {
        "none": "base",
        "none/clustered_9_24": "visits_clustered_9_24",
        "none/latent_20": "missing_latent_20",
        "none/random_20": "missing_random_20",
        "none/persistent": "noise_serial",
        "none/slowing_50": "effect_50",
    }
    for new_name, old_name in pairs.items():
        for method in ("mixed", "two_stage"):
            a = estimation[(estimation.design == new_name) & (estimation.method == method)]
            b = old[(old.scenario == old_name) & (old.method == method)]
            if len(a) and len(b):
                a, b = a.iloc[0], b.iloc[0]
                for what in ("estimate", "power"):
                    se = "bias_mcse" if what == "estimate" else "mcse"
                    rows.append(_row("Phase 6A", f"{new_name}, {method}", what, b[what], a[what],
                                     np.hypot(a[se], b[se])))  # fmt: skip
    return pd.DataFrame(rows)


# Post hoc: the two checks of the production run that missed, once more with new random numbers ------

CLOSED_AGAIN, NEIGHBOURS_AGAIN = 2, ("runin_12", 0.25, "persistent")


def closed_again_block(settings, spec, first, count) -> int:
    per_arm = CLOSED[CLOSED_AGAIN][1]
    t = data.simulate(spec, per_arm, _streams(settings, "closed form again", per_arm, first, count))
    return int((analysis.two_stage(t.t, t.y, t.seen).p < 0.05).sum())


def neighbours_block(settings, spec, first, count, per_arm=400) -> tuple:
    t = data.simulate(spec, per_arm, _streams(settings, "neighbours again", per_arm, first, count))
    near = t.slope - t.slope.mean(1, keepdims=True)
    return (near[:, 1:] * near[:, :-1]).mean(1), -(near**2).mean(1) / (2 * per_arm - 1)


def missed_again(settings, runner) -> pd.DataFrame:
    spec, per_arm = closed_spec(settings, CLOSED_AGAIN)
    total = runner.count(40000)
    found = sum(
        runner.map([(closed_again_block, (data.prepared(spec), *b)) for b in runner.split(total, per_arm)])
    )
    power = trial_theory.t_test_power(data.estimands(spec)["enrolled"], theory.planning_sd(spec), per_arm)
    se = np.sqrt(power * (1 - power) / total)
    rows = [_row("closed-form power", spec["name"], f"{per_arm} per arm", power, found / total, se)]
    strategy, fraction, population = NEIGHBOURS_AGAIN
    d = data.DEFAULTS | {"strategy": strategy, "fraction": fraction, "population": population}
    spec = data.prepared(data.resolve(settings, d, null=True))
    parts = runner.map([(neighbours_block, (spec, *b)) for b in runner.split(runner.count(10000), 400)])
    products, expected = (np.concatenate([p[i] for p in parts]) for i in (0, 1))
    rows.append(
        _row(
            "independence",
            data.design_name(d),
            "covariance of true slopes of neighbouring patients",
            expected.mean(),
            *_mean(products),
        )
    )
    return pd.DataFrame(rows)
