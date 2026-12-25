"""The frozen hypotheses: their code, their settings and the closed gate."""

import hashlib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parents[2]
MANIFEST = yaml.safe_load((ROOT / "config/protected_run_manifest.yaml").read_text(encoding="utf-8"))
FROZEN = [(h, name, digest) for h, files in MANIFEST["frozen_code"].items() for name, digest in files.items()]


def section(start, end):
    text = (ROOT / MANIFEST["specifications"]).read_text(encoding="utf-8")
    return text[text.index(start) : text.index(end)]


@pytest.mark.parametrize(("hypothesis", "name", "digest"), FROZEN)
def test_frozen_file_is_unchanged(hypothesis, name, digest):
    content = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(content).hexdigest() == digest, f"{name} is frozen for {hypothesis}"


def test_h1_and_h2_table_is_as_frozen_in_phase_3():
    rows = [line for line in section("## H1 and H2", "## H3").splitlines() if line.startswith("|")]
    assert hashlib.sha256("\n".join(rows).encode()).hexdigest() == MANIFEST["h1_h2_table_sha256"]


def test_h3_states_what_the_settings_say():
    settings = yaml.safe_load((ROOT / "config/risk_models.yaml").read_text(encoding="utf-8"))
    text = section("## H3", "## All three")
    assert settings["models"]["H3"] == ["age", "mtd", "psd"]
    assert "slope ~ age + mtd + psd + (1 \\| patient)" in text
    p = settings["predictors"]
    scales = [(v["centre"], v["unit"]) for v in p.values()]
    assert scales == [(60.0, 10.0), (-6.0, 5.0), (4.0, 3.0)]
    assert "(age − 60) / 10, (MTD + 6) / 5, (PSD − 4) / 3" in text
    assert settings["practical_r2"] == MANIFEST["evaluation"]["h3"]["practical_r2"] == 0.05
    risk = MANIFEST["cohorts"]["risk"]
    assert settings["expected"] == {"patients": risk["training_patients"], "eyes": risk["training_eyes"]}


def test_the_approval_is_the_owners():
    """Before Phase C1 this test required a closed gate and no confirm-v1 tag."""
    gate = yaml.safe_load((ROOT / "config/protected_access.yaml").read_text(encoding="utf-8"))
    assert gate["authorised"] is True and gate["authorised_by"] == "Suhas"
    assert "rerun" not in gate  # one run was approved
    assert MANIFEST["status"] == "not_authorised"  # as frozen; the gate file holds the approval
