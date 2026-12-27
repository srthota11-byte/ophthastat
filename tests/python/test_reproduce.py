"""The comparison of rebuilt tables: each level is reached for the stated reason only."""

import shutil

import pandas as pd

from conftest import REPO
from ophthastat.reproduce import compare, compare_tables


def levels(a, b):
    text = lambda d: pd.DataFrame(d).astype(str)  # noqa: E731
    return compare_tables(text(a), text(b)).set_index(["column", "row"]).level


def test_each_level():
    a = {"name": ["x"], "gain": [0.5], "gain_low": [0.3], "gain_high": [0.7], "seconds": [3]}
    assert set(levels(a, a)) == {"exact"}
    assert levels(a, {**a, "gain": [0.5004]})["gain", 0] == "numerical"
    assert levels(a, {**a, "gain": [0.53]})["gain", 0] == "statistical"
    assert levels(a, {**a, "gain": [0.55]})["gain", 0] == "outside"
    assert levels(a, {**a, "name": ["y"]})["name", 0] == "outside"
    assert "seconds" not in levels(a, {**a, "seconds": [9]}).index.get_level_values(0)


def test_monte_carlo_error_allows_only_its_own_size():
    a = {"power": [0.80], "mcse": [0.01]}
    assert levels(a, {**a, "power": [0.85]})["power", 0] == "statistical"
    assert levels(a, {**a, "power": [0.90]})["power", 0] == "outside"
    assert levels({"power": [0.80]}, {"power": [0.81]})["power", 0] == "outside"


def test_missing_rows_and_values_are_noticed():
    assert set(levels({"x": [1, 2]}, {"x": [1]})) == {"outside"}
    assert levels({"x": ["1.0"]}, {"x": [""]})["x", 0] == "outside"


def test_the_committed_tables_equal_themselves_and_a_change_is_found(tmp_path):
    shutil.copytree(REPO / "results", tmp_path / "results")
    files, outside = compare(REPO / "results", tmp_path / "results")
    assert set(files.level) == {"exact"} and outside.empty and len(files) > 150
    assert not files.file.str.startswith("confirmatory").any()
    path = tmp_path / "results" / "phase4a" / "estimates.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("0.17812", "0.27812"), encoding="utf-8")
    _, outside = compare(REPO / "results", tmp_path / "results")
    assert set(outside.file) == {"phase4a/estimates.csv"}
