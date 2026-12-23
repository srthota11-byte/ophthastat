"""Descriptive tables and figures from development data (UWHVF), GRAPE and LEI-SFD.

Nothing here estimates change over time or relates a predictor to a later value.
UWHVF data arrive only through ``access.load``, which cannot return protected rows.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .access import load
from .config import Project
from .pipeline import write_csv

SMALLEST_CELL = 10  # demographic counts below this are published as "<10"
# Bundled with matplotlib, so figures do not depend on the fonts of the computer.
plt.rcParams["font.family"] = "DejaVu Sans"
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"


def summary(values) -> dict:
    v = pd.Series(values, dtype=float).dropna()
    q = v.quantile([0.25, 0.5, 0.75])
    return {
        "n": len(v),
        "minimum": v.min(),
        "q1": q[0.25],
        "median": q[0.5],
        "q3": q[0.75],
        "maximum": v.max(),
        "mean": v.mean(),
        "sd": v.std(),
    }


def suppress(n: int):
    return f"<{SMALLEST_CELL}" if 0 < n < SMALLEST_CELL else int(n)


def _intervals(exams):
    return exams.sort_values(["eye_id", "visit"]).groupby("eye_id").years.diff().dropna()


def characteristics(sets: dict) -> pd.DataFrame:
    rows = []
    for name, (exams, metric) in sets.items():
        eyes = exams.groupby("eye_id").agg(
            visits=("visit", "size"), first=("years", "min"), last=("years", "max")
        )
        people = exams.sort_values("age_years").groupby("patient_id").first()
        baseline = exams.sort_values(["eye_id", "years"]).groupby("eye_id")[metric].first()
        both = exams.groupby("patient_id").eye_id.nunique()
        sexes = people.sex.where(people.sex.isin(["F", "M"]), "other or not recorded").value_counts()
        rows.append(
            {
                "group": name,
                "patients": len(people),
                "eyes": len(eyes),
                "exams": len(exams),
                "patients_with_both_eyes": int((both == 2).sum()),
            }
            | {f"sex_{k}": suppress(int(sexes.get(k, 0))) for k in ("F", "M", "other or not recorded")}
        )
        for label, values in {
            "age at first exam (years)": people.age_years,
            "visits per eye": eyes.visits,
            "follow-up per eye (years)": eyes["last"] - eyes["first"],
            "interval between visits (years)": _intervals(exams),
            f"first {metric}": baseline,
        }.items():
            s = summary(values)
            rows[-1] |= {f"{label}: median": s["median"], f"{label}: q1": s["q1"], f"{label}: q3": s["q3"]}
    table = pd.DataFrame(rows).set_index("group").T.rename_axis("measure").reset_index()
    return table.dropna(how="all", subset=table.columns[1:])


def distributions(sets: dict) -> pd.DataFrame:
    """Per-exam spread of each metric, one row for each dataset and metric. Never combined."""
    rows = []
    for name, (frame, columns) in sets.items():
        rows += [{"source": name, "measure": c} | summary(frame[c]) for c in columns]
    return pd.DataFrame(rows)


def pointwise(sets: dict) -> pd.DataFrame:
    rows = []
    for name, points in sets.items():
        share = points[points.status != "blind_spot"].status.value_counts()
        rows.append(
            {
                "source": name,
                "values": int(share.sum()),
                "left_censored": int(share.get("left_censored", 0)),
                "missing": int(share.get("missing", 0)),
                "left_censored_percent": 100 * share.get("left_censored", 0) / share.sum(),
            }
        )
    return pd.DataFrame(rows)


def grape_structure(visits, baseline, floor) -> pd.DataFrame:
    b = baseline.assign(patient_id=baseline.eye_id.str.rsplit(":", n=1).str[0])
    has = b[b.rnfl_mean_um.notna()]
    oag = has[has.category == "OAG"]
    groups = {
        "All eyes": b,
        "Open-angle glaucoma": b[b.category == "OAG"],
        "Angle-closure glaucoma": b[b.category == "ACG"],
        "Baseline RNFL recorded": has,
        "Baseline RNFL missing": b[b.rnfl_mean_um.isna()],
        f"RNFL at or below {floor} um (possible floor)": has[has.rnfl_mean_um <= floor],
        "Open-angle with RNFL (E1 cohort)": oag,
        f"Open-angle with RNFL above {floor} um (E1 sensitivity)": oag[oag.rnfl_mean_um > floor],
    }
    exams = visits.eye_id.value_counts()
    return pd.DataFrame(
        [
            {
                "group": k,
                "patients": g.patient_id.nunique(),
                "eyes": len(g),
                "exams": int(exams.reindex(g.eye_id).sum()),
            }
            for k, g in groups.items()
        ]
    )


def _panel(ax, values, bins, title, color=BLUE):
    ax.hist(values, bins=bins, color=color, edgecolor="white", linewidth=0.8)
    middle = float(np.median(values))
    ax.axvline(middle, color=INK, linewidth=1.2, linestyle=(0, (4, 3)))
    ax.set_title(f"{title}\nmedian {middle:.3g}, n = {len(values):,}", fontsize=9, color=INK, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#cccccc")
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
    ax.set_axisbelow(True)


def _save(fig, project, name, heading, note):
    fig.suptitle(heading, fontsize=11, color=INK, x=0.012, ha="left", fontweight="bold")
    fig.supxlabel(note, fontsize=7.5, color=MUTED, x=0.012, ha="left")
    fig.tight_layout()
    folder = project.results / "figures"
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{name}.png", dpi=200, metadata={"Software": None})
    plt.close(fig)


def figures(project, dev, rate, grape, baseline, lei, floor):
    per_eye = rate.groupby("eye_id").agg(n=("visit", "size"), t=("t", "max"))
    first_two = rate[rate.position <= 2].groupby("eye_id").mtd_db.mean()
    fig, ax = plt.subplots(2, 2, figsize=(8, 5.4))
    _panel(ax[0, 0], per_eye.n, np.arange(2.5, 25.5), "Exams per eye")
    _panel(ax[0, 1], per_eye.t, np.arange(0, 21), "Follow-up per eye (years)")
    gaps = rate.sort_values(["eye_id", "t"]).groupby("eye_id").t.diff().dropna()
    _panel(ax[1, 0], gaps, np.arange(0, 5.01, 0.25), "Time between exams (years)")
    _panel(ax[1, 1], first_two, np.arange(-34, 0, 2), "Baseline MTD (dB), mean of first two exams")
    _save(
        fig,
        project,
        "uwhvf_rate_cohort",
        "UWHVF rate cohort, development patients only",
        "Diagnosis is not recorded in UWHVF. Dashed line: median, including any values beyond the axes.",
    )
    fig, ax = plt.subplots(2, 2, figsize=(8, 5.4))
    eyes = grape.groupby("eye_id").agg(n=("visit", "size"), t=("years", "max"))
    _panel(ax[0, 0], eyes.n, np.arange(1.5, eyes.n.max() + 1), "Visits per eye")
    _panel(ax[0, 1], eyes.t, np.arange(0, 7.51, 0.5), "Follow-up per eye (years)")
    _panel(ax[1, 0], grape[grape.visit == 1].ms_db, np.arange(0, 31, 2), "Baseline mean sensitivity (dB)")
    rnfl = baseline.rnfl_mean_um.dropna()
    _panel(ax[1, 1], rnfl, np.arange(40.5, 141, 5), "Baseline mean RNFL thickness (µm)")
    for bar in ax[1, 1].patches:
        if bar.get_x() < floor:
            bar.set_facecolor(ORANGE)
    ax[1, 1].text(
        0.98,
        0.92,
        f"Orange: {floor} µm or less,\nnear the measurement floor",
        fontsize=8,
        color=INK,
        ha="right",
        va="top",
        transform=ax[1, 1].transAxes,
    )
    _save(
        fig,
        project,
        "grape_baseline",
        "GRAPE, all eyes",
        "RNFL was measured once, at baseline. Dashed line: median.",
    )
    fig, ax = plt.subplots(2, 2, figsize=(8, 5.4), sharex="col")
    _panel(ax[0, 0], dev.mtd_db, np.arange(-36, 21, 2), "UWHVF MTD (dB), Humphrey 24-2")
    _panel(ax[0, 1], dev.ms_db, np.arange(0, 37, 2), "UWHVF mean sensitivity (dB), Humphrey 24-2")
    _panel(ax[1, 0], lei.mtd_db, np.arange(-36, 21, 2), "SYNTHETIC LEI-SFD MTD (dB)", "#898781")
    _panel(ax[1, 1], grape.ms_db, np.arange(0, 37, 2), "GRAPE mean sensitivity (dB), Octopus G1")
    _save(
        fig,
        project,
        "metrics_by_source",
        "Each source and metric on its own: these values are never pooled",
        "All exams. UWHVF: development patients only. Grey: simulated data, 'reliable' variant. "
        "Dashed line: median.",
    )


def explore(project: Project) -> None:
    dev, rate = load(project, "uwhvf", "visits"), load(project, "uwhvf", "rate_exams")
    history = load(project, "uwhvf", "forecast_history")
    grape, baseline = load(project, "grape", "visits"), load(project, "grape", "baseline")
    lei = load(project, "lei_sfd", "visits")
    lei = lei[lei.variant == "reliable"]
    floor = project.study["grape"]["rnfl_floor_um"]
    out = project.results / "development"
    write_csv(
        characteristics(
            {
                "UWHVF, all development exams": (dev, "mtd_db"),
                "UWHVF, development rate cohort": (rate, "mtd_db"),
                "GRAPE, all eyes": (grape, "ms_db"),
                "SYNTHETIC LEI-SFD, reliable variant": (lei, "mtd_db"),
            }
        ),
        out / "characteristics.csv",
    )
    write_csv(
        distributions(
            {
                "UWHVF development, Humphrey 24-2": (dev, ["mtd_db", "ms_db", "psd_db"]),
                "GRAPE, Octopus G1": (grape, ["ms_db", "iop_mmhg"]),
                "GRAPE, baseline only": (
                    baseline,
                    [
                        "cct_um",
                        "rnfl_mean_um",
                        "rnfl_superior_um",
                        "rnfl_nasal_um",
                        "rnfl_inferior_um",
                        "rnfl_temporal_um",
                    ],
                ),
                "SYNTHETIC LEI-SFD, reliable variant": (lei, ["mtd_db", "ms_db"]),
            }
        ),
        out / "distributions.csv",
    )
    lei_points = load(project, "lei_sfd", "points")
    write_csv(
        pointwise(
            {
                "UWHVF development": load(project, "uwhvf", "points"),
                "GRAPE": load(project, "grape", "points"),
                "SYNTHETIC LEI-SFD, reliable variant": lei_points[lei_points.variant == "reliable"],
            }
        ),
        out / "pointwise_status.csv",
    )
    write_csv(grape_structure(grape, baseline, floor), out / "grape_structure.csv")
    eyes = history.groupby("eye_id").agg(n=("visit", "size"), t=("t", "max"))
    write_csv(
        pd.DataFrame(
            [
                {"measure": "history exams at the landmark"} | summary(eyes.n),
                {"measure": "history span at the landmark (years)"} | summary(eyes.t),
            ]
        ),
        out / "forecast_history.csv",
    )
    figures(project, dev, rate, grape, baseline, lei, floor)
