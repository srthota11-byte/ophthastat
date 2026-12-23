"""Find people who appear under more than one UWHVF record number.

Two exams with the same 52 sensitivities cannot arise by chance unless almost
every value is at the 0 dB limit. When such an exam sits under two record
numbers, the numbers are treated as one person. The rule reads exam identity
only: not change over time, and not which partition anyone is in.

Record numbers that share no exam cannot be linked, so some may remain.
"""

import pandas as pd


def number(patient_id: str) -> int:
    return int(patient_id.split(":")[1])


def link_people(points: pd.DataFrame, minimum_nonzero: int) -> dict[str, str]:
    """Map each linked record number to its person, named by the lowest number in the group.

    Record numbers that share nothing are absent from the result.
    """
    seen = points[points.status != "blind_spot"]
    wide = seen.pivot(index=["eye_id", "visit"], columns="location", values="sensitivity_db")
    wide = wide[(wide > 0).sum(axis=1) >= minimum_nonzero]
    shared = wide[wide.duplicated(keep=False)]
    if shared.empty:
        return {}
    patients = shared.index.get_level_values("eye_id").str.rsplit(":", n=1).str[0]
    group = shared.groupby(list(shared.columns), sort=False).ngroup().to_numpy()
    parent: dict[str, str] = {}

    def root(p):
        while parent.setdefault(p, p) != p:
            p = parent[p]
        return p

    for _, members in pd.Series(patients).groupby(group):
        roots = sorted({root(p) for p in members}, key=number)
        for other in roots[1:]:
            parent[other] = roots[0]
    people = {p: root(p) for p in parent}
    sizes = pd.Series(people).value_counts()
    return {p: r for p, r in people.items() if sizes[r] > 1}


def duplicate_records(visits: pd.DataFrame, people: dict[str, str]) -> set[str]:
    """Record numbers to leave out so each person is counted once.

    The number with the most exams stays; ties keep the lowest number.
    """
    exams = visits.patient_id.value_counts()
    groups: dict[str, list] = {}
    for patient, person in people.items():
        groups.setdefault(person, []).append(patient)
    keep = {min(g, key=lambda p: (-exams.get(p, 0), number(p))) for g in groups.values()}
    return set(people) - keep
