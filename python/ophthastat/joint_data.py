"""Inputs of Phase 4B: LEI-SFD and invented cohorts. Everything here is synthetic.

What a model may see is a ``Cohort``. The known answer is a ``Truth``, a separate object that only the
scoring code receives. No function returns both joined in one table.
"""

from dataclasses import dataclass, replace

import numpy as np
import yaml

from . import access, readers
from .config import Project
from .joint_model import Cohort, Parameters
from .schema import SchemaError

ORDER = ("field_level", "field_rate", "scan_level", "scan_rate")


@dataclass(frozen=True)
class Truth:
    """Known answer, for scoring only. Rows follow the cohort."""

    field: np.ndarray  # noise-free mean total deviation at each field visit
    field_rate: np.ndarray
    scan_rate: np.ndarray

    def take(self, rows) -> "Truth":
        return Truth(self.field[rows], self.field_rate[rows], self.scan_rate[rows])


def load_settings(root) -> dict:
    return yaml.safe_load((root / "config" / "joint_models.yaml").read_text(encoding="utf-8"))


# LEI-SFD ---------------------------------------------------------------------------------------------------


class Lei:
    """The ten published files, as eyes x visits. The mean of six sectors stands for the RNFL.

    The files do not say how wide each sector is, so the mean gives every sector the same weight.
    """

    def __init__(self, project: Project, expected: dict):
        visits = access.load(project, "lei_sfd", "visits")
        scans = access.load(project, "lei_sfd", "structure")
        if not (visits.is_synthetic.all() and scans.is_synthetic.all()):
            raise SchemaError("LEI-SFD must be marked synthetic")
        if not visits.eye_id.str.startswith("lei_sfd:").all():
            raise SchemaError("records of another dataset are mixed into LEI-SFD")
        self.fields = visits.pivot(index=["variant", "eye_id"], columns="visit", values="mtd_db")
        self.scans = scans.pivot_table(
            index=["variant", "eye_id"], columns="visit", values="rnfl_um", aggfunc="mean"
        )
        years = visits.groupby("visit").years.unique()
        self.t = np.array([float(y[0]) for y in years])
        self.eyes = self.fields.loc["true"].index
        self.people = self.eyes.str.rsplit(":", n=1).str[0].to_numpy()
        found = {"people": len(set(self.people)), "eyes": len(self.eyes), "visits": len(self.t)}
        if any(expected[k] != v for k, v in found.items()):
            raise SchemaError(f"LEI-SFD has {found}")

    def measured(self, variant: str) -> Cohort:
        if variant == "true":
            raise ValueError("the noise-free file is the answer; it is never a model input")
        f, s = (d.loc[variant].loc[self.eyes].to_numpy() for d in (self.fields, self.scans))
        return Cohort(self.people, f, s, self.t, self.t)

    def truth(self, variant: str = "true") -> Truth:
        """In the stable files every visit repeats the noise-free last visit."""
        f, s = (d.loc["true"].loc[self.eyes].to_numpy() for d in (self.fields, self.scans))
        if variant.startswith("stable"):
            f, s = (np.repeat(v[:, -1:], len(self.t), axis=1) for v in (f, s))
        x = self.t - self.t.mean()
        return Truth(f, f @ x / (x @ x), s @ x / (x @ x))


def check_sources(project: Project) -> list[dict]:
    """Recorded checksum of every LEI-SFD file, and the interim tables against a fresh read of the files."""
    rows = []
    for item in project.datasets["lei_sfd"]["files"]:
        path = readers.verified_file(project, "lei_sfd", item["path"])
        rows.append({"file": item["path"], "bytes": path.stat().st_size, "sha256": item["sha256"]})
    fresh = readers.read_lei(project)
    for name, table in (("visits", fresh.visits), ("structure", fresh.structure)):
        stored = access.load(project, "lei_sfd", name)
        keys = ["eye_id", "variant", "visit"] + (["sector"] if name == "structure" else [])
        value = "rnfl_um" if name == "structure" else "mtd_db"
        a, b = (d.set_index(keys)[value].astype(float).sort_index() for d in (table, stored))
        if not (a.index.equals(b.index) and np.allclose(a, b, atol=1e-6)):
            raise SchemaError(f"the interim table {name} differs from the published LEI-SFD files")
    return rows


def break_link(cohort: Cohort, rng) -> Cohort:
    """Deal the scans out again among people with as many eyes. Any link between the modalities is gone."""
    scan = cohort.scan.copy()
    names, sizes = np.unique(cohort.patient, return_counts=True)
    for size in np.unique(sizes):
        rows = np.array([np.flatnonzero(cohort.patient == p) for p in names[sizes == size]])
        scan[rows] = cohort.scan[rows[rng.permutation(len(rows))]]
    return replace(cohort, scan=scan)


