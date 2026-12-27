# ruff: noqa: E501 - tables of labels, one row per line
"""Figures of the final manuscript and supplement, drawn from committed aggregate tables only.

Each figure carries a line that names its kind of evidence. Nothing is fitted or simulated here.
"""

import json

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import NAMES
from .phase4a_figures import GREEN
from .report_figures import WIDTH, _axis, _box, _note

REAL = "REAL DATA"
SIMULATED = "SIMULATED TRIALS, HYPOTHETICAL EFFECT"
MADE = "SYNTHETIC DATA, NOT CLINICAL EVIDENCE"
DASH = (0, (4, 3))
CLEAR = {"facecolor": "white", "edgecolor": "none", "pad": 0.8}  # keeps a value readable on a line


def _tag(fig, text):
    fig.suptitle(text, x=0.005, ha="left", fontsize=8, fontweight="bold", color=INK)


def _line(ax, y, r, color, mark="o", names=("estimate", "low", "high"), size=6.5):
    middle, low, high = (r[n] for n in names)
    ax.hlines(y, low, high, color=color, linewidth=2)
    ax.plot(middle, y, mark, color=color, markersize=size, markeredgecolor="white", markeredgewidth=0.8)


def _rows(ax, labels, pad=0.6):
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 1 + pad, -pad)


def _text(value, places=3):
    return f"{value:.{places}f}".replace("-", "\u2212")


def cohorts(t):
    """1. Where every analysed person comes from, and which part stayed closed until the end."""
    flow = t("cohort_flow").set_index(["cohort", "step"])
    parts = t("partition_counts").set_index(["cohort", "partition"])
    counts = t("counts").set_index("dataset")
    grape = flow.loc[("grape_association", 2)]
    synthetic = t("phase4b/dataset").set_index("quantity")["value"]
    fig, ax = plt.subplots(figsize=(WIDTH, 5.5), layout="constrained")
    ax.set(xlim=(-0.05, 9.25), ylim=(0.15, 7.2))
    ax.axis("off")
    heads = (
        (0, 5.05, BLUE, "REAL DATA: UWHVF"),
        (5.3, 1.85, ORANGE, "REAL DATA: GRAPE"),
        (7.3, 1.9, GREEN, "NO PATIENTS"),
    )
    for x, w, color, name in heads:
        ax.text(x + 0.02, 7.12, name, fontsize=8.6, fontweight="bold", color=INK, va="top")
        ax.plot([x, x + w], [6.78, 6.78], color=color, linewidth=3, solid_capstyle="butt")
    all_, unique, severe = flow.loc[("rate", 0)], flow.loc[("rate", 1)], flow.loc[("rate", 6)]
    _box(ax, 0, 5.65, 5.05, 0.98, "Source",
         [f"{all_.patients:,} record numbers, {all_.eyes:,} eyes, {all_.exams:,} exams",
          f"{all_.patients - unique.patients} record numbers of suspected repeated people left out"], BLUE)  # fmt: skip
    _box(ax, 0, 4.25, 5.05, 1.0, "Eligible",
         ["Adults; at least 2 fields; mean baseline MTD \u22122 dB or worse",
          f"{severe.patients:,} record numbers, {severe.eyes:,} eyes"], BLUE)  # fmt: skip
    for x, part, name in ((0, "development", "Development, 70%"), (2.6, "protected", "Protected, 30%")):
        rows = [parts.loc[(c, part)] for c in ("rate", "forecast", "risk")]
        lines = [f"{label}: {r.patients:,} ({r.eyes:,} eyes)" for label, r in
                 zip(("Rate", "Forecast", "Later slope"), rows, strict=True)]  # fmt: skip
        use = "All model building and checks" if part == "development" else "Scored once, for H1 to H3"
        _box(ax, x, 2.2, 2.45, 1.6, name, [*lines, use], BLUE if part == "development" else INK)
    _box(ax, 5.3, 5.65, 1.85, 0.98, "Source", [f"{counts.loc['grape'].patients} patients", f"{counts.loc['grape'].eyes} eyes"], ORANGE)  # fmt: skip
    _box(ax, 5.3, 4.25, 1.85, 1.0, "Eligible", ["Open angle, RNFL", f"{grape.patients} patients"], ORANGE)
    _box(ax, 5.3, 2.2, 1.85, 1.6, "Association", [f"{grape.eyes} eyes", f"{grape.exams:,} exams", "RNFL measured", "once per eye"], ORANGE)  # fmt: skip
    _box(ax, 7.3, 5.65, 1.9, 0.98, "Known truth", ["Set by the", "simulation"], GREEN)
    _box(ax, 7.3, 4.25, 1.9, 1.0, "LEI-SFD", [f"{synthetic['People']:.0f} synthetic", "people"], GREEN)
    _box(ax, 7.3, 2.2, 1.9, 1.6, "Simulations", ["Estimator checks", "Joint models", "Trials with an", "assumed effect"], GREEN)  # fmt: skip
    arrows = [(2.52, 5.65, 2.52, 5.25), (1.22, 4.25, 1.22, 3.8), (3.82, 4.25, 3.82, 3.8),
              (6.22, 5.65, 6.22, 5.25), (6.22, 4.25, 6.22, 3.8), (8.25, 5.65, 8.25, 5.25), (8.25, 4.25, 8.25, 3.8)]  # fmt: skip
    for x0, y0, x1, y1 in arrows:
        ax.add_patch(FancyArrowPatch((x0, y0 - 0.02), (x1, y1 + 0.02), arrowstyle="-|>", mutation_scale=10, color=MUTED))  # fmt: skip
    ends = [
        (0, 2.45, "Internal results", ["Not confirmatory"], BLUE),
        (2.6, 2.45, "Confirmatory results", ["H1, H2, H3"], INK),
        (5.3, 1.85, "Observational", ["Not causal"], ORANGE),
        (7.3, 1.9, "Synthetic", ["Not clinical"], GREEN),
    ]
    for x, w, head, lines, color in ends:
        _box(ax, x, 0.9, w, 0.85, head, lines, color)
        ax.add_patch(FancyArrowPatch((x + w / 2, 2.18), (x + w / 2, 1.77), arrowstyle="-|>", mutation_scale=10, color=MUTED))  # fmt: skip
    ax.text(0, 0.45, "Counts are record numbers or patients. UWHVF diagnoses and treatments were not recorded.",
            fontsize=8.3, color=INK, va="center")  # fmt: skip
    return fig


