"""Phase 6B figures, drawn from the aggregate tables only."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import _style
from .phase6a_figures import GREEN, METHODS, PINK, VIOLET, _legend, _legend_below

GREY, BAND = "#9a9a9a", "#e8eef7"
ANALYSES = METHODS | {"leaving_adjusted": ("Slopes adjusted for leaving time (exploratory)", GREEN, "^")}
# One colour and marker per strategy, the same in every figure.
STRATEGIES = {
    "random": ("Random selection (control)", GREY, "x"),
    "severity": ("Worse baseline MD", VIOLET, "D"),
    "risk_weak": ("Weak risk score (Phase 5)", BLUE, "o"),
    "runin_12": ("Run-in slope, 12 months", ORANGE, "s"),
    "runin_24": ("Run-in slope, 24 months", PINK, "^"),
}
SIGNALS = {
    "risk_none": ("No signal (control)", "#bcd3f2"),
    "risk_pessimistic": ("Damaged eyes, Phase 5", "#8fb6ea"),
    "risk_weak": ("Weak, Phase 5", "#5b93dd"),
    "risk_moderate": ("Moderate, hypothetical", "#2f6fc0"),
    "risk_strong": ("Strong, hypothetical", "#1d4b87"),
    "risk_oracle": ("Oracle, not achievable", "#0b2447"),
}


def _save(fig, project, settings, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(f"{settings['label']} {note}", fontsize=7.5, color=MUTED, x=0.012, ha="left")
    path = project.results / "phase6b" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _stem(design: pd.Series) -> pd.Series:
    """The strategy part of a design name, without its fraction."""
    return design.str.split("/").str[0].str.replace(r"_(10|25|50|75|100)$", "", regex=True)


def _base(d):
    """Designs that change only the strategy, the score and the fraction."""
    return d[~d.design.str.contains("/")].assign(stem=lambda x: _stem(x.design))


def _pick(d, method="mixed", power=0.8):
    d = d[d.method == method]
    return d[d.target_power == power] if "target_power" in d else d


def type_i(project, settings, t):
    d = t("type_i_error").sort_values(["method", "type_i_error"])
    methods = [m for m in ANALYSES if (d.method == m).any()]
    fig, axes = plt.subplots(1, len(methods), figsize=(12, 4), layout="constrained", sharey=True)
    for ax, m in zip(axes, methods, strict=True):
        part, (label, color, _) = d[d.method == m].reset_index(drop=True), ANALYSES[m]
        ax.axhspan(4.5, 5.5, color=BAND, zorder=0)
        ax.axhline(5, color=MUTED, linewidth=1)
        ax.vlines(part.index, part.low * 100, part.high * 100, color=color, linewidth=0.9, alpha=0.6)
        ax.plot(part.index, part.type_i_error * 100, "o", color=color, markersize=2.5)
        bad = part[part.verdict.str.startswith("FLAGGED")]
        ax.plot(bad.index, bad.type_i_error * 100, "o", color="none", markeredgecolor=INK, markersize=7)
        _style(ax, f"{label}\n{len(part)} designs, {len(bad)} flagged", "designs, sorted")
        ax.set_xticks([])
    axes[0].set_ylabel("Type I error (%), 95% interval", fontsize=8, color=MUTED)
    _save(fig, project, settings, "type_i_error", "Type I error of every design with its effect set to zero",
          f"{int(d.replicates.iloc[0]):,} trials each, {settings['run']['per_arm']} per arm. "
          "Shaded: 4.5% to 5.5%. Circled: outside twice.")  # fmt: skip


def selection(project, settings, t):
    d = _base(t("estimation"))
    d = d[d.method == "mixed"]
    whole = d[d.stem == "none"].enrolled_rate.iloc[0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained", sharey=True)
    for ax, names in ((a, SIGNALS), (b, STRATEGIES)):
        ax.axhline(whole, color=INK, linewidth=1)
        for stem, style in names.items():
            part = d[d.stem == stem].sort_values("fraction")
            marker = style[2] if len(style) == 3 else "o"
            ax.plot(part.fraction * 100, part.enrolled_rate, "-", marker=marker, color=style[1], markersize=5,
                    linewidth=1.8, label=style[0])  # fmt: skip
        ax.set_xticks([10, 25, 50, 75, 100])
        _legend(ax, loc="upper right")
    a.annotate(
        "everyone", (10, whole), (0, -11), textcoords="offset points", ha="left", fontsize=8, color=MUTED
    )
    _style(
        a,
        "Risk scores of different accuracy",
        "share of screened people enrolled (%)",
        "mean true MD slope of the enrolled (dB/year)",
    )
    _style(b, "Other ways to select", "share of screened people enrolled (%)")
    a.invert_yaxis()
    _save(
        fig,
        project,
        settings,
        "selection",
        "How much faster the enrolled patients decline, without treatment",
        "Higher on the axis means faster decline. The study eye is the eye with the higher score.",
    )


def trade_off(project, settings, t):
    d = _pick(_base(t("sample_size")))
    d = d[d.per_arm.notna()]
    plain = d[d.stem == "none"].iloc[0]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
    for ax, column, label in (
        (axes[0], "patients_screened", "people screened"),
        (axes[1], "total_exams_completed", "visual field examinations in total"),
    ):
        for stem, (name, color, marker) in STRATEGIES.items():
            part = d[(d.stem == stem) & (d.fraction < 1)].sort_values("fraction")
            ax.plot(part[column], part.patients_randomised, "-", marker=marker, color=color, markersize=6,
                    linewidth=1.4, label=name)  # fmt: skip
            for r in part.itertuples():
                if stem in ("risk_weak", "runin_24"):
                    ax.annotate(f"{r.fraction:.0%}", (getattr(r, column), r.patients_randomised), (5, 4),
                                textcoords="offset points", fontsize=7, color=MUTED)  # fmt: skip
        if ax is axes[1]:
            part = d[(d.stem == "risk_weak") & (d.fraction < 1)].sort_values("fraction")
            ax.plot(
                part[column] + part.eyes_screened,
                part.patients_randomised,
                "--o",
                color=BLUE,
                markersize=6,
                linewidth=1.4,
                markerfacecolor="white",
            )
        ax.plot(
            plain[column], plain.patients_randomised, "*", color=INK, markersize=13, label="No enrichment"
        )
        ax.axvline(plain[column], color="#cccccc", linewidth=1, zorder=0)
        ax.axhline(plain.patients_randomised, color="#cccccc", linewidth=1, zorder=0)
        ax.set_xscale("log")
        ticks = [500, 1000, 2000, 5000, 10000] if ax is axes[0] else [5000, 10000, 20000, 50000, 100000]
        ax.set_xticks(ticks, [f"{x:,}" for x in ticks])
        ax.minorticks_off()
        ax.set_ylim(0)
        _style(ax, f"Enrolment against {label}", f"{label} (log scale)", "patients randomised, both arms")
    handles = axes[0].get_legend_handles_labels()
    handles[0].insert(3, plt.Line2D([], [], color=BLUE, linestyle="--", marker="o", markerfacecolor="white"))
    handles[1].insert(3, "Same, two fields per eye,\nas the Phase 5 score needs")
    fig.legend(*handles, loc="outside right center", fontsize=8, frameon=False)
    _save(
        fig,
        project,
        settings,
        "trade_off",
        "Fewer randomised patients, paid for before randomisation",
        "Mixed model, 80% power, 30% proportional slowing. Labels: share enrolled. Both eyes are screened, "
        "one is followed.",
    )


def burden(project, settings, t):
    d = _pick(_base(t("sample_size")))
    wanted = [
        "none",
        "random_25",
        "severity_25",
        "risk_none_25",
        "risk_pessimistic_25",
        "risk_weak_25",
        "risk_weak_50",
        "risk_moderate_25",
        "risk_strong_25",
        "risk_oracle_25",
        "runin_12_25",
        "runin_12_50",
        "runin_24_25",
        "runin_24_50",
    ]
    names = {"none": "No enrichment", "random": "Random (control)", "severity": "Worse baseline MD"}
    names |= {k: f"Risk score: {v[0]}" for k, v in SIGNALS.items()}
    names |= {k: STRATEGIES[k][0] for k in ("runin_12", "runin_24")}
    d = (
        d[d.design.isin(wanted) & d.per_arm.notna()]
        .set_index("design")
        .reindex(wanted)
        .dropna(subset="per_arm")
    )
    place = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(10, 5.6), layout="constrained")
    first = d.pre_randomisation_exams.astype(float)
    ax.barh(place, first, color=ORANGE, height=0.62, label="before randomisation", edgecolor="white")
    ax.barh(
        place,
        d.trial_exams_completed,
        left=first,
        color=BLUE,
        height=0.62,
        label="in the trial, completed",
        edgecolor="white",
    )
    real = d.stem.isin(["risk_none", "risk_pessimistic", "risk_weak"])
    second = d.eyes_screened.where(real, 0).astype(float)
    ax.barh(place, second, left=d.total_exams_completed.astype(float), color="#ffd2b3", height=0.62,
            label="second screening field, which the Phase 5 score needs", edgecolor="white")  # fmt: skip
    ax.axvline(d.total_exams_completed.iloc[0], color=INK, linewidth=1)
    for i, r in enumerate(d.itertuples()):
        text = f"{r.patients_randomised:,.0f} randomised, {r.patients_screened:,.0f} screened"
        ax.annotate(
            text,
            (r.total_exams_completed + second.iloc[i], i),
            (5, 0),
            textcoords="offset points",
            va="center",
            fontsize=7.5,
            color=INK,
        )
    ax.set_yticks(
        place,
        [names[s] + (f", {f:.0%}" if s != "none" else "") for s, f in zip(d.stem, d.fraction, strict=True)],
    )
    ax.invert_yaxis()
    ax.margins(x=0.32)
    ax.xaxis.set_major_formatter("{x:,.0f}")
    _legend_below(ax, 3, -0.1)
    _style(ax, "Examinations of one eye, 80% power", "visual field examinations")
    _save(
        fig,
        project,
        settings,
        "examinations",
        "Total examinations with and without enrichment",
        "Mixed model, 30% proportional slowing. Line: no enrichment. Moderate, strong and oracle scores "
        "do not exist.",
    )


def effects(project, settings, t):
    d = _pick(t("efficiency"))
    d = d.assign(stem=_stem(d.design))
    shown = {
        "risk_weak": SIGNALS["risk_weak"],
        "risk_strong": SIGNALS["risk_strong"],
        "risk_oracle": SIGNALS["risk_oracle"],
    }
    d = d[
        (d.population == "literature")
        & (d.schedule == "even_9_24")
        & (d.missing == "random_10")
        & (d.course == "linear")
        & (d.fraction == 0.25)
    ]
    d = d[d.stem.isin(shown)]
    order = [e for e in settings["effects"] if (d.effect == e).any()]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2), layout="constrained", sharey=True)
    for ax, column, label in ((axes[0], "randomised_ratio", "patients randomised"),
                              (axes[1], "total_exams_completed_ratio", "total examinations")):  # fmt: skip
        ax.axvline(1, color=INK, linewidth=1)
        for k, (stem, (name, color)) in enumerate(shown.items()):
            part = d[d.stem == stem].set_index("effect").reindex(order)
            ax.plot(
                part[column],
                np.arange(len(order)) + (k - 1) * 0.2,
                "o",
                color=color,
                markersize=7,
                label=name,
            )
        ax.set_yticks(range(len(order)), [settings["effects"][e]["name"] for e in order])
        ax.set_xscale("log")
        ticks = [0.1, 0.2, 0.5, 1, 2]
        ax.set_xticks(ticks, [f"{x:g}" for x in ticks])
        ax.minorticks_off()
        _style(ax, f"Ratio of {label}", "enriched / not enriched (log scale)")
    axes[0].invert_yaxis()
    two = t("two_field_screening")
    two = _pick(two[two.design.str.startswith("risk_weak_25") & (two.population == "literature")])
    two = two.drop_duplicates("effect").set_index("effect").reindex(order)
    axes[1].plot(two.ratio_two_fields, np.arange(len(order)) - 0.2, "o", color=SIGNALS["risk_weak"][1],
                 markerfacecolor="white", markersize=7, label="Weak, two screening fields")  # fmt: skip
    _legend_below(axes[1], 2, -0.13)
    _save(
        fig,
        project,
        settings,
        "effect_forms",
        "Whether enrichment helps depends on how the drug is assumed to work",
        "25% of screened people enrolled, 80% power, mixed model. Below 1: enrichment needs fewer. "
        "Hollow: with the second field that the Phase 5 score needs.",
    )


def reuse(project, settings, t):
    d = t("baseline_reuse")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.8), layout="constrained")
    looks = {
        "separate_baseline": ("Separate trial baseline (correct)", BLUE, "o"),
        "screening_exam_as_baseline": ("Last screening exam used as baseline (wrong)", ORANGE, "s"),
        "run_in_exams_in_the_slope": ("Run-in exams kept in the slope (wrong)", PINK, "^"),
    }
    null = d[d.effect == "none"]
    cases = list(dict.fromkeys(null.design))
    words = {"severity": "Worse baseline MD", "runin_12": "12-month run-in", "runin_24": "24-month run-in"}
    noise = {"": "noise 0.94 dB", "noise_197": "noise 1.97 dB", "persistent": "persistent noise"}
    labels = []
    for case in cases:
        stem, _, population = case.partition("/")
        strategy, share = stem.rsplit("_", 1)
        labels.append(f"{words[strategy]}, {share}%, {noise[population]}")
    for k, (kind, (name, color, marker)) in enumerate(looks.items()):
        part = null[null.analysis == kind].set_index("design").reindex(cases)
        y = np.arange(len(cases)) + (k - 1) * 0.2
        a.plot(part.control_rate_bias, y, marker, color=color, markersize=6, label=name)
        b.plot(part.rejected_share * 100, y, marker, color=color, markersize=6, label=name)
    single = null[null.analysis.str.startswith("single_arm")].set_index("design").reindex(cases)
    b.plot(single.rejected_share * 100, np.arange(len(cases)) + 0.4, "D", color=INK, markersize=5,
           label="No control group: before against after (wrong)")  # fmt: skip
    a.axvline(0, color=INK, linewidth=1)
    b.axvline(5, color=INK, linewidth=1)
    for ax in (a, b):
        ax.set_yticks(range(len(cases)), labels if ax is a else [""] * len(cases))
        ax.set_ylim(len(cases) - 0.4, -0.5)
    _legend_below(a, 1, -0.13)
    _legend_below(b, 1, -0.13)
    _style(a, "Error in the decline of the control group", "estimated minus true rate (dB/year)")
    _style(b, "Trials that claim an effect of an inactive drug", "%; line: 5%")
    _save(
        fig,
        project,
        settings,
        "regression_to_the_mean",
        "What happens when screening values are used again",
        f"No treatment effect. {settings['reuse']['per_arm']} per arm.",
    )


def dropout(project, settings, t):
    d = t("estimation")
    d = d[(d.population == "literature") & (d.effect == "slowing_30") & (d.schedule == "even_9_24")
          & (d.course == "linear") & ((d.fraction == 0.25) | (d.strategy == "No enrichment"))]  # fmt: skip
    d = d.assign(stem=_stem(d.design))
    error = t("type_i_error")
    d = d.merge(error[["design", "method", "type_i_error"]], on=["design", "method"], how="left")
    order = ["none", "random_10", "random_20", "observed_20", "latent_20", "random_10_30", "latent_10_30"]
    stems = {"none": "No enrichment", "risk_weak": "Weak risk score, 25%", "runin_12": "12-month run-in, 25%"}
    fig, axes = plt.subplots(3, 3, figsize=(13, 9), layout="constrained", sharey=True, sharex="row")
    rows = (
        ("bias_percent", 1, "bias (% of the true effect)", 0),
        ("type_i_error", 100, "Type I error (%)", 5),
        ("coverage", 100, "coverage of the 95% interval (%)", 95),
    )
    for i, (column, scale, label, line) in enumerate(rows):
        for ax, (stem, title) in zip(axes[i], stems.items(), strict=True):
            ax.axvline(line, color=INK, linewidth=1)
            for k, (m, (name, color, marker)) in enumerate(ANALYSES.items()):
                part = d[(d.stem == stem) & (d.method == m)].set_index("missing").reindex(order)
                if part[column].notna().any():
                    ax.plot(part[column] * scale, np.arange(len(order)) + ((k + 1) % 5 - 1.5) * 0.17, marker,
                            color=color, markersize=5.5, label=name)  # fmt: skip
            ax.set_yticks(range(len(order)), [settings["missing"][m]["name"] for m in order])
            ax.set_ylim(len(order) - 0.5, -0.5)
            _style(ax, title if i == 0 else "", label)
    _legend_below(axes[2][1], 3, -0.22)
    _save(
        fig,
        project,
        settings,
        "dropout",
        "Dropout with and without enrichment",
        f"{settings['run']['per_arm']} per arm. No method here removes bias from dropout that depends on the "
        "unseen rate without further assumptions.",
    )


def multiplicity(project, settings, t):
    d = t("endpoint_multiplicity")
    size = max(settings["multiplicity"]["per_arm"])
    d = d[(d.per_arm == size) & (d.missing == "base")]
    names = {
        "hochberg": ("Hochberg", BLUE, "o"),
        "holm": ("Holm", GREEN, "^"),
        "joint_closed": ("Joint test, then each", VIOLET, "D"),
        "co_primary": ("Both required", INK, "v"),
        "joint": ("Joint test alone", PINK, "s"),
        "unadjusted": ("No correction (wrong)", GREY, "x"),
        "joint_names_both": ("Joint test read as both (wrong)", ORANGE, "P"),
    }
    truths = {
        "neither": "Neither endpoint responds",
        "md_only": "Only MD, 30%",
        "md_only_large": "Only MD, fully halted",
        "rnfl_only": "Only RNFL, 30%",
        "rnfl_only_large": "Only RNFL, fully halted",
    }
    rs = list(settings["multiplicity"]["correlations"])
    fig, axes = plt.subplots(1, len(rs), figsize=(13, 4.8), layout="constrained", sharey=True)
    for ax, r in zip(axes, rs, strict=True):
        ax.axvline(5, color=MUTED, linewidth=1)
        for k, (p, (name, color, marker)) in enumerate(names.items()):
            part = d[(d.correlation == r) & (d.procedure == p)].set_index("truth").reindex(truths)
            ax.plot(
                part.false_claim_rate * 100 + 0.05,
                np.arange(len(truths)) + (k - 3) * 0.11,
                marker,
                color=color,
                markersize=5.5,
                label=name,
            )
        ax.set_xscale("log")
        ax.set_xticks([0.1, 1, 5, 20, 100], ["0.1", "1", "5", "20", "100"])
        ax.minorticks_off()
        ax.set_yticks(range(len(truths)), truths.values())
        ax.set_ylim(len(truths) - 0.5, -0.5)
        _style(ax, f"Correlation: {r}", "trials with a false claim (%, log scale)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside right center", fontsize=8, frameon=False)
    _save(
        fig,
        project,
        settings,
        "endpoints",
        "False claims when only one of two endpoints responds",
        f"MD and RNFL slopes are both synthetic. {size} per arm. 0.05 points added to show zeros.",
    )


def schedules(project, settings, t):
    d = t("schedules")
    d = d[(d.method == "mixed") & (d.target_power == 0.8)]
    labels = {
        "population": settings["populations"],
        "effect": settings["effects"],
        "missing": settings["missing"],
        "course": settings["courses"],
    }
    base = {"population": "literature", "effect": "slowing_30", "missing": "random_10", "course": "linear"}
    d["condition"] = [
        next((labels[k][r[k]]["name"] for k in labels if r[k] != base[k]), "Phase 6A assumptions")
        for r in d.to_dict("records")
    ]
    order = list(dict.fromkeys(d.condition))
    fig, ax = plt.subplots(figsize=(9.5, 4.6), layout="constrained")
    ax.axvline(1, color=INK, linewidth=1)
    for k, (exams, color, marker) in enumerate(((9, BLUE, "o"), (5, ORANGE, "s"))):
        part = d[d.exams == exams]
        y = part.condition.map({c: i for i, c in enumerate(order)}) + (k - 0.5) * 0.24
        ax.hlines(y, part.low, part.high, color=color, linewidth=1.6)
        ax.plot(part.ratio, y, marker, color=color, markersize=6, label=f"{exams} exams per patient")
    ax.set_yticks(range(len(order)), order)
    ax.invert_yaxis()
    _legend_below(ax, 2, -0.12)
    _style(
        ax,
        "Patients per arm, 80% power",
        "clustered / even schedule; below 1: clustering needs fewer patients",
    )
    _save(
        fig,
        project,
        settings,
        "schedules",
        "When clustered examinations help",
        "Mixed model. Same patients, endpoint and number of exams. Bars: Monte Carlo 95% intervals.",
    )


def accuracy(project, settings, t):
    d = t("burden_map")
    d = d[(d.target_power == 0.8) & (d.fraction < 1)]
    two = t("two_field_map")
    two = two[two.target_power == 0.8]
    fig, axes = plt.subplots(3, 1, figsize=(8.6, 11), layout="constrained", sharex=True)
    for ax, table, column, title in (
        (axes[0], d, "per_arm_ratio", "Patients randomised"),
        (axes[1], d, "total_exams_completed_ratio", "Total examinations, one screening field per eye"),
        (
            axes[2],
            two,
            "ratio_two_fields",
            "Total examinations, two fields per eye, as the Phase 5 score needs",
        ),
    ):
        grid = table.pivot(index="latent_r2", columns="fraction", values=column)
        shown = ax.imshow(np.log2(grid), cmap="PuOr_r", vmin=-2, vmax=2, aspect="auto")
        for i, j in np.ndindex(grid.shape):
            v = grid.iloc[i, j]
            dark = abs(np.log2(v)) > 1.3
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if dark else INK)
        ax.set_xticks(range(grid.shape[1]), [f"{x:.0%}" for x in grid.columns])
        ax.set_yticks(range(grid.shape[0]), [f"{x:g}" for x in grid.index])
        _style(ax, title, "share of screened people enrolled" if ax is axes[2] else "")
        ax.grid(visible=False)
    axes[1].set_ylabel("true progression explained by the score (latent R²)", fontsize=8, color=MUTED)
    bar = fig.colorbar(shown, ax=axes, ticks=[-2, -1, 0, 1, 2], shrink=0.8)
    bar.ax.set_yticklabels(["¼", "½", "1", "2", "4"], fontsize=8, color=MUTED)
    bar.outline.set_visible(False)
    _save(
        fig,
        project,
        settings,
        "accuracy_needed",
        "How accurate a risk score must be before it saves anything",
        "Closed form, 80% power, 30% proportional slowing. Below 1: fewer than without enrichment.\n"
        "Phase 5's score sits near 0.084, with 0.009 to 0.165 inside its interval.",
    )


def uncertainty(project, settings, t):
    d = t("uncertainty_sources")
    d = d[d.target_power == 0.8]
    order = list(dict.fromkeys(d.source))
    looks = {"none": ("No enrichment", INK, "o"), "risk_weak_25": ("Weak risk score, 25%", BLUE, "s"),
             "runin_12_25": ("12-month run-in, 25%", ORANGE, "^")}  # fmt: skip
    fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
    for k, (design, (name, color, marker)) in enumerate(looks.items()):
        part = d[d.design == design].set_index("source").reindex(order)
        y = np.arange(len(order)) + (k - 1) * 0.22
        ax.hlines(y, part.low, part.high, color=color, linewidth=2)
        ax.plot(part.middle, y, marker, color=color, markersize=6, label=name)
    ax.set_xscale("log")
    ticks = [100, 200, 500, 1000, 2000, 5000]
    ax.set_xticks(ticks, [f"{x:,}" for x in ticks])
    ax.minorticks_off()
    ax.set_yticks(range(len(order)), order)
    ax.invert_yaxis()
    _legend_below(ax, 3, -0.14)
    _style(ax, "Patients per arm, 80% power", "patients per arm (log scale)")
    _save(
        fig,
        project,
        settings,
        "uncertainty",
        "Simulation error is the smallest uncertainty",
        "The ranges for the inputs are our own choices, so the bars are not confidence intervals.",
    )


FIGURES = (
    type_i,
    selection,
    trade_off,
    burden,
    effects,
    reuse,
    dropout,
    multiplicity,
    schedules,
    accuracy,
    uncertainty,
)


def draw(project, settings) -> None:
    def table(name):
        return pd.read_csv(project.results / "phase6b" / f"{name}.csv")

    for figure in FIGURES:
        figure(project, settings, table)
