"""Project locations and configuration."""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Project:
    """One project folder. Tests build their own, so nothing reads global state."""

    root: Path
    study: dict
    datasets: dict
    access: dict

    @classmethod
    def load(cls, root) -> "Project":
        root = Path(root).resolve()

        def read(name):
            path = root / "config" / name
            if not path.is_file():
                raise FileNotFoundError(f"{path} not found. Run from the project folder or pass --root.")
            return yaml.safe_load(path.read_text(encoding="utf-8"))

        return cls(root, read("study.yaml"), read("datasets.yaml")["datasets"], read("protected_access.yaml"))

    @property
    def raw(self) -> Path:
        return self.root / "data" / "raw"

    @property
    def interim(self) -> Path:
        return self.root / "data" / "interim"

    @property
    def processed(self) -> Path:
        return self.root / "data" / "processed"

    @property
    def protected(self) -> Path:
        return self.root / "data" / "protected"

    @property
    def private(self) -> Path:
        return self.root / "data" / "private"

    @property
    def results(self) -> Path:
        return self.root / "results"

    @property
    def access_log(self) -> Path:
        return self.root / "governance" / "protected_access_log.jsonl"
