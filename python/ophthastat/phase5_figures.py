"""Phase 5 figures, drawn from the aggregate tables. No single eye is shown."""

import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import _style as _plain

GREEN, VIOLET = "#1baf7a", "#4a3aa7"
MODELS = {
    "H3": ("H3 regression (age, MTD, PSD)", BLUE, "o"),
    "severity_only": ("MTD only", ORANGE, "s"),
    "ridge": ("Ridge with curves", GREEN, "^"),
    "boosting": ("Gradient boosting", VIOLET, "D"),
    "logistic": ("Logistic (age, MTD, PSD)", GREEN, "v"),
    "logistic_severity": ("Logistic (MTD only)", MUTED, "P"),
}
REAL = (
    "UWHVF, 456 development patients, 769 eyes. Internal cross-validation; every patient counts equally. "
    "Bars: 95% intervals from resampled patients."
)
SYNTHETIC = "Synthetic patients with known effects. No real outcome was used."
SCENARIOS = {
    "no_signal": "No signal",
    "no_signal_similar_eyes": "No signal, eyes alike",
    "no_signal_rare_fast": "No signal, rare fast progression",
    "no_signal_noise_grows": "No signal, noise grows with damage",
    "no_signal_informative_visits": "No signal, visits follow change",
    "weak": "Weak (5% of true variance)",
    "moderate": "Moderate (15%)",
    "strong": "Strong (40%)",
    "rare_fast": "Moderate, rare fast progression",
    "noise_grows": "Moderate, noise grows with damage",
    "informative_visits": "Moderate, visits follow change",
    "low_noise": "Moderate, low noise",
    "curved": "Moderate but curved",
}


def _style(ax, title):
    _plain(ax, title, ax.get_xlabel(), ax.get_ylabel())


def _read(project, name):
    return pd.read_csv(project.results / "phase5" / f"{name}.csv")


def _save(fig, project, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(
        "\n".join(textwrap.wrap(note, int(16.5 * fig.get_figwidth()))),
        fontsize=7.5,
        color=MUTED,
        x=0.012,
        ha="left",
        multialignment="left",
    )
    path = project.results / "phase5" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _pick(d, **where):
    for k, v in where.items():
        d = d[d[k] == v]
    return d


def _rows(ax, labels):
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)


def _value(ax, x, y, text):
    ax.annotate(text, (x, y), (6, 0), textcoords="offset points", va="center", fontsize=7.5, color=INK)


def performance(project, settings):
    slope, risk, repeats = (_read(project, n) for n in ("performance", "classification", "repeats"))
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), layout="constrained")
    for ax, table, measure, null, title in (
        (axes[0], slope, "r2", 0, "Out-of-sample R² of the later slope"),
        (axes[1], risk, "auroc", 0.5, "AUROC for a later slope below −1 dB/year"),
    ):
        names = [m for m in MODELS if len(_pick(table, model=m, measure=measure))]
        for i, m in enumerate(names):
            r, (_, color, marker) = _pick(table, model=m, measure=measure).iloc[0], MODELS[m]
            ax.hlines(i, r.low, r.high, color=color, linewidth=2)
            ax.plot(r.estimate, i, marker, color=color, markersize=7)
            other = _pick(repeats, model=m)[measure]
            ax.plot(other, np.full(len(other), i + 0.25), "|", color=MUTED, markersize=6)
            _value(ax, r.high, i, f"{r.estimate:.3f}")
        ax.axvline(null, color=INK, linewidth=0.9)
        _rows(ax, [MODELS[m][0] for m in names])
        ax.margins(x=0.14)
        _style(ax, title)
    low, high = axes[0].get_xlim()
    axes[0].set_xlim(low, max(high, settings["practical_r2"] * 1.25))
    axes[0].axvline(settings["practical_r2"], color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    axes[0].annotate("practical\nthreshold", (settings["practical_r2"], -0.45), (4, 0), textcoords="offset points",
                     ha="left", va="top", fontsize=7.5, color=MUTED)  # fmt: skip
    _save(fig, project, "performance", "Predicting later progression from baseline age and visual field",
          REAL + " Small ticks: five different fold assignments.")  # fmt: skip


def calibration(project, settings):
    d = _read(project, "calibration_groups")
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.5), layout="constrained")
    for ax, kind, m in zip(
        axes,
        ("slope", "slope", "fast share", "fast share"),
        ("H3", "boosting", "H3", "logistic"),
        strict=True,
    ):
        p, (label, color, marker) = _pick(d, kind=kind, model=m), MODELS[m]
        ax.errorbar(
            p.predicted,
            p.observed,
            [p.observed - p.observed_low, p.observed_high - p.observed],
            fmt=marker,
            color=color,
            markersize=6,
            linewidth=1.6,
        )
        ends = [min(p.predicted.min(), p.observed_low.min()), max(p.predicted.max(), p.observed_high.max())]
        ax.plot(ends, ends, color=MUTED, linewidth=0.9, linestyle=(0, (4, 3)))
        ax.set_xlabel("Predicted" + (" (dB/year)" if kind == "slope" else " share"))
        ax.set_ylabel("Observed" + (" (dB/year)" if kind == "slope" else " share"))
        _style(ax, f"{label}\n{'later slope' if kind == 'slope' else 'fast progression'}")
    _save(fig, project, "calibration", "Calibration: predicted against observed, by fifths of the prediction",
          REAL + " Dashed line: perfect agreement. Axes differ.")  # fmt: skip


