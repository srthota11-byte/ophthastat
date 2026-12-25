"""Runs started at the same moment. Made-up patients in throwaway repositories, real processes."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from ophthastat import confirmatory, rehearsal
from ophthastat.access import ProtectedAccessError
from ophthastat.config import Project
from ophthastat.protected_gate import SYNTHETIC, read_log, write_event
from test_protected_gate import built, ready, without_r  # noqa: F401

HERE = Path(__file__).parent
CHILD = """
import sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import test_protected_gate as t
from ophthastat import confirm_models, confirmatory, protected_gate as g
from ophthastat.config import Project
confirm_models.run_r = t.stand_in
g.software = lambda project: dict(t.VERSIONS)
project, start = Project.load(sys.argv[2]), Path(sys.argv[3])
{setup}
print("ready", flush=True)
while not start.exists():
    time.sleep(0.0005)
try:
    {action}
    print("done")
except (g.ProtectedAccessError, confirmatory.EvaluationError) as error:
    print("refused:", error)
"""
SLOW_CHECK = """
checks = g.preflight
def preflight(*a, **k):  # everyone has passed the checks before anyone writes to the log
    out = checks(*a, **k)
    time.sleep(0.7)
    return out
g.preflight = preflight
"""


def together(roots, start: Path, action: str, setup: str = "") -> list[str]:
    """Start one process per folder, release them at the same moment, and return what each said."""
    code = CHILD.format(action=action, setup=setup)
    running = [
        subprocess.Popen([sys.executable, "-c", code, str(HERE), str(root), str(start)],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for root in roots
    ]  # fmt: skip
    for p in running:
        assert p.stdout.readline().strip() == "ready", p.stderr.read()
    start.touch()
    out = []
    for p in running:
        said, problem = p.communicate(timeout=120)
        assert p.returncode == 0, problem
        out.append(said.strip())
    return out


def names(project) -> list[str]:
    return [e["event"] for e in read_log(project, SYNTHETIC)]


@pytest.mark.parametrize("setup", ["", SLOW_CHECK], ids=["at_once", "all_checked_before_any_log_entry"])
def test_only_one_of_several_simultaneous_runs_opens_the_tables(ready, tmp_path, setup):  # noqa: F811
    said = together([ready.root] * 5, tmp_path / "go", "confirmatory.evaluate(project, g.SYNTHETIC)", setup)
    assert sorted(s.split(":")[0] for s in said) == ["done"] + ["refused"] * 4, said
    events = names(ready)  # also proves that no line of the log was lost or damaged
    assert events.count("granted") == events.count("outcomes_opened") == events.count("released") == 1


def test_the_gate_itself_admits_one_process(ready, tmp_path):  # noqa: F811
    said = together([ready.root] * 5, tmp_path / "go", "g.open_protected(project, g.SYNTHETIC)", SLOW_CHECK)
    assert sorted(s.split(":")[0] for s in said) == ["done"] + ["refused"] * 4, said
    assert names(ready).count("granted") == 1


def test_a_second_working_copy_of_the_repository_is_refused(ready, tmp_path):  # noqa: F811
    """A Git worktree has its own log. It must still see that another copy opened the tables."""
    other = tmp_path / "other"
    rehearsal.git(ready.root, "worktree", "add", "--detach", str(other), "rehearsal-v1")
    for name in ("data", "artifacts"):
        rehearsal.shutil.copytree(ready.root / name, other / name)
    said = together([ready.root, other], tmp_path / "go", "confirmatory.evaluate(project, g.SYNTHETIC)")
    assert sorted(s.split(":")[0] for s in said) == ["done", "refused"], said
    for root in (ready.root, other):  # and later too, when no other process is running
        with pytest.raises(ProtectedAccessError):
            confirmatory.evaluate(Project.load(root), SYNTHETIC)


def test_a_deleted_log_does_not_allow_another_run(ready):  # noqa: F811
    confirmatory.evaluate(ready, SYNTHETIC)
    for path in (
        confirmatory.released(ready),
        ready.artifacts / "confirm" / "runs",
        ready.root / "governance",
    ):
        rehearsal.remove(path)
    with pytest.raises(ProtectedAccessError, match="this log does not mention"):
        confirmatory.evaluate(ready, SYNTHETIC)


def test_an_interrupted_release_is_completed_once(ready, tmp_path):  # noqa: F811
    from ophthastat.rehearsal_scenarios import killed

    setup = (
        "import test_protected_gate as t\nfrom ophthastat import confirm_models, protected_gate\n"
        "confirm_models.run_r = t.stand_in\nprotected_gate.software = lambda project: dict(t.VERSIONS)\n"
    )
    code = f"import sys\nsys.path.insert(0, {str(HERE)!r})\n{setup}"
    killed(ready, "c.publish", code)
    said = together([ready.root] * 4, tmp_path / "go", "confirmatory.finish_release(project, g.SYNTHETIC)")
    assert sorted(s.split(":")[0] for s in said) == ["done"] + ["refused"] * 3, said
    assert names(ready).count("released") == 1


def test_a_killed_run_leaves_no_lock_behind(ready):  # noqa: F811
    from ophthastat.single_run import only_run

    code = (
        "import os, sys\nfrom ophthastat.config import Project\nfrom ophthastat.single_run import only_run\n"
        "with only_run(Project.load(sys.argv[1]), 'synthetic'):\n    os._exit(9)\n"
    )
    assert subprocess.run([sys.executable, "-c", code, str(ready.root)]).returncode == 9
    with only_run(ready, "synthetic"):
        pass


def test_simultaneous_log_entries_are_all_kept(ready, tmp_path):  # noqa: F811
    action = "[g.write_event(project, g.SYNTHETIC, run=None, event='refused') for _ in range(15)]"
    assert together([ready.root] * 5, tmp_path / "go", action) == ["done"] * 5
    write_event(ready, SYNTHETIC, run=None, event="refused")
    assert len(read_log(ready, SYNTHETIC)) == 76


def test_a_run_in_progress_refuses_another_and_records_the_attempt(ready, tmp_path):  # noqa: F811
    setup = (
        "slow = confirmatory.predict\ndef predict(*a, **k):\n    time.sleep(3)\n    return slow(*a, **k)\n"
        "confirmatory.predict = predict\n"
    )
    code = CHILD.format(action="confirmatory.evaluate(project, g.SYNTHETIC)", setup=setup)
    (tmp_path / "go").touch()
    first = subprocess.Popen([sys.executable, "-c", code, str(HERE), str(ready.root), str(tmp_path / "go")],
                             stdout=subprocess.PIPE, text=True)  # fmt: skip
    while "inputs_opened" not in names(ready):
        time.sleep(0.02)
    with pytest.raises(ProtectedAccessError, match="another protected run"):
        confirmatory.evaluate(ready, SYNTHETIC)
    assert first.communicate(timeout=60)[0].strip().endswith("done")
    events = names(ready)
    assert "refused" in events and events[-1] == "released"


# scripts/protected_run.sh, which copies the log off a temporary machine

STAND_IN = """
import os, sys
sys.path.insert(0, {here!r})
import test_protected_gate as t
from ophthastat import cli, confirm_models, confirmatory, protected_gate as g
confirm_models.run_r = t.stand_in
g.software = lambda project: dict(t.VERSIONS)
if os.environ.get("DIE"):
    confirmatory.score = lambda *a: os._exit(9)
