"""E-P1, partially missing views (protocol rebuilt-v04, Section 7A, [exp:E-P1]; coauthor comment C18f).

A view with some entries missing is imputed with the training mean (0 after standardization), so its energy drops and
it is not all-zero: neither the one-sided energy term nor the zero check of the failure score can see it. This script
retrains the arms of the main campaign in regime `aug` (same folds, seeds, learning rates, early stopping), corrupts
the clean test fold at test time and scores

* `partial<share>_<k>`: a share (25, 50, 75 %) of the observed features of k views is set to 0, at least one, never all;
* `attenuation1`: one view multiplied by 0.5;
* `partial_natural`: the rows with a partly observed view (WBMD), descriptive;
* the conditions of Section 5, to read the cost of each score variant and to check that the networks are the
  campaign's (the clean balanced accuracy must equal the stored one).

Detection AUROC is computed over the views present in the row: a wholly missing view is neither positive nor negative.

usage: python partial.py probe|run|report [--jobs N] [--out results_partial]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.metrics import balanced_accuracy_score, roc_auc_score

from real import DATASETS, SEEDS, conditions, fold_indices, inner_split, load_dataset, standardize
from report_real import corrected_ttest, holm
from run import train_torch
from toy import corrupt
from v5_common import ALPHA, TEST_NAME, write_json, write_table

__provenance__ = {
    "experiments": ["partial_blanks_the_share_of_observed_features_never_all", "half_the_views_are_chosen_among_eligible",
                    "absent_views_enter_neither_class", "one_sided_misses_and_two_sided_sees_a_low_energy",
                    "clean_rows_reproduce_the_campaign"],
    "sections": ["E-P1"],
}

ARMS = ["rgate10", "poe_agree", "gate", "tmc", "qmf", "pdf", "mgcecdl", "consensus_mreg"]
SHARES = (25, 50, 75)
ATTENUATION = 0.5
PRIMARY = "partial50_1"
PUBLISHED, TWO_SIDED = "published", "two-sided"
LABELS = {PUBLISHED: "published score", "agreement": "agreement term alone", "energy": "energy term alone",
          TWO_SIDED: "two-sided score", "sensor1": "sensor check, one-sided", "sensor2": "sensor check, two-sided",
          "poe_agree": "poe_agree", "gate": "gate", "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "mgcecdl": "mgcecdl",
          "consensus_mreg": "consensus_mreg", "zero-share": "zero-share reference"}
STREAM = 7_000_003  # offset of this experiment's corruption seeds; the campaign's own streams are left alone


def blank_partial(X, views, share, k, rng):
    """Set round(share * observed) features of k eligible views per row to 0; at least one, never all.

    A view is eligible in a row when at least two of its features are observed (non-zero after standardization).
    Returns (X_corrupted, mask[N, M])."""
    Xc = np.asarray(X).copy()
    obs = [Xc[:, v] != 0 for v in views]
    eligible = np.stack([o.sum(1) >= 2 for o in obs], 1)
    mask = np.zeros(eligible.shape, bool)
    for n in range(len(Xc)):
        cand = np.where(eligible[n])[0]
        for m in rng.choice(cand, size=min(k, len(cand)), replace=False):
            idx = np.asarray(views[m])[obs[m][n]]
            d = int(np.clip(math.floor(share * len(idx) + 0.5), 1, len(idx) - 1))
            Xc[n, rng.choice(idx, size=d, replace=False)] = 0.0
            mask[n, m] = True
    return Xc, mask


def attenuate(X, views, rng, factor=ATTENUATION):
    """Multiply one present view per row by `factor`."""
    Xc = np.asarray(X).copy()
    present = np.stack([(Xc[:, v] != 0).any(1) for v in views], 1)
    mask = np.zeros(present.shape, bool)
    for n in range(len(Xc)):
        m = rng.choice(np.where(present[n])[0])
        Xc[n, views[m]] *= factor
        mask[n, m] = True
    return Xc, mask


def natural_partial(Xraw, views):
    return np.stack([np.isnan(Xraw[:, v]).any(1) & ~np.isnan(Xraw[:, v]).all(1) for v in views], 1)


def present_auroc(mask, rel, X, views):
    """Detection AUROC over the views with at least one non-zero feature; nan when one class is empty."""
    keep = np.stack([(X[:, v] != 0).any(1) for v in views], 1)
    y, s = mask[keep], -rel[keep]
    return 100 * roc_auc_score(y, s) if y.any() and not y.all() else np.nan


def zero_share(X, views):
    return -np.stack([(X[:, v] == 0).mean(1) for v in views], 1)


def test_sets(ds, Z, te, seed, fold):
    """(condition, X, mask): the campaign's conditions with the campaign's seeds, then the ones of E-P1."""
    Xte, yte, M = Z[te], ds.y[te], len(ds.views)
    rng0 = 1_000_003 * seed + 1009 * fold
    for i, (kind, k) in enumerate(conditions(M)):
        yield (kind if kind == "clean" else f"{kind}{k}",
               *corrupt(Xte, yte, ds.views, kind, k, np.random.default_rng(rng0 + i)))
    for i, (share, k) in enumerate((s, k) for s in SHARES for k in sorted({1, math.ceil(M / 2)})):
        yield f"partial{share}_{k}", *blank_partial(Xte, ds.views, share / 100, k, np.random.default_rng([STREAM, rng0, i]))
    yield "attenuation1", *attenuate(Xte, ds.views, np.random.default_rng([STREAM, rng0, 99]))


def job(slug, root, arm, seed, fold, lr):
    import torch

    from illus import train_logged
    from models import SensorCheck, failure_scores

    t0 = time.time()
    ds = load_dataset(slug, root)
    tr, te = fold_indices(ds, seed, fold)
    itr, iva = inner_split(ds, tr, seed)
    Z = standardize(ds.X, tr)
    data = (ds.views, ds.K, Z[itr], ds.y[itr], Z[iva], ds.y[iva], seed)
    net, predict, sensors = None, None, {}
    if arm == "rgate10":  # the network itself, to read the terms of its score
        net, hist = train_logged(arm, *data, lr, regime="aug")
        epochs = len(hist)
        sensors = {"sensor1": SensorCheck(ds.views).fit(Z[itr]), "sensor2": SensorCheck(ds.views, two_sided=True).fit(Z[itr])}
    else:  # the campaign's own trainer: QMF's loss needs the sample index, which train_logged does not pass
        predict, epochs = train_torch(arm, *data, "aug", lr=lr)[:2]
    rows, yte = [], ds.y[te]

    def scores(X):
        if net is None:
            p, rel = predict(X)
            return p, {arm: rel}
        with torch.no_grad():
            out = net(torch.tensor(X, dtype=torch.float32))
        p = out["logp"].exp().numpy()
        agree, z, zero = out["agree"], out["typ_one"], out["zero_view"]
        f = failure_scores(agree, z, zero)
        rel = {PUBLISHED: out["rel"], "agreement": f["agreement"], "energy": f["energy"],
               TWO_SIDED: failure_scores(agree, z.abs(), zero)["two_signal"]}
        rel = {k: v.numpy() for k, v in rel.items()}
        rel.update({k: np.asarray(s.score(X)) for k, s in sensors.items()})
        rel["zero-share"] = zero_share(X, ds.views)
        return p, rel

    def record(cond, X, mask, y, acc=True):
        p, rel = scores(X)
        if acc:
            rows.append((slug, seed, fold, arm, cond, "bacc", 100 * balanced_accuracy_score(y, p.argmax(1))))
        if mask.any():
            rows.extend((slug, seed, fold, s, cond, "detect_auroc", present_auroc(mask, r, X, ds.views))
                        for s, r in rel.items())

    for cond, X, mask in test_sets(ds, Z, te, seed, fold):
        record(cond, X, mask, yte)
    nat = natural_partial(ds.X[te], ds.views)
    sub = nat.any(1)
    if sub.sum() >= 20:
        record("partial_natural", Z[te][sub], nat[sub], yte[sub], acc=False)
        rows.append((slug, seed, fold, arm, "partial_natural", "n_rows", float(sub.sum())))
    return rows, (slug, seed, fold, arm, epochs, time.time() - t0)


def learning_rates(here: Path) -> dict:
    base = json.loads((here / "results_real/lr.json").read_text())
    own = json.loads((here / "results_real_v5/ablation_config.json").read_text())["lr"]
    return {s: {a: (own if a in ("rgate10", "poe_agree") else base)[s][a] for a in ARMS} for s in DATASETS}


def stored_clean(here: Path) -> pd.Series:
    """Clean balanced accuracy of the main campaign (baselines), the confirmation run (rgate10) and E-A1 (poe_agree)."""
    files = {"results_real/main_metrics.csv": [a for a in ARMS if a not in ("rgate10", "poe_agree")],
             "results_real_v4/main_metrics.csv": ["rgate10"], "results_real_v5/ablation_metrics.csv": ["poe_agree"]}
    parts = []
    for f, arms in files.items():
        m = pd.read_csv(here / f)
        parts.append(m[(m.regime == "aug") & m.arm.isin(arms) & (m.condition == "clean") & (m.metric == "bacc")])
    return pd.concat(parts).set_index(["dataset", "seed", "fold", "arm"]).value


def check_clean(m: pd.DataFrame, stored: pd.Series, tol=1e-6) -> pd.DataFrame:
    """The rows whose clean balanced accuracy differs from the stored one (empty when the networks are the same)."""
    c = m[(m.condition == "clean") & (m.metric == "bacc")].set_index(["dataset", "seed", "fold", "arm"]).value
    d = pd.DataFrame({"now": c, "stored": stored.reindex(c.index)})
    return d[~((d.now - d.stored).abs() <= tol)]


def family(m, metric, pairs, name, label):
    """Holm over datasets: pairs(g) -> paired differences of one dataset."""
    rows = []
    for ds in DATASETS:
        d = pairs(m[(m.dataset == ds) & (m.metric == metric)])
        if d is not None and len(d) >= 3:
            rows.append({"family": name, "dataset": ds, **corrected_ttest(d, 0.25)})
    for r, a in zip(rows, holm([r["p"] for r in rows]) if rows else []):
        r["p_holm"] = float(a)
        r["comparison"] = f"{label}, {r['dataset']}"
    return rows


def series(g, arm, cond):
    return g[(g.arm == arm) & (g.condition == cond)].set_index(["seed", "fold"]).value.dropna().sort_index()


def analyse(m: pd.DataFrame) -> pd.DataFrame:
    """The three criteria of E-P1 on every condition; `help` also on the campaign's conditions (the cost of the change)."""
    rows = []
    half = {"1": "one view", "h": "half the views"}
    m = m.assign(condition=[c if c.endswith("_1") or "_" not in c or c == "partial_natural" else c.rsplit("_", 1)[0] + "_h"
                            for c in m.condition.str.replace(r"^(gauss|dropout|drift)([2-9])$", r"\1_\2", regex=True)])
    new = [f"partial{s}_{k}" for k in half for s in SHARES] + ["attenuation1"]
    for c in new:
        rows += family(m, "detect_auroc", lambda g: (series(g, PUBLISHED, c) - 50).to_numpy(), f"a|{c}",
                       f"published score against chance, {c}")
        rows += family(m, "bacc", lambda g: (series(g, "rgate10", c) - series(g, "rgate10", "clean")).to_numpy(), f"b|{c}",
                       f"rgate10 balanced accuracy against clean, {c}")
    for c in new + ["gauss1", "gauss_h", "swap1", "drift1", "drift_h"]:
        rows += family(m, "detect_auroc", lambda g: (series(g, TWO_SIDED, c) - series(g, PUBLISHED, c)).to_numpy(), f"c|{c}",
                       f"two-sided against published score, {c}")
    return pd.DataFrame(rows)


