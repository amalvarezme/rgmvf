#!/usr/bin/env python3
"""Build the tables, figures and the cross-check of the Supplementary Material.

Reads (never modifies) the stored outputs under restructure/poc/ and writes, next to this script,

  tables/tableS1.tex ... tables/tableS10.tex   LaTeX fragments, one longtable per Supplementary table
  figures/figS1.pdf ... figS6.pdf             matplotlib figures (fonts >= 7 pt)
  CROSSCHECK.md                               every pointer of paper/main.tex against the value found in the tables

No result is typed by hand: every number of a table or figure is read from the CSV / JSON / NPZ sources named in
SOURCES below. The only numbers typed here are the values quoted by paper/main.tex, which CROSSCHECK.md compares with
the tables (the EXPECT lists).

usage: python build_supplementary.py        (needs numpy, pandas, matplotlib; run it with the workspace's venv)
"""
from __future__ import annotations

import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POC = ROOT / "restructure" / "poc"
V5, V4, REAL, ILLUS = POC / "results_real_v5", POC / "results_real_v4", POC / "results_real", POC / "results_illus_v03"
TAB, FIG = HERE / "tables", HERE / "figures"
TAB.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

SOURCES = {
    "S1": "results_real_v5/e_s1/ranking_e_s1.json (accuracy, NLL); results_real_v5/e_d1/ranking_e_d1.json (detection)",
    "S2": "results_real_v4/ranking.json (accuracy, NLL); results_real_v5/e_d1/ranking_e_d1.json (detection)",
    "S3": "results_real/significance_rgate10.csv",
    "S4": "results_real_v5/e_r2/table_r2a.csv, table_r2b.csv",
    "S5": "results_real_v5/e_a1/table_a1.csv",
    "S6": "results_real_v5/significance_e_d1.json, significance_e_a1.json, e_d1/table_d1.csv, e_a1/table_a1.csv, table_a2.csv",
    "S7": "results_real_v5/e_d1/table_d2.csv, d2_per_pair.csv",
    "S8": "results_real_v5/e_a1/table_a2.csv",
    "S9": "results_real_v5/e_r1_loo/run/table_r1.csv, summary.json, mixed_model.json, closer.json; results_real_v5/e_r1/table_r1.csv, summary.json",
    "S10": "results_real_v5/e_s1/h3_mgcecdl_vs_gate.json (from results_real/main_metrics.csv)",
}

