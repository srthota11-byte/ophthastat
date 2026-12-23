import copy

import pytest

from ophthastat.acquire import ChecksumError, acquire, verified_file


def spec(project, dataset="uwhvf", index=0):
    return project.datasets[dataset]["files"][index]


def remove(project, item, dataset="uwhvf"):
    (project.raw / dataset / item["path"]).unlink()


def test_existing_files_are_verified_and_never_downloaded_again(fresh):
    def forbidden(url, target):
        raise AssertionError("must not download")

    manifest = acquire(fresh, download=forbidden)
    assert all(f["verified"] for d in manifest.values() for f in d["files"])
    assert (fresh.results / "provenance.json").is_file()


def test_missing_file_is_downloaded_verified_and_made_read_only(fresh):
    item = spec(fresh)
    content = (fresh.raw / "uwhvf" / item["path"]).read_bytes()
    remove(fresh, item)
    acquire(fresh, download=lambda url, target: target.write_bytes(content))
    saved = fresh.raw / "uwhvf" / item["path"]
    assert saved.read_bytes() == content
    assert not saved.stat().st_mode & 0o222


@pytest.mark.parametrize("damage", [lambda b: b + b"x", lambda b: b[:-1] + bytes([b[-1] ^ 1])])
def test_wrong_download_is_rejected_and_leaves_nothing_behind(fresh, damage):
    item = spec(fresh)
    path = fresh.raw / "uwhvf" / item["path"]
    content = path.read_bytes()
    remove(fresh, item)
    with pytest.raises(ChecksumError):
        acquire(fresh, download=lambda url, target: target.write_bytes(damage(content)))
    assert not path.exists()
    assert not list(fresh.raw.rglob("*.partial"))


def test_altered_raw_file_is_rejected_and_not_repaired(fresh):
    path = fresh.raw / "uwhvf" / spec(fresh)["path"]
    path.write_bytes(path.read_bytes() + b"tampered")
    with pytest.raises(ChecksumError):
        acquire(fresh)
    with pytest.raises(ChecksumError):
        verified_file(fresh, "uwhvf", spec(fresh)["path"])
    assert path.read_bytes().endswith(b"tampered")


def test_short_commit_and_unpinned_address_are_rejected(fresh):
    short = copy.deepcopy(fresh.datasets)
    short["uwhvf"]["commit"] = short["uwhvf"]["commit"][:7]
    with pytest.raises(ValueError, match="40-character"):
        acquire(type(fresh)(fresh.root, fresh.study, short, fresh.access))
    loose = copy.deepcopy(fresh.datasets)
    loose["uwhvf"]["files"][0]["url"] = "https://example.org/main/file.csv"
    with pytest.raises(ValueError, match="not pinned"):
        acquire(type(fresh)(fresh.root, fresh.study, loose, fresh.access))


def test_outcome_files_and_harvard_data_are_not_configured(fresh):
    names = [f["path"].lower() for d in fresh.datasets.values() for f in d["files"]]
    assert not any("series" in n or "slope" in n or n.endswith((".zip", ".rar", ".jpg")) for n in names)
    assert set(fresh.datasets) == {"uwhvf", "grape", "lei_sfd"}


def test_every_dataset_records_licence_and_attribution(fresh):
    needed = {
        "source",
        "version",
        "data_license",
        "license_evidence",
        "permitted_use",
        "redistribution",
        "citation",
    }
    for dataset in fresh.datasets.values():
        assert all(dataset[k] for k in needed)
