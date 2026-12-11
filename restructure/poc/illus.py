"""Illustrative run I1 of protocol v03 (experiments/mgcecdl-rgate-v03.md, Sections 9-10).

Three real datasets, regime `clean`, seed 42, all five outer folds, arms rgate10, late_avg, gate and tmc, with the
learning rates and early stopping of the main campaign. It records, per epoch, every loss term of rgate10 (the total
for the other arms) on the training and validation splits and the validation balanced accuracy; and, per test sample
and test condition, the label, the fused class probabilities, the per-view fusion weight and the failure and
relevance channels. Nothing here enters a statistical test.

  python illus.py run  [--out results_illus_v03] [--jobs 20]
  python illus.py probe                       # timing probe: forage, fold 0, all four arms
  python illus.py synth                       # graded synthetic set, seed 42: per-view failure score by quality
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from joblib import Parallel, delayed
from sklearn.metrics import balanced_accuracy_score

from models import MODELS, RGateConflict, RGateRelevance
from real import DATASETS, conditions, fold_indices, inner_split, load_dataset, standardize
from run import BATCH, MAX_EPOCHS, PATIENCE, WD, augment, augment_generic
from toy import corrupt

ARMS = ["rgate10", "late_avg", "gate", "tmc"]
SEED = 42
REGIME = "clean"


def rgate10_terms(net, out, y) -> dict:
    """The loss of RGateAgree (rgate10) split into its terms, in the order and with the random draws of
    RGate.loss followed by RGateConflict.loss, so that sum(terms) equals net.loss(out, y) under the same RNG state."""
    t = {"fused_nll": F.nll_loss(out["logp"], y)}
    M = net.M
    lt = out["lp"].gather(2, y[:, None, None].expand(-1, M, 1))[..., 0]
    t["view_nll"] = -(lt.mean(0).sum() if net.pv is None else net.pv * lt.mean())
    if net.use_probe:
        lpp = out["lp_probe"]
        t["probe_nll"] = -lpp.gather(2, y[:, None, None].expand(-1, M, 1))[..., 0].mean(0).sum()
    if net.sup and net.aug_mask is not None:
        t["gate_bce"] = net.sup_weight * F.binary_cross_entropy_with_logits(out["gate_logit"], net.gate_target(out, y))
    src = out["lp_probe"] if out.get("lp_probe") is not None else out["lp"]
    ls = src.gather(2, y[:, None, None].expand(-1, M, 1))[..., 0].detach()
    tgt = F.softmax(ls / net.conflict_tau, 1)
    t["conflict_kl"] = (tgt * (torch.log(tgt.clamp(min=1e-8)) - F.log_softmax(out["conflict_logit"], 1))).sum(1).mean()
    if net.vdrop > 0:
        w = out["weight"]
        keep = torch.rand_like(w) >= net.vdrop
        none = ~keep.any(1)
        keep[none, torch.randint(0, M, (int(none.sum()),))] = True
        t["vdrop_nll"] = net.vdrop_weight * F.nll_loss(net.fuse(out["lp"], w * keep), y)
    return t


def has_terms(net) -> bool:
    """rgate10_terms reproduces RGate.loss followed by RGateConflict.loss, so it applies to every RGateConflict arm
    (rgate9_vdrop, rgate10 and the E-A1 variants) except RGateRelevance, whose loss adds a Shapley term."""
    return isinstance(net, RGateConflict) and not isinstance(net, RGateRelevance)


def loss_terms(arm, net, out, y, epoch) -> dict:
    if has_terms(net):
        t = rgate10_terms(net, out, y)
        t["total"] = sum(t.values())
        return t
    return {"total": net.loss(out, y, epoch=epoch)}


def train_logged(arm, views, K, Xtr, ytr, Xva, yva, seed, lr, regime="clean"):
    """run.train_torch for regime `clean` or `aug` (the same batches, augmentation draws and early stopping), plus a
    per-epoch history. The validation pass restores the global RNG state, so the trained model is the one
    run.train_torch trains (tests/test_e_a1.py)."""
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    net = MODELS[arm](views, K, n_train=len(Xtr))
    opt = torch.optim.AdamW(net.parameters(), lr, weight_decay=WD)
    Xt, yt, Xv, yv = torch.tensor(Xtr), torch.tensor(ytr), torch.tensor(Xva), torch.tensor(yva)
    best, bad, state, hist = -1.0, 0, None, []
    for ep in range(MAX_EPOCHS):
        net.train()
        perm = torch.randperm(len(Xt), generator=gen)
        acc, n = {}, 0
        for s in range(0, len(perm) - 8, BATCH):
            j = perm[s: s + BATCH]
            if regime == "aug":
                if getattr(net, "aug_kind", "gauss") == "generic":
                    xb, mask = augment_generic(Xt[j], views, gen)
                else:
                    xb, mask = augment(Xt[j], views, gen, return_mask=True)
            else:
                xb, mask = Xt[j], torch.zeros(len(j), len(views), dtype=torch.bool)
            if getattr(net, "wants_mask", False):
                net.aug_mask = mask
            terms = loss_terms(arm, net, net(xb), yt[j], ep)
            opt.zero_grad()
            terms["total"].backward()
            opt.step()
            for k, v in terms.items():
                acc[k] = acc.get(k, 0.0) + float(v.detach()) * len(j)
            n += len(j)
        net.eval()
        rng = torch.get_rng_state()
        with torch.no_grad():
            if getattr(net, "wants_mask", False):
                net.aug_mask = torch.zeros(len(Xv), len(views), dtype=torch.bool)
            out = net(Xv)
            score = balanced_accuracy_score(yva, out["logp"].argmax(1).numpy())
            vterms = {k: float(v) for k, v in loss_terms(arm, net, out, yv, ep).items()}
        torch.set_rng_state(rng)
        row = {"epoch": ep + 1, "val_bacc": 100 * score}
        row.update({f"train_{k}": v / n for k, v in acc.items()})
        row.update({f"val_{k}": v for k, v in vterms.items()})
        hist.append(row)
        if score > best:
            best, bad, state = score, 0, {k: v.clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= PATIENCE:
                break
    net.load_state_dict(state)
    net.eval()
    net.test_mode = True
    return net, hist


def _outputs(net, Z):
    with torch.no_grad():
        out = net(torch.tensor(Z, dtype=torch.float32))
    get = lambda k: None if out.get(k) is None else out[k].numpy()  # noqa: E731
    w = out.get("weight", out.get("rel"))
    return {"p": out["logp"].exp().numpy(), "rel": get("rel"), "relevance": get("relevance"),
            "weight": None if w is None else w.numpy()}


def job(slug, root, arm, fold, lr, out_dir):
    t0 = time.time()
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, SEED, fold)
    itr, iva = inner_split(ds, tr, SEED)
    Z = standardize(ds.X, tr)
    net, hist = train_logged(arm, ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], SEED, lr)
    Xte, yte = Z[te], ds.y[te]
    arrays = {"te": te, "y": yte}
    rng0 = 1_000_003 * SEED + 1009 * fold  # the campaign's per-condition corruption seeds (real.main_job)
    for i, (kind, k) in enumerate(conditions(len(ds.views))):
        cond = kind if kind == "clean" else f"{kind}{k}"
        Xc, mask = corrupt(Xte, yte, ds.views, kind, k, np.random.default_rng(rng0 + i))
        arrays[f"{cond}|mask"] = mask
        for key, val in _outputs(net, Xc).items():
            if val is not None:
                arrays[f"{cond}|{key}"] = val.astype(np.float32)
    tag = f"{slug}|{arm}|{fold}"
    np.savez_compressed(out_dir / f"{tag}.npz", **arrays)
    h = pd.DataFrame(hist)
    h.insert(0, "fold", fold)
    h.insert(0, "arm", arm)
    h.insert(0, "dataset", slug)
    p = arrays["clean|p"]
    return h, (slug, arm, fold, len(hist), 100 * balanced_accuracy_score(yte, p.argmax(1)), time.time() - t0)


def learning_rates(root_poc: Path) -> dict:
    """rgate10 from its own search (results_real_v4), the baselines from the campaign search (results_real_v3, the
    same values as results_real/lr.json for these arms)."""
    lr = json.loads((root_poc / "results_real_v3" / "lr.json").read_text())
    for slug, v in json.loads((root_poc / "results_real_v4" / "lr.json").read_text()).items():
        lr[slug]["rgate10"] = v["rgate10"]
    return lr


def synth(out: Path, seed: int = 42, n: int = 6000):
    """Figure I-d3 raw material: per-view failure score and quality code on the graded set's test split, for rgate10
    and the Bayes reference, with the split, standardisation and training of synth_graded.job."""
    from run import train_torch
    from synth_graded import bayes_posterior, make_graded

    g = make_graded(seed, n)
    perm = np.random.default_rng(seed).permutation(n)
    te, va, tr = perm[: int(0.3 * n)], perm[int(0.3 * n): int(0.45 * n)], perm[int(0.45 * n):]
    mean, sd = g.X[tr].mean(0), g.X[tr].std(0) + 1e-6
    Z = ((g.X - mean) / sd).astype(np.float32)
    predict, _ = train_torch("rgate10", g.views, 3, Z[tr], g.y[tr], Z[va], g.y[va], seed, "aug")
    _, rel = predict(Z[te])
    from synth_graded import BAD_MISLEAD, BAD_NOISE
    _, pz = bayes_posterior(g, g.X[te])
    bayes = 1.0 - pz[..., BAD_NOISE] - pz[..., BAD_MISLEAD]
    np.savez_compressed(out / f"graded|seed{seed}.npz", quality=g.quality[te], rgate10=rel.astype(np.float32),
                        bayes=bayes.astype(np.float32), y=g.y[te])


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["run", "probe", "synth"])
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_illus_v03")
    ap.add_argument("--jobs", type=int, default=20)
    a = ap.parse_args()
    here = Path(__file__).resolve().parent
    lr = learning_rates(here)
    if a.stage == "synth":
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        synth(out)
        return
    if a.stage == "probe":
        specs = [("forage-grasses-drought", arm, 0) for arm in ARMS]
        out = Path(a.out + "_probe")
    else:
        specs = [(slug, arm, f) for slug in DATASETS for arm in ARMS for f in range(5)]
        out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    res = Parallel(a.jobs)(delayed(job)(s, a.root, arm, f, lr[s][arm], out) for s, arm, f in specs)
    pd.concat([h for h, _ in res]).to_csv(out / "history.csv", index=False)
    pd.DataFrame([t for _, t in res], columns="dataset arm fold epochs clean_bacc seconds".split()).to_csv(
        out / "timing.csv", index=False)
    print(pd.read_csv(out / "timing.csv").to_string(index=False))


if __name__ == "__main__":
    cli()
