"""How far do E1's three estimands depend on RNFL error, noise, dropout and the level-change link?

GRAPE has one RNFL measurement per eye. Its error can't be estimated here, so a range is assumed.
Associations only: nothing below is causal, and nothing replicates the finding in other patients.
"""

import numpy as np
import pandas as pd
from scipy import stats

from . import noise_model as nm
from .sensitivity_checks import Context, chosen_eyes, impute, unrecorded

COVARIATES = ("rnfl", "age", "iop")
ESTIMANDS = ("beta_star", "b3", "later")
Z = stats.norm.ppf(0.975)


def later_visits(d: pd.DataFrame) -> pd.DataFrame:
    d = d.sort_values(["patient_id", "eye_id", "t"])
    first = ~d.duplicated("eye_id")
    y0 = d[first].set_index("eye_id").y
    out = d[~first.to_numpy()]
    return out.assign(y0=out.eye_id.map(y0) - y0.mean()).reset_index(drop=True)


def estimands(d: pd.DataFrame, noise="constant", later=True, one_eye=None, start=(None, None)) -> dict:
    """b3, beta-star and the later-exam slope difference per 10 um, as in Phase 4A."""
    f = nm.fit(d, noise, COVARIATES, one_eye=one_eye, start=start[0])
    b = dict(zip(f.names, f.beta, strict=True))
    total = f.patient + f.eye
    gamma = total[0, 1] / total[0, 0]
    out = {
        "b1": b["rnfl"],
        "b3": b["rnfl:t"],
        "gamma": gamma,
        "beta_star": b["rnfl:t"] - gamma * b["rnfl"],
        "converged": f.converged,
    }
    i = f.names.index("rnfl:t")
    out["b3_se"] = np.sqrt(f.cov[i, i])
    starts = [f.start, None]
    if later:
        g = nm.fit(later_visits(d), noise, (*COVARIATES, "y0"), one_eye=one_eye, start=start[1])
        i = g.names.index("rnfl:t")
        out |= {"later": g.beta[i], "later_se": np.sqrt(g.cov[i, i])}
        out["converged"] &= g.converged
        starts[1] = g.start
    return out | {"start": starts}


def resample(rng, d: pd.DataFrame) -> pd.DataFrame:
    """Draw patients. Both eyes and every visit travel together, and each copy is a new patient."""
    index = list(d.groupby("patient_id").indices.values())
    drawn = rng.integers(0, len(index), len(index))
    rows = np.concatenate([index[k] for k in drawn])
    copy = np.repeat(np.arange(len(drawn)), [len(index[k]) for k in drawn]).astype(str)
    out = d.iloc[rows].reset_index(drop=True)
    return out.assign(
        patient_id=copy + "/" + out.patient_id.astype(str), eye_id=copy + "/" + out.eye_id.astype(str)
    )


# Synthetic eyes -------------------------------------------------------------------------------------------


def truth(s: dict) -> dict:
    gamma = s["correlation"] * s["slope_sd"] / s["intercept_sd"]
    share = s["intercept_sd"] ** 2 / (s["intercept_sd"] ** 2 + s["residual_sd"] ** 2)
    b3 = s["beta_star"] + gamma * s["b1"]
    return {"gamma": gamma, "b3": b3, "beta_star": s["beta_star"], "later": b3 - share * gamma * s["b1"]}


