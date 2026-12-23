"""Checks of the simulator: settings recovered, closed forms, published designs, wrong methods."""

import numpy as np
import pandas as pd
from scipy import optimize, stats

from . import trial_analysis as analysis
from . import trial_data as data
from . import trial_theory as theory

Z975 = stats.norm.ppf(0.975)


def _streams(seed, label, per_arm, replicates):
    return [data.stream(seed, "validation", label, per_arm, r) for r in range(replicates)]


def _row(scenario, quantity, setting, found, mcse):
    return {"scenario": scenario, "quantity": quantity, "setting": setting, "found": found, "mcse": mcse,
            "within_3_mcse": bool(abs(found - setting) <= 3 * mcse + 1e-12)}  # fmt: skip


def _mean(x):
    x = np.asarray(x, float).ravel()
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))


def recovery(settings, seed, per_arm=2000, replicates=60) -> pd.DataFrame:
    """Does the generated data have the properties that were asked for?"""
    rows = []

    def make(name, spec=None):
        spec = spec or data.resolve(settings, name)
        return spec, data.simulate(spec, per_arm, _streams(seed, f"recovery {name}", per_arm, replicates))

    for name in ("base", "slopes_gaussian", "slopes_loggamma", "slopes_cv_050", "slopes_cv_125", "uwhvf"):
        spec, trial = make(name)
        slopes, mean = trial.true_slope, spec["slopes"]["mean"]
        sd = np.sqrt(theory.slope_variance(spec))
        rows.append(_row(name, "mean true slope (dB/year)", mean, *_mean(slopes)))
        squares, se = _mean((slopes - mean) ** 2)
        rows.append(_row(name, "SD of true slopes (dB/year)", sd, np.sqrt(squares), se / (2 * sd)))
        change = trial.y[:, :, 0, -1] - trial.y[:, :, 0, 0]
        by_arm = change[:, per_arm:].mean(1) - change[:, :per_arm].mean(1)
        truth = data.true_difference(spec) * max(spec["times"])
        rows.append(_row(name, "extra MD kept at the last visit, treated arm (dB)", truth, *_mean(by_arm)))
    spec, trial = make("base")
    worse = (trial.baseline < -6.44).astype(float)
    rows.append(_row("base", "share with baseline MD below -6.44 dB", 0.5, *_mean(worse)))
    for name in ("base", "noise_severity", "noise_heavy", "noise_serial", "combined_adverse"):
        spec = data.without_effect(data.resolve(settings, name))
        spec["slopes"] = {"shape": "gaussian", "mean": 0.0, "sd": 0.0}
        spec["missing"] = {"dropout": 0.0}
        spec, trial = make(name, spec)
        noise = trial.y - trial.baseline[..., None]
        value, se = _mean((noise**2).mean(-1))
        sd = spec["noise"]["sd"]
        rows.append(_row(name, "noise SD (dB)", sd, np.sqrt(value), se / (2 * sd)))
        if name == "noise_severity":
            for low, high in ((-6, -3), (-12, -6), (-18, -12)):
                inside = (trial.baseline > low) & (trial.baseline <= high)
                wanted = np.sqrt(np.mean(data.noise_sd(trial.baseline[inside], spec) ** 2))
                value, se = _mean((noise[inside] ** 2).mean(-1))
                rows.append(_row(name, f"noise SD at true MD {low} to {high} dB", wanted, np.sqrt(value),
                                 se / (2 * wanted)))  # fmt: skip
        if name == "noise_serial":
            product, se = _mean(noise[..., 0] * noise[..., 4])
            wanted = sd**2 * spec["noise"]["serial_share"] * np.exp(-1 / spec["noise"]["serial_years"])
            rows.append(_row(name, "noise covariance one year apart (dB^2)", wanted, product, se))
    spec = data.without_effect(data.resolve(settings, "two_eyes_visit"))
    spec["slopes"], spec["missing"] = {"shape": "gaussian", "mean": 0.0, "sd": 0.0}, {"dropout": 0.0}
    spec, trial = make("two_eyes_visit", spec)
    noise = trial.y - trial.baseline[..., None]
    product, se = _mean((noise[:, :, 0] * noise[:, :, 1]).mean(-1))
    rows.append(_row("two_eyes_visit", "same-day noise covariance of the two eyes (dB^2)",
                     spec["noise"]["visit_share"] * spec["noise"]["sd"] ** 2, product, se))  # fmt: skip
    for name, wanted in (("two_eyes_050", 0.50), ("two_eyes_085", 0.848)):
        spec, trial = make(name)
        mean, sd = spec["slopes"]["mean"], np.sqrt(theory.slope_variance(spec))
        standard = (trial.true_slope - mean) / sd
        rows.append(_row(name, "correlation of the two eyes' true slopes", wanted,
                         *_mean(standard[..., 0] * standard[..., 1])))  # fmt: skip
    for name in (
        "base",
        "missing_random_20",
        "missing_observed_20",
        "missing_latent_10",
        "missing_latent_20",
    ):
        spec, trial = make(name)
        gone = ~trial.seen[:, :per_arm, -1]
        rows.append(
            _row(name, "dropout by the last visit, control arm", spec["missing"]["dropout"], *_mean(gone))
        )
    return pd.DataFrame(rows)


