"""The confirmatory result as a checked record, a table and a report. Also the empty template."""

import json

import pandas as pd

from .config import Project

INTERVAL_NOTE = (
    "95% intervals resample test patients 10,000 times with the development models held fixed. "
    "They do not include uncertainty about the models. The decision follows the test, not the interval."
)
CLAIMS = {
    "H1": "M3 forecasts the next exam with a lower mean absolute error than both M0 and M1",
    "H2": "M4 (skewed slopes) forecasts with a lower CRPS than M3",
    "H3": "Baseline age, MTD and PSD predict the later slope better than the development mean slope",
}
COHORT = {"H1": "forecasting", "H2": "forecasting", "H3": "risk"}
UNIT = {"H1": "dB", "H2": "dB", "H3": "(dB/year)²"}
THRESHOLD = {"H1": "0.10 dB", "H2": "0.05 dB", "H3": "R² of 0.05"}
COMPARATORS = {"H1": ("M0", "M1"), "H2": ("M3",), "H3": ("development mean slope",)}
BLANK = "to be filled by the run"
MEANING = {
    "not_shown": "The evaluation does not show the claimed improvement. This is not evidence that the models "
    "perform equally or that there is no predictive information: power was limited (see the power statement).",
    "too_small": "An improvement was detected, but its estimate is below the size the plan calls useful.",
    "uncertain_size": "An improvement was detected and its estimate reaches the useful size, but the interval "
    "includes smaller values. Its practical size stays uncertain.",
    "relevant": "An improvement was detected and the whole interval lies above the useful size set in the plan. "
    "That threshold is pragmatic and not clinically validated.",
}
WORDING = {
    "not_shown": "Not shown",
    "too_small": "Detectable, too small to matter in practice",
    "uncertain_size": "Supported; practical size uncertain",
    "relevant": "Supported and practically relevant",
}
UNAVAILABLE = (
    "The model could not be evaluated under the rule fixed in the plan. The hypothesis stays in the family with "
    "p = 1. This says nothing about the size of any effect."
)
WEAKENED = (
    "The sign-flip check leads to a different decision than the t-test. Both p-values are shown, and under the "
    "plan any claim about this hypothesis is weakened."
)


class SchemaMismatchError(ValueError):
    """The result does not have the fixed structure."""


KINDS = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "integer": int,
    "number": (int, float),
}


def _check(value, rule: dict, where: str) -> None:
    """The part of JSON Schema that the result schema uses."""
    kind = rule.get("type")
    if kind and (not isinstance(value, KINDS[kind]) or (isinstance(value, bool) and kind != "boolean")):
        raise SchemaMismatchError(f"{where} is not of type {kind}")
    if "enum" in rule and value not in rule["enum"]:
        raise SchemaMismatchError(f"{where} is not an allowed value")
    if kind in ("integer", "number"):
        low, high = rule.get("minimum", float("-inf")), rule.get("maximum", float("inf"))
        if not low <= value <= high:
            raise SchemaMismatchError(f"{where} is outside its limits")
    if kind == "object":
        known = rule.get("properties", {})
        if missing := set(rule.get("required", ())) - set(value):
            raise SchemaMismatchError(f"{where} lacks {sorted(missing)}")
        if not rule.get("additionalProperties", True) and (extra := set(value) - set(known)):
            raise SchemaMismatchError(f"{where} has unknown fields {sorted(extra)}")
        for name in set(value) & set(known):
            _check(value[name], known[name], f"{where}.{name}")
    if kind == "array":
        if not rule.get("minItems", 0) <= len(value) <= rule.get("maxItems", float("inf")):
            raise SchemaMismatchError(f"{where} has the wrong length")
        for i, item in enumerate(value):
            _check(item, rule.get("items", {}), f"{where}[{i}]")


def validate(body: dict, project: Project) -> None:
    path = project.root / "config" / "confirmatory_result_schema.json"
    _check(body, json.loads(path.read_text(encoding="utf-8")), "result")
    if [h["hypothesis"] for h in body["hypotheses"]] != list(CLAIMS):
        raise SchemaMismatchError("the result must report H1, H2 and H3, in this order")


def number(x: float, digits: int = 3) -> str:
    return f"{x:.{digits}f}".replace("-", "−")


