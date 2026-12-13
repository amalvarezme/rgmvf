"""Numerical companion of Proposition 1 (manuscript Section 3.4): weight non-identifiability and leave-one-out invariance.

Every function works on the per-view scores s (N, M, K), the fusion weights w (N, M) and the fused scores
z = sum_m w_m s_m. "Class constant" means a term that is equal for the K classes; a softmax does not see it.
"""
from __future__ import annotations

import numpy as np
import torch


def trade_scale(s, w, a):
    """Theorem 1(a): move a positive factor a (N, M) from the view scores to the weights. The fused scores are unchanged."""
    return s / a[..., None], w * a


def reweight(s, u, t):
    """Theorem 1(b): for unnormalised separable weights u > 0 and any target t > 0 (both (N, M), column m a function of
    view m only), the view scores that keep every product: s'_m = u_m s_m / t_m."""
    return s * (u / t)[..., None]


def qmf_confidence(s):
    return torch.logsumexp(s, 2) / 10


def qmf_twin(s, t):
    """Theorem 1(c): QMF view logits whose confidence logsumexp / 10 is the target t != 0 and whose fusion is unchanged."""
    z = qmf_confidence(s)[..., None] * s / t[..., None]
    return z + (10 * t - torch.logsumexp(z, 2))[..., None]


def tmc_additive_scores(alphas):
    """Proposition 2: log(1 + e / K); Dempster's reduced rule adds these scores over the views."""
    return torch.log1p((alphas - 1) / alphas.shape[2])


def contribution(T, cls, reference=None):
    """Centred contribution of each view to class `cls`: T_m[cls] - mean_k T_m[k], optionally minus its value at a
    reference (M, K), the mean of T over calibration rows (Theorem 3)."""
    if reference is not None:
        T = T - reference[None]
    T = T - T.mean(2, keepdim=True)
    return T.gather(2, cls[:, None, None].expand(-1, T.shape[1], 1))[..., 0]


def swap_class_shift(y):
    """Proposition 4: total variation between the class shares and those of the donors of `toy.corrupt` (kind "swap":
    the donor is uniform over the rows of another class). It bounds |AUROC - 1/2| of every own-view score."""
    p = np.bincount(y) / len(y)
    q = np.array([sum(p[c] * p[k] / (1 - p[c]) for c in range(len(p)) if c != k) for k in range(len(p))])
    return 0.5 * float(np.abs(p - q).sum())


def group_pvalue(cal, groups, s):
    """Proposition 5: p = (1 + sum_g share of rows of group g with score >= s) / (G + 1); high score = suspicious."""
    cal, s = np.asarray(cal, float), np.asarray(s, float)
    _, g, n = np.unique(groups, return_inverse=True, return_counts=True)
    order = np.argsort(cal)
    tail = np.append(np.cumsum((1 / n[g])[order][::-1])[::-1], 0.0)
    return (1 + tail[np.searchsorted(cal[order], s, "left")]) / (len(n) + 1)


def bound_twin(eta, omega1, in_a, eps):
    """Proposition 6: a twin of the static fusion omega1 eta_1 + (1 - omega1) eta_2 (binary scores eta (N, 2), labels in
    {-1, 1}) with weights t_1 = eps on the rows where view 1 lies in A (`in_a`, a function of view 1 only), t_1 = c
    elsewhere and t_2 = 1. The constant c makes the mean of pi_1 = t_1 / (t_1 + 1) over the rows equal omega1, which needs
    omega1 < share of rows outside A. Returns the weights pi (N, 2), the twin's view scores omega_m eta_m / t_m and c."""
    eta, in_a = np.asarray(eta, float), np.asarray(in_a, bool)
    p_a = in_a.mean()
    rest = omega1 - p_a * eps / (1 + eps)
    if not 0 < rest < 1 - p_a:
        raise ValueError("needs p(A) eps / (1 + eps) < omega1 < 1 - p(A) + p(A) eps / (1 + eps)")
    c = rest / (1 - p_a - rest)
    t = np.stack([np.where(in_a, eps, c), np.ones(len(eta))], 1)
    omega = np.array([omega1, 1 - omega1])
    return t / t.sum(1, keepdims=True), omega * eta / t, c


def _pcov(a, b):
    return float((a * b).mean() - a.mean() * b.mean())


def pdf_covariance_terms(w, L):
    """Lemma 6.1: PDF's covariance part sum_m [Cov(w_m, L_m) / M - (M - 1) / M sum_{j != m} Cov(w_m, L_j)] and its Aggregate
    Covariance AC = sum_m [Cov(w_m, L_m) - (M - 1) sum_{j != m} Cov(w_m, L_j)], for weights w (N, M) and losses L (N, M)."""
    M = w.shape[1]
    own = [_pcov(w[:, m], L[:, m]) for m in range(M)]
    holo = [sum(_pcov(w[:, m], L[:, j]) for j in range(M) if j != m) for m in range(M)]
    part = sum(own[m] / M - (M - 1) / M * holo[m] for m in range(M))
    return part, sum(own[m] - (M - 1) * holo[m] for m in range(M))


def matched_exp_twin(eta):
    """Two-view illustration of Section 9.5: twin of the static fusion (eta_1 + eta_2) / 2 with targets c_m exp(-|eta_m|),
    c_2 = 1 and c_1 found by bisection so that the mean twin weights are (1/2, 1/2). Returns the weights and view scores."""
    eta = np.asarray(eta, float)
    base = np.exp(-np.abs(eta))
    lo, hi = -30.0, 30.0
    for _ in range(200):
        c = (lo + hi) / 2
        t = base * np.array([np.exp(c), 1.0])
        lo, hi = (c, hi) if (t[:, 0] / t.sum(1)).mean() < 0.5 else (lo, c)
    return t / t.sum(1, keepdims=True), 0.5 * eta / t


def _mean_matching_condition(in_a, omega):
    """Condition (Ec. 15): for every nonempty proper set U of views, (1 - P(F)) omega(U) < P(some view of U is outside its set)."""
    from itertools import combinations
    M = in_a.shape[1]
    p_f = in_a.all(1).mean()
    for r in range(1, M):
        for U in combinations(range(M), r):
            U = list(U)
            if not (1 - p_f) * omega[U].sum() < (~in_a[:, U]).any(1).mean():
                return False
    return True


def all_view_twin(eta, in_a, omega, eps):
    """Proposition 7: twin of the static fusion sum_m omega_m eta_m with targets omega'_m = eps omega_m on A_m and C_m off A_m,
    C (with C_M = 1) solved so that E[w'_m] = omega_m for every view. eta (N, M, K) or (N, M); in_a (N, M) bool.
    Returns the normalised twin weights (N, M) and the twin view scores, shaped like eta."""
    from scipy.optimize import root
    eta, in_a, omega = np.asarray(eta, float), np.asarray(in_a, bool), np.asarray(omega, float)
    if not _mean_matching_condition(in_a, omega):
        raise ValueError("no mean-matching constants: condition (Ec. 15) fails")

    def weights(theta):
        c = np.exp(np.append(theta, 0.0))
        t = np.where(in_a, eps * omega, c)
        return t, t / t.sum(1, keepdims=True)

    sol = root(lambda th: weights(th)[1].mean(0)[:-1] - omega[:-1], np.zeros(len(omega) - 1), method="hybr", tol=1e-13)
    t, w = weights(sol.x)
    if not sol.success or not np.allclose(w.mean(0), omega, atol=1e-9):
        raise ValueError("mean-matching solve did not converge")
    scale = omega / t
    return w, eta * (scale[..., None] if eta.ndim == 3 else scale)
