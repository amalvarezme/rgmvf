"""Diagnosis of the supervised relevance estimator on the graded synthetic set (seed 42): are the loss-optimal targets
informative about the true view quality, and does the estimator reproduce them on the test rows?"""
import numpy as np
import torch
from scipy.stats import spearmanr

from models import loss_optimal_weights
from relevance import _inputs, fit_suprel
from synth_graded import BAD_MISLEAD, BAD_NOISE, GOOD, MEDIUM, make_graded

rho = lambda a, b: float(np.nanmean([spearmanr(x, y)[0] for x, y in zip(a, b)]))  # noqa: E731
g = make_graded(42)
n = len(g.y)
perm = np.random.default_rng(42).permutation(n)
te, va, tr = perm[: int(0.3 * n)], perm[int(0.3 * n): int(0.45 * n)], perm[int(0.45 * n):]
mean, sd = g.X[tr].mean(0), g.X[tr].std(0) + 1e-6
Z = ((g.X - mean) / sd).astype(np.float32)
predict, _, _ = fit_suprel("rgate9", g.views, 3, Z[tr], g.y[tr], Z[va], g.y[va], 42, "aug", 3e-3)
qt = g.quality[te]
ordinal = np.select([qt == GOOD, qt == MEDIUM], [2, 1], 0)
_, lp = _inputs(predict.net, Z[te])
w_true = loss_optimal_weights(lp, torch.tensor(g.y[te]), 0.3).numpy()
with torch.no_grad():
    o = predict.net(torch.tensor(Z[te]))
w_pseudo = o["relevance"].numpy()
w_sup = predict.relevance(Z[te])
_, lp_tr = _inputs(predict.net, Z[tr])
w_true_train = loss_optimal_weights(lp_tr, torch.tensor(g.y[tr]), 0.3).numpy()
qtr = g.quality[tr]
print("w* (true label) vs quality: test", round(rho(w_true, ordinal), 3),
      "| train rows (memorised)", round(rho(w_true_train, np.select([qtr == GOOD, qtr == MEDIUM], [2, 1], 0)), 3))
print("pseudo-label w~ vs quality", round(rho(w_pseudo, ordinal), 3), "| vs w*", round(rho(w_pseudo, w_true), 3))
print("supervised vs quality", round(rho(w_sup, ordinal), 3), "| vs w*", round(rho(w_sup, w_true), 3),
      "| mean entropy share", np.round((w_sup / 5).max(1).mean(), 3))
acc_view = (lp.argmax(2).numpy() == g.y[te][:, None])
for c, name in ((GOOD, "good"), (MEDIUM, "medium"), (BAD_NOISE, "noise"), (BAD_MISLEAD, "mislead")):
    print(f"  {name:8s}: view-head accuracy {acc_view[qt == c].mean():.2f}, mean gate {o['gate'].numpy()[qt == c].mean():.2f},"
          f" mean fusion weight {o['weight'].numpy()[qt == c].mean():.2f}, mean max prob {lp.exp().max(2).values.numpy()[qt == c].mean():.2f}")
