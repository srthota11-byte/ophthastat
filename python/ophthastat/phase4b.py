"""Phase 4B: does adding RNFL scans to fields improve forecasts of the field? SYNTHETIC DATA ONLY.

Three models on LEI-SFD and on invented cohorts with a known answer. Not clinical evidence.
docs/PHASE_4B_SPECIFICATION.md fixes the rules. No real patient is read anywhere in this module.
"""

import hashlib
import multiprocessing
import os
import platform
import shlex
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version

import numpy as np
import pandas as pd

from . import joint_data as data
from . import joint_model as jm
from . import joint_studies as studies
from . import phase4b_figures
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .joint_studies import ALL, C0, A, B, C
from .phase2 import ModelRunError, r_environment, save_json
from .phase6a import peak_memory_mb
from .pipeline import write_csv
from .scoring import Bootstrap

STAGES = ("sources", "reference", "simulation", "lei", "figures")
LABEL = "SYNTHETIC, not clinical evidence"
COMPARISONS = {
    "C against B": (C, B),
    "C against A": (C, A),
    "B against A": (B, A),
    "C without shared noise against B": (C0, B),
}
MEASURES = ("absolute", "crps", "absolute_state")
KEYS = ["visit", "target"]


def results(project: Project):
    return project.results / "phase4b"


def scratch(project: Project):
    """Replicate-level and eye-level output. Never committed."""
    path = project.artifacts / "phase4b"
    path.mkdir(parents=True, exist_ok=True)
    return path


def save(project, rows, name) -> pd.DataFrame:
    d = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    write_csv(d.assign(label=LABEL), results(project) / f"{name}.csv")
    return d


# Jobs ------------------------------------------------------------


def _begin():
    # One thread per process: the matrices are small and the processes already use every core.
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"


def _work(job):
    function, *arguments = job
    start = time.perf_counter()
    done = function(*arguments)
    return done, time.perf_counter() - start


class Jobs:
    """Independent jobs on several processes. Results keep the order of the jobs."""

    def __init__(self, workers: int, scale: float):
        self.scale, self.pool = scale, None
        _begin()  # inherited by the new processes before they load numpy
        if workers > 1:
            self.pool = ProcessPoolExecutor(workers, multiprocessing.get_context("spawn"), initializer=_begin)

    def count(self, n: int, least: int = 2) -> int:
        return max(least, round(n * self.scale))

    def run(self, jobs) -> list:
        return list(self.pool.map(_work, jobs, chunksize=4)) if self.pool else [_work(j) for j in jobs]

    def close(self):
        if self.pool:
            self.pool.shutdown()


# Sources and reference ------------------------------------------------------------


