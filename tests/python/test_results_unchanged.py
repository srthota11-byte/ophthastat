"""Results that the owner has accepted never change, whatever a later phase finds."""

import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
LIST = ROOT / "governance" / "results_after_phase6b.sha256"


def test_every_accepted_result_is_unchanged():
    changed = []
    lines = LIST.read_text(encoding="utf-8").split("\n")
    entries = [line.split("  ", 1) for line in lines if line]
    assert len(entries) == 264
    if not (ROOT / "results").is_dir():
        pytest.skip("no results folder")
    for expected, name in entries:
        path = ROOT / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            changed.append(name)
    assert not changed
