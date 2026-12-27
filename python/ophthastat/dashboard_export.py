"""Phase 8: turn accepted aggregate results into the static data of the dashboard.

``build`` reads only the files in ``SOURCES`` and writes ``dashboard/public/data``. ``check`` does the
same in memory and compares every byte. Numbers keep the precision of their source file: the site rounds
them for display. Nothing here fits, simulates or estimates anything, and no patient-level file is on
the list.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path

import yaml

OUT = "dashboard/public/data"
SITE = "dashboard/src"
P2, P3, P4A, P4B = "results/phase2/", "results/phase3/", "results/phase4a/", "results/phase4b/"
P6A, P6B, P7 = "results/phase6a/", "results/phase6b/", "results/phase7/"
AUDIT = "docs/REPRODUCIBILITY_AUDIT.md"
CLAIMS = "results/final/claims.csv"

# The only files that may be read, by the output that uses them.
SOURCES: dict[str, tuple[str, ...]] = {
    "claims.json": (CLAIMS,),
    "confirmatory.json": ("results/confirmatory/result.json",),
    "forecasting.json": (
        P2 + "cv_performance.csv",
        P2 + "cv_differences.csv",
        P2 + "slope_reliability_observed.csv",
        P3 + "cv_performance.csv",
        P3 + "cv_differences.csv",
        P3 + "acceptance.csv",
    ),
    "biomarker.json": (
        P4A + "estimates.csv",
        P3 + "grape_estimates.csv",
        P7 + "rnfl_checks.csv",
        P7 + "rnfl_intervals.csv",
        P7 + "rnfl_simex.csv",
    ),
    "joint.json": (
        P4B + "lei_gains.csv",
        P4B + "gains.csv",
        P4B + "zero_link_controls.csv",
        "config/joint_models.yaml",
    ),
    "trials.json": (
        "config/trial_scenarios.yaml",
        "config/enrichment_scenarios.yaml",
        P6A + "scenarios.csv",
        P6A + "sample_size.csv",
        P6A + "type_i_error.csv",
        P6A + "estimation.csv",
        P6B + "scenarios.csv",
        P6B + "sample_size.csv",
        P6B + "type_i_error.csv",
        P6B + "estimation.csv",
        P6B + "efficiency.csv",
        P6B + "two_field_screening.csv",
    ),
    "trial_power.json": (P6A + "power.csv", P6B + "power.csv"),
    "trial_stress.json": (
        P7 + "trial_dropout.csv",
        "config/sensitivity_scenarios.yaml",
        P6B + "two_field_screening.csv",
    ),
    "robustness.json": (P7 + "conclusions.csv", "report/register_text.yaml"),
    "robustness_evidence.json": (P7 + "conclusion_evidence.csv",),
    "methods.json": (
        "results/counts.csv",
        "results/cohort_flow.csv",
        "results/partition_counts.csv",
        "config/datasets.yaml",
        AUDIT,
    ),
    "documents.json": (),  # listed in config/dashboard.yaml; only their size and checksum are taken
}
WORDS = "config/dashboard.yaml"  # labels and the list of documents; no results
FORBIDDEN = ("data/", "artifacts/", "scratch/", "governance/")

# Evidence type of a claim, from the words used in the claim register.
EVIDENCE = {
    "Real data, UWHVF protected: confirmatory evaluation": "protected",
    "Real data, UWHVF development: internal cross-validation or estimate": "development",
    "Real data, UWHVF development: sensitivity analysis": "sensitivity",
    "Real data, GRAPE: observational association": "observational",
    "Real data, GRAPE: sensitivity analysis": "sensitivity",
    "Synthetic data: method verification": "synthetic",
    "Synthetic data: joint structure-function forecasting": "synthetic",
    "Simulated trials: hypothetical treatment effect": "simulated",
    "Study design and data description": "design",
    "Robustness register": "design",
}


# method in the 6A tables of two endpoints: (endpoint, estimator)
TWO_ENDPOINTS = {
    "md": ("md_of_two", "welch"),
    "rnfl": ("rnfl", "welch"),
    "hochberg": ("either", "hochberg"),
    "hochberg_md": ("claim_md", "hochberg"),
    "hochberg_rnfl": ("claim_rnfl", "hochberg"),
    "both": ("both", "both"),
    "joint": ("joint", "joint"),
    "either_unadjusted": ("either", "either_unadjusted"),
}

# Endpoints without an effect of their own: a significant result there is a false claim, not power.
FALSE_IF = {
    "md0_rnfl30": ("md_of_two", "claim_md", "both"),
    "md30_rnfl0": ("rnfl", "claim_rnfl", "both"),
}


class DashboardError(ValueError):
    """The dashboard data can't be made from the accepted results, or do not match them."""


