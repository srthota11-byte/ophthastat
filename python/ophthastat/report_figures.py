"""The eight figures of the integrated report, drawn from committed aggregate tables only.

They carry no heading, because the report gives each one a numbered caption. Nothing is fitted here.
"""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import NAMES, _style
from .phase4a_figures import GREEN, KINDS, _intervals
from .phase6a_figures import METHODS

WIDTH = 6.9  # inches, the text width of the report
PALE = "#c9c9c9"
RNFL = "dB/year of mean sensitivity per 10 µm of thicker baseline RNFL"


def _axis(ax, title="", x="", y=""):
    _style(ax, title, x, y)
    ax.title.set_fontsize(9.5)
    ax.xaxis.label.set(fontsize=8.5, color=INK)
    ax.yaxis.label.set(fontsize=8.5, color=INK)
    ax.tick_params(labelsize=8.5, labelcolor=INK)


def _legend(ax, columns, drop):
    ax.legend(fontsize=8.5, frameon=False, labelcolor=INK, loc="upper center",
              bbox_to_anchor=(0.5, drop), ncols=columns, handletextpad=0.4, columnspacing=1.4)  # fmt: skip


def _note(ax, text, x, y, dx=5, dy=0, **options):
    ax.annotate(text, (x, y), (dx, dy), textcoords="offset points", fontsize=8.5, color=INK,
                **({"va": "center"} | options))  # fmt: skip


def _box(ax, x, y, w, h, heading, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.1",
                                facecolor="white", edgecolor=color, linewidth=1.6))  # fmt: skip
    ax.text(x + 0.12, y + h - 0.16, heading, fontsize=8.6, fontweight="bold", color=INK, va="top")
    ax.text(x + 0.12, y + h - 0.42, "\n".join(lines), fontsize=8, color=INK, va="top", linespacing=1.4)


def workflow(t):
    """What is real, what is synthetic, and what stays closed."""
    counts = t("counts").set_index("dataset")
    parts = t("partition_counts").set_index(["cohort", "partition"]).patients
    main = t("phase4a/estimates").query("analysis == 'main' and estimand == 'beta_star'").iloc[0]
    trained = t("phase2/cohorts").set_index("data").loc["training exams (rate cohort)"]
    u, g = counts.loc["uwhvf"], counts.loc["grape"]
    fig, ax = plt.subplots(figsize=(WIDTH, 4.7), layout="constrained")
    ax.set(xlim=(-0.04, 9.24), ylim=(0, 6.3))
    ax.axis("off")
    w, columns = 2.9, (0, 3.15, 6.3)
    for x, color, name in zip(
        columns, (BLUE, ORANGE, GREEN), ("REAL DATA", "REAL DATA", "SIMULATED DATA"), strict=True
    ):
        ax.text(x + 0.02, 6.2, name, fontsize=8.6, fontweight="bold", color=INK, va="top")
        ax.plot([x, x + w], [5.86, 5.86], color=color, linewidth=3, solid_capstyle="butt")
    first = [
        ("UWHVF visual fields", [f"{u.patients:,} record numbers", f"{u.exams:,} exams", "Diagnosis not recorded"]),
        ("GRAPE glaucoma eyes", [f"{g.patients:,} patients, {g.eyes:,} eyes", f"{g.exams:,} exams", "RNFL measured once"]),
        ("Known truth", ["Synthetic eyes and trials", "Parameters from papers", "Every effect hypothetical"]),
    ]  # fmt: skip
    second = [
        ("Development part", [f"{int(trained.patients):,} patients used in models", "Nested mixed models", "10-fold patient-level CV"]),
        ("Open-angle eyes", [f"{main.patients} patients, {main.eyes} eyes", "Three estimands", "Patient-level bootstrap"]),
        ("Two uses", ["Check the estimators", "Simulate trial designs", "Power and Type I error"]),
    ]  # fmt: skip
    third = [
        ("A. Forecast accuracy", ["Internal development", "result"]),
        ("B. Association", ["Observational,", "not causal"]),
        ("C. Checks   D. Trials", ["Never evidence that a", "treatment works"]),
    ]
    for x, color, rows in zip(
        columns, (BLUE, ORANGE, GREEN), zip(first, second, third, strict=True), strict=True
    ):
        for (heading, lines), y, h in zip(rows, (4.45, 2.6, 1.05), (1.25, 1.25, 0.95), strict=True):
            _box(ax, x, y, w, h, heading, lines, color)
        for top, bottom in ((4.45, 3.85), (2.6, 2.0)):
            ax.add_patch(FancyArrowPatch((x + w / 2, top - 0.03), (x + w / 2, bottom + 0.03),
                                         arrowstyle="-|>", mutation_scale=11, color=MUTED))  # fmt: skip
    ax.add_patch(FancyBboxPatch((0, 0.05), 9.2, 0.62, boxstyle="round,pad=0,rounding_size=0.1",
                                facecolor="#f3f3f3", edgecolor=MUTED, linestyle=(0, (4, 3))))  # fmt: skip
    protected = parts[("all exams", "protected")]
    ax.text(0.12, 0.36, f"Closed: {protected:,} protected UWHVF record numbers. No outcome opened, no hypothesis tested.",
            fontsize=8.6, color=INK, va="center")  # fmt: skip
    return fig