def forecasting(t):
    """2. Development cross-validation: errors of five models and what M3 gains over each."""
    d = t("phase2/cv_performance").query("task == 'min3' and use == 'own_eye'").set_index("model")
    g = t("phase2/cv_differences").query("task == 'min3' and model == 'M3 own_eye' and loss == 'MAE'")
    g = g.assign(name=g.comparator.str[:2]).set_index("name")
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 3.0), layout="constrained", width_ratios=[1.15, 1])
    order = ["M0", "M1", "M2", "M3", "M7"]
    for i, m in enumerate(order):
        r = d.loc[m]
        _line(a, i, r, BLUE if m == "M3" else MUTED, names=("mae", "mae_low", "mae_high"))
        _note(a, f"{r.mae:.2f}", r.mae, i, 0, 6, ha="center", va="bottom")
    _rows(a, [NAMES[m] for m in order])
    a.set_xlim(1.4, 2.6)
    _axis(a, "Error of each model", "mean absolute error (dB), lower is better")
    others = ["M0", "M1", "M2", "M7"]
    for i, m in enumerate(others):
        r = g.loc[m]
        _line(b, i, r, BLUE, names=("gain", "gain_low", "gain_high"))
        _note(b, _text(r.gain), max(r.gain_high, 0.1), i, 6)
    b.axvline(0, color=INK, linewidth=0.9)
    b.axvline(0.1, color=ORANGE, linewidth=1.4, linestyle=DASH)
    _note(b, "dashed: 0.10 dB\npractical threshold", 0.1, 2.5, 30)
    _rows(b, [f"over {m}" for m in others])
    b.set_xlim(-0.05, 1.05)
    _axis(b, "Gain of M3", "reduction in error (dB)")
    _tag(fig, f"{REAL}, UWHVF DEVELOPMENT PATIENTS. INTERNAL, NOT CONFIRMATORY")
    return fig