def simulate(rng, design: pd.DataFrame, s: dict) -> pd.DataFrame:
    """GRAPE-like eyes on given visit times, as Phase 4A's generator with more kinds of noise and loss."""
    d = design.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True)
    d["t"] = d.t * s.get("followup", 1.0)
    eyes = d[["patient_id", "eye_id"]].drop_duplicates().reset_index(drop=True)
    owner = pd.factorize(eyes.patient_id)[0]
    n, m = owner.max() + 1, len(eyes)

    def shared(share):
        return np.sqrt(share) * rng.standard_normal(n)[owner] + np.sqrt(1 - share) * rng.standard_normal(m)

    true = truth(s)
    x, age = s["rnfl_sd"] * shared(s["rnfl_patient_share"]), 1.5 * rng.standard_normal(n)[owner]
    iop, z, w = shared(0.5), shared(s["patient_share"]), shared(s["patient_share"])
    level = 21 + s["b1"] * x - 0.5 * age + s["intercept_sd"] * z
    r = s["correlation"]
    slope = (
        s["mean_slope"]
        + true["b3"] * x
        - 0.05 * age
        - 0.03 * iop
        + s["slope_sd"] * (r * z + np.sqrt(1 - r * r) * w)
    )
    seen = x + s.get("rnfl_error_um", 0) / 10 * rng.standard_normal(m)
    if s.get("floor"):
        lowest = (57 - 80) / 10
        seen = np.where(seen < lowest, lowest + 0.2 * rng.standard_normal(m), seen)
    eye = pd.factorize(d.eye_id)[0]
    md = level[eye] + slope[eye] * d.t.to_numpy()
    sd = s["residual_sd"] * (np.maximum(0.5, 1 + 0.08 * (21 - md)) if s.get("noise") == "level" else 1.0)
    kind = {k: s[k] for k in ("serial_share", "serial_years") if k in s}
    if s.get("noise") == "heavy_tails":
        kind["df"] = 5
    y = md + sd * nm.random_noise(rng, d, {"residual_sd": 1.0}, md, kind)
    out = d[["patient_id", "eye_id", "visit", "t"]].assign(y=y, rnfl=seen[eye], age=age[eye], iop=iop[eye])
    if s.get("leave_share"):  # truly fast patients leave early; everyone keeps two exams
        patient = pd.Series(slope).groupby(owner).mean().to_numpy()
        score = -s["leave_log_odds"] * (patient - patient.mean()) / patient.std()
        chance = 1 / (1 + np.exp(-(np.log(s["leave_share"] / (1 - s["leave_share"])) + score)))
        last = d.groupby("patient_id").t.max().reindex(eyes.patient_id.drop_duplicates()).to_numpy()
        leaves = np.where(rng.random(n) < chance, rng.random(n) * last, np.inf)
        keep = (out.t.to_numpy() <= leaves[owner][eye]) | (out.groupby("eye_id").cumcount().to_numpy() < 2)
        out = out[keep].reset_index(drop=True)
    return out


def scenario_block(c: Context, name: str, design, first, count) -> list[dict]:
    s = c.settings["rnfl"]
    world, rows = s["base"] | s["scenarios"][name], []
    true = truth(world)
    for r in range(first, first + count):
        rng = np.random.default_rng([c.settings["run"]["seed"], 7, list(s["scenarios"]).index(name), r])
        e = estimands(simulate(rng, design, world))
        for k in ESTIMANDS:
            rows.append(
                {
                    "scenario": name,
                    "estimand": k,
                    "truth": true[k],
                    "replicate": r,
                    "estimate": e[k],
                    "se": e.get(f"{k}_se", np.nan),
                    "converged": e["converged"],
                }
            )
    return rows


# RNFL error: simulation and extrapolation ---------------------------------------------------------


def extrapolate(steps, values) -> np.ndarray:
    """Quadratic in the added error, read off at minus one, which stands for no error."""
    x = np.column_stack([np.ones(len(steps)), steps, np.square(steps)])
    return np.array([1.0, -1.0, 1.0]) @ np.linalg.lstsq(x, values, rcond=None)[0]


def simex(rng, d: pd.DataFrame, error_um, steps, copies) -> dict:
    """Cook and Stefanski's estimate for a stated error SD. The two eyes' errors are independent."""
    e = estimands(d)
    start, values = e["start"], [[e[k] for k in ESTIMANDS]]
    eye, eyes = pd.factorize(d.eye_id)
    for step in steps:
        total = []
        for _ in range(copies):
            extra = np.sqrt(step) * error_um / 10 * rng.standard_normal(len(eyes))
            one = estimands(d.assign(rnfl=d.rnfl + extra[eye]), start=start)
            total.append([one[k] for k in ESTIMANDS])
        values.append(np.mean(total, 0))
    values = np.array(values)
    corrected = extrapolate([0.0, *steps], values)
    return {
        "naive": dict(zip(ESTIMANDS, values[0], strict=True)),
        "corrected": dict(zip(ESTIMANDS, corrected, strict=True)),
        "path": values,
    }