def forecasts(t):
    d = t("phase2/cv_performance")
    d = d[(d.task == "min3") & (d.use == "own_eye")].set_index("model")
    g = t("phase2/cv_differences")
    g = g[(g.task == "min3") & (g.model == "M3 own_eye") & (g.loss == "MAE")]
    g = g.assign(name=g.comparator.str[:2]).set_index("name")
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 2.9), layout="constrained", width_ratios=[1.15, 1])
    order = ["M0", "M1", "M2", "M3", "M7"]
    for i, m in enumerate(order):
        r, color = d.loc[m], BLUE if m == "M3" else MUTED
        a.hlines(i, r.mae_low, r.mae_high, color=color, linewidth=2)
        a.plot(r.mae, i, "o", color=color, markersize=7)
        _note(a, f"{r.mae:.2f}", r.mae, i, 0, 6, ha="center", va="bottom")
    a.set_yticks(range(5), [NAMES[m] for m in order])
    a.set(ylim=(4.5, -0.6), xlim=(1.4, 2.6))
    _axis(a, "Error", "mean absolute error (dB), lower is better")
    others = ["M0", "M1", "M2", "M7"]
    for i, m in enumerate(others):
        r = g.loc[m]
        b.hlines(i, r.gain_low, r.gain_high, color=BLUE, linewidth=2)
        b.plot(r.gain, i, "o", color=BLUE, markersize=7)
        _note(b, f"{r.gain:.3f}", max(r.gain_high, 0.1), i, 6)
    b.axvline(0, color=INK, linewidth=0.9)
    b.axvline(0.1, color=ORANGE, linewidth=1.4, linestyle=(0, (4, 3)))
    _note(b, "dashed: 0.10 dB\npractical reference", 0.1, 2.5, 30)
    b.set_yticks(range(4), [f"over {m}" for m in others])
    b.set(ylim=(3.5, -0.6), xlim=(-0.05, 1.05))
    _axis(b, "Gain of M3", "reduction in error (dB)")
    return fig


def reliability(t):
    d = t("phase2/slope_reliability_observed").query("by == 'years'")
    fig, ax = plt.subplots(figsize=(WIDTH, 2.8), layout="constrained")
    ax.bar(range(len(d)), 100 * d.median_reliability, width=0.62, color=BLUE)
    for i, r in enumerate(d.itertuples()):
        _note(
            ax,
            f"{100 * r.median_reliability:.0f}%",
            i,
            100 * r.median_reliability,
            0,
            3,
            ha="center",
            va="bottom",
        )
    ax.set_xticks(
        range(len(d)), [f"{r.group.replace('>8', 'over 8')}\n{r.eyes:,} eyes" for r in d.itertuples()]
    )
    ax.set_ylim(0, 105)
    _axis(ax, "", "years of follow-up", "median reliability (%)")
    ax.grid(axis="x", visible=False)
    return fig  # fmt: skip