def confirmatory(t):
    """3. The three protected hypotheses against their practical thresholds."""
    h1, h2, h3 = t.json("confirmatory/result.json")["hypotheses"]
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.9), layout="constrained", width_ratios=[1.25, 1, 1])
    names = ("gain", "gain_low", "gain_high")
    for i, r in enumerate(h1["comparisons"]):
        _line(axes[0], i, r, BLUE, names=names)
        _note(axes[0], _text(r["gain"]), r["gain"], i, 0, 7, ha="center", va="bottom", bbox=CLEAR)
    _rows(axes[0], ["over the mean\nof history (M0)", "over a line\nper eye (M1)"])
    axes[0].set_xlim(-0.1, 1.15)
    _axis(axes[0], "H1: supported", "gain in absolute error (dB)")
    _line(axes[1], 0, h2["comparisons"][0], ORANGE, names=names)
    _note(axes[1], _text(h2["comparisons"][0]["gain"]), h2["comparisons"][0]["gain"], 0, 0, 7, ha="center", va="bottom", bbox=CLEAR)  # fmt: skip
    _rows(axes[1], ["M4\nover M3"])
    axes[1].set_xlim(-0.04, 0.07)
    _axis(axes[1], "H2: not shown", "gain in CRPS (dB)")
    _line(axes[2], 0, h3["comparisons"][0], ORANGE, names=("r2", "r2_low", "r2_high"))
    _note(axes[2], _text(h3["comparisons"][0]["r2"]), h3["comparisons"][0]["r2"], 0, 0, 7, ha="center", va="bottom", bbox=CLEAR)  # fmt: skip
    _rows(axes[2], ["baseline\nmodel"])
    axes[2].set_xlim(-0.03, 0.13)
    _axis(axes[2], "H3: not shown", "R\u00b2 for later slopes")
    for ax, h in zip(axes, (h1, h2, h3), strict=True):
        ax.axvline(0, color=INK, linewidth=0.9)
        ax.axvline(h["threshold"], color=GREEN, linewidth=1.5, linestyle=DASH)
        decision = ax.get_title(loc="left")
        title = f"{decision}\nHolm p = {h['p_holm']:.4f}\ndashed: threshold {h['threshold']:.2f}"
        ax.set_title(title, fontsize=8.8, loc="left", color=INK, linespacing=1.35)
    _tag(fig, f"{REAL}, UWHVF PROTECTED PATIENTS. ONE CONFIRMATORY RUN")
    return fig


def rnfl(t):
    """4. RNFL: three estimands, the Bayesian versions, and the checks of the primary estimate."""
    e = t("phase4a/estimates").query("analysis == 'main' and predictor == 'rnfl'").set_index("estimand")
    b = t("phase3/grape_estimates").query("condition == 'main' and source == 'posterior'")
    b = b.set_index("quantity")
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 3.9), layout="constrained")
    shown = [("beta_star", "Equal true\nbaseline (\u03b2*)"), ("later", "Equal observed\nbaseline, later exams"),
             ("b3", "No baseline\nadjustment (\u03b23)")]  # fmt: skip
    for i, (key, _) in enumerate(shown):
        _line(left, i - 0.14, e.loc[key], BLUE)
        _line(left, i + 0.14, b.loc[key], ORANGE, "s", ("mean", "low", "high"))
        _note(left, _text(e.loc[key].estimate), e.loc[key].high, i - 0.14, 5)
    _rows(left, [name for _, name in shown])
    left.set_xlim(-0.08, 0.42)
    left.legend(
        *zip(*[(plt.Line2D([], [], color=c, marker=m, markeredgecolor="white"), n) for c, m, n in
               ((BLUE, "o", "patient bootstrap"), (ORANGE, "s", "Bayesian, same patients"))], strict=True),
        fontsize=8.3, frameon=False, labelcolor=INK, loc="upper center", bbox_to_anchor=(0.45, -0.17), ncols=2,
        handletextpad=0.4, columnspacing=1)  # fmt: skip
    _axis(left, "Three estimands")
    checks = t("phase7/rnfl_checks").query("estimand == 'beta_star'").set_index("case")
    simex = t("phase7/rnfl_simex").query("estimand == 'beta_star'").set_index("error_sd_um")
    wide = t("phase7/rnfl_intervals").query("estimand == 'beta_star' and interval != 'as reported'").iloc[0]
    rows = [("Reported", e.loc["beta_star"]), ("Interval widened", wide), ("Noise grows with damage", checks.loc["level"]),
            ("Heavy-tailed noise", checks.loc["heavy_tails"]), ("Noise that lasts", checks.loc["serial"]),
            ("Unrecorded exams imputed", checks.loc["shift 0 dB"]), ("Scan error 1.7 \u00b5m assumed", simex.loc[1.7]),
            ("Scan error 5 \u00b5m assumed", simex.loc[5.0]), ("One eye per patient", checks.loc["one random eye"])]  # fmt: skip
    for i, (name, r) in enumerate(rows):
        r = r.rename({"corrected": "estimate"})
        _line(right, i, r, BLUE if i == 0 else ORANGE if name.startswith("One") else MUTED)
    _rows(right, [n for n, _ in rows])
    right.set_xlim(-0.08, 0.42)
    _axis(right, "Checks of \u03b2*")
    for ax in (left, right):
        ax.axvline(0, color=INK, linewidth=0.9)
        ax.set_xlabel("dB/year per 10 \u00b5m thicker", fontsize=8.5, color=INK)
    _tag(fig, f"{REAL}, GRAPE. OBSERVATIONAL ASSOCIATION, NOT CAUSAL")
    return fig


