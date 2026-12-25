"""Phase 6B: designs compared, and closed-form sizes under uncertain inputs. All effects are hypothetical."""

import copy
import json

import numpy as np
import pandas as pd
from scipy import optimize

from . import enrichment_data as data
from . import enrichment_theory as theory
from . import trial_data as base
from . import trial_theory

SAME = ["population", "effect", "missing", "schedule", "course", "method", "target_power"]
COUNTS = (
    "per_arm",
    "patients_screened",
    "pre_randomisation_exams",
    "trial_exams_completed",
    "total_exams_completed",
)
GOALS = ("patients_randomised", "patients_screened", "total_exams_completed", "months_per_patient")
IMPOSSIBLE = ("risk_moderate", "risk_strong", "risk_oracle")  # scores that nobody has shown to exist


# Simulated sizes compared -------------------------------------------------------------------------


def _log_error(d):
    """Monte Carlo standard error of log(size), read from its 95% interval."""
    return np.log(d.per_arm_high.astype(float) / d.per_arm_low.astype(float)) / (2 * 1.96)


def _ratio(d, other) -> pd.DataFrame:
    ratio = d.per_arm.astype(float) / other.per_arm.astype(float)
    error = np.hypot(_log_error(d), _log_error(other))
    return pd.DataFrame(
        {"ratio": ratio, "low": ratio * np.exp(-1.96 * error), "high": ratio * np.exp(1.96 * error)}
    )


def compare(sizes: pd.DataFrame) -> pd.DataFrame:
    """Every sized design next to the same trial without enrichment, and the undominated ones."""
    d = sizes[sizes.per_arm.notna()].reset_index(drop=True)
    d["months_per_patient"] = d.screening_months + d.trial_months
    plain = d[d.design.str.split("/").str[0] == "none"].set_index(SAME)
    index = pd.MultiIndex.from_frame(d[SAME])
    other = plain.reindex(index).reset_index(drop=True)
    r = _ratio(d, other)
    d["randomised_ratio"], d["randomised_ratio_low"], d["randomised_ratio_high"] = r.ratio, r.low, r.high
    for c in COUNTS[1:]:
        d[f"{c}_ratio"] = d[c].astype(float) / other[c].astype(float)
    d["fewer_randomised"] = d.randomised_ratio_high < 1
    d["fewer_total_exams"] = (
        d.total_exams_completed_ratio * (d.randomised_ratio_high / d.randomised_ratio) < 1
    )
    d["undominated"], d["undominated_available"] = False, False
    available = ~d.design.str.startswith(IMPOSSIBLE) & (d.strategy != "Random selection (negative control)")
    for _, part in d.groupby(SAME, sort=False):
        d.loc[part.index, "undominated"] = theory.pareto(part, GOALS)
        real = part[available[part.index]]
        d.loc[real.index, "undominated_available"] = theory.pareto(real, GOALS)
    keep = [
        "design",
        "strategy",
        "fraction",
        "groups",
        "status",
        *SAME,
        "type_i_flag",
        "per_arm",
        *GOALS,
        "pre_randomisation_exams",
        "trial_exams_completed",
        "randomised_ratio",
        "randomised_ratio_low",
        "randomised_ratio_high",
        *(f"{c}_ratio" for c in COUNTS[1:]),
        "fewer_randomised",
        "fewer_total_exams",
        "undominated",
        "undominated_available",
        "label",
    ]
    return d[keep]


def schedules(sizes: pd.DataFrame) -> pd.DataFrame:
    """Clustered against even exams, with everything else equal. A ratio below one favours clustering."""
    d = sizes[sizes.per_arm.notna() & (sizes.design.str.split("/").str[0] == "none")]
    same = [c for c in SAME if c != "schedule"]
    rows = []
    for key, part in d.groupby(same, sort=False):
        part = part.set_index("schedule")
        for exams in (5, 9):
            names = [f"clustered_{exams}_24", f"even_{exams}_24"]
            if not all(n in part.index for n in names):
                continue
            a, b = (part.loc[[n]].reset_index() for n in names)
            r = _ratio(a, b).iloc[0]
            verdict = "beneficial" if r.high < 0.95 else "harmful" if r.low > 1.05 else "neutral or unclear"
            rows.append(
                dict(zip(same, key, strict=True))
                | {
                    "exams": exams,
                    "per_arm_clustered": a.per_arm[0],
                    "per_arm_even": b.per_arm[0],
                    "ratio": r.ratio,
                    "low": r.low,
                    "high": r.high,
                    "verdict": verdict,
                    "type_i_flag": bool(a.type_i_flag[0] or b.type_i_flag[0]),
                }
            )
    return pd.DataFrame(rows)


# Uncertain inputs, closed form --------------------------------------------------------------------