sys.exit(cli.main(["--root", {root!r}, *sys.argv[1:]]))
"""


@pytest.mark.skipif(sys.platform == "win32", reason="the protected run takes place on Linux")
@pytest.mark.parametrize("die", ["", "1"], ids=["completes", "killed_after_outcomes"])
def test_the_start_script_keeps_the_log_elsewhere_and_starts_once(ready, tmp_path, die):  # noqa: F811
    program, place = tmp_path / "program.py", tmp_path / "lasting"
    program.write_text(STAND_IN.format(here=str(HERE), root=str(ready.root)), encoding="utf-8")
    script = HERE.parents[1] / "scripts" / "protected_run.sh"
    environment = dict(os.environ, OPHTHASTAT=f"{sys.executable} {program}", DIE=die)
    call = ["bash", str(script), str(place), "--synthetic"]
    done = subprocess.run(call, cwd=ready.root, env=environment, capture_output=True, text=True)
    assert done.returncode == (9 if die else 0), done.stderr
    kept = (place / "access_log.jsonl").read_bytes()
    assert kept == (ready.root / SYNTHETIC.log).read_bytes() and b"outcomes_opened" in kept
    assert (place / "confirmatory").exists() is not bool(die)
    assert not list(place.rglob("*.parquet"))  # no patient-level file leaves the machine
    again = subprocess.run(call, cwd=ready.root, env=environment, capture_output=True, text=True)
    assert again.returncode == 1 and "Not started" in again.stderr
