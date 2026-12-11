"""E-R2 (protocol rebuilt-v03, Section 7A): ablation of the relevance channel.

One rgate10 network per dataset x seed x fold, trained exactly as in the main campaign (regime aug, the learning
rates of results_real_v4/lr.json, the main campaign's splits and early stopping). On its clean test fold the views
are ranked twice from one forward pass: by the relevance channel r_m (the H5 arm) and by the fusion weight
w_m = g_m rho_m. Both rankings get the deletion gap and the Spearman agreement with the exact view Shapley values;
stability across seeds is the mean Spearman correlation of each view's score between seed pairs (report_real.h5_extra).

Test: corrected repeated k-fold t-test (report_real.corrected_ttest, test/train ratio 0.25) over the 25 fold x seed
pairs per dataset on the paired difference (relevance channel minus fusion weight), Holm over the three datasets
within each family (deletion gap: primary; Shapley agreement: secondary).

usage: python e_r2.py [--jobs 24] [--out results_real_v5/e_r2] [--check]
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats

ARM_R, ARM_W = "relevance channel", "fusion-weight relevance"
DATASETS = ["cimmyt-wheat-genomics-phenomics", "forage-grasses-drought", "wheat-breeding-multimodal"]


def job(slug, root, seed, fold, lr):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import torch

    torch.set_num_threads(1)
    from explain import deletion_gap, view_shapley
    from real import _fit, _labels, fold_indices, inner_split, load_dataset, standardize

    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    y, regime_train = _labels(ds, "aug", seed, fold, itr, iva)
    predict, _, _ = _fit(ds, "rgate10", Z, y, itr, iva, seed, regime_train, lr)
    Xte, yte = Z[te], ds.y[te]
    with torch.no_grad():
        out = predict.net(torch.tensor(Xte, dtype=torch.float32))
    scores = {ARM_R: out["relevance"].numpy(), ARM_W: out["weight"].numpy()}
    proba = lambda A: predict(A)[0]  # noqa: E731
    phi = view_shapley(proba, Xte, yte, ds.views)
    rows = []
    for arm, s in scores.items():
        d = deletion_gap(proba, Xte, yte, ds.views, s)
        rho = np.nanmean([stats.spearmanr(a, b)[0] for a, b in zip(s, phi)])
        rows += [(slug, seed, fold, arm, "deletion_gap", 100 * d["gap"]), (slug, seed, fold, arm, "shapley_spearman", rho)]
    return rows, (slug, seed, fold, te, scores[ARM_R].astype(np.float32), scores[ARM_W].astype(np.float32))


def stability(stored, root):
    from real import load_dataset

    rows = []
    for slug in DATASETS:
        meta = load_dataset(slug, root)
        for k, arm in ((4, ARM_R), (5, ARM_W)):
            W = {}
            for r in stored:
                if r[0] == slug:
                    w = W.setdefault(r[1], np.full((len(meta.y), len(meta.views)), np.nan))
                    w[r[3]] = r[k]
            seeds = sorted(W)
            rho = [np.nanmean([stats.spearmanr(W[a][:, v], W[b][:, v], nan_policy="omit")[0]
                               for v in range(len(meta.views))]) for i, a in enumerate(seeds) for b in seeds[i + 1:]]
            rows.append({"dataset": slug, "arm": arm, "stability": float(np.nanmean(rho))})
    return pd.DataFrame(rows)


def significance(m):
    from report_real import corrected_ttest, holm

    rows = []
    for metric in ("deletion_gap", "shapley_spearman"):
        fam = []
        for slug in DATASETS:
            g = m[(m.dataset == slug) & (m.metric == metric)].pivot_table(index=["seed", "fold"], columns="arm", values="value")
            r = corrected_ttest((g[ARM_R] - g[ARM_W]).to_numpy(), 0.25)
            fam.append({"comparison": f"{ARM_R} against {ARM_W}, {metric}", "dataset": slug, "test": "corrected repeated k-fold t",
                        "statistic": r["t"], "p_raw": r["p"], "effect_mean_diff": r["mean"], "ci_lo": r["ci_lo"],
                        "ci_hi": r["ci_hi"], "n": r["n"], "alpha": 0.05, "correction": "Holm over datasets"})
        for f, a in zip(fam, holm([f["p_raw"] for f in fam])):
            f["p_adj"] = float(a)
        rows += fam
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_real_v5/e_r2")
    ap.add_argument("--lr-file", default="results_real_v4/lr.json")
    ap.add_argument("--jobs", type=int, default=24)
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 123, 456, 789, 1024])
    ap.add_argument("--folds", nargs="+", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--datasets", nargs="+", default=DATASETS)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    lrs = json.loads(Path(a.lr_file).read_text())
    J = [(s, a.root, seed, f, lrs[s]["rgate10"]) for s in a.datasets for seed in a.seeds for f in a.folds]
    R = Parallel(a.jobs)(delayed(job)(*j) for j in J)
    m = pd.DataFrame([r for rows, _ in R for r in rows], columns=["dataset", "seed", "fold", "arm", "metric", "value"])
    m.to_csv(out / "e_r2_metrics.csv", index=False)
    stored = [x for _, x in R]
    st = stability(stored, a.root)
    summ = m.groupby(["dataset", "arm", "metric"]).value.agg(["mean", "std", "count"]).unstack("metric")
    summ.columns = [f"{b}_{c}" for c, b in summ.columns]
    summ = summ.reset_index().merge(st, on=["dataset", "arm"])
    summ.to_csv(out / "table_r2a.csv", index=False)
    sig = significance(m)
    sig.to_csv(out / "table_r2b.csv", index=False)
    print(summ.round(3).to_string())
    print(sig[["comparison", "dataset", "effect_mean_diff", "ci_lo", "ci_hi", "p_raw", "p_adj"]].round(4).to_string())


if __name__ == "__main__":
    main()