def slope_checks(seed, noise_sd=0.94, replicates=200000) -> pd.DataFrame:
    """Expected value and variance of a least-squares slope on regular and irregular visits."""
    rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(6, 1)))
    rows = []
    for name, t in {
        "9 even": np.linspace(0, 2, 9),
        "9 clustered": np.array([0, 0, 0, 0.5, 1, 1.5, 2, 2, 2]),
        "irregular": np.array([0, 0.1, 0.45, 1.3, 1.35, 2.2]),
        "3 exams": np.array([0, 0.2, 1.1]),
    }.items():
        y = -6 - 0.5 * t + noise_sd * rng.standard_normal((1, replicates, len(t)))
        slope, _ = analysis.patient_slopes(analysis.sums(t, y, np.ones(y.shape, bool)))
        wanted = noise_sd**2 / theory.sxx(t)
        rows.append(_row(name, "expected slope", -0.5, *_mean(slope)))
        rows.append(_row(name, "sampling variance", wanted, *_mean((slope + 0.5) ** 2)))
    return pd.DataFrame(rows)


def known_sizes() -> pd.DataFrame:
    """Textbook sample sizes for a two-sided t-test at 5% (Cohen 1988, table 2.4.1)."""
    rows = []
    for effect, power, printed in ((0.2, 0.80, 393), (0.5, 0.80, 64), (0.8, 0.80, 26), (0.5, 0.90, 85)):
        size = int(np.ceil(theory.per_arm_for_power(effect, 1, power)))
        rows.append({"standardised_difference": effect, "power": power, "published_per_arm": printed,
                     "computed_per_arm": size, "agrees_within_1": abs(size - printed) <= 1})  # fmt: skip
    return pd.DataFrame(rows)


# Simulated against closed-form power, in the case where the formula is exact: Gaussian slopes and
# noise, complete exams. Exponential slopes are shown too; there the formula is an approximation.
CLOSED_FORM = [
    (scenario, schedule, noise, per_arm)
    for scenario in ("slopes_gaussian", "base")
    for schedule, noise, per_arm in (
        ("even_9_24", 0.94, 100), ("even_9_24", 0.94, 200), ("even_9_24", 0.94, 400), ("even_9_24", 0.94, 600),
        ("clustered_9_24", 0.94, 400), ("even_5_24", 0.94, 400), ("even_9_18", 0.94, 400),
        ("even_9_24", 1.5, 400), ("even_9_24", 1.97, 800), ("clustered_9_24", 1.97, 800),
        ("ukgts_16_24", 0.94, 400), ("annual_3_24", 0.94, 400),
    )
]  # fmt: skip


