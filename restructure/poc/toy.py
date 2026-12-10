"""Seeded multi-view toy sets reproducing the thesis synthetic data (chapter 9), and the test-time corruption protocol.

Two generators, both described in the thesis chapter 9 (see TOY.md for every constant and which ones the
thesis leaves unstated):

* ``blocks``: thesis 9.1.1. Three views of six features; class K carries its signal in view K only, the other
  views are Gaussian noise, one of them with its variance boosted by 1.8**2.
* ``latent``: thesis 9.1 set-up paragraph. A 2-D latent z | y ~ N(mu_y, 0.5 I) feeds a linear view, a
  nonlinear view and a spurious view (latent part plus nuisance tied to y, 25 % missing at random).

Corruption acts on standardized or raw features alike; every corruption returns the boolean mask of the views
it touched, which is the ground truth for detecting failed views.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

CORRUPTIONS = ("clean", "gauss", "dropout", "swap", "drift", "spurious_shift")
#: corruption types seen in the augmented training regime; the others are unseen at training time.
SEEN = ("gauss",)

GAUSS_SD = 3.0
DRIFT_SCALE, DRIFT_SHIFT = 0.5, 2.5


@dataclass
class Toy:
    name: str
    X: np.ndarray  # (N, P) float32
    y: np.ndarray  # (N,) int64
    views: list[list[int]]
    relevant_view: np.ndarray | None  # (N,) view that carries the signal, when the generator defines it
    nuisance_cols: list[int]  # columns tied to y rather than z (latent toy only)
    n_classes: int = 3


def _blocks(rng: np.random.Generator) -> Toy:
    n_per, d, K = 1000, 6, 3
    boosted = {0: 1, 1: 2, 2: 0}  # thesis: block B for class 0, C for class 1, A for class 2
    pi = np.array([0.5, 0.3, 0.2])  # assumption: thesis does not state the mixture weights
    sigma = np.array([0.6, 0.8, 1.0])  # assumption: class-dependent noise sd
    mu = rng.normal(0.0, 2.0, size=(K, 3, d))  # assumption: component means per class
    w = rng.normal(0.0, 1.0, size=(K, d))
    w /= np.linalg.norm(w, axis=1, keepdims=True)
    X = np.zeros((K * n_per, K * d))
    y = np.repeat(np.arange(K), n_per)
    for k in range(K):
        rows = slice(k * n_per, (k + 1) * n_per)
        for v in range(K):
            cols = slice(v * d, (v + 1) * d)
            if v == k:
                c = rng.choice(3, size=n_per, p=pi)
                z = rng.normal(size=(n_per, 1))
                X[rows, cols] = mu[k, c] + z * w[k] + rng.normal(0.0, sigma[k], size=(n_per, d))
            else:
                tau = 1.8 if boosted[k] == v else 1.0
                X[rows, cols] = rng.normal(0.0, tau, size=(n_per, d))
    perm = rng.permutation(len(y))
    views = [list(range(v * d, (v + 1) * d)) for v in range(K)]
    return Toy("blocks", X[perm].astype(np.float32), y[perm], views, y[perm].copy(), [])


def _latent(rng: np.random.Generator) -> Toy:
    n, K = 6000, 3
    mu = np.array([[-2.0, 0.0], [2.0, 0.0], [0.0, 2.0]])  # thesis
    y = np.repeat(np.arange(K), n // K)
    z = mu[y] + rng.normal(0.0, np.sqrt(0.5), size=(n, 2))  # thesis: Sigma = 0.5 I
    WA = rng.normal(size=(2, 6))
    UB = rng.normal(size=(2, 2))
    WC = rng.normal(size=(2, 3))
    # assumptions: noise levels are not stated in the thesis; chosen so that no single view is near perfect
    xa = z @ WA + rng.normal(0.0, 2.5, size=(n, 6))
    u = z @ UB
    xb = np.hstack([np.sin(u), u**2, np.tanh(u)]) + rng.normal(0.0, 1.0, size=(n, 6))
    nuis = 1.2 * np.eye(K)[y] + rng.normal(0.0, 1.0, size=(n, 3))
    xc = np.hstack([z @ WC + rng.normal(0.0, 3.0, size=(n, 3)), nuis])
    missing = rng.random(n) < 0.25  # thesis: 25 % missing at random
    xc[missing] = 0.0
    X = np.hstack([xa, xb, xc])
    perm = rng.permutation(n)
    views = [list(range(0, 6)), list(range(6, 12)), list(range(12, 18))]
    return Toy("latent", X[perm].astype(np.float32), y[perm], views, None, [15, 16, 17])


def make_toy(name: str, seed: int) -> Toy:
    rng = np.random.default_rng(seed)
    if name == "blocks":
        return _blocks(rng)
    if name == "latent":
        return _latent(rng)
    raise ValueError(f"unknown toy {name!r}")


def corrupt(X, y, views, kind, k, rng, toy: Toy | None = None):
    """Corrupt k random views of every sample. Returns (X_corrupted, mask[N, M])."""
    X = np.asarray(X)
    N, M = len(X), len(views)
    Xc = X.copy()
    mask = np.zeros((N, M), dtype=bool)
    if kind == "clean":
        return Xc, mask
    if kind == "spurious_shift":
        if toy is None or not toy.nuisance_cols:
            raise ValueError("spurious_shift needs a toy with nuisance columns")
        cols = toy.nuisance_cols
        v = next(i for i, idx in enumerate(views) if set(cols) <= set(idx))
        present = ~np.all(X[:, views[v]] == 0, axis=1)
        rolled = np.roll(X[:, cols], 1, axis=1)  # the class a nuisance column points to is permuted
        Xc[np.ix_(present, cols)] = rolled[present]
        mask[:, v] = True
        return Xc, mask
    for n in range(N):
        mask[n, rng.choice(M, size=k, replace=False)] = True
    for v, idx in enumerate(views):
        rows = np.where(mask[:, v])[0]
        if len(rows) == 0:
            continue
        block = np.ix_(rows, idx)
        if kind == "gauss":
            Xc[block] = X[block] + rng.normal(0.0, GAUSS_SD, size=(len(rows), len(idx)))
        elif kind == "dropout":
            Xc[block] = 0.0
        elif kind == "drift":
            Xc[block] = DRIFT_SCALE * X[block] + DRIFT_SHIFT
        elif kind == "swap":
            for n in rows:
                donors = np.where(y != y[n])[0]
                Xc[n, idx] = X[rng.choice(donors), idx]
        else:
            raise ValueError(f"unknown corruption {kind!r}")
    return Xc, mask
