"""Phase 0 dataset audit: structure, counts and completeness only.

Reads the raw public files and writes audit/results/dataset_audit.json. It fits
no model and does not relate any predictor to any outcome, so running it does
not reveal anything about the study's hypotheses.

Usage: python audit/audit_datasets.py --raw data/raw
See docs/DATASET_AUDIT.md for where each file comes from.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

GRAPE_MD5 = "8ae16188a7a5fe5b16582a6bb667d797"  # published by figshare


def digest(path, algorithm):
    return hashlib.new(algorithm, Path(path).read_bytes()).hexdigest()


def describe(x):
    x = pd.Series(x, dtype=float).dropna()
    q = x.quantile([0, 0.25, 0.5, 0.75, 1]).round(3).tolist()
    return {"n": int(x.size), "mean": round(x.mean(), 3), "sd": round(x.std(), 3),
            "min_q1_median_q3_max": q}


def counts(x):
    return {str(k): int(v) for k, v in pd.Series(x).value_counts().sort_index().items()}


def read_grape(path):
    base = pd.read_excel(path, sheet_name="Baseline", header=None, skiprows=2, na_values="/")
    follow = pd.read_excel(path, sheet_name="Follow-up", header=None, skiprows=2, na_values="/")
    vf = [f"vf_{i}" for i in range(61)]
    base.columns = ["subject", "eye", "age", "sex", "iop", "cct", "total_visits", "plr2", "plr3",
                    "md_prog", "category", "rnfl_mean", "rnfl_s", "rnfl_n", "rnfl_i", "rnfl_t",
                    "cfp", "device", "resolution"] + vf
    follow.columns = ["subject", "eye", "visit", "years", "iop", "cfp", "device", "resolution"] + vf
    return base, follow, vf


def audit_grape(path):
    base, follow, vf = read_grape(path)
    key = ["subject", "eye"]
    per_eye = follow.sort_values("visit").groupby(key).agg(
        visits=("visit", "size"), last=("years", "max"), monotone=("years", lambda s: s.is_monotonic_increasing),
        first=("years", "min"))
    gaps = follow.sort_values(key + ["visit"]).groupby(key)["years"].diff().dropna()
    merged = base.merge(per_eye.reset_index(), on=key, how="outer", indicator=True)
    first = follow[follow.visit == 1].merge(base, on=key, suffixes=("_f", "_b"))
    same_vf = (first[[f"{c}_f" for c in vf]].to_numpy() == first[[f"{c}_b" for c in vf]].to_numpy())
    values = follow[vf].apply(pd.to_numeric, errors="coerce")
    labels = ["plr2", "plr3", "md_prog"]
    patients = base.groupby("subject")[labels].max()
    sxx = follow.groupby(key)["years"].apply(lambda t: ((t - t.mean()) ** 2).sum())
    return {
        "md5": digest(path, "md5"), "md5_matches_figshare": digest(path, "md5") == GRAPE_MD5,
        "patients": int(base.subject.nunique()), "eyes": len(base), "visit_rows": len(follow),
        "patients_with_two_eyes": int((base.subject.value_counts() == 2).sum()),
        "duplicate_eye_visit_rows": int(follow.duplicated(key + ["visit"]).sum()),
        "eyes_unmatched_between_sheets": int((merged._merge != "both").sum()),
        "total_visits_disagrees_with_rows": int((merged.total_visits != merged.visits).sum()),
        "visit_1_is_year_0": bool((per_eye["first"] == 0).all()),
        "non_monotone_visit_times": int((~per_eye.monotone).sum()),
        "visit_1_vf_identical_to_baseline_rows": int(same_vf.all(axis=1).sum()),
        "visits_per_eye": counts(per_eye.visits), "visits_per_eye_summary": describe(per_eye.visits),
        "follow_up_years": describe(per_eye["last"]), "gap_years": describe(gaps),
        "eyes_followed_at_least_years": {str(y): int((per_eye["last"] >= y).sum()) for y in (1, 2, 3, 4, 5)},
        "age": describe(base.drop_duplicates("subject").age),
        "patients_with_conflicting_age_or_sex": int((base.groupby("subject")[["age", "sex"]].nunique() > 1).any(axis=1).sum()),
        "sex_patients": counts(base.drop_duplicates("subject").sex),
        "category_eyes": counts(base.category),
        "category_patients": counts(base.drop_duplicates("subject").category),
        "missing_baseline": {c: int(base[c].isna().sum()) for c in base.columns if c not in vf and base[c].isna().any()},
        "missing_follow_up": {c: int(follow[c].isna().sum()) for c in follow.columns if c not in vf and follow[c].isna().any()},
        "rnfl_columns_in_follow_up": [c for c in follow.columns if "rnfl" in c],
        "missing_iop_at_later_visits": int(follow.loc[follow.visit > 1, "iop"].isna().sum()),
        "photos_at_later_visits": int(follow.loc[follow.visit > 1, "cfp"].notna().sum()),
        "later_visits": int((follow.visit > 1).sum()),
        "vf_missing_cells": int(values.isna().sum().sum()),
        "vf_value_range": [float(np.nanmin(values)), float(np.nanmax(values))],
        "vf_columns_always_minus_1": [c for c in vf if (values[c] == -1).all()],
        "vf_share_minus_1_excluding_those": round(float((values.drop(columns=[c for c in vf if (values[c] == -1).all()]) == -1).mean().mean()), 4),
        "iop": describe(base.iop), "cct": describe(base.cct), "rnfl_mean": describe(base.rnfl_mean),
        "patients_with_rnfl": int(base[base.rnfl_mean.notna()].subject.nunique()),
        "eyes_rnfl_mean_at_or_below": {"57": int((base.rnfl_mean <= 57).sum()), "60": int((base.rnfl_mean <= 60).sum())},
        "label_positive_eyes": {c: int(base[c].sum()) for c in labels},
        "label_positive_patients": {c: int(patients[c].sum()) for c in labels},
        "eyes_with_rnfl_and_label_positive": {c: int(base.loc[base.rnfl_mean.notna(), c].sum()) for c in labels},
        "label_positive_eyes_with_3_visits": {c: int(base.loc[base.total_visits == 3, c].sum()) for c in labels},
        "slope_se_per_unit_residual_sd": describe(1 / np.sqrt(sxx)),
        "devices": counts(follow.device),
        "eyes_photographed_on_more_than_one_camera": int((follow.dropna(subset=["device"]).groupby(key).device.nunique() > 1).sum()),
    }


def audit_harvard(path):
    d = pd.read_csv(path)
    labels = [c for c in d.columns if c.startswith("progression.")]
    lab = d[d[labels].notna().any(axis=1)]
    return {
        "sha256": digest(path, "sha256"), "rows": len(d), "unique_files": int(d.filename.nunique()),
        "columns": [c for c in d.columns if not c.startswith("td")], "td_columns": sum(c.startswith("td") for c in d.columns),
        "has_visit_or_date_column": any(w in c.lower() for c in d.columns for w in ("visit", "date", "time", "follow")),
        "has_laterality_column": any(w in c.lower() for c in d.columns for w in ("eye", "lateral")),
        "missing": {c: int(n) for c, n in d.isna().sum().items() if n and not c.startswith("td")},
        "missing_td_cells": int(d[[c for c in d.columns if c.startswith("td")]].isna().sum().sum()),
        "glaucoma": counts(d.glaucoma), "gender": counts(d.gender), "race": counts(d.race), "hispanic": counts(d.hispanic),
        "age": describe(d.age), "md": describe(d.md),
        "detection_split": counts(d.glaucoma_detection_use), "progression_split": counts(d.progression_forecasting_use),
        "labelled_rows": len(lab), "label_positive": {c: int(lab[c].sum()) for c in labels},
        "labelled_rows_without_glaucoma": int((lab.glaucoma == 0).sum()),
        "label_positive_with_glaucoma": {c: int(lab.loc[lab.glaucoma == 1, c].sum()) for c in labels},
        "label_positive_by_split": {s: {c: int(g[c].sum()) for c in labels} for s, g in lab.groupby("progression_forecasting_use")},
    }


def audit_uwhvf(folder):
    folder = Path(folder)
    s = pd.read_csv(folder / "CSV" / "Series_Summary.csv")
    v = pd.read_csv(folder / "CSV" / "VF_Data.csv", usecols=["PatID", "Eye", "Gender", "FieldN", "Age", "Time_from_Baseline", "MTD"])
    enough = {f"n_ge_{n}_and_years_ge_{y}": {"eyes": int(k.sum()), "patients": int(s[k].PatID.nunique())}
              for n, y in ((2, 0), (3, 1), (5, 2), (5, 5), (8, 5), (10, 5))
              for k in [(s.N_fields >= n) & (s.Follow_up_length >= y)]}
    abnormal = (s.Baseline_MTD <= -2) & (s.N_fields >= 5) & (s.Follow_up_length >= 2)
    return {
        "patients": int(v.PatID.nunique()), "eyes": int(v.groupby(["PatID", "Eye"]).ngroups), "fields": len(v),
        "columns_series": list(s.columns)[:4] + ["..."], "has_diagnosis_column": False,
        "sex_patients": counts(v.drop_duplicates("PatID").Gender.fillna("missing")),
        "fields_per_eye": describe(s.N_fields), "follow_up_years_all_eyes": describe(s.Follow_up_length),
        "eyes_with_one_field": int((s.N_fields == 1).sum()), "subsets": enough,
        "subset_baseline_mtd_le_minus2_n_ge_5_years_ge_2": {"eyes": int(abnormal.sum()), "patients": int(s[abnormal].PatID.nunique())},
        "baseline_age": describe(s.Baseline_Age), "baseline_mtd": describe(s.Baseline_MTD),
        "missing_mtd": int(v.MTD.isna().sum()),
        "duplicate_eye_time_rows": int(v.duplicated(["PatID", "Eye", "Time_from_Baseline"]).sum()),
    }


def candidate_cohorts(folder):
    """Sizes of the cohorts proposed in docs/STATISTICAL_ANALYSIS_PLAN.md. Uses visit
    times, age and baseline damage only; no change over time is computed."""
    v = pd.read_csv(Path(folder) / "CSV" / "VF_Data.csv", usecols=["PatID", "Eye", "Age", "Time_from_Baseline", "MTD"])
    v = v.sort_values(["PatID", "Eye", "Time_from_Baseline"])
    out = {}
    eyes = []
    for (patient, eye), g in v.groupby(["PatID", "Eye"]):
        t = g.Time_from_Baseline.to_numpy()
        eyes.append((patient, eye, g.Age.iloc[0], g.MTD.iloc[:2].mean(), len(t), t))
    adults = [e for e in eyes if e[2] >= 18 and e[4] >= 3]
    damaged = [e for e in adults if e[3] <= -2]

    def size(chosen):
        return {"eyes": len(chosen), "patients": len({e[0] for e in chosen})}

    out["adults_3_fields"] = size(adults)
    out["adults_3_fields_mean_first_two_mtd_le_minus2"] = size(damaged)
    out["rate_cohort_3_fields_1_year"] = size([e for e in damaged if e[5][-1] - e[5][0] >= 1])
    for k in (3, 4, 5):
        out[f"forecast_cohort_{k}_fields_history_1_year_target_1_to_3_years_later"] = size(
            [e for e in damaged if e[4] > k and e[5][k - 1] - e[5][0] >= 1
             and any(1 <= t - e[5][k - 1] <= 3 for t in e[5][k:])])
    out["risk_cohort_2_baseline_fields_then_4_fields_over_2_years"] = size(
        [e for e in damaged if e[4] >= 6 and e[5][-1] - e[5][2] >= 2])
    return out


def audit_lei(folder):
    folder = Path(folder) / "LEI_SFD1"
    out = {}
    for f in sorted(folder.glob("*.csv")):
        d = pd.read_csv(f)
        out[f.name] = {"rows": len(d), "columns": len(d.columns), "names": [c for c in d.columns if not c.startswith(("vf.", "td."))][:14]}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=Path("data/raw"))
    raw = ap.parse_args().raw
    result = {
        "grape": audit_grape(raw / "grape" / "VF and clinical information.xlsx"),
        "harvard_gdp": audit_harvard(raw / "harvard_gdp" / "data_summary.csv"),
        "uwhvf": audit_uwhvf(raw / "uwhvf"),
        "uwhvf_candidate_cohorts": candidate_cohorts(raw / "uwhvf"),
        "lei_sfd": audit_lei(raw / "lei_sfd"),
    }
    target = Path(__file__).parent / "results" / "dataset_audit.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1, default=str))
