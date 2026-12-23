"""Phase 4A figures. Every figure names the dataset and population; no single eye is shown."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import RAMP, _style

GREEN = "#1baf7a"
KINDS = {
    "beta_star": ("Equal true baseline (primary)", BLUE, "o"),
    "b3": ("Equal age and IOP only", ORANGE, "s"),
    "later": ("Later exams, equal observed baseline", GREEN, "^"),
}
UNIT = "dB/year of mean sensitivity per 10 um thicker baseline RNFL"
MAIN = (
    "GRAPE, Octopus 900 G1 mean sensitivity and one baseline Cirrus RNFL. 237 open-angle eyes, 128 patients."
)
SYNTHETIC = (
    "Synthetic outcomes and RNFL on GRAPE's visit times (237 eyes, 128 patients). No real outcome was used."
)


def _save(fig, project, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(note, fontsize=7.5, color=MUTED, x=0.012, ha="left")
    path = project.results / "phase4a" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _legend(ax, **options):
    ax.legend(fontsize=7.5, frameon=False, labelcolor=INK, **options)


def _inputs(project, name):
    return pd.read_parquet(project.root / "artifacts" / "phase4a" / "inputs" / f"{name}.parquet")


def _artifact(project, name):
    return pd.read_parquet(project.root / "artifacts" / "phase4a" / "r" / f"{name}.parquet")


def _intervals(ax, d, groups, label_values=True, reference=None):
    """One row per group and one mark per estimand. ``groups``: list of (label, rows by estimand)."""
    offsets = dict(zip(KINDS, (-0.24, 0, 0.24), strict=True))
    for i, (_, part) in enumerate(groups):
        for k, (label, color, marker) in KINDS.items():
            if k not in part.index:
                continue
            r, y = part.loc[k], i + offsets[k]
            ax.hlines(y, r.low, r.high, color=color, linewidth=1.8)
            ax.plot(r.estimate, y, marker, color=color, markersize=6, label=label if i == 0 else None)
            if label_values:
                ax.annotate(
                    f"{r.estimate:+.3f}",
                    (r.high, y),
                    (5, 0),
                    textcoords="offset points",
                    va="center",
                    fontsize=7.5,
                    color=INK,
                )
    ax.axvline(0, color=INK, linewidth=0.9)
    if reference:
        for x in (-reference, reference):
            ax.axvline(x, color=MUTED, linewidth=0.9, linestyle=(0, (4, 3)))
    ax.set_yticks(range(len(groups)), [g[0] for g in groups])
    ax.set_ylim(len(groups) - 0.5, -0.5)


def rnfl_distribution(project, tables, settings):
    e = _inputs(project, "eyes")
    e = e[e.in_main]
    counts, edges = np.histogram(e.rnfl_um, np.arange(45, 126, 5))
    fig, ax = plt.subplots(figsize=(7.4, 3.4), layout="constrained")
    ax.bar(edges[:-1], counts, width=4.6, align="edge", color=BLUE)
    ax.axvline(60, color=ORANGE, linewidth=1.6)
    ax.annotate(
        f"60 um: {int((e.rnfl_um <= 60).sum())} eyes at or below",
        (60, counts.max()),
        (6, 4),
        textcoords="offset points",
        fontsize=8,
        color=INK,
    )
    ax.set_ylim(0, counts.max() * 1.15)
    _style(ax, "", "mean RNFL thickness at the first visit (um)", "eyes")
    _save(fig, project, "rnfl_distribution", "Baseline RNFL thickness, with the plan's floor limit", MAIN)


def structure_function(project, tables, settings):
    e = _inputs(project, "eyes")
    e = e[e.in_main]
    step_x, step_y = 10, 4
    d = pd.DataFrame(
        {
            "x": np.floor(e.rnfl_um / step_x) * step_x,
            "y": np.floor(e.baseline_ms_db / step_y) * step_y,
            "p": e.patient_id,
        }
    )
    g = d.groupby(["x", "y"]).p.agg(["size", "nunique"]).reset_index()
    shown = g[g["nunique"] >= 5]
    fig, ax = plt.subplots(figsize=(7.4, 3.9), layout="constrained")
    dots = ax.scatter(
        shown.x + step_x / 2, shown.y + step_y / 2, s=shown["size"] * 22, c=shown["size"], cmap=RAMP, vmin=5
    )
    bar = fig.colorbar(dots, ax=ax, pad=0.02)
    bar.set_label("eyes per cell", fontsize=7.5, color=MUTED)
    bar.ax.tick_params(labelsize=7, colors=MUTED)
    bar.outline.set_visible(False)
    m = e.groupby(pd.cut(e.rnfl_um, [45, 60, 70, 80, 90, 120])).agg(
        x=("rnfl_um", "mean"), y=("baseline_ms_db", "mean")
    )
    ax.plot(m.x, m.y, "-o", color=ORANGE, linewidth=2, markersize=6, label="mean in RNFL band")
    r = tables("baseline_structure_function").iloc[0].iloc[2]
    _style(
        ax,
        f"Correlation {r:.2f}, eyes counted equally",
        "mean RNFL thickness (um)",
        "mean sensitivity, first exam (dB)",
    )
    _legend(ax, loc="lower right")
    hidden = int(g["size"].sum() - shown["size"].sum())
    _save(
        fig,
        project,
        "structure_function",
        "Structure and function at baseline",
        f"{MAIN}\nCells with fewer than 5 patients are not drawn ({hidden} eyes).",
    )


def slope_by_rnfl(project, tables, settings):
    d = tables("slope_by_rnfl")
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.6), layout="constrained", sharey=True)
    for ax, (k, title) in zip(
        axes,
        {
            "beta_star": "At equal true baseline sensitivity (primary)",
            "b3": "At equal age and IOP only",
        }.items(),
        strict=True,
    ):
        p, color = d[d.estimand == k], KINDS[k][1]
        ax.fill_between(p.rnfl_um, p.low, p.high, color=color, alpha=0.18, linewidth=0)
        ax.plot(p.rnfl_um, p.db_per_year, color=color, linewidth=2)
        ax.axhline(0, color=INK, linewidth=0.8)
        ax.axvspan(p.rnfl_um.min(), 60, color=MUTED, alpha=0.10, linewidth=0)
        _style(
            ax,
            title,
            "baseline RNFL (um)",
            "change of mean sensitivity (dB/year)" if k == "beta_star" else "",
        )
    axes[0].annotate(
        "60 um or less",
        (47, axes[0].get_ylim()[0]),
        (0, 4),
        textcoords="offset points",
        fontsize=7.5,
        color=MUTED,
    )
    _save(
        fig,
        project,
        "slope_by_rnfl",
        "Model-estimated mean change by baseline RNFL, observed range only",
        f"{MAIN}\nAn observational association, not a cause. Bands: 95% patient bootstrap.",
    )


def estimands(project, tables, settings):
    d = tables("estimates")
    d = d[(d.analysis == "main") & (d.predictor == "rnfl")].set_index("estimand")
    fig, ax = plt.subplots(figsize=(8.6, 2.9), layout="constrained")
    rows = [(k, *KINDS[k]) for k in KINDS] + [("unadjusted", "Supplement: no adjustment", MUTED, "D")]
    for i, (k, _, color, marker) in enumerate(rows):
        r = d.loc[k]
        ax.hlines(i, r.low, r.high, color=color, linewidth=2)
        ax.plot(r.estimate, i, marker, color=color, markersize=8)
        ax.annotate(
            f"{r.estimate:+.3f} ({r.low:+.3f} to {r.high:+.3f})",
            (r.estimate, i),
            (0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color=INK,
        )
    ax.axvline(0, color=INK, linewidth=0.9)
    for x in (-settings["reference_size"], settings["reference_size"]):
        ax.axvline(x, color=MUTED, linewidth=0.9, linestyle=(0, (4, 3)))
    ax.set_yticks(range(len(rows)), [r[1] for r in rows])
    ax.set_ylim(len(rows) - 0.5, -0.7)
    _style(ax, "", UNIT)
    _save(
        fig,
        project,
        "estimands",
        "E1: the three planned estimands together",
        f"{MAIN}\n95% patient bootstrap. Dashed: reference size, set before fitting, not validated.",
    )


def _comparison(project, tables, settings, names, name, heading, note):
    d = tables("estimates")
    d = d[d.predictor == "rnfl"]
    groups = []
    for key, label in names.items():
        part = d[d.analysis == key].set_index("estimand")
        groups.append(
            (f"{label}\n{int(part.eyes.iloc[0])} eyes, {int(part.patients.iloc[0])} patients", part)
        )
    fig, ax = plt.subplots(figsize=(8.8, 1.3 + 0.85 * len(groups)), layout="constrained")
    _intervals(ax, d, groups, reference=settings["reference_size"])
    _style(ax, "", UNIT)
    fig.legend(
        *ax.get_legend_handles_labels(),
        loc="outside upper right",
        ncols=3,
        fontsize=7.5,
        frameon=False,
        labelcolor=INK,
    )
    _save(fig, project, name, heading, note)


def floor_sensitivity(project, tables, settings):
    _comparison(
        project,
        tables,
        settings,
        {"main": "All RNFL values", "above_floor": "RNFL above 60 um"},
        "floor_sensitivity",
        "Leaving out eyes near the RNFL floor",
        "GRAPE open-angle eyes, Octopus 900 G1. The plan fixed the 60 um limit. 95% patient bootstrap.",
    )


def cohort_sensitivity(project, tables, settings):
    names = {
        "main": "Main analysis",
        "with_angle_closure": "Angle-closure eyes added",
        "unseen_as_low": "Not seen counted as -5 dB",
        "few_unseen": "10% or fewer unseen at baseline",
        "two_exam_baseline": "Baseline = mean of two exams*",
    }
    _comparison(
        project,
        tables,
        settings,
        names,
        "cohort_sensitivity",
        "Other sensitivity analyses",
        "GRAPE, Octopus 900 G1. 95% patient bootstrap intervals.\n*Changes the later-exams estimate; "
        "the other two are refitted in the same eyes, all with 3 or more exams.",
    )


def missing_data(project, tables, settings):
    d = tables("estimates")
    main = d[(d.analysis == "main") & (d.predictor == "rnfl")].set_index("estimand")
    imputed = tables("imputation").set_index("estimand")
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 3.5), layout="constrained", width_ratios=[2, 1])
    _intervals(a, None, [("Complete cases\n237 eyes", main), ("Imputed\n254 eyes", imputed)])
    _style(a, "", "dB/year per 10 um")
    fig.legend(
        *a.get_legend_handles_labels(),
        loc="outside upper right",
        ncols=3,
        fontsize=7.5,
        frameon=False,
        labelcolor=INK,
    )
    t = tables("imputation_trace")
    b.fill_between(
        t.iteration, t.b3_mean - t.b3_sd, t.b3_mean + t.b3_sd, color=ORANGE, alpha=0.18, linewidth=0
    )
    b.plot(t.iteration, t.b3_mean, color=ORANGE, linewidth=2)
    _style(b, "b3 during imputation: mean and SD of 20 chains", "round", "dB/year per 10 um")
    _save(
        fig,
        project,
        "missing_data",
        "Imputing RNFL for the 17 eyes without it",
        "GRAPE open-angle eyes, Octopus 900 G1. 20 imputed data sets. Assumes missing at random.",
    )


def diagnostics(project, tables, settings):
    r = _artifact(project, "residuals")
    loo = _artifact(project, "leave_one_out")
    fig, axes = plt.subplots(2, 2, figsize=(9.6, 6.4), layout="constrained")
    a, b, c, e = axes.flat
    band = pd.qcut(r.fitted, 12)
    g = r.groupby(band, observed=True).agg(
        x=("fitted", "mean"), m=("residual", "mean"), s=("residual", "std")
    )
    a.fill_between(g.x, g.m - g.s, g.m + g.s, color=BLUE, alpha=0.18, linewidth=0)
    a.plot(g.x, g.m, "-o", color=BLUE, markersize=5)
    a.axhline(0, color=INK, linewidth=0.8)
    _style(
        a,
        "Residuals by fitted value: mean and SD in 12 bands",
        "fitted mean sensitivity (dB)",
        "residual (dB)",
    )
    q = np.linspace(0.005, 0.995, 100)
    z, x = stats.norm.ppf(q), np.quantile(r.residual / r.residual.std(), q)
    b.plot([-2.6, 2.6], [-2.6, 2.6], color=MUTED, linewidth=1)
    b.plot(z, x, color=BLUE, linewidth=2)
    _style(
        b, "Normal plot of residuals (0.5th to 99.5th percentile)", "normal quantile", "standardised residual"
    )
    d = tables("diagnostic_spread")
    c.bar(range(len(d)), d.residual_sd, width=0.6, color=BLUE)
    c.set_xticks(
        range(len(d)),
        [f"{lo:g} to {hi:g}" for lo, hi in zip(d.baseline_from_db, d.baseline_to_db, strict=True)],
    )
    for i, v in enumerate(d.residual_sd):
        c.annotate(f"{v:.2f}", (i, v), (0, 3), textcoords="offset points", ha="center", fontsize=8, color=INK)
    _style(
        c, "Residual SD by quarter of baseline sensitivity", "mean sensitivity at the first exam (dB)", "dB"
    )
    main = tables("estimates")
    main = main[(main.analysis == "main") & (main.predictor == "rnfl")].set_index("estimand")
    bins = np.linspace(-1, 1, 41)
    for k, (label, color, _) in KINDS.items():
        shift = (loo[k] - main.estimate[k]) / main.bootstrap_se[k]
        counts, _ = np.histogram(shift.clip(-1, 1), bins)
        e.step(bins[:-1], counts, where="post", color=color, linewidth=1.8, label=label)
    _legend(e, loc="upper right")
    _style(e, "Change when one patient is left out", "bootstrap standard errors", "patients")
    _save(fig, project, "diagnostics", "Diagnostics of the main E1 model", MAIN)


SCENARIOS = {
    "confounded": "Confounded (acceptance)",
    "null": "Null",
    "positive": "Positive",
    "negative": "Negative",
    "strong_structure_function": "Strong structure-function link",
    "high_noise": "High noise",
    "small_slope_variance": "Small slope variance",
    "many_patients": "1,024 patients",
    "noise_grows_with_damage": "Noise grows with damage*",
    "skewed_slopes": "Skewed slopes*",
    "rnfl_floor": "RNFL floor*",
    "missing_rnfl": "Missing RNFL",
}


def synthetic_recovery(project, tables, settings):
    d = tables("validation_recovery")
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 5.2), layout="constrained", sharey=True)
    place = {s: i for i, s in enumerate(SCENARIOS)}
    marks = [
        ("full", "Full structure", BLUE, "o", -0.14),
        ("plan", "After the plan's simplification", ORANGE, "s", 0.14),
    ]
    for structure, label, color, marker, shift in marks:
        p = d[(d.estimand == "beta_star") & (d.structure == structure)]
        y = p.scenario.map(place) + shift
        a.hlines(y, p.bias - 2 * p.bias_mcse, p.bias + 2 * p.bias_mcse, color=color, linewidth=1.8)
        a.plot(p.bias, y, marker, color=color, markersize=5.5, label=label)
        if structure == "full":
            b.plot(
                100 * p.singular,
                y - shift,
                marker,
                color=color,
                markersize=5.5,
                label="Full structure is singular",
            )
        else:
            b.plot(
                100 * p.simplified,
                y - shift,
                marker,
                color=color,
                markersize=5.5,
                label="Plan would simplify",
            )
    a.axvline(0, color=INK, linewidth=0.9)
    a.set_yticks(range(len(place)), SCENARIOS.values())
    a.set_ylim(len(place) - 0.5, -0.5)
    _style(a, "Bias of the primary estimand, with 2 Monte Carlo SEs", "dB/year per 10 um")
    _style(b, "Fits at the edge of the model", "% of synthetic data sets")
    b.set_xlim(0, 100)
    _legend(a, loc="lower left")
    _legend(b, loc="lower right")
    _save(
        fig,
        project,
        "synthetic_recovery",
        "Does the method recover a known answer?",
        f"{SYNTHETIC}\n*The model is wrong on purpose. 2,000 data sets each (300 for 1,024 patients).",
    )


def precision(project, tables, settings):
    d = tables("precision").drop_duplicates(
        [
            "varied",
            "residual_sd",
            "slope_sd",
            "between_eye_share",
            "followup_multiplier",
            "rnfl_sd_multiplier",
        ]
    )
    text = {
        "residual_sd": "Noise {:g} dB",
        "slope_sd": "Slope SD {:g} dB/year",
        "between_eye_share": "Shared by the eyes: {:.0%}",
        "followup_multiplier": "Follow-up x {:g}",
        "rnfl_sd_multiplier": "RNFL spread x {:g}",
    }
    d = d[(d.varied == "base") | d.varied.isin(text)]
    names = [
        "Base case" if r.varied == "base" else text[r.varied].format(getattr(r, r.varied))
        for r in d.itertuples()
    ]
    fig, ax = plt.subplots(figsize=(8.0, 4.4), layout="constrained")
    y = np.arange(len(d))
    ax.hlines(y, 0, d.smallest_with_80_percent_power, color=BLUE, linewidth=1.6)
    ax.plot(d.smallest_with_80_percent_power, y, "o", color=BLUE, markersize=7)
    for i, v in enumerate(d.smallest_with_80_percent_power):
        ax.annotate(
            f"{v:.2f}", (v, i), (8, 0), textcoords="offset points", va="center", fontsize=8, color=INK
        )
    ax.axvline(settings["reference_size"], color=ORANGE, linewidth=1.4)
    ax.annotate(
        "reference size",
        (settings["reference_size"], -0.75),
        (4, 0),
        textcoords="offset points",
        fontsize=7.5,
        color=MUTED,
    )
    ax.set_yticks(y, names)
    ax.set_ylim(len(d) - 0.5, -1.1)
    ax.set_xlim(0, None)
    _style(ax, "", f"smallest b3 with 80% power ({UNIT})")
    _save(
        fig,
        project,
        "precision",
        "What GRAPE could detect, worked out before fitting",
        f"{MAIN}\nAssumed variances, no outcome used. The primary estimand is less precise than b3.",
    )


BEFORE = (rnfl_distribution, precision, synthetic_recovery)
AFTER = (
    structure_function,
    slope_by_rnfl,
    estimands,
    floor_sensitivity,
    cohort_sensitivity,
    missing_data,
    diagnostics,
)


def draw(project, settings):
    folder = project.results / "phase4a"

    def tables(name):
        return pd.read_csv(folder / f"{name}.csv", keep_default_na=False, na_values=[""])

    for figure in BEFORE + (AFTER if (folder / "estimates.csv").exists() else ()):
        figure(project, tables, settings)