def closed_form_spec(settings, scenario, schedule, noise):
    spec = data.resolve(settings, scenario)
    spec["noise"]["sd"], spec["missing"] = noise, {"dropout": 0.0}
    spec["times"] = [float(t) for t in settings["schedules"][schedule]]
    spec["name"] = f"closed form {scenario} {schedule} {noise}"
    return spec


def closed_form_block(settings, seed, case, first, count):
    scenario, schedule, noise, per_arm = CLOSED_FORM[case]
    spec = closed_form_spec(settings, scenario, schedule, noise)
    streams = [data.stream(seed, "validation", spec["name"], per_arm, r) for r in range(first, first + count)]
    trial = data.simulate(spec, per_arm, streams)
    y = trial.y[:, :, 0]
    fits = {"two_stage": analysis.two_stage(trial.t, y, trial.seen),
            "mixed": analysis.mixed_model(trial.t, y, trial.seen)}  # fmt: skip
    return [{"case": case, "method": m, "rejected": int((f.p < 0.05).sum()), "replicates": count,
             "failed": int(f.failed.sum())} for m, f in fits.items()]  # fmt: skip


def closed_form_table(settings, blocks) -> pd.DataFrame:
    d = pd.DataFrame(blocks).groupby(["case", "method"], as_index=False).sum()
    rows = []
    for r in d.itertuples():
        scenario, schedule, noise, per_arm = CLOSED_FORM[r.case]
        spec = closed_form_spec(settings, scenario, schedule, noise)
        sd = np.sqrt(theory.average_arm_variance(spec) + noise**2 / theory.sxx(spec["times"]))
        wanted = theory.t_test_power(data.true_difference(spec), sd, per_arm)
        found = r.rejected / r.replicates
        mcse = np.sqrt(wanted * (1 - wanted) / r.replicates)
        rows.append({"slopes": spec["slopes"]["shape"], "formula_exact": scenario == "slopes_gaussian",
                     "schedule": schedule, "noise_sd": noise, "per_arm": per_arm, "method": r.method,
                     "replicates": r.replicates, "closed_form_power": wanted, "simulated_power": found,
                     "mcse": mcse, "difference_in_mcse": (found - wanted) / mcse,
                     "within_3_mcse": abs(found - wanted) <= 3 * mcse, "failed_fits": r.failed})  # fmt: skip
    return pd.DataFrame(rows)


# Published design -------------------------------------------------------------------------------


def _proudfoot_variance(part, times, eyes=2):
    return (part["slope_variance"] + part["error_variance"] / theory.sxx(times)) / eyes


def proudfoot_cases(settings) -> list[dict]:
    p = settings["proudfoot"]
    cases = []
    for c in p["detectable"]:
        times = np.linspace(0, c["months"] / 12, c["visits"])
        found = theory.detectable_difference(_proudfoot_variance(p[c["endpoint"]], times), c["per_arm"], 0.8)
        cases.append(c | {"kind": "detectable difference", "power": 0.8, "published": c["difference"],
                          "closed_form": found})  # fmt: skip
    times = np.linspace(0, 2, 9)
    for c in p["sizes"]:
        found = theory.per_arm_normal(_proudfoot_variance(p["md"], times), c["difference"], 0.9)
        cases.append(c | {"kind": "patients per arm", "endpoint": "md", "visits": 9, "months": 24, "power": 0.9,
                          "published": c["per_arm"], "closed_form": found})  # fmt: skip
    return cases


