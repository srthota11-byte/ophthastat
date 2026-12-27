"""The final report, supplement, brief, portfolio and README against the result files they quote.

Nothing here needs R, Quarto, patient data or the network.
"""

import csv
import re
import shutil

import pandas as pd
import pytest

from conftest import REPO
from ophthastat import final_claims, final_figures, final_report
from ophthastat.config import Project

TEXTS = {
    "report": "docs/FINAL_RESEARCH_REPORT.md",
    "supplement": "docs/SCIENTIFIC_SUPPLEMENT.md",
    "brief": "docs/FINAL_RESEARCH_BRIEF.md",
    "portfolio": "docs/FINAL_PORTFOLIO_SUMMARY.md",
    "readme": "README.md",
}


@pytest.fixture(scope="module")
def claims():
    return pd.read_csv(REPO / "results" / "final" / "claims.csv", dtype=str)


@pytest.fixture
def copy(tmp_path):
    """The repository without data/ or artifacts/, so any attempt to read patient data fails."""
    for name in ("results", "docs", "report", "config", "governance"):
        shutil.copytree(REPO / name, tmp_path / name)
    shutil.copy(REPO / "README.md", tmp_path / "README.md")
    return Project.load(tmp_path)


def text(name):
    return re.sub(r"\s+", " ", (REPO / TEXTS[name]).read_text(encoding="utf-8"))


def test_every_number_and_document_still_agrees(copy):
    assert final_report.check(copy) == []


def test_a_changed_result_is_noticed(copy):
    path = copy.root / "results" / "phase4a" / "estimates.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("0.17812", "0.27812"), encoding="utf-8")
    problems = " ".join(final_report.check(copy))
    assert "beta_star" in problems
    assert "phase4a/estimates.csv" in problems


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("report", "0.0027"),
        ("supplement", "0.94"),
        ("brief", "0.0027"),
        ("portfolio", "0.0027"),
        ("readme", "0.0027"),
    ],
)
def test_a_changed_document_is_noticed(copy, name, value):
    path = copy.root / TEXTS[name]
    before = path.read_text(encoding="utf-8")
    if name == "supplement":
        value = max(set(re.findall(r"−?\d\.\d{3} \(−?\d\.\d{3} to \d\.\d{3}\)", before)), key=len)
    assert value in before
    path.write_text(before.replace(value, "9.9999"), encoding="utf-8")
    assert final_report.check(copy)


# Typed by hand from the request that authorised this report, on purpose: a wrong row in CLAIMS would pass the
# other tests. Each is (claim, field, value).
CONFIRMATORY = {
    "H1 over M0": ("0.1614", "0.0727", "0.2601"),
    "H1 over M1": ("0.8749", "0.6944", "1.0647"),
    "H2": ("0.0080", "-0.0237", "0.0474"),
}


def test_confirmatory_numbers_match_the_accepted_record(claims):
    stored = " ".join(claims[claims.evidence == final_claims.CONFIRMED].original.astype(str))
    numbers = {f"{float(x):.4f}" for x in re.findall(r"-?\d+\.\d+(?:e-\d+)?", stored)}
    for name, values in CONFIRMATORY.items():
        assert set(values) <= numbers, name
    for holm in ("0.0027", "0.6636", "0.0814", "0.0407"):
        assert holm in numbers, holm


HEADLINES = {
    "beta_star": "+0.178 (+0.063 to +0.307)",
    "e_w50_fewer": "33%",
    "e_w25_fewer": "45%",
    "x_w50": "1.05",
    "x_w25": "1.28",
    "x_n25": "2.30",
    "n_conclusions": "24",
    "n_robust": "7",
    "n_sensitive": "10",
    "n_reversed": "5",
    "n_unresolved": "2",
    "j_cb": "−0.004 (−0.010 to 0.002)",
    "uw_exams": "28,943",
}


def test_headline_numbers_match_the_accepted_phase_reports(claims):
    found = dict(zip(claims.id, claims.value, strict=True))
    assert {k: found[k] for k in HEADLINES} == HEADLINES


