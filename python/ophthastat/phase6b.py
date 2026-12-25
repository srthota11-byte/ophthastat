"""Phase 6B: enrichment and advanced trial simulation. Every treatment effect is hypothetical."""

import hashlib
import json
import os
import platform
import time
from importlib.metadata import version

import numpy as np
import pandas as pd

from . import enrichment_data as data
from . import enrichment_endpoints as endpoints
from . import enrichment_planning as planning
from . import enrichment_theory as theory
from . import enrichment_validation as validation
from . import phase6b_figures
from . import trial_analysis as analysis
from . import trial_data as base
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .phase2 import save_json
from .phase6a import Runner, _summary, add_rate, peak_memory_mb, round_up, solve_size
from .pipeline import write_csv

STAGES = (
    "validation",
    "type_i",
    "reuse",
    "estimation",
    "power",
    "multiplicity",
    "planning",
    "rechecks",
    "two_fields",
    "figures",
)


def results(project: Project):
    return project.results / "phase6b"


def scratch(project: Project):
    """Replicate-level synthetic output. Never committed."""
    path = project.artifacts / "phase6b"
    path.mkdir(parents=True, exist_ok=True)
    return path


# One block of trials ----------------------------------------------------------------------------


def analyse(trial: data.Trials, adjusted=False) -> dict:
    slope, usable = analysis.patient_slopes(analysis.sums(trial.t, trial.y, trial.seen))
    fits = {
        "two_stage": analysis.welch(slope, usable),
        "mixed": analysis.mixed_model(trial.t, trial.y, trial.seen),
    }
    if adjusted:
        fits["leaving_adjusted"] = theory.leaving_adjusted(slope, usable, trial.left)
    return fits


def _facts(trial: data.Trials) -> dict:
    n, gone = trial.per_arm, ~trial.seen[..., -1]
    return {
        "screened": int(trial.screened.sum()),
        "screened_squares": float((trial.screened.astype(float) ** 2).sum()),
        "completed_exams": int(trial.seen.sum()),
        "left_control": int(gone[:, :n].sum()),
        "left_treated": int(gone[:, n:].sum()),
        "control_rate": float(trial.slope[:, :n].mean(1).sum()),
        "control_level": float(trial.level[:, :n].mean(1).sum()),
    }


def run_block(settings, purpose, name, spec, null, per_arm, first, count, truth, adjusted) -> dict:
    seed = settings["run"]["seed"]
    streams = [base.stream(seed, purpose, name, per_arm, r) for r in range(first, first + count)]
    trial = data.simulate(spec, per_arm, streams)
    fits, facts = analyse(trial, adjusted), _facts(trial)
    key = {"purpose": purpose, "design": name, "null": null, "per_arm": per_arm}
    rows = [key | {"method": m, "replicates": count} | facts | _summary(f, truth) for m, f in fits.items()]
    lost = [
        key | {"method": m, "replicate": first + int(i)}
        for m, f in fits.items()
        for i in np.flatnonzero(f.failed)
    ]
    return {"rows": rows, "failures": lost}


