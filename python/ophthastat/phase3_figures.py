"""Phase 3 figures. Each one says whether it shows synthetic data or development patients."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .explore import BLUE, INK, MUTED, ORANGE
from .phase2_figures import _style

GREEN, PINK = "#1baf7a", "#d6409f"
COLORS = {"M3": BLUE, "M4": ORANGE, "M5": GREEN, "M5_tails": PINK, "M5_visit": "#7a5195"}
NAMES = {"M3": "M3 Gaussian slopes", "M4": "M4 skewed slopes", "M5": "M5 learning, uneven noise",
         "M5_tails": "M5 with heavy tails", "M5_visit": "M5 with visit effect"}  # fmt: skip
METHODS = {"Line per eye": MUTED, "M3, lme4": INK, "M3, Stan": BLUE, "M4, Stan": ORANGE}
SYNTHETIC = "Synthetic data only. No patient record was used."
REAL = "UWHVF development patients. Intervals are 95% posterior credible intervals. Diagnosis and treatment are not recorded."
CROSS = "UWHVF development patients, internal cross-validation, not confirmatory. Bars are 95% bootstrap confidence intervals over patients."
GRAPE = "GRAPE, 128 patients, exploratory associations, not causal. Bayesian: 95% credible intervals. Frequentist: 95% bootstrap confidence intervals."
SYMBOLS = {"level": "b0", "rate": "b1", "tau_patient[1]": "patient level SD", "tau_patient[2]": "patient slope SD", "tau_eye[1]": "eye level SD",
           "tau_eye[2]": "eye slope SD", "rho_patient": "patient correlation", "rho_eye": "eye correlation", "sigma": "noise SD", "lambda": "λ (skew)",
           "tau_patient1": "patient level SD", "tau_patient2": "patient slope SD", "tau_eye1": "eye level SD", "tau_eye2": "eye slope SD",
           "delta": "δ (learning)", "kappa1": "κ1 (noise trend)", "kappa2": "κ2 (noise curve)"}  # fmt: skip


class Figures:
    def __init__(self, project):
        self.out = project.results / "phase3"
        self.draws = project.artifacts / "phase3" / "r"

    def table(self, name) -> pd.DataFrame:
        return pd.read_csv(self.out / f"{name}.csv")

    def r(self, name) -> pd.DataFrame:
        return pd.read_parquet(self.draws / f"{name}.parquet")

    def save(self, fig, name, heading, note) -> None:
        fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
        fig.supxlabel(note, fontsize=7.5, color=MUTED, x=0.012, ha="left")
        path = self.out / "figures" / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
        plt.close(fig)


def _dots(ax, rows, y, value, low, high, color, label=None, size=6):
    ax.hlines(y, rows[low], rows[high], color=color, linewidth=1.8)
    ax.plot(
        rows[value],
        y,
        "o",
        color=color,
        markersize=size,
        markeredgecolor="white",
        markeredgewidth=0.8,
        label=label,
    )


def _legend(ax, **options):
    ax.legend(fontsize=7.5, frameon=False, labelcolor=INK, **options)


def _grid(count, columns, width=2.35, height=1.9):
    rows = int(np.ceil(count / columns))
    fig, axes = plt.subplots(
        rows, columns, figsize=(columns * width, rows * height + 0.6), layout="constrained", squeeze=False
    )
    for ax in axes.flat[count:]:
        ax.set_visible(False)
    return fig, axes.flat


def prior_predictive(f):
    d, lines = f.r("prior_predictive"), f.r("prior_trajectories")
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), layout="constrained")
    for _, g in lines[lines.model == "M4"].groupby(["data_set", "eye_id"]):
        axes[0].plot(g.t, g.y, color=ORANGE, linewidth=0.8, alpha=0.6)
    axes[0].axhspan(-35, 5, color="#f3f3f3", zorder=0)
    _style(axes[0], "60 made-up patients from the M4 priors", "years since first exam", "MTD, dB")
    axes[0].text(
        0.02, 0.03, "grey: range a perimeter can return", transform=axes[0].transAxes, fontsize=7, color=MUTED
    )
    for ax, q, title in (
        (axes[1], "slope_mean", "Mean slope of a made-up study"),
        (axes[2], "slope_sd", "SD of slopes between its eyes"),
    ):
        edges = np.linspace(d[q].quantile(0.002), d[q].quantile(0.998), 36)
        for m in ("M3", "M4"):
            ax.hist(
                d[d.model == m][q],
                bins=edges,
                histtype="step",
                color=COLORS[m],
                linewidth=1.8,
                label=NAMES[m],
            )
        _style(ax, title, "dB/year", "data sets of 1,000")
    _legend(axes[2])
    f.save(fig, "prior_predictive", "What the priors imply before any data", SYNTHETIC)


def sbc_ranks(f):
    d, summary = f.table("sbc_ranks"), f.table("sbc")
    models = [m for m in ("M3", "M4", "M5") if m in set(d.model)]
    columns = d.groupby("model").parameter.nunique().max()
    fig, axes = plt.subplots(
        len(models),
        columns,
        figsize=(1.25 * columns + 0.6, 1.5 * len(models) + 0.7),
        layout="constrained",
        squeeze=False,
    )
    for row, m in zip(axes, models, strict=True):
        part = d[d.model == m]
        names = list(dict.fromkeys(part.parameter))
        for ax in row[len(names) :]:
            ax.set_visible(False)
        n = summary[summary.model == m].data_sets.iloc[0]
        bins = part.bin.max()
        band = stats.binom.ppf([0.005, 0.995], n, 1 / bins)
        for ax, k in zip(row, names, strict=False):
            ax.axhspan(*band, color="#e9e9e9", zorder=0)
            ax.bar(
                part[part.parameter == k].bin, part[part.parameter == k]["count"], width=0.85, color=COLORS[m]
            )
            _style(ax, SYMBOLS.get(k, k))
            ax.set_title(SYMBOLS.get(k, k), fontsize=7, color=INK, loc="left")
            ax.set_xticks([])
            ax.tick_params(labelsize=6)
        row[0].set_ylabel(f"{m}, {n} data sets", fontsize=7.5, color=MUTED)
    f.save(fig, "sbc_ranks", "Simulation-based calibration: rank of the true value among posterior draws",
           f"{SYNTHETIC} Grey: 99% range for one bar if calibration is exact. Tests are in results/phase3/sbc.csv.")  # fmt: skip


def recovery(f):
    d = f.table("recovery")
    scenarios = list(dict.fromkeys(d.scenario))
    fig, axes = plt.subplots(1, 4, figsize=(11, 4.4), layout="constrained", sharey=True)
    panels = (("rate", "bias", "Bias of the mean slope", "dB/year"), ("total_slope_sd", "bias", "Bias of the slope SD", "dB/year"),
              ("fast_share", "bias", "Bias of the share faster than -1 dB/year", "share"), ("rate", "coverage", "Coverage of the mean slope", "95% interval"))  # fmt: skip
    for ax, (q, what, title, unit) in zip(axes, panels, strict=True):
        for shift, m in ((-0.15, "M3"), (0.15, "M4")):
            p = d[(d.quantity == q) & (d.model == m)].set_index("scenario").loc[scenarios]
            y = np.arange(len(scenarios)) + shift
            ax.errorbar(
                p[what],
                y,
                xerr=1.96 * p[f"{what}_mcse"],
                fmt="o",
                color=COLORS[m],
                markersize=4.5,
                linewidth=1.4,
                label=NAMES[m],
            )
        ax.axvline(0.95 if what == "coverage" else 0, color=MUTED, linewidth=0.8)
        _style(ax, "", unit)
        ax.set_title(title, fontsize=8, color=INK, loc="left")
    axes[0].set_yticks(range(len(scenarios)), [s.replace("_", " ") for s in scenarios])
    axes[0].invert_yaxis()
    _legend(axes[3], loc="lower left")
    f.save(
        fig,
        "recovery",
        "Recovery of known values by both models",
        f"{SYNTHETIC} Bars: 1.96 Monte Carlo standard errors. 'wrong' scenarios break the assumptions of both models.",
    )


def slope_recovery(f):
    d = f.table("slope_recovery")
    groups = ["fastest 5%", "fastest 5 to 20%", "middle 60%", "slowest 20%"]
    scenarios = list(dict.fromkeys(d.scenario))
    fig, axes = plt.subplots(
        2,
        len(scenarios),
        figsize=(3.3 * len(scenarios), 5),
        layout="constrained",
        sharey="row",
        squeeze=False,
    )
    for j, s in enumerate(scenarios):
        for i, (m, color) in enumerate(METHODS.items()):
            p = d[(d.scenario == s) & (d.method == m)].set_index("group").loc[groups]
            x = np.arange(len(groups)) + (i - 1.5) * 0.17
            axes[0, j].plot(x, p.bias, "o", color=color, markersize=6, label=m)
            axes[1, j].plot(x, p.coverage95, "o", color=color, markersize=6)
        axes[0, j].axhline(0, color=MUTED, linewidth=0.8)
        axes[1, j].axhline(0.95, color=MUTED, linewidth=0.8)
        _style(axes[0, j], f"Slopes: {s.replace('_', ' ')}", "", "bias, dB/year" if j == 0 else "")
        _style(axes[1, j], "", "", "coverage of 95% interval" if j == 0 else "")
        for ax in axes[:, j]:
            ax.set_xticks(
                range(len(groups)), ["fastest\n5%", "5 to\n20%", "middle\n60%", "slowest\n20%"], fontsize=7
            )
    _legend(axes[0, 0])
    f.save(
        fig,
        "slope_recovery",
        "Individual slopes: every method pulls the fastest eyes toward the average",
        f"{SYNTHETIC} Groups are by true slope.",
    )


def agreement(f):
    d = f.table("agreement")
    fig, axes = _grid(len(d), 5)
    names = ["mean level, dB", "mean slope, dB/year", "patient level SD, dB", "patient slope SD, dB/year", "patient correlation", "eye level SD, dB",
             "eye slope SD, dB/year", "eye correlation", "noise SD, dB"]  # fmt: skip
    for ax, name, r in zip(axes, names, d.itertuples(), strict=False):
        ax.plot([r.stan_low, r.stan_high], [0, 0], color=BLUE, linewidth=2)
        ax.plot(r.stan_mean, 0, "o", color=BLUE, markersize=7, label="Stan")
        ax.plot(r.lme4, 0.5, "D", color=INK, markersize=6, label="lme4")
        if pd.notna(r.lme4_se):
            ax.plot(
                [r.lme4 - 1.96 * r.lme4_se, r.lme4 + 1.96 * r.lme4_se], [0.5, 0.5], color=INK, linewidth=2
            )
        ax.set_yticks([])
        ax.set_ylim(-0.6, 1.0)
        _style(ax, name)
        ax.set_title(name, fontsize=8, color=INK, loc="left")
    _legend(next(iter(fig.axes)), loc="lower left", ncols=2)
    f.save(
        fig,
        "agreement",
        "M3 fitted by lme4 and by Stan",
        f"{REAL} lme4 bars: 95% confidence intervals, for the two means.",
    )


def _truncated(density):
    return lambda x: np.where(x >= 0, 2 * density(x), 0)


def posterior_parameters(f, settings):
    d, p = f.r("full_draws"), settings["priors"]
    half = lambda s: _truncated(stats.norm(0, s).pdf)  # noqa: E731
    shape = p["correlation"]["shape"]
    rho = lambda x: stats.beta(shape, shape).pdf((x + 1) / 2) / 2  # noqa: E731
    panels = [("rate", "mean slope, dB/year", stats.norm(p["slope"]["mean"], p["slope"]["sd"]).pdf), ("level", "mean level, dB", stats.norm(p["level"]["mean"], p["level"]["sd"]).pdf),
              ("sigma", "noise SD, dB", half(p["residual_sd"]["scale"])), ("patient_slope_sd", "patient slope SD, dB/year", None), ("tau_eye2", "eye slope SD, dB/year", half(p["slope_sd"]["scale"])),
              ("lambda", "λ, dB/year (M4)", half(p["skew"]["scale"])), ("tau_patient2", "Gaussian patient slope SD, dB/year", half(p["slope_sd"]["scale"])),
              ("rho_patient", "patient correlation", rho), ("rho_eye", "eye correlation", rho), ("fast_share", "share faster than -1 dB/year", None)]  # fmt: skip
    fig, axes = _grid(len(panels), 5)
    for ax, (q, name, prior) in zip(axes, panels, strict=True):
        used = [m for m in ("M3", "M4") if not (q == "lambda" and m == "M3")]
        x = np.linspace(d[q][d.model.isin(used)].min(), d[q][d.model.isin(used)].max(), 200)
        for m in used:
            ax.plot(x, stats.gaussian_kde(d[q][d.model == m])(x), color=COLORS[m], linewidth=1.8, label=m)
        if prior:
            ax.plot(x, prior(x), color=MUTED, linewidth=1.2, linestyle="--", label="prior")
        _style(ax, "")
        ax.set_title(name, fontsize=8, color=INK, loc="left")
        ax.set_yticks([])
    _legend(fig.axes[0])
    f.save(fig, "posterior_parameters", "Posterior distributions of the population parameters", REAL)


def slope_distribution(f):
    d = f.r("full_draws")
    x = np.linspace(-4, 2.5, 400)
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.6), layout="constrained")
    for m in ("M3", "M4"):
        q = d[d.model == m].iloc[:: max(1, len(d[d.model == m]) // 400)]
        sd = np.sqrt(q.tau_patient2**2 + q.tau_eye2**2).to_numpy()
        if m == "M3":
            curves = stats.norm.pdf(x[None], q.rate.to_numpy()[:, None], sd[:, None])
        else:
            # slope = rate + lam - (lam w) + normal, so its mirror image is exponentially modified Gaussian
            lam = q["lambda"].to_numpy()
            curves = stats.exponnorm.pdf(
                -x[None], (lam / sd)[:, None], loc=-(q.rate.to_numpy() + lam)[:, None], scale=sd[:, None]
            )
        for ax in (a, b):
            ax.fill_between(
                x, *np.quantile(curves, [0.025, 0.975], axis=0), color=COLORS[m], alpha=0.25, linewidth=0
            )
            ax.plot(x, curves.mean(axis=0), color=COLORS[m], linewidth=1.8, label=NAMES[m])
    b.set_yscale("log")
    b.set_ylim(1e-4, 3)
    _style(a, "Distribution of true slopes in the model", "dB/year", "density")
    _style(b, "The same on a log scale, to show the tails", "dB/year")
    _legend(a)
    f.save(
        fig,
        "slope_distribution",
        "The two models disagree mainly about fast progression",
        f"{REAL} These are model quantities, not observed rates.",
    )


def predictive_checks(f):
    d = f.table("predictive_checks")
    names = list(dict.fromkeys(d.quantity))
    models = [m for m in COLORS if m in set(d.model)]
    fig, ax = plt.subplots(figsize=(8.4, 5.6), layout="constrained")
    for i, m in enumerate(models):
        p = d[d.model == m].set_index("quantity").loc[names]
        half = (p.replicate_high - p.replicate_low) / 2
        y = np.arange(len(names)) + (i - (len(models) - 1) / 2) * 0.16
        z = (p.observed - p.replicate_median) / half
        ax.plot(z.clip(-6, 6), y, "o", color=COLORS[m], markersize=6, label=NAMES[m])
    ax.axvspan(-1, 1, color="#ededed", zorder=0)
    ax.set_xlim(-6.4, 6.4)
    ax.set_yticks(range(len(names)), [n.replace("_", " ") for n in names])
    ax.invert_yaxis()
    _style(
        ax,
        "Observed value minus the model's median, in half-widths of its 99% range",
        "inside the grey band: the model reproduces the observation (cut at 6)",
    )
    _legend(ax, loc="lower left", bbox_to_anchor=(1.0, 0.0))
    f.save(
        fig,
        "predictive_checks",
        "Posterior predictive checks: what each model can and cannot reproduce",
        "UWHVF development patients against data sets drawn from each fitted model.",
    )


def diagnostics(f):
    d = f.table("diagnostics")
    last = d.dropna(subset=["highest_rhat"])
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), layout="constrained")
    for m in [m for m in (*COLORS, "GRAPE") if m in set(last.model.fillna("GRAPE"))]:
        p = last[last.model.fillna("GRAPE") == m]
        color = COLORS.get(m, MUTED)
        axes[0].plot(
            p.highest_rhat,
            p.lowest_ess_bulk,
            "o",
            color=color,
            markersize=5,
            alpha=0.75,
            label=f"{m} ({len(p)} fits)",
        )
        axes[1].plot(p.lowest_ebfmi, p.lowest_ess_tail, "o", color=color, markersize=5, alpha=0.75)
        axes[2].plot(p.seconds, p.lowest_ess_bulk / p.seconds, "o", color=color, markersize=5, alpha=0.75)
    axes[0].axvline(1.01, color=INK, linewidth=0.8)
    axes[0].axhline(400, color=INK, linewidth=0.8)
    axes[1].axhline(400, color=INK, linewidth=0.8)
    axes[1].axvline(0.3, color=INK, linewidth=0.8)
    _style(axes[0], "Worst R-hat and bulk sample size", "highest R-hat", "lowest effective sample size")
    _style(axes[1], "Energy and tail sample size", "lowest E-BFMI", "lowest tail effective sample size")
    _style(axes[2], "Speed", "seconds per fit", "effective samples per second")
    axes[2].set_xscale("log")
    axes[2].set_yscale("log")
    for axis in (axes[2].xaxis, axes[2].yaxis):
        axis.set_major_formatter(lambda v, _: f"{v:g}")
        axis.set_minor_formatter(lambda v, _: "")
    _legend(axes[0])
    f.save(
        fig,
        "diagnostics",
        "Sampling quality of every fit, worst parameter of each",
        "Lines: limits of the plan. One point per attempted fit, repeats included.",
    )


def forecast_performance(f):
    d, g = f.table("cv_performance"), f.table("cv_differences")
    d = d[(d.task == "min3") & (d.use == "own_eye")].set_index("model")
    models = [m for m in COLORS if m in d.index]
    g = g[(g.task == "min3") & (g.loss == "CRPS")]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.3), layout="constrained", width_ratios=[1, 1, 1.25])
    for ax, c, title in ((axes[0], "crps", "CRPS"), (axes[1], "mae", "Mean absolute error")):
        for i, m in enumerate(models):
            ax.plot([d[f"{c}_low"][m], d[f"{c}_high"][m]], [i, i], color=COLORS[m], linewidth=2)
            ax.plot(d[c][m], i, "o", color=COLORS[m], markersize=8)
            ax.annotate(
                f"{d[c][m]:.3f}",
                (d[c][m], i),
                (0, 7),
                textcoords="offset points",
                ha="center",
                fontsize=8,
                color=INK,
            )
        ax.set_ylim(len(models) - 0.5, -0.7)
        _style(ax, title, "dB, lower is better")
        ax.set_yticks(range(len(models)), [NAMES[m] for m in models] if ax is axes[0] else [])
    for i, r in enumerate(g.itertuples()):
        axes[2].plot([r.gain_low, r.gain_high], [i, i], color=INK, linewidth=2)
        axes[2].plot(r.gain, i, "o", color=INK, markersize=7)
        axes[2].annotate(
            f"{r.gain:.3f}",
            (r.gain, i),
            (0, 6),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color=INK,
        )
    text = [
        f"{a} vs {b}".replace(" own_eye", "").replace("both_eyes", "both eyes").replace("_", " ")
        for a, b in zip(g.model, g.comparator, strict=True)
    ]
    axes[2].set_yticks(range(len(g)), text)
    axes[2].set_ylim(len(g) - 0.5, -0.7)
    axes[2].axvline(0, color=MUTED, linewidth=0.8)
    axes[2].axvline(0.05, color=ORANGE, linewidth=1, linestyle="--")
    _style(axes[2], "Gain in CRPS of the first model", "dB; dashed: 0.05 dB, the plan's threshold for H2")
    f.save(fig, "forecast_performance", "Forecasts of the next visual field, one to three years ahead", CROSS)


def calibration(f):
    d, pit = f.table("cv_performance"), f.table("cv_pit")
    d = d[(d.task == "min3") & (d.use == "own_eye")].set_index("model")
    models = [m for m in COLORS if m in d.index]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.4), layout="constrained")
    for i, m in enumerate(models):
        shift = (i - (len(models) - 1) / 2) * 0.012
        a.plot(
            np.array([0.5, 0.8, 0.95]) + shift,
            d.loc[m, ["coverage50", "coverage80", "coverage95"]] - np.array([0.5, 0.8, 0.95]),
            "o-",
            color=COLORS[m],
            label=NAMES[m],
        )
        b.plot(
            pit[pit.model == m].bin / 10 - 0.05,
            pit[pit.model == m].share,
            "o-",
            color=COLORS[m],
            markersize=4,
        )
    a.axhline(0, color=MUTED, linewidth=0.8)
    b.axhline(0.1, color=MUTED, linewidth=0.8)
    b.set_ylim(0, None)
    a.set_xticks([0.5, 0.8, 0.95], ["50%", "80%", "95%"])
    _style(a, "Coverage minus the nominal level", "forecast interval", "share of eyes")
    _style(b, "Where outcomes fall in the forecast", "forecast probability of a lower value", "share of eyes")
    _legend(a)
    f.save(
        fig,
        "calibration",
        "Calibration of the forecast distributions",
        "UWHVF development patients, internal cross-validation, not confirmatory. Grey lines: perfect calibration.",
    )


def severity(f):
    d = f.table("cv_subgroups")
    models = [m for m in COLORS if m in set(d.model)]
    kinds = list(dict.fromkeys(d["by"]))
    fig, axes = plt.subplots(3, len(kinds), figsize=(11, 7), layout="constrained", sharey="row")
    for j, k in enumerate(kinds):
        part = d[d["by"] == k]
        groups = list(dict.fromkeys(part.group))
        if k == "baseline MTD":
            groups = [g for g in ("-6 to -2 dB", "-12 to -6 dB", "-12 dB or worse") if g in groups]
        for i, m in enumerate(models):
            p = part[part.model == m].set_index("group").loc[groups]
            x = np.arange(len(groups)) + (i - (len(models) - 1) / 2) * 0.17
            for ax, c in zip(axes[:, j], ("coverage95", "crps", "width95"), strict=True):
                if f"{c}_low" in p:
                    ax.vlines(x, p[f"{c}_low"], p[f"{c}_high"], color=COLORS[m], linewidth=1.5)
                ax.plot(x, p[c], "o", color=COLORS[m], markersize=5.5, label=NAMES[m])
        axes[0, j].axhline(0.95, color=MUTED, linewidth=0.8)
        for ax, label in zip(
            axes[:, j], ("coverage of 95% interval", "CRPS, dB", "width of 95% interval, dB"), strict=True
        ):
            _style(ax, k if ax is axes[0, j] else "", "", label if j == 0 else "")
            ax.set_xticks(
                range(len(groups)),
                [g.replace(" or ", "\nor ").replace(" to ", " to\n") for g in groups],
                fontsize=7,
            )
    _legend(axes[2, 0])
    f.save(fig, "severity_calibration", "Calibration and accuracy by severity, horizon and history", CROSS)


def subset_forecasts(f):
    """M5 beside M4 when both are trained on 300 patients per fold."""
    d, g = f.table("cv_subset_performance"), f.table("cv_subset_differences")
    d = d[d["by"].isin(["all eyes", "baseline MTD"])]
    groups = ["all", "-6 to -2 dB", "-12 to -6 dB", "-12 dB or worse"]
    models = [m for m in COLORS if m in set(d.model)]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), layout="constrained")
    for i, m in enumerate(models):
        p = d[d.model == m].set_index("group").loc[groups]
        x = np.arange(4) + (i - (len(models) - 1) / 2) * 0.17
        axes[0].vlines(x, p.coverage95_low, p.coverage95_high, color=COLORS[m], linewidth=1.5)
        axes[0].plot(x, p.coverage95, "o", color=COLORS[m], markersize=6, label=NAMES[m])
        axes[1].plot(x, p.width95, "o", color=COLORS[m], markersize=6)
    axes[0].axhline(0.95, color=MUTED, linewidth=0.8)
    names = ["all eyes", "-6 to\n-2 dB", "-12 to\n-6 dB", "-12 dB\nor worse"]
    for ax, title, unit in (
        (axes[0], "Coverage of the 95% interval", "share of eyes"),
        (axes[1], "Width of the 95% interval", "dB"),
    ):
        _style(ax, title, "baseline MTD", unit)
        ax.set_xticks(range(4), names, fontsize=7.5)
    axes[1].set_ylim(0, None)
    _legend(axes[0], loc="lower left")
    g = g[(g.loss == "CRPS") & (g.model == "M5 own_eye") & g["by"].isin(["all eyes", "baseline MTD"])]
    g = g.set_index("group").loc[groups]
    axes[2].hlines(range(4), g.gain_low, g.gain_high, color=INK, linewidth=2)
    axes[2].plot(g.gain, range(4), "o", color=INK, markersize=7)
    axes[2].axvline(0, color=MUTED, linewidth=0.8)
    axes[2].set_yticks(range(4), [n.replace("\n", " ") for n in names])
    axes[2].set_ylim(3.6, -0.6)
    _style(axes[2], "Gain of M5 over M4 in CRPS", "dB, positive: M5 better")
    f.save(
        fig,
        "m5_forecasts",
        "Noise that depends on damage: forecasts of M5 beside M4",
        "UWHVF development patients, internal cross-validation. Subset analysis: both models trained on 300 patients per fold. Bars: 95% bootstrap confidence intervals.",
    )


def slope_uncertainty(f):
    d = f.table("slope_uncertainty")
    d = d[d.years_of_history != "all"]
    order = ["1 to 2", "2 to 3", "over 3"]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), layout="constrained")
    models = [m for m in COLORS if m in set(d.model)]
    for ax, c, title, unit in zip(axes, ("median_width95", "interval_includes_zero", "probability_above_half"),
                                  ("Width of the 95% interval", "Interval includes zero", "Probability above half of -1 dB/year or faster"),
                                  ("dB/year", "share of eyes", "share of eyes"), strict=True):  # fmt: skip
        for i, m in enumerate(models):
            p = d[d.model == m].set_index("years_of_history").loc[order]
            ax.plot(
                np.arange(3) + (i - (len(models) - 1) / 2) * 0.08, p[c], "o-", color=COLORS[m], label=NAMES[m]
            )
        ax.set_xticks(range(3), order)
        ax.set_ylim(0, 1.12 * d[c].max())
        _style(ax, title, "years spanned by the history", unit)
        ax.set_title(title, fontsize=8.5, color=INK, loc="left")
    _legend(axes[0])
    f.save(
        fig,
        "slope_uncertainty",
        "How little a short history says about one eye's rate of change",
        "UWHVF development patients held out of the model fit. True rates are unknown.",
    )


def prior_sensitivity(f):
    d = f.table("sensitivity")
    quantities = (
        ("rate", "mean slope, dB/year"),
        ("total_slope_sd", "SD of eye slopes, dB/year"),
        ("lambda", "λ, dB/year"),
        ("fast_share", "share faster than -1 dB/year"),
    )
    names = list(dict.fromkeys(d.condition))
    fig, axes = plt.subplots(1, 4, figsize=(11.5, 4.6), layout="constrained", sharey=True)
    for ax, (q, title) in zip(axes, quantities, strict=True):
        for shift, m in ((-0.17, "M3"), (0.17, "M4")):
            if q == "lambda" and m == "M3":
                continue
            p = d[(d.quantity == q) & (d.model == m)].set_index("condition").reindex(names)
            _dots(ax, p, np.arange(len(names)) + shift, "mean", "low", "high", COLORS[m], NAMES[m], 5)
            ax.axvline(p["mean"].iloc[0], color=COLORS[m], linewidth=0.7, linestyle=":")
        _style(ax, title)
    axes[0].set_yticks(range(len(names)), names)
    axes[0].invert_yaxis()
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncols=2, fontsize=7.5, frameon=False, labelcolor=INK)
    f.save(fig, "prior_sensitivity", "Main results under other priors", REAL)


def grape(f):
    d, v = f.table("grape_estimates"), f.table("grape_variances")
    d = d[d.source == "posterior"]
    names = list(dict.fromkeys(d.condition))
    fig, axes = plt.subplots(1, 4, figsize=(12, 4.2), layout="constrained", width_ratios=[1, 1, 1, 1.1])
    panels = (
        ("beta_star", "Equal true baseline (β*)"),
        ("b3", "Equal age and IOP (b3)"),
        ("later", "Later exams, equal observed baseline"),
    )
    for ax, (q, title) in zip(axes, panels, strict=False):
        p = d[d.quantity == q].set_index("condition").reindex(names)
        _dots(ax, p, np.arange(len(names)), "mean", "low", "high", BLUE)
        r = p.iloc[0]
        ax.plot([r.frequentist_low, r.frequentist_high], [-1, -1], color=INK, linewidth=2)
        ax.plot(r.frequentist, -1, "D", color=INK, markersize=6)
        ax.axvline(0, color=MUTED, linewidth=0.8)
        ax.set_yticks(
            [-1, *range(len(names))], ["Phase 4A, lme4", *names] if ax is axes[0] else [""] * (len(names) + 1)
        )
        ax.invert_yaxis()
        _style(ax, "", "dB/year per 10 µm")
        ax.set_title(title, fontsize=8.5, color=INK, loc="left")
    p = v[(v.condition == "main") & (v.exams == "all exams") & (v.quantity != "gamma")]
    axes[3].barh(range(len(p)), p.posterior_to_prior_sd, color=BLUE, height=0.6)
    axes[3].axvline(1, color=INK, linewidth=0.8)
    axes[3].set_yticks(range(len(p)), [SYMBOLS.get(q, q) for q in p.quantity])
    axes[3].invert_yaxis()
    _style(axes[3], "", "posterior SD as a share of the prior SD")
    axes[3].set_title("Share left to the prior (1 = all)", fontsize=8.5, color=INK, loc="left")
    f.save(
        fig,
        "grape",
        "RNFL thickness and later change in mean sensitivity, with priors on the covariance",
        GRAPE,
    )


def draw(project, settings) -> None:
    f = Figures(project)
    jobs = [("sbc.csv", prior_predictive), ("sbc.csv", sbc_ranks), ("recovery.csv", recovery), ("slope_recovery.csv", slope_recovery), ("agreement.csv", agreement),
            ("agreement.csv", lambda x: posterior_parameters(x, settings)), ("agreement.csv", slope_distribution), ("predictive_checks.csv", predictive_checks),
            ("diagnostics.csv", diagnostics), ("cv_performance.csv", forecast_performance), ("cv_performance.csv", calibration), ("cv_subgroups.csv", severity),
            ("cv_subset_performance.csv", subset_forecasts), ("slope_uncertainty.csv", slope_uncertainty), ("sensitivity.csv", prior_sensitivity), ("grape_estimates.csv", grape)]  # fmt: skip
    for needed, job in jobs:
        if (f.out / needed).exists():
            job(f)