def proudfoot_block(settings, seed, case, first, count):
    """Simulated power at the published design, with the paper's full covariance structure."""
    c = proudfoot_cases(settings)[case]
    part = settings["proudfoot"][c["endpoint"]]
    t, n = np.linspace(0, c["months"] / 12, c["visits"]), c["per_arm"]
    root = np.linalg.cholesky([[part["intercept_variance"], part["covariance"]],
                               [part["covariance"], part["slope_variance"]]])  # fmt: skip
    y = np.empty((count, 2 * n, len(t)))
    for i in range(count):
        rng = data.stream(seed, "validation", f"proudfoot {case}", n, first + i)
        eye = rng.standard_normal((2 * n, 2, 2)) @ root.T
        patient = np.sqrt(part["patient_variance"]) * rng.standard_normal((2 * n, 1, 1))
        noise = np.sqrt(part["error_variance"]) * rng.standard_normal((2 * n, 2, len(t)))
        slope = eye[..., 1:] + c["difference"] * (np.arange(2 * n) >= n)[:, None, None]
        y[i] = (patient + eye[..., :1] + slope * t + noise).mean(1)
    fit = analysis.two_stage(t, y, np.ones(y.shape, bool))
    return {"case": case, "rejected": int((fit.p < 0.05).sum()), "replicates": count}


def proudfoot_table(settings, blocks) -> pd.DataFrame:
    done = pd.DataFrame(blocks).groupby("case").sum()
    rows = []
    for i, c in enumerate(proudfoot_cases(settings)):
        power = done.rejected[i] / done.replicates[i]
        is_size = c["kind"] == "patients per arm"
        digits = 0 if is_size else 2
        rows.append({
            "endpoint": c["endpoint"], "what": c["kind"], "visits": c["visits"], "months": c["months"],
            "per_arm": c["per_arm"], "difference_per_year": c["difference"], "published": c["published"],
            "closed_form": c["closed_form"],
            "agrees_after_rounding": round(c["closed_form"], digits) == c["published"],
            "relative_difference": c["closed_form"] / c["published"] - 1,
            "intended_power": c["power"], "simulated_power_at_published_design": power,
            "mcse": np.sqrt(power * (1 - power) / done.replicates[i]), "replicates": int(done.replicates[i]),
        })  # fmt: skip
    return pd.DataFrame(rows)


def registry_table(settings) -> pd.DataFrame:
    """The nicotinamide trial's 180 per group, bracketed because one input is not published."""
    r = settings["registry_design"]
    rows = []
    for tests in r["tests_per_visit"]:
        one = r["slope_sd"] ** 2 + r["noise_sd"] ** 2 / theory.sxx(np.repeat(r["visits"], tests))
        average = r["one_eye_share"] + (1 - r["one_eye_share"]) * (1 + r["eye_correlation"]) / 2
        size = theory.per_arm_normal(one * average, r["difference"], 0.8)
        rows.append({"assumed_tests_per_visit": tests, "computed_per_arm": size,
                     "published_per_arm": r["published_per_arm"]})  # fmt: skip
    return pd.DataFrame(rows)


def combined_table(settings) -> pd.DataFrame:
    """Do published single-endpoint sizes predict the published combined size?"""
    rows = []
    for c in settings["combined_endpoint_papers"]:
        rule = "hochberg" if c["paper"].startswith("Wu") else "either_half_alpha"
        reach = Z975 + stats.norm.ppf(c["power"])
        for correlation in (0.0, 0.25, 0.5, 0.75):

            def gap(n, c=c, reach=reach, correlation=correlation, rule=rule):
                shifts = [reach * np.sqrt(n / c[k]) for k in ("md", "rnfl")]
                return theory.combined_power(*shifts, correlation)[rule] - c["power"]

            size = optimize.brentq(gap, 5, 2000)
            rows.append({"paper": c["paper"], "doi": c["doi"], "effect": c["effect"], "power": c["power"],
                         "rule": rule, "md": c["md"], "rnfl": c["rnfl"], "published_combined": c["combined"],
                         "published_saving_over_md": 1 - c["combined"] / c["md"],
                         "assumed_correlation_of_tests": correlation, "predicted_combined": size,
                         "predicted_saving_over_md": 1 - size / c["md"]})  # fmt: skip
    return pd.DataFrame(rows)


