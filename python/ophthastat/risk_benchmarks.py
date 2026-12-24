"""Benchmarks of Phase 5: training mean, ridge, gradient boosting and logistic regression.

Everything that is learned (scaling, penalty, trees, prevalence, cut-offs) comes from training
patients. ``cross_validate`` blanks the outcomes of a held-out fold before any model sees it.
"""

from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

SHORT = ["age", "mtd", "psd"]


class LeakError(ValueError):
    """A held-out patient or outcome would have reached a model."""


def patient_weights(patients) -> np.ndarray:
    """One over the number of eyes, so each patient counts once."""
    p = pd.Series(np.asarray(patients))
    return (1 / p.map(p.value_counts())).to_numpy(float)


def balanced_folds(patients, folds: int, rng) -> np.ndarray:
    """A fold per row; all rows of a patient share it."""
    names, index = np.unique(np.asarray(patients), return_inverse=True)
    return (rng.permutation(len(names)) % folds)[index]


def expand(x: np.ndarray) -> np.ndarray:
    """Age, MTD, PSD, their squares and their products."""
    a, m, p = x.T
    return np.column_stack([x, a * a, m * m, p * p, a * m, a * p, m * p])


def ridge_paths(x, y, w, new, penalties) -> np.ndarray:
    """Predictions for ``new``, one column per penalty. Centre and scale come from the training rows."""
    w = w / w.sum()
    centre = w @ x
    scale = np.sqrt(w @ (x - centre) ** 2)
    z, target = (x - centre) / scale, y - w @ y
    values, vectors = np.linalg.eigh((z * w[:, None]).T @ z)
    projected = vectors.T @ (z.T @ (w * target))
    beta = vectors @ (projected[:, None] / (values[:, None] + np.asarray(penalties) / len(y)))
    return w @ y + ((new - centre) / scale) @ beta


def boosting_paths(x, y, w, new, leaves, rule) -> np.ndarray:
    """Predictions for ``new``, one column per number of trees. Zero trees is the training mean."""
    trees = rule["trees"]
    model = HistGradientBoostingRegressor(
        learning_rate=rule["learning_rate"],
        max_iter=max(trees),
        max_leaf_nodes=leaves,
        min_samples_leaf=rule["minimum_leaf"],
        l2_regularization=rule["l2"],
        early_stopping=False,
        random_state=rule["seed"],
    ).fit(x, y, sample_weight=w)
    wanted, out = set(trees), {0: np.full(len(new), np.average(y, weights=w))}
    for i, p in enumerate(model.staged_predict(new), start=1):
        if i in wanted:
            out[i] = p
    return np.column_stack([out[k] for k in trees])


def tuned(kind: str, x, y, w, patients, new, settings, rng) -> dict:
    """Choose the setting on inner patient folds, then refit on all training rows."""
    rule = settings["benchmarks"][kind]
    if kind == "ridge":
        x, new = expand(x), expand(new)
        grid = [{"penalty": p} for p in rule["penalties"]]

        def paths(a, b, c, d):
            return ridge_paths(a, b, c, d, rule["penalties"])
    else:
        grid = [{"leaves": k, "trees": t} for k in rule["leaves"] for t in rule["trees"]]

        def paths(a, b, c, d):
            return np.column_stack([boosting_paths(a, b, c, d, k, rule) for k in rule["leaves"]])

    inner = balanced_folds(patients, settings["inner_folds"]["folds"], rng)
    out_of_fold = np.empty((len(y), len(grid)))
    for f in np.unique(inner):
        held = inner == f
        out_of_fold[held] = paths(x[~held], y[~held], w[~held], x[held])
    loss = w @ (out_of_fold - y[:, None]) ** 2 / w.sum()
    best = int(np.argmin(loss))
    return {
        "mean": paths(x, y, w, new)[:, best],
        "sd": np.sqrt(loss[best]),
        "training": out_of_fold[:, best],  # predictions of training patients by models that did not see them
        "choice": grid[best],
    }


