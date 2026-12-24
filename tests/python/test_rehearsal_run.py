"""The real models in the evaluation: a rehearsal on made-up patients, checked by a second program."""

import json
from pathlib import Path

import pytest

from ophthastat import confirmatory, rehearsal
from ophthastat.config import Project
from ophthastat.protected_gate import SYNTHETIC, read_log
from ophthastat.rehearsal_scenarios import conclusions
from test_phase3_run import stan_is_here

REPO = Path(__file__).parents[2]
pytestmark = [
    pytest.mark.needs_r,
    pytest.mark.needs_stan,
    pytest.mark.skipif(not stan_is_here(), reason="R with cmdstanr and CmdStan is not installed here"),
]


def test_planted_effects_are_found_and_equal_the_reference(tmp_path):
    source = Project.load(REPO)
    base = rehearsal.build(source, tmp_path / "base")
    predictions = rehearsal.pilot(base, tmp_path / "pilot")
    choice = rehearsal.options(predictions)
    rule, sealed = rehearsal.settings_of(source), []
    for name in ("all_three", "wrong_direction"):
        project = rehearsal.copy(base, tmp_path / name)
        rehearsal.plant_targets(project, choice, seed=1, **rule["planted"][name]["target"])
        rehearsal.plant_slopes(project, predictions, seed=2, **rule["planted"][name]["slope"])
        folder = confirmatory.evaluate(project, SYNTHETIC)
        result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
        assert conclusions(result) == rule["planted"][name]["expected"]
        assert rehearsal.agrees(rehearsal.reference(project, result["run"]), rule["agreement"])
        sealed.append(read_log(project, SYNTHETIC)[2]["files"])
    assert sealed[0] == sealed[1]  # opposite outcomes, identical predictions
