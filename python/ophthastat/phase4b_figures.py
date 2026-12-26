"""Phase 4B figures, drawn from the aggregate tables only. Every figure says that the data are synthetic."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import _style
from .phase6a_figures import GREEN, _legend

GREY = "#9a9a9a"
LEI = "SYNTHETIC data (LEI-SFD), not clinical evidence."
MADE = "SYNTHETIC data (invented cohorts), not clinical evidence."
BOTH = "SYNTHETIC data (LEI-SFD and invented cohorts), not clinical evidence."
MODELS = {
    "A": ("A: a line for each eye", GREEN, "^"),
    "B": ("B: pooled, fields only", ORANGE, "s"),
    "C": ("C: pooled, fields and scans", BLUE, "o"),
}
C0 = "C, noise link ignored"
ALL = "all three"
AHEAD, LAST = "1.5 years ahead", "last visit"
LINKS = ("none", "weak", "moderate", "strong")


def _save(fig, project, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(note, fontsize=7.5, color=MUTED, x=0.012, ha="left")
    path = project.results / "phase4b" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _names(ax, labels):
    ax.set_yticks(range(len(labels)), labels, fontsize=8, color=INK)
    ax.set_ylim(len(labels) - 0.4, -0.6)
    ax.grid(axis="y", visible=False)


def _case_names(settings):
    return {k: v["name"] for k, v in settings["simulation"]["scenarios"].items()}


def trajectories(project, settings, t):
    d = t("trajectories")
    groups = list(d.group.unique())
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.8), layout="constrained", sharex=True, sharey="row")
    for row, modality in zip(axes, d.modality.unique(), strict=True):
        for ax, g in zip(row, groups, strict=True):
            x = d[(d.modality == modality) & (d.group == g)]
            ax.fill_between(
                x.years, x.low, x.high, color=BLUE, alpha=0.15, linewidth=0, label="Middle half of measured"
            )
            ax.plot(x.years, x.measured_change, "o", color=BLUE, markersize=4, label="Measured, mean")
            ax.plot(x.years, x.true_change, color=INK, linewidth=1.6, label="Known truth, mean")
            title = f"{g.capitalize()}, {x.eyes.iloc[0]} eyes" if modality.startswith("field") else ""
            _style(ax, title, "Years" if modality.startswith("RNFL") else "")
        row[0].set_ylabel(f"Change in {modality}", fontsize=8, color=MUTED)
    _legend(axes[0, 2], loc="lower left")
    note = f"{LEI} File with few field errors. Eyes are grouped by the known rate of field loss."
    _save(fig, project, "01_trajectories", "Synthetic fields and RNFL over time", note)


def rates(project, settings, t):
    d, r = t("lei_rates"), t("recovery")
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.9), layout="constrained")
    ends = [d.known_mean.min() * 1.05, 0.05]
    for ax, visit in zip(axes, settings["forecast"]["landmark_visits"], strict=False):
        ax.plot(ends, ends, color=GREY, linewidth=1)
        for k, (label, color, marker) in MODELS.items():
            x = d[(d.model == k) & (d.visit == visit)]
            ax.plot(x.known_mean, x.estimated_mean, marker, color=color, markersize=5, label=label)
        _style(ax, f"LEI-SFD, {visit} visits", "Known rate, dB/year", "Estimated rate, dB/year")
    _legend(axes[0], loc="lower right")
    ax = axes[3]
    known = [settings["simulation"]["scenarios"][k].get("rate_link", 0.0) for k in LINKS]
    ax.plot([0, 0.75], [0, 0.75], color=GREY, linewidth=1)
    x = r[(r.model == "C") & (r.quantity == "rate_link")].set_index("scenario").loc[list(LINKS)]
    ax.errorbar(known, x.mean_estimate, x.sd_of_estimates, fmt="o", color=BLUE, markersize=5, linewidth=1.4)
    _style(ax, "Invented cohorts, model C", "Known correlation of the two rates", "Estimated correlation")
    note = (
        f"{BOTH} Left three: means of tenths of eyes, ordered by the known rate; held-out people. "
        "Right: mean and SD of the estimates over cohorts. Grey: perfect recovery."
    )
    _save(fig, project, "02_rates", "Known and estimated rates of progression", note)


def link(project, settings, t):
    g, best = t("gains"), t("best_possible")
    known = [settings["simulation"]["scenarios"][k].get("rate_link", 0.0) for k in LINKS]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4), layout="constrained", sharey=True)
    for ax, target in zip(axes, (AHEAD, LAST), strict=True):
        ax.axhline(0, color=INK, linewidth=1)
        x = g[(g.comparison == "C against B") & (g.visit == ALL) & (g.target == target)]
        x = x[x.measure == "absolute"].set_index("scenario").loc[list(LINKS)]
        ax.errorbar(known, x.gain, 1.96 * x.mcse, fmt="o-", color=BLUE, markersize=5, label="Model C, fitted")
        e = best[best.target == target].groupby("scenario").gain.mean().loc[list(LINKS)]
        ax.plot(known, e, "--", color=GREY, linewidth=1.5, label="Limit if all parameters were known")
        _style(ax, target.capitalize(), "Known correlation of the two rates", "")
    axes[0].set_ylabel("MAE of B minus MAE of C, dB (above 0: C better)", fontsize=8, color=MUTED)
    _legend(axes[0], loc="upper left")
    note = (
        f"{MADE} Mean of three landmarks. Bars: 95% Monte Carlo intervals. "
        "The practical threshold of 0.10 dB is beyond the axis."
    )
    if axes[0].get_ylim()[1] > 0.1:
        note = f"{MADE} Mean of three landmarks. Bars: 95% Monte Carlo intervals."
    _save(fig, project, "03_link", "Gain from adding scans, by strength of the link", note)


def performance(project, settings, t):
    d, s = t("lei_forecasts"), t("forecasts")
    names = settings["lei"]["variants"]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), layout="constrained")
    x = d[(d.change == "none") & (d.visit == ALL) & (d.target == AHEAD)]
    for k, (label, color, marker) in MODELS.items():
        y = x[x.model == k].set_index("variant").loc[list(names)]
        axes[0].plot(y.mae, range(len(names)), marker, color=color, markersize=6.5, label=label)
    _names(axes[0], [v.replace(", ", ",\n") for v in names.values()])
    _style(axes[0], "LEI-SFD, by file", "MAE, dB")
    axes[0].grid(axis="y", visible=False)
    axes[0].set_xlim(0, None)
    visits = settings["forecast"]["landmark_visits"]
    for ax, y, title in (
        (axes[1], x.iloc[:0], "LEI-SFD, few field errors"),
        (axes[2], s[(s.scenario == "moderate") & (s.target == AHEAD)], "Invented cohorts, moderate link"),
    ):
        if y.empty:
            y = d[(d.change == "none") & (d.variant == "reliable") & (d.target == AHEAD)]
        y = y[y.visit.astype(str) != ALL]
        y = y.assign(visit=y.visit.astype(int))
        for k, (_, color, marker) in MODELS.items():
            z = y[y.model == k].set_index("visit").loc[visits]
            ax.plot(visits, z.mae, marker=marker, color=color, markersize=6, linewidth=1.8)
        ax.set_xticks(visits)
        ax.set_ylim(0, None)
        _style(ax, title, "Visits in the history", "MAE, dB")
    _legend(axes[0], loc="lower left")
    note = (
        f"{BOTH} Error against a measured field 1.5 years after the landmark. Left: mean of three landmarks."
    )
    _save(fig, project, "04_performance", "Forecast error of the three models", note)


def noise(project, settings, t):
    g, best, lei = t("gains"), t("best_possible"), t("lei_gains")
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), layout="constrained")
    names = _case_names(settings)
    rows = [k for k in names if k.startswith("moderate") and not k.endswith("_many")]
    pick = (g.comparison == "C against B") & (g.visit == ALL) & (g.target == LAST) & (g.measure == "absolute")
    x = g[pick].set_index("scenario").loc[rows]
    e = best[best.target == LAST].groupby("scenario").gain.mean().reindex(rows)
    ax = axes[0]
    ax.axvline(0, color=INK, linewidth=1)
    ax.hlines(range(len(rows)), x.low, x.high, color=BLUE, linewidth=1.6)
    ax.plot(x.gain, range(len(rows)), "o", color=BLUE, markersize=5, label="Model C, fitted")
    ax.plot(e, range(len(rows)), "|", color=INK, markersize=11, label="Limit if all parameters were known")
    _style(ax, "Invented cohorts, link 0.4", "Gain of C over B in MAE, dB")
    _names(ax, [names[k] for k in rows])
    _legend(fig, loc="outside upper right", ncols=2, handles=ax.get_legend_handles_labels()[0])
    ax = axes[1]
    ax.axvline(0, color=INK, linewidth=1)
    kinds = {
        "independent": "Added noise, independent",
        "shared": "Added noise, shared",
        "shared_lasting": "Added noise, shared and lasting",
    }
    cells = [((v, "none", ""), name) for v, name in settings["lei"]["variants"].items()]
    cells += [
        (("reliable", k, size), f"{name}, {size}")
        for k, name in kinds.items()
        for size in settings["lei"]["added_noise"]["sizes"]
    ]
    pick = (lei.comparison == "C against B") & (lei.visit == ALL) & (lei.target == LAST)
    x = lei[pick & (lei.measure == "absolute")].fillna({"size": ""}).set_index(["variant", "change", "size"])
    for i, (key, _) in enumerate(cells):
        y = x.loc[key]
        ax.plot([y.low, y.high], [i, i], color=BLUE, linewidth=1.6)
        ax.plot(y.gain, i, "o", color=BLUE, markersize=5)
    _style(ax, "LEI-SFD", "Gain of C over B in MAE, dB")
    _names(ax, [n for _, n in cells])
    note = (
        f"{BOTH} Target: the last visit; mean of three landmarks. Bars: 95% Monte Carlo intervals (left), "
        "resampled synthetic people (right).\nThe noise settings are assumptions, not clinical measurements."
    )
    _save(fig, project, "05_noise", "Gain from adding scans under other measurement errors", note)


def coverage(project, settings, t):
    f, pit = t("forecasts"), t("calibration")
    names = _case_names(settings)
    x = f[(f.visit == ALL) & (f.target == AHEAD)]
    fig, axes = plt.subplots(1, 3, figsize=(13, 6.4), layout="constrained", width_ratios=[1.6, 1, 1])
    ax = axes[0]
    ax.axvline(95, color=INK, linewidth=1)
    for k, shift in (("B", -0.14), ("C", 0.14)):
        label, color, marker = MODELS[k]
        y = x[x.model == k].set_index("scenario").loc[list(names)]
        at = np.arange(len(names)) + shift
        ax.plot(100 * y.coverage95, at, marker, color=color, markersize=4.5, label=label)
    _names(ax, list(names.values()))
    _style(ax, "Share of later fields inside the 95% forecast interval", "%")
    _legend(ax, loc="upper left")
    for ax, k in zip(axes[1:], ("moderate", "moderate_skewed"), strict=True):
        ax.axhline(10, color=INK, linewidth=1)
        for model in ("B", "C"):
            _, color, marker = MODELS[model]
            y = pit[(pit.scenario == k) & (pit.model == model)]
            ax.plot(np.arange(10) + 0.5, 100 * y.share, marker=marker, color=color, markersize=4.5)
        ax.set_ylim(0, None)
        ax.set_xticks([0, 5, 10], ["0", "0.5", "1"])
        _style(ax, names[k], "Position of the later field in its forecast", "Share of fields, %")
    note = f"{MADE} Flat at 10% (middle, right) means well-calibrated forecasts."
    _save(fig, project, "06_calibration", "Coverage and calibration of the forecasts", note)


def schedules(project, settings, t):
    d, lei = t("schedules"), t("lei_schedules")
    d["low"], d["high"] = (d.gain_over_b_with_7_fields + s * 1.96 * d.gain_mcse for s in (-1, 1))
    panels = [
        (d[d.scenario == "moderate"], "Invented cohorts, link 0.4"),
        (d[d.scenario == "strong"], "Invented cohorts, link 0.7"),
        (lei, "LEI-SFD"),
    ]
    cells = panels[0][0]
    cells = cells[cells.model != "A"].sort_values(["fields", "scans"], ascending=False)
    rows = list(zip(cells.fields, cells.scans, strict=True))
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.4), layout="constrained", sharey=True)
    for ax, (x, title) in zip(axes, panels, strict=True):
        ax.axvline(0, color=INK, linewidth=1)
        x = x[x.model != "A"].set_index(["fields", "scans"])
        for i, key in enumerate(rows):
            y = x.loc[key]
            _, color, marker = MODELS[y.model]
            ax.plot([y.low, y.high], [i, i], color=color, linewidth=1.6)
            ax.plot(y.gain_over_b_with_7_fields, i, marker, color=color, markersize=5.5)
        _style(ax, title, "MAE saved against 7 fields and no scans, dB")
    _names(axes[0], [f"{f} fields, {s} scans" if s else f"{f} fields, no scans" for f, s in rows])
    for k in ("B", "C"):
        axes[0].plot([], [], MODELS[k][2], color=MODELS[k][1], label=MODELS[k][0])
    _legend(fig, loc="outside upper right", ncols=2, handles=axes[0].get_legend_handles_labels()[0])
    note = (
        f"{BOTH} History of three years, target 1.5 years later. Bars: 95% Monte Carlo intervals (invented), "
        "resampled synthetic people (LEI-SFD).\nSays nothing about costs or the size of a trial."
    )
    _save(fig, project, "07_schedules", "Fewer fields, fewer scans", note)


def draw(project, settings) -> None:
    def table(name) -> pd.DataFrame:
        return pd.read_csv(project.results / "phase4b" / f"{name}.csv")

    for f in (trajectories, rates, link, performance, noise, coverage, schedules):
        f(project, settings, table)