def reuse_block(settings, case, spec, null, truth, first, count) -> list[dict]:
    """The correct design beside deliberately wrong uses of the same screening exams."""
    seed, n = settings["run"]["seed"], settings["reuse"]["per_arm"]
    name = f"reuse {spec['name']}" + (" null" if null else "")
    trial = data.simulate(
        spec, n, [base.stream(seed, "validation", name, n, r) for r in range(first, first + count)]
    )
    seen, t = trial.seen, trial.t
    again = trial.y.copy()
    again[..., 0] = trial.screening[..., -1]
    series = {"separate_baseline": (t, trial.y, seen), "screening_exam_as_baseline": (t, again, seen)}
    if spec["screen"]["score"] == "runin":
        times = np.r_[spec["screen"]["times"], t]
        series["run_in_exams_in_the_slope"] = (
            times, np.concatenate([trial.screening, trial.y], -1),
            np.concatenate([np.ones(trial.screening.shape, bool), seen], -1),
        )  # fmt: skip
    rows = []
    controls, own = slice(0, n), {}
    for method, (when, y, there) in series.items():
        slope, usable = analysis.patient_slopes(analysis.sums(when, y, there))
        fit = analysis.welch(slope, usable)
        own[method] = slope, usable
        rate = (slope * usable)[:, controls].sum(1) / usable[:, controls].sum(1)
        rows.append({"analysis": method, **_summary(fit, truth), "control_rate_sum": rate.sum(),
                     "control_rate_squares": (rate**2).sum()})  # fmt: skip
    # Without a control group: treated patients' change from a screening value to later values.
    slope, usable = own["separate_baseline"]
    if spec["screen"]["score"] == "runin":
        before = np.asarray(spec["screen"]["times"])
        away = before - before.mean()
        early = trial.screening @ away / (away @ away)
        change = np.where(usable, slope - early, 0.0)
        label = "single_arm_run_in_against_trial_rate"
    else:
        change, usable = trial.y[..., 0] - trial.screening[..., -1], np.ones_like(usable)
        label = "single_arm_screening_to_baseline_change"
    x, w = change[:, n:], usable[:, n:]
    k = w.sum(1)
    mean = x.sum(1) / k
    sd = np.sqrt((w * (x - mean[:, None]) ** 2).sum(1) / (k - 1))
    fit = analysis.t_test(mean, sd / np.sqrt(k), k - 1, np.zeros(count, bool))
    rows.append(
        {"analysis": label, **_summary(fit, None), "control_rate_sum": np.nan, "control_rate_squares": np.nan}
    )
    return [{"case": case, "null": null, "replicates": count} | r for r in rows]


class Trials6b(Runner):
    """Phase 6A's runner with Phase 6B's designs. Cut-offs are found once, before the workers start."""

    def __init__(self, settings, workers, scale=1.0):
        if scale < 1:
            settings["run"]["people"] = max(50000, round(settings["run"]["people"] * scale))
        self.designs = {d["design"]: d for d in data.designs(settings)}
        super().__init__(settings, workers, scale)
        self._specs = {}

    def spec(self, name, null=False):
        if (name, null) not in self._specs:
            self._specs[name, null] = data.prepared(data.resolve(self.settings, self.designs[name], null))
        return self._specs[name, null]

    def adjusted(self, name):
        return "dropout" in self.designs[name]["groups"]

    def trials(self, requests) -> tuple[pd.DataFrame, pd.DataFrame]:
        """``requests``: (purpose, design, null, per_arm, replicates)."""
        jobs = []
        for purpose, name, null, per_arm, replicates in requests:
            spec = self.spec(name, null)
            truth = 0.0 if null else data.estimands(spec)["enrolled"]
            for first, count in self.split(self.count(replicates), per_arm):
                jobs.append(
                    (
                        run_block,
                        (purpose, name, spec, null, per_arm, first, count, truth, self.adjusted(name)),
                    )
                )
        done = self.map(jobs)
        rows = pd.DataFrame([r for d in done for r in d["rows"]])
        keys = ["purpose", "design", "null", "per_arm", "method"]
        added = [c for c in rows if c not in keys]
        table = rows.groupby(keys, sort=False)[added].agg(lambda x: x.sum(skipna=False)).reset_index()
        return table, pd.DataFrame([f for d in done for f in d["failures"]])


def labelled(settings, runner, table) -> pd.DataFrame:
    rows = []
    for d in runner.designs.values():
        strategy = settings["strategies"][d["strategy"]]["name"]
        if d["signal"]:
            strategy += f", {d['signal'].replace('_', ' ')} score"
        rows.append({"design": d["design"], "strategy": strategy, "fraction": d["fraction"],
                     "population": d["population"], "effect": d["effect"], "missing": d["missing"],
                     "schedule": d["schedule"], "course": d["course"], "status": d["status"],
                     "groups": " ".join(d["groups"])})  # fmt: skip
    out = pd.DataFrame(rows).merge(table, on="design", how="right")
    out["label"] = settings["label"]
    return out


