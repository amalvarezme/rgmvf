"""Leave-one-out against the fusion weight (judge round 12, revision 1): E-R2 stored the fusion-weight arm and E-R3 the
leave-one-out arm for the same 25 rgate10 networks per dataset (E-R3 reproduced E-R2's relevance weights with difference
0.0, and the shared relevance arm is checked to agree here). Same test as E-R2/E-R3: corrected repeated k-fold t-test on
the paired difference (leave-one-out minus fusion weight), Holm over the three datasets within each measure.
    .venv/bin/python e_r3_fusion.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

R2, R3 = "results_real_v5/e_r2/e_r2_metrics.csv", "results_real_v5/e_r3/e_r3_metrics.csv"


def paired_difference(e2, e3, dataset, metric):
    piv = lambda m, d: m[(m.dataset == d) & (m.metric == metric)].pivot_table(index=["seed", "fold"], columns="arm", values="value")  # noqa: E731
    a, b = piv(e2, dataset), piv(e3, dataset)
    a, b = a.loc[b.index], b
    if not np.allclose(a["relevance channel"], b["relevance"], atol=1e-9):
        raise ValueError(f"the relevance arms of E-R2 and E-R3 disagree on {dataset} {metric}")
    return (b["leave-one-out"] - a["fusion-weight relevance"]).to_numpy()


def main():
    from report_real import corrected_ttest, holm

    e2, e3 = pd.read_csv(R2), pd.read_csv(R3)
    rows = []
    for metric in ("deletion_gap", "shapley_spearman"):
        fam = []
        for d in sorted(e3.dataset.unique()):
            x = paired_difference(e2, e3, d, metric)
            r = corrected_ttest(x, 0.25)
            fam.append({"metric": metric, "dataset": d, "mean_diff": r["mean"], "ci_lo": r["ci_lo"], "ci_hi": r["ci_hi"],
                        "t": r["t"], "p_raw": r["p"], "wins": int((x > 0).sum()), "n": r["n"]})
        for f, p in zip(fam, holm([f["p_raw"] for f in fam])):
            f["p_adj"] = float(p)
        rows += fam
    T = pd.DataFrame(rows)
    T.to_csv(Path(R3).parent / "table_r3c_loo_vs_fusion.csv", index=False)
    print(T.round(4).to_string())


if __name__ == "__main__":
    main()
