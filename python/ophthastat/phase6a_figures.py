"""Phase 6A figures, drawn from the aggregate tables only."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import trial_data as data
from . import trial_theory as theory
from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import _style

GREEN, PINK, VIOLET = "#1baf7a", "#d6409f", "#7a5af5"
METHODS = {
    "mixed": ("Mixed model", BLUE, "o"),
    "two_stage": ("Two-stage slopes", ORANGE, "s"),
    "event": ("Event, log-rank", GREEN, "^"),
    "mixed_events_set_aside": ("Mixed model, later exams set aside", VIOLET, "D"),
}
ENDPOINTS = {
    "md": ("MD slope", BLUE, "o"),
    "rnfl": ("RNFL slope", ORANGE, "s"),
    "hochberg": ("At least one, Hochberg", GREEN, "^"),
    "joint": ("Joint test", PINK, "D"),
    "both": ("Both", INK, "v"),
}
LITERATURE = "Literature-based parameters."
OBSERVATIONAL = "UWHVF-informed: observational, unrecorded care, not untreated glaucoma."


def _save(fig, project, settings, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(f"{settings['label']} {note}", fontsize=7.5, color=MUTED, x=0.012, ha="left")
    path = project.results / "phase6a" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _legend(ax, **options):
    ax.legend(fontsize=7.5, frameon=False, labelcolor=INK, **options)


def _legend_below(ax, columns=4, drop=-0.1):
    _legend(ax, loc="upper center", bbox_to_anchor=(0.5, drop), ncols=columns)


def _rows(ax, d, value, low, high, methods, scale=1.0):
    """One row per scenario, one mark per method."""
    order = d.drop_duplicates("scenario")
    place = {s: i for i, s in enumerate(order.scenario)}
    shown = [m for m in methods if (d.method == m).any()]
    for k, m in enumerate(shown):
        part = d[(d.method == m) & d[value].notna()]
        label, color, marker = methods[m]
        y = part.scenario.map(place) + (k - (len(shown) - 1) / 2) * min(0.24, 0.8 / len(shown))
        ax.hlines(y, part[low] * scale, part[high] * scale, color=color, linewidth=1.6)
        ax.plot(part[value] * scale, y, marker, color=color, markersize=4.5, label=label)
    ax.set_yticks(range(len(place)), order.name)
    ax.set_ylim(len(place) - 0.5, -0.5)
    return place


def _band(ax, low, high):
    ax.axvspan(4.5, 5.5, color="#e8eef7", zorder=0)
    ax.axvline(5, color=MUTED, linewidth=1)
    ax.set_xlim(low, high)
    ax.tick_params(axis="y", labelsize=7.5)


def type_i(project, settings, t):
    d = t("type_i_error")
    per_arm = settings["run"]["per_arm"]
    d = d[d.per_arm == per_arm]
    lit = d[(d.family == "literature") & d.method.isin(METHODS)]
    note = (f"Every design with its effect set to zero. First run, {int(lit.replicates.iloc[0]):,} trials each, "
            f"{per_arm} per arm. Shaded: 4.5% to 5.5%. Rechecks are in the table.")  # fmt: skip
    fig, ax = plt.subplots(figsize=(9, 11), layout="constrained")
    _rows(ax, lit, "type_i_error", "low", "high", METHODS, 100)
    _band(ax, 3.5, 6.5)
    _style(ax, "Literature-based designs", "Type I error (%), 95% interval")
    _legend_below(ax, 2, drop=-0.05)
    _save(fig, project, settings, "type_i_error", "Type I error by design and method",
          note.replace("400 per arm. ", "400 per arm.\n"))  # fmt: skip

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(15, 5), layout="constrained", width_ratios=[1, 1, 0.8])
    _rows(a, d[(d.family == "uwhvf") & d.method.isin(METHODS)], "type_i_error", "low", "high", METHODS, 100)
    _band(a, 3.5, 6.5)
    _style(a, "UWHVF-informed designs", "Type I error (%), 95% interval")
    _legend_below(a, 3, -0.13)
    sf = d[(d.group == "two endpoints") & d.method.isin(ENDPOINTS)]
    _rows(b, sf, "type_i_error", "low", "high", ENDPOINTS, 100)
    _band(b, 0, 6.5)
    _style(b, "Two synthetic endpoints, no effect on either", "Type I error (%), 95% interval")
    _legend_below(b, 3, -0.13)
    wrong = d[d.target == "wrong on purpose"]
    wrong = wrong[~wrong.scenario.str.startswith("sf_") | (wrong.scenario == "sf_equal")]
    names = {"pooled_regression": "Rate differences ignored", "eyes_as_patients": "Eyes counted as patients",
             "either_unadjusted": "Two tests, no correction"}  # fmt: skip
    designs = {"base": "base case", "noise_197": "noise 1.97 dB", "two_eyes_085": "rates correlated 0.85",
               "two_eyes_visit": "shared visit noise", "sf_equal": "MD and RNFL"}  # fmt: skip
    c.barh(range(len(wrong)), wrong.type_i_error * 100, color="#c9c9c9", height=0.6)
    for i, v in enumerate(wrong.type_i_error * 100):
        c.annotate(
            f"{v:.1f}%", (v, i), (4, 0), textcoords="offset points", va="center", fontsize=8, color=INK
        )
    c.set_yticks(range(len(wrong)), wrong.method.map(names) + "\n(" + wrong.scenario.map(designs) + ")")
    c.invert_yaxis()
    c.margins(x=0.15)
    c.axvline(5, color=MUTED, linewidth=1)
    _style(c, "Deliberately wrong analyses", "Type I error (%)")
    c.tick_params(axis="y", labelsize=7.5)
    _save(fig, project, settings, "type_i_error_other", "Type I error: other designs and wrong methods", note)


def closed_form(project, settings, t):
    d = t("closed_form_power")
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.9), layout="constrained")
    a.plot([0, 100], [0, 100], color=INK, linewidth=1)
    limit = settings["validation"]["tolerance_mcse"]
    b.axhspan(-limit, limit, color="#e8eef7", zorder=0)
    b.axhline(0, color=INK, linewidth=1)
    for m in ("two_stage", "mixed"):
        label, color, marker = METHODS[m]
        for exact in (True, False):
            p = d[(d.method == m) & (d.formula_exact == exact)]
            fill = color if exact else "none"
            text = f"{label}, {'normal' if exact else 'exponential'} slopes"
            a.plot(p.closed_form_power * 100, p.simulated_power * 100, marker, color=color, markerfacecolor=fill,
                   markersize=6, label=text)  # fmt: skip
            b.plot(p.closed_form_power * 100, p.difference_in_mcse, marker, color=color, markerfacecolor=fill,
                   markersize=6)  # fmt: skip
    low = d.closed_form_power.min() * 100 - 5
    a.set(xlim=(low, 100), ylim=(low, 100))
    _legend(a, loc="upper left")
    _style(a, "Power", "closed form (%)", "simulated (%)")
    _style(
        b, "Difference in Monte Carlo standard errors", "closed-form power (%)", "simulated minus closed form"
    )
    _save(fig, project, settings, "closed_form", "Simulated power against the closed form",
          "Complete exams. The formula is exact for normal slopes and approximate for exponential ones.")  # fmt: skip


def power_curves(project, settings, t):
    d, flagged = t("power"), 0
    panels = [
        "base",
        "noise_197",
        "missing_observed_20",
        "missing_latent_20",
        "visits_clustered_9_24",
        "uwhvf",
    ]
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.6), layout="constrained", sharey=True)
    for ax, s in zip(axes.flat, panels, strict=True):
        part = d[d.scenario == s]
        for m in ("mixed", "two_stage", "event"):
            p = part[part.method == m].sort_values("per_arm")
            if p.empty:
                continue
            label, color, marker = METHODS[m]
            flag = bool(p.type_i_flag.any())
            flagged += flag
            ax.vlines(p.per_arm, p.low * 100, p.high * 100, color=color, linewidth=1.4)
            ax.plot(p.per_arm, p.power * 100, marker, linestyle="--" if flag else "-", color=color, markersize=4.5,
                    linewidth=1.6, label=label)  # fmt: skip
        for target in (80, 90):
            ax.axhline(target, color=MUTED, linewidth=0.8, linestyle=(0, (4, 3)))
        _style(ax, part.name.iloc[0], "patients per arm", "power (%)" if ax in axes[:, 0] else "")
        ax.set_ylim(0, 102)
    _legend(axes[0, 0], loc="lower right")
    extra = " Broken: Type I error flagged." if flagged else ""
    _save(fig, project, settings, "power_curves", "Power against the number of patients",
          f"30% slowing. {LITERATURE} Last panel {OBSERVATIONAL}{extra}")  # fmt: skip


def _sizes(t, target=0.8):
    d = t("sample_size")
    return d[(d.target_power == target) & d.in_simulated_range]


def measurement(project, settings, t):
    d = _sizes(t).set_index(["scenario", "method"])
    base = data.resolve(settings, "base")
    slope_var, gap = theory.average_arm_variance(base), data.true_difference(base)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained", width_ratios=[1, 1.15])
    grid = np.linspace(0, 2.1, 60)
    for name, style in (("even_9_24", "-"), ("clustered_9_24", "--")):
        info = 1 / theory.sxx(settings["schedules"][name])
        n = [theory.per_arm_normal(slope_var + s * s * info, gap, 0.8) for s in grid]
        a.plot(grid, n, style, color=MUTED, linewidth=1.5,
               label=f"closed form, no dropout, {'even' if style == '-' else 'clustered'} exams")  # fmt: skip
    for m in ("mixed", "two_stage"):
        label, color, marker = METHODS[m]
        for s, sd in (("base", 0.94), ("noise_150", 1.5), ("noise_197", 1.97)):
            if (s, m) not in d.index:
                continue
            r = d.loc[(s, m)]
            a.vlines(sd, r.per_arm_low, r.per_arm_high, color=color, linewidth=1.8)
            a.plot(sd, r.per_arm, marker, color=color, markersize=6, label=label if s == "base" else None)
    a.set_ylim(0)
    _legend(a, loc="upper left")
    _style(
        a, "Amount of noise, 9 exams in 24 months", "noise SD of one exam (dB)", "patients per arm, 80% power"
    )
    keep = ["base", "noise_severity", "noise_severity_corr", "noise_heavy", "noise_serial", "slopes_cv_050",
            "slopes_cv_071", "slopes_cv_125", "slopes_gaussian", "slopes_loggamma"]  # fmt: skip
    rows = _sizes(t)
    rows = rows[rows.scenario.isin(keep)].sort_values("scenario", key=lambda s: s.map(keep.index))
    _rows(b, rows, "per_arm", "per_arm_low", "per_arm_high", {m: METHODS[m] for m in ("mixed", "two_stage")})
    b.set_xlim(0)
    _style(b, "Kind of noise and spread of true rates", "patients per arm, 80% power, 95% interval")
    _save(fig, project, settings, "sample_size_noise", "Sample size against measurement variability",
          f"30% slowing. {LITERATURE}")  # fmt: skip


def effects(project, settings, t):
    e, n = t("estimation"), t("type_i_error")
    per_arm = settings["run"]["per_arm"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 3.8), layout="constrained")
    sizes = _sizes(t).set_index(["scenario", "method"])
    for m in ("mixed", "two_stage", "event"):
        label, color, marker = METHODS[m]
        null = n[(n.scenario == "base") & (n.method == m) & (n.per_arm == per_arm)].type_i_error.iloc[0]
        scenarios = ["effect_20", "base", "effect_50"]
        at = e[e.method == m].set_index("scenario").power
        a.plot([0, 20, 30, 50], [100 * null, *(100 * at[scenarios])], marker + "-", color=color, markersize=6,
               linewidth=1.8, label=label)  # fmt: skip
        found = [(x, sizes.loc[(s, m)]) for x, s in zip((20, 30, 50), scenarios, strict=True)
                 if (s, m) in sizes.index]  # fmt: skip
        b.plot([x for x, _ in found], [r.per_arm for _, r in found], marker + "-", color=color, markersize=6,
               linewidth=1.8)  # fmt: skip
        b.vlines([x for x, _ in found], [r.per_arm_low for _, r in found], [r.per_arm_high for _, r in found],
                 color=color, linewidth=1.8)  # fmt: skip
    a.axhline(5, color=MUTED, linewidth=0.8, linestyle=(0, (4, 3)))
    a.set_ylim(0, 102)
    _legend(a, loc="upper left")
    _style(a, f"Power with {per_arm} patients per arm", "slowing of true decline (%)", "power (%)")
    b.set_yscale("log")
    b.set_yticks([150, 300, 600, 1200, 2400], ["150", "300", "600", "1,200", "2,400"])
    b.minorticks_off()
    _style(b, "Patients per arm for 80% power", "slowing of true decline (%)", "log scale")
    _save(fig, project, settings, "treatment_effect", "Power and sample size against the size of the effect",
          f"{LITERATURE} 9 even exams in 24 months, 10% dropout.")  # fmt: skip


def schedules(project, settings, t):
    c = t("design_curves")
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), layout="constrained", sharey=True)
    colors = {5: ORANGE, 9: BLUE}
    s = _sizes(t).set_index(["scenario", "method"])
    marks = {(5, 18, "even"): "visits_even_5_18", (5, 24, "even"): "visits_even_5_24",
             (9, 18, "even"): "visits_even_9_18", (9, 24, "even"): "base",
             (9, 18, "clustered"): "visits_clustered_9_18", (9, 24, "clustered"): "visits_clustered_9_24"}  # fmt: skip
    for ax, noise in zip(axes, (0.94, 1.5, 1.97), strict=True):
        for exams, color in colors.items():
            for timing, style in (("even", "-"), ("clustered", "--")):
                p = c[(c.noise_sd == noise) & (c.exams == exams) & (c.timing == timing) & (c.power == 0.8)]
                ax.plot(p.months, p.per_arm, style, color=color, linewidth=1.8,
                        label=f"{exams} exams, {timing}" if noise == 0.94 else None)  # fmt: skip
        if noise == 0.94:
            for (exams, months, timing), name in marks.items():
                if (name, "mixed") in s.index:
                    fill = colors[exams] if timing == "even" else "white"
                    ax.plot(months, s.loc[(name, "mixed")].per_arm, "o", color=colors[exams], markerfacecolor=fill,
                            markersize=6)  # fmt: skip
        ax.set_yscale("log")
        ax.set_yticks([200, 500, 1000, 2000, 5000], ["200", "500", "1,000", "2,000", "5,000"])
        ax.minorticks_off()
        ax.set_xticks([12, 18, 24, 30, 36])
        _style(ax, f"Noise SD {noise:.2f} dB", "months of follow-up",
               "patients per arm, 80% power (log)" if noise == 0.94 else "")  # fmt: skip
    _legend(axes[0], loc="upper right")
    _save(fig, project, settings, "schedules", "Follow-up, number of exams and their timing",
          f"30% slowing. {LITERATURE} Lines: closed form, complete exams. Points: simulated mixed model, 10% dropout.")  # fmt: skip


def dropout(project, settings, t):
    e, sizes = t("estimation"), _sizes(t)
    order = ["missing_none", "base", "missing_random_20", "missing_observed_20", "missing_intermittent",
             "missing_latent_10", "missing_latent_20"]  # fmt: skip
    two = {m: METHODS[m] for m in ("mixed", "two_stage")}

    def pick(d):
        d = d[d.scenario.isin(order) & d.method.isin(two)]
        d = d.assign(name=d.name.where(d.scenario != "base", "10% dropout at random"))
        return d.sort_values("scenario", key=lambda s: s.map(order.index), kind="stable")

    e, sizes = pick(e), pick(sizes)
    spread = 196 * e.bias_mcse / e.truth
    e = e.assign(bias_low=e.bias_percent - spread, bias_high=e.bias_percent + spread)
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    _rows(a, e, "bias_percent", "bias_low", "bias_high", two)
    a.axvline(0, color=INK, linewidth=1)
    _style(a, "Bias of the estimated effect", "% of the true difference")
    half = 1.96 * e.coverage_mcse
    _rows(b, e.assign(cl=e.coverage - half, ch=e.coverage + half), "coverage", "cl", "ch", two, 100)
    b.axvline(95, color=INK, linewidth=1)
    _style(b, "Coverage of the 95% interval", "%")
    _rows(c, sizes, "per_arm", "per_arm_low", "per_arm_high", two)
    c.set_xlim(0)
    _style(c, "Patients per arm for 80% power", "patients per arm")
    for ax in (b, c):
        ax.set_yticklabels([])
    _legend_below(b, 2, -0.13)
    _save(fig, project, settings, "dropout", "Missing data",
          f"30% slowing. {LITERATURE} Bias and coverage at {settings['run']['per_arm']} per arm.")  # fmt: skip


def bias_coverage(project, settings, t):
    e = t("estimation")
    e = e[
        e.method.isin(["mixed", "two_stage", "mixed_events_set_aside"])
        & (e.family != "structure and function")
    ]
    spread = 196 * e.bias_mcse / e.truth
    half = 1.96 * e.coverage_mcse
    e = e.assign(
        bl=e.bias_percent - spread, bh=e.bias_percent + spread, cl=e.coverage - half, ch=e.coverage + half
    )
    e = e[e.family == "literature"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 10.5), layout="constrained")
    _rows(a, e, "bias_percent", "bl", "bh", METHODS)
    a.axvline(0, color=INK, linewidth=1)
    _style(a, "Bias", "% of the true difference, 95% interval")
    _rows(b, e, "coverage", "cl", "ch", METHODS, 100)
    b.axvline(95, color=INK, linewidth=1)
    b.set_yticklabels([])
    _style(b, "Coverage of the 95% interval", "%")
    a.tick_params(axis="y", labelsize=7)
    _legend_below(a, 3, -0.05)
    _save(fig, project, settings, "bias_coverage", "Bias and interval coverage",
          f"{LITERATURE} {settings['run']['per_arm']} per arm. UWHVF-informed rows are in the table.")  # fmt: skip


def burden(project, settings, t):
    d = _sizes(t)
    d = d[(d.method == "mixed") & (d.group.eq("visits") | d.scenario.eq("base"))]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained")
    for months, color in ((24, BLUE), (18, ORANGE)):
        p = d[d.months == months]
        a.plot(p.total_randomised, p.planned_exams, "o", color=color, markersize=8, label=f"{months} months")
        for r in p.itertuples():
            timing = (
                "UKGTS" if "ukgts" in r.scenario else "clustered" if "clustered" in r.scenario else "even"
            )
            left = r.scenario in ("base", "visits_even_5_24")  # these two have a neighbour on the right
            a.annotate(f"{int(r.exams_per_patient)} {timing}", (r.total_randomised, r.planned_exams),
                       (-7, -3) if left else (7, -3), textcoords="offset points", fontsize=8, color=INK,
                       ha="right" if left else "left")  # fmt: skip
    a.margins(0.14)
    _legend(a, loc="lower right")
    _style(a, "Designs with 80% power", "patients randomised, both arms", "planned exams, all patients")
    power = t("power")
    power = power[power.method == "mixed"]
    looks = {"base": (BLUE, "-", "9 even"), "visits_clustered_9_24": (BLUE, "--", "9 clustered"),
             "visits_even_5_24": (ORANGE, "-", "5 even"), "visits_clustered_5_24": (ORANGE, "--", "5 clustered"),
             "visits_ukgts": (GREEN, "-", "16, UKGTS timing")}  # fmt: skip
    for s, (color, style, label) in looks.items():
        p = power[power.scenario == s].sort_values("per_arm")
        exams = len(data.resolve(settings, s)["times"])
        b.plot(2 * p.per_arm * exams / 1000, p.power * 100, style, color=color, linewidth=1.8, label=label)
    b.axhline(80, color=MUTED, linewidth=0.8, linestyle=(0, (4, 3)))
    b.set_xlim(0, 20)
    _legend(b, loc="lower right")
    _style(b, "Power for the same exam budget, 24 months", "planned exams, thousands", "power (%)")
    _save(fig, project, settings, "burden", "Fewer patients is not the same as fewer exams",
          f"30% slowing, mixed model, 10% dropout. {LITERATURE} Patients screened are not modelled.")  # fmt: skip


def two_endpoints(project, settings, t):
    d = _sizes(t)
    d = d[d.group == "two endpoints"]
    c = t("published_combined_endpoint")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained", width_ratios=[1.3, 1])
    _rows(a, d, "per_arm", "per_arm_low", "per_arm_high", ENDPOINTS)
    a.set_xlim(0)
    _legend_below(a, 5, -0.11)
    _style(a, "Synthetic trials: patients per arm for 80% power", "patients per arm, 95% interval")
    for (paper, power), p in c.groupby(["paper", "power"]):
        p = p[p.effect == 0.3]
        color = BLUE if paper.startswith("Wu") else ORANGE
        line = "-" if power == 0.9 else "--"
        label = f"{paper}, {power:.0%} power"
        b.plot(p.assumed_correlation_of_tests, 100 * p.predicted_saving_over_md, line, color=color, linewidth=1.8,
               label=label + ": predicted")  # fmt: skip
        b.axhline(100 * p.published_saving_over_md.iloc[0], color=color, linewidth=1, linestyle=":")
    b.annotate("dotted: published saving", (0.75, 100 * c.published_saving_over_md.max()), (0, -11),
               textcoords="offset points", ha="right", fontsize=7.5, color=MUTED)  # fmt: skip
    b.axhline(0, color=INK, linewidth=1)
    _legend(b, loc="lower left")
    _style(b, "Published papers: patients saved by a combined endpoint", "assumed correlation of the two tests",
           "% fewer than MD alone")  # fmt: skip
    _save(fig, project, settings, "two_endpoints", "Structure and function together",
          "Entirely synthetic RNFL data. An RNFL result is not a clinical benefit.")  # fmt: skip


def draw(project, settings) -> None:
    def table(name):
        return pd.read_csv(project.results / "phase6a" / f"{name}.csv")

    for figure in (type_i, closed_form, power_curves, measurement, effects, schedules, dropout, bias_coverage,
                   burden, two_endpoints):  # fmt: skip
        figure(project, settings, table)
