"""Phase 7 inputs and the three scores that every development check reports.

Everything is rebuilt from the development exams with the Phase 1 cohort code. For a trial run the
outcomes are replaced by invented ones on the same visit times, so nothing real is looked at.
"""

import copy
from dataclasses import dataclass

import numpy as np
import pandas as pd
import yaml
from scipy import optimize

from . import noise_model as nm
from .access import load
from .cohorts import EPS, clean_exams, forecast_cohort, rate_cohort, risk_cohort
from .linkage import duplicate_records
from .reliability import lines
from .risk_benchmarks import patient_weights
from .risk_inputs import eye_table, risk_settings
from .scoring import Bootstrap, crps_normal

INVENTED = {
    "intercept_db": -7.0,
    "slope_db_per_year": -0.15,
    "patient_intercept_sd": 4.0,
    "patient_slope_sd": 0.4,
    "patient_correlation": 0.0,
    "eye_intercept_sd": 3.6,
    "eye_slope_sd": 0.2,
    "eye_correlation": 0.0,
    "residual_sd": 1.8,
}


def load_settings(root) -> dict:
    return yaml.safe_load((root / "config" / "sensitivity_scenarios.yaml").read_text(encoding="utf-8"))


@dataclass
class Variant:
    """One version of the cohort rules and the tables that follow from it."""

    name: str
    rate: pd.DataFrame  # patient_id, eye_id, t, visit (age), y
    tasks: pd.DataFrame
    history: pd.DataFrame
    targets: pd.Series  # by eye
    risk: pd.DataFrame


