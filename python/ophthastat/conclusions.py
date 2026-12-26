"""One label for every earlier conclusion, from the tables of this phase and rules fixed before them.

Robust: the reading is the same in every counted scenario. Sensitive: its direction or practical size
depends on the scenario. Reversed: the estimate changes sign, or a stated property fails, everywhere or
under a planned scenario. Unresolved: a needed check can't be done or judged. The specification has the
full rules, including why a wide interval never earns "robust".
"""

import numpy as np
import pandas as pd

ORDER = ["robust", "sensitive", "reversed", "unresolved"]
MEASURES = {
    "P2-slope": "Mean slope (dB/year)",
    "P2-gain-m0": "MAE gain over M0 (dB)",
    "P2-gain-m1": "MAE gain over M1 (dB)",
    "P3-h2": "CRPS gain of M4 over M3 (dB)",
    "P5-h3": "R2 of H3",
}
NOISE_CHECKS = {
    "level": "R4, level noise",
    "heavy_tails": "R4, heavy tails noise",
    "same_day": "R4, same day noise",
    "serial": "R4, serial noise",
}


class Evidence:
    """Collects rows: one scenario of one conclusion each."""

    def __init__(self, tables, accepted, settings):
        self.t, self.accepted, self.settings, self.rows = tables, accepted, settings, []

    def add(
        self,
        conclusion,
        check,
        scenario,
        status="sap",
        estimate=np.nan,
        low=np.nan,
        high=np.nan,
        holds=None,
        counts=True,
        note="",
    ):
        self.rows.append(
            {
                "conclusion": conclusion,
                "check": check,
                "scenario": scenario,
                "status": status,
                "estimate": estimate,
                "low": low,
                "high": high,
                "holds": holds,
                "counts": counts,
                "note": note,
            }
        )

    def interval(self, conclusion, check, scenario, row, status="sap", **more):
        self.add(
            conclusion,
            check,
            scenario,
            status,
            row["estimate"],
            row.get("low", np.nan),
            row.get("high", np.nan),
            **more,
        )


def _validated(v, check, method="right noise model") -> bool:
    d = v[(v.check == check) & (v.method == method)]
    return bool(len(d)) and d.verdict.iloc[0] == "recovered"


# Development checks -----------------------------------------------------------------------------------