def run_sources(project, settings, jobs):
    save(project, data.check_sources(project), "source_files")
    lei, rows = data.Lei(project, settings["lei"]["expected"]), []
    truth = lei.truth()
    two = pd.Series(lei.people).value_counts()

    def add(what, value, unit=""):
        rows.append({"quantity": what, "value": float(value), "unit": unit})

    add("People", len(two))
    add("People with two eyes", (two == 2).sum())
    add("Eyes", len(lei.eyes))
    add("Visits per eye", len(lei.t))
    add("Years between visits", lei.t[1] - lei.t[0], "years")
    add("Years from first to last visit", lei.t[-1], "years")
    scan = lei.scans.loc["true"].loc[lei.eyes].to_numpy()
    for name, v, unit in (
        ("True field level at the first visit", truth.field[:, 0], "dB"),
        ("True RNFL level at the first visit", scan[:, 0], "um"),
        ("True field rate", truth.field_rate, "dB/year"),
        ("True RNFL rate", truth.scan_rate, "um/year"),
    ):
        add(f"{name}, mean", v.mean(), unit)
        add(f"{name}, SD", v.std(ddof=1), unit)
        add(f"{name}, skewness", pd.Series(v).skew())
    for name, a, b in (
        ("rates", truth.field_rate, truth.scan_rate),
        ("levels at the first visit", truth.field[:, 0], scan[:, 0]),
    ):
        add(f"True correlation of field and RNFL {name}", np.corrcoef(a, b)[0, 1])
        add(f"True rank correlation of field and RNFL {name}", pd.Series(a).corr(pd.Series(b), "spearman"))
    save(project, rows, "dataset")
    rows = []
    for v in (*settings["lei"]["variants"], *settings["lei"]["stable"]):
        m, answer = lei.measured(v), lei.truth(v)
        base = scan if not v.startswith("stable") else np.repeat(scan[:, -1:], len(lei.t), axis=1)
        a, b = m.field - answer.field, m.scan - base
        within = a - a.mean(axis=1, keepdims=True)
        worse = answer.field < np.median(answer.field)
        rows.append(
            {
                "file": v,
                "field_error_mean_db": a.mean(),
                "field_error_sd_db": a.std(),
                "field_error_sd_within_eyes_db": np.sqrt((within**2).sum() / (a.size - len(a))),
                "field_error_sd_better_half_db": a[~worse].std(),
                "field_error_sd_worse_half_db": a[worse].std(),
                "scan_error_mean_um": b.mean(),
                "scan_error_sd_um": b.std(),
                "correlation_of_errors": np.corrcoef(a.ravel(), b.ravel())[0, 1],
                "field_error_correlation_next_visit": np.corrcoef(a[:, :-1].ravel(), a[:, 1:].ravel())[0, 1],
            }
        )
    save(project, rows, "dataset_noise")
    third = pd.qcut(truth.field_rate, 3, labels=["fastest third", "middle third", "slowest third"])
    m, rows = lei.measured("reliable"), []
    for g in third.categories:
        at = np.asarray(third == g)
        for name, known, seen in (
            ("field, dB", truth.field, m.field),
            ("RNFL, um", scan, m.scan),
        ):
            for j, t in enumerate(lei.t):
                change = seen[at, j] - seen[at, 0]
                rows.append(
                    {"group": g, "eyes": int(at.sum()), "modality": name, "years": t}
                    | {"true_change": (known[at, j] - known[at, 0]).mean(), "measured_change": change.mean()}
                    | {"low": np.quantile(change, 0.25), "high": np.quantile(change, 0.75)}
                )
    save(project, rows, "trajectories")


def run_reference(project, settings, jobs):
    """Models B and C fitted by nlme in R, a separate implementation, to one LEI-SFD file."""
    m = data.Lei(project, settings["lei"]["expected"]).measured("reliable")
    n, v = m.field.shape
    source, target = scratch(project) / "reference_input.csv", scratch(project) / "reference_output.csv"
    pd.DataFrame(
        {
            "person": np.repeat(m.patient, v),
            "eye": np.repeat(np.arange(n), v),
            "visit": np.tile(np.arange(v), n),
            "t": np.tile(m.field_t, n),
            "field": m.field.ravel(),
            "scan": m.scan.ravel(),
        }
    ).to_csv(source, index=False)
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    script = project.root / "r" / "phase4b.R"
    try:
        done = subprocess.run([*command, script, source, target], env=r_environment(project))
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError("the nlme reference failed")
    r = pd.read_csv(target)
    here = {k: jm.quantities(jm.fit(m, k == "C").parameters) for k in ("B", "C")}
    r["here"] = [here[a][b] for a, b in zip(r.model, r.quantity, strict=True)]
    r["difference"] = r.here - r.value
    save(project, r.rename(columns={"value": "nlme"}), "reference")


# Summaries ------------------------------------------------------------


def _all_landmarks(d: pd.DataFrame, keys) -> pd.DataFrame:
    """Add the plain average over the three landmarks, the main summary."""
    values = d.select_dtypes("number").columns.difference([*keys, "visit"])
    whole = d.groupby([*keys, "target"], sort=False, dropna=False)[list(values)].mean().reset_index()
    return pd.concat([d.astype({"visit": object}), whole.assign(visit=ALL)], ignore_index=True)


