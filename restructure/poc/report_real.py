"""Report for the real-dataset campaign under the approved protocol (sections-restructure/06-methods.md, sections 7-9).

usage: python report_real.py [--out results_real]

Reads <out>/main_metrics.csv and, when present, <out>/shift.csv; writes <out>/REPORT.md and <out>/significance.csv.
Two arms on the same repeated group CV: corrected repeated k-fold t-test over the fold x seed pairs (Nadeau and
Bengio 2003, variance correction with n_test/n_train = 1/4), Holm within each dataset x regime x condition family.
Ablations: Friedman test over dataset x condition blocks, Holm post-hoc against the proposal (Wilcoxon on blocks).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

PROPOSAL = "consensus_mreg"
BASELINES = ["concat", "late_avg", "hgb", "tmc", "qmf", "pdf", "gate", "mgcecdl"]
PUBLISHED = ["tmc", "qmf", "pdf"]
ABLATIONS = ["consensus_mreg_notyp", "consensus_mreg_noagr", "consensus_mreg_nodistill", "consensus_typ_nores",
             "consensus_mreg_gce", "consensus_mreg_masked"]
UNSEEN = ["dropout1", "swap1", "drift1"]
ALPHA = 0.05


def corrected_ttest(d, ratio: float):
    """Corrected resampled t-test on paired differences d (proposal minus other), J = len(d) train/test pairs."""
    d = np.asarray(d, float)
    J, m, s2 = len(d), d.mean(), d.var(ddof=1)
    se = np.sqrt((1 / J + ratio) * s2)
    if se == 0:
        p = 1.0 if m == 0 else 0.0
        return {"mean": m, "t": np.inf * np.sign(m) if m else 0.0, "p": p, "ci_lo": m, "ci_hi": m, "n": J}
    t = m / se
    half = stats.t.ppf(0.975, J - 1) * se
    return {"mean": m, "t": t, "p": 2 * stats.t.sf(abs(t), J - 1), "ci_lo": m - half, "ci_hi": m + half, "n": J}


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, (len(p) - i) * p[j])
        adj[j] = min(run, 1.0)
    return adj


def jonckheere(groups):
    """Jonckheere-Terpstra test for an increasing trend across ordered groups; one-sided p, normal approximation."""
    groups = [np.asarray(g, float) for g in groups]
    J = sum(((a[:, None] < b[None, :]).sum() + 0.5 * (a[:, None] == b[None, :]).sum())
            for i, a in enumerate(groups) for b in groups[i + 1:])
    n = np.array([len(g) for g in groups])
    N = n.sum()
    mu = (N ** 2 - (n ** 2).sum()) / 4
    var = (N ** 2 * (2 * N + 3) - (n ** 2 * (2 * n + 3)).sum()) / 72
    z = (J - mu) / np.sqrt(var)
    return z, stats.norm.sf(z)


def h5_extra(out: Path, root: str = "../..", extra=()):
    """Stability of the per-sample weights across seeds, and the forage thermal plausibility test (protocol 6)."""
    from real import load_dataset

    files = [d / "main_rel.npz" for d in (out, *extra) if (d / "main_rel.npz").exists()]
    if not files:
        return [], None
    z = {}
    for f in files:
        with np.load(f) as part:
            z.update({k: part[k] for k in part.files})
    keys = sorted({k.rsplit("|", 1)[0] for k in z})
    rows, plaus = [], None
    for ds in sorted({k.split("|")[0] for k in keys}):
        meta = load_dataset(ds, root)
        for arm in sorted({k.split("|")[1] for k in keys if k.startswith(ds + "|")}):
            W = {}
            for k in keys:
                d_, a_, seed, _ = k.split("|")
                if d_ == ds and a_ == arm:
                    w = W.setdefault(int(seed), np.full((len(meta.y), len(meta.views)), np.nan))
                    w[z[k + "|idx"]] = z[k + "|rel"]
            seeds = sorted(W)
            rho = [np.nanmean([stats.spearmanr(W[a][:, v], W[b][:, v], nan_policy="omit")[0] for v in range(len(meta.views))])
                   for i, a in enumerate(seeds) for b in seeds[i + 1:]]
            rows.append({"dataset": ds, "arm": arm, "stability": float(np.nanmean(rho))})
            if ds == "forage-grasses-drought" and arm == PROPOSAL:
                th = meta.view_names.index("thermal")
                w = np.nanmean(np.stack([W[s][:, th] for s in seeds]), 0)
                cell = pd.DataFrame({"g": meta.groups, "y": meta.y, "w": w}).dropna().groupby(["g", "y"]).w.mean().reset_index()
                zj, pj = jonckheere([cell[cell.y == c].w.to_numpy() for c in sorted(cell.y.unique())])
                plaus = {"z": zj, "p_one_sided": pj, "cells": len(cell),
                         "mean_by_class": cell.groupby("y").w.mean().round(4).to_dict()}
    return rows, plaus


def paired(df, a, b):
    x = df[df.arm == a].set_index(["seed", "fold"]).value
    y = df[df.arm == b].set_index(["seed", "fold"]).value
    j = x.index.intersection(y.index)
    return (x[j] - y[j]).to_numpy()


def significance(m: pd.DataFrame, metric: str, others) -> pd.DataFrame:
    rows = []
    sub = m[m.metric == metric]
    for (ds, reg, cond), g in sub.groupby(["dataset", "regime", "condition"]):
        fam = []
        for o in others:
            if PROPOSAL not in g.arm.values or o not in g.arm.values:
                continue
            d = paired(g, PROPOSAL, o)
            if len(d) < 3:
                continue
            fam.append({"dataset": ds, "regime": reg, "condition": cond, "metric": metric,
                        "comparison": f"{PROPOSAL} - {o}", "other": o, "test": "corrected t (NB03)",
                        **corrected_ttest(d, 0.25)})
        if fam:
            adj = holm([r["p"] for r in fam])
            for r, a in zip(fam, adj):
                r["p_holm"] = a
            rows += fam
    return pd.DataFrame(rows)


def friedman_ablation(m: pd.DataFrame, metric="bacc", regime="aug"):
    arms = [PROPOSAL] + ABLATIONS
    sub = m[(m.metric == metric) & (m.regime == regime) & m.arm.isin(arms) & (m.condition != "natural")]
    block = sub.groupby(["dataset", "condition", "arm"]).value.mean().unstack("arm").dropna(axis=1, how="all").dropna()
    if block.shape[1] < 3 or len(block) < 3:
        return None, None
    chi, p = stats.friedmanchisquare(*[block[c] for c in block])
    ranks = block.rank(axis=1, ascending=False).mean()
    post = []
    for c in block.columns:
        if c == PROPOSAL:
            continue
        diff = block[PROPOSAL] - block[c]
        pw = stats.wilcoxon(diff)[1] if (diff != 0).any() else 1.0
        post.append({"ablation": c, "mean_diff": diff.mean(), "p": pw})
    post = pd.DataFrame(post)
    post["p_holm"] = holm(post.p)
    return {"chi2": chi, "p": p, "blocks": len(block), "ranks": ranks.sort_values()}, post


def fmt(x, nd=1):
    return "—" if pd.isna(x) else f"{x:.{nd}f}"


def cli():
    global PROPOSAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results_real")
    ap.add_argument("--extra", nargs="*", default=[], help="more result folders whose arms are added (main, shift, rel)")
    ap.add_argument("--proposal", default="consensus_mreg")
    ap.add_argument("--report", default="REPORT.md")
    args = ap.parse_args()
    PROPOSAL = args.proposal
    out, extra = Path(args.out), [Path(e) for e in args.extra]
    m = pd.concat([pd.read_csv(d / "main_metrics.csv") for d in (out, *extra)], ignore_index=True)
    L = ["# Real-dataset campaign report", "",
         f"Proposal arm: {PROPOSAL}. Protocol: sections-restructure/06-methods.md. Means over seed x fold pairs; significance with the corrected "
         "repeated k-fold t-test (n_test/n_train = 1/4) and Holm within each dataset x regime x condition family.", ""]

    others = BASELINES + (["consensus_mreg"] if PROPOSAL != "consensus_mreg" else [])
    sig = pd.concat([significance(m, k, others) for k in ("bacc", "detect_auroc", "nll")], ignore_index=True)
    sig.to_csv(out / args.report.replace("REPORT", "significance").replace(".md", ".csv"), index=False)

    agg = m.groupby(["dataset", "regime", "condition", "arm", "metric"]).value.agg(["mean", "std", "count"]).reset_index()
    for title, metric in (("A. Balanced accuracy (%)", "bacc"), ("C. Detection AUROC (%)", "detect_auroc"),
                          ("B. NLL", "nll"), ("B. ECE (%)", "ece")):
        L += [f"## {title}", ""]
        for (ds, reg), g in agg[agg.metric == metric].groupby(["dataset", "regime"]):
            t = g.pivot(index="arm", columns="condition", values="mean")
            L += [f"### {ds} / {reg}", "", t.round(2 if metric == "nll" else 1).to_markdown(), ""]

    L += ["## Hypothesis read-out (regime aug unless stated)", ""]
    s = sig[sig.regime == "aug"]
    for ds in sorted(m.dataset.unique()):
        L += [f"### {ds}", ""]
        for cond in UNSEEN + ["natural"]:
            r = s[(s.dataset == ds) & (s.condition == cond) & (s.metric == "bacc") & s.other.isin(PUBLISHED)]
            if r.empty:
                continue
            worst = r.loc[r.p_holm.idxmax()]
            win = (r["mean"] > 0).all() and (r.p_holm < ALPHA).all()
            L.append(f"- H1 {cond}: proposal minus best published arm, min diff {fmt(r['mean'].min(), 2)} pts; "
                     f"max adjusted p {worst.p_holm:.3g} -> {'supported' if win else 'not supported here'}")
        for cond in ("dropout1", "swap1", "drift1", "gauss1"):
            a = agg[(agg.dataset == ds) & (agg.regime == "aug") & (agg.condition == cond) & (agg.metric == "detect_auroc")]
            if a.empty or PROPOSAL not in a.arm.values:
                continue
            mine = a[a.arm == PROPOSAL]["mean"].iloc[0]
            best = a[a.arm.isin(PUBLISHED)]["mean"].max()
            L.append(f"- H2 {cond}: proposal AUROC {fmt(mine)} vs best published {fmt(best)}")
        c = agg[(agg.dataset == ds) & (agg.regime == "aug") & (agg.condition == "clean") & (agg.metric == "bacc")]
        if not c.empty and PROPOSAL in c.arm.values:
            gap = c[c.arm == PROPOSAL]["mean"].iloc[0] - c[c.arm != PROPOSAL]["mean"].max()
            L.append(f"- H1 clean-accuracy guard: proposal minus best other arm {fmt(gap, 2)} pts (criterion >= -1)")
        for reg in ("aug_ln20", "aug_ln40"):
            for a_, b_ in (("mgcecdl", "gate"), ("consensus_mreg_gce", PROPOSAL)):
                g = m[(m.dataset == ds) & (m.regime == reg) & (m.condition == "clean") & (m.metric == "bacc")]
                if {a_, b_} <= set(g.arm):
                    r = corrected_ttest(paired(g, a_, b_), 0.25)
                    L.append(f"- H3 {reg} {a_} - {b_}: {fmt(r['mean'], 2)} pts, p {r['p']:.3g} (Holm across the 4 H3 tests applies)")
        L.append("")

    res, post = friedman_ablation(m) if PROPOSAL == "consensus_mreg" else (None, None)  # ablations are of consensus_mreg
    if res is not None:
        L += ["## Ablations (Friedman over dataset x condition blocks, regime aug)", "",
              f"chi2 {res['chi2']:.2f}, p {res['p']:.3g}, blocks {res['blocks']}", "",
              "Mean rank (1 = best): " + ", ".join(f"{k} {v:.2f}" for k, v in res["ranks"].items()), "",
              post.round(4).to_markdown(index=False), ""]

    h = m[(m.regime == "aug") & (m.condition == "clean") & m.metric.isin(
        ["rel_deletion_gap", "shapley_deletion_gap", "rel_shapley_spearman", "rel_shapley_top1"])]
    if not h.empty:
        L += ["## E. Explanation (H5, regime aug, clean test)", ""]
        t = h.groupby(["dataset", "arm", "metric"]).value.mean().unstack("metric")
        stab, plaus = h5_extra(out, extra=extra)
        if stab:
            t = t.join(pd.DataFrame(stab).set_index(["dataset", "arm"]))
        L += [t.round(3).to_markdown(), ""]
        for ds in sorted(h.dataset.unique()):
            g = h[(h.dataset == ds) & (h.metric == "rel_deletion_gap")]
            for o in PUBLISHED:
                if {PROPOSAL, o} <= set(g.arm):
                    r = corrected_ttest(paired(g, PROPOSAL, o), 0.25)
                    L.append(f"- {ds} deletion gap {PROPOSAL} - {o}: {fmt(r['mean'], 2)}, p {r['p']:.3g}")
        if plaus:
            L += ["", f"- Forage plausibility (declared: thermal weight increases with drought-score class; "
                  f"Jonckheere-Terpstra over genotype x class cells): z {plaus['z']:.2f}, one-sided p "
                  f"{plaus['p_one_sided']:.3g}, cells {plaus['cells']}, mean weight by class {plaus['mean_by_class']}"]
        L.append("")

    shifts = [d / "shift.csv" for d in (out, *extra) if (d / "shift.csv").exists()]
    if shifts:
        sh = pd.concat([pd.read_csv(f) for f in shifts], ignore_index=True)
        b = sh[sh.metric == "bacc"]
        L += ["## H4 shift (leave one unit out, regime aug)", "",
              b.groupby(["dataset", "arm"]).value.mean().unstack("dataset").round(1).to_markdown(), ""]
        for ds, g in b.groupby("dataset"):
            ntr = sh[(sh.dataset == ds) & (sh.metric == "n_train")].value.mean()
            nte = sh[(sh.dataset == ds) & (sh.metric == "n_test")].value.mean()
            g = g.rename(columns={"unit": "fold"})
            best = g[g.arm != PROPOSAL].groupby("arm").value.mean().idxmax()
            r = corrected_ttest(paired(g, PROPOSAL, best), nte / ntr)
            L.append(f"- {ds}: proposal minus best other ({best}) {fmt(r['mean'], 2)} pts, "
                     f"95 % CI [{fmt(r['ci_lo'], 2)}, {fmt(r['ci_hi'], 2)}], p {r['p']:.3g}")
        L.append("")

    L += ["## D. Significance (see significance.csv for every row)", "",
          f"{len(sig)} comparisons; {int((sig.p_holm < ALPHA).sum())} significant after Holm at alpha {ALPHA}.", ""]
    (out / args.report).write_text("\n".join(L))
    print("wrote", out / args.report)


if __name__ == "__main__":
    cli()
