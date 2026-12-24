"""Patient-weighted scores, paired differences and their bootstrap intervals."""

import numpy as np
import pandas as pd
from scipy import stats

LABEL = ["task", "model", "use"]


class UnpairedError(ValueError):
    """Models were not scored on the same eyes."""


def crps_normal(y, mean, sd):
    z = (y - mean) / sd
    return sd * (z * (2 * stats.norm.cdf(z) - 1) + 2 * stats.norm.pdf(z) - 1 / np.sqrt(np.pi))


def losses(predictions: pd.DataFrame, targets: pd.DataFrame, levels) -> pd.DataFrame:
    """One row per eye and model. Every model within a task must cover exactly the same eyes."""
    for task, part in predictions.groupby("task"):
        wanted = sorted(targets.eye_id[targets.task == task])
        for label, eyes in part.groupby(["model", "use"]).eye_id:
            if sorted(eyes) != wanted:
                raise UnpairedError(f"{task} {label}: {len(eyes)} forecasts for {len(wanted)} targets")
    d = predictions.merge(targets[["task", "eye_id", "y"]], on=["task", "eye_id"], validate="many_to_one")
    error = d["mean"] - d.y
    d["absolute"], d["squared"], d["bias"] = error.abs(), error**2, error
    d["crps"] = crps_normal(d.y, d["mean"], d.sd)
    for level in levels:
        name, q = f"{level * 100:.0f}", 0.5 + level / 2
        half = stats.norm.ppf(q) * d.sd
        d[f"cover{name}"], d[f"width{name}"] = (error.abs() <= half).astype(float), 2 * half
        d[f"cover{name}_beta"] = (error.abs() <= stats.norm.ppf(q) * d.sd_with_beta).astype(float)
        d.loc[d.sd_with_beta.isna(), f"cover{name}_beta"] = np.nan
        own = stats.t.ppf(q, d.df_own.astype(float)) * d.sd_own
        d[f"cover{name}_own"] = (error.abs() <= own).where(own.notna()).astype(float)
        d[f"width{name}_own"] = 2 * own
    return d


def by_patient(rows: pd.DataFrame, columns) -> pd.DataFrame:
    """Average over a patient's eyes. Patients then count equally."""
    return rows.groupby("patient_id")[list(columns)].mean()


class Bootstrap:
    """Resampled means of patient-level columns, with the same draws for every column."""

    def __init__(self, resamples: int, seed: int):
        self.resamples, self.seed, self._weights = resamples, seed, {}

    def means(self, table: np.ndarray) -> np.ndarray:
        n = len(table)
        if n not in self._weights:
            rng = np.random.default_rng([self.seed, n])
            self._weights = {n: rng.multinomial(n, np.full(n, 1 / n), size=self.resamples) / n}
        return self._weights[n] @ table

    def interval(self, values: np.ndarray, transform=lambda m: m):
        draws = transform(self.means(np.asarray(values, float)[:, None])[:, 0])
        return tuple(np.percentile(draws, [2.5, 97.5]))


def summarise(rows: pd.DataFrame, boot: Bootstrap, levels) -> dict:
    out = {"patients": rows.patient_id.nunique(), "eyes": len(rows)}
    p = by_patient(rows, [c for c in rows.columns if c.startswith(("cover", "width"))
                          or c in ("absolute", "squared", "bias", "crps")])  # fmt: skip
    for name, column, transform in (
        ("mae", "absolute", lambda m: m),
        ("rmse", "squared", np.sqrt),
        ("bias", "bias", lambda m: m),
        ("crps", "crps", lambda m: m),
    ):
        out[name] = transform(p[column].mean())
        out[f"{name}_low"], out[f"{name}_high"] = boot.interval(p[column], transform)
    for level in levels:
        name = f"{level * 100:.0f}"
        out[f"coverage{name}"], out[f"width{name}"] = p[f"cover{name}"].mean(), p[f"width{name}"].mean()
        out[f"coverage{name}_own"] = p[f"cover{name}_own"].mean()
        # Medians: with one degree of freedom the mean width is dominated by a few eyes.
        out[f"width{name}_own_median"] = rows[f"width{name}_own"].median()
        out[f"coverage{name}_with_beta"] = p[f"cover{name}_beta"].mean()
    out["coverage95_low"], out["coverage95_high"] = boot.interval(p.cover95)
    return out