def add_noise(cohort: Cohort, kind: str, size: dict, persistence: float, rng) -> Cohort:
    """Extra noise of the same size in every kind; only its dependence differs."""
    shape = cohort.field.shape
    a = rng.standard_normal(shape)
    b = rng.standard_normal(shape) if kind == "independent" else a
    if kind == "shared_lasting":
        a = b = _lasting(a, persistence ** float(cohort.field_t[1] - cohort.field_t[0]))
    return replace(cohort, field=cohort.field + size["field_db"] * a, scan=cohort.scan + size["scan_um"] * b)


def _lasting(z, step):
    """Turn independent standard normal noise into noise whose neighbours correlate at ``step``."""
    out = z.copy()
    for j in range(1, z.shape[1]):
        out[:, j] = step * out[:, j - 1] + np.sqrt(1 - step**2) * z[:, j]
    return out


def folds(patient: np.ndarray, k: int, rng) -> np.ndarray:
    """Fold of every eye. Both eyes of a person are always in the same fold."""
    names, sizes = np.unique(patient, return_counts=True)
    fold = np.empty(len(names), int)
    at = 0
    for size in np.unique(sizes):  # people with two eyes are spread evenly
        who = rng.permutation(np.flatnonzero(sizes == size))
        fold[who] = (at + np.arange(len(who))) % k
        at += len(who)
    return fold[np.searchsorted(names, patient)]


# Invented cohorts ------------------------------------------------------------


def scenario(settings: dict, name: str) -> dict:
    s = settings["simulation"]
    return {"training": s["training"], **s["base"], **s["scenarios"][name]}


def truth_parameters(case: dict) -> Parameters:
    r = np.eye(4)
    r[0, 1] = r[1, 0] = case["field_level_with_rate"]
    r[1, 3] = r[3, 1] = case["rate_link"]
    r[0, 2] = r[2, 0] = case["level_link"]
    if np.linalg.eigvalsh(r)[0] <= 0:
        raise ValueError("these correlations cannot occur together")
    sd = np.array([case["sds"][k] for k in ORDER])
    total, share = r * np.outer(sd, sd), case["patient_share"]
    return Parameters(
        np.array([case["means"][k] for k in ORDER]),
        share * total,
        (1 - share) * total,
        np.array([case["noise"]["field_db"], case["noise"]["scan_um"]]),
        case["noise_link"],
        case["persistence"],
    )


def _standard(rng, shape, skewed: bool) -> np.ndarray:
    """Mean 0, SD 1. When skewed, the two rate columns have a long tail towards fast loss."""
    z = rng.standard_normal(shape)
    if skewed:
        tail = 0.25
        z[:, [1, 3]] = -(rng.gamma(tail, size=(shape[0], 2)) - tail) / np.sqrt(tail)
    return z


def generate(settings: dict, case: dict, people: dict, rng, first: int = 0) -> tuple[Cohort, Truth]:
    """Every person at every visit. Shorter follow-up and fewer visits are applied by the caller."""
    s = settings["simulation"]
    p, skewed = truth_parameters(case), case.get("skewed_rates", False)
    eyes = np.repeat([1, 2], [people["one_eye"], people["two_eyes"]])
    index = np.repeat(np.arange(len(eyes)), eyes)
    n, visits = len(index), s["visits"]
    latent = p.beta + _standard(rng, (len(eyes), 4), skewed)[index] @ np.linalg.cholesky(p.patient).T
    latent = latent + _standard(rng, (n, 4), skewed) @ np.linalg.cholesky(p.eye).T
    t = np.arange(visits) * s["visit_years"]
    scan_t = t + case.get("scan_offset_years", 0.0)
    field = latent[:, [0]] + latent[:, [1]] * t
    scan = latent[:, [2]] + latent[:, [3]] * scan_t
    if "scan_floor_um" in case:
        scan = np.maximum(scan, case["scan_floor_um"])
    a, b = rng.standard_normal((2, n, visits))
    if p.persistence > 0:
        a, b = (_lasting(z, p.persistence ** s["visit_years"]) for z in (a, b))
    b = p.noise_link * a + np.sqrt(1 - p.noise_link**2) * b
    sd = p.noise[0]
    if "severity" in case:
        v = case["severity"]
        sd = np.minimum(v["at_zero_db"] + v["per_db"] * np.maximum(-field, 0), v["most_db"])
    cohort = Cohort(first + index, field + sd * a, scan + p.noise[1] * b, t, scan_t)
    return cohort, Truth(field, latent[:, 1], latent[:, 3])


def shorten(cohort: Cohort, choices, rng) -> Cohort:
    """Every person is followed for one of the given numbers of visits, at random."""
    names, index = np.unique(cohort.patient, return_inverse=True)
    last = rng.choice(choices, len(names))[index][:, None]
    visit = np.arange(1, cohort.field.shape[1] + 1)
    return replace(
        cohort,
        field=np.where(visit <= last, cohort.field, np.nan),
        scan=np.where(visit <= last, cohort.scan, np.nan),
    )