# Validation -------------------------------------------------------------------------------------


def run_validation(project, settings, runner):
    out = results(project)
    write_csv(validation.signal_accuracy(settings, max(100000, round(2000000 * min(1, runner.scale)))),
              out / "signal_accuracy.csv")  # fmt: skip
    count = max(20, runner.count(300))
    checks = [validation.selection_formulas(settings), validation.negative_controls(settings),
              validation.separation(settings, count), validation.effects(settings, count)]  # fmt: skip
    total, jobs = runner.count(10000), []
    for case, (_, per_arm) in enumerate(validation.CLOSED):
        spec = data.prepared(validation.closed_spec(settings, case)[0])
        jobs += [(validation.closed_block, (case, spec, *part)) for part in runner.split(total, per_arm)]
    rejected = {}
    for (_, arguments), k in zip(jobs, runner.map(jobs), strict=True):
        rejected[arguments[0]] = rejected.get(arguments[0], 0) + k
    checks.append(validation.closed_table(settings, rejected, total))
    d = pd.concat(checks, ignore_index=True)
    d["label"] = settings["label"]
    write_csv(d, out / "validation.csv")


# Type I error -----------------------------------------------------------------------------------


def null_name(design: dict) -> str:
    """Designs that differ only in the effect share one null."""
    return data.design_name(design | {"effect": data.DEFAULTS["effect"]})


def run_type_i(project, settings, runner):
    run, (low, high) = settings["run"], settings["run"]["type_i_band"]
    wanted = {}
    for d in runner.designs.values():
        wanted.setdefault(null_name(d), d["design"])
        if d["design"] == null_name(d):
            wanted[null_name(d)] = d["design"]
    first, lost = runner.trials(
        [("type_i", s, True, run["per_arm"], run["type_i_replicates"]) for s in wanted.values()]
    )
    first = add_rate(first, "type_i_error")
    first["inside"] = first.type_i_error.between(low, high)
    again = first[~first.inside].design.drop_duplicates()
    columns = ["design", "method", "replicates", "recheck_error", "mcse", "low", "high"]
    second, lost2 = pd.DataFrame(columns=columns), pd.DataFrame()
    if len(again):
        second, lost2 = runner.trials(
            [("recheck", s, True, run["per_arm"], run["type_i_recheck_replicates"]) for s in again]
        )
        second = add_rate(second, "recheck_error")[columns]
    second = second.rename(
        columns={
            "replicates": "recheck_replicates",
            "mcse": "recheck_mcse",
            "low": "recheck_low",
            "high": "recheck_high",
        }
    )
    d = first.merge(second, on=["design", "method"], how="left")
    ok = d.recheck_error.astype(float).between(low, high)
    d["verdict"] = np.select(
        [d.inside & (d.recheck_error.isna() | ok), d.inside, ok],
        ["passes", "passes first, outside on recheck", "outside once, not confirmed"],
        "FLAGGED: outside the band twice",
    )
    keep = [
        "design",
        "per_arm",
        "method",
        "replicates",
        "type_i_error",
        "mcse",
        "low",
        "high",
        "recheck_replicates",
        "recheck_error",
        "recheck_mcse",
        "recheck_low",
        "recheck_high",
        "verdict",
        "failed",
        "singular",
    ]
    write_csv(labelled(settings, runner, d[keep]), results(project) / "type_i_error.csv")
    pd.concat([lost, lost2]).to_csv(scratch(project) / "failed_type_i.csv", index=False)