def matched_block(settings, seed, schedule, noise, matched, effect, per_arm, count):
    """Two-stage analysis when the same eyes are, or are not, simulated in both arms."""
    spec = data.resolve(settings, "base")
    error = noise / np.sqrt(theory.sxx(settings["schedules"][schedule]))
    label = f"matched {schedule} {noise} {matched} {effect}"
    rejected = 0
    for r in range(count):
        rng = data.stream(seed, "validation", label, per_arm, r)
        slopes = data.slopes_from_normal(rng.standard_normal((2, per_arm)), spec)
        if matched:
            slopes[1] = slopes[0]
        slopes[1] = slopes[1] * (1 - effect)
        seen = slopes + error * rng.standard_normal((2, per_arm))
        rejected += stats.ttest_ind(seen[1], seen[0], equal_var=False).pvalue < 0.05
    return rejected


def matched_table(settings, seed, count) -> pd.DataFrame:
    """Type I error and power at the size that independent arms need for 90% power."""
    rows, m = [], settings["matched_arms"]
    base = data.resolve(settings, "base")
    slope_var, gap = theory.slope_variance(base), data.true_difference(base)
    for schedule in m["schedules"]:
        for noise in m["noise_sd"]:
            error_var = noise**2 / theory.sxx(settings["schedules"][schedule])
            # Matched arms: the test still uses the full variance, but the difference varies less.
            between = slope_var * 0.3**2 + 2 * error_var
            reported = slope_var * (1 + 0.7**2) + 2 * error_var
            size = int(np.ceil(theory.per_arm_for_power(gap, np.sqrt(reported / 2), 0.9)))
            matched_size = (Z975 * np.sqrt(reported) + stats.norm.ppf(0.9) * np.sqrt(between)) ** 2 / gap**2
            for matched in (False, True):
                rates = [matched_block(settings, seed, schedule, noise, matched, e, size, count) / count
                         for e in (0.0, 0.3)]  # fmt: skip
                rows.append({"schedule": schedule, "noise_sd": noise, "same_eyes_in_both_arms": matched,
                             "per_arm": size, "type_i_error": rates[0], "power_at_30_percent": rates[1],
                             "per_arm_for_90_percent": matched_size if matched else size,
                             "replicates": count})  # fmt: skip
    return pd.DataFrame(rows)


# Mixed model against lme4 -----------------------------------------------------------------------

REFERENCE = ["base", "missing_none", "missing_random_20", "missing_intermittent", "visits_windows",
             "uwhvf_annual", "visits_clustered_9_24", "combined_adverse"]  # fmt: skip


def reference_data(settings, seed, datasets) -> pd.DataFrame:
    """Synthetic trials written out for R. The yearly design gives several fits on the boundary."""
    frames = []
    for i in range(datasets):
        name = REFERENCE[i % len(REFERENCE)]
        per_arm = 60 if i % 2 else 150
        spec = data.resolve(settings, name)
        trial = data.simulate(
            spec, per_arm, [data.stream(seed, "validation", f"reference {name}", per_arm, i)]
        )
        t = np.broadcast_to(trial.t, trial.seen.shape)[0]
        patient, exam = np.nonzero(trial.seen[0])
        frames.append(pd.DataFrame({"dataset": i, "scenario": name, "patient": patient,
                                    "treated": (patient >= per_arm).astype(int), "t": t[patient, exam],
                                    "y": trial.y[0, patient, 0, exam]}))  # fmt: skip
    return pd.concat(frames, ignore_index=True)


def fit_frame(d: pd.DataFrame) -> analysis.Fit:
    """The batched routine on one written-out data set."""
    patients = int(d.patient.max()) + 1
    exam = d.groupby("patient").cumcount().to_numpy()
    shape = (1, patients, int(exam.max()) + 1)
    t, y, seen = np.zeros(shape), np.zeros(shape), np.zeros(shape, bool)
    t[0, d.patient, exam], y[0, d.patient, exam], seen[0, d.patient, exam] = d.t, d.y, True
    return analysis.mixed_model(t, y, seen)
