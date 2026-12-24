"""Project locations and configuration.

Results have three separate homes, so a quick run cannot touch a validated result:

* ``production``: ``results/`` (in Git) and ``artifacts/``. Full-size runs of committed code only.
* ``smoke``: ``scratch/smoke/``. Runs with fewer replicates. This is their default.
* ``development``: ``scratch/development/``. Full-size runs while code is still being changed.
"""

from dataclasses import dataclass, replace
from pathlib import Path

import yaml

OUTPUTS = ("production", "smoke", "development")


class OutputError(OSError):
    """The run would have written where it must not."""


@dataclass(frozen=True)
class Project:
    """One project folder. Tests build their own, so nothing reads global state."""

    root: Path
    study: dict
    datasets: dict
    access: dict
    output: str = "production"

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

    def writing_to(self, output: str) -> "Project":
        if output not in OUTPUTS:
            raise ValueError(f"output must be one of {OUTPUTS}, not {output!r}")
        return replace(self, output=output)

    @property
    def _outputs(self) -> Path:
        return self.root if self.output == "production" else self.root / "scratch" / self.output

    @property
    def results(self) -> Path:
        """Aggregate tables and figures of this run."""
        return self._outputs / "results"

    @property
    def artifacts(self) -> Path:
        """Fits, predictions and replicate-level output of this run. Never in Git."""
        return self._outputs / "artifacts"

    @property
    def production_results(self) -> Path:
        return self.root / "results"

    @property
    def production_artifacts(self) -> Path:
        return self.root / "artifacts"

    @property
    def access_log(self) -> Path:
        return self.root / "governance" / "protected_access_log.jsonl"