def trial_size(t):
    """5. Power against size, and how little of the uncertainty comes from simulation."""
    p = t("phase6a/power").query("method == 'mixed'")
    s = t("phase6b/uncertainty_sources").query("design == 'none' and target_power == 0.8")
    s = s.set_index(s.source.str.split(" (", regex=False).str[0])
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 3.3), layout="constrained")
    lines = (("effect_50", "50% slowing", GREEN), ("visits_clustered_9_24", "30%, exams at both ends", ORANGE),
             ("base", "30% slowing", BLUE), ("noise_197", "30%, noise 1.97 dB", INK))  # fmt: skip
    for key, name, color in lines:
        d = p[p.scenario == key].sort_values("per_arm")
        a.plot(d.per_arm, 100 * d.power, "o-", color=color, linewidth=1.8, markersize=3.5, label=name)
    a.axhline(80, color=MUTED, linewidth=1, linestyle=DASH)
    a.set(xscale="log", ylim=(0, 102))
    ticks = [100, 200, 500, 1000, 2000]
    a.set_xticks(ticks, [f"{x:,}" for x in ticks])
    a.minorticks_off()
    _axis(a, "Power, mixed model", "patients per arm (log scale)", "power (%)")
    a.legend(fontsize=8, frameon=False, labelcolor=INK, loc="lower right", handlelength=1.3, borderpad=0)
    order = [("Monte Carlo", "Simulation error"), ("Inputs: treatment effect", "Assumed effect"),
             ("Inputs: trial population", "Assumed population"), ("Model", "Choice of model"),
             ("Inputs: all together", "All inputs together")]  # fmt: skip
    for i, (key, _) in enumerate(order):
        r = s.loc[key]
        b.hlines(i, r.low, r.high, color=BLUE if i == 0 else ORANGE, linewidth=5)
        _note(b, f"{r.low:,.0f} to {r.high:,.0f}", r.low, i, 0, 7, ha="left", va="bottom")
    _rows(b, [n for _, n in order])
    b.set(xscale="log", xlim=(200, 4000))
    ticks = [250, 500, 1000, 2000, 4000]
    b.set_xticks(ticks, [f"{x:,}" for x in ticks])
    b.minorticks_off()
    _axis(b, "What the size depends on", "patients per arm for 80% power (log scale)")
    _tag(fig, SIMULATED)
    return fig


