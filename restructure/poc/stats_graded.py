"""Paired tests on the graded synthetic set (protocol 7, toy-set line).

Each seed regenerates the data, so seeds are independent replicates. For every metric,
the proposal is compared with every other arm by a two-sided Wilcoxon signed-rank test
over seeds, Holm-adjusted within the metric's family.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from scipy import stats

from report_real import holm

PROPOSAL = "rgate10"
METRICS = ["bacc", "auroc_bad", "auroc_noise", "auroc_mislead"]


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results_synth_s20")
    a = ap.parse_args()
    out = Path(a.out)
    df = pd.read_csv(out / "graded.csv")
    seeds = sorted(df.seed.unique())
    L = ["# Graded synthetic set: paired Wilcoxon tests", "",
         f"Seeds: {len(seeds)} ({', '.join(map(str, seeds))}). Two-sided Wilcoxon signed-rank of {PROPOSAL} "
         "vs each arm over seeds; Holm within each metric.", ""]
    summ = df[df.metric.isin(METRICS)].groupby(["arm", "metric"]).value.agg(["mean", "std", "count"])
    L += ["## Mean (sd) over seeds", "", summ.round(2).to_markdown(), ""]
    rows = []
    for metric in METRICS:
        w = df[df.metric == metric].pivot_table(index="seed", columns="arm", values="value")
        if PROPOSAL not in w:
            continue
        fam = []
        for arm in w.columns:
            if arm == PROPOSAL or w[arm].isna().all():
                continue
            d = (w[PROPOSAL] - w[arm]).dropna()
            p = stats.wilcoxon(d)[1] if (d != 0).any() else 1.0
            fam.append({"metric": metric, "arm": arm, "n": len(d), "mean_diff": d.mean(), "sd_diff": d.std(),
                        "wins": int((d > 0).sum()), "p": p})
        for r, adj in zip(fam, holm([r["p"] for r in fam])):
            r["p_holm"] = adj
        rows += fam
    res = pd.DataFrame(rows)
    res.to_csv(out / "graded_wilcoxon.csv", index=False)
    L += ["## rgate10 minus arm", "", res.round(4).to_markdown(index=False), ""]
    (out / "GRADED_TESTS.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    cli()
