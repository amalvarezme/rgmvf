"""Runner for the real agro datasets under the approved protocol (sections-restructure/06-methods.md).

usage:
  python real.py lr     [--datasets ...] [--arms ...]           # learning-rate search, writes <out>/lr.json
  python real.py main   [--datasets ...] [--arms ...] [--regimes ...] [--seeds ...] [--folds ...]
  python real.py shift  [--datasets ...] [--arms ...] [--seeds ...]
  python real.py dev    [--datasets ...] [--arms ...]           # development split inside the training fold (seed 42)
  python real.py probe                                           # timing probe: forage, seed 42, fold 0, aug, all arms
  python real.py ablation [--datasets ...] [--arms ...] [--seeds ...] [--folds ...] --lr-file results_real_v4/lr.json
                                                                 # E-A1 (protocol v02, 7A): regime aug, every condition

Data come from datasets/<slug>/prepared (table and views.json) and datasets/<slug>/splits.json (grouped folds per
seed). Standardization and imputation are fitted on the training fold; a missing value becomes the training mean
(0 after standardization). No arm receives the missingness mask except the masked ablation, which infers it from
an all-zero view. The inner validation split (20 % of the training fold, by group) drives early stopping and the
learning-rate search; outer test folds are never used for either.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit

from explain import deletion_gap, view_shapley
from run import ece, flip_labels, train_hgb, train_torch
from toy import corrupt

DATASETS = {  # slug -> column holding the unit left out by the shift split (H4)
    "forage-grasses-drought": "date",
    "wheat-breeding-multimodal": "site",
    "cimmyt-wheat-genomics-phenomics": "section",
}
ARMS = ["concat", "late_avg", "hgb", "tmc", "qmf", "pdf", "gate", "mgcecdl", "consensus_mreg"]
ABLATIONS = ["consensus_mreg_notyp", "consensus_mreg_noagr", "consensus_mreg_nodistill", "consensus_typ_nores",
             "consensus_mreg_gce", "consensus_mreg_masked"]
# E-A1 (protocol v02, Section 7A): the arm labels the protocol uses. agreement-only and energy-only differ from rgate10
# only in the reported failure score, which enters no loss, so the ablation stage reads them from the rgate10 network
# (models.failure_scores); sensor-check has no trained model (models.SensorCheck) and is read only as a detector.
E_A1_ARMS = ["rgate10", "rgate9_vdrop", "agreement-only", "energy-only", "keep-gate-only", "conflict-factor-only",
             "sensor-check", "poe_agree"]
E_A1_DERIVED = {"agreement-only": ("rgate10", "agreement"), "energy-only": ("rgate10", "energy")}
E_A1_DETECTION_ONLY = {"agreement-only", "energy-only", "sensor-check"}
SCORE_SEED = 42  # E-A1 Figure A-d pools the out-of-fold test samples of seed 42
LRS = [3e-4, 1e-3, 3e-3]
SEEDS = [42, 123, 456, 789, 1024]
REGIMES = ["clean", "aug", "aug_ln20", "aug_ln40"]


@dataclass
class Dataset:
    slug: str
    X: np.ndarray  # raw features with NaN, columns ordered view by view
    y: np.ndarray
    groups: np.ndarray
    views: list
    view_names: list
    meta: pd.DataFrame
    assignment: dict  # seed -> {group: fold}
    K: int


def load_dataset(slug: str, root: str | Path = ".") -> Dataset:
    base = Path(root) / "datasets" / slug
    spec = json.loads((base / "prepared" / "views.json").read_text())
    splits = json.loads((base / "splits.json").read_text())
    df = pd.read_csv(Path(root) / splits["file"])
    label, group = splits["label"], splits["group"]
    df = df[df[label].notna()].reset_index(drop=True)
    cols, views, names = [], [], []
    for name, vc in spec["views"].items():
        views.append(list(range(len(cols), len(cols) + len(vc))))
        cols += vc
        names.append(name)
    y_raw = df[label]
    classes = sorted(y_raw.unique())
    y = y_raw.map({c: i for i, c in enumerate(classes)}).to_numpy(dtype=np.int64)
    groups = df[group].astype(str).to_numpy()
    assignment = {r["seed"]: {str(g): int(f) for g, f in r["assignment"].items()} for r in splits["repetitions"]}
    return Dataset(slug, df[cols].to_numpy(dtype=np.float64), y, groups, views, names, df, assignment, len(classes))


def fold_indices(ds: Dataset, seed: int, fold: int):
    f = np.array([ds.assignment[seed][g] for g in ds.groups])
    return np.where(f != fold)[0], np.where(f == fold)[0]


def inner_split(ds: Dataset, tr: np.ndarray, seed: int, share: float = 0.2):
    gss = GroupShuffleSplit(n_splits=1, test_size=share, random_state=seed)
    a, b = next(gss.split(tr, groups=ds.groups[tr]))
    return tr[a], tr[b]


def standardize(X: np.ndarray, tr: np.ndarray) -> np.ndarray:
    mu = np.nanmean(X[tr], 0)
    sd = np.nanstd(X[tr], 0)
    mu = np.where(np.isnan(mu), 0.0, mu)
    sd = np.where(~np.isfinite(sd) | (sd < 1e-8), 1.0, sd)
    Z = (X - mu) / sd
    return np.where(np.isnan(Z), 0.0, Z).astype(np.float32)


def natural_missing(X: np.ndarray, views) -> np.ndarray:
    return np.stack([np.isnan(X[:, v]).all(1) for v in views], 1)


def conditions(M: int):
    half = math.ceil(M / 2)
    ks = sorted({1, half})
    out = [("clean", 0)]
    for kind in ("gauss", "dropout", "drift"):
        out += [(kind, k) for k in ks]
    out.append(("swap", 1))
    return out


def _fit(ds, arm, Z, y, itr, iva, seed, regime, lr):
    if arm == "hgb":
        predict, epochs = train_hgb(ds.views, Z[itr], y[itr], seed, regime)
        return predict, epochs, None
    if arm.endswith("_suprel"):  # supervised, cross-fitted relevance estimator on top of the base arm (relevance.py)
        from relevance import fit_suprel
        return fit_suprel(arm[: -len("_suprel")], ds.views, ds.K, Z[itr], y[itr], Z[iva], y[iva], seed, regime, lr,
                          groups=ds.groups[itr])
    return train_torch(arm, ds.views, ds.K, Z[itr], y[itr], Z[iva], y[iva], seed, regime, lr=lr, return_val_score=True)


def _labels(ds, regime, seed, fold, itr, iva):
    y = ds.y.copy()
    if "_ln" in regime:
        rate = int(regime.split("_ln")[1]) / 100
        rng = np.random.default_rng(10_000 + 97 * seed + fold)
        y[itr] = flip_labels(y[itr], rate, ds.K, rng)
        y[iva] = flip_labels(y[iva], rate, ds.K, rng)
    return y, regime.split("_ln")[0]


def lr_job(slug, root, arm, fold, lr, seed=42):
    ds = load_dataset(slug, root)
    tr, _ = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    _, _, val = _fit(ds, arm, Z, ds.y, itr, iva, seed, "clean", lr)
    return slug, arm, fold, lr, val


def relevance_channel(predict, X, rel):
    """Protocol amendment A1: H5 reads the relevance channel of a two-channel arm; a single-channel arm reports the
    same score as its failure channel, so H5 then reads the reliability itself."""
    return predict.relevance(X) if hasattr(predict, "relevance") else rel


def score_rows(add, cond, rel, mask, k):
    """Detection rows of one per-view failure score (higher = more reliable) against a corruption mask."""
    if rel is not None and mask.any() and not mask.all():
        add(cond, "detect_auroc", 100 * roc_auc_score(mask.ravel(), -rel.ravel()))
        if k == 1:
            add(cond, "detect_top1", 100 * (rel.argmin(1) == mask.argmax(1)).mean())


def main_job(slug, root, arm, seed, fold, regime, lr, keep_rel=False, store=(), h5=True, score_dir=None):
    t0 = time.time()
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    y, regime_train = _labels(ds, regime, seed, fold, itr, iva)
    predict, epochs, _ = _fit(ds, arm, Z, y, itr, iva, seed, regime_train, lr)
    Xte, yte = Z[te], ds.y[te]  # test labels are always clean
    rows = []
    add = lambda c, m, v: rows.append((slug, seed, fold, regime, arm, c, m, float(v)))  # noqa: E731
    rng0 = 1_000_003 * seed + 1009 * fold
    scores = {}  # E-D1: per-view scores of the conditions named in `store`, with their masks (--store-scores)
    for i, (kind, k) in enumerate(conditions(len(ds.views))):
        cond = kind if kind == "clean" else f"{kind}{k}"
        Xc, mask = corrupt(Xte, yte, ds.views, kind, k, np.random.default_rng(rng0 + i))
        p, rel = predict(Xc)
        add(cond, "bacc", 100 * balanced_accuracy_score(yte, p.argmax(1)))
        add(cond, "nll", -np.log(np.clip(p[np.arange(len(yte)), yte], 1e-12, 1)).mean())
        add(cond, "ece", 100 * ece(p, yte))
        if rel is not None and mask.any():
            add(cond, "detect_auroc", 100 * roc_auc_score(mask.ravel(), -rel.ravel()))
            if k == 1:
                add(cond, "detect_top1", 100 * (rel.argmin(1) == mask.argmax(1)).mean())
        if rel is not None and (cond in store or kind in store):
            scores[f"{cond}|mask"], scores[f"{cond}|rel"] = mask, rel.astype(np.float32)
    # natural missing views: rows of the test fold with at least one view entirely missing
    nm = natural_missing(ds.X[te], ds.views)
    sub = nm.any(1)
    p, rel = predict(Xte)
    if sub.sum() >= 20 and len(np.unique(yte[sub])) > 1:
        add("natural", "bacc", 100 * balanced_accuracy_score(yte[sub], p[sub].argmax(1)))
        add("natural", "n_rows", sub.sum())
        if rel is not None and nm[sub].any() and not nm[sub].all():
            add("natural", "detect_auroc", 100 * roc_auc_score(nm[sub].ravel(), -rel[sub].ravel()))
        if rel is not None and "natural" in store:
            scores["natural|rows"], scores["natural|mask"] = np.where(sub)[0], nm[sub]
            scores["natural|rel"] = rel[sub].astype(np.float32)
    if scores and score_dir is not None:  # E-D1: one file per job, <score_dir>/<dataset>|<arm>|<regime>|<seed>|<fold>.npz
        np.savez_compressed(Path(score_dir) / f"{slug}|{arm}|{regime}|{seed}|{fold}.npz", te=te, **scores)
    extra = None
    if regime == "aug" and h5:  # H5 on the clean test fold, read on the relevance channel when the arm reports one (A1)
        proba = lambda A: predict(A)[0]  # noqa: E731
        phi = view_shapley(proba, Xte, yte, ds.views)
        rel = relevance_channel(predict, Xte, rel)
        for src, score in (("shapley", phi), ("rel", rel)):
            if score is None:
                continue
            d = deletion_gap(proba, Xte, yte, ds.views, score)
            add("clean", f"{src}_deletion_gap", 100 * d["gap"])
            add("clean", f"{src}_deletion_frac", 100 * d["frac"])
        if rel is not None:
            add("clean", "rel_shapley_spearman", np.nanmean([spearmanr(a, b)[0] for a, b in zip(rel, phi)]))
            add("clean", "rel_shapley_top1", 100 * (rel.argmax(1) == phi.argmax(1)).mean())
            if keep_rel:
                extra = (te, rel.astype(np.float32))
    return rows, (slug, seed, fold, regime, arm, epochs, time.time() - t0), extra


def ablation_job(slug, root, base, reported, seed, fold, lr, keep_scores=False):
    """E-A1 (protocol v02, Section 7A): one network trained in regime `aug` on one fold x seed pair, scored on every
    test condition of Section 5, with the rows of every arm in `reported` that it carries.

    base is a models.MODELS arm or "sensor-check". A reported arm in E_A1_DERIVED reads its failure score from the
    base rgate10 network (models.failure_scores); a detection-only arm writes detection rows only. Returns
    (rows, timing, history, extras): rows in the main_metrics schema; history one record per epoch (validation
    balanced accuracy, and every loss term for an rgate10-family arm, illus.train_logged); extras holds, for rgate10,
    the relevance channel and the predicted class on the clean test fold (E-R1) and, when keep_scores, every
    reported arm's per-view failure score and the corruption masks of every condition (E-A1 Figure A-d)."""
    import torch

    from illus import train_logged
    from models import SensorCheck, failure_scores

    t0 = time.time()
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    y, regime_train = _labels(ds, "aug", seed, fold, itr, iva)
    hist, epochs, net, det = [], 0, None, None
    if base == "sensor-check":
        det = SensorCheck(ds.views).fit(Z[itr])
    else:
        net, hist = train_logged(base, ds.views, ds.K, Z[itr], y[itr], Z[iva], y[iva], seed, lr, regime=regime_train)
        epochs = len(hist)

    def outputs(X):
        if det is not None:
            return None, {"sensor-check": det.score(X)}, None
        with torch.no_grad():
            out = net(torch.tensor(X, dtype=torch.float32))
        rels = {base: out["rel"].numpy()}
        for arm, (src, kind) in E_A1_DERIVED.items():
            if src == base and arm in reported:
                rels[arm] = failure_scores(out["agree"], out["typ_one"], out["zero_view"])[kind].numpy()
        return out["logp"].exp().numpy(), rels, out

    Xte, yte = Z[te], ds.y[te]
    rows, arrays = [], {"te": te}
    rng0 = 1_000_003 * seed + 1009 * fold  # the main campaign's per-condition corruption seeds (main_job)
    nm = natural_missing(ds.X[te], ds.views)
    sub = nm.any(1)
    tests = [(kind if kind == "clean" else f"{kind}{k}", kind, k) for kind, k in conditions(len(ds.views))]
    for i, (cond, kind, k) in enumerate(tests):
        Xc, mask = corrupt(Xte, yte, ds.views, kind, k, np.random.default_rng(rng0 + i))
        p, rels, out = outputs(Xc)
        for arm in reported:
            add = lambda c, m, v, arm=arm: rows.append((slug, seed, fold, "aug", arm, c, m, float(v)))  # noqa: E731
            if p is not None and arm not in E_A1_DETECTION_ONLY:
                add(cond, "bacc", 100 * balanced_accuracy_score(yte, p.argmax(1)))
                add(cond, "nll", -np.log(np.clip(p[np.arange(len(yte)), yte], 1e-12, 1)).mean())
                add(cond, "ece", 100 * ece(p, yte))
            score_rows(add, cond, rels.get(arm), mask, k)
            if keep_scores and arm in rels:
                arrays[f"{cond}|{arm}"] = rels[arm].astype(np.float32)
        if keep_scores:
            arrays[f"{cond}|mask"] = mask
        if cond == "clean":
            p_clean, rels_clean, out_clean = p, rels, out
    if sub.sum() >= 20 and len(np.unique(yte[sub])) > 1:
        for arm in reported:
            add = lambda c, m, v, arm=arm: rows.append((slug, seed, fold, "aug", arm, c, m, float(v)))  # noqa: E731
            if p_clean is not None and arm not in E_A1_DETECTION_ONLY:
                add("natural", "bacc", 100 * balanced_accuracy_score(yte[sub], p_clean[sub].argmax(1)))
                add("natural", "n_rows", sub.sum())
            rel = rels_clean.get(arm)
            if rel is not None and nm[sub].any() and not nm[sub].all():
                add("natural", "detect_auroc", 100 * roc_auc_score(nm[sub].ravel(), -rel[sub].ravel()))
        if keep_scores:
            arrays["natural|rows"], arrays["natural|mask"] = np.where(sub)[0], nm[sub]
    extras = {"scores": arrays if keep_scores else None, "rel": None}
    if base == "rgate10" and out_clean is not None and "relevance" in out_clean:
        extras["rel"] = (te, out_clean["relevance"].numpy().astype(np.float32), p_clean.argmax(1).astype(np.int8))
    for h in hist:
        h.update(dataset=slug, arm=base, seed=seed, fold=fold)
    return rows, (slug, seed, fold, "aug", base, epochs, time.time() - t0), hist, extras


