"""Aggregate tables of Phase 3. No patient or eye identifier leaves this module."""

from importlib.metadata import version

import numpy as np
import pandas as pd
from scipy import stats

from . import mixture, scoring
from .access import assert_development
from .pipeline import write_csv

OWN = "own_eye"
MAIN = "min3"
LEVELS = (0.5, 0.8, 0.95)
SIMPLE = {"level[1]": "level", "rate[1]": "rate", "lambda[1]": "lambda", "delta[1]": "delta", "nu[1]": "nu",
          "tau_visit[1]": "tau_visit"}  # fmt: skip
# Stan name -> column of results/phase2/population_parameters.csv
SAME = {"level": "intercept_db", "rate": "slope_db_per_year", "tau_patient[1]": "patient_intercept_sd",
        "tau_patient[2]": "patient_slope_sd", "rho_patient": "patient_correlation", "tau_eye[1]": "eye_intercept_sd",
        "tau_eye[2]": "eye_slope_sd", "rho_eye": "eye_correlation", "sigma": "residual_sd"}  # fmt: skip


class Tables:
    """Reads the output of r/phase3.R and writes to results/phase3."""

    def __init__(self, project, settings):
        self.project, self.settings = project, settings
        self.source = project.artifacts / "phase3"
        self.out = project.results / "phase3"
        self.boot = scoring.Bootstrap(resamples=10000, seed=20261225)  # the draws used in Phase 2

    def has(self, name) -> bool:
        return (self.source / "r" / f"{name}.parquet").exists()

    def r(self, name) -> pd.DataFrame:
        return pd.read_parquet(self.source / "r" / f"{name}.parquet")

    def input(self, name) -> pd.DataFrame:
        return pd.read_parquet(self.source / "inputs" / f"{name}.parquet")

    def save(self, table, name) -> None:
        write_csv(table, self.out / f"{name}.csv")


# ---- Synthetic checks ------------------------------------------------------------------------


def prior_predictive(t: Tables) -> None:
    d = t.r("prior_predictive")
    names = ["level_mean", "level_sd", "slope_mean", "slope_sd", "slope_p01", "slope_p99", "faster_than_1",
             "faster_than_3", "better_than_2", "outside_scale", "sigma", "tau_patient1", "tau_eye1"]  # fmt: skip
    rows = []
    for model, part in d.groupby("model"):
        for n in names:
            q = part[n].quantile([0.025, 0.25, 0.5, 0.75, 0.975])
            rows.append(
                {
                    "model": model,
                    "quantity": n,
                    "data_sets": len(part),
                    "mean": part[n].mean(),
                    "p2.5": q[0.025],
                    "p25": q[0.25],
                    "median": q[0.5],
                    "p75": q[0.75],
                    "p97.5": q[0.975],
                }
            )
    t.save(pd.DataFrame(rows), "prior_predictive")


def holm(p: np.ndarray) -> np.ndarray:
    order = np.argsort(p)
    steps = np.maximum.accumulate(p[order] * (len(p) - np.arange(len(p))))
    out = np.empty(len(p))
    out[order] = np.minimum(steps, 1)
    return out


def rank_test(ranks: np.ndarray, ranks_max: int, bins: int) -> dict:
    """Uniformity of ranks 0..ranks_max: chi-squared over bins, and the largest gap from uniform."""
    n, size = len(ranks), ranks_max + 1
    counts = np.histogram(ranks, bins=np.linspace(0, size, bins + 1))[0]
    chi2 = ((counts - n / bins) ** 2 / (n / bins)).sum()
    seen = np.searchsorted(np.sort(ranks), np.arange(size), side="right") / n
    gap = np.abs(seen - np.arange(1, size + 1) / size).max()
    return {
        "chi_squared": chi2,
        "p": stats.chi2.sf(chi2, bins - 1),
        "largest_gap": gap,
        "gap_expected_95": 1.358 / np.sqrt(n),
        "mean_rank_share": (ranks.mean() + 0.5) / size,
    }


