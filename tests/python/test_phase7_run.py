"""Phase 7 from the command line on invented outcomes, with very few repeats."""

import time

import pandas as pd
import pytest

from conftest import REPO, fingerprint
from ophthastat.cli import main

STAGES = ("r2", "r6", "enrichment", "gap")

pytestmark = pytest.mark.skipif(
    not (REPO / "artifacts/phase3/scored.parquet").is_file(), reason="needs the local development data"
)


def test_a_trial_run_is_labelled_and_leaves_the_results_alone():
    smoke = REPO / "scratch/smoke/results/phase7"
    started = time.time()
    before = fingerprint(REPO / "results")
    run = ("phase7", "--scale", "0.01", "--workers", "4", "--stages", *STAGES)
    assert main(list(run)) == 0
    assert fingerprint(REPO / "results") == before
    tables = [p for p in smoke.glob("*.csv") if p.stat().st_mtime >= started - 1]
    assert {"r2_patterns", "r6_one_eye", "gap"} <= {p.stem for p in tables}
    for p in tables:
        d = pd.read_csv(p)
        assert d.label.notna().all(), p.stem
        assert not {"patient_id", "eye_id"} & set(d), f"{p.stem} has rows of single patients"
