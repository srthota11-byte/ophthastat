"""The frozen hypotheses: their code, their settings and the closed gate."""

import hashlib
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parents[2]
MANIFEST = yaml.safe_load((ROOT / "config/protected_run_manifest.yaml").read_text(encoding="utf-8"))
FROZEN = [(h, name, digest) for h, files in MANIFEST["frozen_code"].items() for name, digest in files.items()]

LOG = "governance/protected_access_log.jsonl"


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


def test_the_one_approval_is_used_up_and_the_gate_is_closed():
    gate = yaml.safe_load((ROOT / "config/protected_access.yaml").read_text(encoding="utf-8"))
    assert gate["authorised"] is False and gate["authorised_by"] is None and "rerun" not in gate
    used = gate["consumed"]
    assert used["approved_by"] == "Suhas" and used["runs_used"] == used["runs_approved"] == 1
    log = [json.loads(line) for line in (ROOT / LOG).read_text(encoding="utf-8").splitlines()]
    assert {e["run"] for e in log} == {used["run"]} and log[0]["commit"] == used["approval_commit"]


# Phase C1 as released. docs/PHASE_C1_CLOSURE.md lists the same checksums.
RELEASED = {
    "results/confirmatory/REPORT.md": "92055613eebeeb31b11bdb4c24389988538c8c3ad1735dbc172484513138e393",
    "results/confirmatory/manifest.json": "592008e1b2139d9d3c7c702b8f906d43ca1b904f6dead47389f3aed2c3a0ff60",
    "results/confirmatory/result.csv": "d96016f173b9ea702828162a59a84f860bce531568367839c7da8dd0e959f8e3",
    "results/confirmatory/result.json": "7bef6c4ab8e73316cb86b72f6be4328701269886ad20b8896a5b4ff837b7532d",
    LOG: "327601b6f2cfc48eb375086c8d845bd16a0d0dc0ec81ade85c51099c206ea937",
}


@pytest.mark.parametrize("name", RELEASED)
def test_confirmatory_file_is_as_released(name):
    content = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(content).hexdigest() == RELEASED[name]
    assert RELEASED[name] in (ROOT / "docs/PHASE_C1_CLOSURE.md").read_text(encoding="utf-8")
