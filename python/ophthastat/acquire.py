"""Pinned downloads. Raw files are verified, made read-only and never replaced."""

import hashlib
import json
import os
import stat
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from .config import Project


class ChecksumError(RuntimeError):
    """A file does not match its pinned size or SHA-256."""


def sha256(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def verify(path: Path, spec: dict) -> None:
    size = path.stat().st_size
    if size != spec["bytes"]:
        raise ChecksumError(f"{path.name}: expected {spec['bytes']} bytes, found {size}")
    found = sha256(path)
    if found != spec["sha256"]:
        raise ChecksumError(f"{path.name}: expected SHA-256 {spec['sha256']}, found {found}")


def fetch(url: str, target: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "ophthastat"})
    with urllib.request.urlopen(request, timeout=120) as response, open(target, "wb") as out:
        while block := response.read(1 << 20):
            out.write(block)


def acquire(project: Project, download=fetch) -> dict:
    """Download what is missing, verify everything, and write the provenance manifest."""
    manifest = {}
    for name, dataset in project.datasets.items():
        commit = dataset["commit"]
        if commit is not None and len(commit) != 40:
            raise ValueError(f"{name}: pin the full 40-character commit, not {commit!r}")
        folder = project.raw / name
        record_path = folder / "acquired.json"
        acquired = json.loads(record_path.read_text(encoding="utf-8")) if record_path.is_file() else {}
        for spec in dataset["files"]:
            if commit is not None and commit not in spec["url"]:
                raise ValueError(f"{name}: {spec['url']} is not pinned to commit {commit}")
            target = folder / spec["path"]
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                partial = target.with_name(target.name + ".partial")
                try:
                    download(spec["url"], partial)
                    verify(partial, spec)
                    os.replace(partial, target)
                finally:
                    partial.unlink(missing_ok=True)
                target.chmod(stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)
                acquired[spec["path"]] = datetime.now(UTC).date().isoformat()
                record_path.write_text(json.dumps(acquired, indent=1) + "\n", encoding="utf-8", newline="\n")
            verify(target, spec)
        manifest[name] = {k: v for k, v in dataset.items() if k != "files"} | {
            "files": [
                spec | {"downloaded": acquired.get(spec["path"]), "verified": True}
                for spec in dataset["files"]
            ]
        }
    project.results.mkdir(parents=True, exist_ok=True)
    (project.results / "provenance.json").write_text(
        json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return manifest


def verified_file(project: Project, dataset: str, path: str) -> Path:
    """Path of a raw file, checked again immediately before it is read."""
    for spec in project.datasets[dataset]["files"]:
        if spec["path"] == path:
            target = project.raw / dataset / path
            if not target.is_file():
                raise FileNotFoundError(f"{target} is missing. Run `ophthastat acquire`.")
            verify(target, spec)
            return target
    raise KeyError(f"{path} is not a pinned file of {dataset}")
