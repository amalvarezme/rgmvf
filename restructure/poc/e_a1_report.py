"""E-A1, real-data ablation of the failure and fusion channels (protocol v02, Section 7A, [exp:E-A1]): report.

Reads what `real.py ablation` wrote under --run (default results_real_v5) and writes under <run>/e_a1:

* table_a1.{csv,md}  detection AUROC (hypothesis a): rgate10, rgate9_vdrop, agreement-only, energy-only,
                     sensor-check, poe_agree, per dataset x condition: mean, sd, n;
* table_a2.{csv,md}  balanced accuracy (hypothesis b): rgate10, rgate9_vdrop, keep-gate-only, conflict-factor-only,
                     poe_agree: mean, sd, NLL, n;
* table_a3.{csv,md}  significance: rgate10 against energy-only on detection AUROC (a), rgate10 against keep-gate-only
                     and conflict-factor-only on balanced accuracy (b); corrected repeated k-fold t-test over the fold
                     x seed pairs, Holm within each dataset x condition x hypothesis family;
* ../significance_e_a1.json  the same tests in the Results significance shape;
* figures raw material: fig_a_b_terms.csv (Figure A-b, per-term training curves, seed 42, mean and sd over the five
  folds), fig_a_c_convergence.csv (Figure A-c, validation balanced accuracy per epoch, mean and sd across the
  seeds), fig_a_d_scores.csv (Figure A-d, failure-score distributions, intact against corrupted view, seed 42 pooled).

Verdicts are not computed here; they belong to the results discussion.

usage: python e_a1_report.py [--run results_real_v5] [--check]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from v5_common import family_tests, sig_rows, write_json, write_table

__provenance__ = {
    "experiments": ["table_a1_lists_the_detection_arms", "table_a2_lists_the_fusion_arms",
                    "hypothesis_a_compares_rgate10_with_energy_only", "hypothesis_b_holm_over_two_comparisons",
                    "convergence_is_mean_over_folds_then_across_seeds", "score_histograms_split_intact_and_corrupted"],
    "sections": ["E-A1"],
}

PROPOSAL = "rgate10"
A1_ARMS = ["rgate10", "rgate9_vdrop", "agreement-only", "energy-only", "sensor-check", "poe_agree"]
A2_ARMS = ["rgate10", "rgate9_vdrop", "keep-gate-only", "conflict-factor-only", "poe_agree"]
HYP_A = ("E-A1 (a) agreement term", "detect_auroc", ["energy-only"])
HYP_B = ("E-A1 (b) fusion components", "bacc", ["keep-gate-only", "conflict-factor-only"])
FIG_B_ARMS = ["rgate10", "keep-gate-only", "conflict-factor-only"]
FIG_D_ARMS = ["rgate10", "agreement-only", "energy-only", "sensor-check"]
FIG_SEED = 42
N_BINS = 40


def _stats(v: pd.Series) -> dict:
    return {"mean": v.mean() if len(v) else np.nan, "sd": v.std(ddof=1) if len(v) > 1 else np.nan, "n": len(v)}


def table_a1(m: pd.DataFrame) -> pd.DataFrame:
    d = m[m.metric == "detect_auroc"]
    out = []
    for (ds, cond), g in d.groupby(["dataset", "condition"]):
        for arm in A1_ARMS:
            s = _stats(g[g.arm == arm].value)
            out.append({"Arm": arm, "Dataset": ds, "Condition": cond, "Detection AUROC mean": s["mean"], "sd": s["sd"],
                        "n": s["n"]})
    return pd.DataFrame(out)


def table_a2(m: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (ds, cond), g in m[m.metric.isin(["bacc", "nll"])].groupby(["dataset", "condition"]):
        for arm in A2_ARMS:
            b = _stats(g[(g.arm == arm) & (g.metric == "bacc")].value)
            nll = g[(g.arm == arm) & (g.metric == "nll")].value
            out.append({"Arm": arm, "Dataset": ds, "Condition": cond, "Balanced accuracy mean": b["mean"],
                        "sd": b["sd"], "NLL": nll.mean() if len(nll) else np.nan, "n": b["n"]})
    return pd.DataFrame(out)


def tests(m: pd.DataFrame) -> list[tuple[str, pd.DataFrame]]:
    res = []
    for hyp, metric, others in (HYP_A, HYP_B):
        t = family_tests(m, PROPOSAL, others, metric, family_keys=("dataset", "condition"))
        res.append((hyp, t))
    return res


def fig_terms(h: pd.DataFrame) -> pd.DataFrame:
    h = h[(h.seed == FIG_SEED) & h.arm.isin(FIG_B_ARMS)]
    terms = [c for c in h.columns if c.startswith(("train_", "val_")) and c != "val_bacc"]
    long = h.melt(id_vars=["dataset", "arm", "fold", "epoch"], value_vars=terms, var_name="series").dropna()
    long["split"] = long.series.str.split("_", n=1).str[0]
    long["term"] = long.series.str.split("_", n=1).str[1]
    g = long.groupby(["dataset", "arm", "split", "term", "epoch"]).value
    return g.agg(mean="mean", sd="std", n_folds="count").reset_index()


def fig_convergence(h: pd.DataFrame) -> pd.DataFrame:
    """Validation balanced accuracy per epoch: mean over the folds still training within each seed, then mean and sd
    across the seeds (early stopping ends runs at different epochs; n_seeds counts the seeds still present)."""
    per_seed = h.groupby(["dataset", "arm", "seed", "epoch"]).val_bacc.mean().reset_index()
    g = per_seed.groupby(["dataset", "arm", "epoch"]).val_bacc
    return g.agg(mean="mean", sd="std", n_seeds="count").reset_index()


def fig_scores(sdir: Path) -> pd.DataFrame:
    """Histogram counts (N_BINS bins per dataset x arm over the pooled range) of the per-view failure score, intact
    against corrupted view, per condition, seed 42 pooled over the folds. All-zero views carry the zero-check penalty
    (-50); they are counted in n_penalised and left out of the bins so the histogram shows the scores themselves."""
    vals = {}
    for f in sorted(sdir.glob(f"*|*|{FIG_SEED}|*.npz")):
        ds = f.name.split("|")[0]
        with np.load(f) as z:
            for key in z.files:
                if "|" not in key:
                    continue
                cond, arm = key.split("|", 1)
                if arm not in FIG_D_ARMS:
                    continue
                score = z[key]
                if cond == "clean" and "natural|rows" in z.files:  # natural: clean scores on the natural rows
                    rows, nmask = z["natural|rows"], z["natural|mask"]
                    vals.setdefault((ds, arm, "natural"), []).append((score[rows], nmask))
                if cond != "clean":
                    vals.setdefault((ds, arm, cond), []).append((score, z[f"{cond}|mask"]))
    out = []
    for (ds, arm) in sorted({k[:2] for k in vals}):
        pooled = np.concatenate([s.ravel() for (d, a, _), L in vals.items() if (d, a) == (ds, arm) for s, _ in L])
        pooled = pooled[pooled > -50 + 1e-6]
        if not len(pooled):
            continue
        edges = np.linspace(pooled.min(), pooled.max() + 1e-9, N_BINS + 1)
        for (d, a, cond), L in vals.items():
            if (d, a) != (ds, arm):
                continue
            s = np.concatenate([x.ravel() for x, _ in L])
            mk = np.concatenate([mm.ravel() for _, mm in L])
            for state, sel in (("intact", ~mk), ("corrupted", mk)):
                v = s[sel]
                pen = v <= -50 + 1e-6
                cnt, _ = np.histogram(v[~pen], edges)
                q = np.quantile(v[~pen], [0.05, 0.25, 0.5, 0.75, 0.95]) if (~pen).any() else [np.nan] * 5
                out.append({"dataset": ds, "arm": arm, "condition": cond, "view_state": state, "n": int(sel.sum()),
                            "n_penalised": int(pen.sum()), "q05": q[0], "q25": q[1], "median": q[2], "q75": q[3],
                            "q95": q[4], "bin_edges": " ".join(f"{e:.5g}" for e in edges),
                            "counts": " ".join(str(int(c)) for c in cnt)})
    return pd.DataFrame(out)


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results_real_v5")
    ap.add_argument("--check", action="store_true", help="validate the inputs only; compute nothing")
    a = ap.parse_args()
    run = Path(a.run)
    m = pd.read_csv(run / "ablation_metrics.csv")
    if a.check:
        print({"rows": len(m), "arms": sorted(m.arm.unique()), "datasets": sorted(m.dataset.unique()),
               "pairs": m.groupby(["dataset", "arm"])[["seed", "fold"]].apply(lambda g: len(g.drop_duplicates())).to_dict()})
        return
    out = run / "e_a1"
    write_table(table_a1(m), out / "table_a1", "Table A1, detection AUROC (E-A1 hypothesis a)")
    write_table(table_a2(m), out / "table_a2", "Table A2, balanced accuracy (E-A1 hypothesis b)")
    rows, sig = [], []
    for hyp, t in tests(m):
        for r in t.to_dict("records"):
            name = "detection AUROC" if r["metric"] == "detect_auroc" else "balanced accuracy"
            rows.append({"Comparison": f"rgate10 against {r['other']}, {name} ({r['dataset']}, {r['condition']})",
                         "Test": "corrected repeated k-fold t-test", "Statistic": r["t"], "Raw p": r["p"],
                         "Adjusted p": r["p_holm"], "Correction": "Holm", "Effect size": r["mean"],
                         "CI": f"[{r['ci_lo']:.2f}, {r['ci_hi']:.2f}]", "n": r["n"], "alpha": 0.05})
        sig += sig_rows(t, "E-A1", hyp, lambda r: f"E-A1 rgate10 vs {r['other']} {r['metric']} {r['dataset']} {r['condition']}")
    write_table(pd.DataFrame(rows), out / "table_a3", "Table A3, significance (E-A1)",
                "Holm within each dataset x condition x hypothesis family: (a) one comparison, (b) two.", nd=4)
    write_json(run / "significance_e_a1.json", sig)
    hf = run / "ablation_history.csv"
    if hf.exists():
        h = pd.read_csv(hf)
        fig_terms(h).to_csv(out / "fig_a_b_terms.csv", index=False)
        fig_convergence(h).to_csv(out / "fig_a_c_convergence.csv", index=False)
    sdir = run / "ablation_scores"
    if sdir.exists():
        fig_scores(sdir).to_csv(out / "fig_a_d_scores.csv", index=False)
    write_json(out / "summary.json", {"experiment": "E-A1", "run": str(run), "tests": len(sig),
                                      "arms": sorted(m.arm.unique())})
    print("wrote", out)


if __name__ == "__main__":
    cli()
