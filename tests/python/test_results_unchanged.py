"""Results that the owner has accepted never change, whatever a later phase finds."""

import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
LISTS = {
    "results_after_phase6b.sha256": 264,
    "results_after_phase7.sha256": 319,
    "results_after_phase4b.sha256": 347,
    "results_after_phase9.sha256": 360,
    "phase9_documents.sha256": 30,
    "initial_report.sha256": 7,
}


@pytest.mark.parametrize("name", LISTS)
def test_every_accepted_result_is_unchanged(name):
    changed = []
    lines = (ROOT / "governance" / name).read_text(encoding="utf-8").split("\n")
    entries = [line.split("  ", 1) for line in lines if line]
    assert len(entries) == LISTS[name]
    if not (ROOT / "results").is_dir():
        pytest.skip("no results folder")
    for expected, file in entries:
        path = ROOT / file
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            changed.append(file)
    assert not changed