def _draw(rng, how):
    kind, (a, b) = next(iter(how.items()))
    return rng.uniform(a, b) if kind == "uniform" else rng.normal(a, b)


SOURCES = {
    "trial population": ("slope_mean", "slope_cv", "noise_sd", "dropout"),
    "accuracy of the score": ("observed_r2",),
    "treatment effect": ("effect",),
}


def _centre(settings) -> dict:
    family = settings["trials"]["families"]["literature"]
    return {
        "slope_mean": family["slopes"]["mean"],
        "slope_cv": 1.0,
        "noise_sd": family["noise"]["sd"],
        "dropout": family["missing"]["dropout"],
        "observed_r2": settings["signals"]["weak"]["observed_r2"],
        "effect": family["effect"]["size"],
    }


def _gamma_correlation(settings, slopes, observed_r2) -> float:
    target = min(max(observed_r2, 0) / data.reliability(settings), 1.0)
    if target < 1e-6:
        return 0.0
    text = json.dumps(slopes, sort_keys=True)
    # A direct call: no two draws share their settings, so a cache would only grow.
    return float(optimize.brentq(lambda r: data._explained.__wrapped__(text, r) - target, 0, 1))


def draw_block(settings, source, first, count) -> list[dict]:
    """Closed-form sizes for ``count`` draws of the inputs. One study eye, as in the simulator."""
    u, eyes = settings["uncertainty"], settings["eyes"]
    fixed = base.stream(settings["run"]["seed"], "truth", "uncertainty", u["people"], 0)
    z = data._pair(fixed, u["people"], eyes["slope_correlation"])
    error = data._pair(fixed, u["people"], eyes["predictor_error_correlation"])
    exam_error = fixed.standard_normal((u["people"], 2))
    runs = {s: np.asarray(settings["strategies"][s]["screening"]) for s in ("runin_12", "runin_24")}
    names = [n for part in SOURCES.values() for n in part] if source == "all together" else SOURCES[source]
    rows, row = [], np.arange(u["people"])
    for k in range(first, first + count):
        rng = base.stream(settings["run"]["seed"], "truth", f"uncertainty {source}", 0, k)
        p = _centre(settings) | {n: _draw(rng, u[n]) for n in names}
        slopes = {"shape": "gamma", "mean": p["slope_mean"], "sd": p["slope_cv"] * abs(p["slope_mean"])}
        slope = base.slopes_from_normal(z, {"slopes": slopes})
        r = _gamma_correlation(settings, slopes, p["observed_r2"])
        scores = {
            ("risk", len(settings["strategies"]["risk"]["screening"])): r * z + np.sqrt(1 - r * r) * error
        }
        for name, t in runs.items():
            scores[name, len(t)] = -slope + p["noise_sd"] / np.sqrt(trial_theory.sxx(t)) * exam_error
        spec = {"times": settings["trials"]["schedules"]["even_9_24"], "missing": {"dropout": p["dropout"]}}
        information = trial_theory.mean_information(spec)
        attended = _attended(spec)
        for (name, exams), score in scores.items():
            eye = score.argmax(1)
            best, chosen = score[row, eye], slope[row, eye]
            for fraction in ([1.0] if name == "risk" else []) + list(u["fractions"]):
                s = chosen[best >= np.quantile(best, 1 - fraction)] if fraction < 1 else slope[:, 0]
                e = p["effect"]
                variance = s.var() * (1 + (1 - e) ** 2) / 2 + p["noise_sd"] ** 2 * information
                for power in settings["sample_size"]["targets"]:
                    n = int(np.ceil(trial_theory.per_arm_for_power(-e * s.mean(), np.sqrt(variance), power)))
                    count_ = theory.burden(n, fraction, exams, len(spec["times"]), attended)
                    rows.append({"source": source, "draw": k, "strategy": "none" if fraction == 1 else name,
                                 "fraction": fraction, "target_power": power, "per_arm": n,
                                 "patients_screened": count_["patients_screened"],
                                 "total_exams": count_["total_exams_completed"]})  # fmt: skip
    return rows


def _attended(spec) -> float:
    """Expected share of planned exams attended under uniform random dropout."""
    t = np.asarray(spec["times"], float)
    return float(1 - spec["missing"]["dropout"] * np.mean(t / t.max()))