def ablation_plan(arms):
    """The networks the ablation stage trains for the requested arms: base -> the reported arms it carries."""
    plan = {}
    for arm in arms:
        base = E_A1_DERIVED.get(arm, (arm, None))[0]
        plan.setdefault(base, [])
        if arm not in plan[base]:
            plan[base].append(arm)
    return plan  # a derived arm requested alone still trains its base; the base's own rows are then not written


DEV_DATASETS = ["forage-grasses-drought", "wheat-breeding-multimodal"]  # CIMMYT is kept out of development
DEV_ARMS = ["late_avg", "hgb", "gate", "consensus_mreg", "rgate", "rgate_sup", "rgate_sup_sum", "rgate_sup_gen"]


def dev_job(slug, root, arm, fold, lr, seed=42):
    """Method development without the outer test fold: a grouped 20 % development split is taken from the training
    fold, the model trains and early-stops inside the rest, and every condition is scored on the development split."""
    ds = load_dataset(slug, root)
    tr, _ = fold_indices(ds, seed, fold)
    rest, dev = inner_split(ds, tr, seed + 1)
    itr, iva = inner_split(ds, rest, seed)
    Z = standardize(ds.X, rest)
    predict, epochs, _ = _fit(ds, arm, Z, ds.y, itr, iva, seed, "aug", lr)
    Xd, yd = Z[dev], ds.y[dev]
    rows = []
    for i, (kind, k) in enumerate(conditions(len(ds.views))):
        cond = kind if kind == "clean" else f"{kind}{k}"
        Xc, mask = corrupt(Xd, yd, ds.views, kind, k, np.random.default_rng(77 * fold + i))
        p, rel = predict(Xc)
        rows.append((slug, fold, arm, cond, "bacc", 100 * balanced_accuracy_score(yd, p.argmax(1))))
        if rel is not None and mask.any():
            rows.append((slug, fold, arm, cond, "detect_auroc", 100 * roc_auc_score(mask.ravel(), -rel.ravel())))
    rel = relevance_channel(predict, Xd, predict(Xd)[1])
    if rel is not None:  # relevance ranking on the clean development split (L26; relevance channel when present, L30)
        phi = view_shapley(lambda X: predict(X)[0], Xd, yd, ds.views)
        rho = np.nanmean([spearmanr(a, b)[0] for a, b in zip(rel, phi)])
        rows.append((slug, fold, arm, "clean", "rel_shapley_spearman", float(rho)))
    return rows


