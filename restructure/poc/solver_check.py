"""Does the fixed-step solver of the relevance weights reach its minimizer? (judge round 10, item 6)

Retrains the 25 rgate10 networks of each dataset exactly as partial.py does (regime aug, same folds, seeds, learning
rates) and solves the same label-free objective on the clean test fold twice: the published solver (60 damped steps,
damping 0.5, models.loss_optimal_weights) and a reference, the same damped iteration in the log domain (entropic mirror
descent) with a small step until its residual is below 1e-9. The published weights must equal the stored ones.

Writes results_solver/{solver.csv,converged_rel.npz,summary.json}; converged_rel.npz has the keys of ablation_rel.npz, so
e_r1.py reads it with --rel.

usage: python solver_check.py [--jobs N]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from partial import learning_rates
from real import DATASETS, SEEDS, fold_indices, inner_split, load_dataset, standardize

ARM = "rgate10"


def gradient(q, lp, lp_y):
    import torch

    p = torch.softmax((lp.shape[1] * q[..., None] * lp).sum(1), 1)
    return (p[:, None, :] * lp).sum(2) - lp_y


def objective(q, lp, y, lam):
    import torch

    M = lp.shape[1]
    nll = -torch.log_softmax((M * q[..., None] * lp).sum(1), 1).gather(1, y[:, None])[:, 0]
    return nll + lam * (q * (torch.log(q.clamp_min(1e-300)) + np.log(M))).sum(1)


def converged(lp, y, lam, tol=1e-9, max_steps=200_000):
    """argmin over the simplex of NLL + lam KL(q || uniform), double precision; returns q and the last residual."""
    import torch

    lp = lp.double()
    N, M, _ = lp.shape
    lp_y = lp.gather(2, y[:, None, None].expand(-1, M, 1))[..., 0]
    logq = torch.full((N, M), -np.log(M), dtype=torch.float64)
    for step in range(max_steps):
        q = logq.exp()
        target = torch.log_softmax(-M * gradient(q, lp, lp_y) / lam, 1)
        if step % 50 == 0 and (res := (target.exp() - q).abs().sum(1).max().item()) < tol:
            break
        logq = torch.log_softmax(0.99 * logq + 0.01 * target, 1)
    return logq.exp(), res


def job(slug, root, seed, fold, lr):
    import torch

    from scipy.stats import spearmanr

    from explain import deletion_gap, view_shapley
    from illus import train_logged
    from models import loss_optimal_weights

    torch.set_num_threads(1)
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    net, _ = train_logged(ARM, ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], seed, lr, regime="aug")
    with torch.no_grad():
        out = net(torch.tensor(Z[te], dtype=torch.float32))
        lp, yhat, lam, M = out["lp"], out["logp"].argmax(1), net.relevance_lam, len(ds.views)
        pub = out["relevance"]
        nxt = loss_optimal_weights(lp, yhat, lam, steps=61)
        q, res = converged(lp, yhat, lam)
        gap = (objective(pub.double() / M, lp.double(), yhat, lam) - objective(q, lp.double(), yhat, lam)).numpy()

    def proba(X):
        with torch.no_grad():
            return net(torch.tensor(X, dtype=torch.float32))["logp"].exp().numpy()

    ref = (M * q).numpy()
    pub = pub.numpy()
    rows = pd.DataFrame({"dataset": slug, "seed": seed, "fold": fold, "row": te, "last_step": np.abs(nxt.numpy() - pub).sum(1) / M,
                         "distance": np.abs(ref - pub).sum(1) / M, "objective_gap": gap,
                         "same_top": ref.argmax(1) == pub.argmax(1)})
    dg = {k: 100 * deletion_gap(proba, Z[te], ds.y[te], ds.views, w)["gap"] for k, w in (("published", pub), ("converged", ref))}
    phi = view_shapley(proba, Z[te], ds.y[te], ds.views)
    dg.update({f"spearman_{k}": float(np.nanmean([spearmanr(a, b)[0] for a, b in zip(w, phi)])) for k, w in (("published", pub), ("converged", ref))})
    return rows, (slug, seed, fold, res, dg), {f"{slug}|{ARM}|{seed}|{fold}|idx": te, f"{slug}|{ARM}|{seed}|{fold}|rel": ref.astype(np.float32),
                                               f"{slug}|{ARM}|{seed}|{fold}|pred": yhat.numpy().astype(np.int8),
                                               f"{slug}|{ARM}|{seed}|{fold}|pub": pub}


def stability(arrays, slug, suffix):
    """E-R2's measure: the Spearman correlation between seeds of each view's weight over the samples, averaged."""
    from scipy.stats import spearmanr

    W = {}
    for k in arrays:
        d, _, seed, fold, kind = k.split("|")
        if d == slug and kind == suffix:
            idx = arrays[k.rsplit("|", 1)[0] + "|idx"]
            w = W.setdefault(seed, {})
            w.update(zip(idx.tolist(), arrays[k]))
    seeds = sorted(W)
    if len(seeds) < 2:
        return float("nan")
    full = {s: np.stack([W[s][i] for i in sorted(W[s])]) for s in seeds}
    M = full[seeds[0]].shape[1]
    return float(np.mean([np.nanmean([spearmanr(full[a][:, v], full[b][:, v])[0] for v in range(M)])
                          for i, a in enumerate(seeds) for b in seeds[i + 1:]]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../..")
    ap.add_argument("--jobs", type=int, default=16)
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    out = Path("results_solver")
    out.mkdir(exist_ok=True)
    lrs, t0 = learning_rates(Path(__file__).resolve().parent), time.time()
    pairs = [(42, 0)] if a.probe else [(s, f) for s in SEEDS for f in range(5)]
    R = Parallel(a.jobs)(delayed(job)(d, a.root, s, f, lrs[d][ARM]) for s, f in pairs for d in DATASETS)
    m, arrays = pd.concat([r for r, _, _ in R]), {k: v for _, _, z in R for k, v in z.items()}
    diff = 0.0
    with np.load("results_real_v5/ablation_rel.npz") as z:
        for k in [k for k in arrays if k.endswith("|pub")]:
            base = k[:-4]
            if base + "|rel" in z.files:
                assert (z[base + "|idx"] == arrays[base + "|idx"]).all()
                diff = max(diff, float(np.abs(z[base + "|rel"] - arrays[k]).max()))
    summary = {"networks": len(R), "max_difference_from_stored_weights": diff, "reference_residual": max(x[3] for _, x, _ in R),
               "wall_seconds": round(time.time() - t0)}
    for d, g in m.groupby("dataset"):
        gaps = [x[4] for _, x, _ in R if x[0] == d]
        summary[d] = {**{f"{c}_{p}": float(np.percentile(g[c], q)) for c in ("last_step", "distance", "objective_gap")
                         for p, q in (("median", 50), ("p90", 90), ("max", 100))},
                      "share_last_step_above_0.01": float((g.last_step > 0.01).mean()), "same_top": float(g.same_top.mean()),
                      **{f"deletion_gap_{k}": float(np.mean([x[k] for x in gaps])) for k in ("published", "converged")},
                      **{k: float(np.mean([x[k] for x in gaps])) for k in ("spearman_published", "spearman_converged")},
                      **{f"stability_{k}": stability(arrays, d, s) for k, s in (("published", "pub"), ("converged", "rel"))}}
    if not a.probe:
        m.to_csv(out / "solver.csv", index=False)
        np.savez_compressed(out / "converged_rel.npz", **{k: v for k, v in arrays.items() if not k.endswith("|pub")})
        (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