def estimands(t):
    d = t("phase4a/estimates").query("analysis == 'main' and predictor == 'rnfl'").set_index("estimand")
    rows = {"beta_star": "Equal true baseline\nsensitivity (primary)",
            "later": "Later exams, equal observed\nbaseline sensitivity (alternative)",
            "b3": "Equal age and IOP only,\nno baseline sensitivity"}  # fmt: skip
    fig, ax = plt.subplots(figsize=(WIDTH, 2.5), layout="constrained")
    for i, k in enumerate(rows):
        r, (_, color, marker) = d.loc[k], KINDS[k]
        ax.hlines(i, r.low, r.high, color=color, linewidth=2.4)
        ax.plot(r.estimate, i, marker, color=color, markersize=8)
        _note(ax, f"{r.estimate:+.3f} ({r.low:+.3f} to {r.high:+.3f})".replace("-", "−"), 0.33, i)
    ax.axvline(0, color=INK, linewidth=0.9)
    ax.set_yticks(range(3), rows.values())
    ax.set(ylim=(2.5, -0.5), xlim=(-0.05, 0.56))
    ax.set_xticks([0, 0.1, 0.2, 0.3])
    _axis(ax, "", RNFL)
    return fig


def sensitivity(t):
    names = {"main": "Main analysis", "above_floor": "RNFL above 60 µm only",
             "with_angle_closure": "Angle closure added", "few_unseen": "Few unseen locations",
             "unseen_as_low": "Unseen set to −1 dB", "two_exam_baseline": "Baseline from 2 exams"}  # fmt: skip
    d = t("phase4a/estimates")
    d = d[(d.predictor == "rnfl") & d.estimand.isin(KINDS)]
    s = t("phase4a/bootstrap_stability").set_index(["analysis", "model"]).singular
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(WIDTH, 4.5), layout="constrained", width_ratios=[1.6, 1], sharey=True
    )
    groups = [
        (f"{name}\n{part.eyes.iloc[0]} eyes", part)
        for k, name in names.items()
        for part in [d[d.analysis == k].set_index("estimand")]
    ]
    _intervals(a, None, groups, label_values=False)
    _axis(a, "Estimates", "dB/year per 10 µm of thicker RNFL")
    _legend(a, 1, -0.13)
    for offset, model, color, label in (
        (-0.17, "all exams", BLUE, "all exams (primary)"),
        (0.17, "later exams", GREEN, "later exams"),
    ):
        share = [100 * s[(k, model)] for k in names]
        b.barh([i + offset for i in range(len(names))], share, height=0.3, color=color, label=label)
        for i, v in enumerate(share):
            _note(b, f"{v:.0f}%", v, i + offset, 3)
    b.axvline(5, color=ORANGE, linewidth=1.4, linestyle=(0, (4, 3)), label="limit in the plan, 5%")
    b.set_xlim(0, 118)
    b.set_xticks([0, 25, 50, 75, 100])
    _axis(b, "Instability", "singular bootstrap refits (%)")
    b.tick_params(labelleft=False)
    b.grid(axis="y", visible=False)
    _legend(b, 1, -0.13)
    return fig


def _sizes(t):
    d = t("phase6a/sample_size")
    return d[d.target_power == 0.8].set_index(["scenario", "method"])


def noise(t):
    d = _sizes(t)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.1), layout="constrained")
    levels = {"base": 0.94, "noise_150": 1.50, "noise_197": 1.97}
    for m in ("mixed", "two_stage", "event"):
        label, color, marker = METHODS[m]
        part = pd.DataFrame({x: d.loc[(k, m)] for k, x in levels.items()}).T.dropna(subset=["per_arm"])
        ax.plot(part.index, part.per_arm.astype(float), color=color, linewidth=2)
        ax.vlines(part.index, part.per_arm_low.astype(float), part.per_arm_high.astype(float), color=color)
        ax.plot(part.index, part.per_arm.astype(float), marker, color=color, markersize=7, label=label)
        for x, v in part.per_arm.items():
            below = m == "mixed"
            _note(ax, f"{v:,.0f}", x, v, 0, -7 if below else 7, ha="center", va="top" if below else "bottom")
    ax.set_xticks(list(levels.values()), [f"{x:.2f}" for x in levels.values()])
    ax.set(ylim=(0, 2600), xlim=(0.8, 2.1))
    _axis(ax, "", "measurement noise, SD of mean deviation (dB)", "patients per arm, 80% power")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    _legend(ax, 3, -0.2)
    return fig