def shift_job(slug, root, arm, unit, seed, lr):
    ds = load_dataset(slug, root)
    col = DATASETS[slug]
    u = ds.meta[col].astype(str).to_numpy()
    te, tr = np.where(u == unit)[0], np.where(u != unit)[0]
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    predict, epochs, _ = _fit(ds, arm, Z, ds.y, itr, iva, seed, "aug", lr)
    p, _ = predict(Z[te])
    yte = ds.y[te]
    return [(slug, seed, unit, arm, m, float(v)) for m, v in (
        ("bacc", 100 * balanced_accuracy_score(yte, p.argmax(1))),
        ("nll", -np.log(np.clip(p[np.arange(len(yte)), yte], 1e-12, 1)).mean()),
        ("ece", 100 * ece(p, yte)), ("n_test", len(te)), ("n_train", len(tr)))]


def load_lr(out: Path):
    f = out / "lr.json"
    return json.loads(f.read_text()) if f.exists() else {}


def ablation_lr(lrs: dict, slug: str, arm: str) -> float | None:
    """E-A1 learning rate: the arm's own entry when the lr file has one, else rgate10's (the arm is rgate10 with one
    component changed, so it inherits rgate10's searched value). None for sensor-check, which trains nothing."""
    if arm == "sensor-check":
        return None
    d = lrs.get(slug, {})
    if arm in d:
        return d[arm]
    if "rgate10" not in d:
        raise SystemExit(f"no learning rate for {arm} or rgate10 on {slug}: pass --lr-file with a searched rgate10 value")
    return d["rgate10"]