def flagged(project, runner) -> set:
    d = pd.read_csv(results(project) / "type_i_error.csv")
    d = d[d.verdict.str.startswith(("FLAGGED", "passes first"))]
    bad = {(null_name(runner.designs[s]), m) for s, m in zip(d.design, d.method, strict=True)}
    return {
        (name, m) for name, design in runner.designs.items() for null, m in bad if null_name(design) == null
    }


# Screening values used again ----------------------------------------------------------------------


def run_reuse(project, settings, runner):
    r, jobs, about = settings["reuse"], [], {}
    for case, change in enumerate(r["cases"]):
        for null in (True, False):
            spec = data.resolve(settings, data.DEFAULTS | change, null)
            truth = data.estimands(spec)
            about[case, null] = {
                "design": spec["name"],
                "truth": truth["enrolled"],
                "true_control_rate": truth["enrolled_rate"],
            }
            spec = data.prepared(spec)
            jobs += [(reuse_block, (case, spec, null, truth["enrolled"], *part))
                     for part in runner.split(runner.count(r["replicates"]), r["per_arm"])]  # fmt: skip
    d = pd.DataFrame([row for rows in runner.map(jobs) for row in rows])
    d = d.groupby(["case", "null", "analysis"], sort=False).agg(lambda x: x.sum(skipna=False)).reset_index()
    d = add_rate(d, "rejected_share")
    info = pd.DataFrame([about[k] for k in zip(d.case, d.null, strict=True)])
    d = pd.concat([info, d], axis=1)
    d["estimate"] = d.estimate_sum / d.replicates
    d["estimate_mcse"] = np.sqrt((d.estimate_squares / d.replicates - d.estimate**2) / d.replicates)
    single = d.analysis.str.startswith("single_arm")
    d["bias"] = (d.estimate - d.truth).where(~single)
    d["control_rate"] = d.control_rate_sum / d.replicates
    d["control_rate_mcse"] = np.sqrt(
        (d.control_rate_squares / d.replicates - d.control_rate**2) / d.replicates
    )
    d["control_rate_bias"] = d.control_rate - d.true_control_rate
    d["control_rate_bias_percent"] = 100 * d.control_rate_bias / d.true_control_rate.abs()
    d["per_arm"], d["label"] = r["per_arm"], settings["label"]
    d["effect"] = np.where(d.null, "none", "30% slowing")
    keep = ["design", "effect", "analysis", "per_arm", "replicates", "true_control_rate", "control_rate",
            "control_rate_mcse", "control_rate_bias", "control_rate_bias_percent", "truth", "estimate",
            "estimate_mcse", "bias", "rejected_share", "low", "high", "failed", "label"]  # fmt: skip
    write_csv(d[keep], results(project) / "baseline_reuse.csv")


# Bias, coverage and power at a fixed size -----------------------------------------------------------


