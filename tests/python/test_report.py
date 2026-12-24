"""The integrated report, brief and portfolio against the result files they quote.

Nothing here needs R, Quarto, patient data or the network.
"""

import csv
import json
import re
import shutil

import pandas as pd
import pytest

from conftest import REPO
from ophthastat import evidence, report_figures
from ophthastat.config import Project

DOCS = {name: REPO / "docs" / name for names in evidence.DOCUMENTS.values() for name in names}


@pytest.fixture(scope="module")
def claims():
    return pd.read_csv(REPO / "results" / "report" / "claims.csv", dtype=str)


@pytest.fixture
def copy(tmp_path):
    """The repository without data/ or artifacts/, so any attempt to read patient data fails."""
    for name in ("results", "docs", "report", "config"):
        shutil.copytree(REPO / name, tmp_path / name)
    return Project.load(tmp_path)


def text(name):
    return re.sub(r"\s+", " ", DOCS[name].read_text(encoding="utf-8"))


def test_every_number_and_result_file_still_agrees(copy):
    assert evidence.check(copy) == []


def test_a_changed_result_is_noticed(copy):
    path = copy.root / "results" / "phase4a" / "estimates.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("0.17812", "0.27812"), encoding="utf-8")
    problems = " ".join(evidence.check(copy))
    assert "beta_star: saved" in problems
    assert "results/phase4a/estimates.csv changed" in problems
    assert "INITIAL_RESEARCH_REPORT.md" in problems


@pytest.mark.parametrize("name", DOCS)
def test_a_changed_document_is_noticed(copy, claims, name):
    path = copy.root / "docs" / name
    value = {"PORTFOLIO_SUMMARY.md": "16.5"}.get(name, "4.39%")
    before = path.read_text(encoding="utf-8")
    assert value in before
    path.write_text(before.replace(value, "9.99%"), encoding="utf-8")
    assert any(name in p for p in evidence.check(copy))


def test_a_claim_must_match_exactly_one_row(copy):
    two_rows = evidence.Claim("x", "", "", "phase4a/estimates.csv", "{estimate}", {"analysis": "main"})
    no_row = evidence.Claim("x", "", "", "phase4a/estimates.csv", "{estimate}", {"analysis": "none"})
    for claim in (two_rows, no_row):
        with pytest.raises(evidence.EvidenceError, match="not one"):
            evidence.value_of(copy, claim)


# Typed by hand from the accepted phase reports, on purpose: a wrong row in CLAIMS would pass the other tests.
HEADLINES = {
    "beta_star": "+0.178 (+0.063 to +0.307)",
    "later": "+0.140 (+0.028 to +0.252)",
    "b3": "+0.067 (−0.021 to +0.161)",
    "singular_star": "28.6%",
    "singular_later": "89.5%",
    "cover_star": "92.4% and 93.2%",
    "recovery_plan_mcse": "16.5",
    "gain_m0": "0.096 (0.048 to 0.146)",
    "gain_m1": "0.706 (0.579 to 0.839)",
    "mae_m3": "1.61 (1.50 to 1.72)",
    "h1_power": "8% to 10%",
    "reliability_2": "18%",
    "uw_records": "3,871",
    "analyses": "5.47 million",
    "proudfoot": "12 of 12",
    "type_i_range": "4.6% to 5.5%",
    "type_i_exception": "4.39%",
    "type_i_recheck": "5.02%",
    "size_base_only": "450",
    "size_197_only": "1,515",
    "size_clustered_only": "325",
    "drop20_mixed": "−28.3%",
    "drop20_two_stage": "−8.6%",
}


def test_headline_numbers_match_the_accepted_phase_reports(claims):
    found = dict(zip(claims.id, claims.value, strict=True))
    assert {k: found[k] for k in HEADLINES} == HEADLINES


# Settings, reference sizes and nominal levels. Published values are allowed only beside a citation.
SETTINGS = set("0.10 0.94 1.50 1.97 95% 80% 30% 20% 10% 5% 4.5% 5.5% 400 180".split())