def negative_controls(project, settings):
    scores = pd.read_parquet(project.artifacts / "phase5" / "scores_shuffled.parquet")
    table = _read(project, "negative_controls")
    fig, axes = plt.subplots(2, 2, figsize=(10, 5), layout="constrained")
    for row, m in zip(axes, ("H3", "boosting"), strict=True):
        for ax, measure, null, title in zip(row, ("r2", "auroc"), (0, 0.5), ("R²", "AUROC"), strict=True):
            x, t = _pick(scores, model=m)[measure].dropna(), _pick(table, model=m, measure=measure).iloc[0]
            ax.hist(x, 30, color=MODELS[m][1], alpha=0.75)
            ax.axvline(null, color=INK, linewidth=0.9)
            ax.axvline(t.real_outcomes, color=ORANGE, linewidth=2)
            ax.annotate(f"real outcomes\n{t.real_outcomes:.3f}", (t.real_outcomes, ax.get_ylim()[1] * 0.97), (5, 0),
                        textcoords="offset points", va="top", fontsize=7.5, color=INK)  # fmt: skip
            ax.margins(x=0.12)
            ax.set_ylabel("Shuffles")
            _style(ax, f"{MODELS[m][0]}: {title}, {len(x):,} shuffles")
    _save(fig, project, "negative_controls", "Negative control: outcomes swapped between whole patients",
          "UWHVF development patients. Both eyes' outcomes move together. Black line: no predictive value.")  # fmt: skip