def run_estimation(project, settings, runner):
    run = settings["run"]
    d, lost = runner.trials(
        [("estimation", s, False, run["per_arm"], run["estimation_replicates"]) for s in runner.designs]
    )
    d = add_rate(d, "power")
    good = d.replicates - d.failed
    truth = pd.DataFrame([data.estimands(runner.spec(s)) for s in d.design])
    d["true_effect_enrolled"], d["true_effect_screened"] = truth.enrolled, truth.screened
    for name in ("enrolled_rate", "screened_rate", "enrolled_slope_sd", "enrolled_level", "enrolled_noise"):
        d[name] = truth[name]
    d["estimate"] = d.estimate_sum / good
    d["empirical_se"] = np.sqrt((d.estimate_squares - good * d.estimate**2) / (good - 1))
    d["average_reported_se"] = np.sqrt(d.variance_sum / good)
    d["bias"] = d.estimate - d.true_effect_enrolled
    d["bias_mcse"] = d.empirical_se / np.sqrt(good)
    d["bias_percent"] = 100 * d.bias / d.true_effect_enrolled
    d["bias_percent_mcse"] = 100 * d.bias_mcse / d.true_effect_enrolled
    d["coverage"] = d.covered / d.replicates
    d["coverage_mcse"] = np.sqrt(d.coverage * (1 - d.coverage) / d.replicates)
    patients, exams = d.replicates * d.per_arm, d.design.map(lambda s: len(runner.spec(s)["times"]))
    d["left_control"], d["left_treated"] = d.left_control / patients, d.left_treated / patients
    d["completed_share"] = d.completed_exams / (2 * patients * exams)
    d["screened_mean"] = d.screened / d.replicates
    d["screened_sd"] = np.sqrt(np.maximum(d.screened_squares / d.replicates - d.screened_mean**2, 0))
    d["effective_per_arm"] = _effective(runner, d)
    keep = [
        "design",
        "per_arm",
        "method",
        "replicates",
        "true_effect_enrolled",
        "true_effect_screened",
        "enrolled_rate",
        "screened_rate",
        "enrolled_slope_sd",
        "enrolled_level",
        "enrolled_noise",
        "estimate",
        "bias",
        "bias_mcse",
        "bias_percent",
        "bias_percent_mcse",
        "empirical_se",
        "average_reported_se",
        "coverage",
        "coverage_mcse",
        "power",
        "mcse",
        "low",
        "high",
        "wrong_direction",
        "failed",
        "singular",
        "left_control",
        "left_treated",
        "completed_share",
        "completed_exams",
        "effective_per_arm",
        "screened_mean",
        "screened_sd",
    ]
    d["completed_exams"] = d.completed_exams / d.replicates
    write_csv(labelled(settings, runner, d[keep]), results(project) / "estimation.csv")
    lost.to_csv(scratch(project) / "failed_estimation.csv", index=False)
    old = pd.read_csv(project.production_results / "phase6a" / "estimation.csv")
    write_csv(
        validation.against_phase6a(settings, d, old).assign(label=settings["label"]),
        results(project) / "agreement_with_phase6a.csv",
    )


def _effective(runner, d) -> list:
    """Patients per arm that would give the same precision with nobody leaving (dropout designs only)."""
    se = d.set_index(["design", "method"]).empirical_se
    out = []
    for name, method in zip(d.design, d.method, strict=True):
        full = data.design_name(runner.designs[name] | {"missing": "none"})
        known = (full, method) in se.index
        out.append(
            runner.settings["run"]["per_arm"] * (se[full, method] / se[name, method]) ** 2
            if known
            else np.nan
        )
    return out


# Sample size and burden ---------------------------------------------------------------------------


