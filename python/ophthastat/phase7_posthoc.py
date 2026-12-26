"""Post hoc looks at three surprising rows of Phase 7. Written after the results were seen.

They explain rows of R3 and R5. They change no label and test no hypothesis.
"""

import numpy as np

from . import noise_model as nm
from .sensitivity_checks import Context, cox, slope_row
from .sensitivity_data import fit_h3
from .visit_timing import timing_rows

Z = 1.959963984540054


def visit_timing(c: Context) -> list[dict]:
    """The planned visit model written with the exam before the last, so that a fall lowers the last value.

    With last value and change in one model, "change" compares eyes with the same last value. With the
    previous value and change, it compares eyes that started from the same place.
    """
    d = timing_rows(c.inputs.clean(), 5.0).dropna(subset=["log_wait", "last_change"])
    d = d.assign(previous_mtd=d.last_mtd - d.last_change)
    rows = []
    for held in ("last_mtd", "previous_mtd"):
        z = d[[held, "last_change"]].to_numpy(float)
        beta, inverse, residual = cox(z - z.mean(0), np.exp(d.log_wait.to_numpy()))
        who = d.patient_id.astype("category").cat.codes.to_numpy()
        scores = np.zeros((who.max() + 1, 2))
        np.add.at(scores, who, residual)
        n = len(scores)
        se = np.sqrt((inverse @ (scores.T @ scores) @ inverse * n / (n - 1))[1, 1])
        rows.append(
            {
                "question": "visit timing",
                "analysis": f"5 dB fall, same {held.replace('_mtd', '')} MTD",
                "measure": "Hazard ratio of the next exam",
                "estimate": np.exp(-beta[1]),
                "low": np.exp(-beta[1] - Z * se),
                "high": np.exp(-beta[1] + Z * se),
                "patients": n,
            }
        )
    return rows


def first_exams(c: Context) -> list[dict]:
    """Is the change after dropping exams due to the exams, or to who still qualifies without them?"""
    i, rows = c.inputs, []
    for n in (1, 2):
        v = i.variant(f"drop {n}", {"drop_first": n})
        same = i.main.rate[i.main.rate.eye_id.isin(set(v.rate.eye_id))]
        both = v.rate[v.rate.eye_id.isin(set(same.eye_id))]
        for name, d in (("all their exams", same), (f"without the first {n}", both)):
            rows.append(
                slope_row(
                    nm.fit(d),
                    question=f"slope, first {n} dropped",
                    analysis=f"same eyes, {name}",
                    patients=d.patient_id.nunique(),
                    eyes=d.eye_id.nunique(),
                )
            )
        shared = set(v.risk.patient_id) & set(i.main.risk.patient_id)
        for name, d in (("planned baseline", i.main.risk), (f"baseline after {n} dropped", v.risk)):
            d = d[d.patient_id.isin(shared)].reset_index(drop=True)
            p, about = i.h3_predictions(d), {"question": f"H3, first {n} dropped"}
            rows.append(about | {"analysis": f"same patients, {name}", "measure": "R2 of H3"} | i.r2(p))
            gain = ((p.base - p.y) ** 2 - (p["mean"] - p.y) ** 2).groupby(p.patient_id).mean()
            top = gain.nlargest(max(1, round(0.05 * len(gain)))).index
            kept = p[~p.patient_id.isin(top)].reset_index(drop=True)
            rows.append(
                about
                | {
                    "analysis": f"same patients, {name}, without the 5% who gain most",
                    "measure": "R2 of H3",
                }
                | i.r2(kept)
            )
            f = fit_h3(d)
            for k, term in enumerate(("age, 10 years", "MTD, 5 dB", "PSD, 3 dB"), 1):
                rows.append(
                    about
                    | {
                        "analysis": f"same patients, {name}",
                        "measure": f"Coefficient, {term}",
                        "estimate": f["beta"][k],
                        "low": f["beta"][k] - Z * f["robust"][k],
                        "high": f["beta"][k] + Z * f["robust"][k],
                        "patients": d.patient_id.nunique(),
                        "eyes": len(d),
                    }
                )
    return rows
