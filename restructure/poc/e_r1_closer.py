"""The undeclared closer look of E-R1 (Section 5.4): thermal score per date and per predicted class, for the
leave-one-out score and the relevance weight of the same 25 Forage networks. Writes results_real_v5/e_r1_loo/closer.json.
    .venv/bin/python e_r1_closer.py
"""
import json
from pathlib import Path

from scipy import stats

from e_r1 import build

SOURCES = {"leave-one-out": ["results_real_v5/e_r1_loo/forage_loo.npz"], "relevance weight": ["results_real_v5/ablation_rel.npz"]}


def closer(df):
    wide = df.groupby(["genotype", "date_order"]).w.mean().unstack()
    out = {"per_date_mean_over_genotypes": [float(v) for v in wide.mean()]}
    for a, b in ((0, 1), (1, 2)):
        x = wide[[a, b]].dropna()
        out[f"rise_{a}_{b}"] = {"share": float((x[b] > x[a]).mean()), "wilcoxon_p": float(stats.wilcoxon(x[b] - x[a]).pvalue),
                                "n_genotypes": len(x)}
    t = df.groupby(["pred", "date_order"]).w.agg(["mean", "size"]).reset_index()
    out["per_class_date"] = [{"pred": int(r.pred), "date_order": int(r.date_order), "mean": float(r["mean"]), "plants": int(r["size"])}
                             for _, r in t.iterrows()]
    return out


def main():
    res = {k: closer(build(f, "../..", False)[0]) for k, f in SOURCES.items()}
    p = Path("results_real_v5/e_r1_loo/closer.json")
    p.write_text(json.dumps(res, indent=1))
    print(p)


if __name__ == "__main__":
    main()