def calibration_checks(t: Tables) -> None:
    rule, rows, histograms = t.settings["sbc"], [], []
    for model in rule["models"]:
        if not t.has(f"sbc_{model}"):
            continue
        d = t.r(f"sbc_{model}")
        sets = d.groupby("data_set").agg(bad=("bad", "first"), seconds=("seconds", "first"))
        part = []
        for k, x in d.dropna(subset=["rank"]).groupby("parameter", sort=False):
            part.append(
                {
                    "model": model,
                    "parameter": k,
                    "data_sets": len(sets),
                    "failed": int(sets.bad.sum()),
                    "median_ess": x["ess"].median(),
                    "p5_ess": x["ess"].quantile(0.05),
                    **rank_test(x["rank"].to_numpy(), rule["ranks"], rule["bins"]),
                }
            )
            good = x[~x.bad]
            part[-1]["p_without_failed"] = rank_test(good["rank"].to_numpy(), rule["ranks"], rule["bins"])[
                "p"
            ]
            counts = np.histogram(x["rank"], bins=np.linspace(0, rule["ranks"] + 1, rule["bins"] + 1))[0]
            histograms += [
                {"model": model, "parameter": k, "bin": i + 1, "count": c} for i, c in enumerate(counts)
            ]
        part = pd.DataFrame(part)
        part["p_holm"] = holm(part.p.to_numpy())
        part["failed_share"] = part.failed / part.data_sets
        part["material_departure"] = (part.p_holm < rule["material_p"]) | (
            part.failed_share > rule["failed_share"]
        )
        rows.append(part)
    t.save(pd.concat(rows), "sbc")
    t.save(pd.DataFrame(histograms), "sbc_ranks")


def recovery(t: Tables) -> None:
    d, truth = t.r("recovery"), t.r("recovery_truth").set_index("scenario")
    rows, scores = [], []
    for (scenario, model), part in d.groupby(["scenario", "model"], sort=False):
        ok = part[~part.failed]
        n = len(ok)
        for q in (
            "rate",
            "level",
            "patient_slope_sd",
            "tau_eye2",
            "total_slope_sd",
            "sigma",
            "lambda",
            "skewness",
            "fast_share",
        ):
            if model == "M3" and q in ("lambda", "skewness"):
                continue
            true = truth.loc[scenario, q]
            error = ok[q] - true
            hit = ((ok[f"{q}_low"] <= true) & (true <= ok[f"{q}_high"])).mean()
            rows.append(
                {
                    "scenario": scenario,
                    "model": model,
                    "quantity": q,
                    "data_sets": len(part),
                    "failed": int(part.bad.sum()),
                    "truth": true,
                    "bias": error.mean(),
                    "bias_mcse": error.std() / np.sqrt(n),
                    "rmse": np.sqrt((error**2).mean()),
                    "coverage": hit,
                    "coverage_mcse": np.sqrt(hit * (1 - hit) / n),
                }
            )
        row = {
            "scenario": scenario,
            "model": model,
            "data_sets": len(part),
            "failed": int(part.bad.sum()),
            "divergences": part.divergences.sum(),
        }
        for q in (
            "crps",
            "mae",
            "forecast_coverage",
            "slope_rmse",
            "slope_coverage",
            "fast_bias",
            "fast_coverage",
        ):
            row[q], row[f"{q}_mcse"] = ok[q].mean(), ok[q].std() / np.sqrt(ok[q].notna().sum())
        scores.append(row)
    t.save(pd.DataFrame(rows), "recovery")
    wide = (
        d[~d.failed]
        .pivot(index=["scenario", "replicate"], columns="model", values=["crps", "mae", "slope_rmse"])
        .dropna()
    )
    gains = []
    for scenario, part in wide.groupby("scenario", sort=False):
        for q in ("crps", "mae", "slope_rmse"):
            g = part[q]["M3"] - part[q]["M4"]
            gains.append(
                {"scenario": scenario, "score": q, "gain_of_m4": g.mean(), "mcse": g.std() / np.sqrt(len(g))}
            )
    t.save(pd.DataFrame(scores), "recovery_scores")
    t.save(pd.DataFrame(gains), "recovery_gains")


