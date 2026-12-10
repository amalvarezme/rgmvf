"""Diagnosis: loss-optimal view weights w* (models.loss_optimal_weights) on a trained rgate5_t2x, fold 0, dev split.

For each lambda and each choice of per-view log-probabilities (fusion view heads lp, detached probes lp_probe):
- agreement of w* with the input-space Shapley values of the trained model (per-sample Spearman);
- how well w* can be predicted from the label-free reliability features (gradient boosting on the training rows, or on
  the inner-validation rows with --fit-on-val,
  per-sample Spearman on the dev rows), i.e. whether the loss-optimal weights are estimable at test time.
"""
import sys
import numpy as np
import torch
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, ".")
from explain import view_shapley  # noqa: E402
from models import loss_optimal_weights  # noqa: E402
from real import _fit, fold_indices, inner_split, load_dataset, standardize  # noqa: E402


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

    def run(idx):
        with torch.no_grad():
            o = net(torch.tensor(Z[idx], dtype=torch.float32))
            feats, _, _ = net.features(torch.tensor(Z[idx], dtype=torch.float32))
        return o, feats.numpy()

    fit_rows = iva if "--fit-on-val" in sys.argv else itr
    otr, ftr = run(fit_rows)
    odv, fdv = run(dev)
    phi = view_shapley(lambda X: predict(X)[0], Z[dev], ds.y[dev], ds.views)
    M = len(ds.views)
    print(f"{slug} (M={M}); reported rel vs Shapley {rho(odv['rel'].numpy(), phi):.3f}")
    for src in ("lp", "lp_probe"):
        for lam in (0.3, 1.0, 3.0):
            ytr, ydv = torch.tensor(ds.y[fit_rows]), torch.tensor(ds.y[dev])
            wtr = loss_optimal_weights(otr[src], ytr, lam).numpy()
            wdv = loss_optimal_weights(odv[src], ydv, lam).numpy()
            reg = HistGradientBoostingRegressor(max_iter=200, random_state=0)
            reg.fit(ftr.reshape(-1, ftr.shape[2]), np.log(wtr.reshape(-1) + 1e-6))
            what = reg.predict(fdv.reshape(-1, fdv.shape[2])).reshape(len(dev), M)
            ent = float((-(wdv / M) * np.log(wdv / M + 1e-12)).sum(1).mean() / np.log(M))
            print(f"  {src:8s} lam {lam:3.1f}: w* vs Shapley {rho(wdv, phi):.3f} | predicted w* vs w* {rho(what, wdv):.3f}"
                  f" | predicted w* vs Shapley {rho(what, phi):.3f} | norm. entropy {ent:.2f}")