def test_every_result_of_the_register_has_a_source_and_a_checked_rounding(claims):
    assert claims.id.is_unique
    assert set(claims.evidence) <= set(final_claims.KINDS)
    for column in ("original", "units", "source", "selection", "cohort", "statement", "interpretation"):
        assert claims[column].notna().all(), column
    assert set(claims.rounding_verified) == {"True"} or set(claims.rounding_verified) == {"yes"}
    assert all((REPO / s).exists() for s in set(claims.source))


@pytest.mark.parametrize("template", ["final_report.qmd", "final_brief.qmd", "README.template.md"])
def test_intervals_and_p_values_are_never_typed(template):
    body = (REPO / "report" / template).read_text(encoding="utf-8")
    body = re.sub(r"(?s)```.*?```", "", body)
    for line in body.splitlines():
        if re.search(r"@\w+\d{4}", line):
            continue
        prose = re.sub(r"`[^`]*`|\]\([^)]*\)", "", line)
        assert not re.search(r"\d\.\d+ (to|\() ?[−+-]?\d\.\d+", prose), line
        assert not re.search(r"\bp ?[=<] ?0\.\d", prose), line


def test_required_disclosures_are_in_the_report():
    report = text("report").lower()
    for phrase in (
        "measured once",
        "not registered externally",
        "mean total deviation",
        "hypothetical",
        "synthetic",
        "historical mean",
        "holm",
        "practical size",
        "not peer reviewed",
        "returned",
        "intervals too narrow",
        "no equivalence test was planned",
    ):
        assert re.search(phrase, report), phrase
    for number in range(1, 9):
        assert f"figure {number}: " in report


@pytest.mark.parametrize("name", TEXTS)
def test_no_document_overclaims(name):
    lines = (REPO / TEXTS[name]).read_text(encoding="utf-8").splitlines()
    words = " ".join(x for x in lines if "Never say" not in x and "Was this preregistered?" not in x).lower()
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
        "ci passed",
        "accepted for publication",
        "nearly significant",
    ):
        assert not re.search(rf"\b{phrase}\b", words), phrase


def test_each_portfolio_version_is_complete():
    body = (REPO / "report" / "final_portfolio.qmd").read_text(encoding="utf-8")
    blocks = re.findall(r"(?s)\*\*Resume bullets\*\*\n\n(.*?)\n\n", body)
    assert [len(b.splitlines()) for b in blocks] == [4, 4, 4, 4]
    for part in ("**Project description.**", "**30 seconds.**", "**Two minutes.**"):
        assert body.count(part) == 4, part


def test_every_reference_was_checked():
    bib = (REPO / "report" / "final_references.bib").read_text(encoding="utf-8")
    keys = set(re.findall(r"(?m)^@\w+\{(\w+),", bib))
    cited = set()
    for path in (REPO / "report").glob("final_*.qmd"):
        cited |= set(re.findall(r"@([a-z]+\d{4}[a-z]*)", path.read_text(encoding="utf-8")))
    with open(REPO / "report" / "final_reference_checks.csv", encoding="utf-8", newline="") as f:
        checks = {r["key"]: r for r in csv.DictReader(f)}
    assert cited == keys == set(checks)
    levels = {"Full", "Summary", "Abstract", "Record", "Landing page"}
    for key, r in checks.items():
        assert r["read"] in levels and r["note"], key
        assert r["doi"] or key in {"holm1979", "fda2019", "talts2018"}, key
        assert not r["doi"] or r["doi"].lower() in bib.lower(), key


def test_figures_need_only_committed_aggregates(copy):
    project = copy.writing_to("development")
    final_figures.draw(project)
    drawn = {p.name for p in (project.results / "final" / "figures").glob("*.png")}
    assert drawn == {p.name for p in (REPO / "results" / "final" / "figures").glob("*.png")}
    assert len(drawn) == 11


def test_links_of_the_readme_exist():
    links = re.findall(r"\]\(([^)#]+)", (REPO / "README.md").read_text(encoding="utf-8"))
    missing = [x for x in links if "://" not in x and not (REPO / x).exists()]
    assert missing == []
