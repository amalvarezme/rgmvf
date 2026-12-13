"""E-R3 (added on 2026-12-12 after review round 11, not declared in the protocol): cheap baselines for the relevance weight.

The 25 rgate10 networks per dataset of E-R2, retrained identically. From one forward pass and without labels, the views
of each clean test fold are ranked by
  relevance : the published weight (60 steps, damping 0.5)
  converged : the same objective solved to convergence (damping 0.02, 3000 steps)
  leave-one-out : log p(yhat) of the fusion minus the same after dropping w_m log p_m from the sum, weights fixed
  head : log p_m(yhat) of the view's own head
Measures and test are those of E-R2: deletion gap, Spearman agreement with exact Shapley values, stability across seeds;
corrected repeated k-fold t-test on the paired difference against `relevance`, Holm over the three datasets within each
baseline and measure. Leave-one-out resembles the deletion gap by construction; the Shapley agreement and the stability
do not share that advantage to the same degree.
    OMP_NUM_THREADS=1 .venv/bin/python e_r3.py --jobs 12
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr

from partial import learning_rates
from real import DATASETS, SEEDS, fold_indices, inner_split, load_dataset, standardize
from solver_check import ARM, stability

ARMS = ("relevance", "converged", "leave-one-out", "head")
METRICS = ("deletion_gap", "shapley_spearman")


def leave_one_out(lp, w, yhat):
    import torch

    full = (w[..., None] * lp).sum(1)
    at = lambda s: torch.log_softmax(s, 1).gather(1, yhat[:, None])[:, 0]  # noqa: E731
    return torch.stack([at(full) - at(full - w[:, m, None] * lp[:, m]) for m in range(lp.shape[1])], 1)


def job(slug, root, seed, fold, lr):
    import torch

    from explain import deletion_gap, view_shapley
    from illus import train_logged
    from models import loss_optimal_weights

    torch.set_num_threads(1)
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    net, _ = train_logged(ARM, ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], seed, lr, regime="aug")

    def proba(X):
        with torch.no_grad():
            return net(torch.tensor(X, dtype=torch.float32))["logp"].exp().numpy()

    with torch.no_grad():
        out = net(torch.tensor(Z[te], dtype=torch.float32))
        lp, w, yhat = out["lp"], out["weight"], out["logp"].argmax(1)
        fused = torch.log_softmax((w[..., None] * lp).sum(1), 1)
        assert torch.allclose(fused, out["logp"], atol=1e-4), "the fusion is not the weighted sum of log-probabilities"
        S = {"relevance": out["relevance"], "converged": loss_optimal_weights(lp, yhat, net.relevance_lam, steps=3000, damp=0.02),
             "leave-one-out": leave_one_out(lp, w, yhat),
             "head": lp.gather(2, yhat[:, None, None].expand(-1, lp.shape[1], 1))[..., 0]}
    S = {k: v.numpy() for k, v in S.items()}
    phi = view_shapley(proba, Z[te], ds.y[te], ds.views)
    rows = []
    for a, s in S.items():
        rows.append((slug, seed, fold, a, "deletion_gap", 100 * deletion_gap(proba, Z[te], ds.y[te], ds.views, s)["gap"]))
        rows.append((slug, seed, fold, a, "shapley_spearman", float(np.nanmean([spearmanr(x, y)[0] for x, y in zip(s, phi)]))))
    key = f"{slug}|{ARM}|{seed}|{fold}|"
    return rows, {key + "idx": te, **{key + a: s.astype(np.float32) for a, s in S.items()}}


def main():
    from report_real import corrected_ttest, holm

    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_real_v5/e_r3")
    ap.add_argument("--jobs", type=int, default=12)
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    out, t0 = Path(a.out), time.time()
    out.mkdir(parents=True, exist_ok=True)
    lrs = learning_rates(Path(__file__).resolve().parent)
    pairs = [(42, 0)] if a.probe else [(s, f) for s in SEEDS for f in range(5)]
    R = Parallel(a.jobs)(delayed(job)(d, a.root, s, f, lrs[d][ARM]) for s, f in pairs for d in DATASETS)
    m = pd.DataFrame([r for rows, _ in R for r in rows], columns=["dataset", "seed", "fold", "arm", "metric", "value"])
    arrays = {k: v for _, z in R for k, v in z.items()}
    with np.load("results_real_v5/ablation_rel.npz") as z:
        diff = max(float(np.abs(z[k[:-9] + "rel"] - v).max()) for k, v in arrays.items() if k.endswith("|relevance") and k[:-9] + "rel" in z.files)
    print("largest difference from the stored relevance weights", diff, "seconds", round(time.time() - t0))
    if a.probe:
        return print(m.pivot_table(index=["dataset", "arm"], columns="metric", values="value").round(3))
    m.to_csv(out / "e_r3_metrics.csv", index=False)
    S = m.groupby(["dataset", "arm", "metric"]).value.agg(["mean", "std"]).unstack("metric")
    S.columns = [f"{b}_{c}" for c, b in S.columns]
    S = S.reset_index()
    S["stability"] = [stability(arrays, r.dataset, r.arm) for r in S.itertuples()]
    S.to_csv(out / "table_r3a.csv", index=False)
    T = []
    for arm in ARMS[1:]:
        for metric in METRICS:
            fam = []
            for d in DATASETS:
                g = m[(m.dataset == d) & (m.metric == metric)].pivot_table(index=["seed", "fold"], columns="arm", values="value")
                x = (g[arm] - g["relevance"]).to_numpy()
                r = corrected_ttest(x, 0.25)
                fam.append({"arm": arm, "metric": metric, "dataset": d, "mean_diff": r["mean"], "ci_lo": r["ci_lo"], "ci_hi": r["ci_hi"],
                            "t": r["t"], "p_raw": r["p"], "wins": int((x > 0).sum()), "n": r["n"]})
            for f, p in zip(fam, holm([f["p_raw"] for f in fam])):
                f["p_adj"] = float(p)
            T += fam
    T = pd.DataFrame(T)
    T.to_csv(out / "table_r3b.csv", index=False)
    (out / "summary.json").write_text(json.dumps({"networks": len(R), "max_difference_from_stored_weights": diff, "seconds": round(time.time() - t0)}, indent=1))
    print(S.round(3).to_string())
    print(T.round(4).to_string())


if __name__ == "__main__":
    main()
