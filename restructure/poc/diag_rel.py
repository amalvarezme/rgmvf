"""Forage/WBMD diagnosis for rgate6: does the relevance head track fusion-space Shapley, input-space Shapley, both?"""
import sys, numpy as np, torch
from scipy.stats import spearmanr
sys.path.insert(0, ".")
from real import load_dataset, fold_indices, inner_split, standardize, _fit
from explain import view_shapley
from models import fusion_shapley

def rho(a, b): return np.nanmean([spearmanr(x, y)[0] for x, y in zip(a, b)])
for slug in ["forage-grasses-drought", "wheat-breeding-multimodal"]:
    ds = load_dataset(slug, "../..")
    tr, _ = fold_indices(ds, 42, 0); rest, dev = inner_split(ds, tr, 43); itr, iva = inner_split(ds, rest, 42)
    Z = standardize(ds.X, rest)
    predict, _, _ = _fit(ds, "rgate6", Z, ds.y, itr, iva, 42, "aug", 3e-3)
    net = [c.cell_contents for c in predict.__closure__ if isinstance(c.cell_contents, torch.nn.Module)][0]
    Xd, yd = Z[dev], ds.y[dev]
    with torch.no_grad():
        o = net(torch.tensor(Xd, dtype=torch.float32))
        phf = fusion_shapley(o["lp"], o["weight"], torch.tensor(yd)).numpy()
    phi = view_shapley(lambda X: predict(X)[0], Xd, yd, ds.views)
    r, g = o["rel_logit"].numpy(), o["gate"].numpy()
    print(slug, "M", len(ds.views))
    print("  head r vs fusion-space phi", round(rho(r, phf), 3), "| fusion phi vs input phi", round(rho(phf, phi), 3),
          "| head r vs input phi", round(rho(r, phi), 3), "| gate vs input phi", round(rho(g, phi), 3))
    print("  per-view mean |phi| input", np.abs(phi).mean(0).round(3), " mean gate", g.mean(0).round(2))