def number(text: str):
    """The value of a table cell, with the precision it has in the file."""
    if text == "":
        return None
    if text in ("True", "False"):
        return text == "True"
    try:
        return int(text) if re.fullmatch(r"-?\d+", text) else float(text)
    except ValueError:
        return text


class Reader:
    """Opens files on the allow-list only, and remembers which ones."""

    def __init__(self, root: Path, output: str):
        self.root, self.allowed = root, SOURCES[output]
        self.used: set[str] = set()

    def text(self, source: str) -> str:
        if source not in (*self.allowed, WORDS) or source.startswith(FORBIDDEN):
            raise DashboardError(f"{source} is not on the list of sources")
        self.used.add(source)
        return (self.root / source).read_text(encoding="utf-8")

    def json(self, source: str):
        return json.loads(self.text(source))

    def yaml(self, source: str):
        return yaml.safe_load(self.text(source))

    def names(self) -> dict[str, dict]:
        return self.yaml(WORDS)["names"]

    def table(self, source: str, /, *columns: str, **where) -> list[dict]:
        """Rows whose columns equal ``where``, with the named columns, or all of them."""
        rows = list(csv.DictReader(io.StringIO(self.text(source))))
        missing = {*columns, *where} - set(rows[0])
        if missing:
            raise DashboardError(f"{source} has no column {sorted(missing)}")
        keep = [r for r in rows if all(r[k] == v for k, v in where.items())]
        if not keep:
            raise DashboardError(f"{source}: no row has {where}")
        return [{k: number(r[k]) for k in (columns or r)} for r in keep]


def _pack(rows: list[dict]) -> dict:
    """Column names once, then rows: less than half the size."""
    columns = list(rows[0])
    if any(list(r) != columns for r in rows):
        raise DashboardError("rows have different columns")
    return {"columns": columns, "rows": [list(r.values()) for r in rows]}


def _index(rows: list[dict], *keys: str) -> dict:
    out = {tuple(r[k] for k in keys): r for r in rows}
    if len(out) != len(rows):
        raise DashboardError(f"{keys} do not identify a row")
    return out


def quoted(root: Path) -> list[str]:
    """Claim ids that the pages of the site name."""
    found: set[str] = set()
    for path in sorted((root / SITE).rglob("*.tsx")):
        if ".test." not in path.name:
            text = path.read_text(encoding="utf-8")
            found |= {*re.findall(r"<Claim id=\"(\w+)\"", text), *re.findall(r"\bclaim: \"(\w+)\"", text)}
    return sorted(found)


def claims(r: Reader) -> dict:
    rows = {c["id"]: c for c in csv.DictReader(io.StringIO(r.text(CLAIMS)))}
    ids = quoted(r.root)
    if unknown := [i for i in ids if i not in rows]:
        raise DashboardError(f"unknown claims in the site: {unknown}")
    keep = ("statement", "cohort", "value", "original", "units", "source", "selection")
    if bad := [i for i in ids if rows[i]["rounding_verified"] != "yes"]:
        raise DashboardError(f"rounding not verified: {bad}")
    return {
        "claims": {
            i: {"evidence": EVIDENCE[rows[i]["evidence"]]} | {k: rows[i][k] for k in keep} for i in ids
        }
    }


def _micro(text: str) -> str:
    return text.replace(" um", " µm")


def confirmatory(r: Reader) -> dict:
    result = r.json("results/confirmatory/result.json")
    return {
        "evidence": "protected",
        "units": {"H1": "dB, mean absolute error", "H2": "dB, CRPS", "H3": "R²"},
        "finished_utc": result["finished_utc"],
        "commit": result["commit"],
        "cohorts": result["cohorts"],
        "hypotheses": result["hypotheses"],
        "interval_note": result["interval_note"],
    }


def forecasting(r: Reader) -> dict:
    measures = ("mae", "rmse", "crps", "bias", "coverage95")
    keep = ("task", "model", "use", "patients", "eyes") + tuple(
        m + end for m in measures for end in ("", "_low", "_high")
    )  # fmt: skip
    gains = ("task", "model", "comparator", "loss", "patients", "gain", "gain_low", "gain_high")
    return {
        "evidence": "development",
        "units": {"mae": "dB", "rmse": "dB", "crps": "dB", "bias": "dB", "coverage95": "share", "gain": "dB"},
        "frequentist": r.table(P2 + "cv_performance.csv", *keep, "width95"),
        "bayesian": r.table(P3 + "cv_performance.csv", *keep, "width95"),
        "frequentist_gains": r.table(P2 + "cv_differences.csv", *gains),
        "bayesian_gains": r.table(P3 + "cv_differences.csv", *gains),
        "reliability": r.table(P2 + "slope_reliability_observed.csv"),
        "bayesian_acceptance": r.table(P3 + "acceptance.csv"),
    }