def run_ablation(a, lrs: dict, out: Path):
    """E-A1 stage: writes ablation_metrics.csv (main_metrics schema), ablation_timing.csv, ablation_history.csv,
    ablation_rel.npz (rgate10 relevance channel and predicted class, clean test fold, for E-R1) and, for the seeds in
    --score-seeds, ablation_scores/<dataset>|<base arm>|<seed>|<fold>.npz (per-view failure scores and masks)."""
    plan = ablation_plan(a.arms)
    score_seeds = set(a.score_seeds)
    J = [(s, a.root, base, rep, seed, f, ablation_lr(lrs, s, base), seed in score_seeds)
         for s in a.datasets for base, rep in plan.items() for seed in a.seeds for f in a.folds]
    R = Parallel(a.jobs)(delayed(ablation_job)(*j) for j in J)
    pd.DataFrame([r for rows, _, _, _ in R for r in rows],
                 columns="dataset seed fold regime arm condition metric value".split()).to_csv(out / "ablation_metrics.csv", index=False)
    pd.DataFrame([t for _, t, _, _ in R], columns="dataset seed fold regime arm epochs seconds".split()).to_csv(
        out / "ablation_timing.csv", index=False)
    hist = [h for _, _, H, _ in R for h in H]
    if hist:
        h = pd.DataFrame(hist)
        lead = ["dataset", "arm", "seed", "fold", "epoch"]
        h[lead + [c for c in h.columns if c not in lead]].to_csv(out / "ablation_history.csv", index=False)
    rel = {f"{j[0]}|rgate10|{j[4]}|{j[5]}": e["rel"] for j, (_, _, _, e) in zip(J, R) if e["rel"] is not None}
    if rel:
        np.savez_compressed(out / "ablation_rel.npz", **{k + "|idx": v[0] for k, v in rel.items()},
                            **{k + "|rel": v[1] for k, v in rel.items()}, **{k + "|pred": v[2] for k, v in rel.items()})
    sdir = out / "ablation_scores"
    for j, (_, _, _, e) in zip(J, R):
        if e["scores"] is not None:
            sdir.mkdir(exist_ok=True)
            np.savez_compressed(sdir / f"{j[0]}|{j[2]}|{j[4]}|{j[5]}.npz", **e["scores"])
    (out / "ablation_config.json").write_text(json.dumps(
        {"experiment": "E-A1", "regime": "aug", "datasets": a.datasets, "arms": a.arms, "trained": list(plan),
         "seeds": a.seeds, "folds": a.folds, "score_seeds": sorted(score_seeds), "lr_file": a.lr_file,
         "lr": {s: {b: ablation_lr(lrs, s, b) for b in plan} for s in a.datasets}}, indent=1))
    print("wrote", out, len(J), "jobs")


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["lr", "main", "shift", "probe", "dev", "ablation"])
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_real")
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS))
    ap.add_argument("--arms", nargs="+", default=ARMS + ABLATIONS)
    ap.add_argument("--regimes", nargs="+", default=REGIMES)
    ap.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    ap.add_argument("--folds", nargs="+", type=int, default=list(range(5)))
    ap.add_argument("--jobs", type=int, default=22)
    ap.add_argument("--lr-file", default=None, help="learning rates (lr.json shape) instead of <out>/lr.json")
    ap.add_argument("--store-scores", nargs="*", default=[],
                    help="main: store per-view scores of these conditions or kinds (e.g. dropout natural) under "
                         "<out>/main_scores/ (E-D1)")
    ap.add_argument("--no-h5", action="store_true", help="main: skip the H5 explanation measures (Shapley, deletion)")
    ap.add_argument("--score-seeds", nargs="*", type=int, default=[SCORE_SEED],
                    help="ablation: seeds whose per-view failure scores are stored (Figure A-d)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    lrs = json.loads(Path(a.lr_file).read_text()) if a.lr_file else load_lr(out)
    lr_of = lambda s, arm: lrs.get(s, {}).get(arm, 3e-3)  # noqa: E731

    if a.stage == "ablation":
        if a.arms == ARMS + ABLATIONS:
            a.arms = list(E_A1_ARMS)
        run_ablation(a, lrs, out)
        return

    if a.stage == "lr":
        J = [(s, a.root, arm, f, lr) for s in a.datasets for arm in a.arms if arm != "hgb" for f in range(5) for lr in LRS]
        R = Parallel(a.jobs)(delayed(lr_job)(*j) for j in J)
        df = pd.DataFrame(R, columns="dataset arm fold lr val_bacc".split())
        df.to_csv(out / "lr_search.csv", index=False)
        best = df.groupby(["dataset", "arm", "lr"]).val_bacc.mean().reset_index()
        best = best.loc[best.groupby(["dataset", "arm"]).val_bacc.idxmax()]
        for r in best.itertuples():
            lrs.setdefault(r.dataset, {})[r.arm] = float(r.lr)
        (out / "lr.json").write_text(json.dumps(lrs, indent=1))
        print(best.to_string(index=False))
        return

    if a.stage == "dev":
        dsets = [d for d in a.datasets if d in DEV_DATASETS] or DEV_DATASETS
        arms = a.arms if a.arms != ARMS + ABLATIONS else DEV_ARMS
        J = [(s, a.root, arm, f, lr_of(s, arm)) for s in dsets for arm in arms for f in range(5)]
        R = Parallel(a.jobs)(delayed(dev_job)(*j) for j in J)
        df = pd.DataFrame([r for rows in R for r in rows], columns="dataset fold arm condition metric value".split())
        f = out / "dev_metrics.csv"
        if f.exists():  # keep earlier development rounds; a re-run arm replaces its own rows
            old = pd.read_csv(f)
            df = pd.concat([old[~old.arm.isin(arms) | ~old.dataset.isin(dsets)], df], ignore_index=True)
        df.to_csv(f, index=False)
        t = df.groupby(["dataset", "arm", "condition", "metric"]).value.mean().unstack(["metric", "condition"])
        print(t.round(1).to_string())
        return

    if a.stage == "shift":
        J = []
        for s in a.datasets:
            units = sorted(load_dataset(s, a.root).meta[DATASETS[s]].dropna().astype(str).unique())
            J += [(s, a.root, arm, u, seed, lr_of(s, arm)) for arm in a.arms for u in units for seed in a.seeds]
        R = Parallel(a.jobs)(delayed(shift_job)(*j) for j in J)
        pd.DataFrame([r for rows in R for r in rows], columns="dataset seed unit arm metric value".split()).to_csv(out / "shift.csv", index=False)
        print("wrote", out / "shift.csv")
        return

    if a.stage == "probe":
        a.datasets, a.seeds, a.folds, a.regimes = ["forage-grasses-drought"], [42], [0], ["aug"]
    sdir = None
    if a.store_scores:
        sdir = out / f"{'probe' if a.stage == 'probe' else 'main'}_scores"
        sdir.mkdir(exist_ok=True)
    J = [(s, a.root, arm, seed, f, r, lr_of(s, arm), r == "aug" and arm not in ("hgb", "concat"))
         for s in a.datasets for arm in a.arms for seed in a.seeds for f in a.folds for r in a.regimes]
    R = Parallel(a.jobs)(delayed(main_job)(*j, store=tuple(a.store_scores), h5=not a.no_h5, score_dir=sdir) for j in J)
    tag = "probe" if a.stage == "probe" else "main"
    pd.DataFrame([r for rows, _, _ in R for r in rows],
                 columns="dataset seed fold regime arm condition metric value".split()).to_csv(out / f"{tag}_metrics.csv", index=False)
    pd.DataFrame([t for _, t, _ in R], columns="dataset seed fold regime arm epochs seconds".split()).to_csv(out / f"{tag}_timing.csv", index=False)
    rel = {f"{j[0]}|{j[2]}|{j[3]}|{j[4]}": e for j, (_, _, e) in zip(J, R) if e is not None}
    if rel:
        np.savez_compressed(out / f"{tag}_rel.npz", **{k + "|idx": v[0] for k, v in rel.items()}, **{k + "|rel": v[1] for k, v in rel.items()})
    print("wrote", out, len(J), "jobs")


if __name__ == "__main__":
    cli()