def enrichment(t):
    """6. Patients randomized and all exams, relative to the trial without enrichment."""
    two = t("phase6b/two_field_screening").query("method == 'mixed' and target_power == 0.8")
    two = two.set_index("design")
    every = t("phase6b/efficiency").query("method == 'mixed' and target_power == 0.8").set_index("design")
    other = every.query(
        "population == 'literature' and effect == 'slowing_30'"
        " and missing == 'random_10' and schedule == 'even_9_24' and course == 'linear'"
    )
    plain = 2 * other.loc["none"].per_arm
    constant = 2 * every.loc["none/constant"].per_arm
    rows = [("Weak score, best 50%", two.loc["risk_weak_50"], "ratio_two_fields", BLUE),
            ("Weak score, best 25%", two.loc["risk_weak_25"], "ratio_two_fields", BLUE),
            ("Strong score (hypothetical), best 25%", two.loc["risk_strong_25"], "ratio_two_fields", GREEN),
            ("No information, best 25%", two.loc["risk_none_25"], "ratio_two_fields", ORANGE),
            ("Weak score, best 25%, same dB benefit", two.loc["risk_weak_25/constant"], "ratio_two_fields", ORANGE),
            ("Worst 25% of baseline MD", other.loc["severity_25"], "total_exams_completed_ratio", MUTED),
            ("12-month run-in, fastest 25%", other.loc["runin_12_25"], "total_exams_completed_ratio", MUTED)]  # fmt: skip
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 3.3), layout="constrained", sharey=True)
    for i, (name, r, exams, color) in enumerate(rows):
        base = constant if "same dB" in name else plain
        for ax, value in ((a, r.patients_randomised / base), (b, r[exams])):
            ax.hlines(i, 1, value, color=color, linewidth=2)
            ax.plot(value, i, "o", color=color, markersize=8, markeredgecolor="white")
            _note(ax, f"\u00d7{value:.2f}", max(value, 1), i, 8)
    for ax, title in ((a, "Patients randomized"), (b, "All exams, screening included")):
        ax.axvline(1, color=INK, linewidth=1)
        ax.set_xlim(0, 3.3)
        _rows(ax, [r[0] for r in rows])
        _axis(ax, title, "ratio to a trial without enrichment")
    _tag(fig, SIMULATED)
    return fig


PATTERNS = (
    ("none", "No dropout"),
    ("random_20", "At random"),
    ("random_10_30", "At random,\nmore on treatment"),
    ("observed_20", "After an observed loss,\nequal in both arms"),
    ("latent_20", "Linked to the true rate,\nequal in both arms"),
    ("latent_10_30", "Linked to the true rate,\nmore on treatment"),
    ("observed_10_30", "After an observed loss,\nmore on treatment"),
    ("latent_opposed", "Linked to the true rate,\nopposite in the arms"),
)


def dropout(t):
    """7. False positives and bias of two analyses under eight patterns of dropout."""
    d = t("phase7/trial_dropout")
    d = d[d.method.isin(["mixed", "two_stage"])]
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 4.3), layout="constrained", sharey=True)
    for method, color, mark, shift in (("mixed", BLUE, "o", -0.16), ("two_stage", ORANGE, "s", 0.16)):
        m = d[d.method == method]
        for i, (key, _) in enumerate(PATTERNS):
            null = m[(m.pattern == key) & m.purpose.isin(["type_i", "recheck"])].sort_values("replicates")
            error, bias = 100 * null.iloc[-1].rejected_share, None
            bias = m[(m.pattern == key) & (m.purpose == "estimation")].iloc[0].bias_percent
            for ax, value, start, form in ((a, error, 5, f"{error:.1f}%"), (b, bias, 0, f"{bias:+.0f}%")):
                ax.hlines(i + shift, start, value, color=color, linewidth=2)
                ax.plot(value, i + shift, mark, color=color, markersize=6, markeredgecolor="white")
                if abs(value - start) > (2 if ax is a else 8):
                    _note(ax, form.replace("-", "\u2212"), value, i + shift, 6 if value > start else -6,
                          ha="left" if value > start else "right")  # fmt: skip
    a.axvline(5, color=INK, linewidth=0.9)
    b.axvline(0, color=INK, linewidth=0.9)
    a.set_xlim(0, 54)
    b.set_xlim(-85, 75)
    for ax in (a, b):
        _rows(ax, [n for _, n in PATTERNS])
    _axis(a, "Inactive drug", "trials that find an effect (%)")
    _axis(b, "30% slowing", "bias of the estimated effect (%)")
    marks = [
        plt.Line2D([], [], color=c, marker=m, markeredgecolor="white")
        for c, m in ((BLUE, "o"), (ORANGE, "s"))
    ]
    fig.legend(marks, ["mixed model", "two-stage slopes"], loc="outside lower center", ncols=2, fontsize=8.5,
               frameon=False, labelcolor=INK)  # fmt: skip
    _tag(fig, SIMULATED)
    return fig