def summarise_forecasts(d: pd.DataFrame, keys) -> pd.DataFrame:
    g = d.groupby([*keys, "model", *KEYS], sort=False)
    mean, se = g.mean(numeric_only=True), g.sem(numeric_only=True)
    out = pd.DataFrame({"replicates": g.size()})
    names = {
        "absolute": "mae",
        "crps": "crps",
        "bias": "bias",
        "absolute_state": "mae_noise_free",
        "rate_bias": "rate_bias",
        "worst_rate_bias": "worst_rate_bias",
        "worst_found": "worst_found",
        "rate_cover95": "rate_coverage95",
    }
    for k, name in names.items():
        out[name], out[f"{name}_mcse"] = mean[k], se[k]
    for k, name in (("squared", "rmse"), ("rate_squared", "rate_rmse")):
        out[name] = np.sqrt(mean[k])
        out[f"{name}_mcse"] = se[k] / (2 * out[name])
    for k in mean.columns:
        if k.startswith(("cover", "width")):
            out[k.replace("cover", "coverage")] = mean[k]
    out["coverage95_mcse"] = se["cover95"]
    return out.reset_index()


def _wide(d, keys, measure):
    return d.pivot(index=[*keys, "replicate", *KEYS], columns="model", values=measure)


def summarise_gains(d: pd.DataFrame, keys) -> pd.DataFrame:
    """Loss of the second model minus loss of the first. Positive favours the first."""
    parts = []
    for measure in (*MEASURES, "rate_squared", "worst_found"):
        wide = _wide(d, keys, measure)
        for name, (first, second) in COMPARISONS.items():
            if first not in wide or second not in wide:
                continue
            x = wide[second] - wide[first]
            if measure == "worst_found":
                x = -x
            g = x.groupby(level=[*keys, *KEYS], sort=False)
            t = pd.DataFrame({"gain": g.mean(), "mcse": g.sem(), "replicates": g.size()})
            base = wide[second].groupby(level=[*keys, *KEYS], sort=False).mean()
            t["percent"] = 100 * t.gain / base
            t["low"], t["high"] = t.gain - 1.96 * t.mcse, t.gain + 1.96 * t.mcse
            t["share_better"] = (x > 0).groupby(level=[*keys, *KEYS], sort=False).mean()
            parts.append(t.reset_index().assign(comparison=name, measure=measure))
    out = pd.concat(parts, ignore_index=True)
    return out[[*keys, "comparison", "measure", *KEYS, "gain", "mcse", "low", "high", "percent",
                "share_better", "replicates"]]  # fmt: skip


def summarise_recovery(d: pd.DataFrame, settings) -> pd.DataFrame:
    rules, rows = settings["rules"], []
    for (name, model, k), x in d.groupby(["scenario", "model", "quantity"], sort=False):
        case = data.scenario(settings, name)
        known = studies.known_quantities(case)[k]
        if k == "field_noise_sd" and "severity" in case:
            known = np.nan  # there is no single value
        n = len(x)
        has = x.low.notna()
        error = x.estimate - known
        cover = ((x.low <= known) & (known <= x.high))[has]
        if k.endswith("_sd"):
            limit = abs(known) * rules["bias"]["sd_percent"] / 100
        elif k.endswith("_link"):
            limit = rules["bias"]["link"]
        else:
            limit = rules["bias"]["mean_db_per_year" if k.startswith("field") else "mean_um_per_year"]
        row = {
            "scenario": name,
            "model": model,
            "quantity": k,
            "known": known,
            "mean_estimate": x.estimate.mean(),
            "bias": error.mean(),
            "bias_mcse": error.sem(),
            "sd_of_estimates": x.estimate.std(),
            "coverage95": cover.mean() if np.isfinite(known) else np.nan,
            "coverage95_mcse": cover.sem() if np.isfinite(known) else np.nan,
            "median_width": (x.high - x.low).median(),
            "excludes_zero": ((x.low > 0) | (x.high < 0))[has].mean(),
            "intervals_failed": int((~has).sum()),
            "replicates": n,
        }
        low, high = rules["coverage95"]
        if np.isfinite(known):
            row["bias_ok"] = bool(abs(row["bias"]) <= limit + 2 * row["bias_mcse"])
            row["coverage_ok"] = bool(
                low - 2 * row["coverage95_mcse"] <= row["coverage95"] <= high + 2 * row["coverage95_mcse"]
            )
            row["verdict"] = "met" if row["bias_ok"] and row["coverage_ok"] else "flagged"
        else:
            row["verdict"] = "no single true value"
        rows.append(row)
    return pd.DataFrame(rows)


