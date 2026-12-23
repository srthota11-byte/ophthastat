"""Phase 2 figures. Only aggregates are drawn: cells with fewer than five patients are left empty."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from scipy import stats

from .explore import BLUE, INK, MUTED, ORANGE
from .forecast_inputs import folder

COLORS = {"M0": MUTED, "M1": ORANGE, "M2": "#1baf7a", "M3": BLUE, "M7": "#d6409f"}
NAMES = {
    "M0": "M0 mean of history",
    "M1": "M1 line per eye",
    "M2": "M2 common slope",
    "M3": "M3 nested mixed model",
    "M7": "M7 curved time",
}
SOURCE = "UWHVF development patients, internal cross-validation. Diagnosis and treatment are not recorded."
RAMP = LinearSegmentedColormap.from_list("blue", ["#d6e6fa", BLUE, "#0b2f63"])


def _style(ax, title, x="", y=""):
    ax.set_title(title, fontsize=9, color=INK, loc="left")
    ax.set_xlabel(x, fontsize=8, color=MUTED)
    ax.set_ylabel(y, fontsize=8, color=MUTED)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#cccccc")
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.grid(color="#eeeeee", linewidth=0.8)
    ax.set_axisbelow(True)


def _save(fig, project, name, heading, note=SOURCE):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(note, fontsize=7.5, color=MUTED, x=0.012, ha="left")
    path = project.results / "phase2" / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _cells(ax, x, y, patients, step):
    """Counts of exams in square cells, hidden where fewer than five patients contribute."""
    d = pd.DataFrame({"x": np.floor(x / step) * step, "y": np.floor(y / step) * step, "p": patients})
    g = d.groupby(["x", "y"]).p.agg(["size", "nunique"])
    g = g[g["nunique"] >= 5].reset_index()
    if g.empty:
        return
    xs, ys = (np.arange(v.min(), v.max() + 1.5 * step, step) for v in (g.x, g.y))
    z = np.full((len(ys) - 1, len(xs) - 1), np.nan)
    z[((g.y - ys[0]) / step).round().astype(int), ((g.x - xs[0]) / step).round().astype(int)] = g["size"]
    mesh = ax.pcolormesh(xs, ys, z, cmap=RAMP, norm=LogNorm(vmin=5, vmax=max(6, g["size"].max())))
    bar = ax.figure.colorbar(mesh, ax=ax, pad=0.02)
    bar.set_label("exams per cell", fontsize=7.5, color=MUTED)
    bar.ax.tick_params(labelsize=7, colors=MUTED)
    bar.outline.set_visible(False)


def performance(project, tables):
    d = tables("cv_performance")
    d = d[(d.task == "min3") & (d.use == "own_eye")].set_index("model")
    g = tables("cv_differences")
    g = g[(g.task == "min3") & (g.loss == "MAE") & (g.model == "M3 own_eye")]
    g = g[g.comparator.str.endswith("own_eye")].assign(key=lambda v: v.comparator.str[:2]).set_index("key")
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.4), layout="constrained")
    for i, m in enumerate(NAMES):
        a.plot([d.mae_low[m], d.mae_high[m]], [i, i], color=COLORS[m], linewidth=2)
        a.plot(d.mae[m], i, "o", color=COLORS[m], markersize=8)
        a.annotate(f"{d.mae[m]:.2f}", (d.mae[m], i), (0, 7), textcoords="offset points", ha="center",
                   fontsize=8, color=INK)  # fmt: skip
    a.set_yticks(range(len(NAMES)), NAMES.values())
    a.set_ylim(len(NAMES) - 0.5, -0.7)
    _style(a, "Mean absolute error, 95% interval", "dB, lower is better")
    for i, m in enumerate(g.index):
        b.plot([g.gain_low[m], g.gain_high[m]], [i, i], color=COLORS[m], linewidth=2)
        b.plot(g.gain[m], i, "o", color=COLORS[m], markersize=8)
        b.annotate(f"{g.gain[m]:.2f}", (g.gain[m], i), (0, 7), textcoords="offset points", ha="center",
                   fontsize=8, color=INK)  # fmt: skip
    b.set_yticks(range(len(g)), [f"over {m}" for m in g.index])
    b.set_ylim(len(g) - 0.5, -0.7)
    b.axvline(0, color=INK, linewidth=1)
    b.axvline(0.1, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    b.annotate("practical threshold 0.10", (0.1, len(g) - 0.55), (4, 0), textcoords="offset points",
               fontsize=7.5, color=MUTED)  # fmt: skip
    _style(b, "Gain of M3 in absolute error, paired by patient", "dB, right of zero favours M3")
    _save(fig, project, "forecast_error", "Error of forecasts one to three years ahead")


def calibration(project, tables, scored):
    d = tables("cv_performance")
    d = d[(d.task == "min3") & (d.use == "own_eye")].set_index("model")
    main = scored[(scored.task == "min3") & (scored.use == "own_eye")]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
    m3 = main[main.model == "M3"]
    _cells(a, m3["mean"], m3.y, m3.patient_id, 1.5)
    limits = [-32, 4]
    a.plot(limits, limits, color=INK, linewidth=1)
    a.set(xlim=limits, ylim=limits)
    _style(a, "M3: observed against predicted", "predicted MTD (dB)", "observed MTD (dB)")
    nominal = [50, 80, 95]
    b.plot([45, 100], [45, 100], color=INK, linewidth=1)
    for m in NAMES:
        b.plot(nominal, [100 * d[f"coverage{n}"][m] for n in nominal], "o-", color=COLORS[m], linewidth=2,
               markersize=6, label=m)  # fmt: skip
    b.legend(fontsize=8, frameon=False, labelcolor=INK)
    _style(b, "Interval coverage", "intended (%)", "achieved (%)")
    pit = stats.norm.cdf((m3.y - m3["mean"]) / m3.sd)
    c.hist(pit, bins=np.linspace(0, 1, 11), density=True, color=BLUE, edgecolor="white", linewidth=1)
    c.axhline(1, color=INK, linewidth=1)
    _style(
        c, "M3: where the observed value fell in its forecast", "forecast percentile", "density, 1 is ideal"
    )
    _save(fig, project, "forecast_calibration", "Calibration of the forecasts")


def subgroups(project, tables):
    d = tables("cv_subgroups")
    d = d[(d.use == "own_eye") & d.model.isin(["M0", "M1", "M2", "M3"])]
    names = list(dict.fromkeys(d.by))
    fig, axes = plt.subplots(1, len(names), figsize=(12, 3.4), layout="constrained")
    for ax, name in zip(axes, names, strict=True):
        part = d[d.by == name]
        order = list(dict.fromkeys(part.group))
        for k, (m, p) in enumerate(part.groupby("model")):
            x = np.array([order.index(g) for g in p.group]) + (k - 1.5) * 0.17
            ax.vlines(x, p.mae_low, p.mae_high, color=COLORS[m], linewidth=2)
            ax.plot(x, p.mae, "o", color=COLORS[m], markersize=6, label=m)
        first = part[part.model == "M3"].set_index("group").patients
        ax.set_xticks(range(len(order)), [f"{g}\nn = {first[g]}" for g in order])
        ax.set_ylim(0)
        _style(ax, name, "", "MAE (dB)" if ax is axes[0] else "")
    axes[0].legend(fontsize=8, frameon=False, ncols=2, loc="lower right")
    _save(fig, project, "forecast_subgroups", "Forecast error by situation", SOURCE + " n = patients.")


def loss_differences(project, scored):
    main = scored[(scored.task == "min3") & (scored.use == "own_eye")]
    wide = main.groupby(["patient_id", "model"]).absolute.mean().unstack()
    fig, axes = plt.subplots(1, 2, figsize=(9, 3), layout="constrained")
    for ax, m in zip(axes, ("M0", "M1"), strict=True):
        x = (wide[m] - wide.M3).clip(-4, 4)
        ax.hist(x, bins=np.arange(-4, 4.01, 0.25), color=COLORS[m], edgecolor="white", linewidth=0.8)
        ax.axvline(0, color=INK, linewidth=1)
        _style(
            ax, f"Error of {m} minus error of M3", "dB per patient, ends collect larger values", "patients"
        )
    _save(fig, project, "loss_differences", "Patient-level differences that decide H1's power")


def diagnostics(project, tables, residuals):
    checks = tables("residual_checks")
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.6), layout="constrained")
    (a, b, c), (d, e, f) = axes
    _cells(a, residuals.fitted, residuals.residual, residuals.patient_id, 1.0)
    a.axhline(0, color=INK, linewidth=1)
    _style(a, "Residuals against fitted values", "fitted MTD (dB)", "residual (dB)")
    z = residuals.residual / residuals.residual.std()
    b.hist(
        z.clip(-6, 6), bins=np.linspace(-6, 6, 61), density=True, color=BLUE, edgecolor="white", linewidth=0.4
    )
    grid = np.linspace(-6, 6, 200)
    b.plot(grid, stats.norm.pdf(grid), color=INK, linewidth=1.2)
    _style(b, "Residuals and the normal curve", "standardised residual", "density")
    p = np.r_[0.001, 0.0025, 0.005, np.arange(0.01, 1, 0.01), 0.995, 0.9975, 0.999]
    c.plot(stats.norm.ppf(p), z.quantile(p), "o", color=BLUE, markersize=4)
    c.plot([-3.3, 3.3], [-3.3, 3.3], color=INK, linewidth=1)
    _style(c, "Q-Q plot at 105 percentiles", "normal quantile", "observed quantile")
    for ax, name in ((d, "fitted level (dB)"), (e, "years since first exam"), (f, "exam number")):
        part = checks[checks.by == name].reset_index()
        bars = part.residual_mean if name == "exam number" else part.residual_sd
        ax.bar(part.index, bars, color=BLUE, width=0.7)
        labels = part.group.str.replace(" to ", " to\n") if name == "fitted level (dB)" else part.group
        ax.set_xticks(part.index, labels, fontsize=7.5)
        if name == "exam number":
            se = 1.96 * part.residual_mean_se_by_patient
            ax.vlines(part.index, bars - se, bars + se, color=INK, linewidth=1.2)
            ax.axhline(0, color=INK, linewidth=1)
            _style(ax, "Mean residual by exam number", "exam number", "dB, with 95% interval")
        else:
            _style(ax, f"Residual SD by {name}", "", "dB")
    _save(fig, project, "residual_diagnostics", "Does M3 describe the noise correctly?",
          "M3 fitted to all UWHVF development patients of the rate cohort. Cells with fewer than 5 patients are blank.")  # fmt: skip


def random_effects(project, effects, parameters):
    fit = parameters[parameters.model == "M3"].iloc[0]
    one = effects.drop_duplicates("patient_id")
    panels = [("Patient intercepts (dB)", one.patient_intercept, fit.patient_intercept_sd),
              ("Eye intercepts (dB)", effects.eye_intercept, fit.eye_intercept_sd),
              ("Patient slopes (dB/year)", one.patient_slope, fit.patient_slope_sd),
              ("Eye slopes (dB/year)", effects.eye_slope, fit.eye_slope_sd)]  # fmt: skip
    fig, axes = plt.subplots(1, 4, figsize=(12, 3), layout="constrained")
    for ax, (title, x, sd) in zip(axes, panels, strict=True):
        if x.std() == 0:
            _style(ax, f"{title}\nremoved from the model")
            continue
        edge = 4 * x.std()
        ax.hist(x.clip(-edge, edge), bins=40, density=True, color=BLUE, edgecolor="white", linewidth=0.4)
        grid = np.linspace(-edge, edge, 200)
        ax.plot(grid, stats.norm.pdf(grid, 0, sd), color=INK, linewidth=1.2)
        _style(ax, title, "", "density" if ax is axes[0] else "")
    _save(fig, project, "random_effects", "Estimated patient and eye effects",
          "Bars: shrunken estimates. Line: the normal distribution fitted by M3. Shrunken estimates are "
          "narrower than the line by design.")  # fmt: skip


def slopes(project, tables):
    observed = tables("slope_reliability_observed")
    d = observed[observed.by == "years"].reset_index()
    s = tables("simulation_slope_shrinkage")
    s = s[
        (s.scenario.isin(["base", "skewed_slopes"])) & s.group.isin(["all eyes", "fastest 5% by true slope"])
    ]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.6), layout="constrained")
    x = np.arange(len(d))
    a.bar(x - 0.2, d.observed_slope_sd, 0.36, color=ORANGE, label="observed (least squares)")
    a.bar(x + 0.2, d.model_slope_sd, 0.36, color=BLUE, label="model (pooled)")
    a.set_xticks(x, d.group)
    a.legend(fontsize=8, frameon=False)
    _style(a, "Spread of slopes in patients", "years of follow-up", "SD (dB/year)")
    b.bar(x, 100 * d.median_reliability, 0.6, color=BLUE)
    for i, v in enumerate(d.median_reliability):
        b.annotate(
            f"{100 * v:.0f}", (i, 100 * v), (0, 3), textcoords="offset points", ha="center", fontsize=8
        )
    b.set_xticks(x, d.group)
    b.set_ylim(0, 100)
    _style(
        b,
        "Reliability of an observed slope, from M3",
        "years of follow-up",
        "% of variance that is true slope",
    )
    labels = []
    for i, r in enumerate(s.itertuples()):
        for shift, kind, color in ((-0.25, "true_mean", MUTED), (0, "observed_mean", ORANGE), (0.25, "model_mean", BLUE)):  # fmt: skip
            c.bar(i + shift, getattr(r, kind), 0.23, color=color,
                  label={"true_mean": "true", "observed_mean": "observed", "model_mean": "model"}[kind] if i == 0 else None)  # fmt: skip
        labels.append({"base": "normal", "skewed_slopes": "skewed"}[r.scenario] + "\n" +
                      ("all eyes" if r.group == "all eyes" else "fastest 5%"))  # fmt: skip
    c.set_xticks(range(len(labels)), labels, fontsize=7.5)
    c.legend(fontsize=8, frameon=False, loc="lower left")
    _style(c, "SYNTHETIC: mean slope, true and estimated", "", "dB/year")
    _save(fig, project, "slope_reliability", "How far can one eye's slope be trusted?",
          "Left and centre: UWHVF development patients, where true slopes are unknown. Right: synthetic data with known slopes.")  # fmt: skip


def history(project, tables):
    d = tables("cv_history_length")
    d = d[d.model.isin(["M0", "M1", "M2", "M3"])]
    designs = list(dict.fromkeys(d.design))
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), layout="constrained", sharey=True)
    for ax, design in zip(axes, designs, strict=True):
        part = d[d.design == design]
        for k, (m, p) in enumerate(part.groupby("model")):
            x = np.arange(3) + (k - 1.5) * 0.12
            ax.vlines(x, p.mae_low, p.mae_high, color=COLORS[m], linewidth=2)
            ax.plot(x, p.mae, "o-", color=COLORS[m], markersize=6, linewidth=1, label=m)
        n = part[part.model == "M3"].patients.to_list()
        word = "last" if "last" in design else "at least"
        ax.set_xticks(range(3), [f"{word} {k}\nn = {v}" for k, v in zip((3, 4, 5), n, strict=True)])
        ax.set_ylim(0)
        _style(
            ax, f"{design[0].upper()}{design[1:]}", "exams in history", "MAE (dB)" if ax is axes[0] else ""
        )
    axes[0].set_ylim(0, 1.05 * d.mae_high.max())
    axes[0].legend(fontsize=8, frameon=False, ncols=2, loc="lower right")
    _save(fig, project, "history_length", "Does more history help? Secondary analyses",
          "Left: patients, landmarks and targets all differ. Centre: same patients, but landmarks and targets "
          "differ. Right: everything is the same except the exams supplied. n = patients.")  # fmt: skip


def draw(project) -> None:
    plt.rcParams["font.family"] = "DejaVu Sans"

    def tables(name):
        return pd.read_csv(project.results / "phase2" / f"{name}.csv")

    def private(name):
        return pd.read_parquet(folder(project) / f"{name}.parquet")

    scored = private("scored")
    performance(project, tables)
    calibration(project, tables, scored)
    subgroups(project, tables)
    loss_differences(project, scored)
    diagnostics(project, tables, private("r/residuals"))
    random_effects(project, private("r/effects"), tables("population_parameters"))
    slopes(project, tables)
    history(project, tables)
