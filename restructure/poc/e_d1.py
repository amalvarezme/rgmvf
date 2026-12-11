"""E-D1, fair failed-view detection (protocol v02, Section 7A, [exp:E-D1]).

Reads the stored outputs of the main campaign (results_real: the baselines; results_real_v4: rgate10) and writes
under --out (default results_real_v5/e_d1):

* table_d1.{csv,md}  detection AUROC on the conditions with no zero-valued view (gauss, swap, drift): mean, sd, mean
                     rank among the arms with a per-view score (rank 1 = best, ranked within each fold x seed pair), n;
* table_d2.{csv,md}  detection AUROC on dropout and natural with the zero check applied to every arm, plus the
                     "zero-check only" reference row (zero indicator, ties broken at random with a fixed seed);
* table_d3.{csv,md}  significance: rgate10 against each baseline (corrected repeated k-fold t-test, Holm within each
                     dataset x regime x condition family) and the Friedman ranking (Nemenyi CD, Wilcoxon-Holm);
* ../significance_e_d1.json  the same tests in the Results significance shape;
* ranking_e_d1.json  raw material of the critical-difference diagrams (mean ranks, CD, blocks).

The zero check gives an all-zero view the minimum score. On dropout every corrupted view is exactly zero (the
training mean after standardization) and on natural every positive is an all-zero view, so a zero-checked score
ranks all zero views together below every other view: its AUROC is the AUROC of the zero indicator with ties counted
one half, whatever the arm's own scores of the non-zero views. Table D2 therefore needs no rerun; the corrupted test
sets are rebuilt here with the campaign's corruption seeds (real.main_job). When per-view scores were stored by
`real.py main --store-scores dropout natural` (--scores-dir), each arm's zero-checked AUROC is also computed from
its own scores and the largest difference to the zero-indicator value is reported (column check_max_abs_diff).

usage: python e_d1.py [--folders results_real results_real_v4] [--out results_real_v5/e_d1] [--check]
"""
from __future__ import annotations

import argparse
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score

from report_real import holm
from stats_ranking import Q05
from v5_common import family_tests, load_metrics, sig_rows, write_json, write_table

__provenance__ = {
    "experiments": ["zero_checked_auroc_is_the_zero_indicator_auroc", "reference_breaks_ties_at_random_with_a_fixed_seed",
                    "headline_reads_only_gauss_swap_drift", "mean_rank_is_taken_within_each_pair",
                    "rebuilt_dropout_masks_match_the_campaign"],
    "sections": ["E-D1"],
}

PROPOSAL = "rgate10"
# Table D1 / D2 arms, in the protocol's order, with the protocol's labels
ARMS = {"rgate10": "rgate10 failure channel", "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "gate": "gate",
        "mgcecdl": "mgcecdl", "late_avg": "late_avg", "concat": "concat", "consensus_mreg": "consensus_mreg"}
HEADLINE_KINDS = ("gauss", "swap", "drift")
ZERO_KINDS = ("dropout", "natural")
TIE_SEED = 20261210  # fixed seed of the reference row's random tie-breaking


def kind_of(cond: str) -> str:
    return cond.rstrip("0123456789")


def zero_checked(score: np.ndarray, zero: np.ndarray) -> np.ndarray:
    """The protocol's zero check: an all-zero view gets the minimum score (strictly below every other score)."""
    s = np.asarray(score, float).copy()
    s[zero] = (s[~zero].min() if (~zero).any() else 0.0) - 1.0
    return s


def auroc_zero_indicator(mask: np.ndarray, zero: np.ndarray) -> float:
    """AUROC of a zero-checked score whose non-zero views all rank above the zero views: ties counted one half."""
    return 100 * roc_auc_score(mask.ravel(), zero.ravel().astype(float))


def auroc_reference(mask: np.ndarray, zero: np.ndarray, rng: np.random.Generator) -> float:
    """Zero-check only reference: the zero indicator, ties broken at random (a uniform draw below the indicator step)."""
    s = zero.ravel().astype(float) + 0.5 * rng.random(zero.size)
    return 100 * roc_auc_score(mask.ravel(), s)


