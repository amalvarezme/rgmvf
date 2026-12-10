"""Model-agnostic view-level explanations: exact view Shapley values and the deletion test.

A view is removed by setting its standardized features to 0 (the training mean). Both functions take a
``proba(X) -> (N, K)`` callable, so every model, published baselines included, is explained the same way.
"""

from __future__ import annotations

from itertools import combinations
from math import factorial

import numpy as np


def _remove(X, views, keep):
    Z = X.copy()
    for m, idx in enumerate(views):
        if m not in keep:
            Z[:, idx] = 0.0
    return Z


def view_shapley(proba, X, y, views):
    """Exact Shapley values (N, M) of each view for the true-class probability (2**M coalitions)."""
    M, rows = len(views), np.arange(len(X))
    value = {}
    for s in range(M + 1):
        for S in combinations(range(M), s):
            value[S] = proba(_remove(X, views, set(S)))[rows, y]
    phi = np.zeros((len(X), M))
    for m in range(M):
        others = [j for j in range(M) if j != m]
        for s in range(M):
            w = factorial(s) * factorial(M - s - 1) / factorial(M)
            for S in combinations(others, s):
                phi[:, m] += w * (value[tuple(sorted(S + (m,)))] - value[S])
    return phi


def deletion_gap(proba, X, y, views, scores):
    """Remove the top- and the bottom-ranked view of each sample; compare the drop in true-class probability."""
    rows = np.arange(len(X))
    full = proba(X)[rows, y]
    top, bottom = np.argmax(scores, 1), np.argmin(scores, 1)
    drops = {}
    for name, pick in (("top", top), ("bottom", bottom)):
        Z = X.copy()
        for m, idx in enumerate(views):
            Z[np.ix_(pick == m, idx)] = 0.0
        drops[name] = full - proba(Z)[rows, y]
    diff = drops["top"] - drops["bottom"]
    return {"gap": float(diff.mean()), "frac": float((diff > 0).mean())}