def run_power(project, settings, runner):
    out, search, run = results(project), settings["sample_size"], settings["run"]
    bad = flagged(project, runner)
    completed = pd.read_csv(out / "estimation.csv").groupby("design").completed_share.first()
    sized = [s for s, d in runner.designs.items() if d["size"]]
    plan = {s: theory.planning_size(runner.spec(s), 0.8) for s in sized}
    grid, lost = runner.trials([("power", s, False, max(10, round_up(n * m)), run["power_replicates"])
                                for s, n in plan.items() for m in search["grid"]])  # fmt: skip
    grid = add_rate(grid, "power")
    grid["type_i_flag"] = [pair in bad for pair in zip(grid.design, grid.method, strict=True)]
    rng = np.random.default_rng(np.random.SeedSequence(run["seed"], spawn_key=(9,)))
    rows, checks = [], []
    for (name, method), part in grid.groupby(["design", "method"], sort=False):
        part, d = part.drop_duplicates("per_arm"), runner.designs[name]
        found = solve_size(part.per_arm, part.rejected, part.replicates.iloc[0], search["targets"],
                           search["bootstrap"], rng)  # fmt: skip
        for target in search["targets"]:
            size = found[target] if found else None
            row = {
                "design": name,
                "method": method,
                "target_power": target,
                "type_i_flag": (name, method) in bad,
                "in_simulated_range": size is not None,
                "simulated_per_arm": f"{part.per_arm.min()} to {part.per_arm.max()}",
                "simulated_power": f"{part.power.min():.3f} to {part.power.max():.3f}",
            }
            if size:
                per_arm = round_up(size[0])
                strategy = settings["strategies"][d["strategy"]]
                spec = runner.spec(name)
                row |= {
                    "per_arm_low": round_up(size[1]),
                    "per_arm_high": round_up(min(size[2], 1e9)),
                    "misfit_p": found["misfit_p"],
                }
                row |= theory.burden(per_arm, d["fraction"], len(strategy["screening"]), len(spec["times"]),
                                     completed[name])  # fmt: skip
                row |= {
                    "screening_months": round(-12 * min(strategy["screening"])),
                    "trial_months": round(12 * max(spec["times"])),
                }
                if target == 0.8 and method == "mixed":
                    checks.append(("verify", name, False, per_arm, search["verify_replicates"]))
            rows.append(row)
    if not checks:
        raise RuntimeError("no sample size was bracketed; use more replicates")
    checked, lost2 = runner.trials(checks)
    checked = add_rate(checked[checked.method == "mixed"], "power")
    checked["target_power"] = 0.8
    checked["within_3_mcse"] = (checked.power - 0.8).abs() <= 3 * np.sqrt(0.8 * 0.2 / checked.replicates)
    shown = [
        "design",
        "per_arm",
        "method",
        "replicates",
        "power",
        "mcse",
        "low",
        "high",
        "failed",
        "singular",
    ]
    write_csv(labelled(settings, runner, grid[[*shown, "type_i_flag"]]), out / "power.csv")
    sizes = pd.DataFrame(rows)
    whole = [
        c
        for c in sizes
        if c.startswith(("per_arm", "patients", "eyes", "pre_", "trial_", "total", "screening_"))
    ]
    sizes = sizes.astype(dict.fromkeys(whole, "Int64"))
    write_csv(labelled(settings, runner, sizes), out / "sample_size.csv")
    write_csv(
        labelled(settings, runner, checked[[*shown, "target_power", "within_3_mcse"]]),
        out / "sample_size_checks.csv",
    )
    write_csv(planning.compare(labelled(settings, runner, sizes)), out / "efficiency.csv")
    write_csv(
        planning.schedules(labelled(settings, runner, sizes)).assign(label=settings["label"]),
        out / "schedules.csv",
    )
    pd.concat([lost, lost2]).to_csv(scratch(project) / "failed_power.csv", index=False)


# Two endpoints ------------------------------------------------------------------------------------


def run_multiplicity(project, settings, runner):
    m = settings["multiplicity"]
    write_csv(
        endpoints.exact_table(settings).assign(label=settings["label"]),
        results(project) / "endpoint_exact.csv",
    )

    def run(purpose, cases, replicates):
        jobs = [
            (endpoints.block, (purpose, c, *part))
            for c in cases
            for part in runner.split(runner.count(replicates), c[3])
        ]
        return endpoints.add_up([row for rows in runner.map(jobs) for row in rows])

    d = run("type_i", endpoints.cases(settings), m["replicates"])
    d["false_claim_rate"] = d.false / d.replicates
    high = settings["run"]["type_i_band"][1]
    right = ~d.procedure.isin(endpoints.WRONG)
    again = d[right & (d.false_claim_rate > high)][endpoints.KEYS[:4]].drop_duplicates()
    d["recheck_replicates"], d["recheck_rate"] = pd.NA, np.nan
    if len(again):
        e = run("recheck", list(again.itertuples(index=False, name=None)), m["recheck_replicates"]).set_index(
            endpoints.KEYS
        )
        index = pd.MultiIndex.from_frame(d[endpoints.KEYS])
        d["recheck_replicates"] = e.replicates.reindex(index).to_numpy()
        d["recheck_rate"] = (e.false / e.replicates).reindex(index).to_numpy()
    over, twice = d.false_claim_rate > high, d.recheck_rate > high
    d["verdict"] = np.select([~right, over & twice, over], ["wrong on purpose", "FLAGGED: above 5.5% twice",
                             "above once, not confirmed"], "at most 5.5%")  # fmt: skip
    d["mcse"] = np.sqrt(d.false_claim_rate * (1 - d.false_claim_rate) / d.replicates)
    for c in ("claims_md", "claims_rnfl", "succeeds"):
        d[c] = d[c] / d.replicates
    d["procedure_name"] = d.procedure.map(endpoints.PROCEDURES)
    d["label"] = settings["label"]
    write_csv(d.drop(columns="false"), results(project) / "endpoint_multiplicity.csv")