SHORT = {
    "P2-gain-m1": "M3 forecasts better than a line per eye",
    "P2-reliability": "Slopes from 2 to 3 years are mostly noise",
    "P5-intervals": "Risk-model intervals are too narrow if noise grows",
    "P6A-clustered": "Exams at both ends need no more patients",
    "P6B-constant": "No saving if the benefit is the same for all",
    "P6B-mixed-error": "Mixed model fails under some unequal dropout",
    "P6B-endpoint": "Multiplicity control cannot repair biased tests",
    "P3-skew": "True slopes are skewed towards fast loss",
    "P3-size": "The mean slope does not depend on the model",
    "P4-beta-star": "RNFL association at equal true baseline",
    "P4-later": "RNFL association on later exams",
    "P6A-size": "About 450 patients per arm",
    "P6B-fewer": "A weak score lowers the number randomized",
    "P6B-exams": "A weak score does not lower total exams",
    "P6B-two-stage": "Two-stage slopes keep their error rate",
    "P6B-bias": "Dropout linked to the true rate hides effects",
    "P6B-gap": "A separate baseline leaves regression to the mean",
    "P2-slope": "Mean MTD falls",
    "P2-timing": "Exams come sooner after a fall",
    "P2-gain-m0": "M3 forecasts better than the mean of history",
    "P4-b3": "RNFL without baseline adjustment is inconclusive",
    "P5-h3": "Baseline does not usefully predict later slopes",
    "P3-h2": "M4 was not shown to beat M3",
    "P5-damaged": "Prediction almost vanishes in damaged eyes",
}
LABELS = (
    ("robust", BLUE, "o"),
    ("sensitive", GREEN, "s"),
    ("reversed", ORANGE, "D"),
    ("unresolved", MUTED, "X"),
)


def robustness(t):
    """8. All 24 conclusions with the label that a rule fixed in advance gave them."""
    d = t("phase7/conclusions").set_index("conclusion")
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 4.0), layout="constrained")
    columns = ((LABELS[0], LABELS[2]), (LABELS[1], LABELS[3]))
    for ax, groups in zip(axes, columns, strict=True):
        y = 0
        for name, color, mark in groups:
            rows = [k for k in SHORT if d.loc[k].classification == name]
            if len(rows) != int((d.classification == name).sum()):
                raise ValueError(f"a conclusion marked {name} has no short text")
            ax.text(
                0,
                y,
                f"{name.capitalize()}: {len(rows)}",
                fontsize=9.3,
                fontweight="bold",
                color=INK,
                va="center",
            )
            for key in rows:
                y += 1
                ax.plot(0.02, y, mark, color=color, markersize=7)
                ax.text(0.07, y, SHORT[key], fontsize=8.5, color=INK, va="center")
            y += 1.5
        ax.set(xlim=(-0.01, 1), ylim=(14.0, -0.6))
        ax.axis("off")
    _tag(fig, "ALL EVIDENCE TYPES. LABELS DO NOT CHANGE THE CONFIRMATORY DECISIONS")
    return fig


def bayesian(t):
    """S1. Simulation-based calibration ranks and forecast coverage."""
    d = t("phase3/sbc_ranks")
    performance = t("phase3/cv_performance").query("task == 'min3' and use == 'own_eye'").set_index("model")
    fig, axes = plt.subplots(1, 4, figsize=(WIDTH, 2.7), layout="constrained")
    for ax, model in zip(axes, ("M3", "M4", "M5"), strict=False):
        m = d[d.model == model]
        for _, p in m.groupby("parameter"):
            share = p.sort_values("bin")["count"].cumsum() / p["count"].sum()
            bins = p.sort_values("bin").bin
            ax.plot(bins / bins.max(), share - bins / bins.max(), color=BLUE, linewidth=1, alpha=0.6)
        ax.axhline(0, color=INK, linewidth=0.8)
        ax.set(ylim=(-0.1, 0.1), xlim=(0, 1), xticks=[0, 0.5, 1], yticks=[-0.1, -0.05, 0, 0.05, 0.1])
        _axis(ax, model, "rank (share)", "gap from uniform" if model == "M3" else "")
        ax.tick_params(labelleft=model == "M3")
    for model, color, mark in (("M3", BLUE, "o"), ("M4", ORANGE, "s")):
        r = performance.loc[model]
        axes[3].plot(
            [50, 80, 95], [100 * r[f"coverage{x}"] for x in (50, 80, 95)], mark, color=color, label=model
        )
    axes[3].plot([45, 100], [45, 100], color=INK, linewidth=0.8)
    axes[3].legend(fontsize=8, frameon=False, labelcolor=INK, loc="lower right", handletextpad=0.1)
    axes[3].set_xticks([50, 80, 95])
    _axis(axes[3], "Forecasts", "nominal (%)", "observed (%)")
    _tag(fig, "SYNTHETIC DATA (M3, M4, M5) AND REAL DEVELOPMENT DATA (FORECASTS)")
    return fig