@pytest.mark.parametrize("template", evidence.DOCUMENTS)
def test_no_result_is_typed_by_hand(template):
    body = (REPO / "report" / template).read_text(encoding="utf-8").split("\n---\n", 1)[1]
    body = re.sub(r"(?s)```.*?```", "", body)
    for line in body.splitlines():
        if re.search(r"@\w+\d{4}", line) or line.startswith("#"):
            continue
        prose = re.sub(r"`[^`]*`|\]\([^)]*\)|\{[^}]*\}|24 December 2026|section \d\.\d", "", line)
        numbers = set(re.findall(r"\d[\d,]*(?:\.\d+)?%|\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+|\d{3,}", prose))
        assert numbers <= SETTINGS, line


def test_required_disclosures_are_in_the_report():
    report = text("INITIAL_RESEARCH_REPORT.md")
    for phrase in (
        "suggestive but model-dependent and statistically unstable",
        "neither confirmed nor rejected",
        "**The original RNFL estimator failed.**",
        "RNFL was measured once",
        "not registered externally",
        "UWHVF records no diagnosis",
        "below the 0.10 dB practical reference",
        "neither a number of patients nor a number of distinct trials",
        "all from **one** publication",
        "every effect is assumed",
        "GRAPE does not validate the UWHVF model",
    ):
        assert phrase in report, phrase
    for number in "12345678":
        assert f"Figure {number}: " in report


@pytest.mark.parametrize("name", DOCS)
def test_no_document_overclaims(name):
    lines = DOCS[name].read_text(encoding="utf-8").splitlines()
    words = " ".join(x for x in lines if "Do not say that" not in x).lower()
    for phrase in (
        "genentech",
        "statistically significant",
        "preregistered",
        "proves",
        "proven",
        "state-of-the-art",
        "novel",
        "rnfl predicts",
        "clinically meaningful",
        "unique patients",
    ):
        assert not re.search(rf"\b{phrase}\b", words), phrase


def test_the_portfolio_links_every_number_in_a_resume_bullet(claims):
    template = (REPO / "report" / "portfolio.qmd").read_text(encoding="utf-8")
    parts = re.findall(r"(?s)\n## Resume bullets: ([a-z ]+)\n\n(.*?)(?=\n\n)", template)
    table = text("PORTFOLIO_SUMMARY.md").split("## Claim-to-evidence table")[1]
    assert [len(bullets.splitlines()) for _, bullets in parts] == [4, 4]
    for name, bullets in parts:
        for i, line in enumerate(bullets.splitlines(), start=1):
            for used in evidence.INLINE.findall(line):
                r = claims[claims.id == used].iloc[0]
                assert f"| {name} {i} | {r.value} | {r.statement} |" in table
                assert f"](../{r.source})" in table
                assert (REPO / r.source).exists()


def test_every_reference_was_checked():
    bib = (REPO / "report" / "references.bib").read_text(encoding="utf-8")
    dois = dict(re.findall(r"(?s)@article\{(\w+),.*?doi = \{([^}]+)\}", bib))
    with open(REPO / "report" / "reference_checks.csv", encoding="utf-8", newline="") as f:
        checks = {r["key"]: r for r in csv.DictReader(f)}
    cited = set(
        re.findall(r"@(\w+?\d{4}\w*)", (REPO / "report" / "integrated.qmd").read_text(encoding="utf-8"))
    )
    assert cited == set(dois) == set(checks)
    assert {k: r["doi"] for k, r in checks.items()} == dois
    assert {r["read"] for r in checks.values()} <= {"Full", "Summary", "Abstract", "Record"}


def test_figures_need_only_committed_aggregates(copy):
    project = copy.writing_to("development")
    used = report_figures.draw(project)
    drawn = {p.name for p in (project.results / "report" / "figures").glob("*.png")}
    assert drawn == {p.name for p in (REPO / "results" / "report" / "figures").glob("*.png")}
    assert len(drawn) == 8
    listed = json.loads((REPO / "results" / "report" / "manifest.json").read_text(encoding="utf-8"))
    assert {f"results/{f}" for f in used} <= set(listed["result_files"])


def test_the_manifest_records_versions_and_the_sealed_test_set():
    m = json.loads((REPO / "results" / "report" / "manifest.json").read_text(encoding="utf-8"))
    assert re.fullmatch(r"[0-9a-f]{40}", m["report_code_commit"])
    assert m["protected_uwhvf_outcomes"] == "not opened"
    assert m["split_sha256"].startswith("7cee8496f378")
    assert set(m["result_code_commits"]) == {"phase2", "phase4a", "phase6a"}
    assert all(d["version"] for d in m["datasets"].values())