class Inputs:
    """Development exams of UWHVF, the fixed folds and the cohort rules."""

    def __init__(self, project, settings, invented=False):
        self.project, self.settings, self.invented = project, settings, invented
        self.visits = load(project, "uwhvf", "visits").sort_values(["eye_id", "years", "visit"])
        links = pd.read_parquet(project.private / "uwhvf_links.parquet")
        self.duplicates = duplicate_records(
            self.visits, dict(zip(links.patient_id, links.person_id, strict=True))
        )
        self.linked = set(links.patient_id)
        home = project.production_artifacts  # folds are always those of the accepted runs
        folds = pd.read_parquet(home / "phase2/inputs/folds.parquet")
        self.folds = folds[folds.repeat_id == 1].set_index("patient_id").fold
        folds = pd.read_parquet(home / "phase5/inputs/folds.parquet")
        self.risk_folds = folds[folds.repeat_id == 1].set_index("patient_id").fold
        self.stored = pd.read_parquet(home / "phase3/scored.parquet")
        self.boot = Bootstrap(settings["run"]["bootstrap"], settings["run"]["seed"])
        if invented:
            self._invent()
        self.main = self.variant("main", {})
        if not invented:
            self._check()

    def _invent(self):
        rng = np.random.default_rng(1)
        v = self.visits.assign(t=lambda d: d.years - d.groupby("eye_id").years.transform("first"))
        made = nm.synthetic(rng, v.assign(visit=v.age_years, number=v.visit), INVENTED)
        self.visits = made.assign(mtd_db=made.y.clip(-33, 4.9), visit=made.number).drop(
            columns=["y", "number", "t", "true_slope"]
        )
        self.visits["psd_db"] = 1.2 + rng.gamma(1.2, 2.5, len(self.visits))
        s = self.stored
        self.stored = s.assign(crps=rng.gamma(2, 0.6, len(s)), absolute=rng.gamma(2, 0.8, len(s)))

    def _check(self):
        m, e = self.main, self.settings["expected"]
        found = {"rate": (m.rate, True), "forecast": (m.tasks, False), "risk": (m.risk, False)}
        for name, (d, exams) in found.items():
            got = {"patients": d.patient_id.nunique(), "eyes": d.eye_id.nunique()}
            if exams:
                got["exams"] = len(d)
            if got != e[name]:
                raise ValueError(f"the {name} cohort has {got}, not {e[name]}")

    def variant(self, name, rule: dict) -> Variant:
        """Apply one change of the cohort rules and rebuild every table."""
        study, visits = copy.deepcopy(self.project.study), self.visits
        for part in ("baseline", "exams", "forecast", "rate"):
            study[part] |= rule.get(part, {})
        duplicates = self.linked if rule.get("linked") else self.duplicates
        if n := rule.get("drop_first"):
            visits = visits[visits.groupby("eye_id").cumcount() >= n]
        if (low := rule.get("minimum_mtd_db")) is not None:
            visits = visits[visits.mtd_db >= low]
        if years := rule.get("maximum_years"):
            visits = visits[visits.years - visits.groupby("eye_id").years.transform("first") <= years]
        rate = rate_cohort(visits, study, duplicates)[1]["rate_exams"]
        rate = rate.assign(visit=rate.age_years, y=rate.mtd_db)[["patient_id", "eye_id", "t", "visit", "y"]]
        f = forecast_cohort(visits, study, duplicates)[1]
        risk = eye_table(risk_cohort(visits, study, duplicates)[1], risk_settings(self.project), study)
        return Variant(
            name,
            rate.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True),
            f["forecast_landmarks"],
            f["forecast_history"].rename(columns={"mtd_db": "y"})[["patient_id", "eye_id", "t", "y"]],
            f["forecast_targets"].set_index("eye_id").target_mtd_db,
            risk,
        )

    def clean(self) -> pd.DataFrame:
        """Every retained exam of eyes that meet the baseline rule, with or without enough follow-up."""
        return clean_exams(self.visits, self.project.study, "all", self.duplicates).current

    # Forecasts -----------------------------------------------------------------------------------

    def cross_validated(self, rate, tasks, history, noise="constant", serial_years=None):
        """Held-out forecasts of M0, M1 and the mixed model with the given noise, one row per eye."""
        parts, fits = [], []
        fold = rate.patient_id.map(self.folds)
        start = None
        kind = noise if isinstance(noise, nm.Noise) else nm.Noise(noise)
        for k in range(1, int(self.folds.max()) + 1):
            held = tasks[tasks.patient_id.map(self.folds) == k]
            if held.empty:
                continue
            f = nm.fit(rate[fold != k], kind, start=start)
            start = f.start
            own = history[history.eye_id.isin(held.eye_id)]
            parts.append(nm.forecast(f, held, own))
            fits.append(f)
        return pd.concat(parts, ignore_index=True), fits

    def losses(self, forecasts, tasks, history, targets) -> pd.DataFrame:
        d = tasks[["patient_id", "eye_id", "target_t"]].merge(forecasts, on="eye_id", validate="one_to_one")
        s = lines(history).set_index("eye_id")
        mean = history.groupby("eye_id")[["t", "y"]].mean()
        m0 = d.eye_id.map(mean.y)
        m1 = m0 + d.eye_id.map(s.slope) * (d.target_t - d.eye_id.map(mean.t))
        y = d.eye_id.map(targets)
        return d.assign(
            y=y,
            m0=m0,
            m1=m1,
            abs_m0=(m0 - y).abs(),
            abs_m1=(m1 - y).abs(),
            abs_m3=(d["mean"] - y).abs(),
            crps=crps_normal(y, d["mean"], d.sd),
        )

    def gains(self, losses, weights=None) -> list[dict]:
        """Mean gain of the mixed model over M0 and M1, every patient counting once."""
        rows = []
        for other in ("m0", "m1"):
            gain = losses[f"abs_{other}"] - losses.abs_m3
            rows.append({"measure": f"MAE gain over {other.upper()} (dB)"} | self.mean(gain, losses, weights))
        return rows

    def mean(self, value, d, weights=None) -> dict:
        w = pd.Series(1.0, d.index) if weights is None else pd.Series(np.asarray(weights), d.index)
        p = pd.DataFrame({"p": d.patient_id, "x": value * w, "w": w}).groupby("p").mean()
        draws = self.boot.means(p.to_numpy())
        low, high = np.percentile(draws[:, 0] / draws[:, 1], [2.5, 97.5])
        return {
            "patients": len(p),
            "eyes": len(d),
            "estimate": p.x.mean() / p.w.mean(),
            "low": low,
            "high": high,
        }

    def h2_rows(self, task="min3") -> pd.DataFrame:
        """Stored cross-validated CRPS of M3 and M4 (Phase 3), averaged over the repeats of the folds."""
        s = self.stored
        s = s[(s.task == task) & (s.use == "own_eye")]
        wide = s.pivot_table(index=["patient_id", "eye_id"], columns="model", values="crps").reset_index()
        return wide.assign(gain=wide.M3 - wide.M4)

    def h2(self, eyes=None, weights=None, task="min3") -> dict:
        """CRPS gain of M4 over M3 without refitting. ``weights`` is a series by eye."""
        d = self.h2_rows(task)
        if eyes is not None:
            d = d[d.eye_id.isin(set(eyes))].reset_index(drop=True)
        w = None if weights is None else d.eye_id.map(weights).to_numpy()
        return {"measure": "CRPS gain of M4 over M3 (dB)"} | self.mean(d.gain, d, w)

    # Risk ----------------------------------------------------------------------------------------

    def h3(self, table, weights=None) -> dict:
        d = self.h3_predictions(table)
        return {"measure": "R2 of H3"} | self.r2(d, weights)

    def h3_predictions(self, table) -> pd.DataFrame:
        d = table.assign(fold=table.patient_id.map(self.risk_folds).to_numpy()).reset_index(drop=True)
        if d.fold.isna().any():  # patients who enter only under a changed rule
            new = d.patient_id[d.fold.isna()].unique()
            extra = {p: i % 10 + 1 for i, p in enumerate(sorted(new))}
            d["fold"] = d.fold.fillna(d.patient_id.map(extra))
        d["mean"], d["base"] = np.nan, np.nan
        for k in np.unique(d.fold):
            train, held = d[d.fold != k], d.fold == k
            beta = fit_h3(train)["beta"]
            d.loc[held, "mean"] = np.column_stack([np.ones(held.sum()), d.loc[held, X]]) @ beta
            d.loc[held, "base"] = train.groupby("patient_id").y.mean().mean()
        return d

    def r2(self, d, weights=None) -> dict:
        w = np.ones(len(d)) if weights is None else np.asarray(weights, float)
        p = pd.DataFrame({"p": d.patient_id, "e": w * (d["mean"] - d.y) ** 2, "b": w * (d.base - d.y) ** 2})
        p = p.groupby("p").mean()
        draws = self.boot.means(p.to_numpy())
        low, high = np.percentile(1 - draws[:, 0] / draws[:, 1], [2.5, 97.5])
        return {
            "patients": len(p),
            "eyes": len(d),
            "estimate": 1 - p.e.sum() / p.b.sum(),
            "low": low,
            "high": high,
        }