def table_d1(m: pd.DataFrame) -> pd.DataFrame:
    det = m[(m.metric == "detect_auroc") & m.condition.map(kind_of).isin(HEADLINE_KINDS) & m.arm.isin(ARMS)]
    pair = det.groupby(["dataset", "regime", "condition", "seed", "fold", "arm"]).value.mean().unstack("arm")
    ranks = pair.rank(axis=1, ascending=False)  # rank 1 = highest AUROC, among the arms with a score in that pair
    out = []
    for (ds, reg, cond), g in pair.groupby(level=["dataset", "regime", "condition"]):
        r = ranks.loc[g.index]
        for arm, label in ARMS.items():
            v = g[arm].dropna() if arm in g else pd.Series(dtype=float)
            out.append({"Arm": label, "Dataset": ds, "Regime": reg, "Condition": cond,
                        "Detection AUROC mean": v.mean() if len(v) else np.nan,
                        "sd": v.std(ddof=1) if len(v) > 1 else np.nan,
                        "Mean rank": r[arm].mean() if arm in r and len(v) else np.nan, "n": len(v)})
    return pd.DataFrame(out)


def rebuild_zero(root: str, datasets, seeds, folds):
    """Per dataset x seed x fold x dropout/natural condition: (mask, zero indicator) of the campaign's test sets."""
    from real import conditions, fold_indices, load_dataset, natural_missing, standardize
    from toy import corrupt

    for slug in datasets:
        ds = load_dataset(slug, root)
        for seed in seeds:
            for fold in folds:
                tr, te = fold_indices(ds, seed, fold)
                Z = standardize(ds.X, tr)
                Xte, yte = Z[te], ds.y[te]
                rng0 = 1_000_003 * seed + 1009 * fold
                for i, (kind, k) in enumerate(conditions(len(ds.views))):
                    if kind != "dropout":
                        continue
                    Xc, mask = corrupt(Xte, yte, ds.views, kind, k, np.random.default_rng(rng0 + i))
                    zero = np.stack([(Xc[:, v] == 0).all(1) for v in ds.views], 1)
                    yield slug, seed, fold, f"{kind}{k}", mask, zero
                nm = natural_missing(ds.X[te], ds.views)
                sub = nm.any(1)
                if sub.sum() >= 20 and len(np.unique(yte[sub])) > 1 and nm[sub].any() and not nm[sub].all():
                    zero = np.stack([(Xte[sub][:, v] == 0).all(1) for v in ds.views], 1)
                    yield slug, seed, fold, "natural", nm[sub], zero