def simex_job(c: Context, d, error_um, resampled: int) -> list[dict]:
    """The estimate itself (resample 0, many copies) or one patient resample (few copies)."""
    s = c.settings["rnfl"]["simex"]
    rng = np.random.default_rng([c.settings["run"]["seed"], 8, int(10 * error_um), resampled])
    use = d if resampled == 0 else resample(rng, d)
    out = simex(rng, use, error_um, s["steps"], s["copies"] if resampled == 0 else s["copies_in_resample"])
    return [
        {
            "error_sd_um": error_um,
            "resample": resampled,
            "estimand": k,
            "naive": out["naive"][k],
            "corrected": out["corrected"][k],
        }
        for k in ESTIMANDS
    ]


def simex_validation(c: Context, design, error_um, first, count) -> list[dict]:
    """Known truth: does the correction undo the error if its size is stated correctly?"""
    s, rows = c.settings["rnfl"], []
    world = s["base"] | {"rnfl_error_um": error_um}
    true = truth(world)
    for r in range(first, first + count):
        rng = np.random.default_rng([c.settings["run"]["seed"], 9, int(10 * error_um), r])
        out = simex(
            rng, simulate(rng, design, world), error_um, s["simex"]["steps"], s["simex"]["copies_in_resample"]
        )
        rows += [
            {
                "error_sd_um": error_um,
                "replicate": r,
                "estimand": k,
                "truth": true[k],
                "naive": out["naive"][k],
                "corrected": out["corrected"][k],
            }
            for k in ESTIMANDS
        ]
    return rows


# Calibration of the bootstrap interval ------------------------------------------------------------


LEVELS = (0.90, 0.95, 0.96, 0.97, 0.975, 0.98, 0.985, 0.99, 0.995)


def calibration_job(c: Context, design, r: int) -> list[dict]:
    """Percentile intervals at several nominal levels, for one synthetic data set."""
    s = c.settings["rnfl"]
    world = s["base"] | s["scenarios"][s["calibration"]["scenario"]]
    rng, true = np.random.default_rng([c.settings["run"]["seed"], 10, r]), truth(world)
    d = simulate(rng, design, world)
    start = estimands(d)["start"]
    draws = []
    for _ in range(s["calibration"]["resamples"]):
        e = estimands(resample(rng, d), start=start)
        draws.append([e[k] for k in ESTIMANDS])
    draws, rows = np.array(draws), []
    for level in LEVELS:
        low, high = np.quantile(draws, [(1 - level) / 2, (1 + level) / 2], axis=0)
        rows += [
            {"replicate": r, "nominal": level, "estimand": k, "covered": low[j] <= true[k] <= high[j]}
            for j, k in enumerate(ESTIMANDS)
        ]
    return rows


# GRAPE itself -------------------------------------------------------------------------------------


def grape(c: Context) -> pd.DataFrame:
    d = pd.read_parquet(c.inputs.project.root / "artifacts/phase4a/inputs/main.parquet")
    d = d.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True)
    if c.inputs.invented:
        rng = np.random.default_rng(3)
        return simulate(rng, d, c.settings["rnfl"]["base"])
    expected = c.settings["expected"]["grape"]
    got = {"patients": d.patient_id.nunique(), "eyes": d.eye_id.nunique(), "exams": len(d)}
    if got != expected:
        raise ValueError(f"the GRAPE cohort has {got}, not {expected}")
    return d


def grape_bootstrap(c: Context) -> pd.DataFrame:
    """Phase 4A's stored patient resamples: b1, b3, gamma and the three estimands of RNFL."""
    d = pd.read_parquet(c.inputs.project.root / "artifacts/phase4a/r/bootstrap_main.parquet")
    return d[(d.predictor == "rnfl") & ~d.star_failed & ~d.later_failed]


