"""Why the 60-step relevance solver leaves some samples unsolved: too few steps, or a cycle.

Retrains the 25 networks per dataset of `solver_check.py` and, on each clean test fold, runs the published iteration
(damping 0.5) for 60 and 600 steps and a slower one (damping 0.02, 3000 steps). `moving` is a last step above 0.01 per
view; `period2` is the share of the moving samples that return to the same point two steps later (within 1e-3).
    OMP_NUM_THREADS=1 .venv/bin/python solver_cycle.py --jobs 8
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from partial import learning_rates
from real import DATASETS, SEEDS, fold_indices, inner_split, load_dataset, standardize
from solver_check import ARM, converged


def job(slug, root, seed, fold, lr):
    import torch

    from illus import train_logged
    from models import loss_optimal_weights as solve

    torch.set_num_threads(1)
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    net, _ = train_logged(ARM, ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], seed, lr, regime="aug")
    row = {"dataset": slug, "seed": seed, "fold": fold, "row": te}
    with torch.no_grad():
        out = net(torch.tensor(Z[te], dtype=torch.float32))
        lp, y, lam = out["lp"], out["logp"].argmax(1), net.relevance_lam
        top = converged(lp, y, lam)[0].argmax(1)
        for T in (60, 600):
            a, b, c = (solve(lp, y, lam, steps=T + i) for i in range(3))
            row |= {f"step_{T}": (a - b).abs().mean(1).numpy(), f"two_{T}": (a - c).abs().mean(1).numpy(),
                    f"top_{T}": (a.argmax(1) == top).numpy()}
        a, b = (solve(lp, y, lam, steps=s, damp=0.02) for s in (3000, 3001))
        row |= {"slow_residual": (a - b).abs().mean(1).numpy() / 0.02, "slow_top": (a.argmax(1) == top).numpy()}
    return pd.DataFrame(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../..")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    lrs = learning_rates(Path(__file__).resolve().parent)
    d = pd.concat(Parallel(a.jobs)(delayed(job)(s, a.root, seed, f, lrs[s][ARM]) for seed in SEEDS for f in range(5) for s in DATASETS))
    S = {}
    for s, g in d.groupby("dataset"):
        S[s] = {"slow_max_residual": float(g.slow_residual.max()), "slow_same_top": float(g.slow_top.mean())}
        for T in (60, 600):
            m = g[g[f"step_{T}"] > 0.01]
            S[s] |= {f"moving_{T}": len(m) / len(g), f"period2_{T}": float((m[f"two_{T}"] < 1e-3).mean()),
                     f"median_step_{T}": float(m[f"step_{T}"].median()), f"same_top_moving_{T}": float(m[f"top_{T}"].mean())}
    Path("results_solver/cycle.json").write_text(json.dumps(S, indent=1))
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    main()