# H3's regression, in numpy -----------------------------------------------------------------------

X = ["age", "mtd", "psd"]


def fit_h3(d: pd.DataFrame, x=None) -> dict:
    """Random patient intercept, REML, eyes of one patient equally correlated. As lme4 in Phase 5."""
    x = np.column_stack([np.ones(len(d)), d[X].to_numpy(float)]) if x is None else x
    y, who = d.y.to_numpy(float), pd.factorize(d.patient_id)[0]
    n, groups = np.bincount(who), who.max() + 1
    z = np.column_stack([x, y])
    totals = np.zeros((groups, z.shape[1]))
    np.add.at(totals, who, z)
    plain, k = z.T @ z, x.shape[1]

    def parts(r):
        shrink = r / (1 - r + n * r)
        cross = (plain - (totals * shrink[:, None]).T @ totals) / (1 - r)
        logdet = ((n - 1) * np.log(1 - r) + np.log(1 - r + n * r)).sum()
        return cross, logdet, shrink

    def loss(r):
        cross, logdet, _ = parts(r)
        beta = np.linalg.solve(cross[:k, :k], cross[:k, k])
        s2 = (cross[k, k] - cross[:k, k] @ beta) / (len(y) - k)
        return 0.5 * ((len(y) - k) * np.log(s2) + logdet + np.linalg.slogdet(cross[:k, :k])[1])

    r = 0.0
    if n.max() > 1:
        r = optimize.minimize_scalar(loss, bounds=(0, 0.999), method="bounded", options={"xatol": 1e-7}).x
        r = 0.0 if loss(0.0) <= loss(r) else r
    cross, _, shrink = parts(r)
    inverse = np.linalg.inv(cross[:k, :k])
    beta = inverse @ cross[:k, k]
    s2 = (cross[k, k] - cross[:k, k] @ beta) / (len(y) - k)
    # Patient-level sandwich.
    e = y - x @ beta
    te, tx = np.bincount(who, e), totals[:, :k]
    weighted = (e - (shrink * te)[who]) / (1 - r)
    scores = np.zeros((groups, k))
    np.add.at(scores, who, x * weighted[:, None])
    robust = inverse @ (scores.T @ scores) @ inverse * groups / (groups - 1)
    return {
        "beta": beta,
        "se": np.sqrt(np.diag(inverse) * s2),
        "robust": np.sqrt(np.diag(robust)),
        "correlation": r,
        "sd": np.sqrt(s2),
        "totals": tx,
    }


__all__ = ["EPS", "Inputs", "Variant", "X", "fit_h3", "load_settings", "patient_weights"]
