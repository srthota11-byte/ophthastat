"""The dashboard shows accepted aggregate results and nothing else. These tests open no patient data."""

import csv
import hashlib
import json
import re
from pathlib import Path

import pytest

from ophthastat import dashboard_export as export

ROOT = Path(__file__).parents[2]
DATA = ROOT / "dashboard" / "public" / "data"


def data(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def rows(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def keys(tree):
    if isinstance(tree, dict):
        for k, v in tree.items():
            yield k
            yield from keys(v)
    elif isinstance(tree, list):
        for v in tree:
            yield from keys(v)


def test_the_committed_files_are_what_the_export_writes():
    assert export.check(ROOT) == []


def test_the_export_is_deterministic():
    assert export.export(ROOT) == export.export(ROOT)


def test_only_accepted_aggregate_files_may_be_read():
    allowed = {path for paths in export.SOURCES.values() for path in paths}
    assert allowed
    for path in allowed:
        assert not re.match(r"(data|artifacts|scratch)/", path), path
        assert not re.search(r"predictions|membership|patient_|eye_slopes|\.rds$|\.parquet$", path), path
        assert (ROOT / path).is_file(), path


@pytest.mark.parametrize("path", ["data/derived/visits.parquet", "results/split.json", "../secret.csv"])
def test_a_file_that_is_not_on_the_list_is_refused(path):
    with pytest.raises(export.DashboardError):
        export.Reader(ROOT, "confirmatory.json").text(path)


def test_the_manifest_has_the_right_checksums():
    manifest = data("manifest")
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()  # noqa: E731
    text = json.dumps(manifest)
    for path in DATA.glob("*.json"):
        if path.name != "manifest.json":
            assert digest(path) in text, path.name
    for path in {p for paths in export.SOURCES.values() for p in paths}:
        assert digest(ROOT / path) in text, path


def test_every_file_names_its_sources_and_evidence():
    for path in DATA.glob("*.json"):
        if path.name == "manifest.json":
            continue
        content = json.loads(path.read_text(encoding="utf-8"))
        assert content["sources"], path.name
        if path.name != "claims.json":
            assert content["evidence"] in set(export.EVIDENCE.values()), path.name


def test_the_protected_decisions_are_copied_exactly():
    source = json.loads((ROOT / "results/confirmatory/result.json").read_text(encoding="utf-8"))
    shown = data("confirmatory")
    assert shown["hypotheses"] == source["hypotheses"]
    assert [h["conclusion"] for h in shown["hypotheses"]] == ["uncertain_size", "not_shown", "not_shown"]


def test_claims_are_copied_exactly_and_only_if_quoted():
    register = {row["id"]: row for row in rows("results/final/claims.csv")}
    claims = data("claims")["claims"]
    assert sorted(claims) == export.quoted(ROOT)
    for key, claim in claims.items():
        for column in ("value", "original", "source", "selection", "statement"):
            assert claim[column] == register[key][column]


def test_development_performance_equals_its_source():
    shown = {(r["task"], r["model"], r["use"]): r for r in data("forecasting")["frequentist"]}
    source = next(
        p for p in export.SOURCES["forecasting.json"] if p.startswith("results/phase2/") and "perf" in p
    )
    found = 0
    for row in rows(source):
        key = (row["task"], row["model"], row["use"])
        if key in shown and row.get("group", "all") == "all":
            assert shown[key]["mae"] == float(row["mae"])
            found += 1
    assert found >= len(shown)


def test_robustness_register_is_complete():
    conclusions = data("robustness")["conclusions"]
    assert len(conclusions) == 24
    kinds = [c["classification"] for c in conclusions]
    assert {k: kinds.count(k) for k in sorted(set(kinds))} == {
        "reversed": 5, "robust": 7, "sensitive": 10, "unresolved": 2,
    }  # fmt: skip
    evidence = data("robustness_evidence")["rows"]
    for c in conclusions:
        assert all(c[k] for k in ("original", "reading", "limits", "assumptions", "reports", "reason"))
        assert len(evidence[c["id"]]) >= c["scenarios"], c["id"]


def test_values_outside_tolerance_are_kept():
    record = data("methods")["reproduction"]
    assert record["outside"] == 37 == sum(row["cells"] for row in record["outside_detail"])
    assert record["inside"] + record["outside"] == record["compared"]


def test_trials_are_simulated_rows_and_flagged_ones_have_no_size():
    trials = data("trials")
    records = [dict(zip(trials["columns"], row, strict=True)) for row in trials["rows"]]
    assert len({r["id"] for r in records}) == len(records)
    assert trials["evidence"] == "simulated" and "hypothetical" in trials["label"]
    flagged = [r for r in records if r["status"] in ("inflated", "wrong")]
    assert {r["status"] for r in flagged} == {"inflated", "wrong"}
    assert all(r["size80"] is None and r["size90"] is None for r in flagged)
    curves = data("trial_power")["curves"]
    assert set(curves) <= {r["id"] for r in records}


def test_screening_uses_the_corrected_count():
    trials = data("trials")
    at = {c: i for i, c in enumerate(trials["columns"])}
    size = {c: i for i, c in enumerate(trials["size_columns"])}
    corrected = {
        (r["design"], r["method"]): r
        for r in rows("results/phase6b/two_field_screening.csv")
        if r["effect"] == "slowing_30" and float(r["target_power"]) == 0.8 and r["population"] == "literature"
    }
    for share in ("25", "50"):
        row = next(r for r in trials["rows"] if r[at["id"]] == f"6b/risk_weak_{share}/mixed")
        source = corrected[f"risk_weak_{share}", "mixed"]
        assert row[at["size80"]][size["exams_total"]] == float(source["total_two_fields"])
        assert row[at["size80"]][size["exams_total"]] != float(source["total_one_field"])


def test_nothing_about_one_person_is_exported():
    banned = re.compile(
        r"(patient|eye|person|subject|visit|record)_?(id|key|number)$|^(sex|birth|name_of)", re.I
    )
    for path in DATA.glob("*.json"):
        content = json.loads(path.read_text(encoding="utf-8"))
        found = {k for k in keys(content) if banned.search(k)}
        found |= {c for c in content.get("columns", []) if banned.search(str(c))}
        assert not found, (path.name, found)


def test_no_number_is_typed_into_a_sentence():
    """A decimal or a percentage in the text of a page must come from a claim or a data file."""
    # Definitions and design settings, not results.
    allowed = {"30%", "95%", "5%", "4.5%", "5.5%", "80%", "90%", "0%", "25%", "50%", "10%", "1.5"}
    for path in (ROOT / "dashboard" / "src" / "pages").glob("*.tsx"):
        if path.name.endswith(".test.tsx"):
            continue
        text = re.sub(r"\{[^{}]*\}|<[^<>]*>", " ", path.read_text(encoding="utf-8"))
        prose = [
            line
            for line in text.splitlines()
            if re.match(r"\s+[A-Za-z“].*[a-z]{3,}", line) and "=" not in line
        ]
        for line in prose:
            for number in re.findall(r"\d[\d,]*(?:\.\d+)?%|\d+\.\d+", line):
                assert number in allowed, f"{path.name}: {line.strip()}"