def individual_slopes(t: Tables) -> None:
    d = t.r("slopes")
    d["error"] = d.estimate - d.true_slope
    d["hit"] = (d.low <= d.true_slope) & (d.true_slope <= d.high)
    d["width"] = d.high - d.low
    rows = []
    for (scenario, method), part in d.groupby(["scenario", "method"], sort=False):
        rank = part.true_slope.rank(pct=True)
        groups = {"all eyes": part, "fastest 5%": part[rank <= 0.05], "fastest 5 to 20%": part[(rank > 0.05) & (rank <= 0.20)],
                  "middle 60%": part[(rank > 0.20) & (rank <= 0.80)], "slowest 20%": part[rank > 0.80],
                  "3 or 4 exams": part[part.exams <= 4], "7 or more exams": part[part.exams >= 7]}  # fmt: skip
        for name, g in groups.items():
            line = np.polyfit(g.true_slope, g.estimate, 1)[0] if len(g) > 2 else np.nan
            rows.append({"scenario": scenario, "method": method, "group": name, "eyes": len(g), "mean_true": g.true_slope.mean(),
                         "mean_estimate": g.estimate.mean(), "bias": g.error.mean(), "bias_mcse": g.error.std() / np.sqrt(len(g)),
                         "rmse": np.sqrt((g.error**2).mean()), "estimate_on_true_slope": line, "coverage95": g.hit.mean(),
                         "median_width95": g.width.median()})  # fmt: skip
    t.save(pd.DataFrame(rows), "slope_recovery")
    rows = []
    for (scenario, method), part in d.groupby(["scenario", "method"], sort=False):
        fast, p = part.true_slope < -1, part.fast_probability
        order = p.rank()
        auc = (
            (order[fast].sum() - fast.sum() * (fast.sum() + 1) / 2) / (fast.sum() * (~fast).sum())
            if fast.any()
            else np.nan
        )
        called = p > 0.5
        rows.append({"scenario": scenario, "method": method, "truly_faster_than_1": fast.mean(), "estimate_faster_than_1": (part.estimate < -1).mean(),
                     "mean_probability": p.mean(), "auc": auc, "brier": ((p - fast) ** 2).mean(), "sensitivity_at_half": called[fast].mean(),
                     "positive_predictive_value_at_half": fast[called].mean()})  # fmt: skip
    t.save(pd.DataFrame(rows), "fast_eye_detection")


# ---- Fits to development patients ------------------------------------------------------------


def fits(t: Tables) -> None:
    attempts, parameters, checks = [], [], []
    for label in ("full", "m5", "extensions"):
        if t.has(f"{label}_attempts"):
            run = "300 development patients" if label == "extensions" else "all development patients"
            attempts.append(t.r(f"{label}_attempts").assign(run=run))
            parameters.append(t.r(f"{label}_parameters").assign(run=run))
            checks.append(t.r(f"{label}_checks").assign(run=run))
    parameters = pd.concat(parameters)
    parameters["quantity"] = parameters.quantity.replace(SIMPLE)
    t.save(parameters.dropna(subset=["sd"]), "parameters")
    t.save(pd.concat(checks), "predictive_checks")
    for name, run in (("slopes_attempts", "synthetic slope comparison"), ("sensitivity_attempts", "prior sensitivity"),
                      ("sensitivity_m5_attempts", "prior sensitivity, M5"), ("grape_attempts", "GRAPE")):  # fmt: skip
        if t.has(name):
            attempts.append(t.r(name).assign(run=run))
    for path in sorted((t.source / "r").glob("crossval*/*_attempts.parquet")):
        d = pd.read_parquet(path)
        run = (
            "cross-validation"
            if path.parent.name == "crossval"
            else f"cross-validation, {path.parent.name[9:].replace('_', ' ')}"
        )
        attempts.append(d.assign(run=run))
    attempts = pd.concat(attempts)
    first = ["run", "model", "condition", "scenario", "exams", "source", "repeat_id", "fold", "attempt"]
    t.save(
        attempts[[c for c in first if c in attempts] + [c for c in attempts if c not in first]], "diagnostics"
    )


