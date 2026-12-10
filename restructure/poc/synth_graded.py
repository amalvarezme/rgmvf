"""Graded-quality synthetic multi-view set: every view of every sample is good, medium or bad, and the label and the
quality are known, so per-sample discarding of bad views can be checked directly.

Generator (all constants are choices of this study, not taken from the thesis):

* K = 3 classes, M = 5 views of d = 8 features; per-view class prototypes mu[m, k] ~ N(0, PROTO_SD^2 I).
* Per sample and view a quality state: GOOD (p 0.40), MEDIUM (0.30), BAD_NOISE (0.15), BAD_MISLEAD (0.15); a sample
  with no GOOD view gets one random view set to GOOD.
* GOOD: x = mu[m, y] + N(0, I). MEDIUM: x = MEDIUM_SCALE mu[m, y] + N(0, I). BAD_NOISE: x = N(0, NOISE_SD^2 I), no
  signal. BAD_MISLEAD: x = mu[m, y'] + N(0, I) with y' != y drawn at random: a confident view of the wrong class,
  separable from a good view only through disagreement with the other views.

Run ``python synth_graded.py`` to compare the fusion arms on this set (writes results_synth/graded.csv and a summary).
"""

from __future__ import annotations

import argparse
import itertools
from dataclasses import dataclass
from pathlib import Path

import numpy as np

GOOD, MEDIUM, BAD_NOISE, BAD_MISLEAD = 0, 1, 2, 3
P_QUALITY = (0.40, 0.30, 0.15, 0.15)
PROTO_SD, MEDIUM_SCALE, NOISE_SD = 0.6, 0.35, 2.0


@dataclass
class Graded:
    X: np.ndarray  # (N, M * d) float32
    y: np.ndarray  # (N,) int64
    views: list[list[int]]
    quality: np.ndarray  # (N, M) quality codes
    wrong_class: np.ndarray  # (N, M) class shown by a misleading view (equal to y elsewhere)
    prototypes: np.ndarray  # (M, K, d)


def make_graded(seed: int, n: int = 6000, M: int = 5, d: int = 8, K: int = 3) -> Graded:
    rng = np.random.default_rng(seed)
    mu = rng.normal(0.0, PROTO_SD, size=(M, K, d))
    y = rng.integers(0, K, n)
    q = rng.choice(4, size=(n, M), p=P_QUALITY)
    none = ~(q == GOOD).any(1)
    q[none, rng.integers(0, M, none.sum())] = GOOD
    wrong = np.repeat(y[:, None], M, 1)
    mis = q == BAD_MISLEAD
    wrong[mis] = (wrong[mis] + rng.integers(1, K, mis.sum())) % K
    X = rng.normal(size=(n, M, d))
    for m in range(M):
        g, md, bn, bm = (q[:, m] == c for c in (GOOD, MEDIUM, BAD_NOISE, BAD_MISLEAD))
        X[g, m] += mu[m, y[g]]
        X[md, m] += MEDIUM_SCALE * mu[m, y[md]]
        X[bn, m] *= NOISE_SD
        X[bm, m] += mu[m, wrong[bm, m]]
    views = [list(range(m * d, (m + 1) * d)) for m in range(M)]
    return Graded(X.reshape(n, M * d).astype(np.float32), y.astype(np.int64), views, q, wrong, mu)


def bayes_posterior(g: Graded, X: np.ndarray, d: int = 8):
    """Exact posterior under the generator of make_graded (known prototypes and quality prior, including the
    at-least-one-GOOD rule): p(y | x) as (N, K) and p(quality_m = s | x) as (N, M, 4). The ceiling for accuracy and
    for per-view quality detection of any method that does not observe the quality."""
    mu = g.prototypes
    M, K = mu.shape[0], mu.shape[1]
    Xv = X.reshape(len(X), M, d).astype(np.float64)

    def lgauss(x, mean, var):
        return -0.5 * (((x - mean) ** 2).sum(-1) / var + d * np.log(2 * np.pi * var))

    L = np.zeros((len(X), M, 4, K))
    for m in range(M):
        x = Xv[:, m]
        for y in range(K):
            L[:, m, GOOD, y] = lgauss(x, mu[m, y], 1.0)
            L[:, m, MEDIUM, y] = lgauss(x, MEDIUM_SCALE * mu[m, y], 1.0)
            L[:, m, BAD_NOISE, y] = lgauss(x, 0.0, NOISE_SD ** 2)
            others = [lgauss(x, mu[m, k], 1.0) for k in range(K) if k != y]
            L[:, m, BAD_MISLEAD, y] = np.logaddexp.reduce(others, axis=0) - np.log(K - 1)
    pq = np.array(P_QUALITY)
    C = np.array(list(itertools.product(range(4), repeat=M)))  # every joint quality configuration
    prior = np.where((C == GOOD).any(1), np.prod(pq[C], 1), 0.0)
    for i in np.where((C == GOOD).sum(1) == 1)[0]:  # mass moved here by the at-least-one-GOOD rule
        m = int(np.where(C[i] == GOOD)[0][0])
        prior[i] += (1 - pq[GOOD]) * np.prod(pq[np.delete(C[i], m)]) / M
    keep = prior > 0
    C, lprior = C[keep], np.log(prior[keep])
    J = np.zeros((len(X), len(C), K)) + lprior[None, :, None]
    for m in range(M):
        J += L[:, m][:, C[:, m], :]
    J -= J.max((1, 2), keepdims=True)
    P = np.exp(J)
    P /= P.sum((1, 2), keepdims=True)
    pz = np.stack([np.stack([P[:, C[:, m] == s].sum((1, 2)) for s in range(4)], 1) for m in range(M)], 1)
    return P.sum(1), pz