def biomarker(r: Reader) -> dict:
    bounds = ("estimate", "low", "high")
    columns = ("analysis", "estimand", "patients", "eyes", "exams", "estimate", "low", "high", "resamples")
    return {
        "evidence": "observational",
        "units": "dB/year per 10 µm of baseline RNFL",
        "estimates": r.table(P4A + "estimates.csv", *columns, predictor="rnfl"),
        "bayesian": [
            b
            for b in r.table(
                P3 + "grape_estimates.csv",
                "condition", "quantity", "mean", "low", "high", "frequentist", "frequentist_low",
                "frequentist_high", source="posterior",
            )
            if b["quantity"] in ("beta_star", "b3", "later")
        ],
        "checks": r.table(P7 + "rnfl_checks.csv", "check", "status", "case", "estimand", *bounds),
        "intervals": r.table(P7 + "rnfl_intervals.csv", "estimand", "interval", "nominal", *bounds),
        "scan_error": r.table(P7 + "rnfl_simex.csv", "error_sd_um", "estimand", "corrected", "low", "high"),
    }  # fmt: skip


def joint(r: Reader) -> dict:
    names = {k: _micro(v["name"]) for k, v in _find(r.yaml("config/joint_models.yaml"), "scenarios").items()}
    main = {"measure": "absolute", "visit": "all three", "target": "1.5 years ahead"}
    generated = r.table(
        P4B + "gains.csv", "scenario", "comparison", "gain", "low", "high", "replicates", **main
    )
    return {
        "evidence": "synthetic",
        "units": "dB, mean absolute error; positive means the first model is better",
        "lei": r.table(
            P4B + "lei_gains.csv", "variant", "change", "comparison", "gain", "low", "high", "people", **main
        ),
        "generated": [g | {"name": names[g["scenario"]]} for g in generated],
        "controls": [
            c | {"name": names[c["scenario"]]}
            for c in r.table(
                P4B + "zero_link_controls.csv",
                "scenario", "control", "check", "value", "low", "high", "limit", "rule", "verdict",
            )
        ],
    }  # fmt: skip


def _merge(base: dict, change: dict) -> dict:
    out = {k: dict(v) if isinstance(v, dict) else v for k, v in base.items()}
    for part, values in change.items():
        out[part] = {**out.get(part, {}), **values}
    return out


def _noise(s: dict) -> tuple[str, str]:
    """Key and name of the measurement noise of a scenario."""
    n = s["noise"]
    sd = f"{n['sd']:.2f}"
    words = {
        "severity": ("damage", "grows with damage"),
        "t": ("heavy", "heavy tails"),
    }
    parts = [words[n["shape"]]] if n["shape"] in words else []
    if n.get("serial_share"):
        parts.append(("lasting", "half lasts between visits"))
    if n.get("visit_share"):
        parts.append(("shared", "44% shared by both eyes on a day"))
    if n.get("patient_log_sd"):
        parts.append(("differs", "differs between patients"))
    return "_".join([sd, *(p[0] for p in parts)]), f"SD {sd} dB" + "".join(f", {p[1]}" for p in parts)


def _core_effect(name: str, s: dict) -> str:
    e = s["effect"]
    if e["form"] == "shift":
        return "constant"
    if e["form"] == "responders":
        return "responders"
    if e["onset_years"]:
        return "delayed_6"
    return f"slowing_{round(100 * e['size'])}"


def _core_dropout(m: dict) -> str:
    if m.get("skipped"):
        return "random_10_skipped"
    return "none" if not m["dropout"] else f"{m['mechanism']}_{round(100 * m['dropout'])}"


def _core_other(name: str, s: dict, family: str) -> tuple[str, str]:
    slopes, eyes, events = s["slopes"], s.get("eyes", {}), s.get("events", {})
    if family == "uwhvf":
        if eyes:
            return "uwhvf_two", "UWHVF-informed rates, two treated eyes"
        rate = slopes["mean"]
        return (
            ("uwhvf", "UWHVF-informed rates")
            if rate == -0.14
            else (f"uwhvf{rate}", f"UWHVF-informed rates, average \u2212{-rate:.3f} dB/year")
        )
    if eyes:
        r = "0.50" if eyes["slope_correlation"] == 0.547 else "0.85"
        return f"two_{r}", f"Two treated eyes, rates correlated {r}"
    if events:
        return (
            ("stopping", "15% stop the study drug")
            if events.get("stopping")
            else ("surgery", "Surgery in 10%")
        )
    if s.get("learning"):
        return "learning", "Scores improve over the first exams"
    if slopes["shape"] != "exponential":
        sd = slopes["sd"]
        return (
            f"{slopes['shape']}_{sd}",
            f"True rates follow a {slopes['shape'].replace('gaussian', 'Gaussian')} curve, SD {sd:.3f}",
        )
    if s["baseline"]["slope_correlation"]:
        return "linked_0.30", "Damaged eyes progress faster"
    return "base", "Base case"