def paired(rows: pd.DataFrame, model, comparator, column="absolute") -> pd.Series:
    """Patient-level loss of the comparator minus the model: positive favours the model."""
    pick = {k: rows[(rows.model == k[0]) & (rows.use == k[1])] for k in (model, comparator)}
    a, b = pick[comparator], pick[model]
    if len(a) == 0 or sorted(a.eye_id) != sorted(b.eye_id):
        raise UnpairedError(f"{model} and {comparator} were not scored on the same eyes")
    return by_patient(a, [column])[column] - by_patient(b, [column])[column]


def difference(d: pd.Series, boot: Bootstrap) -> dict:
    low, high = boot.interval(d)
    return {"patients": len(d), "gain": d.mean(), "gain_low": low, "gain_high": high, "sd": d.std()}


def t_power(gain, sd, n, alpha):
    """Chance that a two-sided paired t-test is significant in the right direction."""
    return stats.nct.sf(stats.t.ppf(1 - alpha / 2, n - 1), n - 1, gain / sd * np.sqrt(n))


def h1_power(d0: pd.Series, d1: pd.Series, rule: dict, resamples: int):
    """SDs, their correlation, and single and joint power (specification, section 7)."""
    pairs = np.column_stack([d0, d1.loc[d0.index]])
    m, rng = len(pairs), np.random.default_rng(rule["seed"])
    draws = np.empty((resamples, 3))
    for i in range(resamples):
        s = pairs[rng.integers(0, m, m)]
        draws[i] = *s.std(axis=0, ddof=1), np.corrcoef(s.T)[0, 1]
    sd, r = pairs.std(axis=0, ddof=1), np.corrcoef(pairs.T)[0, 1]
    low, high = np.percentile(draws, [2.5, 97.5], axis=0)
    names = [
        "SD of loss difference, M0 minus M3 (dB)",
        "SD of loss difference, M1 minus M3 (dB)",
        "Correlation",
    ]
    spread = pd.DataFrame({"quantity": names, "estimate": [*sd, r], "low": low, "high": high})

    n, trials = rule["protected_patients"], rule["trials"]
    cov = np.outer(sd, sd) * np.array([[1, r], [r, 1]])

    def statistics(sample):
        return sample.mean(axis=1) / (sample.std(axis=1, ddof=1) / np.sqrt(n))

    def simulate(gains, method):
        centred, out = pairs - pairs.mean(axis=0), []
        for _ in range(trials // 1000):
            if method == "normal":
                sample = rng.multivariate_normal([0, 0], cov, size=(1000, n))
            else:
                sample = centred[rng.integers(0, m, (1000, n))]
            out.append(statistics(sample + gains))
        return np.concatenate(out)

    rows = []
    planned = np.full(2, rule["true_gain_db"])
    for label, gains in (
        ("true gain 0.10 dB in both", planned),
        ("gains as estimated (optimistic)", pairs.mean(0)),
    ):
        for method in ("normal", "resampled"):
            t = simulate(gains, method)
            for step, alpha in rule["alphas"].items():
                hit = t > stats.t.ppf(1 - alpha / 2, n - 1)
                joint = hit.all(axis=1).mean()
                rows.append(
                    {
                        "assumption": label,
                        "method": method,
                        "threshold": step,
                        "alpha": round(alpha, 4),
                        "power_vs_M0": hit[:, 0].mean(),
                        "power_vs_M1": hit[:, 1].mean(),
                        "joint_power_H1": joint,
                        "joint_mcse": np.sqrt(joint * (1 - joint) / len(hit)),
                        "power_vs_M0_formula": t_power(gains[0], sd[0], n, alpha),
                        "power_vs_M1_formula": t_power(gains[1], sd[1], n, alpha),
                    }
                )
    return spread, pd.DataFrame(rows)


def confirmatory_test(d: pd.Series, flips: int, seed: int) -> dict:
    """The plan's test of paired patient-level gains (section 10), for the one protected run.

    Two-sided t-test; a mean gain of zero or less gives p = 1. A sign-flip permutation test checks it.
    """
    n, gain = len(d), d.mean()
    values = d.to_numpy()
    rng, extreme = np.random.default_rng(seed), 0
    for start in range(0, flips, 1000):
        signs = rng.choice([-1.0, 1.0], size=(min(1000, flips - start), n))
        extreme += int((np.abs(signs @ values / n) >= abs(gain) - 1e-12).sum())
    wrong_way = not gain > 0
    return {
        "patients": n,
        "gain": gain,
        "p": 1.0 if wrong_way else float(stats.ttest_1samp(values, 0).pvalue),
        "p_sign_flip": 1.0 if wrong_way else (extreme + 1) / (flips + 1),
    }