def longitudinal(e: Evidence):
    """R1 to R6 for the mean slope, H1, H2 and H3."""
    v = e.t("validation")
    for r in e.t("r5_cohorts").to_dict("records"):
        for k, measure in MEASURES.items():
            if r["measure"] == measure:
                e.interval(k, "main" if r["variant"] == "main" else "R5", r["name"], r, r["status"])
                if k == "P5-h3" and r["variant"] in ("cutoff_4", "cutoff_6"):
                    e.interval("P5-damaged", "R5", r["name"], r, r["status"])
    for r in e.t("r6_one_eye").to_dict("records"):
        for k, measure in MEASURES.items():
            if r["measure"] == measure:
                e.interval(k, "R6", f"One random eye, mean of {r['draws']} draws", r)
    ok = _validated(v, "R1, unrecorded values shifted by 0 dB", "imputed with a shift of 0 dB")
    ok &= _validated(v, "R1, unrecorded values shifted by -0.5 dB", "imputed with a shift of -0.5 dB")
    for r in e.t("r1_slopes").to_dict("records"):
        planned = r["status"] == "sap"
        e.interval(
            "P2-slope",
            "R1",
            f"Unrecorded values, {r['kind']} {r['value']:g}, to year {r['horizon_years']:g}",
            r,
            r["status"],
            counts=ok and (planned or r["kind"] == "drift"),
            note="" if planned or r["kind"] == "drift" else "beyond the plan, to find the tipping point",
        )
    for r in e.t("r1_forecasts").to_dict("records"):
        if r["kind"] != "shift":
            continue
        planned = r["value"] in e.settings["r1"]["shifts_db"]
        k = "P2-gain-m0" if "M0" in r["measure"] else "P2-gain-m1"
        e.interval(
            k,
            "R1",
            f"Eyes without a target follow {r['centre']}, shifted {r['value']:g} dB",
            r,
            "sap" if planned else "extension",
            counts=planned,
            note="" if planned else "beyond the plan, to find the tipping point",
        )
    e.add(
        "P3-h2",
        "R1",
        "Unrecorded targets shifted",
        counts=True,
        note="needs M4 refitted; only a tipping point was computed",
    )
    e.add(
        "P3-h2",
        "R4",
        "Other noise models",
        counts=True,
        note="needs M4 refitted with a validated noise model",
    )
    for r in e.t("r1_risk").to_dict("records"):
        if r["kind"] == "assumed":
            e.interval(
                "P5-h3",
                "R1",
                f"Eyes without a later slope: strength {r['strength']:g}, shift {r['value']:g}",
                r,
                "extension",
            )
    for r in e.t("r2_patterns").to_dict("records"):
        e.interval(
            "P2-slope",
            "R2",
            f"{r['analysis']}: {r['group']}",
            r,
            counts="minus" not in r["group"],
            note="a difference between groups, not a mean slope" if "minus" in r["group"] else "",
        )
    names = {
        "MAE gain over M0 (dB)": "P2-gain-m0",
        "MAE gain over M1 (dB)": "P2-gain-m1",
        "CRPS gain of M4 over M3 (dB)": "P3-h2",
    }
    for r in e.t("r2_within").to_dict("records"):
        if r["measure"] in names:
            e.interval(names[r["measure"]], "R2", f"Total follow-up {r['group']}", r)
        elif r["group"] in ("first half", "second half"):
            e.interval("P2-slope", "R2", f"{r['analysis']}: {r['group']}", r)
        elif "reliability" in r["measure"] and r["group"].startswith("0 "):
            e.add(
                "P2-reliability",
                "R2",
                f"Total follow-up {r['group']}",
                "sap",
                r["estimate"],
                r["low"],
                r["high"],
                r["estimate"] < 0.5,
            )
    for r in e.t("r3_slopes").query("weights == 'weighted'").to_dict("records"):
        name = f"{r['analysis']}, {r['weights']}"
        good = _validated(v, "R3, visits follow the last recorded values, moderate link", name)
        e.interval(
            "P2-slope",
            "R3",
            f"{name}, {r['predictors']} predictors, weights cut at {r['truncation']}",
            r,
            "sap" if r["predictors"] == "plan" else "extension",
            counts=good,
            note="" if good else "did not recover the known slope on invented data",
        )
    for r in e.t("r3_visit_model").to_dict("records"):
        if r["term"] == "last_change":  # positive: sooner after a fall
            e.add(
                "P2-timing",
                "R3",
                f"{r['predictors']} predictors, log hazard ratio per 5 dB of fall",
                "sap" if r["predictors"] == "plan" else "extension",
                -r["log_hazard_ratio"],
                -np.log(r["hazard_ratio_high"]),
                -np.log(r["hazard_ratio_low"]),
            )
    good = _validated(v, "R3, return depends on a recorded value", "weighted")
    names |= {"Mean slope within eyes (dB/year)": "P2-slope"}
    for r in e.t("r3_returners").to_dict("records"):
        if r["weights"] == "weighted":
            e.interval(
                names[r["measure"]],
                "R3",
                "Weighted for having a target or enough exams",
                r,
                counts=good,
                note="" if good else "weighting did not recover the known value on invented data",
            )