def frequentist_agreement(t: Tables) -> None:
    classic = (
        pd.read_csv(t.project.production_results / "phase2" / "population_parameters.csv")
        .set_index("model")
        .loc["M3"]
    )
    d = t.r("full_parameters")
    d = d[d.model == "M3"].assign(quantity=lambda x: x.quantity.replace(SIMPLE)).set_index("quantity")
    rows = [{"quantity": label, "lme4": classic[label], "lme4_se": {"intercept_db": classic.intercept_se, "slope_db_per_year": classic.slope_se}.get(label),
             "stan_mean": d["mean"][k], "stan_median": d["median"][k], "stan_sd": d.sd[k], "stan_low": d["q2.5"][k],
             "stan_high": d["q97.5"][k], "difference": d["mean"][k] - classic[label]} for k, label in SAME.items()]  # fmt: skip
    out = pd.DataFrame(rows)
    limit = t.settings["agreement"]["slope_db_per_year"]
    out["target"] = np.where(out.quantity == "slope_db_per_year", limit, np.nan)
    out["met"] = np.where(out.quantity == "slope_db_per_year", out.difference.abs() <= limit, None)
    t.save(out, "agreement")


# ---- Cross-validated forecasts ---------------------------------------------------------------


def score(components: pd.DataFrame, targets: pd.DataFrame) -> pd.DataFrame:
    """One row per eye: point forecast, CRPS, coverage, widths and tail scores of the mixture."""
    components = components.sort_values(["eye_id", "draw"])
    eyes = components.eye_id.unique()
    if sorted(eyes) != sorted(targets.eye_id):
        raise scoring.UnpairedError(f"{len(eyes)} forecasts for {len(targets)} targets")
    draws = len(components) // len(eyes)
    mean, sd = (components[c].to_numpy().reshape(len(eyes), draws) for c in ("mean", "sd"))
    goal = targets.set_index("eye_id").loc[eyes]
    y = goal.y.to_numpy()
    median = mixture.quantile(0.5, mean, sd)
    out = pd.DataFrame({"eye_id": eyes, "patient_id": goal.patient_id.to_numpy(), "y": y, "median": median,
                        "absolute": np.abs(median - y), "squared": (median - y) ** 2, "bias": median - y,
                        "crps": mixture.crps(y, mean, sd), "pit": mixture.cdf(y, mean, sd),
                        "predictive_sd": np.sqrt((sd**2).mean(axis=1) + mean.var(axis=1))})  # fmt: skip
    for level in LEVELS:
        low, high = (mixture.quantile(q, mean, sd) for q in (0.5 - level / 2, 0.5 + level / 2))
        name = f"{level * 100:.0f}"
        out[f"cover{name}"], out[f"width{name}"] = ((y >= low) & (y <= high)).astype(float), high - low
    q05 = mixture.quantile(0.05, mean, sd)
    out["below5"], out["pinball5"] = (y < q05).astype(float), mixture.pinball(y, q05, 0.05)
    return out


SCORES = [
    "absolute",
    "squared",
    "bias",
    "crps",
    "cover50",
    "width50",
    "cover80",
    "width80",
    "cover95",
    "width95",
    "below5",
    "pinball5",
]


def summarise(rows: pd.DataFrame, boot) -> dict:
    p = scoring.by_patient(rows, SCORES)
    out = {"patients": len(p), "eyes": len(rows)}
    for name, column, f in (("crps", "crps", lambda m: m), ("mae", "absolute", lambda m: m), ("rmse", "squared", np.sqrt),
                            ("bias", "bias", lambda m: m), ("coverage95", "cover95", lambda m: m)):  # fmt: skip
        out[name] = f(p[column].mean())
        out[f"{name}_low"], out[f"{name}_high"] = boot.interval(p[column], f)
    for c in ("cover50", "cover80"):
        out[c.replace("cover", "coverage")] = p[c].mean()
    for c in ("width50", "width80", "width95", "pinball5"):
        out[c] = p[c].mean()
    out["share_below_5th_percentile"] = p.below5.mean()
    worst = rows.absolute.quantile([0.9, 0.95, 0.99])
    out |= {"error_p90": worst[0.9], "error_p95": worst[0.95], "error_p99": worst[0.99]}
    return out