def uncertainty(runner, count) -> pd.DataFrame:
    """Median and central 95% of sizes over our ranges for the inputs. Not Monte Carlo error."""
    sources = [*SOURCES, "all together"]
    jobs = [(draw_block, (s, f, min(25, count - f))) for s in sources for f in range(0, count, 25)]
    d = pd.DataFrame([r for rows in runner.map(jobs) for r in rows])
    plain = d[d.strategy == "none"].set_index(["source", "draw", "target_power"])
    index = pd.MultiIndex.from_frame(d[["source", "draw", "target_power"]])
    for c in ("per_arm", "patients_screened", "total_exams"):
        d[f"{c}_ratio"] = d[c] / plain[c].reindex(index).to_numpy()
    rows = []
    for key, part in d.groupby(["source", "strategy", "fraction", "target_power"], sort=False):
        out = dict(zip(["source", "strategy", "fraction", "target_power"], key, strict=True)) | {
            "draws": len(part)
        }
        for c in ("per_arm", "patients_screened", "total_exams", "per_arm_ratio", "total_exams_ratio"):
            out |= {
                f"{c}_{n}": part[c].quantile(q) for n, q in (("median", 0.5), ("low", 0.025), ("high", 0.975))
            }
        rows.append(out | {"share_with_fewer_randomised": (part.per_arm_ratio < 1).mean(),
                           "share_with_fewer_total_exams": (part.total_exams_ratio < 1).mean()})  # fmt: skip
    out = pd.DataFrame(rows)
    out["label"] = runner.settings["label"]
    return out


def burden_map(settings) -> pd.DataFrame:
    """How accurate must a score be before examinations are saved? Closed form, literature population."""
    m, rows = settings["burden_map"], []
    exams = len(settings["strategies"]["risk"]["screening"])
    made = copy.deepcopy(settings)
    for r2 in m["latent_r2"]:
        made["signals"]["map"] = {"latent_r2": r2}
        for fraction in m["fractions"]:
            d = data.DEFAULTS | {"strategy": "risk", "signal": "map", "fraction": fraction}
            spec = data.resolve(made, d if fraction < 1 else data.DEFAULTS)
            for power in settings["sample_size"]["targets"]:
                n = int(np.ceil(theory.planning_size(spec, power)))
                b = theory.burden(n, fraction, exams, len(spec["times"]), _attended(spec))
                rows.append({"latent_r2": r2, "observed_r2_at_phase5_noise": r2 * data.reliability(settings),
                             "fraction": fraction, "target_power": power} | b)  # fmt: skip
    d = pd.DataFrame(rows)
    plain = d[d.fraction == 1].set_index(["latent_r2", "target_power"])
    index = pd.MultiIndex.from_frame(d[["latent_r2", "target_power"]])
    for c in ("per_arm", "patients_screened", "total_exams_completed"):
        d[f"{c}_ratio"] = d[c] / plain[c].reindex(index).to_numpy()
    d["label"] = settings["label"]
    return d


def fixed_formula_sizes(settings, runner) -> pd.DataFrame:
    """UWHVF-informed trials: closed-form sizes, then the power found at that size."""
    rows, requests = [], []
    for name, d in runner.designs.items():
        if d["population"] != "uwhvf":
            continue
        spec, strategy = runner.spec(name), settings["strategies"][d["strategy"]]
        for power in settings["sample_size"]["targets"]:
            n = int(5 * np.ceil(theory.planning_size(spec, power) / 5))
            b = theory.burden(
                n, d["fraction"], len(strategy["screening"]), len(spec["times"]), _attended(spec)
            )
            rows.append({"design": name, "target_power": power} | b)
            requests.append(("verify", name, False, n, settings["sample_size"]["verify_replicates"]))
    found, _ = runner.trials(requests)
    found["power"] = found.rejected / found.replicates
    wide = found.pivot(index=["design", "per_arm"], columns="method", values="power").add_prefix("power_")
    out = pd.DataFrame(rows).merge(wide.reset_index(), on=["design", "per_arm"], how="left")
    out["replicates"] = int(found.replicates.iloc[0])
    out["label"] = settings["label"]
    return out


def scenario_table(settings, runner) -> pd.DataFrame:
    """The scenario matrix with what each design means for the people enrolled."""
    rows = []
    for name, d in runner.designs.items():
        spec = runner.spec(name)
        signal = settings["signals"][d["signal"]] if d["signal"] else None
        e = data.estimands(spec)
        rows.append(
            {
                "design": name,
                **{k: d[k] for k in ("strategy", "signal", *(c for c in SAME[:5]), "fraction", "status")},
                "size_searched": d["size"],
                "groups": " ".join(d["groups"]),
                "latent_r2": data.latent_r2(settings, signal) if signal else np.nan,
                **e,
                "closed_form_per_arm_80": theory.planning_size(spec, 0.8),
                "closed_form_per_arm_90": theory.planning_size(spec, 0.9),
                "label": settings["label"],
            }
        )
    return pd.DataFrame(rows)


