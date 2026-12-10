"""Supervised relevance estimator: per-view weights learned from labels without test-time labels.

1. Cross-fitting: the base model is trained on n_inner - 1 inner folds of the training rows and predicts the held-out
   fold, so every training row gets out-of-fold per-view log-probabilities lp, fused log-probabilities and gates.
2. Targets: the loss-optimal weights w* = loss_optimal_weights(lp_oof, y, lam) (models.py), computed with the labels on
   out-of-fold predictions, so they reflect how the views behave on rows the model has not memorised.
3. Estimator: a small MLP sees every view's prediction at once (all lp, the fused prediction and the gates, no label)
   and is trained by KL(w* / M || softmax(o)).
4. The base model is refitted on all training rows; at test time relevance = M softmax(MLP(its outputs)).
"""

from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.model_selection import GroupKFold, StratifiedKFold

from models import loss_optimal_weights
from run import train_torch


def _inputs(net, X):
    with torch.no_grad():
        out = net(torch.tensor(X, dtype=torch.float32))
    lp, logp = out["lp"], out["logp"]
    gate = out.get("gate", torch.ones(lp.shape[:2]))
    return torch.cat([lp.flatten(1), logp, gate], 1), lp


def fit_suprel(base, views, K, Xtr, ytr, Xva, yva, seed, regime, lr, groups=None, n_inner=3, lam=0.3,
               est_epochs=300):
    M = len(views)
    split = (GroupKFold(n_inner).split(Xtr, ytr, groups) if groups is not None
             else StratifiedKFold(n_inner, shuffle=True, random_state=seed).split(Xtr, ytr))
    feats, targets = [], []
    for a, b in split:
        pred_in, _ = train_torch(base, views, K, Xtr[a], ytr[a], Xva, yva, seed, regime, lr=lr)
        f, lp = _inputs(pred_in.net, Xtr[b])
        feats.append(f)
        targets.append(loss_optimal_weights(lp, torch.tensor(ytr[b]), lam) / M)
    Fx, T = torch.cat(feats), torch.cat(targets)
    mu, sd = Fx.mean(0), Fx.std(0) + 1e-6
    torch.manual_seed(seed)
    est = nn.Sequential(nn.Linear(Fx.shape[1], 64), nn.ReLU(), nn.Linear(64, M))
    opt = torch.optim.Adam(est.parameters(), lr=1e-2, weight_decay=1e-4)
    Fn = (Fx - mu) / sd
    for _ in range(est_epochs):
        opt.zero_grad()
        loss = (T * (torch.log(T.clamp(min=1e-8)) - F.log_softmax(est(Fn), 1))).sum(1).mean()
        loss.backward()
        opt.step()
    est.eval()

    predict, epochs, best = train_torch(base, views, K, Xtr, ytr, Xva, yva, seed, regime, lr=lr, return_val_score=True)

    def relevance(X):
        f, _ = _inputs(predict.net, X)
        with torch.no_grad():
            return (M * F.softmax(est((f - mu) / sd), 1)).numpy()

    predict.relevance = relevance
    return predict, epochs, best
