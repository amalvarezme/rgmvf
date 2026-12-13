"""Wall time per test fold of three rankings of the views from one forward pass, one fold of one seed per dataset.

  solver 60   : the published iteration (damping 0.5, 60 steps)
  solver slow : the iteration that settles (damping 0.02, 3000 steps)
  leave one out : Equation (25)
Median of five repeats on two threads, the setting of shapley_time.py.
    .venv/bin/python settled_time.py
"""
import json
import time
from pathlib import Path

import torch

from e_r3 import leave_one_out
from illus import train_logged
from models import loss_optimal_weights
from partial import learning_rates
from real import DATASETS, fold_indices, inner_split, load_dataset, standardize

torch.set_num_threads(2)
P = Path(__file__).resolve().parent
lrs, out = learning_rates(P), {}


def median_time(f, n=5):
    ts = []
    for _ in range(n):
        t = time.perf_counter()
        f()
        ts.append(time.perf_counter() - t)
    return sorted(ts)[n // 2]


for s in DATASETS:
    ds = load_dataset(s, "../..")
    tr, te = fold_indices(ds, 42, 0)
    itr, iva = inner_split(ds, tr, 42)
    Z = standardize(ds.X, tr)
    net, _ = train_logged("rgate10", ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], 42, lrs[s]["rgate10"], regime="aug")
    with torch.no_grad():
        o = net(torch.tensor(Z[te], dtype=torch.float32))
        lp, w, y = o["lp"], o["weight"], o["logp"].argmax(1)
        out[s] = {"solver_60_s": median_time(lambda: loss_optimal_weights(lp, y, net.relevance_lam)),
                  "solver_slow_s": median_time(lambda: loss_optimal_weights(lp, y, net.relevance_lam, steps=3000, damp=0.02)),
                  "leave_one_out_s": median_time(lambda: leave_one_out(lp, w, y))}
(P / "results_solver/settled_time.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
