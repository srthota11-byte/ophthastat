"""Phase 7 figures, drawn from the aggregate tables only. Each names the kind of data behind it."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import _style
from .phase6a_figures import GREEN, PINK, VIOLET, _legend, _legend_below

GREY = "#9a9a9a"
REAL = "Real development data (UWHVF), not confirmatory."
GRAPE = "Real development data (GRAPE), one cohort."
MADE = "Invented outcomes with known truth."
TRIALS = "Simulated trials, hypothetical treatment effect."
BARS = "Bars: 95% intervals."
LABELS = {
    "robust": (GREEN, "o"),
    "sensitive": (ORANGE, "s"),
    "reversed": (PINK, "X"),
    "unresolved": (GREY, "D"),
}
ESTIMANDS = {
    "beta_star": ("Equal true baseline (primary)", BLUE, "o"),
    "b3": ("Equal age and pressure only", ORANGE, "s"),
    "later": ("Later exams, equal observed baseline", GREEN, "^"),
}
METHODS = {
    "mixed": ("Mixed model", BLUE, "o"),
    "two_stage": ("Two-stage slopes", ORANGE, "s"),
    "leaving_adjusted": ("Adjusted for leaving time", GREEN, "^"),
    "inverse_probability": ("Inverse probability weights", VIOLET, "D"),
}
PATTERNS = {
    "none": "No dropout",
    "random_20": "Random, 20%",
    "random_10_30": "Random, 10% and 30%",
    "observed_20": "After observed loss, 20%",
    "observed_10_30": "After observed loss, 10% and 30%",
    "latent_20": "True fast progressors, 20%",
    "latent_10_30": "True fast progressors, 10% and 30%",
    "latent_opposed": "Opposite causes in the arms, 20%",
    "latent_strong": "True fast progressors, strong, 10% and 30%",
}


def _save(fig, project, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(note, fontsize=7.5, color=MUTED, x=0.012, ha="left")
    path = project.results / "phase7" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _bar(ax, x, y, low, high, color, marker="o", filled=True, **more):
    ax.plot([low, high], [y, y], color=color, linewidth=1.6, solid_capstyle="round", alpha=0.75)
    ax.plot(x, y, marker, color=color, markersize=5.5, markerfacecolor=color if filled else "white", **more)


def _names(ax, labels):
    ax.set_yticks(range(len(labels)), labels, fontsize=8, color=INK)
    ax.set_ylim(len(labels) - 0.4, -0.6)
    ax.grid(axis="y", visible=False)


# 1 ----------------------------------------------------------------------------------------------------------


def _wanted(t) -> list[tuple[str, dict]]:
    """Row label and {measure: (estimate, low, high)} in the order of the plan."""
    slope, m0, m1 = "Mean slope (dB/year)", "MAE gain over M0 (dB)", "MAE gain over M1 (dB)"

    def pick(d, label):
        return label, {
            r.measure: (r.estimate, r.low, r.high) for r in d.itertuples() if r.measure in (slope, m0, m1)
        }

    r5 = t("r5_cohorts")
    rows = [pick(r5[r5.variant == "main"], "Main analysis")]
    r1, f = t("r1_slopes").assign(measure=slope), t("r1_forecasts")
    for v in (0.0, -0.25, -0.5, -0.75, -1.0):
        a = r1[(r1.kind == "shift") & np.isclose(r1.value, v) & (r1.horizon_years == 5)]
        b = f[(f.kind == "shift") & np.isclose(f.value, v) & (f.centre == "M0")]
        rows.append(pick(pd.concat([a, b]), f"R1  Unrecorded values {v:g} dB"))
    r2 = t("r2_patterns")
    d = r2[r2.analysis == "whole follow-up"]
    rows.append(pick(d[d.group == "early leaver"], "R2  Followed under 3 years"))
    rows.append(pick(d[d.group == "late leaver"], "R2  Followed 3 years or more"))
    w, r3 = t("r3_slopes"), t("r3_returners")
    w = w[(w.analysis == "within eyes") & (w.weights == "weighted") & (w.truncation == "1% to 99%")]
    rows.append(pick(w[w.predictors == "plan"], "R3  Weighted for visit timing"))
    rows.append(pick(r3[r3.weights == "weighted"], "R3  Weighted for returning"))
    r4 = t("r4_noise")
    for k in ("level", "heavy_tails", "same_day", "serial"):
        rows.append(pick(r4[r4.noise == k], f"R4  Noise: {k.replace('_', ' ')}"))
    for k in r5.variant.unique():
        if k != "main":
            d = r5[r5.variant == k]
            rows.append(pick(d, f"R5  {d.name.iloc[0] if isinstance(d.name, pd.Series) else k}"))
    rows.append(pick(t("r6_one_eye"), "R6  One random eye"))
    return rows


def longitudinal(project, settings, t):
    rows = _wanted(t)
    limit = settings["run"]["thresholds"]["h1_mae_db"]
    panels = [
        ("Mean slope (dB/year)", "Mean slope, dB/year", None),
        ("MAE gain over M0 (dB)", "M3 against the mean of earlier exams, dB", limit),
        ("MAE gain over M1 (dB)", "M3 against a line per eye, dB", limit),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 8.6), layout="constrained", sharey=True)
    for ax, (measure, title, line) in zip(axes, panels, strict=True):
        for y, (_, values) in enumerate(rows):
            if measure in values:
                _bar(ax, *values[measure][:1], y, *values[measure][1:], INK if y == 0 else BLUE, "o")
        ax.axvline(0, color=INK, linewidth=1)
        ax.axvline(rows[0][1][measure][0], color=GREY, linewidth=1, linestyle=(0, (2, 3)))
        if line:
            ax.axvline(line, color=ORANGE, linewidth=1.2, linestyle=(0, (4, 3)))
        _style(ax, title)
    _names(axes[0], [label for label, _ in rows])
    note = f"{REAL} {BARS} Dotted: main analysis. Orange: practical threshold, not clinically validated. "
    _save(
        fig,
        project,
        "01_longitudinal",
        "Slope and forecast gains under the plan's checks R1 to R6",
        note + "Blank: the check does not apply.\nR1, middle and right: unrecorded targets are centred on "
        "the mean of earlier exams, the case least favourable to M3.",
    )


# 2 ----------------------------------------------------------------------------------------------------------


def missing(project, settings, t):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), layout="constrained")
    d = t("r1_slopes")
    for (horizon, p), color in zip(
        d[d.kind == "shift"].groupby("horizon_years"), (BLUE, ORANGE), strict=True
    ):
        p = p.sort_values("value")
        axes[0].fill_between(p.value, p.low, p.high, color=color, alpha=0.15, linewidth=0)
        axes[0].plot(
            p.value, p.estimate, "-o", color=color, markersize=4, label=f"Completed to {horizon:g} years"
        )
    _style(axes[0], "Mean slope", "Shift of unrecorded values, dB", "dB/year")
    f = t("r1_forecasts")
    f = f[(f.kind == "shift") & f.measure.str.contains("M0")]
    for (centre, p), color in zip(f.groupby("centre", sort=False), (BLUE, ORANGE), strict=True):
        p = p.sort_values("value")
        axes[1].fill_between(p.value, p.low, p.high, color=color, alpha=0.15, linewidth=0)
        axes[1].plot(
            p.value, p.estimate, "-o", color=color, markersize=4, label=f"Unseen exam centred on {centre}"
        )
    axes[1].axhline(
        settings["run"]["thresholds"]["h1_mae_db"], color=GREY, linewidth=1.2, linestyle=(0, (4, 3))
    )
    _style(axes[1], "Gain of M3 over the mean of earlier exams", "Shift of unrecorded targets, dB", "dB")
    for ax in axes[:2]:
        ax.axvspan(-1, 0, color="#eef3fb", zorder=0)
        ax.axhline(0, color=INK, linewidth=1)
        _legend(ax)
    h = t("r1_risk")
    h = h[h.kind == "assumed"]
    for (shift, p), color in zip(h.groupby("value"), (PINK, VIOLET, ORANGE, BLUE, GREEN), strict=True):
        axes[2].plot(p.strength, p.estimate, "-o", color=color, markersize=4, label=f"{shift:+.2g} dB/year")
    axes[2].axhline(settings["run"]["thresholds"]["h3_r2"], color=GREY, linewidth=1.2, linestyle=(0, (4, 3)))
    axes[2].axhline(0, color=INK, linewidth=1)
    _style(
        axes[2],
        "R² of H3 if every eye had a later slope",
        "Strength of prediction in eyes without one (1: as fitted)",
        "R²",
    )
    _legend(axes[2], title="Shift of their slopes", title_fontsize=7.5)
    _save(
        fig,
        project,
        "02_missing_values",
        "What if exams that were never recorded were worse, or better?",
        f"{REAL} Shaded: the plan's range. Dashed: practical thresholds. Right: no interval.",
    )


# 3 ----------------------------------------------------------------------------------------------------------


def weights(project, settings, t):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), layout="constrained")
    d = t("r3_weight_curves")
    names = {
        ("inverse intensity", "plan"): ("Visit timing, planned predictors", BLUE),
        ("inverse intensity", "wider"): ("Visit timing, wider predictors", ORANGE),
        ("inverse probability: target", "target"): ("Having a forecast target", GREEN),
        ("inverse probability: entry", "entry"): ("Enough follow-up", VIOLET),
    }
    for key, (label, color) in names.items():
        p = d[(d.weights == key[0]) & (d.predictors == key[1])]
        axes[0].plot(p.percentile, p.weight, color=color, linewidth=2, label=label)
    axes[0].axvspan(1, 99, color="#f6f6f6", zorder=0)
    axes[0].axhline(1, color=GREY, linewidth=1)
    axes[0].set_yscale("log")
    axes[0].set_yticks([0.2, 0.5, 1, 2, 5], ["0.2", "0.5", "1", "2", "5"])
    axes[0].minorticks_off()
    _style(axes[0], "Weights before the cut at 1% and 99%", "Percentile", "Weight over its mean")
    _legend(axes[0])
    s = t("r3_slopes")
    rows = [
        (f"{a.capitalize()}: {w}", s[(s.analysis == a) & (s.weights == w) & (s.predictors == "plan")].iloc[0])
        for a in ("within eyes", "population line")
        for w in ("unweighted", "weighted")
    ]
    b = t("r3_returners")
    slope = b[b.measure.str.startswith("Mean slope")].set_index("weights")
    rows += [("Within eyes: weighted for follow-up", slope.loc["weighted"])]
    for y, (_, r) in enumerate(rows):
        _bar(
            axes[1],
            r.estimate,
            y,
            r.low,
            r.high,
            BLUE if "weighted" in rows[y][0].split(": ")[1][:8] else GREY,
        )
    axes[1].axvline(0, color=INK, linewidth=1)
    _style(axes[1], "Mean slope with and without weights", "dB/year")
    _names(axes[1], [k for k, _ in rows])
    gain = b[(b.weights == "weighted minus unweighted") & ~b.measure.str.startswith("Mean")]
    for y, r in enumerate(gain.itertuples()):
        _bar(axes[2], r.estimate, y, r.low, r.high, BLUE)
    axes[2].axvline(0, color=INK, linewidth=1)
    _style(axes[2], "Change of forecast gains after weighting", "dB")
    _names(axes[2], ["M3 over M0", "M3 over M1", "M4 over M3 (CRPS)"])
    _save(
        fig,
        project,
        "03_weights",
        "Weights for visit timing and for eyes that came back",
        f"{REAL} {BARS} Weights correct only for causes that were recorded.",
    )


# 4 ----------------------------------------------------------------------------------------------------------


def noise(project, settings, t):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), layout="constrained", width_ratios=[1, 0.85, 1.3])
    d = t("r4_noise")
    names = list(d.noise.unique())
    for y, k in enumerate(names):
        r = d[(d.noise == k) & (d.measure == "Mean slope (dB/year)")].iloc[0]
        _bar(axes[0], r.estimate, y, r.low, r.high, BLUE)
    axes[0].axvline(0, color=INK, linewidth=1)
    _style(axes[0], "Mean slope by noise model", "dB/year")
    _names(axes[0], [k.replace("_", " ").capitalize() for k in names])
    p = t("r4_parameters").set_index("noise")
    levels = [2, 6, 12, 18, 24]
    axes[1].plot(
        [-v for v in levels],
        [p.at["level", f"noise_sd_at_{v}"] for v in levels],
        "-o",
        color=BLUE,
        markersize=5,
        label="Depends on level",
    )
    axes[1].axhline(p.at["constant", "residual_sd"], color=GREY, linewidth=2, label="Constant")
    axes[1].set_ylim(0, None)
    axes[1].invert_xaxis()
    _style(axes[1], "Noise SD by mean MTD of the eye", "MTD, dB (worse to the right)", "dB")
    _legend(axes[1])
    s = t("r4_slope_shapes")
    s = s[s.measure == "skewness"].reset_index(drop=True)
    for y, r in enumerate(s.itertuples()):
        _bar(axes[2], r.simulated, y, r.low, r.high, ORANGE if r.world.startswith("skewed") else BLUE)
    axes[2].axvline(s.observed.iloc[0], color=INK, linewidth=1.6)
    axes[2].annotate(
        "observed",
        (s.observed.iloc[0], 2.5),
        fontsize=7.5,
        color=INK,
        ha="left",
        xytext=(3, 0),
        textcoords="offset points",
    )
    _style(
        axes[2], "Skewness of least-squares slopes in each world", "Skewness (negative: tail of fast loss)"
    )
    _names(axes[2], [w.replace(", ", ",\n") for w in s.world])
    _save(
        fig,
        project,
        "04_noise",
        "Can measurement noise explain the slope, or its long tail?",
        f"Left and middle: {REAL} {BARS} Right: invented outcomes, central 95% of data sets.",
    )


# 5 ----------------------------------------------------------------------------------------------------------


def rnfl(project, settings, t):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.2), layout="constrained")
    ax, d = axes[0, 0], t("rnfl_simex")
    for k, (name, (label, color, marker)) in enumerate(ESTIMANDS.items()):
        p = d[d.estimand == name].sort_values("error_sd_um")
        x = np.r_[0, p.error_sd_um] + (k - 1) * 0.09
        ax.vlines(x[1:], p.low, p.high, color=color, linewidth=1.6, alpha=0.75)
        ax.plot(
            x, np.r_[p.naive.iloc[0], p.corrected], f"-{marker}", color=color, markersize=5.5, label=label
        )
    ax.axhline(0, color=INK, linewidth=1)
    _style(
        ax, "Corrected for an assumed RNFL error", "SD of the RNFL error, µm (assumed)", "dB/year per 10 µm"
    )
    ax.set_ylim(top=0.46)  # room for the legend
    _legend(ax)
    ax, d = axes[0, 1], t("rnfl_link")
    ax.fill_between(d.gamma_per_year, d.low, d.high, color=BLUE, alpha=0.15, linewidth=0)
    ax.plot(d.gamma_per_year, d.estimate, color=BLUE, linewidth=2)
    r = d.iloc[0]
    ax.axvspan(r.gamma_low, r.gamma_high, color="#f3f3f3", zorder=0)
    ax.axvline(r.estimated_gamma, color=GREY, linewidth=1.4, linestyle=(0, (4, 3)))
    ax.axhline(0, color=INK, linewidth=1)
    ax.set_xlim(d.gamma_per_year.min(), d.gamma_per_year.max())
    _style(
        ax,
        "Primary estimate for a stated link of true level and true change",
        "Change per dB of level, 1/year. Dashed: estimate. Grey: its 95% interval",
        "dB/year per 10 µm",
    )
    ax, d = axes[1, 0], t("rnfl_scenarios")
    order = list(d.scenario.unique())
    for k, (name, (_, color, marker)) in enumerate(ESTIMANDS.items()):
        p = d[d.estimand == name].set_index("scenario").loc[order]
        y = np.arange(len(order)) + (k - 1) * 0.22
        ax.errorbar(p.bias, y, xerr=1.96 * p.bias_mcse, fmt=marker, color=color, markersize=5, linewidth=1.4)
    ax.axvline(0, color=INK, linewidth=1)
    _style(ax, "Bias in invented data with known truth", "dB/year per 10 µm. Bars: Monte Carlo error")
    _names(ax, [k.replace("_", " ") for k in order])
    ax, d = axes[1, 1], t("rnfl_checks")
    d = d[
        (d.check != "R1")
        | d.case.isin(
            [
                "shift -0.5 dB",
                "shift -1 dB",
                "shift per 10 um thinner -0.5 dB",
                "shift per 10 um thinner -1 dB",
            ]
        )
    ]
    keys = list(dict.fromkeys(zip(d.check, d.case, strict=True)))
    for k, (name, (_, color, marker)) in enumerate(ESTIMANDS.items()):
        p = d[d.estimand == name].set_index(["check", "case"])
        for y, key in enumerate(keys):
            _bar(
                ax,
                p.at[key, "estimate"],
                y + (k - 1) * 0.24,
                p.at[key, "low"],
                p.at[key, "high"],
                color,
                marker,
            )
    ax.axvline(0, color=INK, linewidth=1)
    _style(ax, "R1, R4 and R6 in GRAPE", "dB/year per 10 µm")
    _names(ax, [f"{a}  {b.replace('_', ' ').replace(' um', ' µm')}" for a, b in keys])
    _save(
        fig,
        project,
        "05_rnfl",
        "Baseline RNFL and later change: what the association rests on",
        f"{GRAPE} Lower left: {MADE[0].lower() + MADE[1:]} An association, not a cause, and not replicated.",
    )


# 6 ----------------------------------------------------------------------------------------------------------


def risk(project, settings, t):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), layout="constrained", width_ratios=[1.1, 1, 1.2])
    d = t("risk_intervals_synthetic")
    d = d[d.term == "mtd"]
    kinds = {
        "model": ("Model-based", BLUE, "o"),
        "patient sandwich": ("Patient sandwich", ORANGE, "s"),
        "patient bootstrap": ("Patient bootstrap", GREEN, "^"),
    }
    order = list(d.scenario.unique())
    for k, (kind, (label, color, marker)) in enumerate(kinds.items()):
        p = d[d.interval == kind].set_index("scenario").loc[order]
        axes[0].errorbar(
            100 * p.coverage,
            np.arange(len(order)) + (k - 1) * 0.2,
            xerr=196 * p.coverage_mcse,
            fmt=marker,
            color=color,
            markersize=5.5,
            linewidth=1.4,
            label=label,
        )
    axes[0].axvline(95, color=INK, linewidth=1)
    _style(
        axes[0],
        "Coverage of 95% intervals, baseline MTD\n(invented outcomes)",
        "Percent. Bars: Monte Carlo error",
    )
    _names(axes[0], [k.replace("_", " ") for k in order])
    _legend(axes[0], loc="lower left")
    c = t("risk_coefficients")
    terms = ["age", "mtd", "psd"]
    for k, (kind, (_, color, marker)) in enumerate(kinds.items()):
        p = c[c.interval == kind].set_index("term")
        for y, term in enumerate(terms):
            _bar(
                axes[1],
                p.at[term, "estimate"],
                y + (k - 1) * 0.22,
                p.at[term, "low"],
                p.at[term, "high"],
                color,
                marker,
            )
    axes[1].axvline(0, color=INK, linewidth=1)
    _style(axes[1], "Coefficients of H3, three intervals\n(development patients)", "dB/year per unit")
    _names(axes[1], ["Age, 10 years", "MTD, 5 dB", "PSD, 3 dB"])
    e = t("risk_errors")
    for y, r in enumerate(e.itertuples()):
        _bar(axes[2], r.estimate, y, r.low, r.high, INK if y == 0 else BLUE)
    axes[2].axvline(0, color=INK, linewidth=1)
    axes[2].axvline(
        settings["run"]["thresholds"]["h3_r2"], color=ORANGE, linewidth=1.2, linestyle=(0, (4, 3))
    )
    _style(axes[2], "R² of H3 in parts of the cohort\n(development cross-validation)", "R²")
    _names(
        axes[2],
        [
            a.replace("without the ", "Without ")
            .replace(" of patients with the largest errors", " largest errors")
            .replace("later follow-up 5 to inf years", "later follow-up over 5 years")
            for a in e.analysis
        ],
    )
    _save(
        fig,
        project,
        "06_risk",
        "Risk prediction: uncertainty, extreme patients and noisy slopes",
        f"{BARS} Orange: practical threshold. Patients with the largest errors are found by their outcomes.",
    )


# 7 ----------------------------------------------------------------------------------------------------------


def trials(project, settings, t):
    d = t("trial_dropout")
    main = d[d.method.isin(METHODS)]
    order = [k for k in PATTERNS if k in set(main.pattern)]
    null = main[main.effect == 0]
    null = pd.concat([null[null.purpose == "recheck"], null]).drop_duplicates(["pattern", "method"])
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 5), layout="constrained", width_ratios=[1, 1, 1])
    for k, (name, (label, color, marker)) in enumerate(METHODS.items()):
        y = np.arange(len(order)) + (k - 1.5) * 0.18
        p = null[null.method == name].set_index("pattern").loc[order]
        axes[0].plot(100 * p.rejected_share, y, marker, color=color, markersize=5.5, label=label)
        p = main[(main.effect > 0) & (main.method == name)].set_index("pattern").loc[order]
        axes[1].plot(p.bias_percent, y, marker, color=color, markersize=5.5)
    low, high = settings["trials"]["type_i_band"]
    axes[0].axvspan(100 * low, 100 * high, color="#e8eef7", zorder=0)
    axes[0].set_xscale("log")
    ticks = [5, 10, 20, 40]
    axes[0].set_xticks(ticks, [str(v) for v in ticks])
    axes[0].minorticks_off()
    axes[1].axvline(0, color=INK, linewidth=1)
    _style(axes[0], "False positives, drug does nothing", "Percent of trials (log scale)")
    _style(axes[1], "Bias of a 30% slowing", "Percent of the true effect")
    _names(axes[0], [PATTERNS[k] for k in order])
    _names(axes[1], [""] * len(order))
    _legend_below(axes[0], 2, -0.13)
    s = d[(d.effect == 0) & (d.purpose == "type_i") & (d.method == "delta, treated only")]
    for name, color in (
        ("random_10_30", GREY),
        ("observed_10_30", GREEN),
        ("latent_10_30", ORANGE),
        ("latent_strong", PINK),
    ):
        p = s[s.pattern == name].sort_values("delta_treated")
        axes[2].plot(p.delta_treated, p.estimate, "-o", color=color, markersize=4.5, label=PATTERNS[name])
    axes[2].axhline(0, color=INK, linewidth=1)
    axes[2].invert_xaxis()
    _style(
        axes[2],
        "Mixed model with an assumed extra decline\nafter treated patients leave (drug does nothing)",
        "Extra decline, dB/year",
        "False effect, dB/year",
    )
    _legend_below(axes[2], 1, -0.13)
    _save(
        fig,
        project,
        "07_trial_dropout",
        "Trials in which patients leave for a reason",
        f"{TRIALS} 400 per arm. Band: 4.5% to 5.5%. A trial can't show the right extra decline.",
    )


# 8 ----------------------------------------------------------------------------------------------------------


def enrichment(project, settings, t):
    d = t("enrichment_calibration")
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), layout="constrained")
    shapes = {
        "exponential": ("Exponential slopes (base)", BLUE),
        "gamma_narrow": ("Less spread", GREEN),
        "gamma_wide": ("More spread", ORANGE),
    }
    use = d[~d.accuracy.str.contains("break-even|constant")]
    for ax, column, title in (
        (axes[0], "randomised_ratio", "Patients randomised"),
        (axes[1], "exams_ratio", "Total exams"),
    ):
        for name, (label, color) in shapes.items():
            for fraction, line in ((0.25, "-"), (0.5, (0, (4, 2)))):
                p = (
                    use[(use.slopes == name) & (use.fraction == fraction)]
                    .drop_duplicates("latent_r2")
                    .sort_values("latent_r2")
                )
                ax.plot(
                    100 * p.latent_r2,
                    p[column],
                    linestyle=line,
                    color=color,
                    linewidth=2,
                    label=f"{label}, best {fraction:.0%}",
                )
        ax.axhline(1, color=INK, linewidth=1)
        base = use[use.accuracy == "main"].groupby("reliability").latent_r2.first()
        ax.axvspan(100 * base.min(), 100 * base.max(), color="#f3f3f3", zorder=0)
        ax.set_xlim(0, 50)
        ax.set_ylim(0, None)
        _style(
            ax,
            f"{title}, over a trial without enrichment",
            "True accuracy of the score, R² in percent",
            "Ratio",
        )
    _legend(axes[0], loc="lower left")
    a = t("enrichment_auroc")
    y = 0
    labels = []
    for shape, p in a.groupby("slopes", sort=False):
        p = p.set_index("which")
        _bar(
            axes[2],
            100 * p.at["estimate", "latent_r2"],
            y,
            100 * p.at["low", "latent_r2"],
            100 * p.at["high", "latent_r2"],
            VIOLET,
        )
        labels.append(f"From AUROC 0.65,\n{'normal' if shape == 'gaussian' else 'skewed'} slopes")
        y += 1
    seen = settings["enrichment"]["observed_r2"]
    for reliability in (0.454, 1.0):
        _bar(
            axes[2],
            100 * seen["main"] / reliability,
            y,
            100 * seen["lower"] / reliability,
            100 * seen["upper"] / reliability,
            BLUE,
        )
        labels.append(f"From R² 0.038,\nreliability {reliability:g}")
        y += 1
    _style(axes[2], "True accuracy implied by Phase 5", "R² in percent. Bars: Phase 5's 95% intervals")
    _names(axes[2], labels)
    _save(
        fig,
        project,
        "08_enrichment",
        "Enrichment depends on an accuracy that nobody has observed",
        f"{TRIALS} 80% power, 30% slowing. Grey: Phase 5's R² with reliability 1.0 to 0.25.",
    )


# 9 ----------------------------------------------------------------------------------------------------------


def gap(project, settings, t):
    d = t("gap")
    d = d[(d.analysis == "separate_baseline") & d.null & d.noise_sd.isna()]
    years = sorted(d[d.serial_share > 0].serial_years.unique())
    fig, axes = plt.subplots(
        2, len(years), figsize=(12, 6.6), layout="constrained", sharex=True, sharey="row"
    )
    titles = {"severity": "Selected on worse MD", "runin_12": "Selected on a run-in slope"}
    for row, (strategy, title) in enumerate(titles.items()):
        for ax, y in zip(axes[row], years, strict=True):
            for share, color in ((0.0, GREY), (0.25, "#8fb6ea"), (0.5, "#2f6fc0"), (0.75, "#0b2447")):
                p = d[(d.strategy == strategy) & (d.serial_share == share)]
                p = p[(p.serial_years == y) | (share == 0)].sort_values("months")
                ax.errorbar(
                    p.months,
                    p.control_rate_bias_percent,
                    yerr=1.96 * p.bias_percent_mcse,
                    fmt="-o",
                    color=color,
                    markersize=5,
                    linewidth=1.8,
                    label=f"{share:.0%} of the noise persists",
                )
            ax.axhline(0, color=INK, linewidth=1)
            ax.set_xticks([1, 3, 6, 12])
            _style(
                ax,
                f"{title}\nnoise persists about {y:g} years",
                "Months from screening to baseline" if row else "",
                "Bias of controls' rate, %" if ax is axes[row, 0] else "",
            )
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="outside upper right", ncols=4, fontsize=7.5, frameon=False, labelcolor=INK
    )
    _save(
        fig,
        project,
        "09_screening_gap",
        "Waiting between screening and the trial baseline",
        f"{TRIALS} Negative: controls seem to progress too slowly. Best 25% enrolled.",
    )


# 10 ---------------------------------------------------------------------------------------------------------


def register(project, settings, t):
    d = t("conclusions")
    fig, ax = plt.subplots(figsize=(12, 0.42 * len(d) + 1.2), layout="constrained")
    order = list(LABELS)
    for y, r in enumerate(d.itertuples()):
        color, marker = LABELS[r.classification]
        x = order.index(r.classification)
        ax.plot(x, y, marker, color=color, markersize=9)
        ax.annotate(
            r.reason, (x, y), xytext=(9, 0), textcoords="offset points", fontsize=7, color=MUTED, va="center"
        )
        if y % 2:
            ax.axhspan(y - 0.5, y + 0.5, color="#f8f8f8", zorder=0)
    _style(ax, "")
    ax.set_xticks(range(4), [k.capitalize() for k in order], fontsize=9, color=INK)
    ax.xaxis.tick_top()
    ax.set_xlim(-0.4, 7.2)
    _names(
        ax, [f"{x if len(x) < 98 else x[:95] + '...'}  ({p})" for x, p in zip(d.text, d.phase, strict=True)]
    )
    ax.tick_params(axis="y", labelsize=7.5)
    ax.grid(visible=False)
    _save(
        fig,
        project,
        "10_conclusions",
        "How each earlier conclusion fared",
        "Rules were fixed before the analyses. In brackets: phase. Protected results were not recomputed.",
    )


def draw(project, settings) -> None:
    def table(name):
        return pd.read_csv(project.results / "phase7" / f"{name}.csv")

    for figure in (longitudinal, missing, weights, noise, rnfl, risk, trials, enrichment, gap, register):
        figure(project, settings, table)
