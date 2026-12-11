"""Overall ranking of the final arms across datasets (protocol 7, ablations-and-ranking line).

Friedman test over blocks = dataset x test condition (natural rows excluded, as in
report_real.friedman_ablation), one value per block = mean over the 25 fold x seed pairs.
Post-hoc: Wilcoxon signed-rank of the proposal against every other arm over the same
blocks, Holm-adjusted; Nemenyi critical difference (Demsar 2006) for the diagram.

Reads the baseline campaign (results_real) and the proposal's confirmation run
(results_real_v4); writes nothing outside --out.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from report_real import holm

PROPOSAL = "rgate10"
FINAL_ARMS = ["rgate10", "concat", "late_avg", "hgb", "tmc", "qmf", "pdf", "gate", "mgcecdl", "consensus_mreg"]
# Studentized range q_{0.05, k, inf} / sqrt(2) (Demsar 2006, Table 5a), k = 2..10.
Q05 = {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850, 7: 2.949, 8: 3.031, 9: 3.102, 10: 3.164}
# Lower is better for these metrics; the rest are higher-is-better.
LOWER_BETTER = {"nll", "ece"}


def load(folders: list[Path]) -> pd.DataFrame:
    m = pd.concat([pd.read_csv(f / "main_metrics.csv") for f in folders], ignore_index=True)
    return m[m.arm.isin(FINAL_ARMS)]


def ranking(m: pd.DataFrame, metric: str, regime: str | None, block_keys=("dataset", "condition"),
            proposal: str = PROPOSAL) -> dict | None:
    """Friedman ranking over blocks `block_keys` (block value = mean over fold x seed pairs). regime None pools every
    regime in m (E-S1 per-dataset ranking over regime x condition blocks: block_keys=("regime", "condition"))."""
    PROPOSAL = proposal  # noqa: N806
    sub = m[(m.metric == metric) & (m.condition != "natural")]
    if regime is not None:
        sub = sub[sub.regime == regime]
    block = sub.groupby([*block_keys, "arm"]).value.mean().unstack("arm").dropna(axis=1, how="all").dropna()
    if block.shape[1] < 3 or len(block) < 3 or PROPOSAL not in block:
        return None
    chi, p = stats.friedmanchisquare(*[block[c] for c in block])
    asc = metric in LOWER_BETTER
    ranks = block.rank(axis=1, ascending=asc).mean().sort_values()
    k, n = block.shape[1], len(block)
    cd = Q05[k] * np.sqrt(k * (k + 1) / (6.0 * n))
    post = []
    for c in block.columns:
        if c == PROPOSAL:
            continue
        diff = block[PROPOSAL] - block[c]
        pw = stats.wilcoxon(diff)[1] if (diff != 0).any() else 1.0
        post.append({"arm": c, "mean_diff": float(diff.mean()), "rank_diff": float(ranks[c] - ranks[PROPOSAL]),
                     "p_wilcoxon": float(pw)})
    post = pd.DataFrame(post)
    post["p_holm"] = holm(post.p_wilcoxon)
    post["beyond_cd"] = post.rank_diff.abs() > cd
    return {"metric": metric, "regime": regime, "blocks": n, "arms": k, "chi2": float(chi), "p": float(p),
            "cd": float(cd), "ranks": {a: float(r) for a, r in ranks.items()}, "posthoc": post}


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folders", nargs="+", default=["results_real", "results_real_v4"])
    ap.add_argument("--out", default="results_real_v4")
    ap.add_argument("--metrics", nargs="+", default=["bacc", "nll", "detect_auroc"])
    ap.add_argument("--regimes", nargs="+", default=["aug", "clean", "aug_ln20", "aug_ln40"])
    a = ap.parse_args()
    out = Path(a.out)
    m = load([Path(f) for f in a.folders])
    L = ["# Overall ranking across datasets (Friedman, Holm, Nemenyi CD)", "",
         f"Arms: {', '.join(FINAL_ARMS)}. Blocks: dataset x test condition (natural excluded); "
         "block value = mean over 25 fold x seed pairs. Post-hoc: Wilcoxon signed-rank of rgate10 vs each arm "
         "over blocks, Holm-adjusted; CD = Nemenyi critical difference at alpha 0.05 (Demsar 2006).", ""]
    rows, js = [], []
    for metric in a.metrics:
        for regime in a.regimes:
            r = ranking(m, metric, regime)
            if r is None:
                continue
            post = r.pop("posthoc")
            js.append({**r, "posthoc": post.to_dict("records")})
            rows += [{"metric": metric, "regime": regime, **x} for x in post.to_dict("records")]
            L += [f"## {metric}, regime {regime}", "",
                  f"Friedman chi2 {r['chi2']:.2f}, p {r['p']:.3g}, blocks {r['blocks']}, arms {r['arms']}; "
                  f"CD {r['cd']:.2f}", "",
                  "Mean rank (1 = best): " + ", ".join(f"{k} {v:.2f}" for k, v in r["ranks"].items()), "",
                  post.round(4).to_markdown(index=False), ""]
    pd.DataFrame(rows).to_csv(out / "ranking_posthoc.csv", index=False)
    (out / "ranking.json").write_text(json.dumps(js, indent=1))
    (out / "RANKING.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    cli()