def synthetic(project, settings):
    d, noise = (
        _read(project, "synthetic_performance"),
        _read(project, "synthetic_noise").set_index("scenario"),
    )
    d = _pick(d, model="H3", patients="train").set_index("scenario")
    fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    names = [s for s in SCENARIOS if s in d.index]
    for i, s in enumerate(names):
        r = d.loc[s]
        ax.hlines(i, r.r2_low, r.r2_high, color=BLUE, linewidth=2)
        ax.plot(
            r.r2,
            i,
            "o",
            color=BLUE,
            markersize=6,
            label="H3, cross-validated (bar: 95% of data sets)" if i == 0 else None,
        )
        ax.plot(
            noise.r2_true_effect_known[s],
            i,
            "|",
            color=ORANGE,
            markersize=13,
            markeredgewidth=2,
            label="If the true effects were known" if i == 0 else None,
        )
        ax.plot(
            noise.r2_true_slope_known[s],
            i,
            "D",
            color=GREEN,
            markersize=5,
            label="If each true slope were known" if i == 0 else None,
        )
    ax.axvline(0, color=INK, linewidth=0.9)
    ax.axvline(settings["practical_r2"], color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    _rows(ax, [SCENARIOS[s] for s in names])
    ax.legend(fontsize=7.5, frameon=False, labelcolor=INK, loc="center right", bbox_to_anchor=(0.99, 0.5))
    _style(ax, "Out-of-sample R² against the observed (noisy) slope")
    _save(fig, project, "synthetic", "Synthetic check: H3 finds signals that exist and none that do not",
          SYNTHETIC + " Dashed line: practical threshold.")  # fmt: skip


def reliability(project, settings):
    d, labels = _read(project, "reliability"), _read(project, "label_stability")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), layout="constrained")
    p = _pick(d, by="years of later follow-up")
    order = sorted(p.group.unique(), key=lambda g: float(g.split(" ")[0]))
    styles = ((0.94, BLUE, "o"), (1.819, ORANGE, "s"), (1.97, GREEN, "^"))
    for noise, color, marker in styles:
        q = _pick(p, residual_sd_db=noise).set_index("group").loc[order]
        axes[0].plot(
            range(len(order)),
            q.median_reliability,
            marker + "-",
            color=color,
            linewidth=2,
            label=f"noise SD {noise:g} dB",
        )
    axes[0].set_xticks(range(len(order)), order)
    axes[0].set_xlabel("Years from first to last later exam")
    axes[0].set_ylim(0, 1)
    axes[0].legend(fontsize=7.5, frameon=False, labelcolor=INK)
    _style(axes[0], "Median reliability of an observed later slope")
    groups = ["4", "5 to 6", "7 or more"]
    for noise, color, marker in styles:
        q = _pick(labels, residual_sd_db=noise).set_index("later_exams").loc[groups]
        axes[1].plot(range(3), q.observed_fast_that_are_truly_fast, marker + "-", color=color, linewidth=2)
    axes[1].set_xticks(range(3), groups)
    axes[1].set_xlabel("Later exams")
    axes[1].set_ylim(0, 1)
    _style(axes[1], "Share of observed fast eyes that are truly fast")
    _save(fig, project, "reliability", "The outcome itself is noisy",
          "Model-based: Phase 2's spread of true slopes and a range of noise, on the visit times of the 769 eyes. Not measured in patients.")  # fmt: skip


def decision_curve(project, settings):
    d = _read(project, "decision_curve")
    fig, ax = plt.subplots(figsize=(7.6, 3.9), layout="constrained")
    for m in ("H3", "logistic", "boosting"):
        p = _pick(d, model=m, measure="model")
        ax.plot(100 * p.threshold, p.estimate, color=MODELS[m][1], linewidth=2, label=MODELS[m][0])
    p = _pick(d, model="H3", measure="model")
    ax.fill_between(100 * p.threshold, p.low, p.high, color=BLUE, alpha=0.12, linewidth=0)
    everyone = _pick(d, model="H3", measure="flag_all")
    ax.plot(
        100 * everyone.threshold,
        everyone.estimate,
        color=INK,
        linewidth=1.2,
        linestyle=(0, (4, 3)),
        label="Flag everyone",
    )
    ax.axhline(0, color=MUTED, linewidth=1.2, label="Flag no one")
    ax.set_ylim(-0.04, max(p.high.max(), everyone.estimate.max()) * 1.05)
    ax.set_xlabel("Threshold risk (%)")
    ax.legend(fontsize=7.5, frameon=False, labelcolor=INK)
    _style(ax, "Net benefit")
    _save(fig, project, "decision_curve", "Exploratory decision curve for flagging fast progression",
          "UWHVF development, cross-validated. Band: 95% interval of H3. No clinical threshold is agreed, so this supports no recommendation.")  # fmt: skip


