"""Phase 6B: false claims when only one of two simulated endpoints responds. All effects are hypothetical."""

import copy
import itertools

import numpy as np
import pandas as pd

from . import enrichment_theory as theory
from . import trial_analysis as analysis
from . import trial_data as base

# Each procedure says which endpoints it claims. "trial" is true if the trial itself counts as a success.
PROCEDURES = {
    "hochberg": "Either endpoint, Hochberg",
    "holm": "Either endpoint, Holm",
    "co_primary": "Both endpoints required",
    "joint": "Joint test, no endpoint named",
    "joint_closed": "Joint test first, then each endpoint at 5%",
    "unadjusted": "Each endpoint at 5%, no correction (wrong on purpose)",
    "joint_names_both": "Joint test read as proof for both (wrong on purpose)",
}
WRONG = ("unadjusted", "joint_names_both")


def cases(settings) -> list[tuple]:
    m = settings["multiplicity"]
    out = [(t, c, "base", n) for t, c, n in itertools.product(m["truths"], m["correlations"], m["per_arm"])]
    out += [
        (t, m["missing_at"], x, n)
        for t, x, n in itertools.product(m["truths"], m["missing"], m["per_arm"])
        if x != "base"
    ]
    return out


def case_name(case) -> str:
    return "/".join(["endpoints", *case[:3]])


def resolve(settings, case) -> dict:
    truth, correlation, missing, _ = case
    m, trials = settings["multiplicity"], settings["trials"]
    changes = m["missing"][missing]
    spec = base._merge(trials["families"]["literature"], {"missing": changes.get("missing", {})})
    spec = base.complete(spec, trials, case_name(case))
    spec["effect"]["size"] = m["truths"][truth]["md"]
    spec["rnfl"] = copy.deepcopy(trials["rnfl"]) | m["correlations"][correlation] | {
        "effect": m["truths"][truth]["rnfl"]}  # fmt: skip
    spec["rnfl_extra_dropout"] = changes.get("rnfl_extra_dropout", 0)
    return spec


def claims(md, rnfl, joint, alpha=0.05) -> dict:
    """(claims MD, claims RNFL, trial succeeds) for every procedure."""
    a, b = np.nan_to_num(md, nan=1) <= alpha, np.nan_to_num(rnfl, nan=1) <= alpha
    any_joint = np.nan_to_num(joint, nan=1) <= alpha
    none = np.zeros_like(a)
    hochberg, holm = analysis.hochberg(md, rnfl, alpha), theory.holm(md, rnfl, alpha)
    closed = any_joint & a, any_joint & b
    return {
        "hochberg": (*hochberg, hochberg[0] | hochberg[1]),
        "holm": (*holm, holm[0] | holm[1]),
        "co_primary": (none, none, a & b),
        "joint": (none, none, any_joint),
        "joint_closed": (*closed, any_joint),
        "unadjusted": (a, b, a | b),
        "joint_names_both": (any_joint, any_joint, any_joint),
    }


def false_claims(name, claim, truth) -> np.ndarray:
    """At least one statement that is untrue in the simulated world."""
    md, rnfl, trial = claim
    if name == "co_primary":  # it states that both respond
        return trial & (truth["md"] == 0 or truth["rnfl"] == 0)
    if name == "joint":  # it states only that something responds
        return trial & (truth["md"] == 0 and truth["rnfl"] == 0)
    return (md & (truth["md"] == 0)) | (rnfl & (truth["rnfl"] == 0))


def block(settings, purpose, case, first, count) -> list[dict]:
    truth_name, correlation, missing, per_arm = case
    spec, seed, name = resolve(settings, case), settings["run"]["seed"], case_name(case)
    replicates = range(first, first + count)
    trial = base.simulate(spec, per_arm, [base.stream(seed, purpose, name, per_arm, r) for r in replicates])
    seen_rnfl = trial.seen
    if spec["rnfl_extra_dropout"]:
        u = np.stack(
            [
                base.stream(seed, purpose, name + "/rnfl", per_arm, r).random((2 * per_arm, 2))
                for r in replicates
            ]
        )
        leaves = np.where(u[..., 0] < spec["rnfl_extra_dropout"], u[..., 1] * trial.t.max(), np.inf)
        seen_rnfl = trial.seen & (trial.t <= leaves[..., None])
        seen_rnfl[..., trial.t == 0] = True
    slopes, usable = zip(
        *(
            analysis.patient_slopes(analysis.sums(trial.t, y, seen))
            for y, seen in ((trial.y[:, :, 0], trial.seen), (trial.rnfl, seen_rnfl))
        ),
        strict=True,
    )
    md, rnfl = (analysis.welch(s, u) for s, u in zip(slopes, usable, strict=True))
    joint = analysis.joint_test(*slopes, usable[0] & usable[1])
    truth = settings["multiplicity"]["truths"][truth_name]
    rows = []
    for procedure, claim in claims(md.p, rnfl.p, joint).items():
        rows.append({
            "truth": truth_name, "correlation": correlation, "missing": missing, "per_arm": per_arm,
            "procedure": procedure, "replicates": count, "failed": int((md.failed | rnfl.failed).sum()),
            "false": int(false_claims(procedure, claim, truth).sum()), "claims_md": int(claim[0].sum()),
            "claims_rnfl": int(claim[1].sum()), "succeeds": int(claim[2].sum()),
        })  # fmt: skip
    return rows


KEYS = ["truth", "correlation", "missing", "per_arm", "procedure"]


def add_up(rows) -> pd.DataFrame:
    return pd.DataFrame(rows).groupby(KEYS, sort=False).sum().reset_index()


def exact_table(settings) -> pd.DataFrame:
    """Large-sample family-wise error over correlations and effect sizes. Endpoint 2 has no effect."""
    m, rows = settings["multiplicity"], []
    for r, shift in itertools.product(m["exact_correlations"], m["exact_shifts"]):
        e = theory.exact_claims(shift, 0.0, r)
        kind = "_any" if shift == 0 else "_2"  # with no effect at all, any claim is false
        rows.append({"correlation_of_tests": r, "standardised_effect_of_the_other_endpoint": shift}
                    | {f"{p}_fwer": e[p + kind] for p in ("hochberg", "holm", "unadjusted")}
                    | {"both_significant": e["both"]})  # fmt: skip
    return pd.DataFrame(rows)