def logistic(x, event, w, new) -> np.ndarray:
    """Weighted logistic regression by Newton's method, without a penalty."""
    design, beta = np.column_stack([np.ones(len(x)), x]), np.zeros(x.shape[1] + 1)
    for _ in range(100):
        p = expit(design @ beta)
        information = (design * (w * p * (1 - p))[:, None]).T @ design
        step = np.linalg.solve(information, design.T @ (w * (event - p)))
        beta = beta + step * min(1, 5 / np.abs(step).max())
        if np.abs(step).max() < 1e-9:
            return expit(np.column_stack([np.ones(len(new)), new]) @ beta)
    raise ArithmeticError("the logistic regression did not converge")


def riskiest(risk, w, share: float) -> float:
    """The risk that the riskiest ``share`` of training patients reach, counted by weight."""
    order = np.argsort(-np.asarray(risk))
    reached = np.cumsum(w[order]) / w.sum()
    return float(np.asarray(risk)[order][np.searchsorted(reached, share - 1e-12)])


def fold_benchmarks(train: pd.DataFrame, held: pd.DataFrame, settings, seed, kinds) -> tuple[list, list]:
    if set(train.patient_id) & set(held.patient_id):
        raise LeakError("a patient is in both training and validation")
    if held[["y", "fast"]].notna().any().any():
        raise LeakError("held-out outcomes must be blank")
    x, y, w = train[SHORT].to_numpy(float), train.y.to_numpy(float), patient_weights(train.patient_id)
    event, new = train.fast.to_numpy(bool), held[SHORT].to_numpy(float)
    line, share = settings["outcome"]["fast_db_per_year"], settings["classification"]["training_quantile"]
    prevalence = np.average(event, weights=w)
    rows, choices = [], []

    def add(model, mean=np.nan, sd=np.nan, risk=np.nan, cut=np.nan):
        rows.append(held[["patient_id", "eye_id"]].assign(model=model, mean=mean, sd=sd, risk=risk, cut=cut))

    spread = np.sqrt(np.average((y - np.average(y, weights=w)) ** 2, weights=w))
    add("training_mean", np.average(y, weights=w), spread, prevalence)
    add("training_mean_of_eyes", y.mean(), y.std(), event.mean())
    for k, kind in enumerate(kinds):
        fit = tuned(kind, x, y, w, train.patient_id, new, settings, np.random.default_rng([*seed, k]))
        risk = stats.norm.cdf((line - fit["mean"]) / fit["sd"])
        cut = riskiest(stats.norm.cdf((line - fit["training"]) / fit["sd"]), w, share)
        add(kind, fit["mean"], fit["sd"], risk, cut)
        choices.append({"model": kind, **fit["choice"]})
    for name, columns in (("logistic", [0, 1, 2]), ("logistic_severity", [1])):
        if event.any() and not event.all():
            own = logistic(x[:, columns], event, w, x[:, columns])
            add(name, risk=logistic(x[:, columns], event, w, new[:, columns]), cut=riskiest(own, w, share))
        else:  # nothing to learn from
            add(name, risk=prevalence, cut=np.inf)
    return rows, choices


def cross_validate(
    d: pd.DataFrame, settings, kinds=("ridge", "boosting")
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every eye predicted by models trained on the other folds."""
    if d.groupby("patient_id").fold.nunique().max() != 1:
        raise LeakError("a patient is in more than one fold")
    run, rows, choices = str(d.run.iloc[0]), [], []
    for fold in sorted(d.fold.unique()):
        held = d[d.fold == fold].assign(y=np.nan, fast=np.nan)
        seed = [settings["inner_folds"]["seed"], int(fold)]
        found, chosen = fold_benchmarks(d[d.fold != fold], held, settings, seed, kinds)
        rows += [r.assign(fold=fold) for r in found]
        choices += [c | {"fold": fold} for c in chosen]
    return (
        pd.concat(rows, ignore_index=True).assign(run=run),
        pd.DataFrame(choices).assign(run=run),
    )


def _one(job):
    with threadpool_limits(1):  # the data sets already run side by side
        return cross_validate(*job)


def many(sets, settings, kinds=("ridge", "boosting"), workers=None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """``cross_validate`` for several data sets at once. The number of workers changes no result."""
    jobs = [(d, settings, kinds) for d in sets]
    if workers == 1 or len(jobs) == 1:
        done = [_one(j) for j in jobs]
    else:
        with ProcessPoolExecutor(workers, get_context("spawn")) as pool:
            done = list(pool.map(_one, jobs))
    return tuple(pd.concat(parts, ignore_index=True) for parts in zip(*done, strict=True))
