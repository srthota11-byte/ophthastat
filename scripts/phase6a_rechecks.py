"""Repeat three Phase 6A results with 40,000 new trials each. Run after the full simulation.

These were chosen AFTER seeing the results, so they explain and do not replace them:

* ``uwhvf_slow``: the only design with random dropout and a constant effect whose bias was more than
  3 Monte Carlo standard errors (MCSE) from zero.
* ``visits_clustered_5_24``: the only sample size whose power check was more than 3 MCSE from 80%.
* ``base``: the most quoted size; its check was low but within 3 MCSE.

    uv run python scripts/phase6a_rechecks.py
"""

import numpy as np
import pandas as pd

from ophthastat import trial_data
from ophthastat.config import Project
from ophthastat.phase6a import Runner, results

REPLICATES = 40_000

if __name__ == "__main__":
    project = Project.load(".")
    settings = trial_data.load_settings(project.root)
    sizes = pd.read_csv(results(project) / "sample_size.csv")
    sizes = sizes[(sizes.method == "mixed") & (sizes.target_power == 0.8)].set_index("scenario").per_arm
    first = {
        "uwhvf_slow": pd.read_csv(results(project) / "estimation.csv"),
        "visits_clustered_5_24": pd.read_csv(results(project) / "sample_size_checks.csv"),
        "base": pd.read_csv(results(project) / "sample_size_checks.csv"),
    }
    per_arm = {"uwhvf_slow": settings["run"]["per_arm"]}
    per_arm |= {s: int(sizes[s]) for s in ("visits_clustered_5_24", "base")}
    runner = Runner(settings, 4)
    try:
        d, _ = runner.trials([("recheck", s, False, n, REPLICATES, False) for s, n in per_arm.items()])
        truth = {s: runner.truths(s, False)["main"] for s in per_arm}
    finally:
        runner.close()
    d = d[d.method == "mixed"]
    rows = []
    for r in d.itertuples():
        before = first[r.scenario]
        before = before[(before.scenario == r.scenario) & (before.method == "mixed")].iloc[0]
        good = r.replicates - r.failed
        row = {"scenario": r.scenario, "method": r.method, "per_arm": r.per_arm}
        if r.scenario == "uwhvf_slow":
            mean = r.estimate_sum / good
            spread = np.sqrt((r.estimate_squares - good * mean**2) / (good - 1))
            row |= {"question": "bias, dB/year", "expected": 0.0, "first_result": before.bias,
                    "first_mcse": before.bias_mcse, "recheck": mean - truth[r.scenario],
                    "recheck_mcse": spread / np.sqrt(good)}  # fmt: skip
        else:
            power = r.rejected / r.replicates
            row |= {"question": "power", "expected": 0.8, "first_result": before.power,
                    "first_mcse": np.sqrt(0.16 / before.replicates), "recheck": power,
                    "recheck_mcse": np.sqrt(0.16 / r.replicates)}  # fmt: skip
        rows.append(
            row | {"recheck_replicates": r.replicates, "failed": r.failed, "label": settings["label"]}
        )
    table = pd.DataFrame(rows)
    table.to_csv(results(project) / "rechecks.csv", index=False, float_format="%.6g")
    print(table.to_string())
