"""Production, quick and development runs write to different places. No R is needed here;
the run tests of each phase repeat the check with a real quick run."""

import json
import shutil
import subprocess

import pytest

from conftest import REPO, fingerprint
from ophthastat import phase2, phase4a, phase6a, phase6b
from ophthastat.access import choose_output
from ophthastat.cli import main
from ophthastat.config import OutputError


@pytest.fixture
def stand_ins(monkeypatch):
    """Replace the work of each phase by one file in every place it writes to."""

    def write(project, *_):
        for folder in (project.results, project.artifacts):
            for phase in ("phase2", "phase4a", "phase6a", "phase6b"):
                (folder / phase).mkdir(parents=True, exist_ok=True)
                (folder / phase / "manifest.json").write_text('{"stages": {}}')
        (project.results / "phase4a" / "estimates.csv").write_text("overwritten")

    for name in ("run_r", "simulation_tables", "prepare", "cohort_table", "crossval_tables", "full_tables"):
        monkeypatch.setattr(phase2, name, write)
    monkeypatch.setattr(phase2.phase2_figures, "draw", write)
    monkeypatch.setattr(phase2, "manifest", write)
    for name in ("run_r", "inputs", "validation_tables", "estimate_tables", "missing_tables"):
        monkeypatch.setattr(phase4a, name, write)
    for name in ("post_hoc_table", "diagnostic_tables"):
        monkeypatch.setattr(phase4a, name, write)
    monkeypatch.setattr(phase4a.phase4a_figures, "draw", write)
    monkeypatch.setattr(phase4a, "require_validation", write)
    for stage in phase6a.STAGES:
        monkeypatch.setattr(phase6a, f"run_{stage}", write)
    for stage in phase6b.STAGES:
        monkeypatch.setattr(phase6b, f"run_{stage}", write)


def production(project):
    """Copy the committed results into the project, and add private files that must survive as well."""
    for phase in ("phase2", "phase4a", "phase6a", "phase6b"):
        shutil.copytree(REPO / "results" / phase, project.results / phase)
        (project.artifacts / phase).mkdir(parents=True)
        (project.artifacts / phase / "predictions.parquet").write_text("full run")
    return lambda: (fingerprint(project.root / "results"), fingerprint(project.root / "artifacts"))


QUICK = {
    "phase2": ["phase2", "--replicates", "3"],
    "phase4a": ["phase4a", "--scale", "0.01"],
    "phase4a, one stage": ["phase4a", "--scale", "0.01", "--stages", "fit"],
    "phase6a": ["phase6a", "--scale", "0.02", "--workers", "1"],
    "phase6b": ["phase6b", "--scale", "0.02", "--workers", "1"],
    "phase6a, more than full size": ["phase6a", "--scale", "2", "--workers", "1"],
    "development": ["phase4a", "--output", "development"],
}


@pytest.mark.parametrize("command", QUICK.values(), ids=QUICK)
def test_a_quick_or_development_run_leaves_the_committed_results_alone(fresh, stand_ins, command):
    state = production(fresh)
    before = state()
    assert len(before[0]) > 80
    assert main(["--root", str(fresh.root), *command]) == 0
    assert state() == before
    home = "development" if "development" in command else "smoke"
    assert (fresh.root / "scratch" / home / "results" / command[0]).is_dir()


@pytest.mark.parametrize("command", [QUICK["phase2"], QUICK["phase4a"], QUICK["phase6a"], QUICK["phase6b"]])
def test_a_quick_run_cannot_be_sent_to_production(fresh, stand_ins, command, capsys):
    state = production(fresh)
    before = state()
    assert main(["--root", str(fresh.root), *command, "--output", "production"]) == 1
    assert "cannot write to the production results" in capsys.readouterr().err
    assert state() == before


def test_the_stand_ins_do_write_to_production_in_a_full_run(fresh, stand_ins):
    """Otherwise the tests above would pass without showing anything."""
    state = production(fresh)
    before = state()
    assert main(["--root", str(fresh.root), "phase4a"]) == 0
    assert state() != before


def test_production_needs_committed_code(fresh):
    def git(*arguments):
        identity = ["-c", "user.name=test", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "-C", str(fresh.root), *identity, *arguments], check=True, capture_output=True)

    git("init")
    git("add", "config")
    git("commit", "-m", "settings")
    assert choose_output(fresh, quick=False).results == fresh.root / "results"
    settings = fresh.root / "config" / "models.yaml"
    settings.write_text(settings.read_text() + "\n# tried out\n")
    with pytest.raises(OutputError, match="not committed"):
        choose_output(fresh, quick=False)
    assert choose_output(fresh, quick=False, output="development").output == "development"
    assert choose_output(fresh, quick=True).output == "smoke"


def test_a_partial_trial_run_keeps_the_record_of_the_full_run(fresh, monkeypatch):
    monkeypatch.setattr(phase6a, "run_figures", lambda *_: None)
    for _ in range(2):
        phase6a.phase6a(fresh, workers=1, stages=["figures"])
    m = json.loads((fresh.results / "phase6a" / "manifest.json").read_text())
    assert m["status"] == "complete" and len(m["later_partial_runs"]) == 1


def test_only_the_settings_module_decides_where_output_goes():
    """A path typed elsewhere would escape the separation."""
    for path in (REPO / "python" / "ophthastat").glob("*.py"):
        if path.name != "config.py":
            text = path.read_text(encoding="utf-8")
            assert 'root / "results"' not in text and 'root / "artifacts"' not in text, path.name


def test_scratch_output_is_never_committed():
    assert "scratch/" in (REPO / ".gitignore").read_text().split()