def summarise_fits(d: pd.DataFrame, settings, seconds: dict) -> pd.DataFrame:
    one = d.drop_duplicates(["scenario", "model", "replicate"])
    g = one.groupby(["scenario", "model"], sort=False)
    out = g.agg(
        replicates=("replicate", "size"),
        not_converged=("converged", lambda x: int((~x.astype(bool)).sum())),
        singular=("singular", lambda x: int(x.astype(bool).sum())),
        median_iterations=("iterations", "median"),
        most_iterations=("iterations", "max"),
    ).reset_index()
    out["seconds_per_replicate"] = out.scenario.map(seconds)
    most = settings["rules"]["not_converged_most"]
    out["verdict"] = np.where(out.not_converged / out.replicates <= most, "met", "flagged")
    return out


def judge_controls(gains, recovery, expected, settings) -> pd.DataFrame:
    """The zero-link checks, by the rules fixed in the specification."""
    rows = []
    main = gains[(gains.comparison == "C against B") & (gains.visit == ALL)]
    for name, case in settings["simulation"]["scenarios"].items():
        kind = case.get("control")
        if kind is None:
            continue
        for measure in ("absolute", "crps"):
            for target in ("1.5 years ahead", "last visit"):
                g = main[(main.scenario == name) & (main.measure == measure) & (main.target == target)].iloc[
                    0
                ]
                best = expected[(expected.scenario == name) & (expected.target == target)].gain.mean()
                row = {"scenario": name, "control": kind, "check": f"gain of C over B, {measure}, {target}"}
                row |= {"value": g.gain, "mcse": g.mcse, "low": g.low, "high": g.high}
                if kind == "no_information":
                    row |= {"limit": 0.0, "met": bool(g.low <= 0)}
                    row["rule"] = "95% Monte Carlo interval does not lie above zero"
                elif measure == "absolute":
                    row |= {"limit": best, "met": bool(g.gain - 1.96 * g.mcse <= best)}
                    row["rule"] = "not above the gain that theory allows"
                else:
                    continue
                rows.append(row)
        r = recovery[(recovery.scenario == name) & (recovery.quantity == "rate_link")]
        for x in r.itertuples():
            most = settings["rules"]["zero_link_false_alarm_most"]
            mcse = np.sqrt(x.excludes_zero * (1 - x.excludes_zero) / x.replicates)
            rows.append(
                {"scenario": name, "control": kind, "check": f"false alarms for a rate link, model {x.model}"}
                | {"value": x.excludes_zero, "mcse": mcse, "limit": most}
                | {"low": x.excludes_zero - 1.96 * mcse, "high": x.excludes_zero + 1.96 * mcse}
                | {"met": bool(x.excludes_zero <= most + 2 * mcse), "rule": "at most 8% (nominal 5%)"}
            )
    d = pd.DataFrame(rows)
    d["verdict"] = np.where(d.met, "met", "flagged")
    return d.drop(columns="met")