def selection(project, settings):
    d = _pick(
        _read(project, "selection"), model="H3", unit="patients", study_eye=settings["selection"]["study_eye"]
    )
    fractions = sorted(d.fraction.unique())
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
    for measure, color, marker, shift, label in (
        ("mean_predicted_slope", ORANGE, "s", -0.08, "Predicted"),
        ("mean_observed_slope", BLUE, "o", 0.08, "Observed later"),
    ):
        p = _pick(d, measure=measure).set_index("fraction").loc[fractions]
        x = np.arange(len(p)) + shift
        axes[0].vlines(x, p.low, p.high, color=color, linewidth=2)
        axes[0].plot(x, p.estimate, marker, color=color, markersize=6, label=label)
    axes[0].axhline(
        _pick(d, fraction=1.0, measure="mean_observed_slope").estimate.item(),
        color=MUTED,
        linewidth=1,
        linestyle=(0, (4, 3)),
    )
    axes[0].legend(fontsize=7.5, frameon=False, labelcolor=INK, loc="lower right")
    _style(axes[0], "Mean slope of the study eye (dB/year)")
    p = _pick(d, measure="share_of_fast_captured").set_index("fraction").loc[fractions]
    share = _pick(d, measure="share_selected").set_index("fraction").loc[fractions]
    axes[1].vlines(range(len(p)), 100 * p.low, 100 * p.high, color=BLUE, linewidth=2)
    axes[1].plot(
        range(len(p)), 100 * p.estimate, "o", color=BLUE, markersize=6, label="Fast progressors captured"
    )
    axes[1].plot(
        range(len(p)),
        100 * share.estimate,
        "_",
        color=INK,
        markersize=18,
        markeredgewidth=1.6,
        label="Expected if selection were random",
    )
    axes[1].legend(fontsize=7.5, frameon=False, labelcolor=INK)
    _style(axes[1], "Share of observed fast progressors captured (%)")
    for ax in axes:
        ax.set_xticks(range(len(fractions)), [f"{100 * f:.0f}%" for f in fractions])
        ax.set_xlabel("Patients selected for the fastest predicted decline")
    _save(fig, project, "selection", "Selecting patients by predicted decline",
          REAL + " One study eye per patient, chosen without outcomes. Not a trial simulation.")  # fmt: skip


def subgroups(project, settings):
    d, extra = _read(project, "subgroups"), _read(project, "sensitivity")
    names = {
        "main": "Main analysis",
        "one_eye": "One random eye per patient",
        "linked_removed": "Linked record numbers removed",
        "baseline_cutoff": "Baseline MTD −4 dB or worse",
        "high_exams_kept": "Exams above +5 dB kept",
        "first_exam_dropped": "First exam dropped",
        "precision_weighted": "Fit weighted by precision",
        "weighted_for_returning": "Weighted for returning",
        "comparator_mean_of_eyes": "Comparator: mean over eyes",
    }
    lines = [(names[a], _pick(extra, analysis=a, measure="r2")) for a in names]
    for by in d.by.unique():
        groups = _pick(d, by=by, measure="r2").sort_values("estimate")
        order = sorted(
            groups.group.unique(),
            key=lambda g: (
                g[0].isalpha(),
                g.startswith("least"),
                g == "middle",
                float(g.split(" ")[0]) if not g[0].isalpha() else 0,
            ),
        )
        order = ["most precise third", "middle", "least precise third"] if "middle" in order else order
        lines += [(f"{by}: {g}", _pick(groups, group=g)) for g in order]
    fig, ax = plt.subplots(figsize=(8.6, 0.27 * len(lines) + 1.3), layout="constrained")
    for i, (_, r) in enumerate(lines):
        r = r.iloc[0]
        color = BLUE if i < len(names) else MUTED
        ax.hlines(i, r.low, r.high, color=color, linewidth=2)
        ax.plot(r.estimate, i, "o", color=color, markersize=5)
        _value(ax, r.high, i, f"{r.estimate:z.3f} ({r.patients:.0f} patients)")
    ax.axvline(0, color=INK, linewidth=0.9)
    ax.axvline(settings["practical_r2"], color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    _rows(ax, [n for n, _ in lines])
    ax.margins(x=0.2)
    _style(ax, "Out-of-sample R² of H3")
    _save(fig, project, "sensitivity", "Sensitivity analyses (blue) and subgroups (grey), descriptive only",
          "UWHVF development patients, cross-validated. Dashed line: practical threshold. No tests were made.")  # fmt: skip


FIGURES = (
    performance,
    calibration,
    negative_controls,
    synthetic,
    reliability,
    decision_curve,
    selection,
    subgroups,
)


def draw(project, settings):
    for f in FIGURES:
        f(project, settings)