def run_planning(project, settings, runner):
    out = results(project)
    draws = planning.uncertainty(runner, runner.count(settings["uncertainty"]["draws"]))
    write_csv(draws, out / "uncertainty.csv")
    sizes = pd.read_csv(out / "sample_size.csv")
    write_csv(planning.sources(sizes, draws).assign(label=settings["label"]), out / "uncertainty_sources.csv")
    write_csv(planning.burden_map(settings), out / "burden_map.csv")
    write_csv(planning.fixed_formula_sizes(settings, runner), out / "uwhvf_sizes.csv")
    write_csv(planning.scenario_table(settings, runner), out / "scenarios.csv")


def run_rechecks(project, settings, runner):
    """Post hoc. Written after the first validation result was seen; the first result stands."""
    d = validation.missed_again(settings, runner)
    first = pd.read_csv(results(project) / "validation.csv").set_index(["design", "quantity"]).found
    d["first_result"] = [first[k] for k in zip(d.design, d.quantity, strict=True)]
    write_csv(d.assign(label=settings["label"]), results(project) / "rechecks.csv")
    d = flagged_direction(project, settings, runner)
    write_csv(d.assign(label=settings["label"]), results(project) / "flagged_direction.csv")
    d = sizes_again(project, settings, runner)
    write_csv(d.assign(label=settings["label"]), results(project) / "size_rechecks.csv")


def run_two_fields(project, settings, runner):
    """Post hoc correction of the screening count of the Phase 5 score. See the specification, 1.2."""
    out, label = results(project), settings["label"]
    d = planning.two_fields(pd.read_csv(out / "efficiency.csv"))
    write_csv(d.assign(label=label), out / "two_field_screening.csv")
    d = planning.two_fields_map(pd.read_csv(out / "burden_map.csv"))
    write_csv(d.assign(label=label), out / "two_field_map.csv")
    d = planning.two_fields_uncertainty(runner, runner.count(settings["uncertainty"]["draws"]))
    write_csv(d.assign(label=label), out / "two_field_uncertainty.csv")


def sizes_again(project, settings, runner) -> pd.DataFrame:
    """Every sample size whose independent check missed 80% power, once more with 10,000 new trials."""
    first = pd.read_csv(results(project) / "sample_size_checks.csv")
    first = first[~first.within_3_mcse]
    if first.empty:
        return pd.DataFrame(columns=["design", "per_arm", "replicates", "power", "mcse", "first_power"])
    asked = [("recheck", d.design, False, d.per_arm, 10000) for d in first.itertuples()]
    found, _ = runner.trials(asked)
    found = add_rate(found[found.method == "mixed"], "power")
    found = found.merge(first[["design", "per_arm", "power"]].rename(columns={"power": "first_power"}))
    return found[["design", "per_arm", "replicates", "power", "mcse", "low", "high", "failed", "first_power"]]


def flagged_block(settings, spec, per_arm, first, count) -> list[dict]:
    seed = settings["run"]["seed"]
    label = f"direction {spec['name']}"
    trial = data.simulate(spec, per_arm, [base.stream(seed, "recheck", label, per_arm, r)
                                          for r in range(first, first + count)])  # fmt: skip
    return [{"design": spec["name"], "method": m} | _summary(f, 0.0) for m, f in analyse(trial, True).items()]


