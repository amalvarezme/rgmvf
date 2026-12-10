"""Proof-of-concept runner: every model, every toy, every seed and training regime, every test corruption.

usage: python run.py [--seeds 10] [--jobs 22] [--out results] [--quick]

Writes results/metrics.csv (long format: toy, seed, regime, model, condition, metric, value),
results/stability.csv and results/timing.csv. All models see the identical corrupted test set of a given
(toy, seed, condition), so comparisons are paired.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from joblib import Parallel, delayed
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from explain import deletion_gap, view_shapley
from models import MODELS
from toy import GAUSS_SD, corrupt, make_toy

CONDITIONS = [("clean", 0), ("gauss", 1), ("gauss", 2), ("dropout", 1), ("swap", 1), ("drift", 1), ("spurious_shift", 1)]
ALL_MODELS = list(MODELS) + ["hgb"]
LR, WD, BATCH, MAX_EPOCHS, PATIENCE = 3e-3, 1e-4, 128, 150, 15


def split(toy, seed):
    idx = np.arange(len(toy.y))
    tr, te = train_test_split(idx, test_size=0.2, random_state=seed, stratify=toy.y)
    tr, va = train_test_split(tr, test_size=0.25, random_state=seed, stratify=toy.y[tr])
    sc = StandardScaler().fit(toy.X[tr])
    f = lambda i: sc.transform(toy.X[i]).astype(np.float32)  # noqa: E731
    return f(tr), toy.y[tr], f(va), toy.y[va], f(te), toy.y[te], te


def _aug_mask(n, M, gen):
    """Half the samples, 1..M-1 random views each."""
    k = torch.randint(1, M, (n, 1), generator=gen)
    on = torch.rand(n, 1, generator=gen) < 0.5
    rank = torch.rand(n, M, generator=gen).argsort(1).argsort(1)
    return (rank < k) & on


def augment(xb, views, gen, return_mask=False):
    """Training corruption: half the samples get Gaussian noise (sd GAUSS_SD) on 1..M-1 random views."""
    n, M = len(xb), len(views)
    mv = _aug_mask(n, M, gen)
    xb = xb.clone()
    for m, idx in enumerate(views):
        xb[:, idx] += mv[:, m : m + 1] * GAUSS_SD * torch.randn(n, len(idx), generator=gen)
    return (xb, mv) if return_mask else xb


def augment_generic(xb, views, gen):
    """Training corruption mixing Gaussian noise, zeroing and a swap with another sample of the batch (label-free).

    Same sample/view selection as `augment`; each corrupted view draws one of the three kinds at random.
    Returns (x, mask)."""
    n, M = len(xb), len(views)
    mv = _aug_mask(n, M, gen)
    kind = torch.randint(0, 3, (n, M), generator=gen)
    donor = (torch.arange(n) + torch.randint(1, max(n, 2), (n,), generator=gen)) % n
    out = xb.clone()
    for m, idx in enumerate(views):
        sel = mv[:, m]
        noise = xb[:, idx] + GAUSS_SD * torch.randn(n, len(idx), generator=gen)
        swap = xb[donor][:, idx]
        swap = torch.where((swap == xb[:, idx]).all(1, keepdim=True), noise, swap)  # identical donor: use noise
        new = torch.where((kind[:, m] == 0)[:, None], noise, torch.where((kind[:, m] == 1)[:, None], torch.zeros_like(noise), swap))
        zero_same = (kind[:, m] == 1) & (xb[:, idx] == 0).all(1)  # already zero: zeroing would change nothing
        new = torch.where(zero_same[:, None], noise, new)
        out[:, idx] = torch.where(sel[:, None], new, xb[:, idx])
    return out, mv


def train_torch(name, views, K, Xtr, ytr, Xva, yva, seed, regime, lr=LR, return_val_score=False):
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    net = MODELS[name](views, K, n_train=len(Xtr))
    opt = torch.optim.AdamW(net.parameters(), lr, weight_decay=WD)
    Xt, yt, Xv = torch.tensor(Xtr), torch.tensor(ytr), torch.tensor(Xva)
    best, bad, state, epochs = -1.0, 0, None, 0
    for ep in range(MAX_EPOCHS):
        net.train()
        perm = torch.randperm(len(Xt), generator=gen)
        for s in range(0, len(perm) - 8, BATCH):
            j = perm[s : s + BATCH]
            if regime == "aug":
                if getattr(net, "aug_kind", "gauss") == "generic":
                    xb, mask = augment_generic(Xt[j], views, gen)
                else:
                    xb, mask = augment(Xt[j], views, gen, return_mask=True)
            else:
                xb, mask = Xt[j], torch.zeros(len(j), len(views), dtype=torch.bool)
            if getattr(net, "wants_mask", False):
                net.aug_mask = mask
            loss = net.loss(net(xb), yt[j], epoch=ep, idx=j)
            opt.zero_grad()
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            score = balanced_accuracy_score(yva, net(Xv)["logp"].argmax(1).numpy())
        epochs = ep + 1
        if score > best:
            best, bad, state = score, 0, {k: v.clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= PATIENCE:
                break
    net.load_state_dict(state)
    net.eval()
    net.test_mode = True  # final test predictions (PDF applies relative calibration only here)

    def predict(Z):
        with torch.no_grad():
            out = net(torch.tensor(Z, dtype=torch.float32))
        rel = None if out["rel"] is None else out["rel"].numpy()
        return out["logp"].exp().numpy(), rel

    def relevance(Z):  # relevance channel when the model reports one, else the reliability itself
        with torch.no_grad():
            out = net(torch.tensor(Z, dtype=torch.float32))
        r = out.get("relevance", out["rel"])
        return None if r is None else r.numpy()

    predict.relevance = relevance
    predict.net = net
    if return_val_score:  # best inner-validation balanced accuracy, for the learning-rate search
        return predict, epochs, best
    return predict, epochs


def train_hgb(views, Xtr, ytr, seed, regime):
    X, y = Xtr, ytr
    if regime == "aug":
        gen = torch.Generator().manual_seed(seed)
        X = np.vstack([Xtr, augment(torch.tensor(Xtr), views, gen).numpy()])
        y = np.concatenate([ytr, ytr])
    m = HistGradientBoostingClassifier(random_state=seed).fit(X, y)
    return (lambda Z: (m.predict_proba(Z), None)), m.n_iter_


def ece(p, y, bins=15):
    conf, pred = p.max(1), p.argmax(1)
    edges = np.linspace(0, 1, bins + 1)
    e = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (conf > lo) & (conf <= hi)
        if sel.any():
            e += sel.mean() * abs((pred[sel] == y[sel]).mean() - conf[sel].mean())
    return e


def flip_labels(y, rate, K, rng):
    """Symmetric label noise: a share `rate` of labels replaced by a different class, uniformly."""
    y = y.copy()
    hit = rng.random(len(y)) < rate
    y[hit] = (y[hit] + rng.integers(1, K, hit.sum())) % K
    return y


def job(toy_name, seed, regime, model):
    t0 = time.time()
    toy = make_toy(toy_name, seed)
    Xtr, ytr, Xva, yva, Xte, yte, te_idx = split(toy, seed)
    if "_ln" in regime:  # e.g. aug_ln20: augmented training with 20 % symmetric label noise on train and val
        rate = int(regime.split("_ln")[1]) / 100
        rng_ln = np.random.default_rng(10_000 + seed)
        ytr, yva = flip_labels(ytr, rate, toy.n_classes, rng_ln), flip_labels(yva, rate, toy.n_classes, rng_ln)
        regime_train = regime.split("_ln")[0]
    else:
        regime_train = regime
    views, K = toy.views, toy.n_classes
    if model == "hgb":
        predict, epochs = train_hgb(views, Xtr, ytr, seed, regime_train)
    else:
        predict, epochs = train_torch(model, views, K, Xtr, ytr, Xva, yva, seed, regime_train)
    rows = []
    add = lambda cond, metric, value: rows.append((toy_name, seed, regime, model, cond, metric, float(value)))  # noqa: E731
    rng_base = 1000 * seed
    for c_i, (kind, k) in enumerate(CONDITIONS):
        if kind == "spurious_shift" and not toy.nuisance_cols:
            continue
        cond = kind if kind in ("clean", "spurious_shift") else f"{kind}{k}"
        Xc, mask = corrupt(Xte, yte, views, kind, k, np.random.default_rng(rng_base + c_i), toy=toy)
        p, rel = predict(Xc)
        add(cond, "bacc", 100 * balanced_accuracy_score(yte, p.argmax(1)))
        add(cond, "nll", -np.log(np.clip(p[np.arange(len(yte)), yte], 1e-12, 1)).mean())
        add(cond, "ece", 100 * ece(p, yte))
        if rel is not None and mask.any():
            add(cond, "detect_auroc", 100 * roc_auc_score(mask.ravel(), -rel.ravel()))
            if k == 1:
                add(cond, "detect_top1", 100 * (rel.argmin(1) == mask.argmax(1)).mean())
    # H5, on clean test data
    proba = lambda Z: predict(Z)[0]  # noqa: E731
    p, rel = predict(Xte)
    phi = view_shapley(proba, Xte, yte, views)
    rel_test = toy.relevant_view[te_idx] if toy.relevant_view is not None else None
    for src, score in (("shapley", phi), ("rel", rel)):
        if score is None:
            continue
        d = deletion_gap(proba, Xte, yte, views, score)
        add("clean", f"{src}_deletion_gap", 100 * d["gap"])
        add("clean", f"{src}_deletion_frac", 100 * d["frac"])
        if rel_test is not None:
            truth = np.eye(len(views), dtype=bool)[rel_test]
            add("clean", f"{src}_truth_auroc", 100 * roc_auc_score(truth.ravel(), score.ravel()))
            add("clean", f"{src}_truth_top1", 100 * (score.argmax(1) == rel_test).mean())
    if rel is not None:
        rho = [spearmanr(a, b)[0] for a, b in zip(rel, phi)]
        add("clean", "rel_shapley_spearman", np.nanmean(rho))
        add("clean", "rel_shapley_top1", 100 * (rel.argmax(1) == phi.argmax(1)).mean())
        norms = np.stack([np.linalg.norm(Xte[:, v], axis=1) for v in views], 1)
        add("clean", "rel_norm_spearman", np.nanmean([spearmanr(a, b)[0] for a, b in zip(rel, norms)]))
    return rows, (toy_name, seed, regime, model, epochs, time.time() - t0)


def stability_job(toy_name, model, model_seed):
    toy = make_toy(toy_name, 0)
    Xtr, ytr, Xva, yva, Xte, yte, _ = split(toy, 0)
    predict, _ = train_torch(model, toy.views, toy.n_classes, Xtr, ytr, Xva, yva, model_seed, "aug")
    return toy_name, model, model_seed, predict(Xte)[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--jobs", type=int, default=22)
    ap.add_argument("--out", default="results")
    ap.add_argument("--quick", action="store_true", help="1 seed, smoke run")
    ap.add_argument("--regimes", nargs="+", default=["clean", "aug", "aug_ln20", "aug_ln40"])
    ap.add_argument("--models", nargs="+", default=ALL_MODELS, help="subset of models to run")
    ap.add_argument("--stab-models", nargs="+", default=["gate", "mgcecdl", "consensus", "tmc", "qmf", "pdf"])
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    seeds = range(1 if a.quick else a.seeds)
    J = [(t, s, r, m) for t in ("blocks", "latent") for s in seeds for r in a.regimes for m in a.models]
    res = Parallel(a.jobs, verbose=0)(delayed(job)(*j) for j in J)
    pd.DataFrame([r for rows, _ in res for r in rows], columns="toy seed regime model condition metric value".split()).to_csv(out / "metrics.csv", index=False)
    pd.DataFrame([t for _, t in res], columns="toy seed regime model epochs seconds".split()).to_csv(out / "timing.csv", index=False)
    if not a.quick:
        S = Parallel(a.jobs)(delayed(stability_job)(t, m, 100 + s) for t in ("blocks", "latent") for m in a.stab_models for s in range(5))
        rows = []
        for t in ("blocks", "latent"):
            for m in a.stab_models:
                R = [r for tt, mm, _, r in S if tt == t and mm == m]
                pairs = [spearmanr(R[i].ravel(), R[j].ravel())[0] for i in range(5) for j in range(i + 1, 5)]
                rows.append((t, m, float(np.mean(pairs)), float(np.min(pairs))))
        pd.DataFrame(rows, columns="toy model mean_pairwise_spearman min_pairwise_spearman".split()).to_csv(out / "stability.csv", index=False)
    print("wrote", out)


if __name__ == "__main__":
    main()