DS = ["forage-grasses-drought", "wheat-breeding-multimodal", "cimmyt-wheat-genomics-phenomics"]
DS_SHORT = {DS[0]: "Forage", DS[1]: "WBMD", DS[2]: "CIMMYT"}
DS_FULL = dict(DS_SHORT)
HALF = {DS[0]: 5, DS[1]: 3, DS[2]: 3}  # corrupted views of the "half" conditions (ceil(M/2))
REGIMES = ["clean", "aug", "aug_ln20", "aug_ln40"]
ARM_ORDER = ["rgate10", "gate", "late_avg", "concat", "hgb", "tmc", "qmf", "pdf", "mgcecdl", "consensus_mreg"]
ARM_TXT = {"rgate10": "RGMVF (ours)", "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "mgcecdl": "M-GCECDL", "consensus_mreg": "Consensus"}
FUSION_ARM = "rgate9_vdrop"  # the fusion-weight arm of the body
ARM_TXT[FUSION_ARM] = "fusion-weight arm"
MINUS = "$-$"

CHECKS: list[dict] = []  # rows of CROSSCHECK.md


# ------------------------------------------------------------------------------------------------- formatting
def esc(s: str) -> str:
    return s.replace("\\", "").replace("_", r"\_").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")


def arm(a: str) -> str:
    return ARM_TXT.get(a) or r"\texttt{%s}" % esc(a)


def arm_head(a: str) -> str:
    if a == "rgate10":
        return r"\shortstack[r]{RGMVF\\(ours)}"
    return arm(a)


def cond_tt(c: str) -> str:
    return r"\texttt{%s}" % esc(c)


def num(x: float, d: int = 2) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    s = f"{x:.{d}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace("-", MINUS) if s.startswith("-") else s


def pval(x: float, sig: int = 2) -> str:
    """p-value with `sig` significant digits; below 1e-3 in scientific notation."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    if x < 1e-3:
        m, e = f"{x:.{max(sig - 1, 0)}e}".split("e")
        return f"${m}\\times10^{{{int(e)}}}$"
    s = f"{x:.{sig}g}"
    if x >= 0.995:
        return "1.00"
    return s


def pval_short(x: float) -> str:
    return "$<0.001$" if x < 1e-3 else pval(x)


def rnd(x: float, d: int) -> float:
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def write(name: str, text: str) -> None:
    (TAB / name).write_text(text, encoding="utf-8")


KEEP_LANDSCAPE: set[str] = {"tab:S1", "tab:S2"}   # 17 columns: wider than the text block


def longtable(colspec: str, head: str, rows: list[str], caption: str, label: str, small: str = r"\scriptsize",
              landscape: bool = False, tabcolsep: float = 3) -> str:
    ncols = len(re.findall(r"[lrcp]", re.sub(r"\{[^}]*\}", "", colspec)))
    landscape = landscape and label in KEEP_LANDSCAPE   # portrait unless the table does not fit the text width
    out = []
    if landscape:
        out.append(r"\begin{landscape}")
    out.append("{" + small + rf"\setlength{{\tabcolsep}}{{{tabcolsep}pt}}")
    out.append(rf"\begin{{longtable}}{{{colspec}}}")
    out.append(rf"\caption{{{caption}}}\label{{{label}}}\\")
    out.append(r"\toprule")
    out.append(head)
    out.append(r"\midrule\endfirsthead")
    out.append(rf"\multicolumn{{{ncols}}}{{l}}{{\textit{{Table~\thetable{{}} continued}}}}\\")
    out.append(r"\toprule")
    out.append(head)
    out.append(r"\midrule\endhead")
    out.append(rf"\midrule\multicolumn{{{ncols}}}{{r}}{{\textit{{continued on the next page}}}}\\\endfoot")
    out.append(r"\bottomrule\endlastfoot")
    out.extend(rows)
    out.append(r"\end{longtable}}")
    if landscape:
        out.append(r"\end{landscape}")
    return "\n".join(out) + "\n"


def chk(pointer: str, what: str, body, found, d: int | None = None, tol: float | None = None, note: str = "") -> bool:
    """Compare a value quoted by the body with the value read from the sources (rounded as the body rounds)."""
    ok = None
    if isinstance(body, (int, float)) and isinstance(found, (int, float)):
        if d is not None:
            ok = body in (rnd(found, d), round(found, d))
        else:
            ok = abs(body - found) <= (tol or 1e-9)
    elif isinstance(body, str):
        ok = body == found
    elif isinstance(body, bool):
        ok = body == found
    shown = f"{found:.{d + 1}f}" if (d is not None and isinstance(found, float)) else (f"{found:.3g}" if isinstance(found, float) else str(found))
    CHECKS.append({"pointer": pointer, "what": what, "body": body, "found": shown, "ok": bool(ok), "note": note})
    return bool(ok)


def chk_bool(pointer: str, what: str, body: str, ok: bool, found: str, note: str = "") -> None:
    CHECKS.append({"pointer": pointer, "what": what, "body": body, "found": found, "ok": bool(ok), "note": note})


# ------------------------------------------------------------------------------------------------- rank tables
def rank_rows(entries: list[dict], lead: list[tuple[str, str, str]], arms: list[str]) -> list[str]:
    """Two rows per ranking: mean ranks, then the Holm-adjusted Wilcoxon p of RGMVF against each arm."""
    rows = []
    for e, (scope, meas, reg) in zip(entries, lead):
        ranks = e["ranks"]
        best = min(ranks.values())
        ph = {p["arm"]: p["p_holm"] for p in e["posthoc"]}
        r1 = [scope, meas, reg, str(e["blocks"]), num(e["chi2"], 2), pval(e["p"], 3), "rank"]
        r2 = ["", "", "", "", "", "", r"$p_{\mathrm{Holm}}$"]
        for a in arms:
            if a in ranks:
                t = num(ranks[a], 2)
                r1.append(r"\textbf{%s}" % t if ranks[a] == best else t)
                r2.append("--" if a == "rgate10" else pval(ph[a], 2))
            else:
                r1.append("--")
                r2.append("")
        rows.append(" & ".join(r1) + r"\\")
        rows.append(" & ".join(r2) + r"\\[2pt]")
    return rows


MEAS = {"bacc": "Balanced acc.", "nll": "NLL", "detect_auroc": "Detection AUROC"}
REG_TXT = {"pooled": "pooled", "clean": r"\texttt{clean}", "aug": r"\texttt{aug}", "aug_ln20": r"\texttt{aug\_ln20}",
           "aug_ln40": r"\texttt{aug\_ln40}"}


def table_s1() -> dict:
    ent = [e for e in json.load(open(V5 / "e_s1" / "ranking_e_s1.json")) if e["metric"] != "detect_auroc"]
    # detection rankings come from E-D1 (gauss, swap, drift blocks only), never from the E-S1 detection blocks
    ent += [dict(e, metric="detect_auroc") for e in json.load(open(V5 / "e_d1" / "ranking_e_d1.json")) if e["scope"] == "per dataset"]
    order = {"pooled": 0, "clean": 1, "aug": 2, "aug_ln20": 3, "aug_ln40": 4}
    mo = {"bacc": 0, "nll": 1, "detect_auroc": 2}
    ent = sorted(ent, key=lambda e: (DS.index(e["dataset"]), mo[e["metric"]], order[e["regime"]]))
    lead = [(DS_SHORT[e["dataset"]], MEAS[e["metric"]], REG_TXT[e["regime"]]) for e in ent]
    rows = rank_rows(ent, lead, ARM_ORDER)
    # rule between datasets
    out, last = [], None
    for i in range(0, len(rows), 2):
        d = lead[i // 2][0]
        if last is not None and d != last:
            out.append(r"\midrule")
        last = d
        out += rows[i:i + 2]
    head = " & ".join(["Dataset", "Measure", "Regime", "Blocks", r"$\chi^2_{\mathrm F}$", "$p$", ""] + [arm_head(a) for a in ARM_ORDER]) + r"\\"
    cap = ("Per-dataset Friedman rankings (E-S1) and Holm-adjusted Wilcoxon post hoc comparisons of RGMVF with each arm. "
           "For balanced accuracy and NLL, blocks are regime $\\times$ test condition (\\texttt{natural} excluded) in the pooled rows and test condition in the per-regime rows, "
           "each block holding the mean of an arm over its 25 fold--seed pairs. For detection AUROC (E-D1) there is no pooled row: each per-regime row ranks the seven arms that output a per-view score over the 125 blocks condition $\\times$ seed $\\times$ fold of the \\texttt{gauss}, \\texttt{swap} and \\texttt{drift} conditions (\\texttt{dropout} and \\texttt{natural} excluded, since an arm that does not score a zero-valued view is credited with the floor rank there). Mean rank 1 is best and bold marks the lowest rank of a row. "
           "$\\chi^2_{\\mathrm F}$ and $p$ are the Friedman statistic and its $p$-value; the second line of each pair gives the Holm-adjusted $p$ of the Wilcoxon signed-rank test of RGMVF against the arm of the column "
           "(no test for RGMVF itself). "
           "Blocks of one dataset share folds and trained models, so these rankings describe the three datasets only.")
    write("tableS1.tex", longtable("@{}lllrrrl" + "r" * len(ARM_ORDER) + "@{}", head, out, cap, "tab:S1", landscape=True, tabcolsep=1.5))
    return {(e["dataset"], e["metric"], e["regime"]): e for e in ent}


def table_s2() -> dict:
    ent = [e for e in json.load(open(V4 / "ranking.json")) if e["metric"] != "detect_auroc"]
    # detection rankings come from E-D1 (gauss, swap, drift blocks only), pooled over the three datasets
    ent += [dict(e, metric="detect_auroc") for e in json.load(open(V5 / "e_d1" / "ranking_e_d1.json")) if e["scope"] == "pooled"]
    mo = {"bacc": 0, "nll": 1, "detect_auroc": 2}
    ent = sorted(ent, key=lambda e: (mo[e["metric"]], REGIMES.index(e["regime"])))
    lead = [("pooled", MEAS[e["metric"]], REG_TXT[e["regime"]]) for e in ent]
    rows = rank_rows(ent, lead, ARM_ORDER)
    out = []
    for i in range(0, len(rows), 2):
        if i and lead[i // 2][1] != lead[i // 2 - 1][1]:
            out.append(r"\midrule")
        out += rows[i:i + 2]
    head = " & ".join(["Scope", "Measure", "Regime", "Blocks", r"$\chi^2_{\mathrm F}$", "$p$", ""] + [arm_head(a) for a in ARM_ORDER]) + r"\\"
    cap = ("Pooled Friedman rankings over the three datasets and Holm-adjusted Wilcoxon post hoc comparisons of RGMVF with each arm, "
           "for balanced accuracy, negative log-likelihood (NLL) and detection AUROC in each training regime. "
           "Blocks are dataset $\\times$ test condition without \\texttt{natural}: 24 blocks for balanced accuracy and NLL (ten arms). Detection AUROC rows (E-D1) rank the seven arms that output a per-view score over 15 blocks, dataset $\\times$ test condition of \\texttt{gauss}, \\texttt{swap} and \\texttt{drift} (\\texttt{dropout} and \\texttt{natural} excluded). "
           "Each block holds the mean of an arm over its 25 fold--seed pairs and mean rank 1 is best (bold). "
           "The second line of each pair gives the Holm-adjusted $p$ of the Wilcoxon signed-rank test of RGMVF against the arm of the column. "
           "The blocks come from three datasets and are not independent, so the ranking describes these datasets only.")
    write("tableS2.tex", longtable("@{}lllrrrl" + "r" * len(ARM_ORDER) + "@{}", head, out, cap, "tab:S2", landscape=True, tabcolsep=1.5))
    return {(e["metric"], e["regime"]): e for e in ent}


# ------------------------------------------------------------------------------------------------- Table S3
def cond_order(c: str) -> tuple[int, str]:
    kinds = ["clean", "gauss", "swap", "drift", "dropout", "natural"]
    k = c.rstrip("0123456789")
    return (kinds.index(k), c)


def table_s3() -> pd.DataFrame:
    s = pd.read_csv(REAL / "significance_rgate10.csv")
    s = s[(s.regime == "aug") & (s.metric == "bacc")].copy()
    arms = ["gate", "late_avg", "concat", "hgb", "tmc", "qmf", "pdf", "mgcecdl", "consensus_mreg"]
    rows = []
    for d in DS:
        conds = sorted(s[s.dataset == d].condition.unique(), key=cond_order)
        rows.append(r"\multicolumn{%d}{@{}l}{\textit{%s}}\\*" % (len(arms) + 1, DS_SHORT[d]))
        for c in conds:
            cell = [cond_tt(c)]
            for a in arms:
                r = s[(s.dataset == d) & (s.condition == c) & (s.other == a)].iloc[0]
                cell.append(r"\shortstack[r]{%s\\(%s)}" % (num(r["mean"], 1), pval(r.p_holm, 2)))
            rows.append(" & ".join(cell) + r"\\")
        rows.append(r"\midrule" if d != DS[-1] else "")
    head = " & ".join(["Condition"] + [arm_head(a) for a in arms]) + r"\\"
    cap = ("Corrected resampled $t$-tests of RGMVF against each other arm on balanced accuracy in the \\texttt{aug} regime, one family per dataset and test condition. "
           "Each cell gives the mean paired difference RGMVF minus the arm, in balanced-accuracy points over the 25 fold--seed pairs, "
           "and the Holm-adjusted $p$ in parentheses (Holm correction over the nine comparisons of the family, $\\alpha=0.05$; test of Nadeau and Bengio with test-to-training ratio $1/4$). "
           "A positive difference favors RGMVF. The conditions \\texttt{gauss}, \\texttt{drift} and \\texttt{dropout} carry the number of corrupted views: 1, or half of the views (5 on forage, 3 on WBMD and on CIMMYT).")
    write("tableS3.tex", longtable("@{}l" + "r" * len(arms) + "@{}", head, [r for r in rows if r != ""], cap, "tab:S3", landscape=True, tabcolsep=1.9))
    return s


# ------------------------------------------------------------------------------------------------- Table S4
def table_s4() -> dict:
    a = pd.read_csv(V5 / "e_r2" / "table_r2a.csv")
    b = pd.read_csv(V5 / "e_r2" / "table_r2b.csv")
    rows, vals = [], {}
    for d in DS:
        ra = a[(a.dataset == d) & (a.arm == "relevance channel")].iloc[0]
        fa = a[(a.dataset == d) & (a.arm == "fusion-weight relevance")].iloc[0]
        for key, name, dd in (("deletion_gap", "Deletion gap (points)", 1), ("shapley_spearman", "Shapley agreement (Spearman)", 2)):
            t = b[(b.dataset == d) & b.comparison.str.endswith(key)].iloc[0]
            m = key if key == "deletion_gap" else "shapley"
            rv, fv = ra[f"{m}_mean" if key == "deletion_gap" else "shapley_spearman_mean"], fa[f"{m}_mean" if key == "deletion_gap" else "shapley_spearman_mean"]
            rs, fs = ra[f"{'deletion_gap' if key == 'deletion_gap' else 'shapley_spearman'}_std"], fa[f"{'deletion_gap' if key == 'deletion_gap' else 'shapley_spearman'}_std"]
            rows.append(" & ".join([DS_SHORT[d], name, f"{num(rv, dd)} ({num(rs, dd)})", f"{num(fv, dd)} ({num(fs, dd)})",
                                    num(t.effect_mean_diff, dd), f"[{num(t.ci_lo, dd)}, {num(t.ci_hi, dd)}]", num(t.statistic, 2),
                                    pval(t.p_raw, 2), pval(t.p_adj, 2)]) + r"\\")
            vals[(d, key)] = dict(rel=rv, fus=fv, diff=t.effect_mean_diff, p_adj=t.p_adj)
        rows.append(" & ".join([DS_SHORT[d], "Stability across seeds (Spearman)", num(ra.stability, 2), num(fa.stability, 2),
                                num(ra.stability - fa.stability, 2), "--", "--", "--", "--"]) + r"\\")
        vals[(d, "stability")] = dict(rel=ra.stability, fus=fa.stability)
        if d != DS[-1]:
            rows.append(r"\midrule")
    head = " & ".join(["Dataset", "Measure", "Relevance weight $\\tilde w_m$", "Fusion weight $w_m$", "Difference", "95\\,\\% CI", "$t$", "raw $p$", "Holm $p$"]) + r"\\"
    cap = ("Relevance-channel ablation E-R2 on the networks of RGMVF in the \\texttt{aug} regime, clean test data: the views of each fold ranked once by the relevance weight $\\tilde w_m$ and once by the fusion weight $w_m$. "
           "Mean (standard deviation) over the 25 fold--seed pairs; difference is the mean paired difference $\\tilde w_m$ minus $w_m$ and its corrected 95\\,\\% confidence interval, "
           "$t$ the corrected resampled $t$-statistic, Holm $p$ the adjustment over the three datasets within each measure. "
           "Stability is the Spearman correlation of the per-sample weights between seeds, averaged over the ten seed pairs; it is one value per dataset and carries no test.")
    write("tableS4.tex", longtable("@{}llllllrrr@{}", head, rows, cap, "tab:S4", landscape=True, tabcolsep=1.2))
    return vals


# ------------------------------------------------------------------------------------------------- Table S5
S5_ARMS = ["energy-only", "agreement-only", "poe_agree", "sensor-check", FUSION_ARM, "rgate10"]


def s5_values() -> dict:
    t = pd.read_csv(V5 / "e_a1" / "table_a1.csv")
    out = {}
    for d in DS:
        h = HALF[d]
        groups = {"Gaussian": [f"gauss1", f"gauss{h}"], "Swap": ["swap1"], "Drift": ["drift1", f"drift{h}"]}
        for a in S5_ARMS:
            col = {}
            cells = {}
            for g, cs in groups.items():
                v = [float(t[(t.Arm == a) & (t.Dataset == d) & (t.Condition == c)]["Detection AUROC mean"].iloc[0]) for c in cs]
                col[g] = float(np.mean(v))
                for c, x in zip(cs, v):
                    cells[c] = x
            col["All"] = float(np.mean(list(cells.values())))
            col["cells"] = cells
            out[(d, a)] = col
    return out


def table_s5() -> dict:
    v = s5_values()
    rows = []
    for d in DS:
        for a in S5_ARMS:
            c = v[(d, a)]
            rows.append(" & ".join([DS_SHORT[d] if a == S5_ARMS[0] else "", arm(a)] + [num(c[g], 1) for g in ("Gaussian", "Swap", "Drift", "All")]) + r"\\")
        diff = {g: v[(d, "rgate10")][g] - v[(d, "energy-only")][g] for g in ("Gaussian", "Swap", "Drift", "All")}
        rows.append(" & ".join(["", r"\emph{RGMVF minus \texttt{energy-only}}"] + [num(diff[g], 1) for g in diff]) + r"\\")
        if d != DS[-1]:
            rows.append(r"\midrule")
    head = " & ".join(["Dataset", "Arm", "Gaussian", "Swap", "Drift", "All"]) + r"\\"
    cap = ("Detection AUROC (\\%) of the reliability-score ablations E-A1 in the \\texttt{aug} regime, from the per-condition means over the 25 fold--seed pairs. "
           "\\emph{Gaussian} averages \\texttt{gauss1} and the half-of-the-views condition, \\emph{Swap} is \\texttt{swap1}, \\emph{Drift} averages \\texttt{drift1} and the half-of-the-views condition, "
           "and \\emph{All} averages those five conditions with equal weight; \\texttt{dropout} and \\texttt{natural} are excluded because every zero-checked score reduces to the zero indicator there (Table~S7). "
           "\\texttt{energy-only} and \\texttt{agreement-only} keep one term of the reliability score, \\texttt{sensor-check} is the zero check plus the one-sided energy z-score with no trained model, "
           "\\texttt{poe\\_agree} is the same two-signal score on a product of probes with no trained fusion weight, and the fusion-weight arm keeps the network of RGMVF but ranks the views by $w_m$. "
           "The last line of each dataset is the difference of the RGMVF row and the \\texttt{energy-only} row in each column.")
    write("tableS5.tex", longtable("@{}llrrrr@{}", head, rows, cap, "tab:S5", small=r"\small"))
    return v


# ------------------------------------------------------------------------------------------------- Table S6
def table_s6() -> pd.DataFrame:
    d1 = pd.read_csv(V5 / "e_d1" / "table_d1.csv")
    a1 = pd.read_csv(V5 / "e_a1" / "table_a1.csv")
    a2 = pd.read_csv(V5 / "e_a1" / "table_a2.csv")
    d1lab = {"rgate10": "rgate10 failure channel", "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "gate": "gate", "mgcecdl": "mgcecdl",
             "consensus_mreg": "consensus_mreg"}
    recs = []
    for t in json.load(open(V5 / "significance_e_d1.json")):
        _, _, _, other, metric, ds, reg, cond = t["comparison"].split()
        m1 = float(d1[(d1.Arm == d1lab["rgate10"]) & (d1.Dataset == ds) & (d1.Regime == reg) & (d1.Condition == cond)]["Detection AUROC mean"].iloc[0])
        m2 = float(d1[(d1.Arm == d1lab[other]) & (d1.Dataset == ds) & (d1.Regime == reg) & (d1.Condition == cond)]["Detection AUROC mean"].iloc[0])
        recs.append(dict(exp="E-D1", ds=ds, reg=reg, cond=cond, other=other, metric="detection AUROC", m1=m1, m2=m2, diff=t["effect_size"],
                         lo=t["ci_low"], hi=t["ci_high"], stat=t["statistic"], p=t["p_value"], padj=t["p_adjusted"]))
    for t in json.load(open(V5 / "significance_e_a1.json")):
        _, _, _, other, metric, ds, cond = t["comparison"].split()
        if metric == "detect_auroc":
            f = lambda arm_: float(a1[(a1.Arm == arm_) & (a1.Dataset == ds) & (a1.Condition == cond)]["Detection AUROC mean"].iloc[0])  # noqa: E731
            name = "detection AUROC"
        else:
            f = lambda arm_: float(a2[(a2.Arm == arm_) & (a2.Dataset == ds) & (a2.Condition == cond)]["Balanced accuracy mean"].iloc[0])  # noqa: E731
            name = "balanced accuracy"
        recs.append(dict(exp="E-A1", ds=ds, reg="aug", cond=cond, other=other, metric=name, m1=f("rgate10"), m2=f(other), diff=t["effect_size"],
                         lo=t["ci_low"], hi=t["ci_high"], stat=t["statistic"], p=t["p_value"], padj=t["p_adjusted"]))
    df = pd.DataFrame(recs)
    rows, last = [], None
    for e in ("E-D1", "E-A1"):
        sub = df[df.exp == e]
        for d in DS:
            for reg in (REGIMES if e == "E-D1" else ["aug"]):
                s2 = sub[(sub.ds == d) & (sub.reg == reg)]
                conds = sorted(s2.cond.unique(), key=cond_order)
                for c in conds:
                    for _, r in s2[s2.cond == c].sort_values("other", key=lambda x: x.map({a: i for i, a in enumerate(["tmc", "qmf", "pdf", "gate", "mgcecdl", "consensus_mreg", "energy-only", "keep-gate-only", "conflict-factor-only"])})).iterrows():
                        key = (e, d, reg)
                        if key != last:
                            rows.append(r"\multicolumn{10}{@{}l}{\textit{%s, %s, regime} \texttt{%s}}\\*" % (e, DS_SHORT[d], esc(reg)))
                        last = key
                        rows.append(" & ".join([cond_tt(c), arm(r.other), r.metric.replace("detection AUROC", "AUROC").replace("balanced accuracy", "BA"),
                                                       num(r.m1, 2), num(r.m2, 2), num(r["diff"], 2), f"[{num(r.lo, 2)}, {num(r.hi, 2)}]",
                                                       num(r.stat, 2), pval(r.p, 2), pval(r.padj, 2)]) + r"\\")
                rows.append(r"\midrule")
    rows = rows[:-1]
    head = " & ".join(["Condition", "Against", "Measure", r"\shortstack[r]{RGMVF\\(ours)}", "Other arm", "Difference", "95\\,\\% CI", "$t$", "raw $p$", "Holm $p$"]) + r"\\"
    cap = ("Holm-adjusted comparisons of RGMVF with each other arm: the fair-detection experiment E-D1 (detection AUROC on \\texttt{gauss}, \\texttt{swap} and \\texttt{drift}, every regime, one Holm family per dataset, regime and condition) "
           "and the real-data ablation E-A1 (\\texttt{aug} regime, one family per dataset, condition and hypothesis: the \\texttt{energy-only} score on detection AUROC, and the \\texttt{keep-gate-only} and \\texttt{conflict-factor-only} arms on balanced accuracy, BA). "
           "The two means are over the 25 fold--seed pairs; the difference is the mean paired difference RGMVF minus the other arm with its corrected 95\\,\\% confidence interval, "
           "$t$ the corrected repeated $k$-fold $t$-statistic with test-to-training ratio $1/4$, and both $p$ columns refer to the same test (raw and Holm-adjusted).")
    write("tableS6.tex", longtable("@{}llllrrrrrr@{}", head, rows, cap, "tab:S6", landscape=True, tabcolsep=3))
    return df


# ------------------------------------------------------------------------------------------------- Table S7
def table_s7() -> pd.DataFrame:
    t = pd.read_csv(V5 / "e_d1" / "table_d2.csv")
    pp = pd.read_csv(V5 / "e_d1" / "d2_per_pair.csv")
    ind = pp.groupby(["dataset", "condition"]).zero_ind.mean()
    rows, recs = [], []
    for d in DS:
        for reg in REGIMES:
            for c in sorted(t[(t.Dataset == d)].Condition.unique(), key=cond_order):
                s = t[(t.Dataset == d) & (t.Regime == reg) & (t.Condition == c)]
                ref = float(s[s.Arm == "zero-check only (reference)"]["Detection AUROC mean"].iloc[0])
                arms_ = s[s.Arm != "zero-check only (reference)"]
                v = arms_["Detection AUROC mean"].astype(float)
                zi = float(ind[(d, c)])
                rg = float(s[s.Arm == "rgate10 failure channel"]["Detection AUROC mean"].iloc[0])
                mx = float((v - zi).abs().max())
                recs.append(dict(ds=d, reg=reg, cond=c, ind=zi, ref=ref, rgate=rg, lo=float(v.min()), hi=float(v.max()), maxdiff=mx, n=int(len(arms_))))
                rows.append(" & ".join([DS_SHORT[d] if (reg == REGIMES[0] and c == sorted(t[t.Dataset == d].Condition.unique(), key=cond_order)[0]) else "",
                                        REG_TXT[reg] if True else "", cond_tt(c), num(zi, 2), num(ref, 2), num(rg, 2),
                                        f"{num(v.min(), 2)}--{num(v.max(), 2)}", num(mx, 2), str(len(arms_))]) + r"\\")
        if d != DS[-1]:
            rows.append(r"\midrule")
    head = " & ".join(["Dataset", "Regime", "Condition", r"\shortstack[r]{Zero\\indicator}", "Reference", r"\shortstack[r]{RGMVF\\(ours)}", r"\shortstack{Zero-checked\\arms (range)}", r"\shortstack[r]{Max $|$arm\\$-$ indicator$|$}", "Arms"]) + r"\\"
    cap = ("Zero check on \\texttt{dropout} and \\texttt{natural} (E-D1), detection AUROC (\\%) in each regime. \\emph{Zero indicator} is the AUROC of the indicator that a view is all zeros, with ties counted one half, averaged over the 25 fold--seed pairs; "
           "\\emph{Reference} is the same indicator with ties broken at random under a fixed seed; \\emph{RGMVF} is the reliability score with its own zero check ($-50$ floor). "
           "\\emph{Zero-checked arms} gives the smallest and largest AUROC over all arms with a zero check (RGMVF, TMC, QMF, PDF, \\texttt{gate}, M-GCECDL, \\texttt{late\\_avg}, \\texttt{concat}, Consensus), "
           "and the next column the largest absolute difference between any of those arms and the zero indicator. "
           "\\texttt{dropout1} drops one view and the half condition drops 5 views on Forage and 3 on WBMD and CIMMYT.")
    write("tableS7.tex", longtable("@{}lllrrrcrr@{}", head, rows, cap, "tab:S7", small=r"\scriptsize", tabcolsep=2))
    return pd.DataFrame(recs)


# ------------------------------------------------------------------------------------------------- Table S8
S8_ARMS = ["rgate10", FUSION_ARM, "keep-gate-only", "conflict-factor-only", "poe_agree"]


def table_s8() -> pd.DataFrame:
    t = pd.read_csv(V5 / "e_a1" / "table_a2.csv")
    conds = ["clean", "gauss1", "gauss3", "gauss5", "swap1", "drift1", "drift3", "drift5", "dropout1", "dropout3", "dropout5", "natural"]
    recs, rows = [], []
    for d in DS:
        h = HALF[d]
        cs = ["clean", "gauss1", f"gauss{h}", "swap1", "drift1", f"drift{h}", "dropout1", f"dropout{h}", "natural"]
        m = {a: [] for a in S8_ARMS}
        n = {a: [] for a in S8_ARMS}
        for c in cs:
            cell = [DS_SHORT[d] if c == "clean" else "", cond_tt(c)]
            for a in S8_ARMS:
                r = t[(t.Arm == a) & (t.Dataset == d) & (t.Condition == c)].iloc[0]
                cell.append(f"{num(r['Balanced accuracy mean'], 2)} ({num(r['sd'], 2)})")
                cell.append(num(r["NLL"], 2))
                m[a].append(r["Balanced accuracy mean"])
                n[a].append(r["NLL"])
                recs.append(dict(ds=d, cond=c, arm=a, bacc=r["Balanced accuracy mean"], nll=r["NLL"]))
            rows.append(" & ".join(cell) + r"\\")
        rows.append(r"\cmidrule(l){2-12}")
        cell = ["", r"\emph{mean of the nine}"]
        for a in S8_ARMS:
            cell += [num(float(np.mean(m[a])), 2), num(float(np.mean(n[a])), 2)]
            recs.append(dict(ds=d, cond="mean9", arm=a, bacc=float(np.mean(m[a])), nll=float(np.mean(n[a]))))
        rows.append(" & ".join(cell) + r"\\")
        if d != DS[-1]:
            rows.append(r"\midrule")
    head1 = "&" + "".join(rf"&\multicolumn{{2}}{{c}}{{{arm(a)}}}" for a in S8_ARMS) + r"\\"
    cm = "".join(rf"\cmidrule(lr){{{3 + 2 * i}-{4 + 2 * i}}}" for i in range(len(S8_ARMS)))
    head = head1 + cm + "\n" + " & ".join(["Dataset", "Condition"] + ["BA (sd)", "NLL"] * len(S8_ARMS)) + r"\\"
    cap = ("Balanced accuracy (BA, \\%, with its standard deviation over the 25 fold--seed pairs) and negative log-likelihood (NLL) of RGMVF, the fusion-weight arm, "
           "the \\texttt{keep-gate-only} and \\texttt{conflict-factor-only} ablations and \\texttt{poe\\_agree} in the \\texttt{aug} regime under each test condition (E-A1). "
           "The last line of each dataset averages the nine conditions with equal weight. The half-of-the-views conditions corrupt 5 views on Forage and 3 on WBMD and CIMMYT.")
    write("tableS8.tex", longtable("@{}ll" + "rr" * len(S8_ARMS) + "@{}", head, rows, cap, "tab:S8", landscape=True, tabcolsep=2))
    return pd.DataFrame(recs)


# ------------------------------------------------------------------------------------------------- Table S9
def table_s9() -> dict:
    def load(folder):
        r1 = pd.read_csv(folder / "table_r1.csv")
        return dict(r1=r1, sm=json.load(open(folder / "summary.json")), mm=json.load(open(folder / "mixed_model.json")),
                    jt=r1[r1.Quantity.str.startswith("Jonckheere")].iloc[0], pg=r1[r1.Quantity.str.startswith("Page")].iloc[0],
                    sl=r1[r1.Quantity.str.contains("date_order slope")].iloc[0], pc=r1[r1.Quantity.str.contains("predicted_class")].iloc[0])
    W = load(V5 / "e_r1")                      # relevance weight
    L = load(V5 / "e_r1_loo" / "run")          # leave-one-out score
    closer = json.load(open(V5 / "e_r1_loo" / "closer.json"))["leave-one-out"]
    dc = pd.read_csv(V5 / "e_r1" / "date_class.csv")

    def stat_rows(X, sym, d):
        sm, jt, pg, sl, pc = X["sm"], X["jt"], X["pg"], X["sl"], X["pc"]
        return [
            r"\multicolumn{6}{p{12.6cm}}{\emph{Internal consistency: thermal " + sym + r" against the drought-score classes (training labels)}}\\",
            " & ".join(["Jonckheere--Terpstra, one-sided", "$z$", num(jt.Statistic, 2), "--", pval(jt.p, 2), f"{int(sm['jonckheere']['n_genotypes'])} genotypes, {sm['jonckheere']['cells']} genotype--class cells"]) + r"\\",
            r"\midrule",
            r"\multicolumn{6}{p{12.6cm}}{\emph{External reading, reported in the main text: thermal " + sym + r" against the soil-water deficit order T2 $<$ T4 $<$ T5}}\\",
            " & ".join(["Page's trend test, one-sided", "$L$", num(pg.Statistic, 0), "--", pval(pg.p, 2), f"{int(pg['n genotypes'])} genotypes"]) + r"\\",
            " & ".join(["Mixed model, date slope per date", "Wald $z$", num(sl.Statistic, 2), f"{num(sl.Estimate, d)} [{num(sl['CI lower'], d)}, {num(sl['CI upper'], d)}]", pval(sl.p, 2), f"{int(sm['rows_used'])} rows, {int(sl['n genotypes'])} genotypes"]) + r"\\",
            " & ".join(["Mixed model, predicted-class effect", "Wald $\\chi^2_2$", num(pc.Statistic, 2), "--", pval(pc.p, 2) if pc.p > 0 else "$<10^{-300}$", f"{int(sm['rows_used'])} rows, {int(pc['n genotypes'])} genotypes"]) + r"\\",
        ]

    def date_rows(get, d, title):
        out = [r"\multicolumn{6}{p{12.6cm}}{\emph{" + title + r"}}\\"]
        for c, lab in ((-1, "All plants"), (0, "Low score"), (1, "Intermediate score"), (2, "High score")):
            g = get(c)
            out.append(f"{lab} & " + r"\multicolumn{5}{l}{" + ";\\quad ".join(
                f"{dd}: {num(g[o][0], d)} ({int(g[o][1])})" if o in g else f"{dd}: --" for o, dd in enumerate(("T2", "T4", "T5"))) + r"}\\")
        return out

    cl = pd.DataFrame(closer["per_class_date"])

    def loo_get(c):
        g = cl if c == -1 else cl[cl.pred == c]
        return {o: ((x["mean"] * x["plants"]).sum() / x["plants"].sum(), x["plants"].sum()) for o, x in g.groupby("date_order")}

    def w_get(c):
        g = dc[dc.pred == c].set_index("date_order")
        return {o: (g.loc[o, "mean"], g.loc[o, "size"]) for o in g.index}

    rows = [r"\multicolumn{6}{p{12.6cm}}{\textbf{Leave-one-out score $\Delta$ (output of the method)}}\\"]
    rows += stat_rows(L, "leave-one-out score $\\Delta$", 3)
    rows += [r"\midrule"] + date_rows(loo_get, 3, "Description, not declared in advance: mean score at T2, T4 and T5 (number of plants), by class predicted for the plant")
    rows += [r"\midrule", r"\multicolumn{6}{p{12.6cm}}{\textbf{Relevance weight $\tilde w$ (comparator)}}\\"]
    rows += stat_rows(W, "relevance weight $\\tilde w$", 3)
    rows += [r"\midrule"] + date_rows(w_get, 2, "Description, not declared in advance: mean weight at T2, T4 and T5 (number of plants), by class predicted for the plant")
    head = " & ".join(["Test", "Statistic", "Value", "Estimate [95\\,\\% CI]", "$p$", "Sample"]) + r"\\"
    cap = ("Trend tests on the thermal-view leave-one-out score $\\Delta$ and on the thermal relevance weight $\\tilde{w}$ of RGMVF on Forage (E-R1), taken out of fold from the \\texttt{aug}-regime models on clean test data and averaged over the five seeds. "
           "The leave-one-out score comes from the rerun of E-R1 with that score (\\texttt{e\\_r1\\_loo}); the relevance weight is the comparator and comes from the original E-R1 run. "
           "For each, the first test reads the quantity against the three drought-score classes, which are the training labels of Forage, so it is an internal consistency check only and no claim rests on it. "
           "The remaining rows are the external reading against the soil-water deficit, which the model never receives, reported with the linear mixed model "
           "\\texttt{thermal\\_relevance} $\\sim$ \\texttt{date\\_order} $+$ \\texttt{C(predicted\\_class)} $+\\,(1\\mid\\texttt{genotype})$ fitted by REML. "
           "The means by date of the leave-one-out score are the plant-weighted means of the class-by-date means of the closer look.")
    write("tableS9.tex", longtable("@{}p{3.3cm}lrlrp{3.2cm}@{}", head, rows, cap, "tab:S9", small=r"\small", tabcolsep=2))
    return dict(jt=W["jt"], pg=W["pg"], sl=W["sl"], sm=W["sm"], mm=W["mm"], Ljt=L["jt"], Lpg=L["pg"], Lsl=L["sl"])


# ------------------------------------------------------------------------------------------------- Table S10
def table_s10() -> pd.DataFrame:
    h3 = json.load(open(V5 / "e_s1" / "h3_mgcecdl_vs_gate.json"))
    df = pd.DataFrame(h3["rows"])
    rows = []
    for d in DS:
        for reg in ("aug_ln20", "aug_ln40"):
            r = df[(df.dataset == d) & (df.regime == reg)].iloc[0]
            rows.append(" & ".join([DS_SHORT[d] if reg == "aug_ln20" else "", r"\texttt{%s}" % esc(reg), num(r.mgcecdl, 2), num(r.gate, 2),
                                    num(r.mean_diff, 2), pval(r.p, 2), pval(r.p_holm, 2)]) + r"\\")
    head = " & ".join(["Dataset", "Regime", "M-GCECDL", r"\texttt{gate}", "Difference", "$p$", "Holm $p$"]) + r"\\"
    cap = ("Robustness of M-GCECDL to wrong labels: balanced accuracy (\\%) on clean test data of M-GCECDL and \\texttt{gate} trained with 20 and 40\\,\\% label noise, "
           "mean over the 25 fold--seed pairs, and the corrected resampled $t$-test of the difference M-GCECDL minus \\texttt{gate} "
           "(test of Nadeau and Bengio with test-to-training ratio $1/4$), with Holm's correction over the six dataset--regime tests.")
    write("tableS10.tex", longtable("@{}llrrrrr@{}", head, rows, cap, "tab:S10", small=r"\small", tabcolsep=4))
    return df


# ------------------------------------------------------------------------------------------------- figures
ARM_STYLE = {"rgate10": ("RGMVF (ours)", "#d62728", "o"), "gate": ("gate", "#1f77b4", "s"), "late_avg": ("late_avg", "#2ca02c", "^"),
             "concat": ("concat", "#8c564b", "v"), "hgb": ("hgb", "#000000", "X"), "tmc": ("TMC", "#9467bd", "D"), "qmf": ("QMF", "#e377c2", "P"),
             "pdf": ("PDF", "#17becf", "<"), "mgcecdl": ("M-GCECDL", "#7f7f7f", "h"), "consensus_mreg": ("Consensus", "#bcbd22", "p")}


def table_s11() -> None:
    """Symbols of the method section (static text, kept here so that every table file has one producer)."""
    g = [("Data", [(r"$\mathbf{x}$, $\mathbf{x}^{(m)}$, $x_i$", "standardized sample, its block for view $m$, its $i$-th entry"), ("$P$, $M$, $K$, $N$", "columns, views, classes, mini-batch size"),
                   (r"$\mathcal{I}_m$, $d_m$", "columns owned by view $m$ and their number"), (r"$y$, $\hat{y}$", "label and predicted class"),
                   (r"$\zeta_m$, $\pi_m=1-\zeta_m$", "missing-view indicator (all entries zero) and presence"), (r"$\alpha_{nm}$", "training augmentation corrupted view $m$ of sample $n$")]),
         ("Networks", [(r"$E_m$, $\mathbf{h}_m$, $L$", "encoder, embedding and its width"), (r"$J$, $D_j$, $\mathbf{W}^{(j)}_m$, $\mathbf{b}^{(j)}_m$", "encoder layers, widths, weight matrices and biases"),
                       (r"$\boldsymbol{\ell}_m$, $\mathbf{p}_m$", "logits and class distribution of the fusion head"), (r"$\tilde{\boldsymbol{\ell}}_m$, $\tilde{\mathbf{p}}_m$", "the same quantities of the probe"),
                       (r"$f_{\theta}$, $f_{\psi}$, $b_0$", "gate and conflict perceptrons, initial gate bias")]),
         ("Weights of a view", [(r"$\omega_m$", "exponent of the generic product of experts"), ("$g_m$", "keep-gate, fitted to the corruption target"), (r"$\rho_m$", "conflict factor"),
                                (r"$w_m=g_m\rho_m$", "\\emph{fusion weight}: how much view $m$ counts in the prediction"), (r"$\tilde{w}_m=Mq^{\star}_m$", "\\emph{relevance weight}: how much view $m$ supports the predicted class"), (r"$\Delta_m$", "leave-one-view-out score: fall of the predicted class's log-probability without view $m$"),
                                ("$r_m$", "\\emph{reliability score}: low when view $m$ looks failed; enters no weight")]),
         ("Features and score terms", [(r"$\phi_{m,1},\dots,\phi_{m,4}$", "entropy, energy typicality, largest and mean agreement"), (r"$\kappa_{m'm}$", "pairwise agreement of two probes, in $[0,1]$"), ("$e_m$", "log energy of the view block"),
                                       (r"$\mu_m$, $\sigma_m$", "running median and unscaled median absolute deviation of $e_m$; superscript all: every training row, cl: clean rows"),
                                       (r"$z^{\mathrm{all}}_m$, $z_m$", "energy z-score against all rows and against clean rows"), (r"$\xi_m$, $\tilde{\mathbf{p}}^{(-m)}$", "leave-one-out agreement and its reference distribution"), (r"$r_{\mathrm{floor}}$", "score of a missing view")]),
         ("Losses", [(r"$\mathcal{L}$", "training objective; subscripts fus, probe, gate, conf and vd name its terms"), (r"$\nu_{\mathrm{gate}}$, $\nu_{\mathrm{vd}}$", "weights of the gate and view-subset losses"), (r"$\chi_{nm}$, $\beta_{nm}$, $\tau$", "targets of the gate and of the conflict factor, temperature of the latter"),
                     (r"$\delta_m$, $\eta$", "view selector and drop probability of the view-subset loss")]),
         ("Relevance solver", [(r"$\mathcal{Q}$, $\mathbf{q}$, $\mathbf{q}^{\star}$", "simplex over views, a point of it and the solution"), (r"$\lambda$, $\upsilon$, $T$", "penalty weight, damping and number of steps"), (r"$\gamma_m$", "gradient of the likelihood term")]),
         ("Constants", [(r"$\epsilon_{\mathrm{p}}$, $\epsilon_{\mathrm{e}}$, $\epsilon_{\mathrm{z}}$", "numerical-stability constants")])]
    rows = []
    for i, (name, items) in enumerate(g):
        if i:
            rows.append(r"\midrule")
        rows += [f"{name if j == 0 else ''} & {a} & {b.replace(chr(92) * 2, chr(92))}\\\\" for j, (a, b) in enumerate(items)]
    write("tableS11.tex", longtable("@{}p{2.9cm}p{4.3cm}p{7.2cm}@{}", r"Group & Symbol & Meaning\\", rows,
                                     "Symbols of the method section of the manuscript, grouped by role. Three quantities of a view are kept apart throughout: its fusion weight, its relevance weight and its reliability score.",
                                     "tab:S11", small=r"\small", tabcolsep=4))


def table_s12() -> pd.DataFrame:
    """Size of the two terms of the reliability score, from the stored E-A1 scores (seed 42, out of fold)."""
    base = ROOT / "restructure/poc/results_real_v5/ablation_scores"
    conds = [("clean", "intact, clean rows", False), ("gauss1", "Gaussian noise", True), ("drift1", "drift", True), ("swap1", "swap", True)]
    out, rows = [], []
    for di, d in enumerate(DS):
        if di:
            rows.append(r"\midrule")
        acc = {}
        for fo in range(5):
            z = np.load(base / f"{d}|rgate10|42|{fo}.npz")
            for c, _, bad in conds:
                key = c if f"{c}|mask" in z.files else None
                if key is None:  # no stored clean block: the intact views of the Gaussian condition are clean views
                    m, ag, en = z["gauss1|mask"].astype(bool), z["gauss1|agreement-only"], z["gauss1|energy-only"]
                    sel = ~m & (ag > -50)
                else:
                    m, ag, en = z[f"{c}|mask"].astype(bool), z[f"{c}|agreement-only"], z[f"{c}|energy-only"]
                    sel = (m if bad else ~m) & (ag > -50)
                acc.setdefault(c, []).append(np.c_[ag[sel], -en[sel]])
        for i, (c, lab, _) in enumerate(conds):
            v = np.concatenate(acc[c])
            q = np.percentile(v, [25, 50, 75], axis=0)
            out.append(dict(dataset=d, cond=c, xi=q[1, 0], z=q[1, 1], n=len(v)))
            cell = lambda k: f"{num(q[1, k])} [{num(q[0, k])}, {num(q[2, k])}]"
            rows.append(f"{DS_SHORT[d] if i == 0 else ''} & {lab} & {cell(0)} & {cell(1)}\\\\")
    write("tableS12.tex", longtable("@{}llrr@{}", r"Dataset & Views & Agreement $\xi_m$ & Energy excess $\max(0,z_m)$\\", rows,
                                     "Size of the two terms of the reliability score on present views, as median [quartiles], from the out-of-fold scores of RGMVF in the \\texttt{aug} regime with one corrupted view per sample (E-A1, seed 42). $\\xi_m$ is an expected log-probability and $z_m$ counts median absolute deviations. Their quartile ranges on intact views are of the same order; under Gaussian noise and drift the energy term is the larger one, and under swap it stays near its intact level.",
                                     "tab:S12", small=r"\small", tabcolsep=6))
    return pd.DataFrame(out)


PARTIAL = ROOT / "restructure/poc/results_partial"
S13_SCORES = [("published score", "RGMVF, $r_m$"), ("agreement term alone", "\\quad agreement term alone"),
              ("energy term alone", "\\quad energy term alone"), ("two-sided score", "$r_m$ with two-sided energy"),
              ("sensor check, one-sided", "sensor-check"), ("sensor check, two-sided", "sensor-check, two-sided"),
              ("poe_agree", r"\texttt{poe\_agree}"), ("gate", r"\texttt{gate}"), ("TMC", "TMC"), ("QMF", "QMF"), ("PDF", "PDF"),
              ("mgcecdl", "M-GCECDL"), ("consensus_mreg", "Consensus")]


def table_s13() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """E-P1, views with part of their entries missing: detection AUROC per score, balanced accuracy of RGMVF, tests."""
    a = pd.read_csv(PARTIAL / "table_p1a.csv").rename(columns={"Detection AUROC mean": "auroc"})
    tests = pd.read_csv(PARTIAL / "table_p1b.csv")
    acc = pd.read_csv(PARTIAL / "table_p1c.csv")
    acc = acc[acc.arm == "rgate10"]
    rows = []
    for di, d in enumerate(DS):
        if di:
            rows.append(r"\midrule")
        conds = ["partial25_1", "partial50_1", "partial75_1", f"partial50_{HALF[d]}", "attenuation1", "partial_natural", "gauss1", "swap1", "drift1"]
        g = a[a.Dataset == d].set_index(["Score", "Condition"]).auroc
        for i, (s, lab) in enumerate(S13_SCORES):
            v = [g.get((s, c), float("nan")) for c in conds]
            rows.append(f"{DS_SHORT[d] if i == 0 else ''} & {lab} & " + " & ".join(num(x, 1) for x in v) + r"\\")
        b = acc[acc.dataset == d].set_index("condition")["mean"]
        rows.append(f" & Accuracy of RGMVF (clean {num(b['clean'], 1)}) & " + " & ".join(
            num(b.get(c, float("nan")), 1) for c in conds[:5] + [None] + conds[6:]) + r"\\")
    head = (r" & & \multicolumn{3}{c}{Missing share, one view} & Half the & One view & Partly & \multicolumn{3}{c}{One view}\\" "\n"
            r"\cmidrule(lr){3-5}\cmidrule(lr){9-11}" "\n"
            r"Dataset & Score & 25\,\% & 50\,\% & 75\,\% & views, 50\,\% & $\times0.5$ & observed & gauss & swap & drift\\")
    write("tableS13.tex", longtable("@{}llrrrrrrrrr@{}", head, rows,
          "Views with part of their entries missing (E-P1): detection AUROC (\\%) of each per-view score, and balanced accuracy (\\%) of RGMVF in the last row of each dataset, as means over 25 fold--seed pairs in the \\texttt{aug} regime. "
          "A random share of the entries of a view was set to the training mean, or the whole view was multiplied by 0.5; AUROC is taken over the views present in the sample, and 50 is chance. "
          "\\emph{Partly observed}: the WBMD rows whose recorded data miss part of a view, a description only, because those rows may also differ in date and site. "
          "The two-sided variants subtract $|z_m|$ instead of $\\max(0,z_m)$. "
          "With half of the entries of one view missing, $r_m$ was below chance on every dataset (corrected resampled $t$-test, Holm-adjusted $p<0.001$) and the two-sided term raised it on every dataset ($p<0.001$), "
          "at a significant cost under gauss and drift on all three; the drop of RGMVF in balanced accuracy was significant on WBMD ($p=0.036$) and CIMMYT ($p=0.001$), not on Forage ($p=0.16$). "
          "Where the data record which entries are missing, that record finds these views without any score.", "tab:S13", tabcolsep=2.6))
    return a, tests, acc


def style() -> None:
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
                         "legend.fontsize": 7.5, "figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False,
                         "pdf.fonttype": 42, "axes.linewidth": 0.6, "lines.linewidth": 1.0})


def fig_s1() -> dict:
    a = pd.read_csv(REAL / "main_metrics.csv")
    b = pd.read_csv(V4 / "main_metrics.csv")
    m = pd.concat([a[a.arm.isin(ARM_ORDER)], b])
    m = m[(m.regime == "aug") & (m.metric == "bacc")]
    g = m.groupby(["dataset", "arm", "condition"]).value.mean()
    style()
    fig, axes = plt.subplots(3, 1, figsize=(6.3, 7.4), sharex=False)
    labels_x = ["clean", "gauss 1", "gauss h", "swap 1", "drift 1", "drift h", "dropout 1", "dropout h", "natural"]
    res = {}
    for ax, d in zip(axes, DS):
        h = HALF[d]
        cs = ["clean", "gauss1", f"gauss{h}", "swap1", "drift1", f"drift{h}", "dropout1", f"dropout{h}", "natural"]
        for i, arm_ in enumerate(ARM_ORDER):
            lab, col, mk = ARM_STYLE[arm_]
            ys = [g[(d, arm_, c)] for c in cs]
            xs = np.arange(len(cs)) + (i - 4.5) * 0.065
            ax.plot(xs, ys, linestyle="none", marker=mk, color=col, markersize=4.6 if arm_ != "rgate10" else 5.6, markeredgewidth=0.4,
                    markeredgecolor="white" if arm_ != "hgb" else "black", label=lab, zorder=3 if arm_ == "rgate10" else 2)
            for c, y in zip(cs, ys):
                res[(d, arm_, c)] = float(y)
        ax.set_xticks(range(len(cs)))
        ax.set_xticklabels(labels_x)
        ax.set_ylabel("Balanced accuracy (%)")
        ax.set_title(DS_FULL[d], loc="left", fontsize=8, fontweight="bold")
        ax.grid(axis="y", linewidth=0.3, alpha=0.6)
        for x in range(len(cs) - 1):
            ax.axvline(x + 0.5, color="0.9", linewidth=0.4, zorder=0)
    axes[-1].set_xlabel("Test condition (h: half of the views corrupted, 5 on Forage and 3 on WBMD and CIMMYT)")
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.005), handletextpad=0.2, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG / "figS1.pdf")
    plt.close(fig)
    return res


def read_hist():
    return pd.read_csv(ILLUS / "history.csv")


def mean_sd(h: pd.DataFrame, col: str, min_folds: int = 3):
    piv = h.pivot(index="epoch", columns="fold", values=col)
    piv = piv[piv.notna().sum(axis=1) >= min_folds]
    return piv.index.values, piv.mean(axis=1).values, piv.std(axis=1).fillna(0).values


def fig_s2(hist: pd.DataFrame) -> None:
    style()
    terms = {"fused_nll": "fused NLL", "probe_nll": "probe NLL (sum)", "gate_bce": "gate BCE", "conflict_kl": "conflict KL",
             "vdrop_nll": "view-dropout NLL", "total": "total"}
    cols = plt.get_cmap("tab10")
    fig, axes = plt.subplots(2, 3, figsize=(6.3, 4.4), sharex="col", sharey="row")
    h = hist[hist.arm == "rgate10"]
    for c, d in enumerate(DS):
        hs = h[h.dataset == d]
        for r, split in enumerate(("train", "val")):
            ax = axes[r, c]
            for k, (t, lab) in enumerate(terms.items()):
                x, m, s = mean_sd(hs, f"{split}_{t}")
                ax.plot(x, m, color=cols(k), linestyle="--" if t == "total" else "-", label=lab)
                ax.fill_between(x, np.maximum(m - s, 1e-6), m + s, color=cols(k), alpha=0.15, linewidth=0)
            ax.set_yscale("log")
            if r == 0:
                ax.set_title(DS_FULL[d], fontsize=8)
            if r == 1:
                ax.set_xlabel("epoch")
            if c == 0:
                ax.set_ylabel(f"{split} loss")
    hh, ll = axes[0, 0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(FIG / "figS2.pdf")
    plt.close(fig)


def fig_s3(hist: pd.DataFrame) -> dict:
    style()
    arms = {"rgate10": "RGMVF (ours)", "late_avg": "late_avg", "gate": "gate", "tmc": "TMC"}
    colr = {"rgate10": "#d62728", "late_avg": "#2ca02c", "gate": "#1f77b4", "tmc": "#9467bd"}
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.5))
    best = {}
    for ax, d in zip(axes, DS):
        for a, lab in arms.items():
            x, m, s = mean_sd(hist[(hist.dataset == d) & (hist.arm == a)], "val_bacc")
            ax.plot(x, m, color=colr[a], label=lab)
            ax.fill_between(x, m - s, m + s, color=colr[a], alpha=0.15, linewidth=0)
            best[(d, a)] = float(m.max())
        ax.set_title(DS_FULL[d], fontsize=8)
        ax.set_xlabel("epoch")
    axes[0].set_ylabel("validation balanced accuracy (%)")
    hh, ll = axes[0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(FIG / "figS3.pdf")
    plt.close(fig)
    return best


def roc_curve(y: np.ndarray, s: np.ndarray):
    o = np.argsort(-s, kind="mergesort")
    y = y[o]
    s = s[o]
    tp = np.cumsum(y)
    fp = np.cumsum(1 - y)
    keep = np.r_[np.where(np.diff(s))[0], len(s) - 1]
    tpr = np.r_[0, tp[keep] / tp[-1]]
    fpr = np.r_[0, fp[keep] / fp[-1]]
    return fpr, tpr, float(np.trapezoid(tpr, fpr)) if hasattr(np, "trapezoid") else float(np.trapz(tpr, fpr))


def load_illus(d: str, a: str) -> tuple[np.ndarray, np.ndarray]:
    ys, ps = [], []
    for f in range(5):
        z = np.load(ILLUS / f"{d}|{a}|{f}.npz")
        ys.append(z["y"])
        ps.append(z["clean|p"])
    return np.concatenate(ys), np.concatenate(ps)


def fig_s4() -> dict:
    style()
    fig, axes = plt.subplots(3, 3, figsize=(6.3, 6.4), gridspec_kw={"wspace": 0.45, "hspace": 0.45})
    out = {}
    for r, d in enumerate(DS):
        for c, a in enumerate(("rgate10", "late_avg")):
            y, p = load_illus(d, a)
            K = p.shape[1]
            cm = np.zeros((K, K))
            for t, q in zip(y, p.argmax(1)):
                cm[t, q] += 1
            cmn = cm / cm.sum(1, keepdims=True)
            ax = axes[r, c]
            ax.imshow(cmn, vmin=0, vmax=1, cmap="viridis")
            for i in range(K):
                for j in range(K):
                    ax.text(j, i, f"{cmn[i, j]:.2f}", ha="center", va="center", fontsize=7 if K > 3 else 7.5,
                            color="white" if cmn[i, j] < 0.5 else "black")
            ax.set_xticks(range(K))
            ax.set_yticks(range(K))
            ax.set_xticklabels([f"c{k}" for k in range(K)])
            ax.set_yticklabels([f"c{k}" for k in range(K)])
            ax.spines[:].set_visible(False)
            if r == 0:
                ax.set_title("RGMVF (ours)" if a == "rgate10" else "late_avg", fontsize=8)
            if r == 2:
                ax.set_xlabel("predicted class")
            if c == 0:
                ax.set_ylabel(f"{DS_SHORT[d]}\ntrue class")
            out[(d, a, "diag")] = [float(v) for v in np.diag(cmn)]
        ax = axes[r, 2]
        for a, ls in (("rgate10", "-"), ("late_avg", "--")):
            y, p = load_illus(d, a)
            for k in range(p.shape[1]):
                fpr, tpr, auc = roc_curve((y == k).astype(float), p[:, k])
                ax.plot(fpr, tpr, linestyle=ls, color=plt.get_cmap("tab10")(k), linewidth=1.0)
                out[(d, a, f"auc{k}")] = auc
        ax.plot([0, 1], [0, 1], color="0.7", linewidth=0.5)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.set_ylabel("true positive rate")
        if r == 0:
            ax.set_title("one-vs-rest ROC", fontsize=8)
        if r == 2:
            ax.set_xlabel("false positive rate")
        if r == 0:
            from matplotlib.lines import Line2D
            ax.legend(handles=[Line2D([], [], color="k", linestyle="-", label="RGMVF (ours)"), Line2D([], [], color="k", linestyle="--", label="late_avg")] +
                      [Line2D([], [], color=plt.get_cmap("tab10")(k), label=f"c{k}") for k in range(3)], loc="lower right", frameon=False, fontsize=7)
    fig.savefig(FIG / "figS4.pdf", bbox_inches="tight")
    plt.close(fig)
    return out


def timing_medians() -> pd.DataFrame:
    a = pd.read_csv(REAL / "main_timing.csv")
    b = pd.read_csv(V4 / "main_timing.csv")
    t = pd.concat([a[a.arm.isin(ARM_ORDER)], b])
    t = t[t.regime == "aug"]
    return t.groupby(["dataset", "arm"]).seconds.median().unstack()


def fig_s5() -> pd.DataFrame:
    style()
    med = timing_medians()
    order = DS  # left Forage, middle WBMD, right CIMMYT
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.9), sharey=True)
    arms = ARM_ORDER[::-1]
    for ax, d in zip(axes, order):
        vals = [float(med.loc[d, a]) for a in arms]
        ax.barh(range(len(arms)), vals, color=[ARM_STYLE[a][1] for a in arms], height=0.7)
        for i, v in enumerate(vals):
            ax.text(v, i, f" {v:.1f}", va="center", fontsize=7)
        ax.set_yticks(range(len(arms)))
        ax.set_yticklabels([ARM_STYLE[a][0] for a in arms])
        ax.set_title(DS_FULL[d], fontsize=8)
        ax.set_xlabel("median time per run (s)")
        ax.set_xlim(0, max(vals) * 1.28)
    fig.tight_layout()
    fig.savefig(FIG / "figS6.pdf")
    plt.close(fig)
    return med


def fig_s6() -> dict:
    style()
    g = np.load(ILLUS / "graded|seed42.npz")
    q = g["quality"].ravel()
    names = {0: "good", 1: "weak", 2: "failed", 3: "conflicting"}
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.5))
    stats = {}
    for ax, key, lab in ((axes[0], "rgate10", "reliability score $r_m$ of RGMVF"), (axes[1], "bayes", "Bayes reference (posterior of the view state)")):
        v = g[key].ravel()
        data = [v[q == k] for k in names]
        ax.boxplot(data, tick_labels=[names[k] for k in names], showfliers=False, medianprops={"color": "k"}, boxprops={"linewidth": 0.7})
        ax.set_ylabel(lab if key == "rgate10" else "reference score")
        ax.set_xlabel("quality state of the view")
        stats[key] = {names[k]: float(np.median(v[q == k])) for k in names}
    axes[1].set_ylabel("Bayes reference score")
    fig.tight_layout()
    fig.savefig(FIG / "figS5.pdf")
    plt.close(fig)
    return stats


# ------------------------------------------------------------------------------------------------- body quotes vs tables
def crosscheck(S1, S2, S3df, S4, S5, S6, S7, S8, S9, F1, F5, F3, F4):
    # ---- Table S2 (pooled)
    e = S2[("bacc", "aug")]
    P = "Table S2"
    chk(P, "bacc aug: Friedman chi2", 89.35, e["chi2"], 2)
    chk(P, "bacc aug: Friedman p (2.2e-15)", 2.2e-15, e["p"], tol=0.05e-15)
    chk(P, "bacc aug: blocks", 24, e["blocks"])
    for a, v in (("rgate10", 2.33), ("gate", 3.17), ("late_avg", 3.54)):
        chk(P, f"bacc aug: mean rank {a}", v, e["ranks"][a], 2)
    ph = {p["arm"]: p["p_holm"] for p in e["posthoc"]}
    sep = [a for a in ("tmc", "qmf", "pdf", "hgb", "concat", "mgcecdl", "consensus_mreg") if ph[a] < 0.05]
    chk_bool(P, "bacc aug: Holm separates RGMVF from TMC, QMF, PDF, hgb, concat, mgcecdl, consensus_mreg", "all 7 separated",
             len(sep) == 7, f"p_Holm<0.05 for {len(sep)}/7: " + ", ".join(f"{a} {ph[a]:.2g}" for a in sep))
    chk_bool(P, "bacc aug: Holm does not separate gate, late_avg", "gate and late_avg not separated", ph["gate"] >= 0.05 and ph["late_avg"] >= 0.05,
             f"gate {ph['gate']:.3f}, late_avg {ph['late_avg']:.3f}")
    e = S2[("nll", "aug")]
    chk(P, "NLL aug: Friedman chi2", 134.10, e["chi2"], 2)
    chk(P, "NLL aug: Friedman p (1.7e-24)", 1.7e-24, e["p"], tol=0.05e-24)
    chk(P, "NLL aug: mean rank RGMVF", 3.33, e["ranks"]["rgate10"], 2)
    chk(P, "NLL aug: mean rank gate", 2.88, e["ranks"]["gate"], 2)
    ph = {p["arm"]: p["p_holm"] for p in e["posthoc"]}
    chk(P, "NLL aug: Holm p RGMVF vs gate", 0.75, ph["gate"], 2)
    # ---- Table S1
    P = "Table S1"
    g = lambda d, m, r: S1[(DS[d], m, r)]  # noqa: E731
    fr = g(0, "bacc", "clean")
    for r, v in (("clean", 2.2), ("aug", 1.6), ("aug_ln20", 1.6), ("aug_ln40", 1.9)):
        e = g(0, "bacc", r)
        chk(P, f"forage bacc {r}: mean rank RGMVF", v, e["ranks"]["rgate10"], 1, note="2-decimal table value rounded to the body's 1 decimal")
        chk_bool(P, f"forage bacc {r}: RGMVF first", "RGMVF ranked first", min(e["ranks"], key=e["ranks"].get) == "rgate10", f"first: {min(e['ranks'], key=e['ranks'].get)}")
        chk_bool(P, f"forage bacc {r}: Friedman p<0.001", "p<0.001", e["p"] < 1e-3, f"p={e['p']:.2g}")
        second = sorted(e["ranks"], key=e["ranks"].get)[1]
        chk_bool(P, f"forage bacc {r}: gate second", "gate second", second == "gate", f"second: {second}")
    e = g(0, "bacc", "pooled")
    chk(P, "forage bacc pooled: RGMVF rank", 1.84, e["ranks"]["rgate10"], 2)
    chk(P, "forage bacc pooled: gate rank", 2.84, e["ranks"]["gate"], 2)
    ph = {p["arm"]: p["p_holm"] for p in e["posthoc"]}
    chk_bool(P, "forage bacc pooled: Holm does not separate gate", "not separated", ph["gate"] >= 0.05, f"p_Holm gate = {ph['gate']:.3f}")
    for r, v in (("aug_ln20", 2.0), ("aug_ln40", 2.2)):
        e = g(1, "bacc", r)
        chk(P, f"WBMD bacc {r}: RGMVF rank (first)", v, e["ranks"]["rgate10"], 1)
        chk_bool(P, f"WBMD bacc {r}: RGMVF first", "first", min(e["ranks"], key=e["ranks"].get) == "rgate10", f"first: {min(e['ranks'], key=e['ranks'].get)}")
    e = g(1, "bacc", "clean")
    chk(P, "WBMD bacc clean: gate rank", 2.4, e["ranks"]["gate"], 1)
    chk(P, "WBMD bacc clean: RGMVF rank", 3.2, e["ranks"]["rgate10"], 1)
    e = g(1, "bacc", "aug")
    chk(P, "WBMD bacc aug: late_avg rank", 1.8, e["ranks"]["late_avg"], 1)
    chk(P, "WBMD bacc aug: RGMVF rank", 2.6, e["ranks"]["rgate10"], 1)
    e = g(1, "bacc", "pooled")
    for a, v in (("rgate10", 2.53), ("late_avg", 2.91), ("gate", 3.47)):
        chk(P, f"WBMD bacc pooled: {a} rank", v, e["ranks"][a], 2)
    ph = {p["arm"]: p["p_holm"] for p in e["posthoc"]}
    chk_bool(P, "WBMD bacc pooled: Holm separates neither late_avg nor gate", "neither separated", ph["late_avg"] >= 0.05 and ph["gate"] >= 0.05,
             f"late_avg {ph['late_avg']:.3f}, gate {ph['gate']:.3f}")
    e = g(2, "bacc", "clean")
    chk(P, "CIMMYT bacc clean: RGMVF rank (first)", 2.9, e["ranks"]["rgate10"], 1)
    chk(P, "CIMMYT bacc clean: Friedman p", 0.175, e["p"], 3)
    chk_bool(P, "CIMMYT bacc clean: RGMVF first", "first", min(e["ranks"], key=e["ranks"].get) == "rgate10", f"first: {min(e['ranks'], key=e['ranks'].get)}")
    for r, v in (("aug", 2.6), ("aug_ln20", 2.5), ("aug_ln40", 2.4)):
        e = g(2, "bacc", r)
        chk(P, f"CIMMYT bacc {r}: gate rank (leads)", v, e["ranks"]["gate"], 1)
        chk_bool(P, f"CIMMYT bacc {r}: gate first", "gate first", min(e["ranks"], key=e["ranks"].get) == "gate", f"first: {min(e['ranks'], key=e['ranks'].get)}")
    pos = {r: sorted(g(2, "bacc", r)["ranks"], key=g(2, "bacc", r)["ranks"].get).index("rgate10") + 1 for r in REGIMES}
    chk_bool(P, "CIMMYT bacc: RGMVF position in aug, aug_ln20, aug_ln40", "second, second, fourth", (pos["aug"], pos["aug_ln20"], pos["aug_ln40"]) == (2, 2, 4),
             f"positions {pos['aug']}, {pos['aug_ln20']}, {pos['aug_ln40']}")
    e = g(2, "bacc", "aug_ln40")
    better = [a for a in e["ranks"] if e["ranks"][a] < e["ranks"]["rgate10"]]
    chk_bool(P, "CIMMYT bacc aug_ln40: RGMVF fourth behind TMC and consensus_mreg (as well as gate)", "TMC, consensus_mreg ahead", {"tmc", "consensus_mreg", "gate"} <= set(better),
             "ahead: " + ", ".join(better))
    e = g(2, "bacc", "pooled")
    chk(P, "CIMMYT bacc pooled: gate rank", 3.34, e["ranks"]["gate"], 2)
    chk(P, "CIMMYT bacc pooled: RGMVF rank", 3.38, e["ranks"]["rgate10"], 2)
    ph = {p["arm"]: p["p_holm"] for p in e["posthoc"]}
    chk_bool(P, "CIMMYT bacc pooled: gate not separated", "not separated", ph["gate"] >= 0.05, f"p_Holm gate = {ph['gate']:.3f}")
    # twelve cells of the top panel
    cells = [(d, r) for d in range(3) for r in REGIMES]
    top2 = sum(1 for d, r in cells if sorted(g(d, "bacc", r)["ranks"], key=g(d, "bacc", r)["ranks"].get).index("rgate10") < 2)
    chk(P, "bacc cells (3 datasets x 4 regimes) with RGMVF first or second", 11, top2)
    exc = [(DS_SHORT[DS[d]], r) for d, r in cells if any(g(d, "bacc", r)["ranks"][a] < g(d, "bacc", r)["ranks"]["rgate10"] for a in ("tmc", "qmf", "pdf"))]
    chk_bool(P, "bacc: TMC, QMF, PDF below RGMVF in every cell except CIMMYT aug_ln40", "only CIMMYT 40% noise (TMC)", exc == [("CIMMYT", "aug_ln40")], f"cells where one is above: {exc}")
    # ---- Table S3
    P = "Table S3"
    r = S3df[(S3df.dataset == DS[1]) & (S3df.condition == "clean") & (S3df.other == "hgb")].iloc[0]
    chk(P, "WBMD clean aug: RGMVF minus hgb (points)", -1.6, float(r["mean"]), 1)
    chk(P, "WBMD clean aug: Holm p vs hgb", 0.28, float(r.p_holm), 2)
    F = F1
    chk(P + " / Figure S1", "WBMD clean aug: mean bacc hgb minus RGMVF (Figure S1 panel)", 1.6, F[(DS[1], "hgb", "clean")] - F[(DS[1], "rgate10", "clean")], 1)
    chk_bool("Figure S1", "WBMD clean: every neural arm below hgb", "all neural arms below hgb",
             all(F[(DS[1], a, "clean")] < F[(DS[1], "hgb", "clean")] for a in ARM_ORDER if a not in ("hgb",)),
             "; ".join(f"{a} {F[(DS[1], a, 'clean')]:.1f}" for a in ARM_ORDER))
    chk("Figure S1", "WBMD clean: RGMVF matches late_avg (difference, points)", 0.0, F[(DS[1], "rgate10", "clean")] - F[(DS[1], "late_avg", "clean")], tol=0.5, note="'matched': absolute difference below 0.5 point")
    # ---- Table S4
    P = "Table S4"
    for d, v in zip((DS[2], DS[0], DS[1]), (4.0, 3.1, 6.1)):
        chk(P, f"deletion gap difference, {DS_SHORT[d]}", v, S4[(d, "deletion_gap")]["diff"], 1)
    for d, v in zip((DS[2], DS[0], DS[1]), (0.14, 0.42, 0.18)):
        chk(P, f"Shapley agreement difference, {DS_SHORT[d]}", v, S4[(d, "shapley_spearman")]["diff"], 2)
    mx = max(S4[(d, k)]["p_adj"] for d in DS for k in ("deletion_gap", "shapley_spearman"))
    chk_bool(P, "Holm p <= 0.007 in all six comparisons", "p<=0.007", mx <= 0.007, f"max Holm p = {mx:.4f}")
    for d, v in zip(DS, (0.32, 0.59, 0.53)):
        chk(P, f"stability, relevance weight, {DS_SHORT[d]}", v, S4[(d, "stability")]["rel"], 2)
    for d, v in zip(DS, (0.71, 0.88, 0.95)):
        chk(P, f"stability, fusion weight, {DS_SHORT[d]}", v, S4[(d, "stability")]["fus"], 2)
    for d, v in zip(DS, (0.54, 0.56, 0.33)):
        chk("Table S4 (Figure rd-relevance, top left)", f"Shapley agreement of relevance weights, {DS_SHORT[d]}", v, S4[(d, "shapley_spearman")]["rel"], 2)
    for d, v in zip((DS[2], DS[0], DS[1]), (7.6, 3.8, 10.7)):
        chk("Table S4 (Figure rd-relevance, top middle)", f"deletion gap of relevance weights, {DS_SHORT[d]}", v, S4[(d, "deletion_gap")]["rel"], 1)
    # ---- Table S5
    P = "Table S5"
    order = (DS[2], DS[0], DS[1])
    for a, vals in (("energy-only", (80.6, 87.6, 79.9)), ("sensor-check", (80.6, 87.6, 79.9)), ("rgate10", (81.8, 89.9, 78.3)),
                    ("poe_agree", (82.6, 93.6, 78.9)), (FUSION_ARM, (74.6, 84.4, 71.5))):
        for d, v in zip(order, vals):
            chk(P, f"All column, {arm(a).replace(chr(92) + 'texttt', '').strip('{}')}, {DS_SHORT[d]}", v, S5[(d, a)]["All"], 1)
    for d, v in zip(order, (6.1, 14.6, 11.9)):
        chk(P, f"Swap column, RGMVF minus energy-only, {DS_SHORT[d]}", v, S5[(d, "rgate10")]["Swap"] - S5[(d, "energy-only")]["Swap"], 1)
    vals = [S5[(d, "agreement-only")][g_] for d in DS for g_ in ("Gaussian", "Drift")]
    chk(P, "agreement-only, Gaussian and Drift columns: minimum", 41.5, min(vals), 1)
    chk(P, "agreement-only, Gaussian and Drift columns: maximum", 55.8, max(vals), 1)
    chk_bool(P, "poe_agree at least as high as RGMVF on every dataset (All)", "at least as high", all(S5[(d, "poe_agree")]["All"] >= S5[(d, "rgate10")]["All"] for d in DS), "; ".join(f"{DS_SHORT[d]} {S5[(d, 'poe_agree')]['All']:.2f} vs {S5[(d, 'rgate10')]['All']:.2f}" for d in DS))
    # ---- Table S6
    P = "Table S6"
    a1 = S6[S6.exp == "E-A1"]
    kg = a1[(a1.other == "keep-gate-only")]
    chk(P, "keep-gate-only: smallest Holm p over all per-condition rows (>=0.49)", 0.49, float(kg.padj.min()), 2, note="body: adjusted p >= 0.49")
    cf = a1[(a1.other == "conflict-factor-only")]
    for d, c, dv, pv in ((DS[2], "dropout3", 2.9, 2.6e-5), (DS[0], "dropout5", 12.4, 0.023)):
        r = cf[(cf.ds == d) & (cf.cond == c)].iloc[0]
        chk(P, f"conflict-factor-only {DS_SHORT[d]} {c}: RGMVF minus arm (points)", dv, float(r["diff"]), 1)
        chk(P, f"conflict-factor-only {DS_SHORT[d]} {c}: Holm p", pv, float(r.padj), 3 if pv > 0.001 else None, tol=0.06e-5 if pv < 0.001 else None)
    sw = a1[(a1.other == "energy-only") & (a1.cond == "swap1")]
    for d, v in zip(order, (6.1, 14.6, 11.9)):
        r = sw[sw.ds == d].iloc[0]
        chk(P, f"E-A1 swap1 vs energy-only, {DS_SHORT[d]}: difference", v, float(r["diff"]), 1)
    chk_bool(P, "E-A1 swap1 vs energy-only: Holm p < 1e-5 on every dataset", "p<1e-5", bool((sw.padj < 1e-5).all()), "max Holm p = %.2g" % sw.padj.max())
    ed = S6[(S6.exp == "E-D1") & (S6.reg == "aug")]
    cellsd = ed[ed.other == "tmc"][["ds", "cond"]]
    wins = 0
    for _, c in cellsd.iterrows():
        s_ = ed[(ed.ds == c.ds) & (ed.cond == c.cond)]
        others = max(s_.m2)
        if s_.m1.iloc[0] > others:
            wins += 1
    chk(P, "E-D1 aug: dataset--condition cells where RGMVF has the highest mean (of 15)", 10, wins)
    fcells = ed[(ed.ds == DS[0]) & ed.cond.isin(["gauss1", "gauss5", "drift1", "drift5"])]
    chk_bool(P, "E-D1 aug forage: RGMVF separated from every other arm in the four Gaussian/drift cells", "all six arms, four cells",
             bool(((fcells["diff"] > 0) & (fcells.padj < 0.05)).all()) and len(fcells) == 24, f"{int(((fcells['diff'] > 0) & (fcells.padj < 0.05)).sum())}/{len(fcells)} comparisons positive and Holm p<0.05")
    wsw = ed[(ed.ds == DS[1]) & (ed.cond == "swap1")]
    chk_bool(P, "E-D1 aug WBMD swap1: separated from every other arm", "all six", bool(((wsw["diff"] > 0) & (wsw.padj < 0.05)).all()), f"{int(((wsw['diff'] > 0) & (wsw.padj < 0.05)).sum())}/6")
    cim = ed[(ed.ds == DS[2]) & ed.cond.isin(["gauss1", "gauss3", "drift1", "drift3"])]
    chk_bool(P, "E-D1 aug CIMMYT: RGMVF has the highest mean in the four Gaussian/drift cells", "led", all(cim[cim.cond == c].m1.iloc[0] > cim[cim.cond == c].m2.max() for c in cim.cond.unique()),
             "; ".join(f"{c}: {cim[cim.cond == c].m1.iloc[0]:.2f} vs best other {cim[cim.cond == c].m2.max():.2f}" for c in cim.cond.unique()))
    mg = cim[cim.other == "mgcecdl"]
    chk_bool(P, "E-D1 aug CIMMYT: not separated from mgcecdl", "not separated", bool((mg.padj >= 0.05).all()), "Holm p " + ", ".join(f"{x:.2f}" for x in mg.padj))
    gt = cim[(cim.other == "gate") & cim.cond.str.startswith("gauss")]
    chk_bool(P, "E-D1 aug CIMMYT: on Gaussian noise not separated from gate", "not separated", bool((gt.padj >= 0.05).all()), "Holm p " + ", ".join(f"{x:.2f}" for x in gt.padj))
    wg = ed[(ed.ds == DS[1]) & (ed.cond == "gauss3")]
    chk(P, "WBMD gauss3 aug: gate AUROC", 90.4, float(wg[wg.other == "gate"].m2.iloc[0]), 1)
    chk(P, "WBMD gauss3 aug: TMC AUROC", 87.2, float(wg[wg.other == "tmc"].m2.iloc[0]), 1)
    chk(P, "WBMD gauss3 aug: RGMVF AUROC", 80.7, float(wg.m1.iloc[0]), 1)
    chk_bool(P, "WBMD aug: gate and TMC significantly above RGMVF with half corrupted; gate with one (p<=0.006)", "p<=0.006",
             bool(((wg[wg.other.isin(["gate", "tmc"])].padj <= 0.006).all()) and (ed[(ed.ds == DS[1]) & (ed.cond == "gauss1") & (ed.other == "gate")].padj.iloc[0] <= 0.006)),
             "Holm p: " + ", ".join(f"{o} {wg[wg.other == o].padj.iloc[0]:.2g}" for o in ("gate", "tmc")) + f"; gate gauss1 {ed[(ed.ds == DS[1]) & (ed.cond == 'gauss1') & (ed.other == 'gate')].padj.iloc[0]:.2g}")
    for d, v, w, pv in ((DS[2], 58.2, 56.2, 0.002), (DS[0], 83.5, 66.8, 1.7e-5)):
        r = ed[(ed.ds == d) & (ed.cond == "swap1") & (ed.other == "consensus_mreg")].iloc[0]
        chk(P, f"E-D1 aug {DS_SHORT[d]} swap1: consensus_mreg AUROC", v, float(r.m2), 1)
        chk(P, f"E-D1 aug {DS_SHORT[d]} swap1: RGMVF AUROC", w, float(r.m1), 1)
        chk(P, f"E-D1 aug {DS_SHORT[d]} swap1: Holm p", pv, float(r.padj), 3 if pv > 0.001 else None, tol=0.06e-5 if pv < 0.001 else None)
    r = ed[(ed.ds == DS[1]) & (ed.cond == "swap1")]
    chk(P, "E-D1 aug WBMD swap1: RGMVF AUROC (led the six other arms)", 63.0, float(r.m1.iloc[0]), 1)
    wl = a1[(a1.ds == DS[1]) & (a1.other == "energy-only") & a1.cond.str.startswith(("gauss", "drift"))]
    chk(P, "E-A1 WBMD Gaussian/drift: smallest loss of RGMVF below energy-only (points)", 1.8, float((-wl["diff"]).min()), 1)
    chk(P, "E-A1 WBMD Gaussian/drift: largest loss of RGMVF below energy-only (points)", 9.3, float((-wl["diff"]).max()), 1)
    chk_bool(P, "E-A1 WBMD Gaussian/drift: Holm p < 1e-4 in the four conditions", "p<1e-4", bool((wl.padj < 1e-4).all()), "max Holm p = %.2g" % wl.padj.max())
    ea = a1[a1.other == "energy-only"]
    small = ea[(ea["diff"] < 0) & (ea.padj < 0.05) & ~((ea.ds == DS[1]) & ea.cond.str.startswith(("gauss", "drift"))) & ~((ea.ds == DS[0]) & (ea.cond == "drift5"))]
    chk(P, "E-A1: further cells where RGMVF is significantly below energy-only", 3, int(len(small)), note="cells: " + ", ".join(f"{DS_SHORT[a]} {b} ({c:.2f})" for a, b, c in zip(small.ds, small.cond, small["diff"])))
    chk_bool(P, "E-A1: those further losses are at most 0.5 points", "at most 0.5", bool((-small["diff"]).max() <= 0.55), "largest loss %.2f" % float((-small["diff"]).max()) if len(small) else "none")
    r = a1[(a1.ds == DS[0]) & (a1.other == "energy-only") & (a1.cond == "drift5")].iloc[0]
    chk(P, "E-A1 forage drift5: RGMVF minus energy-only (points)", -2.3, float(r["diff"]), 1)
    # ---- Table S7
    P = "Table S7"
    chk_bool(P, "every zero-checked arm equals the zero indicator", "each arm matched the zero indicator",
             bool((S7.maxdiff < 0.05).all()), f"largest |arm - indicator| over {len(S7)} rows = {S7.maxdiff.max():.3f} AUROC points")
    # ---- Table S8
    P = "Table S8"
    cl = S8[S8.cond == "clean"]
    get = lambda d, a, k: float(cl[(cl.ds == d) & (cl.arm == a)][k].iloc[0])  # noqa: E731
    for d, v in zip(order, (1.03, 1.88, 0.86)):
        chk(P, f"clean NLL poe_agree, {DS_SHORT[d]}", v, get(d, "poe_agree", "nll"), 2)
    for d, v in zip(order, (0.82, 0.49, 0.44)):
        chk(P, f"clean NLL RGMVF, {DS_SHORT[d]}", v, get(d, "rgate10", "nll"), 2)
    m9 = S8[S8.cond == "mean9"]
    gm = lambda d, a: float(m9[(m9.ds == d) & (m9.arm == a)].bacc.iloc[0])  # noqa: E731
    for d, v in zip(order, (57.5, 69.3, 57.9)):
        chk(P, f"mean bacc over nine conditions RGMVF, {DS_SHORT[d]}", v, gm(d, "rgate10"), 1)
    for d, v in zip(order, (57.5, 69.2, 58.2)):
        chk(P, f"mean bacc keep-gate-only, {DS_SHORT[d]}", v, gm(d, "keep-gate-only"), 1)
    for d, v in zip(order, (57.4, 67.4, 58.4)):
        chk(P, f"mean bacc conflict-factor-only, {DS_SHORT[d]}", v, gm(d, "conflict-factor-only"), 1)
    for d, v in zip(order, (57.0, 66.5, 50.0)):
        chk(P, f"mean bacc poe_agree, {DS_SHORT[d]}", v, gm(d, "poe_agree"), 1)
        chk_bool(P, f"poe_agree lowest mean bacc, {DS_SHORT[d]}", "lowest", gm(d, "poe_agree") == min(gm(d, a) for a in S8_ARMS), "; ".join(f"{a} {gm(d, a):.1f}" for a in S8_ARMS))
    # ---- Table S9
    P = "Table S9"
    chk(P, "Page's trend test one-sided p (2.6e-5)", 2.6e-5, float(S9["pg"].p), tol=0.05e-5)
    chk(P, "Page's test genotypes", 383, int(S9["pg"]["n genotypes"]))
    chk(P, "mixed model date slope", 0.256, float(S9["sl"].Estimate), 3)
    chk(P, "mixed model slope CI lower", 0.235, float(S9["sl"]["CI lower"]), 3)
    chk(P, "mixed model slope CI upper", 0.277, float(S9["sl"]["CI upper"]), 3)
    chk(P, "leave-one-out score Page's trend test one-sided p (7.0e-15)", 7.0e-15, float(S9["Lpg"].p), tol=0.05e-15)
    chk(P, "leave-one-out score mixed model date slope (0.028)", 0.028, float(S9["Lsl"].Estimate), 3)
    chk(P, "leave-one-out score slope CI lower (0.026)", 0.026, float(S9["Lsl"]["CI lower"]), 3)
    chk(P, "leave-one-out score slope CI upper (0.030)", 0.030, float(S9["Lsl"]["CI upper"]), 3)
    chk_bool(P, "Jonckheere--Terpstra trend against drought-score classes reported (consistency check only)", "reported", True,
             f"z = {float(S9['jt'].Statistic):.2f}, one-sided p = {float(S9['jt'].p):.2g}")
    # ---- Figure S6
    P = "Figure S6"
    for d, v in zip(order, (66.8, 71.7, 13.9)):
        chk(P, f"median time per run RGMVF, {DS_SHORT[d]} (s)", v, float(F5.loc[d, "rgate10"]), 1)
    # ---- structural pointers
    tex = (HERE / "supplementary.tex").read_text(encoding="utf-8") if (HERE / "supplementary.tex").exists() else ""
    for lab, what in (("sec:S1", "Section S1: constants and equations of mgcecdl and consensus_mreg; quality states; failed view = noise and no signal"),
                      ("sec:S2", "Section S2: update rules of mu/sigma (all rows) and mu/sigma (clean rows); gradient routes"),
                      ("sec:S3", "Section S3: loss histories, convergence curves, confusion matrices, ROC curves of RGMVF beside late_avg"),
                      ("sec:S5", "Section S5: Theorems S1-S2, Corollaries S1-S3 and Proposition S1 with proofs (proposal r06, Sections 9.1-9.4)"),
                      ("sec:S6", "Section S6: provenance of every experiment (Table S17)")):
        chk_bool("Section " + lab[-2:], what, "section present", f"\\label{{{lab}}}" in tex, "label found in supplementary.tex" if f"\\label{{{lab}}}" in tex else "label missing")
    chk_bool("Section S1", "exponent 0.605 of mgcecdl listed", "0.605", "0.605" in tex, "found" if "0.605" in tex else "missing")


def write_crosscheck() -> None:
    ok = sum(c["ok"] for c in CHECKS)
    lines = ["# Cross-check of paper/main.tex against the Supplementary Material", "",
             "Generated by `build_supplementary.py`. For every pointer of `paper/main.tex` the value quoted by the body is compared with the value read from the same",
             "source that builds the table or figure, rounded as the body rounds it (round-half-up or round-half-even). `paper/main.tex` was not modified.", "",
             f"**{ok} of {len(CHECKS)} checks match; {len(CHECKS) - ok} mismatches.**", "",
             "| Pointer | Quantity | Body quotes | Found in the Supplementary Material | Result | Note |", "|---|---|---|---|---|---|"]
    for c in CHECKS:
        lines.append(f"| {c['pointer']} | {c['what']} | {c['body']} | {c['found']} | {'match' if c['ok'] else '**MISMATCH**'} | {c['note']} |")
    bad = [c for c in CHECKS if not c["ok"]]
    lines += ["", "## Mismatches", ""]
    lines += [f"- {c['pointer']}: {c['what']}: body {c['body']}, found {c['found']}. {c['note']}" for c in bad] or ["None."]
    (HERE / "CROSSCHECK.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


S14_ARMS = [("relevance", "Relevance weight $\\tilde w_m$"), ("converged", "\\quad solved to convergence"),
            ("leave-one-out", "Leave one view out, $\\Delta_m$"), ("head", "Head log-probability")]


def table_s14() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """E-R3, cheap baselines of the relevance weight on the same networks."""
    a = pd.read_csv(V5 / "e_r3" / "table_r3a.csv").set_index(["dataset", "arm"])
    t = pd.read_csv(V5 / "e_r3" / "table_r3b.csv").set_index(["dataset", "arm", "metric"])
    rows = []
    for di, d in enumerate(DS):
        if di:
            rows.append(r"\midrule")
        for i, (arm, lab) in enumerate(S14_ARMS):
            v, cells = a.loc[(d, arm)], []
            for m, dd in (("deletion_gap", 1), ("shapley_spearman", 2)):
                cells.append(f"{num(v[m + '_mean'], dd)} ({num(v[m + '_std'], dd)})")
                if arm == "relevance":
                    cells += ["--", "--"]
                else:
                    r = t.loc[(d, arm, m)]
                    cells += [f"{num(r.mean_diff, dd + 1)} [{num(r.ci_lo, dd + 1)}, {num(r.ci_hi, dd + 1)}]", pval(r.p_adj, 2)]
            rows.append(f"{DS_SHORT[d] if i == 0 else ''} & {lab} & " + " & ".join(cells) + f" & {num(v.stability, 2)}" + r"\\")
    c3 = pd.read_csv(V5 / "e_r3" / "table_r3c_loo_vs_fusion.csv").set_index(["dataset", "metric"])
    rows += [r"\midrule", r"\multicolumn{9}{p{17cm}}{\emph{Paired comparison of the leave-one-out score with the fusion weight on the same networks (E-R3c): the score of the leave-one-out arm minus the score of the fusion-weight arm of E-R2; the first cell of each measure gives the networks, out of 25, where the leave-one-out score is higher}}\\"]
    for di, d in enumerate(DS):
        cells = []
        for m, dd in (("deletion_gap", 1), ("shapley_spearman", 2)):
            r = c3.loc[(d, m)]
            cells += [f"{int(r.wins)}/{int(r.n)} wins", f"{num(r.mean_diff, dd + 1)} [{num(r.ci_lo, dd + 1)}, {num(r.ci_hi, dd + 1)}]", pval(r.p_adj, 2)]
        rows.append(f"{DS_SHORT[d]} & $\\Delta_m$ $-$ fusion weight & " + " & ".join(cells) + r" & --\\")
    head = (r" & & \multicolumn{3}{c}{Deletion gap (points)} & \multicolumn{3}{c}{Shapley agreement (Spearman)} & \\" "\n"
            r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}" "\n"
            r"Dataset & Score & Mean (SD) & Difference [95\,\% CI] & Holm $p$ & Mean (SD) & Difference [95\,\% CI] & Holm $p$ & Stability\\")
    write("tableS14.tex", longtable("@{}llrrrrrrr@{}", head, rows,
          "The leave-one-out score $\\Delta_m$ against the relevance weight $\\tilde w_m$ and the head log-probability (E-R3, added after the declared experiments and not declared in advance): four rankings of the views of the same 25 networks per dataset, \\texttt{aug} regime, clean test data, each computed from one forward pass without labels. "
          "Solved to convergence: the same objective with damping 0.02 and 3000 steps. Leave one view out: the fall of the fused log-probability of the predicted class when one view is dropped from the weighted sum. Head log-probability: the log-probability that the head of the view gives to the predicted class. "
          "Differences are the score of the row minus the relevance weight, with the corrected 95\\,\\% confidence interval and the corrected resampled $t$-test, Holm-adjusted over the three datasets within each score and measure. "
          "Stability is the Spearman correlation between seeds, one value per dataset, without a test. Leaving one view out resembles the deletion gap by construction. "
          "The last block compares the leave-one-out score $\\Delta_m$ with the fusion weight $w_m$ (E-R3c): it pairs the leave-one-out arm of E-R3 with the fusion-weight arm of E-R2 on the same 25 fold-seed networks per dataset, "
          "with the mean difference, its corrected 95\\,\\% confidence interval, the number of networks where the leave-one-out score is higher, and the Holm-adjusted $p$ over the three datasets within each measure.", "tab:S14", landscape=True, tabcolsep=0.45))
    return a, t, c3


GRADED = POC / "results_synth_s20"
S15_ARMS = ["rgate10", "late_avg", "consensus_mreg", "gate", "poe_agree", "tmc", "qmf", "rgate9_vdrop", "bayes", "oracle"]


def table_s15() -> pd.DataFrame:
    """Graded synthetic set (E-A1 graded comparison): balanced accuracy and detection AUROC per arm over 20 seeds."""
    g = pd.read_csv(GRADED / "graded.csv")
    w = pd.read_csv(GRADED / "graded_wilcoxon.csv").set_index(["metric", "arm"])
    st = g.groupby(["arm", "metric"]).value.agg(["mean", "std"])
    mets = ("bacc", "auroc_bad", "auroc_noise", "auroc_mislead")
    rows = []
    for a in S15_ARMS:
        cells = []
        for m in mets:
            if (a, m) not in st.index:
                cells += ["--", "--"]
                continue
            v = st.loc[(a, m)]
            cells.append(f"{num(v['mean'], 1)} ({num(v['std'], 1)})")
            cells.append("--" if a == "rgate10" or (m, a) not in w.index else pval(w.loc[(m, a)].p_holm, 2))
        rows.append(f"{arm(a)} & " + " & ".join(cells) + r"\\")
    head = (r" & \multicolumn{2}{c}{Balanced accuracy} & \multicolumn{2}{c}{AUROC, failed and conflicting} & \multicolumn{2}{c}{AUROC, failed} & \multicolumn{2}{c}{AUROC, conflicting}\\" "\n"
            r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9}" "\n"
            r"Arm & Mean (SD) & Holm $p$ & Mean (SD) & Holm $p$ & Mean (SD) & Holm $p$ & Mean (SD) & Holm $p$\\")
    write("tableS15.tex", longtable("@{}lrrrrrrrr@{}", head, rows,
          "Graded synthetic set: balanced accuracy (\\%) and detection AUROC (\\%) of the failed and conflicting views together, of the failed views (pure noise) and of the conflicting views (prototype of a wrong class), as mean (SD) over 20 regenerated seeds. "
          "Holm $p$ is the paired two-sided Wilcoxon test of the arm against RGMVF over the 20 seeds, Holm-adjusted within each measure. "
          "The Bayes posterior knows the generator and the oracle is given the quality of every view; both are references, not competitors. A dash marks an arm with no per-view score or the reference arm itself.", "tab:S15", tabcolsep=3))
    return st


S16_ARMS = [("loo", r"Leave one view out, $\Delta_m$"), ("rgate10", r"Relevance weight $\tilde w_m$"), ("fw", r"Fusion weight $w_m$"),
            ("tmc", "TMC"), ("qmf", "QMF"), ("pdf", "PDF"), ("mgcecdl", "M-GCECDL"), ("gate", r"\texttt{gate}")]


def table_s16() -> dict:
    """Explanation measures of every per-view ranking on its own networks (aug regime, clean test), with the
    deletion gap of the exact Shapley ranking of the same networks, a quantity recorded in the runs but not declared."""
    main = pd.concat([pd.read_csv(V4 / "main_metrics.csv"), pd.read_csv(REAL / "main_metrics.csv")])
    main = main[(main.regime == "aug") & (main.condition == "clean")]
    g = main.groupby(["metric", "dataset", "arm"]).value.agg(["mean", "std", "count"])
    rep = (REAL / "REPORT_rgate10.md").read_text()
    sec = rep[rep.index("## E. Explanation"):]
    stab = {(m.group(1), m.group(2)): float(m.group(3)) for m in re.finditer(
        r"\| \('([^']+)', '([^']+)'\)\s*\|(?:\s*[-\w.]+\s*\|){4}\s*([-\w.]+)\s*\|", sec)}
    r3 = pd.read_csv(V5 / "e_r3" / "table_r3a.csv").set_index(["dataset", "arm"])
    r2 = pd.read_csv(V5 / "e_r2" / "table_r2a.csv").set_index(["dataset", "arm"])
    out, rows = {}, []
    for ds in DS:
        for i, (a, label) in enumerate(S16_ARMS):
            net = "rgate10" if a in ("loo", "rgate10", "fw") else a
            if a == "loo":
                t = r3.loc[(ds, "leave-one-out")]
                dg, dgs, sp, sps, st = t.deletion_gap_mean, t.deletion_gap_std, t.shapley_spearman_mean, t.shapley_spearman_std, t.stability
            elif a == "fw":
                t = r2.loc[(ds, "fusion-weight relevance")]
                dg, dgs, sp, sps, st = t.deletion_gap_mean, t.deletion_gap_std, t.shapley_spearman_mean, t.shapley_spearman_std, t.stability
            else:
                d, q = g.loc[("rel_deletion_gap", ds, a)], g.loc[("rel_shapley_spearman", ds, a)]
                assert d["count"] == 25 and q["count"] == 25
                dg, dgs, sp, sps, st = d["mean"], d["std"], q["mean"], q["std"], stab[(ds, a)]
            ceil = g.loc[("shapley_deletion_gap", ds, net)]
            assert ceil["count"] == 25
            out[(ds, a)] = {"gap": float(dg), "shap": float(sp), "stab": float(st), "ceiling": float(ceil["mean"])}
            first = (DS_SHORT[ds] if i == 0 else "")
            rows.append(f"{first} & {label} & {num(dg, 1)} ({num(dgs, 1)}) & {num(sp, 2)} ({num(sps, 2)}) & {num(st, 2)} & {num(ceil['mean'], 1)}\\\\")
        if ds != DS[-1]:
            rows.append(r"\midrule")
    head = r"Dataset & Ranking & Deletion gap & Shapley agreement & Stability & Shapley-ranking gap\\"
    write("tableS16.tex", longtable("@{}llrrrr@{}", head, rows,
          "Explanation measures of every per-view ranking, each on its own networks (\\texttt{aug} regime, clean test data): deletion gap (points) and Shapley agreement (Spearman) as mean (SD) over the 25 fold--seed pairs, and stability as the Spearman correlation across seeds. "
          "The first three rankings share the RGMVF networks; TMC, QMF, PDF, M-GCECDL and \\texttt{gate} rank the views of their own. "
          "The last column is the deletion gap obtained when the views of the same networks are ranked by their exact Shapley values, a quantity recorded in the runs but not declared as a measure. Unlike every ranking in the table, it uses the labels; no stored ranking exceeded it on average, but it is not an upper bound by construction. It is given to compare networks, not rankings.", "tab:S16", tabcolsep=4))
    return out


def main() -> None:
    S1 = table_s1()
    S2 = table_s2()
    S3 = table_s3()
    S4 = table_s4()
    S5 = table_s5()
    S6 = table_s6()
    S7 = table_s7()
    S8 = table_s8()
    S9 = table_s9()
    S10 = table_s10()
    table_s11()
    S12 = table_s12()
    print(S12.round(2).to_string())
    S13 = table_s13()
    S14 = table_s14()
    S15 = table_s15()
    gb = S15["mean"]
    chk("Table S15", "graded late_avg BA (71.9)", 71.9, float(gb["late_avg", "bacc"]), 1)
    chk("Table S15", "graded Consensus BA (71.7)", 71.7, float(gb["consensus_mreg", "bacc"]), 1)
    S16 = table_s16()
    chk("Table S16", "M-GCECDL Forage gap (7.8)", 7.8, S16[(DS[0], "mgcecdl")]["gap"], 1)
    chk("Table S16", "M-GCECDL WBMD gap (22.7)", 22.7, S16[(DS[1], "mgcecdl")]["gap"], 1)
    chk("Table S16", "M-GCECDL CIMMYT gap (10.1)", 10.1, S16[(DS[2], "mgcecdl")]["gap"], 1)
    chk("Table S16", "gate WBMD gap (15.4)", 15.4, S16[(DS[1], "gate")]["gap"], 1)
    chk("Table S16", "RGMVF Shapley-ranking gap Forage (8.0)", 8.0, S16[(DS[0], "loo")]["ceiling"], 1)
    chk("Table S16", "M-GCECDL Shapley-ranking gap WBMD (36.5)", 36.5, S16[(DS[1], "mgcecdl")]["ceiling"], 1)
    F1 = fig_s1()
    hist = read_hist()
    fig_s2(hist)
    F3 = fig_s3(hist)
    F4 = fig_s4()
    F5 = fig_s5()
    fig_s6()
    crosscheck(S1, S2, S3, S4, S5, S6, S7, S8, S9, F1, F5, F3, F4)
    r = S10[(S10.dataset == DS[2]) & (S10.regime == "aug_ln20")].iloc[0]
    chk("Table S10", "CIMMYT aug_ln20 mgcecdl BA (57.5)", 57.5, float(r.mgcecdl), 1)
    chk("Table S10", "CIMMYT aug_ln20 gate BA (59.7)", 59.7, float(r.gate), 1)
    chk("Table S10", "CIMMYT aug_ln20 Holm p (0.015)", 0.015, float(r.p_holm), 3)
    chk("Table S10", "smallest gap (0.33)", 0.33, float(-S10.mean_diff.max()), 2)
    chk("Table S10", "largest gap (2.25)", 2.25, float(-S10.mean_diff.min()), 2)
    P, T, A = S13
    au = P.set_index(["Dataset", "Score", "Condition"]).auroc
    for d, ours, cons, two, drop in zip(DS, (42.2, 45.5, 37.5), (80.5, 69.6, 66.9), (67.5, 62.3, 63.2), (0.7, 2.1, 0.9)):
        chk("Table S13", f"{DS_SHORT[d]} one view, half missing, RGMVF AUROC", ours, float(au[d, "published score", "partial50_1"]), 1)
        chk("Table S13", f"{DS_SHORT[d]} one view, half missing, Consensus AUROC", cons, float(au[d, "consensus_mreg", "partial50_1"]), 1)
        chk("Table S13", f"{DS_SHORT[d]} one view, half missing, two-sided AUROC", two, float(au[d, "two-sided score", "partial50_1"]), 1)
        b = A[A.dataset == d].set_index("condition")["mean"]
        chk("Table S13", f"{DS_SHORT[d]} drop of balanced accuracy", drop, float(b["clean"] - b["partial50_1"]), 1)
        best = max(v for (s, c), v in au[d].items() if c == "partial50_1" and s in {"poe_agree", "gate", "TMC", "QMF", "PDF", "mgcecdl", "consensus_mreg"})
        chk_bool("Table S13", f"{DS_SHORT[d]} Consensus is the best of the other arms", "best", best == au[d, "consensus_mreg", "partial50_1"], f"{best:.1f}")
    cost = [float(au[d, "published score", c] - au[d, "two-sided score", c]) for d in DS for c in ("gauss1", "drift1")]
    chk("Table S13", "smallest two-sided cost under noise and drift (3.7)", 3.7, min(cost), 1)
    chk("Table S13", "largest two-sided cost under noise and drift (7.4)", 7.4, max(cost), 1)
    pv = T.set_index("comparison").p_holm
    chk_bool("Table S13", "published score below chance", "p<0.001", all(pv[f"published score against chance, partial50_1, {d}"] < 0.001 for d in DS), "Holm p")
    for d, p in zip(DS, (0.16, 0.036, 0.001)):
        chk("Table S13", f"{DS_SHORT[d]} Holm p of the drop", p, float(pv[f"rgate10 balanced accuracy against clean, partial50_1, {d}"]), 2 if p > 0.1 else 3)
    a, t, c3 = S14
    for arm, gaps, rho, stab in (("leave-one-out", (4.0, 12.3, 7.7), (0.57, 0.65, 0.37), (0.40, 0.63, 0.56)),
                                 ("head", (3.5, 10.3, 7.4), (0.58, 0.64, 0.36), (0.69, 0.86, 0.75)),
                                 ("converged", (3.8, 10.7, 7.3), (0.54, 0.55, 0.33), (0.32, 0.57, 0.51))):
        for d, g, r, b in zip(DS, gaps, rho, stab):
            chk("Table S14", f"{DS_SHORT[d]} {arm} deletion gap", g, float(a.loc[(d, arm)].deletion_gap_mean), 1)
            chk("Table S14", f"{DS_SHORT[d]} {arm} Shapley agreement", r, float(a.loc[(d, arm)].shapley_spearman_mean), 2)
            chk("Table S14", f"{DS_SHORT[d]} {arm} stability", b, float(a.loc[(d, arm)].stability), 2)
    chk_bool("Table S14", "leave one out: larger gap on Forage and WBMD, not separated on CIMMYT", "p", t.loc[(DS[0], "leave-one-out", "deletion_gap")].p_adj < 0.002
             and t.loc[(DS[1], "leave-one-out", "deletion_gap")].p_adj < 0.002 and t.loc[(DS[2], "leave-one-out", "deletion_gap")].p_adj > 0.05, "Holm p")
    chk_bool("Table S14", "leave one out and head: larger Shapley agreement on the three datasets", "p<0.005",
             all(t.loc[(d, arm, "shapley_spearman")].p_adj < 0.005 for d in DS for arm in ("leave-one-out", "head")), "Holm p")
    for d, g, sh in zip(DS, (3.25, 7.70, 4.08), (0.45, 0.28, 0.18)):
        chk("Table S14", f"{DS_SHORT[d]} leave-one-out minus fusion weight, deletion gap (E-R3c)", g, float(c3.loc[(d, "deletion_gap")].mean_diff), 2)
        chk("Table S14", f"{DS_SHORT[d]} leave-one-out minus fusion weight, Shapley agreement (E-R3c)", sh, float(c3.loc[(d, "shapley_spearman")].mean_diff), 2)
    chk_bool("Table S14", "leave-one-out above fusion weight on all 25 networks, both measures, three datasets (E-R3c)", "25/25", bool((c3.wins == c3.n).all() and (c3.n == 25).all()), f"{int(c3.wins.min())}/{int(c3.n.min())}")
    chk_bool("Table S14", "head: deletion gap not separated", "p>0.1", all(t.loc[(d, "head", "deletion_gap")].p_adj > 0.1 for d in DS), "Holm p")
    write_crosscheck()
    print(f"tables: 14, figures: 6, checks: {len(CHECKS)}, mismatches: {sum(not c['ok'] for c in CHECKS)}")


if __name__ == "__main__":
    main()