def gamma_table(c: Context, d) -> pd.DataFrame:
    """The adjusted difference for a stated link between level and change, instead of the estimated one."""
    low, high, step = c.settings["rnfl"]["gamma_grid"]
    e, b = estimands(d), grape_bootstrap(c)
    rows = []
    for g in np.arange(low, high + step / 2, step):
        x = b.b3 - g * b.b1
        rows.append(
            {
                "gamma_per_year": round(g, 4),
                "estimate": e["b3"] - g * e["b1"],
                "low": x.quantile(0.025),
                "high": x.quantile(0.975),
            }
        )
    out = pd.DataFrame(rows)
    q = b.gamma.quantile([0.025, 0.975])
    return out.assign(
        estimated_gamma=e["gamma"],
        gamma_low=q[0.025],
        gamma_high=q[0.975],
        gamma_at_zero=e["b3"] / e["b1"],
        share_of_resamples_past_zero=(b.b3 - b.gamma * b.b1 <= 0).mean(),
        share_with_gamma_past_zero=(b.gamma >= e["b3"] / e["b1"]).mean(),
    )


def grape_noise(c: Context, d, noise: str, resampled: int) -> list[dict]:
    from .sensitivity_checks import noise_of

    rng = np.random.default_rng([c.settings["run"]["seed"], 11, resampled])
    kind = noise_of(c.settings, noise)
    kind.knots = (27.0, 21.0, 12.0, 3.0)  # mean sensitivity runs from about 0 to 30 dB
    e = estimands(d if resampled == 0 else resample(rng, d), kind)
    return [
        {"check": "R4", "case": noise, "resample": resampled, "estimand": k, "estimate": e[k]}
        for k in ESTIMANDS
    ]


def grape_one_eye(c: Context, d, draw: int) -> list[dict]:
    one = d[d.eye_id.isin(chosen_eyes(d, c.settings["run"]["seed"], draw))].reset_index(drop=True)
    e = estimands(one, one_eye=True)
    return [
        {
            "check": "R6",
            "case": "one random eye",
            "resample": draw,
            "estimand": k,
            "estimate": e[k],
            "se": e.get(f"{k}_se", np.nan),
        }
        for k in ESTIMANDS
    ]


def grape_imputed(c: Context, d, m: int) -> list[dict]:
    """R1 in GRAPE: unrecorded later exams are shifted, equally or more for thinner RNFL."""
    r, seed = c.settings["r1"], c.settings["run"]["seed"]
    rng = np.random.default_rng([seed, 12, m])
    f = nm.fit(resample(rng, d), covariates=COVARIATES)
    gone = unrecorded(d, r["grape_horizon_years"])
    own = d.drop_duplicates("eye_id").set_index("eye_id")
    for k in COVARIATES:
        gone[k] = gone.eye_id.map(own[k])
    means = tuple(nm.design(x, COVARIATES)[0] @ f.beta for x in (d, gone))
    base = impute(rng, d, gone, f.row(), means)
    rows, start = [], (None, None)
    cases = [("shift", v, np.full(len(gone), v)) for v in r["shifts_db"]]
    cases += [
        ("shift per 10 um thinner", v, -v * gone.rnfl.to_numpy()) for v in r["grape_shift_by_rnfl_db"] if v
    ]
    for kind, value, move in cases:
        whole = pd.concat([d, gone.assign(y=base + move)], ignore_index=True)
        whole = whole.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True)
        e = estimands(whole, start=start)
        start = e["start"]
        gamma_part = e["beta_star"] - e["b3"]
        for k in ESTIMANDS:
            se = e["later_se"] if k == "later" else e["b3_se"]
            rows.append(
                {
                    "check": "R1",
                    "kind": kind,
                    "value": value,
                    "imputation": m,
                    "estimand": k,
                    "estimate": e[k],
                    "variance": se**2,
                    "share_imputed": len(gone) / len(whole),
                    "link_part": gamma_part,
                }
            )
    return rows