def p_text(p: float) -> str:
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def table(body: dict | None) -> pd.DataFrame:
    """One row per comparison, or one row for a hypothesis without any. Blank if there is no result yet."""
    rows = []
    if body is None:
        for h, comparators in COMPARATORS.items():
            for c in comparators:
                rows.append({"Hypothesis": h, "Evaluated cohort": BLANK, "Comparator": c,
                             "Loss improvement": BLANK, "95% interval": BLANK, "Raw p": BLANK, "Holm p": BLANK,
                             "Sign-flip check": BLANK, "Useful size": THRESHOLD[h], "Statistical conclusion": BLANK,
                             "Practical interpretation": BLANK, "Model status": BLANK})  # fmt: skip
        return pd.DataFrame(rows)
    for h in body["hypotheses"]:
        name = h["hypothesis"]
        patients, eyes = body["cohorts"][COHORT[name]]
        shared = {
            "Useful size": THRESHOLD[name],
            "Statistical conclusion": "Significant" if h["significant"] else "Not significant",
            "Practical interpretation": h["conclusion_text"],
            "Model status": h["status"],
        }
        for c in h["comparisons"] or [None]:
            row = {
                "Hypothesis": name,
                "Evaluated cohort": f"{patients} patients, {eyes} eyes",
                "Comparator": c["comparator"] if c else ", ".join(COMPARATORS[name]),
                "Loss improvement": "not available",
                "95% interval": "not available",
                "Raw p": p_text(h["p"]),
                "Holm p": p_text(h["p_holm"]),
                "Sign-flip check": "not available",
            }
            if c:
                row["Loss improvement"] = f"{number(c['gain'], 4)} {UNIT[name]}"
                row["95% interval"] = f"{number(c['gain_low'], 4)} to {number(c['gain_high'], 4)}"
                if "r2" in c:
                    row["Loss improvement"] += f"; R² {number(c['r2'])}"
                    row["95% interval"] += f"; R² {number(c['r2_low'])} to {number(c['r2_high'])}"
                row["Raw p"] = p_text(c["p"])
                agrees = "agrees" if h["sign_flip_agrees"] else "disagrees"
                row["Sign-flip check"] = f"p {p_text(c['p_sign_flip'])}; {agrees}"
            rows.append(row | shared)
    return pd.DataFrame(rows)


def markdown(frame: pd.DataFrame) -> str:
    lines = ["| " + " | ".join(frame.columns) + " |", "|" + "---|" * len(frame.columns)]
    return "\n".join(
        [*lines, *("| " + " | ".join(map(str, r)) + " |" for r in frame.itertuples(index=False))]
    )


LIMITS = """- H1 adds the larger of its two p-values to the family. Holm's method covers H1, H2 and H3 at 0.05. Holm p-values belong to a hypothesis, not to one comparison.
- UWHVF records no diagnosis or treatment. Changes are "under unrecorded care", and no patient is described as having confirmed glaucoma.
- The later slope of H3 is a noisy least-squares estimate, not a true rate.
- The useful sizes are pragmatic and not clinically validated. The result does not show clinical benefit."""


def render(body: dict | None) -> str:
    """The report of a finished run, or the empty template."""
    if body is None:
        head = (
            "# Confirmatory result of H1, H2 and H3 (empty template)\n\n"
            "**This is a template. The protected evaluation has not been run and is not authorised.** "
            "The program fills the table and picks the matching text below. No text is written after the "
            "result is known."
        )
    elif body["namespace"] != "real":
        head = (
            "# REHEARSAL on made-up data\n\n**Every number here comes from invented patients. "
            "It says nothing about H1, H2 or H3.**"
        )
    else:
        head = f"# Confirmatory result of H1, H2 and H3\n\nRun {body['run']} at commit `{body['commit']}`."
    parts = [head, "## Result", markdown(table(body)), INTERVAL_NOTE, "## Interpretation"]
    if body is None:
        parts.append("One of these texts is used for each hypothesis:")
        parts.append("\n".join(f"- **{WORDING[k]}.** {v}" for k, v in MEANING.items()))
        parts.append(f"- **Sign-flip check disagrees.** {WEAKENED}\n- **Not evaluable.** {UNAVAILABLE}")
    else:
        for h in body["hypotheses"]:
            text = MEANING[h["conclusion"]] if h["comparisons"] else UNAVAILABLE
            if not h["sign_flip_agrees"]:
                text += " " + WEAKENED
            parts.append(f"**{h['hypothesis']}: {CLAIMS[h['hypothesis']]}.** {h['conclusion_text']}. {text}")
    parts += ["## Limits", LIMITS]
    return "\n\n".join(parts) + "\n"