def _verdict(row: dict) -> str:
    verdict = row["verdict"]
    if verdict.startswith("FLAGGED"):
        return "inflated"
    return {"passes": "passes", "wrong on purpose": "wrong", "outside once, not confirmed": "outside once"}[
        verdict
    ]


def _checks(error: dict, fit: dict | None) -> dict:
    fit = fit or {}
    return {
        "check_per_arm": error["per_arm"],
        "type_i": error["type_i_error"],
        "type_i_low": error["low"],
        "type_i_high": error["high"],
        "type_i_replicates": error["replicates"],
        "recheck": error["recheck_error"],
        "recheck_low": error["recheck_low"],
        "recheck_high": error["recheck_high"],
        "recheck_replicates": error["recheck_replicates"],
        "status": _verdict(error),
        "share_is": "power",
        "checked_in": error.get("checked_in"),
        "truth": fit.get("truth", fit.get("true_effect_enrolled")),
        "bias": fit.get("bias"),
        "bias_mcse": fit.get("bias_mcse"),
        "bias_percent": fit.get("bias_percent"),
        "coverage": fit.get("coverage"),
        "coverage_mcse": fit.get("coverage_mcse"),
        "significant": fit.get("power"),
        "significant_mcse": fit.get("mcse"),
        "fit_replicates": fit.get("replicates"),
        "failed": fit.get("failed"),
    }


SIZE = (
    "per_arm", "low", "high", "randomised", "screened", "exams_before", "exams_trial", "exams_total",
    "randomised_ratio", "exams_ratio", "note",
)  # fmt: skip


def _core_size(row: dict | None) -> list | None:
    if row is None:
        return None
    note = row["note"] if row["per_arm"] is None else None
    values = [
        row["per_arm"], row["per_arm_low"], row["per_arm_high"], row["total_randomised"], None, None,
        row["expected_completed_exams"], None, None, None, note,
    ]  # fmt: skip
    return [int(v) if isinstance(v, float) and v.is_integer() else v for v in values]


def _enriched_size(row: dict | None, ratio: dict | None, two: dict | None, by_score: bool) -> list | None:
    if row is None:
        return None
    if row["per_arm"] is None:
        note = f"above the simulated sizes, {row['simulated_per_arm']} per arm"
        return [None] * (len(SIZE) - 1) + [note]
    if ratio is None or (by_score and two is None):
        raise DashboardError(f"no screening count for {row['design']}")
    if by_score:  # the score averages two fields per eye; the first count used one
        if two["per_arm"] != row["per_arm"] or two["patients_screened"] != row["patients_screened"]:
            raise DashboardError(f"{row['design']}: the corrected table describes another trial")
        before, total, exams = two["before_two_fields"], two["total_two_fields"], two["ratio_two_fields"]
    else:
        before, total = row["pre_randomisation_exams"], row["total_exams_completed"]
        exams = ratio["total_exams_completed_ratio"]
    values = [
        row["per_arm"], row["per_arm_low"], row["per_arm_high"], row["patients_randomised"],
        row["patients_screened"], before, row["trial_exams_completed"], total, ratio["randomised_ratio"],
        exams, None,
    ]  # fmt: skip
    return [int(v) if isinstance(v, float) and v.is_integer() else v for v in values]