def schedules(t):
    d = _sizes(t)
    rows = {"base": ("9 even", 0, 1), "visits_clustered_9_24": ("9 clustered", 1, 1),
            "visits_even_5_24": ("5 even", 0, 1), "visits_clustered_5_24": ("5 clustered", 1, 1),
            "visits_ukgts": ("16, UKGTS timing", 2, 1)}  # fmt: skip
    kinds = (("evenly spaced", BLUE, "o"), ("clustered at start and end", ORANGE, "s"), ("UKGTS timetable", GREEN, "^"))  # fmt: skip
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3), layout="constrained")
    for i, (label, color, marker) in enumerate(kinds):
        part = d.loc[[(k, "mixed") for k, v in rows.items() if v[1] == i]]
        ax.plot(part.total_randomised, part.planned_exams, marker, color=color, markersize=9, label=label)
    for k, (name, _, side) in rows.items():
        r = d.loc[(k, "mixed")]
        _note(ax, f"{name}: {r.total_randomised:,.0f} patients, {r.planned_exams:,.0f} exams",
              r.total_randomised, r.planned_exams, 8 * side)  # fmt: skip
    ax.set(xlim=(500, 1750), ylim=(3500, 10200))
    _axis(ax, "", "patients in both arms, 80% power", "planned exams in both arms")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter("{x:,.0f}")
    _legend(ax, 3, -0.2)
    return fig


def dropout(t):
    rows = {"missing_none": "No dropout", "missing_random_20": "20%, at random",
            "missing_observed_20": "20%, more after\nobserved worsening",
            "missing_latent_10": "10%, more in true\nfast progressors",
            "missing_latent_20": "20%, more in true\nfast progressors"}  # fmt: skip
    d = t("phase6a/estimation").set_index(["scenario", "method"])
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(WIDTH, 3.6), layout="constrained", sharey=True, width_ratios=[1.35, 1]
    )
    for m, offset in (("mixed", -0.17), ("two_stage", 0.17)):
        label, color, marker = METHODS[m]
        part = d.loc[[(k, m) for k in rows]]
        y = [i + offset for i in range(len(rows))]
        a.barh(y, part.bias_percent, height=0.3, color=color, label=label)
        for v, i in zip(part.bias_percent, y, strict=True):
            text = f"{v:+.1f}%".replace("-", "−")
            _note(a, text, min(v, 0) if v < 1 else v, i, -4 if v < 1 else 4, ha="right" if v < 1 else "left")
        error = 1.96 * 100 * part.coverage_mcse
        b.errorbar(100 * part.coverage, y, xerr=error, fmt=marker, color=color, markersize=6, linewidth=1.6)
    a.axvline(0, color=INK, linewidth=0.9)
    b.axvline(95, color=ORANGE, linewidth=1.4, linestyle=(0, (4, 3)))
    a.set_yticks(range(len(rows)), rows.values())
    a.set(ylim=(len(rows) - 0.5, -0.5), xlim=(-40, 9))
    b.set_xlim(86, 97)
    _axis(a, "Bias of the estimated effect", "% of the true effect")
    _axis(b, "Coverage of the 95% interval", "% (dashed: 95%)")
    b.tick_params(labelleft=False)
    for ax in (a, b):
        ax.grid(axis="y", visible=False)
    _legend(a, 2, -0.17)
    return fig


FIGURES = {
    "1_workflow": workflow,
    "2_forecast_accuracy": forecasts,
    "3_slope_reliability": reliability,
    "4_rnfl_estimands": estimands,
    "5_rnfl_sensitivity": sensitivity,
    "6_noise_and_trial_size": noise,
    "7_schedules": schedules,
    "8_dropout": dropout,
}


def draw(project) -> list[str]:
    """Draw every figure and return the result files that were read."""
    used = set()

    def table(name):
        used.add(f"{name}.csv")
        return pd.read_csv(project.production_results / f"{name}.csv", keep_default_na=False, na_values=[""])

    out = project.results / "report" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    for name, make in FIGURES.items():
        fig = make(table)
        fig.savefig(out / f"{name}.png", dpi=220, facecolor="white", metadata={"Software": None})
        plt.close(fig)
    return sorted(used)
