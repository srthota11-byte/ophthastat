"""The shape of the patient-level gains behind each protected comparison. Descriptive only.

docs/GAIN_DIAGNOSTICS_SPECIFICATION.md. The decisions are made before this runs, and nothing here
can change them. Input: one gain per patient. Output: aggregates, and texts fixed in advance.
"""

import json
import math

import numpy as np
from scipy import optimize, stats

from .config import Project

REFERENCE = "config/gain_shape_reference.json"
ALPHA = 0.05
MEASURES = ("skewness", "bulk_asymmetry")
HARMLESS = 0.025  # false improvements of a two-sided 5% test when gains are symmetric

LABELS = {
    "development": "Like development",
    "mirrored": "Like the unfavourable shape",
    "mixed": "Mixed",
    "undetermined": "Undetermined",
    "neither": "Unlike either",
}
BOTH = "The shape fits both references. The stress-test warning is neither confirmed nor ruled out."
TEXTS = {
    "development": "The shape resembles development gains. With that shape the test falsely found an improvement in "
    "{development} of made-up studies; 2.5% is expected for symmetric gains.",
    "mirrored": "The shape resembles development gains with their skew reversed. With that shape the test falsely found "
    "an improvement in {mirrored} of made-up studies; 2.5% is expected for symmetric gains.",
    "mixed": BOTH,
    "undetermined": BOTH,
    "neither": "The simulations did not cover this shape. How well the test holds its error rate here is unknown.",
}
QUOTE = "Any significant result for this comparison must be quoted together with this rate."
FEW = "The average gain depends on very few patients."
FRAGILE = "One more patient with a loss of a size seen in development would raise the unadjusted p-value above 0.05."
ALWAYS = (
    "A sample that looks harmless does not clear the warning. False positives arise when rare large losses exist but "
    "none is in the sample.",
    "The sign-flip check assumes that gains are symmetric around zero if there is no effect. With skewed gains it can "
    "err in the same way as the t-test, so agreement between them is weak reassurance.",
)


def name_of(hypothesis: str, comparator: str) -> str:
    return f"{hypothesis} against {comparator}"


# ---- Measures ----------------------------------------------------------------------------------


def asymmetry(d: np.ndarray, tail: float) -> np.ndarray:
    """(upper + lower - 2 x median) / (upper - lower) of the last axis. Between -1 and 1."""
    low, middle, high = np.quantile(d, [tail, 0.5, 1 - tail], axis=-1)
    return (high + low - 2 * middle) / (high - low)


def measures(d: np.ndarray) -> dict[str, np.ndarray]:
    """The two measures that are compared with the reference ranges, for one or many sets of gains."""
    return {"skewness": stats.skew(d, axis=-1), "bulk_asymmetry": asymmetry(d, 0.10)}


def extremes(n: int) -> int:
    return max(3, math.ceil(0.01 * n))


def patients_to_zero(d: np.ndarray) -> int | None:
    """Fewest patients, largest gains first, without whom the total is zero or less."""
    if d.mean() <= 0:
        return None
    rest = d.sum() - np.cumsum(np.sort(d)[::-1])
    return int(np.argmax(rest <= 0)) + 1


def break_even_loss(d: np.ndarray) -> float | None:
    """Loss of one more patient at which the two-sided p-value would be exactly 0.05."""
    n, total, squares = len(d), d.sum(), (d**2).sum()

    def above(loss):
        mean = (total - loss) / (n + 1)
        variance = (squares + loss**2 - (n + 1) * mean**2) / n
        return mean / math.sqrt(variance / (n + 1)) - stats.t.ppf(1 - ALPHA / 2, n)

    if d.mean() <= 0 or stats.ttest_1samp(d, 0).pvalue >= ALPHA:
        return None
    return 0.0 if above(0.0) <= 0 else float(optimize.brentq(above, 0.0, total, xtol=1e-12, rtol=1e-12))


def place(value: float, ranges: dict) -> str:
    """Where one measure lies: in the development range, the mirrored range, both or neither."""
    inside = [k for k in ("development", "mirrored") if ranges[k][0] <= value <= ranges[k][1]]
    return {0: "neither", 1: inside[0] if inside else "", 2: "both"}[len(inside)]


def label(places) -> str:
    places = set(places)
    if "neither" in places:
        return "neither"
    if places >= {"development", "mirrored"}:
        return "mixed"
    return next((k for k in ("development", "mirrored") if k in places), "undetermined")


# ---- One comparison ----------------------------------------------------------------------------


def percent(x: float) -> str:
    return f"{100 * x:.1f}%"


def describe(d, comparison: dict, reference: dict) -> dict:
    """All quantities of section 3 and the label and texts of sections 4 and 5."""
    d = np.asarray(d, float)
    n, k = len(d), extremes(len(d))
    order, deviation = np.sort(d), np.sort((d - d.mean()) ** 2)[::-1]
    found = {m: float(v) for m, v in measures(d).items()}
    kind = label(place(found[m], reference["ranges"][m]) for m in MEASURES)
    to_zero, loss = patients_to_zero(d), break_even_loss(d)
    rates = reference["false_improvement"]
    texts = [TEXTS[kind].format(**{s: percent(v) for s, v in rates.items()})]
    if kind == "mirrored" and rates["mirrored"] > HARMLESS:
        texts.append(QUOTE)
    if to_zero is not None and to_zero <= k:
        texts.append(FEW)
    if loss is not None and loss <= reference["absolute_gain_p99"]:
        texts.append(FRAGILE)
    out = {
        "patients": n,
        **found,
        "excess_kurtosis": float(stats.kurtosis(d)),
        "tail_asymmetry": float(asymmetry(d, 0.05)),
        "median_gain": float(np.median(d)),
        "share_with_gain": float((d > 0).mean()),
        "extreme_patients": k,
        "extreme_share_of_variation": float(deviation[:k].sum() / deviation.sum()),
        "mean_without_largest_gains": float(order[:-k].mean()),
        "mean_without_smallest_gains": float(order[k:].mean()),
        "patients_to_zero": to_zero,
        "p_minus_sign_flip": comparison["p"] - comparison["p_sign_flip"],
        "break_even_loss": loss,
        "development_absolute_gain_p99": reference["absolute_gain_p99"],
        "resemblance": kind,
        "texts": texts,
    }
    if not all(math.isfinite(v) for v in out.values() if isinstance(v, float)):
        raise ValueError("a diagnostic is not finite")
    return {key: value for key, value in out.items() if value is not None}


def all_comparisons(project: Project, hypotheses: list[dict], gains: dict) -> list[dict]:
    """One record per comparison. A diagnostic that fails is reported and changes nothing else."""
    out = []
    for h in hypotheses:
        for c in h["comparisons"]:
            record = {"hypothesis": h["hypothesis"], "comparator": c["comparator"]}
            name = name_of(h["hypothesis"], c["comparator"])
            try:
                reference = json.loads((project.root / REFERENCE).read_text(encoding="utf-8"))
                done = describe(gains[name], c, reference["comparisons"][name])
                out.append(record | {"available": True} | done)
            except Exception as error:  # described in the report; never a reason to stop or repeat a run
                out.append(record | {"available": False, "reason": type(error).__name__})
    return out