def trials(r: Reader) -> dict:
    core, rich = r.yaml("config/trial_scenarios.yaml"), r.yaml("config/enrichment_scenarios.yaml")
    words = r.names()
    noise_names: dict[str, str] = {}
    other_names: dict[str, str] = {}
    rows = []

    def add(**row):
        rows.append(row)

    designs = _index(r.table(P6A + "scenarios.csv"), "scenario")
    size = _index(r.table(P6A + "sample_size.csv"), "scenario", "method", "target_power")
    fits = _index(r.table(P6A + "estimation.csv"), "scenario", "method")
    errors = [
        e
        for e in r.table(P6A + "type_i_error.csv")
        if e["per_arm"] == 400  # the smaller size was one extra check of the base case
    ]
    for e in errors:
        name, method = e["scenario"], e["method"]
        design = designs[(name,)]
        two = name in core["structure_function"]
        entry = core["structure_function" if two else "scenarios"][name]
        family = "literature" if two else entry["family"]
        s = _merge(core["families"][family], {} if two else entry.get("set", {}))
        noise, noise_name = _noise(s)
        if two:
            md, rnfl = (round(100 * entry["effect"][k]) for k in ("md", "rnfl"))
            effect = f"md{md}_rnfl{rnfl}"
            endpoint, estimator = TWO_ENDPOINTS[method]
            change = entry.get("set")
            other, other_name = (
                (name, words["two_endpoint_changes"][name]) if change else ("base", "Base case")
            )
        else:
            effect, estimator = _core_effect(name, s), method
            endpoint = "event" if method == "event" else "md"
            other, other_name = _core_other(name, s, family)
        noise_names[noise], other_names[other] = noise_name, other_name
        schedule = s["visits"]["schedule"] + ("_moved" if s["visits"].get("window_years") else "")
        add(
            id=f"6a/{name}/{method}", study="6a", design=design["name"], planned=design["status"] == "sap",
            effect=effect, noise=noise, schedule=schedule, endpoint=endpoint, strategy="none", share=1,
            dropout=_core_dropout(s["missing"]), other=other, estimator=estimator, exams=design["exams"],
            months=design["months"], months_before=None, score_r2=None,
            **_checks(e, fits.get((name, method))),
            size80=_core_size(size.get((name, method, 0.8))),
            size90=_core_size(size.get((name, method, 0.9))),
        )  # fmt: skip

    designs = _index(r.table(P6B + "scenarios.csv"), "design")
    size = _index(r.table(P6B + "sample_size.csv"), "design", "method", "target_power")
    ratio = _index(r.table(P6B + "efficiency.csv"), "design", "method", "target_power")
    twice = _index(r.table(P6B + "two_field_screening.csv"), "design", "method", "target_power")
    fits = _index(r.table(P6B + "estimation.csv"), "design", "method")
    for e in r.table(P6B + "type_i_error.csv") + _untested(designs, fits, r):
        key = e["design"]
        d = designs[(key,)]
        population = rich["populations"][d["population"]]
        s = _merge(core["families"][population["family"]], population.get("set", {}))
        noise, noise_name = _noise(s)
        by_score = d["strategy"] == "risk"
        strategy = f"risk_{d['signal']}" if by_score else d["strategy"]
        link = s["baseline"]["slope_correlation"]
        if d["population"] == "uwhvf":
            other, other_name = "uwhvf", "UWHVF-informed rates"
        elif d["course"] != "linear":
            other, other_name = f"course_{d['course']}", f"{words['courses'][d['course']]} decline"
        elif link:
            other = f"linked_{link:.2f}"
            other_name = (
                "Damaged eyes progress faster" if link == 0.3 else "Damaged eyes progress slightly faster"
            )
        else:
            other, other_name = "base", "Base case"
        noise_names[noise], other_names[other] = noise_name, other_name
        months = {"runin_12": 12, "runin_24": 24}.get(d["strategy"], 1)
        sizes = {
            t: _enriched_size(
                size.get((key, e["method"], t)), ratio.get((key, e["method"], t)),
                twice.get((key, e["method"], t)), by_score,
            )
            for t in (0.8, 0.9)
        }  # fmt: skip
        parts = d["schedule"].split("_")
        add(
            id=f"6b/{key}/{e['method']}", study="6b",
            design=_design_name(words, d, strategy, other_name, noise_name),
            planned=d["status"] == "sap", effect=d["effect"], noise=noise, schedule=d["schedule"],
            endpoint="md",
            strategy=strategy, share=d["fraction"], dropout=d["missing"], other=other, estimator=e["method"],
            exams=int(parts[1]), months=int(parts[2]), months_before=months, score_r2=d["latent_r2"],
            **_checks(e, fits.get((key, e["method"]))), size80=sizes[0.8], size90=sizes[0.9],
        )  # fmt: skip
    for x in rows:
        x["unit"] = {"md": "dB/year", "md_of_two": "dB/year", "rnfl": "µm/year"}.get(x["endpoint"])
        if x["endpoint"] in FALSE_IF.get(x["effect"], ()):
            x["share_is"] = "false claims"
            if x["size80"] and x["size80"][0]:
                raise DashboardError(f"{x['id']}: a size for an effect that is not there")
    if len({x["id"] for x in rows}) != len(rows):
        raise DashboardError("a design is listed twice")

    def used(names: dict, column: str) -> dict:
        present = {x[column] for x in rows}
        if unknown := present - set(names):
            raise DashboardError(f"no name for {column} {sorted(unknown)}")
        return {k: v for k, v in names.items() if k in present}

    names = {
        "study": {"6a": "Core trial designs (Phase 6A)", "6b": "Enrichment and schedules (Phase 6B)"},
        "effect": used(words["effects"], "effect"),
        "noise": dict(sorted(noise_names.items())),
        "schedule": used(words["schedules"], "schedule"),
        "endpoint": used(words["endpoints"], "endpoint"),
        "strategy": used(words["strategies"], "strategy"),
        "dropout": used(words["dropouts"], "dropout"),
        "estimator": used(words["methods"], "estimator"),
        "other": {"base": other_names.pop("base"), **dict(sorted(other_names.items()))},
    }
    return {
        "evidence": "simulated",
        "label": "Simulated trial, hypothetical effect",
        "band": core["run"]["type_i_band"],
        "units": {"truth": "dB/year", "bias": "dB/year", "size": "patients", "exams": "examinations"},
        "size_columns": list(SIZE),
        "names": names,
        **_pack(rows),
    }