def table_d2(m: pd.DataFrame, root: str, scores_dir: Path | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    regimes = sorted(m.regime.unique())
    seeds, folds = sorted(m.seed.unique()), sorted(m.fold.unique())
    datasets = sorted(m.dataset.unique())
    score_arms = sorted(m[(m.metric == "detect_auroc")].arm.unique())
    per = []  # one record per dataset x seed x fold x condition
    for slug, seed, fold, cond, mask, zero in rebuild_zero(root, datasets, seeds, folds):
        rng = np.random.default_rng([TIE_SEED, seed, fold, datasets.index(slug), zlib.crc32(cond.encode())])
        rec = {"dataset": slug, "seed": seed, "fold": fold, "condition": cond, "zero_ind": auroc_zero_indicator(mask, zero),
               "reference": auroc_reference(mask, zero, rng), "mask_is_zero": bool((zero[mask]).all())}
        if scores_dir is not None:
            for reg in regimes:
                for arm in score_arms:
                    f = scores_dir / f"{slug}|{arm}|{reg}|{seed}|{fold}.npz"
                    if f.exists():
                        with np.load(f) as z:
                            if f"{cond}|rel" in z.files:
                                s = zero_checked(z[f"{cond}|rel"], zero)
                                rec[f"own|{arm}|{reg}"] = 100 * roc_auc_score(z[f"{cond}|mask"].ravel(), -s.ravel())
        per.append(rec)
    per = pd.DataFrame(per)
    stored = m[(m.metric == "detect_auroc") & (m.arm == PROPOSAL) & m.condition.map(kind_of).isin(ZERO_KINDS)]
    out = []
    for (ds, cond), g in per.groupby(["dataset", "condition"]):
        for reg in regimes:
            out.append({"Arm": "zero-check only (reference)", "Dataset": ds, "Regime": reg, "Condition": cond,
                        "Detection AUROC mean": g.reference.mean(), "sd": g.reference.std(ddof=1), "n": len(g),
                        "source": "rebuilt test sets, zero indicator, random tie-breaking"})
            s = stored[(stored.dataset == ds) & (stored.regime == reg) & (stored.condition == cond)].value
            out.append({"Arm": ARMS[PROPOSAL], "Dataset": ds, "Regime": reg, "Condition": cond,
                        "Detection AUROC mean": s.mean(), "sd": s.std(ddof=1), "n": len(s),
                        "source": "stored main_metrics (its own zero check, -50)"})
            for arm, label in ARMS.items():
                if arm == PROPOSAL:
                    continue
                own = g.get(f"own|{arm}|{reg}")
                diff = np.nanmax(np.abs(own - g.zero_ind)) if own is not None and own.notna().any() else np.nan
                out.append({"Arm": f"{label} with zero check", "Dataset": ds, "Regime": reg, "Condition": cond,
                            "Detection AUROC mean": g.zero_ind.mean(), "sd": g.zero_ind.std(ddof=1), "n": len(g),
                            "source": "zero indicator, ties one half (exact for any score: see module docstring)"
                                      + ("" if arm in score_arms else "; the arm has no per-view score"),
                            "check_max_abs_diff": diff})
    return pd.DataFrame(out), per


def friedman(block: pd.DataFrame, proposal: str = PROPOSAL) -> dict | None:
    """Friedman over the rows of block (one column per arm, higher = better), Nemenyi CD, Wilcoxon-Holm post-hoc."""
    block = block.dropna(axis=1, how="all").dropna()
    k, n = block.shape[1], len(block)
    if k < 3 or n < 3 or proposal not in block:
        return None
    chi, p = stats.friedmanchisquare(*[block[c] for c in block])
    ranks = block.rank(axis=1, ascending=False).mean().sort_values()
    cd = Q05[k] * np.sqrt(k * (k + 1) / (6.0 * n)) if k in Q05 else np.nan
    post = []
    for c in block.columns:
        if c == proposal:
            continue
        diff = block[proposal] - block[c]
        pw = stats.wilcoxon(diff)[1] if (diff != 0).any() else 1.0
        post.append({"arm": c, "rank_diff": float(ranks[c] - ranks[proposal]), "p_wilcoxon": float(pw)})
    for r, a in zip(post, holm([r["p_wilcoxon"] for r in post])):
        r["p_holm"] = float(a)
        r["beyond_cd"] = bool(abs(r["rank_diff"]) > cd)
    return {"chi2": float(chi), "p": float(p), "blocks": n, "arms": k, "cd": float(cd),
            "ranks": {a: float(v) for a, v in ranks.items()}, "posthoc": post}


def rankings(m: pd.DataFrame) -> list[dict]:
    det = m[(m.metric == "detect_auroc") & m.condition.map(kind_of).isin(HEADLINE_KINDS) & m.arm.isin(ARMS)]
    out = []
    for (ds, reg), g in det.groupby(["dataset", "regime"]):  # blocks: condition x seed x fold pairs
        r = friedman(g.groupby(["condition", "seed", "fold", "arm"]).value.mean().unstack("arm"))
        if r:
            out.append({"scope": "per dataset", "dataset": ds, "regime": reg,
                        "blocks_are": "condition x seed x fold (gauss, swap, drift)", **r})
    for reg, g in det.groupby("regime"):  # Section 7 style: blocks dataset x condition, mean over the 25 pairs
        r = friedman(g.groupby(["dataset", "condition", "arm"]).value.mean().unstack("arm"))
        if r:
            out.append({"scope": "pooled", "dataset": "all", "regime": reg,
                        "blocks_are": "dataset x condition, mean over 25 pairs (gauss, swap, drift)", **r})
    return out


def check(m: pd.DataFrame) -> dict:
    det = m[m.metric == "detect_auroc"]
    return {"rows": len(m), "arms_with_detection": sorted(det.arm.unique()),
            "arms_without_score": sorted(set(ARMS) - set(det.arm.unique())),
            "pairs_per_arm_dataset_regime_condition": det.groupby(["arm", "dataset", "regime", "condition"]).size()
            .describe()[["min", "max"]].to_dict(),
            "headline_conditions": sorted(c for c in det.condition.unique() if kind_of(c) in HEADLINE_KINDS),
            "zero_conditions": sorted(c for c in det.condition.unique() if kind_of(c) in ZERO_KINDS)}


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folders", nargs="+", default=["results_real", "results_real_v4"])
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_real_v5/e_d1")
    ap.add_argument("--scores-dir", default=None, help="per-view scores from real.py main --store-scores")
    ap.add_argument("--check", action="store_true", help="validate the inputs only; compute nothing")
    a = ap.parse_args()
    m = load_metrics(a.folders)
    m = m[m.arm.isin(ARMS)]
    if a.check:
        print(check(m))
        return
    out = Path(a.out)
    d1 = table_d1(m)
    write_table(d1, out / "table_d1", "Table D1, detection on conditions with no zero-valued view (E-D1)",
                "Arms with no per-view score (late_avg, concat) have n = 0. Mean rank: rank among the arms with a "
                "score within each fold x seed pair (1 = highest AUROC), averaged over the pairs.")
    d2, per = table_d2(m, a.root, Path(a.scores_dir) if a.scores_dir else None)
    per.to_csv(out / "d2_per_pair.csv", index=False)
    write_table(d2, out / "table_d2", "Table D2, detection on dropout and natural with the zero check applied to every arm (E-D1)",
                "Not the headline claim. See the source column for how each row is obtained.")
    base = [x for x in ARMS if x != PROPOSAL]
    head = m[m.condition.map(kind_of).isin(HEADLINE_KINDS)]
    t = family_tests(head, PROPOSAL, base, "detect_auroc")
    rk = rankings(m)
    write_json(out / "ranking_e_d1.json", rk)
    d3 = [{"Comparison": f"rgate10 against {r['other']}, detection AUROC ({r['dataset']}, {r['regime']}, {r['condition']})",
           "Test": "corrected repeated k-fold t-test", "Statistic": r["t"], "Raw p": r["p"], "Adjusted p": r["p_holm"],
           "Correction": "Holm", "Effect size": r["mean"], "CI": f"[{r['ci_lo']:.2f}, {r['ci_hi']:.2f}]", "n": r["n"],
           "alpha": 0.05} for r in t.to_dict("records")]
    d3 += [{"Comparison": f"Friedman ranking, detection AUROC ({r['dataset']}, {r['regime']}; blocks {r['blocks_are']})",
            "Test": "Friedman", "Statistic": r["chi2"], "Raw p": r["p"], "Adjusted p": np.nan, "Correction": "none",
            "Effect size": r["ranks"].get(PROPOSAL, np.nan), "CI": f"Nemenyi CD {r['cd']:.2f}", "n": r["blocks"],
            "alpha": 0.05} for r in rk]
    write_table(pd.DataFrame(d3), out / "table_d3", "Table D3, significance (E-D1)",
                "Friedman rows: effect size = mean rank of rgate10 (1 = best); post-hoc in ranking_e_d1.json.", nd=4)
    sig = sig_rows(t, "E-D1", "E-D1 fair detection",
                   lambda r: f"E-D1 rgate10 vs {r['other']} detect_auroc {r['dataset']} {r['regime']} {r['condition']}")
    write_json(out.parent / "significance_e_d1.json", sig)
    write_json(out / "summary.json", {"experiment": "E-D1", "inputs": a.folders, "table_d1_rows": len(d1),
                                      "table_d2_rows": len(d2), "tests": len(t), "rankings": len(rk),
                                      "dropout_masks_all_zero": bool(per[per.condition != "natural"].mask_is_zero.all()),
                                      "illustrative_d": "Figure I-d2 raw material: results_illus_v03 (run I1), "
                                                        "restricted to gauss, swap and drift when drawn"})
    print("wrote", out)


if __name__ == "__main__":
    cli()