def noise(e: Evidence):
    v = e.t("validation")
    d = e.t("r4_noise")
    base = d[(d.noise == "constant") & (d.measure == "Mean slope (dB/year)")].estimate.iloc[0]
    for r in d.to_dict("records"):
        good = r["noise"] in ("constant", "level_and_same_day") or _validated(v, NOISE_CHECKS[r["noise"]])
        label = f"{r['noise'].replace('_', ' ')} noise"
        for k in ("P2-slope", "P2-gain-m0", "P2-gain-m1"):
            if r["measure"] == MEASURES[k]:
                e.interval(
                    k,
                    "R4",
                    label,
                    r,
                    r["status"],
                    counts=good and r["noise"] != "level_and_same_day",
                    note="" if good else "slope not recovered on invented data",
                )
        if r["measure"].startswith("Median reliability"):
            e.add("P2-reliability", "R4", label, r["status"], r["estimate"], holds=r["estimate"] < 0.5)
        if r["measure"] == MEASURES["P2-slope"] and r["noise"] != "constant":
            e.add(
                "P3-size",
                "R4",
                f"M3 with {label}",
                r["status"],
                r["estimate"],
                r["low"],
                r["high"],
                abs(r["estimate"] / base - 1) <= 0.2,
            )
    p = pd.read_csv(e.accepted / "phase3/parameters.csv")
    for model in ("M4", "M5"):
        x = float(p[(p.model == model) & (p["quantity"] == "rate")]["mean"].iloc[0])
        e.add(
            "P3-size",
            "cited",
            f"{model} (Phase 3)",
            "sap",
            x,
            holds=abs(x / base - 1) <= 0.2,
            counts=model == "M4",
            note="" if model == "M4" else "M5 is not a validated model",
        )
    for r in e.t("r4_slope_shapes").to_dict("records"):
        if r["measure"] == "skewness" and r["world"].startswith("normal slopes"):
            inside = r["low"] <= r["observed"] <= r["high"]
            planned = any(k in r["world"] for k in ("constant", "level noise", "heavy"))
            e.add(
                "P3-skew",
                "R4",
                r["world"],
                "sap" if planned else "extension",
                r["simulated"],
                r["low"],
                r["high"],
                not inside,
                note=f"observed {r['observed']:.2f}",
            )


def rnfl(e: Evidence):
    names = {"beta_star": "P4-beta-star", "b3": "P4-b3", "later": "P4-later"}
    for r in e.t("rnfl_intervals").to_dict("records"):
        e.interval(
            names[r["estimand"]],
            "main" if r["interval"] == "as reported" else "rnfl",
            f"Interval {r['interval']}",
            r,
            "sap" if r["interval"] == "as reported" else "extension",
        )
    for r in e.t("rnfl_checks").to_dict("records"):
        e.interval(names[r["estimand"]], r["check"], r["case"], r, r["status"])
    ok = e.t("rnfl_simex_validation").set_index(["estimand", "error_sd_um"])
    for r in e.t("rnfl_simex").to_dict("records"):
        near = ok.loc[r["estimand"]].reset_index()
        near = near.iloc[(near.error_sd_um - r["error_sd_um"]).abs().argmin()]
        good = abs(near.corrected_bias) <= max(3 * near.corrected_bias_mcse, 0.2 * abs(near.truth))
        e.add(
            names[r["estimand"]],
            "rnfl",
            f"Corrected for an assumed RNFL error of {r['error_sd_um']:g} um",
            "extension",
            r["corrected"],
            r["low"],
            r["high"],
            counts=bool(good),
            note="" if good else "correction did not recover the truth on invented data",
        )
    for r in e.t("rnfl_link").to_dict("records"):
        inside = r["gamma_low"] <= r["gamma_per_year"] <= r["gamma_high"]
        e.add(
            "P4-beta-star",
            "rnfl",
            f"Link of level and change set to {r['gamma_per_year']:g} per year",
            "extension",
            r["estimate"],
            r["low"],
            r["high"],
            counts=bool(inside),
            note="" if inside else "outside the 95% interval of the link",
        )


def risk(e: Evidence):
    for r in e.t("risk_errors").to_dict("records"):
        if r["analysis"] == "baseline MTD -4 dB or worse":
            e.interval("P5-damaged", "risk", r["analysis"], r, "extension")
        elif r["analysis"].startswith(("slopes winsorised", "later follow-up")):
            e.interval("P5-h3", "risk", r["analysis"], r, "extension")
        elif r["analysis"].startswith("without"):
            e.interval(
                "P5-h3",
                "risk",
                r["analysis"],
                r,
                "extension",
                counts=False,
                note="patients removed by their outcome",
            )
    for r in e.t("risk_intervals_synthetic").to_dict("records"):
        if r["interval"] == "model" and r["term"] == "mtd" and "noise_grows" in r["scenario"]:
            e.add(
                "P5-intervals",
                "risk",
                r["scenario"],
                "extension",
                r["coverage"],
                holds=r["coverage"] < 0.925,
                note="coverage of the 95% interval for baseline MTD",
            )


# Simulated trials ------------------------------------------------------------------------------------------