# Simulation ------------------------------------------------------------


def expected_gains(settings) -> pd.DataFrame:
    """What the best possible joint model could gain, from theory. No simulation."""
    rows = []
    for name in settings["simulation"]["scenarios"]:
        found = studies.best_possible(settings, data.scenario(settings, name))
        if found:
            d = pd.DataFrame(found).pivot(index=KEYS, columns="model", values="expected_mae")
            d = pd.DataFrame({"mae_b": d[B], "mae_c": d[C], "gain": d[B] - d[C]}).reset_index()
            rows.append(d.assign(scenario=name))
    return pd.concat(rows, ignore_index=True)[["scenario", *KEYS, "mae_b", "mae_c", "gain"]]


def _schedule_table(d: pd.DataFrame, settings, keys) -> pd.DataFrame:
    """Error of B and C for each schedule, and the difference from fields at every visit without scans."""
    d = d[(d.target == "last visit") & d.model.isin([A, B, C])]
    full = d[(d.schedule == "fields_7_scans_7") & (d.model == B)]
    full = full.set_index([*keys, "replicate"])["absolute"]
    rows = []
    for (*at, schedule, model), x in d.groupby([*keys, "schedule", "model"], sort=False):
        keep = settings["schedules"][schedule]
        gain = full.reindex(x.set_index([*keys, "replicate"]).index).to_numpy() - x["absolute"].to_numpy()
        rows.append(
            dict(zip(keys, at, strict=True))
            | {"schedule": schedule, "model": model, "fields": len(keep["fields"])}
            | {"scans": len(keep["scans"]) if model == C else 0, "mae": x["absolute"].mean()}
            | {"mae_mcse": x["absolute"].sem(), "crps": x.crps.mean()}
            | {"rate_rmse": np.sqrt(x.rate_squared.mean()), "gain_over_b_with_7_fields": gain.mean()}
            | {"gain_mcse": gain.std(ddof=1) / np.sqrt(len(gain)), "replicates": len(x)}
        )
    return pd.DataFrame(rows).drop_duplicates([*keys, "model", "fields", "scans"])


def run_simulation(project, settings, jobs):
    n = jobs.count(settings["simulation"]["replicates"], 4)
    names = list(settings["simulation"]["scenarios"])
    todo = [(studies.replicate, settings, name, r) for name in names for r in range(n)]
    done = jobs.run(todo)
    seconds = {name: float(np.mean([s for _, s in done[i * n : i * n + n]])) for i, name in enumerate(names)}
    done = [x for x, _ in done]
    tables = {
        k: pd.DataFrame([r for x in done for r in x[k]]) for k in ("recovery", "forecasts", "schedules")
    }
    for k, d in tables.items():
        d.to_parquet(scratch(project) / f"simulation_{k}.parquet")
    recovery = save(project, summarise_recovery(tables["recovery"], settings), "recovery")
    save(project, summarise_fits(tables["recovery"], settings, seconds), "fits")
    whole = _all_landmarks(tables["forecasts"], ["scenario", "replicate", "model"])
    save(project, summarise_forecasts(whole, ["scenario"]), "forecasts")
    gains = summarise_gains(whole, ["scenario"])
    expected = expected_gains(settings)
    save(project, expected, "best_possible")
    save(project, gains, "gains")
    save(project, judge_controls(gains, recovery, expected, settings), "zero_link_controls")
    save(project, _schedule_table(tables["schedules"], settings, ["scenario"]), "schedules")
    pit = pd.DataFrame([x["pit"] for x in done])
    rows = []
    for name, x in pit.groupby("scenario", sort=False):
        for model in (B, C):
            count = np.sum(x[model].to_list(), axis=0)
            rows += [
                {"scenario": name, "model": model, "bin": f"{b / 10:.1f} to {(b + 1) / 10:.1f}"}
                | {"share": c / count.sum()}
                for b, c in enumerate(count)
            ]
    save(project, rows, "calibration")