def crossval_scores(t: Tables, where="crossval") -> pd.DataFrame:
    targets, rows = t.input("../targets/targets"), []
    for path in sorted((t.source / "r" / where).glob("*_components.parquet")):
        d = pd.read_parquet(path)
        assert_development(t.project, d[["eye_id"]].drop_duplicates())
        for (task, model, use), part in d.groupby(["task", "model", "use"], sort=False):
            s = score(part, targets[targets.task == task])
            rows.append(s.assign(task=task, model=model, use=use, repeat=int(d.repeat_id.iloc[0])))
    return pd.concat(rows, ignore_index=True)


def gain_rows(rows, boot, pairs, by="") -> list[dict]:
    out, have = [], set(zip(rows.model, rows.use, strict=True))
    for comparator, model in pairs:
        if comparator in have and model in have:
            for metric, label in (("crps", "CRPS"), ("absolute", "MAE"), ("pinball5", "pinball 5%")):
                d = scoring.paired(rows, model, comparator, metric)
                out.append(
                    {
                        "model": " ".join(model),
                        "comparator": " ".join(comparator),
                        "loss": label,
                        **scoring.difference(d, boot),
                    }
                )
    return out


def groups_of(t: Tables, eyes) -> dict[str, pd.Series]:
    tasks, histories = t.input("tasks"), t.input("histories")
    marks = tasks[tasks.task == MAIN].set_index("eye_id")
    own = histories[(histories.task == MAIN) & histories.same_eye].sort_values(["eye_id", "t"])
    first = own[own.groupby("eye_id").cumcount() < 2].groupby("eye_id").y.mean()

    def cut(x, edges, names, right=True):
        return pd.cut(x, edges, labels=names, right=right).reindex(eyes).astype(str)

    horizon = marks.target_t - marks.landmark_t
    return {
        "baseline MTD": cut(first, [-60, -12, -6, 0], ["-12 dB or worse", "-12 to -6 dB", "-6 to -2 dB"]),
        "horizon": cut(horizon, [0, 1.5, 2.0, 4.0], ["1 to 1.5 years", "1.5 to 2 years", "2 to 3 years"]),
        "exams in history": cut(marks.history_fields, [2, 3, 4, 60], ["3", "4", "5 or more"]),
        "years of history": cut(
            marks.landmark_t, [0, 2, 3, 60], ["1 to 2 years", "2 to 3 years", "over 3 years"]
        ),
    }


def forecasts(t: Tables) -> None:
    rows = crossval_scores(t)
    rows.to_parquet(t.source / "scored.parquet", index=False)
    boot = t.boot
    first = rows[rows.repeat == 1]
    keys = ["task", "model", "use"]
    t.save(
        pd.DataFrame(
            [dict(zip(keys, k, strict=True)) | summarise(p, boot) for k, p in first.groupby(keys, sort=False)]
        ),
        "cv_performance",
    )
    pairs = [(("M3", OWN), ("M4", OWN)), (("M3", OWN), ("M3", "both_eyes")), (("M4", OWN), ("M4", "both_eyes"))]  # fmt: skip
    t.save(
        pd.DataFrame(
            [
                {"task": task} | g
                for task, p in first.groupby("task", sort=False)
                for g in gain_rows(p, boot, pairs)
            ]
        ),
        "cv_differences",
    )

    main = first[(first.task == MAIN) & (first.use == OWN)]
    labels, performance, gains = groups_of(t, main.eye_id.unique()), [], []
    for by, group in labels.items():
        for name, part in main.groupby(main.eye_id.map(group)):
            if part.patient_id.nunique() < 20:
                continue
            performance += [
                {"by": by, "group": name, "model": m} | summarise(p, boot)
                for m, p in part.groupby("model", sort=False)
            ]
            gains += [{"by": by, "group": name} | g for g in gain_rows(part, boot, pairs[:1])]
    t.save(pd.DataFrame(performance), "cv_subgroups")
    t.save(pd.DataFrame(gains), "cv_subgroup_differences")

    pit = []
    for m, p in main.groupby("model", sort=False):
        w = 1 / p.groupby("patient_id").eye_id.transform("size")
        share = np.histogram(p.pit, bins=np.linspace(0, 1, 11), weights=w)[0] / w.sum()
        pit += [{"model": m, "bin": i + 1, "share": s} for i, s in enumerate(share)]
    t.save(pd.DataFrame(pit), "cv_pit")

    repeats = []
    for repeat, p in rows[(rows.task == MAIN) & (rows.use == OWN)].groupby("repeat"):
        for g in gain_rows(p, boot, pairs[:1]):
            repeats.append({"fold_assignment": repeat, "prior": "main"} | g)
    for name in t.settings["sensitivity"]["crossval"]:
        where = "crossval_" + "".join(c if c.isalnum() else "_" for c in name)
        while "__" in where:
            where = where.replace("__", "_")
        if (t.source / "r" / where).exists():
            repeats += [
                {"fold_assignment": 1, "prior": name} | g
                for g in gain_rows(crossval_scores(t, where), boot, pairs[:1])
            ]
    t.save(pd.DataFrame(repeats), "cv_repeats_and_priors")

    d = scoring.paired(main, ("M4", OWN), ("M3", OWN), "crps")
    rule, power = t.settings["h2"], []
    n = rule["protected_patients"]
    for gain, label in (
        (rule["threshold_db"], "the practical threshold"),
        (d.mean(), "the gain seen in development"),
    ):
        for alpha, step in ((0.05, "unadjusted"), (0.05 / 3, "strictest Holm step")):
            power.append({"true_gain_db": gain, "meaning": label, "alpha": alpha, "step": step, "protected_patients": n, "sd_of_difference": d.std(),
                          "power": scoring.t_power(gain, d.std(), n, alpha) if gain > 0 else 0.0})  # fmt: skip
    t.save(pd.DataFrame(power), "h2_projection")
    classic_forecasts(t, main)
    slope_uncertainty(t)