def sources(sizes: pd.DataFrame, draws: pd.DataFrame) -> pd.DataFrame:
    """Four kinds of uncertainty side by side for the base trial, 30% slowing. They are not added up."""
    rows = []
    wanted = {"none": ("none", 1.0), "risk_weak_25": ("risk", 0.25), "runin_12_25": ("runin_12", 0.25)}
    for design, (strategy, fraction) in wanted.items():
        for power in sorted(sizes.target_power.unique()):
            key = {"design": design, "target_power": power}
            own = sizes[(sizes.design.str.split("/").str[0] == design) & (sizes.target_power == power)]
            own = own[own.per_arm.notna()]
            base_case = own[(own.design == design) & (own.method == "mixed")]
            if len(base_case):
                b = base_case.iloc[0]
                rows.append(key | {"source": "Monte Carlo (simulation effort only)", "low": b.per_arm_low,
                                   "middle": b.per_arm, "high": b.per_arm_high})  # fmt: skip
            same = own[
                (own.effect == "slowing_30") & (own.schedule == "even_9_24") & (own.missing == "random_10")
            ]
            if len(same):
                rows.append(key | {"source": "Model (analysis, noise and population structure; range)",
                                   "low": same.per_arm.min(), "middle": same.per_arm.median(),
                                   "high": same.per_arm.max()})  # fmt: skip
            part = draws[
                (draws.strategy == strategy) & (draws.fraction == fraction) & (draws.target_power == power)
            ]
            for r in part.itertuples():
                rows.append(
                    key
                    | {
                        "source": f"Inputs: {r.source} (closed form, central 95%)",
                        "low": r.per_arm_low,
                        "middle": r.per_arm_median,
                        "high": r.per_arm_high,
                    }
                )
    return pd.DataFrame(rows)


# Post hoc: the Phase 5 score needs two fields of each eye -----------------------------------------


def two_fields(efficiency) -> pd.DataFrame:
    """Risk-score designs again, with a second screening field of each eye.

    Phase 5 averages the first two fields, so its accuracy can't be had from one. Sizes do not change,
    because the simulated score has a stated accuracy. Only the count of examinations does.
    The comparison trial without enrichment keeps one field of each eye.
    """
    d = efficiency[efficiency.design.str.startswith("risk_") & efficiency.per_arm.notna()]
    plain = d.total_exams_completed / d.total_exams_completed_ratio
    more = 2 * d.patients_screened
    out = d[
        [
            "design",
            "method",
            "target_power",
            "fraction",
            "effect",
            "population",
            "per_arm",
            "patients_randomised",
            "patients_screened",
            "trial_exams_completed",
            "type_i_flag",
        ]
    ].copy()
    out["before_one_field"], out["before_two_fields"] = more, 2 * more
    out["total_one_field"], out["total_two_fields"] = d.total_exams_completed, d.total_exams_completed + more
    out["ratio_one_field"] = d.total_exams_completed_ratio
    out["ratio_two_fields"] = out.total_two_fields / plain
    return out


def two_fields_map(table) -> pd.DataFrame:
    """The map of the accuracy needed, with the same correction."""
    d = table.copy()
    plain = d[d.fraction == 1].set_index(["latent_r2", "target_power"]).total_exams_completed
    index = pd.MultiIndex.from_frame(d[["latent_r2", "target_power"]])
    d = d[["latent_r2", "observed_r2_at_phase5_noise", "fraction", "target_power", "per_arm_ratio",
           "eyes_screened", "total_exams_completed"]]  # fmt: skip
    d = d.assign(total_two_fields=d.total_exams_completed + d.eyes_screened)
    d["ratio_two_fields"] = d.total_two_fields / plain.reindex(index).to_numpy()
    return d[d.fraction < 1]


def two_fields_uncertainty(runner, count) -> pd.DataFrame:
    """The same draws as in ``uncertainty``, for the score only."""
    sources = ["accuracy of the score", "all together"]
    jobs = [(draw_block, (s, f, min(25, count - f))) for s in sources for f in range(0, count, 25)]
    d = pd.DataFrame([r for rows in runner.map(jobs) for r in rows])
    keys = ["source", "draw", "target_power"]
    plain = d[d.strategy == "none"].set_index(keys).total_exams
    d = d[d.strategy == "risk"]
    total = d.total_exams + 2 * d.patients_screened
    d = d.assign(ratio=total / plain.reindex(pd.MultiIndex.from_frame(d[keys])).to_numpy())
    rows = []
    for key, part in d.groupby(["source", "fraction", "target_power"], sort=False):
        rows.append(dict(zip(["source", "fraction", "target_power"], key, strict=True)) | {
            "draws": len(part), "ratio_two_fields_median": part.ratio.median(),
            "ratio_two_fields_low": part.ratio.quantile(0.025),
            "ratio_two_fields_high": part.ratio.quantile(0.975),
            "share_with_fewer_total_exams": (part.ratio < 1).mean(),
        })  # fmt: skip
    return pd.DataFrame(rows)