def calibration(t):
    """S2. How the methods behave on data with a known answer."""
    s = t("phase3/slope_recovery").query("scenario == 'skewed' and method != 'M3, lme4'")
    c = t("phase7/rnfl_coverage")
    m = t("rehearsal/diagnostics_tests").query("method == 'planned t-test'")
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.1), layout="constrained")
    methods = [("Line per eye", MUTED, "^"), ("M3, Stan", BLUE, "o"), ("M4, Stan", ORANGE, "s")]
    for method, color, mark in methods:
        r = s[s.method == method].set_index("group").coverage95
        axes[0].plot(
            [0, 1],
            [100 * r["all eyes"], 100 * r["fastest 5%"]],
            mark,
            color=color,
            label=method.split(",")[0],
        )
    axes[0].axhline(95, color=INK, linewidth=0.8, linestyle=DASH)
    axes[0].set(ylim=(40, 100), xlim=(-0.5, 1.5))
    axes[0].set_xticks([0, 1], ["all eyes", "fastest 5%"])
    axes[0].legend(
        fontsize=8, frameon=False, labelcolor=INK, loc="lower left", handletextpad=0.1, borderpad=0
    )
    _axis(axes[0], "Slopes of single eyes", "", "coverage of 95% intervals (%)")
    for key, name, color, mark in (("beta_star", "\u03b2*", BLUE, "o"), ("b3", "\u03b23", MUTED, "^"), ("later", "later", ORANGE, "s")):  # fmt: skip
        r = c[c.estimand == key]
        axes[1].plot(100 * r.nominal, 100 * r.coverage, mark, color=color, label=name, markersize=5)
    axes[1].plot([89, 100], [89, 100], color=INK, linewidth=0.8)
    axes[1].set(xlim=(89, 100), ylim=(85, 100))
    axes[1].legend(
        fontsize=8, frameon=False, labelcolor=INK, loc="upper left", handletextpad=0.1, borderpad=0
    )
    _axis(axes[1], "RNFL bootstrap", "nominal (%)", "observed coverage (%)")
    names = [("H1 against M0", "H1, M0"), ("H1 against M1", "H1, M1"), ("H2 against M3", "H2"),
             ("H3 against development mean slope", "H3")]  # fmt: skip
    for shape, color, mark in (("development", BLUE, "o"), ("mirrored", ORANGE, "s")):
        r = m[m["shape"] == shape].set_index("comparison").false_improvement
        label = "as in development" if shape == "development" else "skew reversed"
        axes[2].plot(range(4), [100 * r[k] for k, _ in names], mark, color=color, label=label)
    axes[2].axhline(2.5, color=INK, linewidth=0.8, linestyle=DASH)
    axes[2].set(ylim=(0, 11), xlim=(-0.5, 3.5))
    axes[2].set_xticks(range(4), [n for _, n in names])
    axes[2].tick_params(axis="x", labelsize=7.5)
    axes[2].legend(
        fontsize=8, frameon=False, labelcolor=INK, loc="upper left", handletextpad=0.1, borderpad=0
    )
    _axis(axes[2], "Planned t-test", "", "false improvements (%)")
    axes[2].tick_params(axis="x", labelsize=7.5)
    _tag(fig, MADE)
    return fig