def _untested(designs: dict, fits: dict, r: Reader) -> list[dict]:
    """Designs with an effect only. Their error was checked in the design without that effect."""
    errors = r.table(P6B + "type_i_error.csv")
    known = {(e["design"], e["method"]) for e in errors}
    by_design = _index(errors, "design", "method")
    same = ("strategy", "signal", "population", "missing", "schedule", "course", "fraction")
    base = {tuple(d[k] for k in same): d["design"] for d in designs.values() if d["effect"] == "slowing_30"}
    out = []
    for design, method in sorted(set(fits) - known):
        twin = base.get(tuple(designs[(design,)][k] for k in same))
        if twin is None or (twin, method) not in by_design:
            raise DashboardError(f"{design}: false positives were not checked")
        out.append(by_design[(twin, method)] | {"design": design, "checked_in": twin})
    return out


def _design_name(words: dict, d: dict, strategy: str, other: str, noise: str) -> str:
    text = words["strategies"][strategy].split(" (")[0]
    if d["strategy"] != "none":
        text += f", {round(100 * d['fraction'])}% selected"
    extra = [
        words["effects"][d["effect"]] if d["effect"] != "slowing_30" else "",
        other if other != "Base case" else "",
        f"noise {noise}" if noise != "SD 0.94 dB" else "",
        words["schedules"][d["schedule"]].removesuffix(", 24 months") if d["schedule"] != "even_9_24" else "",
        f"dropout: {words['dropouts'][d['missing']]}" if d["missing"] != "random_10" else "",
    ]
    return "; ".join([text, *(x for x in extra if x)])


def trial_power(r: Reader) -> dict:
    out: dict[str, list] = {}
    for study, key, source in (("6a", "scenario", P6A), ("6b", "design", P6B)):
        for row in r.table(
            source + "power.csv", key, "method", "per_arm", "power", "low", "high", "replicates"
        ):
            curve = out.setdefault(f"{study}/{row[key]}/{row['method']}", [])
            curve.append([row[k] for k in ("per_arm", "power", "low", "high", "replicates")])
    return {
        "evidence": "simulated",
        "columns": ["per_arm", "power", "low", "high", "replicates"],
        "curves": {k: sorted(v) for k, v in sorted(out.items())},
    }


def trial_stress(r: Reader) -> dict:
    """Phase 7: each estimator under each pattern of dropout. The larger repeat counts where it exists."""
    words, run = r.names(), r.yaml("config/sensitivity_scenarios.yaml")
    low, high = _find(run, "type_i_band")
    table = r.table(P7 + "trial_dropout.csv")
    key = ("pattern", "method", "delta_control", "delta_treated")
    first, again, fit = (
        _index([t for t in table if t["purpose"] == p], *key) for p in ("type_i", "recheck", "estimation")
    )
    rows = []
    for k, row in first.items():
        used = again.get(k, row)
        rate = used["rejected_share"]
        rows.append(
            dict(zip(key, k, strict=True))
            | {
                "false_positives": rate, "low": used["low"], "high": used["high"],
                "replicates": used["replicates"], "repeated": k in again,
                "verdict": "inflated" if rate > high else "too low" if rate < low else "within band",
                "bias_percent": fit[k]["bias_percent"], "coverage": fit[k]["coverage"],
            }
        )  # fmt: skip
    correction = [
        c
        for c in r.table(
            P6B + "two_field_screening.csv",
            "design", "fraction", "patients_randomised", "patients_screened", "trial_exams_completed",
            "before_one_field", "before_two_fields", "total_one_field", "total_two_fields", "ratio_one_field",
            "ratio_two_fields", method="mixed", target_power="0.8", effect="slowing_30",
            population="literature",
        )
    ]  # fmt: skip
    for c in correction:
        c["strategy"] = c["design"].rsplit("_", 1)[0]
    names = {c["strategy"]: words["strategies"][c["strategy"]] for c in correction}
    return {
        "evidence": "simulated",
        "band": [low, high],
        "patterns": words["patterns"],
        "dropout": rows,
        "strategies": names,
        "correction": correction,
    }


