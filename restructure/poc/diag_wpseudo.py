"""Diagnosis: label-free loss-optimal weights, w~ = loss_optimal_weights(lp, y_hat), y_hat = the fused prediction.

On a trained rgate5_t2x (fold 0, dev split): agreement with the input-space Shapley values on clean dev data, and the
detection AUROC of the combined score g * w~ (and of w~ alone) under the dev corruptions dropout1, swap1, drift1, gauss1.
"""
import sys
import numpy as np
import torch
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

sys.path.insert(0, ".")
from explain import view_shapley  # noqa: E402
from models import loss_optimal_weights  # noqa: E402
from real import _fit, fold_indices, inner_split, load_dataset, standardize  # noqa: E402
from toy import corrupt  # noqa: E402


def rho(a, b):
    return float(np.nanmean([spearmanr(x, y)[0] for x, y in zip(a, b)]))


for slug in ["forage-grasses-drought", "wheat-breeding-multimodal"]:
    ds = load_dataset(slug, "../..")
    tr, _ = fold_indices(ds, 42, 0)
    rest, dev = inner_split(ds, tr, 43)
    itr, iva = inner_split(ds, rest, 42)
    Z = standardize(ds.X, rest)
    predict, _, _ = _fit(ds, "rgate5_t2x", Z, ds.y, itr, iva, 42, "aug", 3e-3)
    net = [c.cell_contents for c in predict.__closure__ if isinstance(c.cell_contents, torch.nn.Module)][0]
    net.eval()
    Xd, yd = Z[dev], ds.y[dev]

    def scores(X, lam):
        with torch.no_grad():
            o = net(torch.tensor(X, dtype=torch.float32))
        yhat = o["logp"].argmax(1)
        w = loss_optimal_weights(o["lp"], yhat, lam)
        return o["gate"].numpy(), w.numpy(), o["rel"].numpy()

    phi = view_shapley(lambda X: predict(X)[0], Xd, yd, ds.views)
    print(slug)
    for lam in (0.3, 1.0, 3.0, 10.0):
        g, w, rel = scores(Xd, lam)
        line = f"  lam {lam:4.1f}: w~ vs Shapley {rho(w, phi):.3f} | g*w~ vs Shapley {rho(g * w, phi):.3f} | rel {rho(rel, phi):.3f} | det"
        for i, kind in enumerate(["dropout", "swap", "drift", "gauss"]):
            Xc, mask = corrupt(Xd, yd, ds.views, kind, 1, np.random.default_rng(100 + i))
            g, w, rel = scores(Xc, lam)
            line += f" {kind} {100 * roc_auc_score(mask.ravel(), -(g * w).ravel()):.1f}/{100 * roc_auc_score(mask.ravel(), -rel.ravel()):.1f}"
        print(line)