def subset_forecasts(t: Tables) -> None:
    """M5 beside M4, both trained on the same 300 patients of each fold and scored on every eye."""
    rows = crossval_scores(t, "crossval_subset")
    models = [m for m in ("M4", "M5", "M5_tails") if m in set(rows.model)]
    pairs = [((a, OWN), (b, OWN)) for a, b in (("M4", "M5"), ("M5", "M5_tails")) if b in models]
    whole = crossval_scores(t) if not (t.source / "scored.parquet").exists() else None
    whole = pd.read_parquet(t.source / "scored.parquet") if whole is None else whole
    whole = whole[(whole.repeat == 1) & (whole.task == MAIN) & (whole.use == OWN) & (whole.model == "M4")]
    joined = pd.concat([rows, whole.assign(model="M4 all patients")])
    everything = [("all eyes", "all", joined)]
    for by, group in groups_of(t, rows.eye_id.unique()).items():
        everything += [(by, n, p) for n, p in rows.groupby(rows.eye_id.map(group))]
    performance, gains = [], []
    for by, name, part in everything:
        if part.patient_id.nunique() < 20:
            continue
        label = {"by": by, "group": name}
        for m, p in part.groupby("model", sort=False):
            performance.append(label | {"model": m} | summarise(p, t.boot))
        extra = [(("M4 all patients", OWN), ("M4", OWN))] if by == "all eyes" else []
        gains += [label | g for g in gain_rows(part, t.boot, pairs + extra)]
    t.save(pd.DataFrame(performance), "cv_subset_performance")
    t.save(pd.DataFrame(gains), "cv_subset_differences")


def classic_forecasts(t: Tables, main) -> None:
    """Bayesian M3 against the lme4 forecasts of Phase 2, eye by eye."""
    path = t.project.artifacts / "phase2" / "scored.parquet"
    if not path.exists():
        return
    old = pd.read_parquet(path)
    old = old[(old.task == MAIN) & (old.model == "M3") & (old.use == OWN)].set_index("eye_id")
    new = main[main.model == "M3"].set_index("eye_id").loc[old.index]
    old_scores, new_scores = (
        scoring.by_patient(x.reset_index(), ["crps", "absolute"]).mean() for x in (old, new)
    )
    shift = new["median"] - old["mean"]
    ratio = new.predictive_sd / old.sd
    t.save(pd.DataFrame([{"eyes": len(old), "largest_shift_db": shift.abs().max(), "mean_absolute_shift_db": shift.abs().mean(),
                          "sd_ratio_median": ratio.median(), "sd_ratio_low": ratio.min(), "sd_ratio_high": ratio.max(),
                          "mae_lme4": old_scores.absolute, "mae_stan": new_scores.absolute, "crps_lme4": old_scores.crps,
                          "crps_stan": new_scores.crps}]), "agreement_forecasts")  # fmt: skip