ARMS = ["poe_agree", "late_avg", "gate", "consensus_mreg", "tmc", "qmf", "rgate5_t2x", "rgate9", "rgate9_pv", "rgate9_vdrop",
        "rgate9_suprel"]


def _fusion_weight(net, X):
    """Per-view fusion weight of a trained torch arm (None for arms without one)."""
    import torch

    with torch.no_grad():
        out = net(torch.tensor(X, dtype=torch.float32))
    w = out.get("weight", out.get("rel"))
    return None if w is None else w.numpy()


def job(arm: str, seed: int, n: int = 6000):
    from scipy.stats import spearmanr
    from sklearn.metrics import balanced_accuracy_score, roc_auc_score

    from explain import view_shapley
    from relevance import fit_suprel
    from run import train_torch

    g = make_graded(seed, n)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(n)
    te, va, tr = perm[: int(0.3 * n)], perm[int(0.3 * n): int(0.45 * n)], perm[int(0.45 * n):]
    X = g.X.copy()
    if arm == "oracle":  # bad views zeroed in every split: the upper bound when quality is known
        bad = np.isin(g.quality, (BAD_NOISE, BAD_MISLEAD))
        for m, idx in enumerate(g.views):
            X[np.ix_(bad[:, m], idx)] = 0.0
        name = "late_avg"
    else:
        name = arm
    mean, sd = X[tr].mean(0), X[tr].std(0) + 1e-6
    Z = ((X - mean) / sd).astype(np.float32)
    if arm == "bayes":  # exact posterior from the known generator: no training, ceilings only
        py, pz = bayes_posterior(g, g.X[te])
        p, rel = py, 1.0 - pz[..., BAD_NOISE] - pz[..., BAD_MISLEAD]
    elif arm == "rgate9_suprel":
        predict, _, _ = fit_suprel("rgate9", g.views, 3, Z[tr], g.y[tr], Z[va], g.y[va], seed, "aug", 3e-3)
    else:
        predict, _ = train_torch(name, g.views, 3, Z[tr], g.y[tr], Z[va], g.y[va], seed, "aug")
    if arm != "bayes":
        p, rel = predict(Z[te])
    yt, qt = g.y[te], g.quality[te]
    rows = [("bacc", 100 * balanced_accuracy_score(yt, p.argmax(1)))]
    bad = np.isin(qt, (BAD_NOISE, BAD_MISLEAD))
    some = bad.any(1) & ~bad.all(1)
    if rel is not None and arm != "oracle":
        rows.append(("auroc_bad", 100 * roc_auc_score(bad.ravel(), -rel.ravel())))
        for code, tag in ((BAD_NOISE, "auroc_noise"), (BAD_MISLEAD, "auroc_mislead")):
            sel = (qt == code) | (qt == GOOD)
            rows.append((tag, 100 * roc_auc_score((qt[sel] == code), -rel[sel])))
        rows.append(("discard_top1", 100 * bad[some][np.arange(some.sum()), rel[some].argmin(1)].mean()))
        w = None if arm == "bayes" else _fusion_weight(predict.net, Z[te])
        if w is not None:
            share = (w * bad).sum(1) / np.clip(w.sum(1), 1e-9, None)
            rows.append(("bad_weight_share", 100 * share[some].mean()))
            rows.append(("bad_weight_share_uniform", 100 * bad[some].mean()))
        r = rel if arm == "bayes" else predict.relevance(Z[te])
        ordinal = np.select([qt == GOOD, qt == MEDIUM], [2, 1], 0)
        rows.append(("relevance_quality_spearman", float(np.nanmean([spearmanr(a, b)[0] for a, b in zip(r, ordinal)]))))
        if arm == "bayes":
            return [(arm, seed, m, float(v)) for m, v in rows]
        phi = view_shapley(lambda A: predict(A)[0], Z[te], yt, g.views)
        rows.append(("relevance_shapley_spearman", float(np.nanmean([spearmanr(a, b)[0] for a, b in zip(r, phi)]))))
    return [(arm, seed, m, float(v)) for m, v in rows]


def cli():
    import pandas as pd
    from joblib import Parallel, delayed

    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", nargs="+", default=ARMS + ["oracle", "bayes"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[42, 123, 456, 789, 1024])
    ap.add_argument("--out", default="results_synth")
    ap.add_argument("--jobs", type=int, default=22)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    R = Parallel(a.jobs)(delayed(job)(arm, s) for arm in a.arms for s in a.seeds)
    df = pd.DataFrame([r for rows in R for r in rows], columns="arm seed metric value".split())
    f = out / "graded.csv"
    if f.exists():
        old = pd.read_csv(f)
        df = pd.concat([old[~old.arm.isin(a.arms)], df], ignore_index=True)
    df.to_csv(f, index=False)
    t = df.groupby(["arm", "metric"]).value.agg(["mean", "std"]).unstack("metric")
    (out / "graded_summary.md").write_text(t["mean"].round(2).to_markdown())
    print(t["mean"].round(2).to_string())


if __name__ == "__main__":
    cli()