def trials(e: Evidence):
    low, high = e.settings["trials"]["type_i_band"]
    d = e.t("trial_dropout")
    null = d[d.effect == 0]
    best = pd.concat([null[null.purpose == "recheck"], null[null.purpose == "type_i"]]).drop_duplicates(
        ["pattern", "method", "delta_control", "delta_treated"]
    )
    for r in best.to_dict("records"):
        inside = low <= r["rejected_share"] <= high
        row = dict(
            status="sap",
            estimate=r["rejected_share"],
            low=r["low"],
            high=r["high"],
            note="false positive rate",
        )
        if r["method"] == "mixed" and r["pattern"] in ("latent_10_30", "latent_strong", "latent_opposed"):
            e.add("P6B-mixed-error", "trials", r["pattern"], holds=r["rejected_share"] > high, **row)
        if r["method"] == "two_stage":
            e.add("P6B-two-stage", "trials", r["pattern"], holds=inside, **row)
    for r in d[(d.effect > 0) & (d.method == "mixed")].to_dict("records"):
        if "latent" in r["pattern"]:
            e.add(
                "P6B-bias",
                "trials",
                r["pattern"],
                "sap",
                r["bias_percent"],
                holds=r["bias"] < -3 * r["estimate_mcse"],
                note="bias in percent",
            )
    for r in e.t("trial_endpoints").to_dict("records"):
        if r["endpoint"] == "RNFL" and r["missing"] != "base" and r["method"] in ("mixed", "two_stage"):
            e.add(
                "P6B-endpoint",
                "trials",
                f"{r['missing']}, {r['method'].replace('_', '-')}, silent endpoint",
                "sap",
                r["rejected_share"],
                r["low"],
                r["high"],
                r["rejected_share"] > high,
                counts=r["method"] == "mixed",
                note="false positive rate of the endpoint's own test",
            )
    sizes = pd.read_csv(e.accepted / "phase6b/uncertainty_sources.csv")
    for r in sizes[(sizes.design == "none") & (sizes.target_power == 0.8)].to_dict("records"):
        for end in ("low", "high"):
            e.add(
                "P6A-size",
                "cited",
                f"{r['source']}, {end} end",
                "sap",
                r[end],
                holds=abs(r[end] / 455 - 1) <= 0.25,
                note="patients per arm",
            )
    s = pd.read_csv(e.accepted / "phase6b/schedules.csv")
    for key, p in s.groupby(["population", "missing", "course"], sort=False):
        e.add(
            "P6A-clustered",
            "cited",
            ", ".join(key),
            "sap",
            p.ratio.max(),
            holds=bool((p.verdict != "harmful").all()),
            note="largest ratio of patients, clustered over even exams",
        )
    for r in e.t("enrichment_calibration").to_dict("records"):
        if r["accuracy"].startswith(("break-even", "hypothetical")):
            continue
        label = f"{r['accuracy']}, reliability {r['reliability']:g}, best {r['fraction']:.0%}, "
        label += f"{r['slopes']} slopes"
        if "constant" in r["accuracy"]:
            e.add(
                "P6B-constant",
                "enrichment",
                label,
                "extension",
                r["randomised_ratio"],
                holds=r["randomised_ratio"] >= 0.99,
                note="ratio of patients",
            )
            continue
        planned = "sap" if r["reliability"] == 0.454 else "extension"
        e.add(
            "P6B-fewer",
            "enrichment",
            label,
            planned,
            r["randomised_ratio"],
            holds=r["randomised_ratio"] < 0.95,
            note="ratio of patients",
        )
        e.add(
            "P6B-exams",
            "enrichment",
            label,
            planned,
            r["exams_ratio"],
            holds=r["exams_ratio"] >= 1,
            note="ratio of exams",
        )
    g = e.t("gap")
    g = g[(g.analysis == "separate_baseline") & g.null & (g.serial_share > 0)]
    for r in g.to_dict("records"):
        real = abs(r["control_rate_bias_percent"]) > max(2, 3 * r["bias_percent_mcse"])
        noise_sd = "" if np.isnan(r["noise_sd"]) else f", noise SD {r['noise_sd']:g}"
        e.add(
            "P6B-gap",
            "gap",
            f"{r['strategy']}, {r['months']} months, {r['serial_share']:.0%} persistent "
            f"over {r['serial_years']:g} years{noise_sd}",
            "extension",
            r["control_rate_bias_percent"],
            holds=bool(real),
            note="bias of the controls' rate in percent",
        )