def slope_uncertainty(t: Tables) -> None:
    """How uncertain individual slopes are at the landmark, for held-out patients."""
    rows = []
    marks = t.input("tasks").query("task == @MAIN").set_index("eye_id")
    for path in sorted((t.source / "r/crossval").glob("*_1_slopes.parquet")):
        d = pd.read_parquet(path)
        d = d[(d.task == MAIN) & (d.use == OWN)]
        # Nearly every history has three exams, so the time they span tells more than their number.
        d["years"] = pd.cut(
            d.eye_id.map(marks.landmark_t), [0, 2, 3, 60], labels=["1 to 2", "2 to 3", "over 3"]
        ).astype(str)
        for name, g in [("all", d), *d.groupby("years")]:
            rows.append({"model": d.model.iloc[0], "years_of_history": name, "eyes": len(g), "median_slope": g.slope_mean.median(),
                         "sd_of_slope_means": g.slope_mean.std(), "median_posterior_sd": g.slope_sd.median(),
                         "median_width95": (g.slope_high - g.slope_low).median(), "interval_includes_zero": ((g.slope_low < 0) & (g.slope_high > 0)).mean(),
                         "mean_probability_faster_than_1": g.fast_probability.mean(), "probability_above_half": (g.fast_probability > 0.5).mean(),
                         "median_effective_proposals": g.effective_proposals.median(), "lowest_effective_proposals": g.effective_proposals.min()})  # fmt: skip
    t.save(pd.DataFrame(rows), "slope_uncertainty")


# ---- GRAPE -----------------------------------------------------------------------------------


def grape(t: Tables) -> None:
    d = t.r("grape_estimates")
    classic = pd.read_csv(t.project.production_results / "phase4a" / "estimates.csv")
    classic = classic[(classic.analysis == "main") & (classic.predictor == "rnfl")].set_index("estimand")
    d["frequentist"] = d.quantity.map(classic.estimate)
    d["frequentist_low"], d["frequentist_high"] = d.quantity.map(classic.low), d.quantity.map(classic.high)
    t.save(d, "grape_estimates")
    v = t.r("grape_variances")
    prior = v[(v.condition == "main") & (v.source == "prior")].set_index(["exams", "quantity"]).sd
    post = v[v.source == "posterior"].copy()
    post["prior_sd"] = [prior.get(k) for k in zip(post.exams, post.quantity, strict=True)]
    post["posterior_to_prior_sd"] = post.sd / post.prior_sd
    t.save(post, "grape_variances")
    r = t.r("grape_recovery")
    rows = []
    for q, x in r.groupby("quantity", sort=False):
        for method, value in (("Bayesian", x["mean"]), ("lme4", x.classic)):
            e = value - x.truth
            hit = ((x.low <= x.truth) & (x.truth <= x.high)).mean() if method == "Bayesian" else np.nan
            rows.append({"estimand": q, "method": method, "data_sets": len(x), "truth": x.truth.iloc[0], "bias": e.mean(), "bias_mcse": e.std() / np.sqrt(len(x)),
                         "empirical_sd": e.std(), "rmse": np.sqrt((e**2).mean()), "coverage95": hit, "coverage_mcse": np.sqrt(hit * (1 - hit) / len(x)),
                         "fits_with_divergences": int((x.divergences > 0).sum()), "singular_share_lme4": x.singular.astype(float).mean()})  # fmt: skip
    t.save(pd.DataFrame(rows), "grape_recovery")


