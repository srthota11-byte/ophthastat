"""Aggregate tables of Phase 5. No row describes a single patient."""

import json

import numpy as np
import pandas as pd
from scipy import stats

from . import risk_inputs, risk_synthetic
from .pipeline import write_csv
from .reliability import lines, slope_reliability
from .risk_benchmarks import logistic, patient_weights, riskiest
from .risk_scoring import (
    Resampler,
    as_rows,
    classification,
    continuous,
    flagged,
    net_benefit,
    quick,
    ranking,
    summary,
)
from .scoring import t_power

SHORT = ["age", "mtd", "psd"]
SLOPE_MODELS = ["H3", "severity_only", "ridge", "boosting"]
RISK_MODELS = [*SLOPE_MODELS, "logistic", "logistic_severity"]
LABEL = (
    "Internal cross-validation on UWHVF development patients under unrecorded care. Prognostic only: "
    "not clinically validated, not a treatment effect, and not evidence that enrichment shrinks a trial."
)


def out(project):
    return project.results / "phase5"


def read(project, *name) -> pd.DataFrame:
    return pd.read_parquet(project.artifacts.joinpath("phase5", *name[:-1], f"{name[-1]}.parquet"))


def _save(data: dict, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


# ---- Shared steps ---------------------------------------------------------------------------------


def comparators(d: pd.DataFrame) -> pd.DataFrame:
    """Mean slope and prevalence of the training patients of every eye, each patient counting once.

    ``d`` may hold several runs. Eyes with set "new" are compared with all training patients of the run.
    """
    d = d.assign(fast=d.fast.astype(float))
    train = d[d.set == "train"] if "set" in d else d
    p = train.groupby(["run", "patient_id"]).agg(
        y=("y", "mean"), fast=("fast", "mean"), fold=("fold", "first")
    )
    total = p.groupby("run")[["y", "fast"]].sum().assign(n=p.groupby("run").size())
    fold = p.groupby(["run", "fold"])[["y", "fast"]].sum().assign(n=p.groupby(["run", "fold"]).size())
    index = pd.MultiIndex.from_frame(d[["run", "fold"]])
    own, everyone = fold.reindex(index).fillna(0), total.reindex(d.run)
    n = everyone.n.to_numpy() - own.n.to_numpy()
    return d.assign(
        base=(everyone.y.to_numpy() - own.y.to_numpy()) / n,
        base_risk=(everyone.fast.to_numpy() - own.fast.to_numpy()) / n,
        fast=d.fast.astype(bool),
    )


def joined(data: pd.DataFrame, predictions: pd.DataFrame, settings: dict) -> pd.DataFrame:
    """Predictions beside outcomes. Every model must cover exactly the same eyes of a run."""
    line = settings["outcome"]["fast_db_per_year"]
    keep = [c for c in ("run", "model", "eye_id", "mean", "sd", "risk", "cut") if c in predictions]
    d = data.merge(predictions[keep], on=["run", "eye_id"], validate="one_to_many")
    wanted = data.groupby("run").size()
    found = d.groupby(["model", "run"]).size()
    if (found != wanted.reindex(found.index.get_level_values("run")).to_numpy()).any():
        raise ValueError("a model does not cover every eye of its data set")
    normal = stats.norm.cdf((line - d["mean"]) / d.sd)
    return d.assign(risk=d.risk.fillna(pd.Series(normal, d.index)) if "risk" in d else normal)


def one_run(d: pd.DataFrame) -> dict:
    """Scores without bootstrap intervals, for one model on one data set."""
    w = patient_weights(d.patient_id)
    row = {"eyes": len(d), "patients": d.patient_id.nunique()}
    if d["mean"].notna().all():
        row["r2"], row["gain"] = quick(d.y.to_numpy(), d["mean"].to_numpy(), d.base.to_numpy(), w)
        gain = ((d.base - d.y) ** 2 - (d["mean"] - d.y) ** 2).groupby(d.patient_id).mean()
        t = gain.mean() / (gain.std() / np.sqrt(len(gain)))
        row["t"], row["p"] = t, 1.0 if not gain.mean() > 0 else 2 * stats.t.sf(t, len(gain) - 1)
        row["coverage95"] = np.average(abs(d["mean"] - d.y) <= 1.959964 * d.sd, weights=w)
        x, y = d["mean"], d.y
        cx = x - np.average(x, weights=w)
        row["calibration_slope"] = (w * cx * y).sum() / (w * cx**2).sum()
    if d.fast.any() and not d.fast.all():
        row["auroc"], row["average_precision"] = ranking(d.fast, d.risk, w[None])[0]
        row["brier_gain"] = np.average((d.base_risk - d.fast) ** 2 - (d.risk - d.fast) ** 2, weights=w)
    return row


def per_run(d: pd.DataFrame, by=("model", "run")) -> pd.DataFrame:
    rows = [dict(zip(by, key, strict=True)) | one_run(part) for key, part in d.groupby(list(by), sort=False)]
    return pd.DataFrame(rows)


def monte_carlo(x: pd.Series) -> dict:
    x = x.dropna()
    return {
        "runs": len(x),
        "mean": x.mean(),
        "mcse": x.std() / np.sqrt(len(x)),
        "low": x.quantile(0.025),
        "high": x.quantile(0.975),
    }


# ---- Before any outcome ---------------------------------------------------------------------------


def availability(base, candidates, settings) -> pd.DataFrame:
    rows = []
    for name in settings["predictors"]:
        for group, d in (("risk cohort", base), ("all eyes that meet the baseline rule", candidates)):
            x = d[name]
            q = x.quantile([0.25, 0.5, 0.75])
            rows.append(
                {
                    "predictor": name,
                    "group": group,
                    "patients": d.patient_id.nunique(),
                    "eyes": len(d),
                    "missing": int(x.isna().sum()),
                    "mean": x.mean(),
                    "sd": x.std(),
                    "q25": q[0.25],
                    "median": q[0.5],
                    "q75": q[0.75],
                }
            )
    return pd.DataFrame(rows)


def validation(project, settings) -> None:
    """Recovery, performance and the gate, from the synthetic data sets."""
    recovery, performance, ceiling, benchmarks = [], [], [], []
    for name in settings["synthetic"]["scenarios"]:
        true, data = risk_synthetic.truth(settings, name), comparators(read(project, "truth", name))
        fits = read(project, "r", f"synthetic_{name}_fits")
        attempts = read(project, "r", f"synthetic_{name}_attempts")
        full = fits[(fits.model == "H3") & (fits.fold == 0)]
        for k in SHORT:
            if np.isfinite(true[k]):
                error = full[f"b_{k}"] - true[k]
                hit = (error.abs() <= 1.959964 * full[f"se_{k}"]).mean()
                m = monte_carlo(error)
                recovery.append(
                    {
                        "scenario": name,
                        "coefficient": k,
                        "truth": true[k],
                        "data_sets": len(full),
                        "bias": m["mean"],
                        "bias_mcse": m["mcse"],
                        "bias_in_mcse": m["mean"] / m["mcse"],
                        "empirical_se": error.std(),
                        "mean_model_se": full[f"se_{k}"].mean(),
                        "coverage": hit,
                        "coverage_mcse": np.sqrt(hit * (1 - hit) / len(full)),
                    }
                )
        final = attempts[(attempts.model == "H3")].groupby(["run", "fold"]).converged.max()
        d = joined(data, read(project, "r", f"synthetic_{name}_predictions"), settings)
        d["run_set"] = d.run
        for where, part in d.groupby("set"):
            for model, scores in per_run(part).groupby("model"):
                row = {"scenario": name, "patients": where, "model": model, "data_sets": len(scores)}
                for c in ("r2", "auroc"):
                    m = monte_carlo(scores[c])
                    row |= {
                        c: m["mean"],
                        f"{c}_mcse": m["mcse"],
                        f"{c}_low": m["low"],
                        f"{c}_high": m["high"],
                    }
                row |= {
                    "rejected": (scores.p < 0.05).mean(),
                    "coverage95": scores.coverage95.mean(),
                    "calibration_slope_median": scores.calibration_slope.median(),
                    "singular_fits": fits[(fits.model == model)].singular.astype(float).mean(),
                    "failed_fits": 1 - final.mean() if model == "H3" else np.nan,
                }
                performance.append(row)
        ceiling.append(_ceiling(d[(d.model == "H3") & (d.set == "train")], name, settings))
        if name in settings["synthetic"]["benchmark_scenarios"]:
            b = read(project, "benchmarks", f"synthetic_{name}")
            some = data[data.run.isin(b.run) & (data.set == "train")]
            r = read(project, "r", f"synthetic_{name}_predictions")
            r = r[r.run.isin(b.run) & (r.fold > 0)]
            both = pd.concat([b[~b.model.str.startswith("training")], r], ignore_index=True)
            for model, scores in per_run(joined(some, both, settings)).groupby("model"):
                row = {"scenario": name, "model": model, "data_sets": len(scores)}
                for c in ("r2", "auroc"):
                    if c in scores and scores[c].notna().any():
                        m = monte_carlo(scores[c])
                        row |= {
                            c: m["mean"],
                            f"{c}_mcse": m["mcse"],
                            f"{c}_low": m["low"],
                            f"{c}_high": m["high"],
                        }
                benchmarks.append(row)
    recovery, performance = pd.DataFrame(recovery), pd.DataFrame(performance)
    write_csv(recovery, out(project) / "synthetic_recovery.csv")
    write_csv(performance, out(project) / "synthetic_performance.csv")
    write_csv(pd.DataFrame(ceiling), out(project) / "synthetic_noise.csv")
    write_csv(pd.DataFrame(benchmarks), out(project) / "synthetic_benchmarks.csv")
    _save(gate(recovery, performance, settings), out(project) / "validation_gate.json")


def _ceiling(d, name, settings) -> dict:
    """What the noise of the outcome does to a perfect rule, and to labels. Synthetic truth only."""
    line, rows = settings["outcome"]["fast_db_per_year"], []
    for _, p in d.groupby("run"):
        w, y, base = patient_weights(p.patient_id), p.y.to_numpy(), p.base.to_numpy()
        true, truly = p.true_slope.to_numpy(), p.true_slope.to_numpy() < line
        fast, row = p.fast.to_numpy(bool), {}
        row["r2_true_slope_known"] = quick(y, true, base, w)[0]
        row["r2_true_effect_known"] = quick(y, p.true_mean.to_numpy(), base, w)[0]
        row["r2_H3"] = quick(y, p["mean"].to_numpy(), base, w)[0]
        row["r2_H3_against_true_slope"] = quick(true, p["mean"].to_numpy(), base, w)[0]
        row["observed_fast"], row["truly_fast"] = np.average(fast, weights=w), np.average(truly, weights=w)
        row["observed_fast_that_are_truly_fast"] = (
            np.average(truly[fast], weights=w[fast]) if fast.any() else np.nan
        )
        row["truly_fast_seen_as_fast"] = np.average(fast[truly], weights=w[truly]) if truly.any() else np.nan
        if fast.any():
            row["auroc_true_slope_known"] = ranking(fast, -true, w[None])[0, 0]
            row["auroc_H3"] = ranking(fast, p.risk, w[None])[0, 0]
        if truly.any():
            row["auroc_H3_against_true_label"] = ranking(truly, p.risk, w[None])[0, 0]
        rows.append(row)
    return {"scenario": name, "data_sets": len(rows), **pd.DataFrame(rows).mean().to_dict()}


def gate(recovery, performance, settings) -> dict:
    rule = settings["synthetic"]["gate"]
    r = recovery[recovery.scenario.isin(rule["linear"])]
    p = performance[(performance.model == "H3") & performance.scenario.isin(rule["no_signal"])]
    inside, new = p[p.patients == "train"], p[p.patients == "new"]
    low, high = rule["coverage"]
    checks = {
        "coefficients_unbiased": bool((r.bias_in_mcse.abs() <= rule["bias_in_mcse"]).all()),
        "coefficient_intervals_cover": bool(r.coverage.between(low, high).all()),
        "no_r2_without_signal": bool((inside.r2 <= rule["chance_in_mcse"] * inside.r2_mcse).all()),
        "no_discrimination_without_signal": bool(
            (inside.auroc - 0.5 <= rule["chance_in_mcse"] * inside.auroc_mcse).all()
        ),
        "plan_test_keeps_its_error_rate": bool((new.rejected <= rule["type_one_error"]).all()),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "largest_bias_in_mcse": float(r.bias_in_mcse.abs().max()),
        "coverage_range": [float(r.coverage.min()), float(r.coverage.max())],
        "largest_no_signal_r2": float(inside.r2.max()),
        "largest_no_signal_auroc": float(inside.auroc.max()),
        "largest_type_one_error": float(new.rejected.max()),
        "data_sets": int(r.data_sets.min()),
    }


# ---- Real outcomes --------------------------------------------------------------------------------


class Development:
    """Outcomes, predictions and resampling weights of the main analysis (repeat 1)."""

    def __init__(self, project, settings):
        self.settings, self.eyes = settings, comparators(read(project, "inputs", "eyes"))
        self.fits = read(project, "r", "development_fits")
        r = read(project, "r", "development_predictions")
        b = read(project, "benchmarks", "development")
        self.all = joined(self.eyes, r, settings)
        repeats = self.eyes[self.eyes.run.str.startswith("repeat")]
        self.repeats = joined(
            repeats,
            pd.concat([r[r.run.str.startswith("repeat")], b[b.model != "training_mean"]], ignore_index=True),
            settings,
        )
        training = b[b.model == "training_mean"].merge(
            repeats[["run", "eye_id", "base"]], on=["run", "eye_id"]
        )
        if not np.allclose(training["mean"], training.base):
            raise ValueError("the two calculations of the training mean disagree")
        self.main = self._sorted(self.repeats[self.repeats.run == "repeat_1"])
        self.table = self._sorted(self.eyes[self.eyes.run == "repeat_1"])
        self.boot = self.resampler(self.table)

    @staticmethod
    def _sorted(d):
        return d.sort_values("eye_id").reset_index(drop=True)

    def resampler(self, d) -> Resampler:
        rule = self.settings["bootstrap"]
        return Resampler(d.patient_id, rule["resamples"], rule["seed"])

    def model(self, name) -> pd.DataFrame:
        return self._sorted(self.main[self.main.model == name])

    def training(self, model: str, fold: int) -> pd.DataFrame:
        """Training eyes of a fold with the fitted values of a mixed regression."""
        f = self.fits[(self.fits.run == "repeat_1") & (self.fits.model == model) & (self.fits.fold == fold)]
        f, d = f.iloc[0], self.table[self.table.fold != fold]
        names = self.settings["models"][model]
        return d.assign(mean=f.b_intercept + sum(f[f"b_{k}"] * d[k] for k in names))


def write_all(project, settings) -> None:
    dev, where = Development(project, settings), out(project)
    for name, table in {
        "outcome_summary": outcome_summary(dev),
        "performance": performance(dev),
        "classification": classification_table(dev),
        "thresholds": thresholds(dev),
        "decision_curve": decision_curve(dev),
        "calibration_groups": calibration_groups(dev),
        # The specification allows no p-value on development data, so the test columns are left out.
        "repeats": per_run(dev.repeats).drop(columns=["t", "p"]).sort_values(["model", "run"]),
        "sensitivity": sensitivity(project, dev),
        "subgroups": subgroups(dev),
        "coefficients": coefficients(dev),
        "convergence": convergence(project),
        "tuning": tuning(project),
        "negative_controls": negative_controls(project, dev),
        "reliability": reliability(dev),
        "label_stability": label_stability(dev),
        "halves": halves(project, dev),
        "returners": returners(project),
        "power": power(dev),
    }.items():
        write_csv(table, where / f"{name}.csv")
    chosen = selection(dev)
    write_csv(chosen, where / "selection.csv")
    _save(enrichment_export(dev, chosen, settings), where / "enrichment_inputs.json")


def outcome_summary(dev) -> pd.DataFrame:
    d, line = dev.table, dev.settings["outcome"]["fast_db_per_year"]
    w = patient_weights(d.patient_id)
    pair = d[d.groupby("patient_id").eye_id.transform("size") == 2]
    pair = pair.y.to_numpy().reshape(-1, 2)
    q = d.y.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
    y2 = ((d.y - d.base) ** 2).groupby(d.patient_id).mean().sort_values(ascending=False)
    top = y2.iloc[: round(len(y2) * 0.05)].sum() / y2.sum()
    rows = {
        "patients": d.patient_id.nunique(),
        "eyes": len(d),
        "patients with two eyes": len(pair),
        "later exams": d.later_exams.sum(),
        "later exams per eye, median": d.later_exams.median(),
        "years from first to last later exam, median": d.later_years.median(),
        "mean later slope, patients equal": np.average(d.y, weights=w),
        "mean later slope, eyes equal": d.y.mean(),
        "SD of later slopes": d.y.std(),
        **{f"later slope, {int(k * 100)}th percentile": v for k, v in q.items()},
        "excess kurtosis of later slopes": d.y.kurt(),
        "correlation between a patient's two eyes": np.corrcoef(np.vstack([pair, pair[:, ::-1]]).T)[0, 1],
        f"fast eyes (below {line:g} dB/year)": d.fast.sum(),
        "patients with a fast eye": d[d.fast].patient_id.nunique(),
        "share fast, patients equal": np.average(d.fast, weights=w),
        "share fast, eyes equal": d.fast.mean(),
        "share of comparator loss from the 5% of patients with the largest loss": top,
    }
    return pd.DataFrame({"quantity": rows.keys(), "value": rows.values()})


def performance(dev) -> pd.DataFrame:
    parts, d = [], dev.table
    base = continuous(d.y, d.base, d.base, dev.boot)
    parts.append(as_rows({k: base[k] for k in ("mse", "rmse", "mae", "bias")}, model="training_mean"))
    for m in [*SLOPE_MODELS, "training_mean_of_eyes"]:
        p = dev.model(m)
        draws = continuous(p.y, p["mean"], p.base, dev.boot, p.sd, dev.settings["intervals"])
        if m.startswith("training"):
            draws = {k: v for k, v in draws.items() if not k.startswith("calibration")}
        parts.append(as_rows(draws, model=m))
    h3 = dev.model("H3")
    for m in SLOPE_MODELS[1:]:  # the same eyes, so differences are paired
        p = dev.model(m)
        r2 = continuous(p.y, p["mean"], p.base, dev.boot)["r2"]
        diff = continuous(h3.y, h3["mean"], h3.base, dev.boot)["r2"] - r2
        parts.append(as_rows({"r2_of_H3_minus_this": diff}, model=m))
    return pd.concat(parts, ignore_index=True)


def classification_table(dev) -> pd.DataFrame:
    parts = []
    for m in RISK_MODELS:
        p = dev.model(m)
        parts.append(as_rows(classification(p.fast, p.risk, p.base_risk, dev.boot), model=m))
    d = dev.table
    m = dev.boot.means((d.base_risk - d.fast) ** 2)[:, 0]
    parts.append(as_rows({"brier": m}, model="training_prevalence"))
    return pd.concat(parts, ignore_index=True)


def _cuts(dev, model, p) -> np.ndarray:
    """Risk cut-off of every eye that flags the riskiest quarter of its training patients."""
    if model not in dev.settings["models"]:
        return p.cut.to_numpy()
    share, cuts = dev.settings["classification"]["training_quantile"], {}
    for fold in p.fold.unique():
        t = dev.training(model, fold)
        slope = riskiest(-t["mean"], patient_weights(t.patient_id), share)
        cuts[fold] = -slope
    return p.fold.map(cuts).to_numpy()  # here a cut-off of the predicted slope


def thresholds(dev) -> pd.DataFrame:
    parts = []
    for m in RISK_MODELS:
        p = dev.model(m)
        for t in dev.settings["classification"]["thresholds"]:
            parts.append(
                as_rows(flagged(p.fast, p.risk >= t, dev.boot), model=m, rule=f"risk {t:.0%} or more")
            )
        cut = _cuts(dev, m, p)
        flag = p["mean"] <= cut if m in dev.settings["models"] else p.risk >= cut
        parts.append(as_rows(flagged(p.fast, flag, dev.boot), model=m, rule="riskiest quarter"))
    return pd.concat(parts, ignore_index=True)


def decision_curve(dev) -> pd.DataFrame:
    rule, parts = dev.settings["decision_curve"], []
    grid = np.round(np.arange(rule["low"], rule["high"] + 1e-9, rule["step"]), 4)
    for m in RISK_MODELS:
        p = dev.model(m)
        for t in grid:
            parts.append(as_rows(net_benefit(p.fast, p.risk, t, dev.boot), model=m, threshold=t))
    return pd.concat(parts, ignore_index=True)


def calibration_groups(dev, groups=5) -> pd.DataFrame:
    rows = []
    for m in RISK_MODELS:
        p = dev.model(m)
        kinds = [("fast share", p.risk, p.fast.astype(float))]
        if p["mean"].notna().all():
            kinds.append(("slope", p["mean"], p.y))
        for kind, predicted, observed in kinds:
            label = pd.qcut(predicted.rank(method="first"), groups, labels=False)
            for g in range(groups):
                keep = (label == g).to_numpy()
                boot = dev.resampler(p[keep])
                draws = boot.means(np.column_stack([predicted[keep], observed[keep]]))
                rows.append(
                    {
                        "model": m,
                        "kind": kind,
                        "group": g + 1,
                        "patients": boot.patients,
                        "eyes": int(keep.sum()),
                        "predicted": draws[0, 0],
                        **{f"observed_{k}": v for k, v in summary(draws[:, 1]).items() if k != "undefined"},
                    }
                )
    return pd.DataFrame(rows).rename(columns={"observed_estimate": "observed"})


def _scored(dev, p, **labels) -> pd.DataFrame:
    boot = dev.resampler(p)
    draws = continuous(p.y, p["mean"], p.base, boot)
    draws = {k: draws[k] for k in ("r2", "gain", "mse", "mae", "bias", "calibration_slope")}
    if p.fast.any():
        draws["auroc"] = boot.by_chunk(lambda w: ranking(p.fast, p.risk, w))[:, 0]
    draws["share_fast"] = boot.means(p.fast)[:, 0]
    return as_rows(draws, **labels, patients=boot.patients, eyes=len(p))


def sensitivity(project, dev) -> pd.DataFrame:
    h3 = dev.all[dev.all.model == "H3"]
    runs = [r for r in h3.run.unique() if r == "repeat_1" or not r.startswith("repeat")]
    parts = [
        _scored(dev, dev._sorted(h3[h3.run == r]), analysis="main" if r == "repeat_1" else r) for r in runs
    ]
    p = dev.model("H3")
    eyes = dev.table.y.to_numpy()
    folds = dev.table.fold.to_numpy()
    plain = np.array([eyes[folds != f].mean() for f in folds])
    parts.append(_scored(dev, p.assign(base=plain), analysis="comparator_mean_of_eyes"))
    w = return_weights(project, dev)
    m = dev.boot.means(
        np.column_stack([w * (p["mean"] - p.y) ** 2, w * (p.base - p.y) ** 2, w, w * abs(p["mean"] - p.y)])
    ).T
    draws = {"r2": 1 - m[0] / m[1], "gain": (m[1] - m[0]) / m[2], "mse": m[0] / m[2], "mae": m[3] / m[2]}
    parts.append(as_rows(draws, analysis="weighted_for_returning", patients=dev.boot.patients, eyes=len(p)))
    return pd.concat(parts, ignore_index=True)


def _returning(project) -> pd.DataFrame:
    c = read(project, "inputs", "candidates")
    c["in_cohort"] = c.eye_id.isin(read(project, "inputs", "baseline").eye_id)
    return c


def return_weights(project, dev) -> np.ndarray:
    """Inverse of the modelled probability of having a later slope, scaled to a mean of 1."""
    c = _returning(project).dropna(subset=SHORT)
    x, seen = c[SHORT].to_numpy(float), c.in_cohort.to_numpy(bool)
    p = pd.Series(logistic(x, seen, patient_weights(c.patient_id), x), c.eye_id)
    w = 1 / p.reindex(dev.table.eye_id).to_numpy()
    if np.isnan(w).any():
        raise ValueError("an eye of the cohort has no probability of returning")
    w = np.clip(w, *np.quantile(w, dev.settings["sensitivity"]["weight_limits"]))
    return w / w.mean()


def returners(project) -> pd.DataFrame:
    c, rows = _returning(project), []
    for label, d in (("with a later slope", c[c.in_cohort]), ("without", c[~c.in_cohort])):
        for k in ("baseline_age_years", "baseline_mtd_db", "baseline_psd_db"):
            rows.append(
                {
                    "group": label,
                    "predictor": k,
                    "patients": d.patient_id.nunique(),
                    "eyes": len(d),
                    "mean": d[k].mean(),
                    "sd": d[k].std(),
                    "median": d[k].median(),
                }
            )
    t = pd.DataFrame(rows)
    wide = t.pivot(index="predictor", columns="group", values=["mean", "sd"])
    gap = wide["mean"]["with a later slope"] - wide["mean"]["without"]
    pooled = np.sqrt((wide["sd"] ** 2).mean(axis=1))
    return t.assign(standardised_difference=t.predictor.map(gap / pooled))


def _groups(dev) -> dict:
    d, rule = dev.table, dev.settings["subgroups"]
    noise = dev.settings["reliability"]["residual_sd_db"][2]
    se = noise / np.sqrt(d.sxx)

    def cut(x, edges, right):
        return pd.cut(x, edges, right=right).map(lambda i: f"{i.left:g} to {i.right:g}")

    return {
        "baseline MTD (dB)": cut(d.baseline_mtd_db, rule["baseline_mtd_db"], True).astype(str),
        "years of later follow-up": cut(d.later_years + 1e-9, rule["followup_years"], False).astype(str),
        "later exams": pd.cut(d.later_exams, rule["later_exams"], labels=["4", "5 to 6", "7 or more"]).astype(str),
        "precision of the slope": pd.qcut(se, rule["slope_se_groups"], labels=["most precise third", "middle", "least precise third"]).astype(str),
    }  # fmt: skip


def subgroups(dev) -> pd.DataFrame:
    p, parts = dev.model("H3"), []
    for by, labels in _groups(dev).items():
        for g in pd.unique(labels):
            part = p[(labels == g).to_numpy()]
            if part.patient_id.nunique() < dev.settings["subgroups"]["minimum_patients"]:
                row = {"by": by, "group": g, "measure": "too few patients"}
                parts.append(pd.DataFrame([row | {"patients": part.patient_id.nunique(), "eyes": len(part)}]))
            else:
                parts.append(_scored(dev, part, by=by, group=g))
    return pd.concat(parts, ignore_index=True)


def coefficients(dev) -> pd.DataFrame:
    """The regressions fitted to all development patients, and how their coefficients vary over folds."""
    rows = []
    for (run, m), f in dev.fits.groupby(["run", "model"], sort=False):
        if run.startswith("repeat") and run != "repeat_1":
            continue
        full, cv = f[f.fold == 0].iloc[0], f[f.fold > 0]
        for k in ["intercept", *dev.settings["models"][m]]:
            b, se = full[f"b_{k}"], full[f"se_{k}"]
            rows.append(
                {
                    "analysis": "main" if run == "repeat_1" else run,
                    "model": m,
                    "term": k,
                    "estimate": b,
                    "se": se,
                    "low": b - 1.959964 * se,
                    "high": b + 1.959964 * se,
                    "fold_minimum": cv[f"b_{k}"].min(),
                    "fold_maximum": cv[f"b_{k}"].max(),
                }
            )
        for k in ("patient_sd", "residual_sd"):
            rows.append(
                {
                    "analysis": "main" if run == "repeat_1" else run,
                    "model": m,
                    "term": k,
                    "estimate": full[k],
                    "fold_minimum": cv[k].min(),
                    "fold_maximum": cv[k].max(),
                }
            )
    return pd.DataFrame(rows)


def convergence(project) -> pd.DataFrame:
    rows = []
    for name in ("development", "shuffled_outcomes"):
        a = read(project, "r", f"{name}_attempts")
        for m, part in a.groupby("model"):
            fit = part.groupby(["run", "fold"])
            rows.append(
                {
                    "data": name,
                    "model": m,
                    "fits": fit.ngroups,
                    "second_optimiser": int((fit.size() > 1).sum()),
                    "not_converged": int((~fit.converged.max()).sum()),
                    "patient_variance_zero": int(part.singular.fillna(False).astype(bool).sum()),
                }
            )
    return pd.DataFrame(rows)


def tuning(project) -> pd.DataFrame:
    c = read(project, "benchmarks", "development_choices")
    names = [k for k in ("penalty", "leaves", "trees") if k in c]
    counts = c.groupby(["model", *names], dropna=False).size()
    return counts.rename("folds").reset_index().sort_values(["model", "folds"], ascending=[True, False])


def negative_controls(project, dev) -> pd.DataFrame:
    """Scores after outcomes were swapped between patients, beside the real ones."""
    data = comparators(read(project, "inputs", "shuffled"))
    r = read(project, "r", "shuffled_outcomes_predictions")
    b = read(project, "benchmarks", "shuffled")
    chance = dev.settings["synthetic"]["gate"]["chance_in_mcse"]
    parts = [per_run(joined(data, r, dev.settings))]
    parts.append(
        per_run(joined(data[data.run.isin(b.run)], b[~b.model.str.startswith("training")], dev.settings))
    )
    scores, rows = pd.concat(parts, ignore_index=True), []
    real = per_run(dev.main).set_index("model")
    write = project.artifacts / "phase5" / "scores_shuffled.parquet"
    scores.to_parquet(write, index=False)
    for m, s in scores.groupby("model"):
        for c, null in (("r2", 0.0), ("auroc", 0.5), ("brier_gain", 0.0)):
            if c not in s or s[c].notna().sum() == 0:
                continue
            x = monte_carlo(s[c])
            rows.append(
                {
                    "model": m,
                    "measure": c,
                    "shuffles": x["runs"],
                    "mean": x["mean"],
                    "mcse": x["mcse"],
                    "low": x["low"],
                    "high": x["high"],
                    "maximum": s[c].max(),
                    "passed": bool(x["mean"] - null <= chance * x["mcse"]),
                    "real_outcomes": real.loc[m, c],
                    "share_of_shuffles_at_or_above_real": (s[c] >= real.loc[m, c]).mean(),
                }
            )
    return pd.DataFrame(rows)


# ---- Reliability of the outcome ---------------------------------------------------------------------


def reliability(dev) -> pd.DataFrame:
    """Model-based: Phase 2's slope SD with a range of noise, on the real visit times."""
    d, rule, rows = dev.table, dev.settings["reliability"], []
    groups = {"all": pd.Series("all", d.index)} | {
        k: v for k, v in _groups(dev).items() if k in ("years of later follow-up", "later exams")
    }
    for by, labels in groups.items():
        for g in pd.unique(labels):
            keep = (labels == g).to_numpy()
            for noise in rule["residual_sd_db"]:
                se = noise / np.sqrt(d.sxx[keep])
                rows.append(
                    {
                        "by": by,
                        "group": g,
                        "eyes": int(keep.sum()),
                        "patients": d.patient_id[keep].nunique(),
                        "residual_sd_db": noise,
                        "median_standard_error": se.median(),
                        "median_reliability": slope_reliability(
                            rule["slope_sd"], noise, d.sxx[keep]
                        ).median(),
                        "overall_reliability": rule["slope_sd"] ** 2
                        / (rule["slope_sd"] ** 2 + (se**2).mean()),
                        "observed_slope_sd": d.y[keep].std(),
                        "own_residual_sd_median": d.own_residual_sd[keep].median(),
                    }
                )
    return pd.DataFrame(rows)


def label_stability(dev) -> pd.DataFrame:
    """How far observed fast labels would match true ones if M3 held. Simulated on the real visit times."""
    d, rule = dev.table, dev.settings["reliability"]
    line, rng, rows = dev.settings["outcome"]["fast_db_per_year"], np.random.default_rng(rule["seed"]), []
    shape = (rule["draws"] * 10, len(d))
    true = rng.normal(rule["mean_slope"], rule["slope_sd"], shape)
    z1, z2 = rng.standard_normal(shape), rng.standard_normal(shape)
    groups = {"all": np.ones(len(d), bool)} | {
        g: (_groups(dev)["later exams"] == g).to_numpy() for g in ("4", "5 to 6", "7 or more")
    }
    for noise in rule["residual_sd_db"]:
        se = noise / np.sqrt(d.sxx.to_numpy())
        seen, again, truly = true + se * z1 < line, true + se * z2 < line, true < line
        for g, k in groups.items():
            s, a, t = seen[:, k], again[:, k], truly[:, k]
            rows.append(
                {
                    "later_exams": g,
                    "eyes": int(k.sum()),
                    "residual_sd_db": noise,
                    "truly_fast": t.mean(),
                    "observed_fast": s.mean(),
                    "observed_fast_that_are_truly_fast": t[s].mean(),
                    "truly_fast_seen_as_fast": s[t].mean(),
                    "observed_fast_again_if_repeated": a[s].mean(),
                }
            )
    return pd.DataFrame(rows)


def halves(project, dev, minimum=8) -> pd.DataFrame:
    """Odd against even later exams of the same eye. No true slope is involved."""
    settings, line = dev.settings, dev.settings["outcome"]["fast_db_per_year"]
    exams = risk_inputs.frozen_tables(project, settings)["risk_outcomes"]
    exams = exams.sort_values(["eye_id", "t"]).rename(columns={"mtd_db": "y"})
    exams["position"] = exams.groupby("eye_id").cumcount() + 1
    exams = exams[exams.groupby("eye_id").eye_id.transform("size") >= minimum]
    odd, even = (lines(exams[exams.position % 2 == k]).set_index("eye_id") for k in (1, 0))
    d = odd[["patient_id", "slope"]].join(even.slope.rename("again"), how="inner").reset_index()
    if d.patient_id.nunique() < settings["subgroups"]["minimum_patients"]:
        return pd.DataFrame(
            [{"measure": "too few patients", "patients": d.patient_id.nunique(), "eyes": len(d)}]
        )
    boot = dev.resampler(d)
    quarter = (d.slope <= d.slope.quantile(0.25)).to_numpy(float)
    x, y, a, b = d.slope, d.again, d.slope < line, d.again < line
    m = boot.means(
        np.column_stack([x, y, x * y, x * x, y * y, quarter, quarter * x, quarter * y, a, b, a & b])
    ).T
    with np.errstate(divide="ignore", invalid="ignore"):
        draws = {
            "correlation of the two slopes": (m[2] - m[0] * m[1])
            / np.sqrt((m[3] - m[0] ** 2) * (m[4] - m[1] ** 2)),
            "mean slope, odd exams, all eyes": m[0],
            "mean slope, even exams, all eyes": m[1],
            "mean slope, odd exams, fastest quarter by odd exams": m[6] / m[5],
            "mean slope, even exams, the same eyes": m[7] / m[5],
            "share fast by odd exams": m[8],
            "share fast by even exams": m[9],
            "fast by odd exams that are fast by even exams": m[10] / m[8],
        }
    return as_rows(draws, patients=boot.patients, eyes=len(d))


# ---- Inputs for later phases ------------------------------------------------------------------------


def selection(dev) -> pd.DataFrame:
    """Patients (one study eye) and eyes with the fastest predicted decline, by training cut-offs."""
    parts, main = [], dev.settings["selection"]["study_eye"]
    plans = [("H3", "patients", main), ("H3", "patients", "worse_baseline_mtd"), ("H3", "eyes", "all eyes"),
             ("severity_only", "patients", main)]  # fmt: skip
    for m, unit, rule in plans:
        p = dev.model(m)

        def pick(d, unit=unit, rule=rule):
            return risk_inputs.study_eye(d, rule) if unit == "patients" else d

        chosen = pick(p).sort_values("eye_id").reset_index(drop=True)
        boot = dev.resampler(chosen)
        for f in [1.0, *dev.settings["selection"]["fractions"]]:
            cuts = {}
            for fold in chosen.fold.unique():
                t = pick(dev.training(m, fold))
                cuts[fold] = -riskiest(-t["mean"], patient_weights(t.patient_id), f)
            taken = (
                np.ones(len(chosen), bool) if f == 1 else (chosen["mean"] <= chosen.fold.map(cuts)).to_numpy()
            )
            s = taken.astype(float)
            y, x, fast = chosen.y, chosen["mean"], chosen.fast.astype(float)
            c = np.column_stack([s, s * x, s * y, s * y * y, s * fast, fast, y, s * x * x])
            k = boot.means(c).T
            with np.errstate(divide="ignore", invalid="ignore"):
                draws = {
                    "share_selected": k[0],
                    "mean_predicted_slope": k[1] / k[0],
                    "sd_predicted_slope": np.sqrt(np.maximum(k[7] / k[0] - (k[1] / k[0]) ** 2, 0)),
                    "mean_observed_slope": k[2] / k[0],
                    "sd_observed_slope": np.sqrt(np.maximum(k[3] / k[0] - (k[2] / k[0]) ** 2, 0)),
                    "difference_from_all": k[2] / k[0] - k[6],
                    "observed_minus_predicted": (k[2] - k[1]) / k[0],
                    "share_fast_in_selected": k[4] / k[0],
                    "share_of_fast_captured": k[4] / k[5],
                }
            parts.append(
                as_rows(
                    draws,
                    model=m,
                    unit=unit,
                    study_eye=rule,
                    fraction=f,
                    selected_patients=chosen.patient_id[taken].nunique(),
                    selected_eyes=int(taken.sum()),
                )
            )
    return pd.concat(parts, ignore_index=True)


def enrichment_export(dev, chosen, settings) -> dict:
    p, w = dev.model("H3"), patient_weights(dev.table.patient_id)

    def pair(draws):
        s = summary(draws)
        return {k: s[k] for k in ("estimate", "low", "high")}

    draws = continuous(p.y, p["mean"], p.base, dev.boot)
    m = dev.boot.means(np.column_stack([p["mean"], p.y, p["mean"] * p.y, p["mean"] ** 2, p.y**2])).T
    correlation = (m[2] - m[0] * m[1]) / np.sqrt((m[3] - m[0] ** 2) * (m[4] - m[1] ** 2))
    measures = {}
    for (model, unit, rule, f), part in chosen.groupby(
        ["model", "unit", "study_eye", "fraction"], sort=False
    ):
        values = part.set_index("measure")[["estimate", "low", "high"]].round(5).to_dict("index")
        measures.setdefault(f"{model}, {unit}, {rule}", {})[f"{f:g}"] = values
    return {
        "label": LABEL,
        "source": f"H3 regression, specification {settings['specification']}, 10-fold patient-grouped, repeat 1",
        "patients": int(p.patient_id.nunique()),
        "eyes": len(p),
        "accuracy": {
            "out_of_sample_r2": pair(draws["r2"]),
            "correlation_of_predicted_and_observed_slope": pair(correlation),
            "calibration_slope": pair(draws["calibration_slope"]),
            "auroc_fast": pair(classification(p.fast, p.risk, p.base_risk, dev.boot)["auroc"]),
        },
        "distributions": {
            "predicted_slope_percentiles": _percentiles(p["mean"], w),
            "observed_slope_percentiles": _percentiles(p.y, w),
        },
        "selection": measures,
        "study_eye_rules": {
            "faster_predicted": "eligible eye with the faster predicted slope; ties take the right eye",
            "worse_baseline_mtd": "eligible eye with the lower baseline MTD; ties take the right eye",
        },
        "use": [
            "Use the whole range, including no useful prediction. Do not divide by reliability.",
            "Observed slopes include measurement error; the spread of true slopes is smaller.",
            "Only patients who returned for four later exams over two years are represented.",
            "Fractions were fixed before any outcome was seen.",
        ],
    }


def _percentiles(x, w) -> dict:
    order = np.argsort(x.to_numpy())
    reached = np.cumsum(w[order]) / w.sum()
    return {
        f"p{q:02d}": round(float(x.to_numpy()[order][np.searchsorted(reached, q / 100)]), 4)
        for q in (5, 10, 25, 50, 75, 90, 95)
    }


def power(dev) -> pd.DataFrame:
    """Chance that the plan's test supports H3 in 205 protected patients."""
    p, rule, rows = dev.model("H3"), dev.settings["h3_power"], []
    gains = ((p.base - p.y) ** 2 - (p["mean"] - p.y) ** 2).groupby(p.patient_id).mean().to_numpy()
    base = ((p.base - p.y) ** 2).groupby(p.patient_id).mean().mean()
    n, rng = rule["protected_patients"], np.random.default_rng(rule["seed"])
    planned = dev.settings["practical_r2"] * base
    draws = gains[rng.integers(0, len(gains), (rule["trials"], n))] - gains.mean()
    for label, gain in (
        ("true R2 equal to 0.05", planned),
        ("gain as estimated in development", gains.mean()),
    ):
        shifted = draws + gain
        t = shifted.mean(axis=1) / (shifted.std(axis=1, ddof=1) / np.sqrt(n))
        for step, alpha in rule["alphas"].items():
            rows.append(
                {
                    "assumption": label,
                    "gain": gain,
                    "r2": gain / base,
                    "sd_of_patient_gains": gains.std(ddof=1),
                    "threshold": step,
                    "power_normal": float(t_power(gain, gains.std(ddof=1), n, alpha)),
                    "power_resampled": (t > stats.t.ppf(1 - alpha / 2, n - 1)).mean(),
                }
            )
    return pd.DataFrame(rows)