def flagged_direction(project, settings, runner) -> pd.DataFrame:
    """Which way the flagged method errs when the drug does nothing."""
    names = sorted({name for name, _ in flagged(project, runner)})
    per_arm, total, jobs = settings["run"]["per_arm"], runner.count(10000), []
    for name in names:
        jobs += [
            (flagged_block, (runner.spec(name, True), per_arm, *b)) for b in runner.split(total, per_arm)
        ]
    d = pd.DataFrame([r for rows in runner.map(jobs) for r in rows])
    d = (
        d.groupby(["design", "method"], sort=False)
        .sum()
        .reset_index()
        .assign(replicates=total, per_arm=per_arm)
    )
    d["false_effect"] = d.estimate_sum / total
    d["false_effect_mcse"] = np.sqrt((d.estimate_squares / total - d.false_effect**2) / total)
    truth = {name: data.estimands(runner.spec(name))["enrolled"] for name in names}
    d["percent_of_a_30_percent_effect"] = 100 * d.false_effect / d.design.map(truth)
    d["claims_benefit"] = (d.rejected - d.wrong_direction) / total
    d["claims_harm"] = d.wrong_direction / total
    keep = ["design", "method", "per_arm", "replicates", "false_effect", "false_effect_mcse",
            "percent_of_a_30_percent_effect", "claims_benefit", "claims_harm"]  # fmt: skip
    return d[keep]


def run_figures(project, settings, runner):
    phase6b_figures.draw(project, settings)


# Record -----------------------------------------------------------------------------------------


def manifest(project, settings, workers, scale, seconds) -> None:
    text = (project.root / "config" / "enrichment_scenarios.yaml").read_text(encoding="utf-8")
    fits = {}
    for table in ("type_i_error", "estimation", "power"):
        path = results(project) / f"{table}.csv"
        if path.is_file():
            d = pd.read_csv(path)
            fits[table] = {k: int(d[k].sum()) for k in ("replicates", "failed", "singular")}
    part = {
        "git_commit": _git(project, "rev-parse", "HEAD"), "uncommitted_code": uncommitted_code(project),
        "scenario_settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "seconds": {k: round(v) for k, v in seconds.items()},
        "software": {"Python": platform.python_version(), "system": platform.system()}
        | {p: version(p) for p in ("numpy", "pandas", "scipy", "matplotlib")},
    }  # fmt: skip
    record = {"status": "complete" if scale == 1 else f"trial run at {scale:g} of the replicates",
              "label": settings["label"], "scenario_version": settings["version"],
              "sap_version": project.study["sap_version"], "seed": settings["run"]["seed"]} | part | {
        "patient_level_data_read": "none", "fits": fits, "workers": workers, "processors": os.cpu_count(),
        "peak_memory_mb_per_process": peak_memory_mb()}  # fmt: skip
    path = results(project) / "manifest.json"
    if set(seconds) != set(STAGES) and path.is_file():
        kept = json.loads(path.read_text(encoding="utf-8"))
        record = kept | {"fits": fits, "later_partial_runs": [*kept.get("later_partial_runs", []), part]}
    save_json(record, path)


def phase6b(project: Project, workers=None, scale=1.0, stages=STAGES, output=None) -> None:
    project = choose_output(project, scale != 1, output)
    settings = data.load_settings(project.root)
    workers = workers or os.cpu_count() or 1
    runner, seconds = Trials6b(settings, workers, scale), {}
    try:
        for stage in STAGES:
            if stage in stages:
                start = time.perf_counter()
                globals()[f"run_{stage}"](project, settings, runner)
                seconds[stage] = time.perf_counter() - start
                print(f"  {stage}: {seconds[stage]:.0f} s", flush=True)
    finally:
        runner.close()
    manifest(project, settings, workers, scale, seconds)