# LEI-SFD ------------------------------------------------------------


def _people_gains(found: list[dict], boot, at: dict) -> list[dict]:
    """Gains averaged over repeats for each synthetic person; intervals resample people."""
    rows = []
    for name, (first, second) in COMPARISONS.items():
        for measure in ("absolute", "crps", "absolute_state"):
            by_visit = {}
            for visit in sorted({v for _, v in found[0]["by_person"]}):
                d = [
                    x["by_person"][second, visit][measure] - x["by_person"][first, visit][measure]
                    for x in found
                ]
                by_visit[visit] = np.mean(d, axis=0)
            by_visit[ALL] = np.mean(list(by_visit.values()), axis=0)
            for visit, d in by_visit.items():
                for j, target in enumerate(("1.5 years ahead", "last visit")):
                    low, high = boot.interval(d[:, j])
                    rows.append(
                        at
                        | {"comparison": name, "measure": measure, "visit": visit, "target": target}
                        | {"gain": d[:, j].mean(), "low": low, "high": high, "people": len(d)}
                        | {"repeats": len(found)}
                    )
    return rows


def run_lei(project, settings, jobs):
    s, root = settings["lei"], str(project.root)
    todo = [
        ("none", v, "none", "", r)
        for v in (*s["variants"], *s["stable"])
        for r in range(jobs.count(s["partitions"]))
    ]
    todo += [
        ("broken_link", "reliable", "broken_link", "", r) for r in range(jobs.count(s["broken_links"], 4))
    ]
    todo += [
        ("noise", "reliable", kind, size, r)
        for kind in s["added_noise"]["kinds"]
        for size in s["added_noise"]["sizes"]
        for r in range(jobs.count(s["added_noise"]["draws"], 4))
    ]
    done = jobs.run([(studies.lei_job, root, settings, *x[1:]) for x in todo])
    keys = ["variant", "change", "size"]
    d = pd.DataFrame([r for x, _ in done for r in x["rows"]])
    d.to_parquet(scratch(project) / "lei_rows.parquet")
    whole = _all_landmarks(d, [*keys, "replicate", "model"])
    # Repeats share the same synthetic people, so their spread is no measure of uncertainty.
    table = summarise_forecasts(whole, keys)
    save(project, table.loc[:, ~table.columns.str.endswith("_mcse")], "lei_forecasts")
    boot = Bootstrap(settings["run"]["bootstrap"], settings["run"]["seed"])
    cells: dict = {}
    for x, _ in done:
        cells.setdefault(tuple(x["at"][k] for k in keys), []).append(x)
    gains, fits = [], []
    for cell, found in cells.items():
        at = dict(zip(keys, cell, strict=True))
        gains += _people_gains(found, boot, at)
        count = np.sum([x["fits"] for x in found], axis=0)
        fits.append(
            at
            | {"fits_per_model": s["folds"] * len(found)}
            | dict(zip(("b_converged", "c_converged", "c0_converged", "c_singular"), count, strict=True))
        )
    gains = save(project, gains, "lei_gains")
    save(project, fits, "lei_fits")
    deals = summarise_gains(whole[whole.change == "broken_link"], keys)
    deals = deals[(deals.comparison == "C against B") & deals.measure.isin(MEASURES)]
    spread = _wide(whole[whole.change == "broken_link"], keys, "absolute")
    x = (spread[B] - spread[C]).groupby(level=KEYS)
    deals = deals.merge(
        pd.DataFrame({"deals_low": x.quantile(0.025), "deals_high": x.quantile(0.975)}).reset_index(),
        on=KEYS,
    )
    deals.loc[deals.measure != "absolute", ["deals_low", "deals_high"]] = np.nan
    deals["verdict"] = np.where(deals.low <= 0, "met", "flagged")
    save(project, deals, "lei_broken_link")
    rows = [r for v in (*s["variants"], *s["stable"]) for r in studies.whole_fit(root, settings, v)]
    save(project, rows, "lei_recovery")
    main = cells["reliable", "none", ""]
    _lei_schedules(project, settings, main, boot)
    _lei_rates(project, settings, main)