# Rules --------------------------------------------------------------------------------------------


def classify(kind: str, threshold, rows: pd.DataFrame) -> tuple[str, str]:
    """The label and its reason. Only rows that count are used."""
    d = rows[rows.counts]
    if d.empty:
        return "unresolved", "no check of this conclusion could be used"
    if kind == "statement":
        yes = d.holds.astype(bool)
        if yes.all():
            only = len(d) == 1
            return "robust", "holds in the only scenario" if only else f"holds in all {len(d)} scenarios"
        if not yes.any():
            return "reversed", f"fails in all {len(d)} scenarios"
        return "sensitive", f"holds in {yes.sum()} of {len(d)} scenarios"
    missing = d.estimate.isna()
    d, gaps = d[~missing], int(missing.sum())
    x = d.estimate
    if kind in ("gain", "decline"):
        sign = 1 if kind == "gain" else -1
        wrong = sign * x <= 0
        if wrong.any():
            planned = int((wrong & (d.status == "sap")).sum())
            word = "reversed" if planned else "sensitive"
            return word, f"the sign changes in {wrong.sum()} of {len(d)} scenarios, {planned} of them planned"
        if gaps:
            return "unresolved", f"same sign in {len(d)} scenarios, but {gaps} needed checks can't be done"
        edge = d.low if kind == "gain" else -d.high
        open_ = int((edge.fillna(-1) <= 0).sum())
        small = int((x < threshold).sum()) if threshold else 0
        if small or open_:
            parts = [f"below {threshold:g} in {small}"] if small else []
            parts += [f"interval includes zero in {open_}"] if open_ else []
            return "sensitive", f"same sign in all {len(d)} scenarios; {' and '.join(parts)}"
        return "robust", f"same sign, size and interval above zero in all {len(d)} scenarios"
    # not_shown: a useful gain was not demonstrated
    if (d.low > threshold).any():
        return "reversed", f"a useful gain is shown in {int((d.low > threshold).sum())} of {len(d)} scenarios"
    if (x >= threshold).any():
        return (
            "sensitive",
            f"the estimate reaches {threshold:g} in {int((x >= threshold).sum())} of {len(d)} scenarios",
        )
    unclear = int((d.high.fillna(np.inf) >= threshold).sum())
    if gaps or unclear:
        why = [f"a useful gain can't be excluded in {unclear} of {len(d)} scenarios"] if unclear else []
        why += [f"{gaps} needed checks can't be done"] if gaps else []
        return "unresolved", "; ".join(why)
    return "robust", f"a useful gain is excluded in all {len(d)} scenarios"


def register(folder, accepted, settings) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evidence rows and one line per conclusion of Phases 2 to 6B."""
    e = Evidence(lambda name: pd.read_csv(folder / f"{name}.csv"), accepted, settings)
    for part in (longitudinal, noise, rnfl, risk, trials):
        part(e)
    rows, table = pd.DataFrame(e.rows), []
    unknown = set(rows.conclusion) - set(settings["conclusions"])
    if unknown:
        raise ValueError(f"evidence for unknown conclusions: {unknown}")
    for key, c in settings["conclusions"].items():
        own = rows[rows.conclusion == key]
        label, reason = classify(c["kind"], c.get("threshold"), own)
        used = own[own.counts & own.estimate.notna()]
        table.append(
            {
                "conclusion": key,
                "phase": c["phase"],
                "kind": c["kind"],
                "text": c["text"],
                "threshold": c.get("threshold"),
                "classification": label,
                "reason": reason,
                "scenarios": int(own.counts.sum()),
                "planned_scenarios": int((own.counts & (own.status == "sap")).sum()),
                "not_counted": int((~own.counts).sum()),
                "lowest": used.estimate.min(),
                "highest": used.estimate.max(),
                "checks": " ".join(sorted(own.check.unique())),
                "assumptions": "; ".join(c["assumes"]),
            }
        )
    return rows, pd.DataFrame(table)