def pointwise(t: Tables) -> None:
    """The M6 feasibility run. Slopes of single eyes stay outside the results folder."""
    t.save(t.r("pointwise_attempts"), "pointwise_attempts")
    t.save(t.r("pointwise_parameters"), "pointwise_parameters")
    d = t.r("pointwise_slopes")
    rows = []
    for (source, model), x in d.groupby(["source", "model"], sort=False):
        e = x["mean"] - x.truth
        hit = (x["q2.5"] <= x.truth) & (x.truth <= x["q97.5"])
        known = source == "synthetic"
        rows.append({"source": source, "model": model, "eyes": len(x), "mean_slope": x["mean"].mean(), "sd_of_slopes": x["mean"].std(),
                     "median_width95": (x["q97.5"] - x["q2.5"]).median(), "bias": e.mean() if known else np.nan,
                     "rmse": np.sqrt((e**2).mean()) if known else np.nan, "coverage95": hit.mean() if known else np.nan})  # fmt: skip
    t.save(pd.DataFrame(rows), "pointwise_slopes")


def acceptance(t: Tables) -> None:
    """The specification's own pass marks, computed from the tables."""

    def table(name):
        path = t.out / f"{name}.csv"
        return pd.read_csv(path) if path.exists() else None

    rows = []

    def add(rule, value, limit, met):
        rows.append({"rule": rule, "value": value, "limit": limit, "met": bool(met)})

    sbc, back = table("sbc"), table("recovery")
    if sbc is not None:
        for model, d in sbc.groupby("model"):
            limit = f"Holm p at least {t.settings['sbc']['material_p']}, at most {t.settings['sbc']['failed_share']:.0%} failed"
            value = f"smallest Holm p {d.p_holm.min():.3g}, {d.failed_share.max():.1%} failed"
            add(f"{model}: calibration in simulation", value, limit, not d.material_departure.any())
    if back is not None:
        d = back[(back.scenario == "skewed") & (back.model == "M4")].set_index("quantity")
        bias, mcse = d.bias["rate"], d.bias_mcse["rate"]
        limit = "within 2 Monte Carlo SEs or below 0.01"
        add(
            "M4: bias of the mean slope, skewed data",
            f"{bias:.4f} (SE {mcse:.4f})",
            limit,
            abs(bias) < max(0.01, 2 * mcse),
        )
        for q, name in (("rate", "mean slope"), ("lambda", "skew parameter")):
            add(
                f"M4: coverage of the {name}, skewed data",
                f"{d.coverage[q]:.0%}",
                "90% to 99%",
                0.90 <= d.coverage[q] <= 0.99,
            )
    if (a := table("agreement")) is not None:
        d = a.set_index("quantity").loc["slope_db_per_year"]
        add(
            "M3: Stan and lme4 mean slopes agree",
            f"{d.difference:.4f} dB/year",
            f"within {d.target}",
            abs(d.difference) <= d.target,
        )
    if (f := table("diagnostics")) is not None and "run" in f:
        d = f[f.run == "all development patients"].groupby("model").tail(1)
        for r in d.itertuples():
            value = f"R-hat {r.highest_rhat:.4f}, ESS {min(r.lowest_ess_bulk, r.lowest_ess_tail):.0f}, {r.divergences:.0f} divergences"
            add(
                f"{r.model}: convergence, all development patients",
                value,
                "R-hat below 1.01, ESS above 400, none",
                r.computation_ok,
            )
    if (c := table("predictive_checks")) is not None:
        for model, d in c[c.kind == "core"].groupby("model"):
            add(
                f"{model}: core posterior predictive checks",
                f"{d.passed.sum()} of {len(d)}",
                "all",
                d.passed.all(),
            )
    t.save(pd.DataFrame(rows), "acceptance")


def write_all(project, settings) -> None:
    t = Tables(project, settings)
    jobs = [("prior_predictive", prior_predictive), ("sbc_M3", calibration_checks), ("recovery", recovery), ("slopes", individual_slopes),
            ("full_parameters", fits), ("full_parameters", frequentist_agreement), ("crossval/M4_1_components", forecasts), ("crossval_subset/M5_1_components", subset_forecasts), ("grape_estimates", grape), ("pointwise_slopes", pointwise)]  # fmt: skip
    for needed, job in jobs:
        if t.has(needed):
            job(t)
    for name in ("benchmark", "sensitivity", "sensitivity_m5"):
        if t.has(name):
            t.save(t.r(name), name)
    acceptance(t)
    t.save(
        pd.DataFrame(
            [{"package": p, "version": version(p)} for p in ("numpy", "pandas", "scipy", "pyarrow")]
        ),
        "python_versions",
    )