def _lei_schedules(project, settings, found, boot):
    full = np.mean([x["schedules"]["fields_7_scans_7"][B]["absolute"][:, 1] for x in found], axis=0)
    rows = []
    for schedule, keep in settings["schedules"].items():
        for model in (A, B, C):
            m = np.mean([x["schedules"][schedule][model]["absolute"][:, 1] for x in found], axis=0)
            low, high = boot.interval(full - m)
            rows.append(
                {"schedule": schedule, "model": model, "fields": len(keep["fields"])}
                | {"scans": len(keep["scans"]) if model == C else 0, "mae": m.mean()}
                | {"gain_over_b_with_7_fields": (full - m).mean(), "low": low, "high": high}
                | {"people": len(m), "repeats": len(found)}
            )
    save(project, pd.DataFrame(rows).drop_duplicates(["model", "fields", "scans"]), "lei_schedules")


def _lei_rates(project, settings, found):
    """Known and estimated rates in tenths of the known rate. No single eye is written."""
    truth = data.Lei(project, settings["lei"]["expected"]).truth()
    tenth = pd.qcut(truth.field_rate, 10, labels=False)
    rows = []
    for (model, visit), _ in found[0]["rate"].items():
        estimate = np.mean([x["rate"][model, visit] for x in found], axis=0)
        for k in range(10):
            at = tenth == k
            rows.append(
                {"model": model, "visit": visit, "tenth": k + 1, "eyes": int(at.sum())}
                | {"known_mean": truth.field_rate[at].mean(), "estimated_mean": estimate[at].mean()}
                | {"low": np.quantile(estimate[at], 0.25), "high": np.quantile(estimate[at], 0.75)}
            )
    save(project, rows, "lei_rates")


def run_figures(project, settings, jobs):
    phase4b_figures.draw(project, settings)


# Record ------------------------------------------------------------


def manifest(project, settings, workers, scale, seconds) -> None:
    text = (project.root / "config/joint_models.yaml").read_text(encoding="utf-8")
    record = {
        "status": "complete" if scale == 1 else f"trial run at {scale:g} of the replicates",
        "data": LABEL,
        "real_patient_data_read": False,
        "protected_data_opened": False,
        "git_commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
        "settings_version": settings["version"],
        "settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "sap_version": settings["sap_version"],
        "lei_sfd_commit": project.datasets["lei_sfd"]["commit"],
        "seed": settings["run"]["seed"],
        "seconds": {k: round(v) for k, v in seconds.items()},
        "workers": workers,
        "processors": os.cpu_count(),
        "peak_memory_mb_per_process": peak_memory_mb(),
        "software": {"Python": platform.python_version(), "system": platform.system()}
        | {p: version(p) for p in ("numpy", "pandas", "scipy", "matplotlib")},
    }
    name = "manifest.json" if set(seconds) == set(STAGES) else f"manifest_{'_'.join(seconds)}.json"
    save_json(record, results(project) / name)


def phase4b(project: Project, workers=None, scale=1.0, stages=STAGES, output=None) -> None:
    project = choose_output(project, scale != 1, output)
    settings = data.load_settings(project.root)
    workers = workers or os.cpu_count() or 1
    jobs, seconds = Jobs(workers, scale), {}
    try:
        for stage in STAGES:
            if stage in stages:
                start = time.perf_counter()
                globals()[f"run_{stage}"](project, settings, jobs)
                seconds[stage] = time.perf_counter() - start
                print(f"  {stage}: {seconds[stage]:.0f} s", flush=True)
    finally:
        jobs.close()
    manifest(project, settings, workers, scale, seconds)