def verdicts(t: pd.DataFrame) -> dict:
    p = t[t.family.str.endswith("|" + PRIMARY)].assign(sig=lambda d: d.p_holm < ALPHA)
    pick = lambda f: p[p.family.str.startswith(f + "|")].set_index("dataset")  # noqa: E731
    a, b, c = pick("a"), pick("b"), pick("c")
    gain = [d for d, r in c.iterrows() if r.sig and r["mean"] > 0]
    return {"primary_condition": PRIMARY, "blind_spot_confirmed": [d for d, r in a.iterrows() if not (r.sig and r["mean"] > 0)],
            "accuracy_drop": [d for d, r in b.iterrows() if r.sig and r["mean"] < 0],
            "two_sided_gain": gain, "two_sided_helps": len(gain) >= 2}


def report(out: Path) -> dict:
    m = pd.read_csv(out / "partial_metrics.csv")
    det = m[(m.metric == "detect_auroc") & m.arm.isin(LABELS)]
    g = det.groupby(["arm", "dataset", "condition"]).value.agg(["mean", "std", "count"]).reset_index()
    g["order"] = g.arm.map({a: i for i, a in enumerate(LABELS)})
    g = g.sort_values(["dataset", "condition", "order"])
    write_table(pd.DataFrame({"Score": g.arm.map(LABELS), "Dataset": g.dataset, "Condition": g.condition,
                              "Detection AUROC mean": g["mean"], "sd": g["std"], "n": g["count"]}),
                out / "table_p1a", "Table P1a, detection of a partially missing view",
                "AUROC over the views present in the row; mean and sd over the 25 fold x seed pairs, regime aug.")
    t = analyse(m)
    write_table(t[["comparison", "mean", "ci_lo", "ci_hi", "t", "p", "p_holm", "n"]], out / "table_p1b",
                "Table P1b, significance", f"{TEST_NAME}; Holm over the datasets within each condition; alpha {ALPHA}.", nd=3)
    acc = m[m.metric == "bacc"].groupby(["arm", "dataset", "condition"]).value.agg(["mean", "std"]).reset_index()
    write_table(acc, out / "table_p1c", "Balanced accuracy of every arm and condition")
    v = verdicts(t)
    write_json(out / "verdicts.json", v)
    return v


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["probe", "run", "report"])
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_partial")
    ap.add_argument("--jobs", type=int, default=22)
    a = ap.parse_args(argv)
    here, out = Path(__file__).resolve().parent, Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.stage == "report":
        print(json.dumps(report(out), indent=1))
        return 0
    lrs = learning_rates(here)
    pairs = [(42, 0)] if a.stage == "probe" else [(s, f) for s in SEEDS for f in range(5)]
    jobs = [(d, a.root, arm, s, f, lrs[d][arm]) for s, f in pairs for d in DATASETS for arm in ARMS]
    t0 = time.time()
    R = Parallel(a.jobs)(delayed(job)(*j) for j in jobs)
    m = pd.DataFrame([r for rows, _ in R for r in rows], columns="dataset seed fold arm condition metric value".split())
    t = pd.DataFrame([x for _, x in R], columns="dataset seed fold arm epochs seconds".split())
    tag = "probe" if a.stage == "probe" else "partial"
    m.to_csv(out / f"{tag}_metrics.csv", index=False)
    t.to_csv(out / f"{tag}_timing.csv", index=False)
    bad = check_clean(m, stored_clean(here))
    print(f"{len(jobs)} networks, wall {time.time() - t0:.0f} s, cpu {t.seconds.sum():.0f} s; clean rows that differ: {len(bad)}")
    if len(bad):
        print(bad.to_string())
        return 1
    if a.stage == "run":
        print(json.dumps(report(out), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
