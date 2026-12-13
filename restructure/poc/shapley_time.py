"""Wall time of exact per-view Shapley values against the relevance solver, one fold of one seed per dataset."""
import json
import time
from pathlib import Path

import torch

from explain import view_shapley
from illus import train_logged
from models import loss_optimal_weights
from partial import learning_rates
from real import DATASETS, fold_indices, inner_split, load_dataset, standardize

torch.set_num_threads(2)
P = Path(__file__).resolve().parent
lrs, out = learning_rates(P), {}
for s in DATASETS:
    ds = load_dataset(s, "../..")
    tr, te = fold_indices(ds, 42, 0)
    itr, iva = inner_split(ds, tr, 42)
    Z = standardize(ds.X, tr)
    net, _ = train_logged("rgate10", ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], 42, lrs[s]["rgate10"], regime="aug")

    def proba(X):
        with torch.no_grad():
            return net(torch.tensor(X, dtype=torch.float32))["logp"].exp().numpy()

    t = time.perf_counter()
    view_shapley(proba, Z[te], ds.y[te], ds.views)
    a = time.perf_counter() - t
    with torch.no_grad():
        o = net(torch.tensor(Z[te], dtype=torch.float32))
        t = time.perf_counter()
        loss_optimal_weights(o["lp"], o["logp"].argmax(1), net.relevance_lam)
        b = time.perf_counter() - t
    out[s] = {"samples": len(te), "views": len(ds.views), "shapley_s": a, "solver_s": b}
(P / "results_solver/shapley_time.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