def _find(tree, key):
    if isinstance(tree, dict):
        if key in tree:
            return tree[key]
        for value in tree.values():
            if (found := _find(value, key)) is not None:
                return found
    return None


REPORTS = {
    "2": "docs/PHASE_2_REPORT", "3": "docs/PHASE_3_REPORT", "4A": "docs/PHASE_4A_REPORT",
    "5": "docs/PHASE_5_REPORT", "6A": "docs/PHASE_6A_REPORT", "6B": "docs/PHASE_6B_REPORT",
    "C1": "results/confirmatory/REPORT",
}  # fmt: skip


def _plain(text: str) -> str:
    """Words of the register without Markdown links and emphasis."""
    return re.sub(r"\*\*(.+?)\*\*", r"\1", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)).strip()


def _family(phases: list[str], kind: str) -> str:
    if kind.startswith("Hypothetical"):
        return "simulated"
    if kind.startswith("Synthetic"):
        return "synthetic"
    return "observational" if phases[0] == "4A" else "development"


def robustness(r: Reader) -> dict:
    words = r.yaml("report/register_text.yaml")
    rows = []
    for c in r.table(P7 + "conclusions.csv"):
        text = words[c["conclusion"]]
        phases = str(c["phase"]).split(", ")
        rows.append(
            {
                "id": c["conclusion"], "phases": phases, "text": c["text"], "threshold": c["threshold"],
                "classification": c["classification"], "reason": c["reason"], "scenarios": c["scenarios"],
                "planned": c["planned_scenarios"], "not_counted": c["not_counted"], "lowest": c["lowest"],
                "highest": c["highest"], "checks": c["checks"].split(),
                "assumptions": c["assumptions"].split("; "),
                "evidence": _family(phases, text["kind"]), "kind": _plain(text["kind"]),
                "original": _plain(text["evidence"]), "reading": _plain(text["reading"]),
                "limits": _plain(text["limits"]), "confirmatory": "C1" in phases,
                "reports": [REPORTS[p] for p in phases] + ["docs/PHASE_7_REPORT"],
            }
        )  # fmt: skip
    return {"evidence": "sensitivity", "conclusions": rows}


def robustness_evidence(r: Reader) -> dict:
    rows = r.table(P7 + "conclusion_evidence.csv")
    out: dict[str, list] = {}
    for row in rows:
        out.setdefault(row["conclusion"], []).append([v for k, v in row.items() if k != "conclusion"])
    return {"evidence": "sensitivity", "columns": [k for k in rows[0] if k != "conclusion"], "rows": out}


def _markdown_table(text: str, heading: str) -> list[list[str]]:
    """Cells of the first table below a heading, without its header row."""
    part = text.split(f"### {heading}\n", 1)
    if len(part) != 2:
        raise DashboardError(f"the audit has no section {heading}")
    lines = []
    for line in part[1].splitlines():
        if line.startswith("|"):
            lines.append([_plain(cell) for cell in line.strip("|").split("|")])
        elif lines:
            break
    return lines[2:]


def _search(pattern: str, text: str) -> list[int]:
    if (m := re.search(pattern, text)) is None:
        raise DashboardError(f"the audit no longer says: {pattern}")
    return [int(g.replace(",", "")) for g in m.groups()]


def _level(text: str) -> str:
    """Status of one rebuild, from the first words of its cell."""
    if text.startswith("Not rebuilt"):
        return "not rebuilt"
    if text.startswith("Untested"):
        return "untested"
    if text.startswith("Exact"):
        return "exact"
    if "outside" in text:
        return "outside"
    if "statistical" in text:
        return "statistical"
    if "numerical" in text:
        return "numerical"
    raise DashboardError(f"unknown status: {text}")


