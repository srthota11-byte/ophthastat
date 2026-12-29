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
    "release_documents.sha256": 8,
    "initial_report.sha256": 7,
}
# Rendered again in Phase 10 with the author, license and links. The numbers are compared by `final --check`.
REPLACED = {
    "docs/CLAIM_EVIDENCE_REGISTER.md",
    "docs/FINAL_PORTFOLIO_SUMMARY.md",
    "docs/FINAL_RESEARCH_BRIEF.md",
    "docs/FINAL_RESEARCH_BRIEF.pdf",
    "docs/FINAL_RESEARCH_REPORT.html",
    "docs/FINAL_RESEARCH_REPORT.md",
    "docs/FINAL_RESEARCH_REPORT.pdf",
    "docs/SCIENTIFIC_SUPPLEMENT.md",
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
        if name == "phase9_documents.sha256" and file in REPLACED:
            continue
        path = ROOT / file
        if not path.is_file():  # Quarto's copies of the report figures are not in Git, their originals are
            path = ROOT / file.replace("docs/_figures_final/", "results/final/figures/")
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            changed.append(file)
    assert not changed


def test_the_release_list_holds_exactly_the_replaced_documents():
    lines = (ROOT / "governance/release_documents.sha256").read_text(encoding="utf-8").split()
    assert set(lines[1::2]) == REPLACED