def joint(t):
    """S3. Joint against pooled model on LEI-SFD and invented cohorts, and false links."""
    keep = "visit == 'all three' and target == '1.5 years ahead' and measure == 'absolute'"
    lei = (
        t("phase4b/lei_gains")
        .query(keep + " and variant == 'reliable' and change == 'none'")
        .set_index("comparison")
    )
    g = t("phase4b/gains").query(keep + " and comparison == 'C against B'").set_index("scenario")
    best = t("phase4b/best_possible").query("target == '1.5 years ahead'").groupby("scenario").gain.mean()
    z = t("phase4b/zero_link_controls").set_index(["scenario", "check"])["value"]
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.1), layout="constrained")
    names = ("gain", "low", "high")
    for i, (key, color) in enumerate((("B against A", MUTED), ("C against A", MUTED), ("C against B", BLUE))):
        _line(axes[0], i, lei.loc[key], color, names=names)
        _note(
            axes[0],
            _text(lei.loc[key].gain),
            lei.loc[key].gain,
            i,
            0,
            7,
            ha="center",
            va="bottom",
            bbox=CLEAR,
        )
    _rows(
        axes[0], ["pooled fields\nover line per eye", "joint over\nline per eye", "joint over\npooled fields"]
    )
    axes[0].axvline(0, color=INK, linewidth=0.9)
    axes[0].set_xlim(-0.04, 0.29)
    _axis(axes[0], "LEI-SFD", "gain (dB)")
    links = [("none", 0.0), ("weak", 0.2), ("moderate", 0.4), ("strong", 0.7)]
    for key, x in links:
        r = g.loc[key]
        axes[1].vlines(x, r.low, r.high, color=BLUE, linewidth=2)
    axes[1].plot(
        [x for _, x in links],
        [g.loc[k].gain for k, _ in links],
        "o-",
        color=BLUE,
        linewidth=1.5,
        label="estimated",
    )
    axes[1].plot([x for _, x in links], [best.get(k, 0) for k, _ in links], "s--", color=ORANGE, linewidth=1.2,
                 markersize=5, label="best possible")  # fmt: skip
    axes[1].axhline(0, color=INK, linewidth=0.9)
    axes[1].legend(fontsize=8, frameon=False, labelcolor=INK, loc="upper left")
    axes[1].set_xticks([0, 0.2, 0.4, 0.7])
    _axis(axes[1], "Invented cohorts", "true correlation of the rates", "gain, joint over pooled (dB)")
    alarm = "false alarms for a rate link, model C"
    bars = [("none", alarm, "none shared"), ("none_shared_noise", alarm, "shared, modelled"),
            ("none_shared_noise", alarm + ", noise link ignored", "shared, ignored"),
            ("none_lasting_noise", alarm, "shared and lasting")]  # fmt: skip
    for i, (scenario, check, _) in enumerate(bars):
        value = 100 * z[(scenario, check)]
        axes[2].barh(i, value, color=ORANGE if value > 8 else BLUE, height=0.55)
        _note(axes[2], f"{value:.1f}%", value, i, 4)
    _rows(axes[2], [n for _, _, n in bars])
    axes[2].axvline(5, color=INK, linewidth=0.8, linestyle=DASH)
    axes[2].set_xlim(0, 75)
    _axis(axes[2], "False links, by noise", "cohorts (%)")
    _tag(fig, MADE)
    return fig


FIGURES = {
    "1_cohorts": cohorts,
    "2_forecasting": forecasting,
    "3_confirmatory": confirmatory,
    "4_rnfl": rnfl,
    "5_trial_size": trial_size,
    "6_enrichment": enrichment,
    "7_dropout": dropout,
    "8_robustness": robustness,
    "s1_bayesian_calibration": bayesian,
    "s2_known_answers": calibration,
    "s3_joint_model": joint,
}


class Reader:
    """Reads committed tables and remembers which ones a figure used."""

    def __init__(self, project):
        self.folder, self.used = project.production_results, []

    def __call__(self, name):
        self.used.append(f"{name}.csv")
        return pd.read_csv(self.folder / f"{name}.csv", keep_default_na=False, na_values=[""])

    def json(self, name):
        self.used.append(name)
        return json.loads((self.folder / name).read_text(encoding="utf-8"))


def draw(project) -> dict[str, list[str]]:
    """Draw every figure and return the result files behind each."""
    out = project.results / "final" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    sources = {}
    for name, make in FIGURES.items():
        read = Reader(project)
        fig = make(read)
        fig.savefig(out / f"{name}.png", dpi=220, facecolor="white", metadata={"Software": None})
        plt.close(fig)
        sources[name] = sorted(set(read.used))
    return sources