def methods(r: Reader) -> dict:
    audit = r.text(AUDIT)
    inside, compared, tables, outside = _search(
        r"On Windows, ([\d,]+) of ([\d,]+) compared cells \((\d+) tables\) are within "
        r"the limits, and (\d+) are not",
        audit,
    )
    if compared - inside != outside:
        raise DashboardError("the audit's cell counts do not add up")
    phase2 = _search(r"Phase 2: (\d+) of ([\d,]+) cells", audit)
    phase4b = _search(r"Phase 4B: (\d+) of ([\d,]+) cells, in (\d+) of (\d+) tables", audit)
    detail = [
        {"table": "simulation_recovery.csv", "phase": "2", "column": a, "cells": int(b), "difference": c}
        for a, b, c in _markdown_table(audit, "Cells outside tolerance on Windows")
    ]
    second = audit.split("**Phase 4B: 24", 1)[1]
    lines = [x for x in second.splitlines() if x.startswith("| `")]
    for line in lines:
        table, cells, difference = (_plain(c).replace("`", "") for c in line.strip("|").split("|"))
        file, _, column = table.partition(", ")
        detail.append(
            {"table": file, "phase": "4B", "column": column, "cells": int(cells), "difference": difference}
        )
    if sum(d["cells"] for d in detail) != outside or phase2[0] + phase4b[0] != outside:
        raise DashboardError("the listed cells do not add up to the total outside the limits")
    rebuilds = []
    for phase, files, linux, windows in _markdown_table(audit, "Full rebuilds of results"):
        rebuilds.append(
            {
                "phase": phase, "files": number(files), "linux": linux, "linux_level": _level(linux),
                "windows": windows, "windows_level": _level(windows),
            }
        )  # fmt: skip
    datasets = r.yaml("config/datasets.yaml")
    datasets = datasets.get("datasets", datasets)
    flow = r.table("results/cohort_flow.csv", "cohort", "step", "rule", "patients", "eyes", "exams")
    return {
        "evidence": "design",
        "counts": r.table("results/counts.csv"),
        "flow": [f | {"rule": _micro(f["rule"])} for f in flow],
        "partitions": r.table("results/partition_counts.csv"),
        "datasets": {
            k: {f: str(v[f]) for f in ("title", "version", "data_license", "is_synthetic") if f in v}
            for k, v in datasets.items()
            if isinstance(v, dict) and "title" in v
        },
        "reproduction": {
            "compared": compared, "inside": inside, "outside": outside, "tables": tables,
            "rebuilds": rebuilds, "outside_detail": detail,
        },
    }  # fmt: skip


def documents(r: Reader) -> dict:
    rows = []
    for entry in r.yaml(WORDS)["documents"]:
        files = []
        for ending in entry["endings"]:
            path = f"{entry['stem']}.{ending}"
            content = (r.root / path).read_bytes()
            files.append({"path": path, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
        rows.append(
            {"id": entry["stem"], **{k: entry[k] for k in ("group", "title", "purpose")}, "files": files}
        )
    return {"evidence": "design", "documents": rows}


MAKERS = {
    "claims.json": claims, "confirmatory.json": confirmatory, "forecasting.json": forecasting,
    "biomarker.json": biomarker, "joint.json": joint, "trials.json": trials, "trial_power.json": trial_power,
    "trial_stress.json": trial_stress, "robustness.json": robustness,
    "robustness_evidence.json": robustness_evidence, "methods.json": methods, "documents.json": documents,
}  # fmt: skip


def _dump(data, indent=None) -> bytes:
    separators = None if indent else (",", ":")
    text = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=indent, separators=separators)
    return (text + "\n").encode()


def export(root: Path) -> dict[str, bytes]:
    """All files of the site's data folder, by name."""
    files, used, listing = {}, set(), {}
    for name, make in MAKERS.items():
        reader = Reader(root, name)
        data = make(reader)
        if left := {*SOURCES[name]} - reader.used:
            raise DashboardError(f"{name}: listed but not read: {sorted(left)}")
        files[name] = _dump({"sources": sorted(reader.used), **data})
        used |= reader.used
        listing[name] = {
            "sha256": hashlib.sha256(files[name]).hexdigest(),
            "bytes": len(files[name]),
            "sources": sorted(reader.used),
        }
    manifest = {
        "note": "Aggregate results only. Made by `ophthastat dashboard` from the files listed here.",
        "files": listing,
        "sources": {s: hashlib.sha256((root / s).read_bytes()).hexdigest() for s in sorted(used)},
    }
    files["manifest.json"] = _dump(manifest, indent=1)
    return files


def build(root: Path) -> Path:
    folder = root / OUT
    folder.mkdir(parents=True, exist_ok=True)
    files = export(root)
    for old in folder.glob("*.json"):
        if old.name not in files:
            old.unlink()
    for name, content in files.items():
        (folder / name).write_bytes(content)
    return folder


def check(root: Path) -> list[str]:
    """Differences between the committed data and a new export."""
    folder, files = root / OUT, export(root)
    problems = [f"{n}: missing or different" for n, c in files.items() if not _same(folder / n, c)]
    return problems + [f"{p.name}: not made by the export" for p in folder.iterdir() if p.name not in files]


def _same(path: Path, content: bytes) -> bool:
    return path.is_file() and path.read_bytes() == content
