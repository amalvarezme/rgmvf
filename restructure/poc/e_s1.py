"""E-S1, per-dataset ranking and dependence caveat (protocol v02, Section 7A, [exp:E-S1]).

One Friedman ranking per dataset over the ten final arms of Section 7 (stats_ranking.FINAL_ARMS), per measure
(balanced accuracy, NLL, detection AUROC), with the post-hoc of Section 7: Wilcoxon signed-rank of rgate10 against
each arm over the blocks, Holm-adjusted, and the Nemenyi critical difference at alpha 0.05 (stats_ranking.ranking).
Block value = mean over the 25 fold x seed pairs; natural rows excluded, as in Section 7. Detection AUROC ranks only
the arms with a per-view score.

Two block definitions are written, because the protocol states both readings: Table S1 (no regime column) ranks
over blocks regime x test condition within the dataset ("pooled"); table_s1_by_regime keeps Section 7's per-regime
ranking with blocks = test conditions within the dataset. Blocks from the same dataset are not independent; CIMMYT,
the one dataset never used during method development, is reported separately as the held-out check.

Reads the main campaign (results_real, results_real_v4); writes under --out (default results_real_v5/e_s1):
table_s1.{csv,md}, table_s1_by_regime.{csv,md}, ranking_e_s1.json (critical-difference diagram raw material) and
../significance_e_s1.json.

usage: python e_s1.py [--folders results_real results_real_v4] [--check]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from stats_ranking import FINAL_ARMS, PROPOSAL, ranking
from v5_common import load_metrics, write_json, write_table

__provenance__ = {
    "experiments": ["one_friedman_per_dataset", "cimmyt_is_reported_separately", "natural_rows_are_excluded"],
    "sections": ["E-S1"],
}

HELD_OUT = "cimmyt-wheat-genomics-phenomics"
LABEL = {"forage-grasses-drought": "Forage", "wheat-breeding-multimodal": "WBMD", HELD_OUT: "CIMMYT (held-out check)"}
METRICS = ["bacc", "nll", "detect_auroc"]
REGIMES = ["clean", "aug", "aug_ln20", "aug_ln40"]


def per_dataset(m: pd.DataFrame, metrics=METRICS, regimes=REGIMES) -> list[dict]:
    out = []
    for ds in sorted(m.dataset.unique(), key=lambda d: (d == HELD_OUT, d)):
        sub = m[m.dataset == ds]
        for metric in metrics:
            r = ranking(sub, metric, None, block_keys=("regime", "condition"))
            if r:
                out.append({**r, "dataset": ds, "held_out": ds == HELD_OUT, "regime": "pooled",
                            "blocks_are": "regime x condition"})
            for reg in regimes:
                r = ranking(sub, metric, reg, block_keys=("condition",))
                if r:
                    out.append({**r, "dataset": ds, "held_out": ds == HELD_OUT, "regime": reg, "blocks_are": "condition"})
    return out


def table(rows: list[dict], with_regime: bool) -> pd.DataFrame:
    out = []
    for r in rows:
        for arm, rank in r["ranks"].items():
            rec = {"Dataset": LABEL.get(r["dataset"], r["dataset"]), "Measure": r["metric"]}
            if with_regime:
                rec["Regime"] = r["regime"]
            rec.update({"Arm": arm, "Mean rank": rank, "Friedman statistic": r["chi2"], "p": r["p"],
                        "Critical difference": r["cd"], "Blocks": r["blocks"]})
            out.append(rec)
    return pd.DataFrame(out)


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folders", nargs="+", default=["results_real", "results_real_v4"])
    ap.add_argument("--out", default="results_real_v5/e_s1")
    ap.add_argument("--check", action="store_true", help="validate the inputs only; compute nothing")
    a = ap.parse_args()
    m = load_metrics(a.folders)
    m = m[m.arm.isin(FINAL_ARMS)]
    if a.check:
        print({"arms": sorted(m.arm.unique()), "missing_arms": sorted(set(FINAL_ARMS) - set(m.arm.unique())),
               "datasets": sorted(m.dataset.unique()), "regimes": sorted(m.regime.unique()),
               "pairs": m.groupby(["dataset", "arm"])[["seed", "fold"]].apply(lambda g: len(g.drop_duplicates()))
               .agg(["min", "max"]).to_dict()})
        return
    out = Path(a.out)
    rows = per_dataset(m)
    pooled = [r for r in rows if r["regime"] == "pooled"]
    by_reg = [r for r in rows if r["regime"] != "pooled"]
    note = ("Blocks from the same dataset are not independent; the ranking is descriptive of these datasets. "
            "CIMMYT was never used during method development and is the held-out check. Mean rank 1 = best.")
    write_table(table(pooled, False), out / "table_s1", "Table S1, per-dataset ranking (E-S1; blocks regime x condition)",
                note, nd=3)
    write_table(table(by_reg, True), out / "table_s1_by_regime",
                "Table S1 by regime (E-S1; Section 7 blocks: test conditions within one regime)", note, nd=3)
    js = [{**r, "posthoc": r["posthoc"].to_dict("records")} for r in rows]
    write_json(out / "ranking_e_s1.json", js)
    sig = []
    for r in rows:
        sig.append({"comparison": f"E-S1 Friedman {r['metric']} {r['dataset']} {r['regime']}", "test": "Friedman",
                    "statistic": r["chi2"], "p_value": r["p"], "p_adjusted": r["p"], "correction": "none",
                    "effect_size": r["ranks"].get(PROPOSAL), "effect_size_name": "mean rank of rgate10 (1 = best)",
                    "ci_low": None, "ci_high": None, "n": r["blocks"], "alpha": 0.05,
                    "hypothesis": "E-S1 per-dataset ranking", "experiment": "E-S1"})
        for p in r["posthoc"].to_dict("records"):
            sig.append({"comparison": f"E-S1 rgate10 vs {p['arm']} {r['metric']} {r['dataset']} {r['regime']}",
                        "test": "Wilcoxon signed-rank over blocks", "statistic": None, "p_value": p["p_wilcoxon"],
                        "p_adjusted": p["p_holm"], "correction": "holm", "effect_size": p["mean_diff"],
                        "effect_size_name": f"mean block difference in {r['metric']} (rgate10 - other)",
                        "ci_low": None, "ci_high": None, "n": r["blocks"], "alpha": 0.05,
                        "hypothesis": "E-S1 per-dataset ranking", "experiment": "E-S1"})
    write_json(out.parent / "significance_e_s1.json", sig)
    write_json(out / "summary.json", {"experiment": "E-S1", "inputs": a.folders, "rankings": len(rows),
                                      "held_out": HELD_OUT, "proposal_lowest_rank": {
                                          f"{r['dataset']}|{r['metric']}|{r['regime']}":
                                              bool(np.isclose(r["ranks"][PROPOSAL], min(r["ranks"].values())))
                                          for r in rows}})
    print("wrote", out)


if __name__ == "__main__":
    cli()
