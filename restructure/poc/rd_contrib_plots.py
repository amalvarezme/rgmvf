"""Figures of the contribution blocks (results-and-discussion.rd-contribution-blocks) and the secondary blocks.

  cd restructure/poc && .venv/bin/python -W ignore rd_contrib_plots.py

Writes results_contrib_figs/{rd-detection,rd-graded,rd-relevance,rd-regimes,rd-shift,rd-cost}.{pdf,png},
<id>.provenance.json and summary.json. Every number is recomputed from results_real_v4 (proposed method, rgate10),
results_real (other arms, significance_rgate10.csv, REPORT_rgate10.md) and results_synth_s20, then checked against the
approved tables of sections-restructure/07-results.md (Table C, S, E, F, section 6, section 8); a difference is
recorded under "mismatches" in summary.json, never corrected.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from scipy import stats  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rd_general_plots as G  # noqa: E402
from rd_general_plots import BLACK, BLUE, BODY_PT, GREY, NAME, RED, STYLE, TEXT_WIDTH_PT, StarHandler, check, header, kit  # noqa: E402

OUT = HERE / "results_contrib_figs"
V4, REAL, SYN = HERE / "results_real_v4", HERE / "results_real", HERE / "results_synth_s20"
MISMATCH = G.MISMATCH
DS = ["cimmyt-wheat-genomics-phenomics", "forage-grasses-drought", "wheat-breeding-multimodal"]
DSN = {"cimmyt-wheat-genomics-phenomics": "CIMMYT yield trial", "forage-grasses-drought": "Forage grasses",
       "wheat-breeding-multimodal": "Wheat breeding multimodal"}
DSK = {"cimmyt-wheat-genomics-phenomics": "CIMMYT", "forage-grasses-drought": "forage", "wheat-breeding-multimodal": "WBMD"}
HALF = {"cimmyt-wheat-genomics-phenomics": 3, "forage-grasses-drought": 5, "wheat-breeding-multimodal": 3}  # ceil(M/2)
PUB = ["tmc", "qmf", "pdf"]
MAIN10 = ["rgate10", "tmc", "qmf", "pdf", "gate", "late_avg", "concat", "consensus_mreg", "mgcecdl", "hgb"]
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(p):
    m, e = f"{p:.1e}".split("e")
    return f"{float(m):.1f} × 10{str(int(e)).translate(SUP)}"


RNOTES: list[str] = []


def chk(label, got, want, tol):
    """Strict check; a gap smaller than 1.12 x tol is double rounding of the approved text and goes to rounding_notes."""
    if abs(got - want) > tol:
        (RNOTES if abs(got - want) <= tol * 1.12 else MISMATCH).append(f"{label}: recomputed {got:.4g} vs 07-results {want}")


def under(fig, ax, handles, labels, ncol, handler_map=None, gap=0.012, cs=0.8, handlelength=None):
    fig.canvas.draw()
    bb = ax.get_tightbbox(fig.canvas.get_renderer())
    y = fig.transFigure.inverted().transform((0, bb.y0))[1] - gap
    return fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, y), ncol=ncol, frameon=False,
                      columnspacing=cs, handletextpad=0.3, borderaxespad=0.0, borderpad=0.0, handler_map=handler_map,
                      **({"handlelength": handlelength} if handlelength else {}))


def mh(arm, ms=1.0, **kw):
    mk, col, s = STYLE[arm]
    return Line2D([], [], marker=mk, color=col, ms=s * ms + 1, ls="none", **kw)


def provenance(fid, sources, approved):
    prov = {"run": "confirmation run, protocol experiments/mgcecdl-rgate-v02.md (amendment A1)",
            "producer": "restructure/poc/rd_contrib_plots.py", "summary": "restructure/poc/results_contrib_figs/summary.json",
            "data": sources, "approved": approved}
    (OUT / f"{fid}.provenance.json").write_text(json.dumps(prov, indent=2))


def load_main():
    d = pd.concat([pd.read_csv(V4 / "main_metrics.csv"), pd.read_csv(REAL / "main_metrics.csv")])
    return d[d.regime == "aug"]


# ---------------------------------------------------------------- rd-detection
DET = ["rgate10", "tmc", "qmf", "pdf", "gate", "consensus_mreg", "mgcecdl"]
TABLE_C = {  # dataset: condition: (rgate10, best published)  -- 07-results section 4, Table C
    "cimmyt-wheat-genomics-phenomics": {"dropout1": (95.0, 62.9), "swap1": (56.2, 51.0), "drift1": (89.3, 61.5), "gauss1": (87.6, 82.6), "natural": (100, 95.4)},
    "forage-grasses-drought": {"dropout1": (99.5, 54.2), "swap1": (66.8, 59.9), "drift1": (97.4, 71.1), "gauss1": (95.1, 82.1), "natural": (100, 97.6)},
    "wheat-breeding-multimodal": {"dropout1": (94.3, 62.8), "swap1": (63.0, 54.2), "drift1": (84.4, 62.1), "gauss1": (84.1, 87.1), "natural": (100, 96.2)}}


def detection_figure(main):
    det = main[(main.metric == "detect_auroc") & main.arm.isin(DET)]
    g = det.groupby(["dataset", "condition", "arm"]).value.agg(["mean", "std", "count"]).reset_index()
    assert (g["count"] == 25).all()
    sg = pd.read_csv(REAL / "significance_rgate10.csv")
    sg = sg[(sg.metric == "detect_auroc") & (sg.regime == "aug")]
    cols = []  # (label, x position, condition-fn)
    k1 = [("dropout1", "dropout"), ("swap1", "swap"), ("drift1", "drift"), ("gauss1", "Gaussian\n(seen)"), ("natural", "natural")]
    half = [("dropout", "dropout"), ("drift", "drift"), ("gauss", "Gaussian\n(seen)")]
    for i, (c, lab) in enumerate(k1):
        cols.append((lab, float(i), lambda ds, c=c: c, "k1"))
    for i, (c, lab) in enumerate(half):
        cols.append((lab, 5.9 + i, lambda ds, c=c: f"{c}{HALF[ds]}", "half"))
    summary = {}
    for ds in DS:
        for lab, xpos, cf, row in cols:
            c = cf(ds)
            x = g[(g.dataset == ds) & (g.condition == c)].set_index("arm")
            ss = sg[(sg.dataset == ds) & (sg.condition == c)].set_index("other")
            bp = x.loc[PUB, "mean"].max()
            maxp = float(ss.loc[PUB, "p_holm"].max())
            above = bool((ss.loc[PUB, "mean"] > 0).all())
            summary[f"{ds}|{c}"] = {
                "row": row, "proposed": round(float(x.loc["rgate10", "mean"]), 2), "proposed_sd": round(float(x.loc["rgate10", "std"]), 2),
                "best_published": round(float(bp), 2), "best_published_arms": [a for a in PUB if abs(x.loc[a, "mean"] - bp) < 0.05],
                "difference": round(float(x.loc["rgate10", "mean"] - bp), 2), "max_p_holm_vs_published": maxp,
                "above_every_published": above, "asterisk_drawn": bool(above and maxp < 0.05),
                "meets_H2_criterion_80_and_significant": bool(x.loc["rgate10", "mean"] >= 80 and above and maxp < 0.05),
                "arms": {a: [round(float(x.loc[a, "mean"]), 2), round(float(x.loc[a, "std"]), 2)] for a in DET}}
            if row == "k1":
                want = TABLE_C[ds][c]
                chk(f"TableC {ds}/{c} rgate10", x.loc["rgate10", "mean"], want[0], 0.051)
                chk(f"TableC {ds}/{c} best published", bp, want[1], 0.051)
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=1.0)
    fig, axes = plt.subplots(3, 1, sharex=True, gridspec_kw={"hspace": 0.3})
    slot = 0.8 / len(DET)
    for ax, ds in zip(axes, DS):
        for lab, xpos, cf, row in cols:
            c = cf(ds)
            x = g[(g.dataset == ds) & (g.condition == c)].set_index("arm")
            hi = -1
            for ai, a in enumerate(DET):
                m, sd = float(x.loc[a, "mean"]), float(x.loc[a, "std"])
                xp = xpos + (ai - (len(DET) - 1) / 2) * slot
                mk, col, ms = STYLE[a]
                prop = a == "rgate10"
                ax.plot([xp, xp], [m - sd, min(m + sd, 100.0)], color=col, lw=0.9 if prop else 0.5, alpha=1 if prop else 0.55, zorder=2)
                ax.plot(xp, m, marker=mk, ms=ms, color=col, mec="white" if prop else col, mew=0.3, ls="none", zorder=4 if prop else 3)
                hi = max(hi, m + sd)
            if summary[f"{ds}|{c}"]["asterisk_drawn"]:
                ax.annotate("*", xy=(xpos, min(hi, 100.0)), xytext=(0, 1), textcoords="offset points", ha="center", va="bottom",
                            fontsize=plt.rcParams["axes.labelsize"] + 1, fontweight="bold")
        ax.axvline(5.4, color="0.6", lw=0.8)
        for xv in [i + 0.5 for i in range(4)] + [6.4, 7.4]:
            ax.axvline(xv, color="0.88", lw=0.6, zorder=0)
        ax.set_ylim(0, 112)
        ax.set_yticks(range(0, 101, 20))
        ax.set_xlim(-0.5, 8.4)
        ax.set_ylabel("detection AUROC (%)")
        header(ax, DSN[ds])
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[-1].set_xticks([c[1] for c in cols], [c[0] for c in cols])
    axes[-1].tick_params(axis="x", length=0)
    axes[-1].annotate("one corrupted view (k = 1)", xy=(2.0, 0), xycoords=("data", "axes fraction"), xytext=(0, -27),
                      textcoords="offset points", ha="center", va="top", fontsize=plt.rcParams["axes.labelsize"])
    axes[-1].annotate("half of the views", xy=(6.9, 0), xycoords=("data", "axes fraction"), xytext=(0, -27),
                      textcoords="offset points", ha="center", va="top", fontsize=plt.rcParams["axes.labelsize"])
    star = object()
    handles = [mh(a) for a in DET] + [star]
    labels = [NAME[a] for a in DET] + ["Holm p < 0.05, above TMC, QMF and PDF"]
    under(fig, axes[-1], handles, labels, 3, handler_map={star: StarHandler()})
    G.save_fit(fig, OUT / "rd-detection.pdf")
    plt.close(fig)
    return summary


# ---------------------------------------------------------------- rd-graded
GR_ARMS = ["oracle", "bayes", "poe_agree", "rgate10", "rgate9_vdrop", "late_avg", "consensus_mreg", "gate", "tmc", "qmf"]
GR_LAB = {"oracle": "oracle (quality observed)", "bayes": "Bayes posterior", "poe_agree": "poe_agree", "rgate10": "proposed method",
          "rgate9_vdrop": "proposed, failure channel removed", "late_avg": "late_avg", "consensus_mreg": "consensus_mreg",
          "gate": "gate", "tmc": "TMC", "qmf": "QMF"}
NEUTRAL = "#4d4d4d"
GR_STYLE = {"oracle": ("s", NEUTRAL, True), "bayes": ("o", NEUTRAL, True), "poe_agree": ("h", GREY, False),
            "rgate10": ("D", RED, False), "rgate9_vdrop": ("D", RED, True), "late_avg": ("<", GREY, False),
            "consensus_mreg": ("p", GREY, False), "gate": ("v", GREY, False), "tmc": ("o", BLUE, False), "qmf": ("s", BLUE, False)}
TABLE_S = {  # 07-results section 2, Table S: arm: {metric: (mean, sd, mark)}
    "oracle": {"bacc": (85.6, 3.3, "+")},
    "bayes": {"bacc": (74.4, 2.8, "+"), "auroc_bad": (83.6, 1.5, "+"), "auroc_noise": (94.2, 0.6, "-"), "auroc_mislead": (73.2, 2.8, "+")},
    "poe_agree": {"bacc": (71.6, 3.0, "="), "auroc_bad": (80.5, 1.2, "+"), "auroc_noise": (94.3, 0.6, "-"), "auroc_mislead": (65.0, 2.1, "+")},
    "rgate10": {"bacc": (70.8, 3.0, ""), "auroc_bad": (78.2, 0.9, ""), "auroc_noise": (94.6, 0.6, ""), "auroc_mislead": (58.8, 1.5, "")},
    "rgate9_vdrop": {"bacc": (70.8, 3.0, "="), "auroc_bad": (62.0, 1.8, "-"), "auroc_noise": (75.2, 1.5, "-"), "auroc_mislead": (52.3, 3.5, "-")},
    "late_avg": {"bacc": (71.9, 3.0, "+")},
    "consensus_mreg": {"bacc": (71.7, 3.0, "+"), "auroc_bad": (63.5, 2.3, "-"), "auroc_noise": (75.2, 1.8, "-"), "auroc_mislead": (61.2, 3.5, "+")},
    "gate": {"bacc": (71.5, 3.0, "="), "auroc_bad": (68.0, 2.3, "-"), "auroc_noise": (82.3, 4.1, "-"), "auroc_mislead": (50.1, 1.0, "-")},
    "tmc": {"bacc": (71.1, 3.0, "="), "auroc_bad": (64.3, 0.8, "-"), "auroc_noise": (82.8, 1.2, "-"), "auroc_mislead": (50.3, 0.7, "-")},
    "qmf": {"bacc": (69.8, 2.9, "-"), "auroc_bad": (51.1, 3.5, "-"), "auroc_noise": (57.0, 6.4, "-"), "auroc_mislead": (50.3, 1.0, "-")}}


def graded_figure():
    gr = pd.read_csv(SYN / "graded.csv")
    wl = pd.read_csv(SYN / "graded_wilcoxon.csv")
    stat = gr.groupby(["arm", "metric"]).value.agg(["mean", "std", "count"])
    metrics = [("bacc", "balanced accuracy (%)"), ("auroc_bad", "detection AUROC (%),\nfailed and conflicting views"),
               ("auroc_noise", "detection AUROC (%),\nfailed (noise) views"), ("auroc_mislead", "detection AUROC (%),\nconflicting views")]
    summary = {}
    for m, _ in metrics:
        for a in GR_ARMS:
            if (a, m) not in stat.index:
                continue
            r = stat.loc[(a, m)]
            assert r["count"] == 20
            mark = ""
            if a != "rgate10":
                row = wl[(wl.metric == m) & (wl.arm == a)].iloc[0]
                mark = ("+" if row.mean_diff < 0 else "-") if row.p_holm < 0.05 else "="
            summary.setdefault(a, {})[m] = {"mean": round(float(r["mean"]), 2), "sd": round(float(r["std"]), 2), "mark_vs_proposed": mark,
                                            "p_holm": None if a == "rgate10" else float(row.p_holm)}
            if a in TABLE_S and m in TABLE_S[a]:
                mu, sd, mk = TABLE_S[a][m]
                chk(f"TableS {a}/{m} mean", r["mean"], mu, 0.051)
                chk(f"TableS {a}/{m} sd", r["std"], sd, 0.051)
                if mk != mark:
                    MISMATCH.append(f"TableS {a}/{m} mark: recomputed '{mark}' vs 07-results '{mk}'")
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.78)
    fig, axes = plt.subplots(2, 2, gridspec_kw={"hspace": 0.5, "wspace": 0.3, "left": 0.34, "right": 0.97})
    ypos = {a: len(GR_ARMS) - 1 - i for i, a in enumerate(GR_ARMS)}
    lim = {"bacc": (65, 92), "auroc_bad": (45, 100), "auroc_noise": (40, 105), "auroc_mislead": (45, 85)}
    for ax, (m, label) in zip(axes.ravel(), metrics):
        for a in GR_ARMS:
            if a not in summary or m not in summary[a]:
                continue
            v = summary[a][m]
            mk, col, hollow = GR_STYLE[a]
            ms = 4.8 if a == "rgate10" else 3.8
            ax.plot([v["mean"] - v["sd"], v["mean"] + v["sd"]], [ypos[a]] * 2, color=col, lw=0.9 if a == "rgate10" else 0.6, zorder=2)
            ax.plot(v["mean"], ypos[a], marker=mk, ms=ms, color=col, mfc="white" if hollow else col, mew=0.9, ls="none", zorder=3)
            if v["mark_vs_proposed"]:
                txt = {"+": "+", "-": "−", "=": "="}[v["mark_vs_proposed"]]
                ax.annotate(txt, xy=(1.0, ypos[a]), xycoords=("axes fraction", "data"), xytext=(3, 0), textcoords="offset points",
                            ha="left", va="center", fontsize=plt.rcParams["axes.labelsize"])
        ax.axhspan(ypos["rgate10"] - 0.5, ypos["rgate10"] + 0.5, color=RED, alpha=0.08, lw=0, zorder=0)
        ax.set_xlim(*lim[m])
        ax.set_ylim(-0.6, len(GR_ARMS) - 0.4)
        ax.set_yticks([ypos[a] for a in GR_ARMS], [GR_LAB[a] if ax in axes[:, 0] else "" for a in GR_ARMS])
        ax.tick_params(axis="y", length=0)
        header(ax, label)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    handles = [Line2D([], [], marker="D", color=RED, ls="none", ms=5), Line2D([], [], marker="D", color=RED, mfc="white", ls="none", ms=5),
               Line2D([], [], marker="s", color=NEUTRAL, mfc="white", ls="none", ms=4.8), Line2D([], [], marker="o", color=NEUTRAL, mfc="white", ls="none", ms=4.8),
               Line2D([], [], marker="o", color=BLUE, ls="none", ms=4.8), Line2D([], [], marker="s", color=BLUE, ls="none", ms=4.8)]
    labels = ["proposed method", "proposed, failure channel removed", "oracle (quality observed)", "Bayes posterior", "TMC", "QMF"]
    fig.canvas.draw()
    leg = under(fig, axes[1, 0], handles, labels, 3)
    fig.text(0.5, fig.transFigure.inverted().transform((0, leg.get_window_extent().y0))[1] - 0.012,
             "dot = mean, bar = ±1 SD over 20 seeds; mark against the proposed method\nafter Holm: + above, − below, = not separated",
             ha="center", va="top", fontsize=plt.rcParams["xtick.labelsize"])
    G.save_fit(fig, OUT / "rd-graded.pdf")
    plt.close(fig)
    return summary


# ---------------------------------------------------------------- rd-relevance
TABLE_E = {  # dataset: {arm: (shapley spearman, deletion gap, stability)}
    "cimmyt-wheat-genomics-phenomics": {"rgate10": (0.33, 7.6, 0.53), "tmc": (0.20, 4.5, 0.66), "qmf": (0.20, 6.5, 0.50), "pdf": (0.23, 4.5, 0.81)},
    "forage-grasses-drought": {"rgate10": (0.54, 3.8, 0.32), "tmc": (0.34, 1.2, 0.89), "qmf": (0.40, 1.2, 0.60), "pdf": (0.49, 1.5, 0.62)},
    "wheat-breeding-multimodal": {"rgate10": (0.56, 10.7, 0.59), "tmc": (0.52, 10.8, 0.83), "qmf": (0.55, 10.3, 0.76), "pdf": (0.47, 10.7, 0.90)}}
REL4 = ["rgate10", "tmc", "qmf", "pdf"]


def relevance_figure(main):
    import real  # noqa: WPS433

    rep = (REAL / "REPORT_rgate10.md").read_text()
    sec = rep[rep.index("## E. Explanation"):]
    sec = sec[: sec.index("\n## ", 5)] if "\n## " in sec[5:] else sec
    stab = {}
    for m in re.finditer(r"\| \('([^']+)', '([^']+)'\)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|", sec):
        stab[(m.group(1), m.group(2))] = float(m.group(7))
    pdel = {}
    for m in re.finditer(r"- (\S+) deletion gap rgate10 - (\w+): (-?[\d.]+), p ([\d.e-]+)", sec):
        pdel[(m.group(1), m.group(2))] = (float(m.group(3)), float(m.group(4)))
    rel = main[(main.condition == "clean") & main.metric.isin(["rel_shapley_spearman", "rel_deletion_gap"]) & main.arm.isin(REL4)]
    g = rel.groupby(["metric", "dataset", "arm"]).value.agg(["mean", "std", "count"])
    summary = {"per_dataset": {}}
    for ds in DS:
        s = {}
        for a in REL4:
            sp, dg = g.loc[("rel_shapley_spearman", ds, a)], g.loc[("rel_deletion_gap", ds, a)]
            assert sp["count"] == 25 and dg["count"] == 25
            s[a] = {"shapley_spearman": [round(float(sp["mean"]), 3), round(float(sp["std"]), 3)],
                    "deletion_gap": [round(float(dg["mean"]), 2), round(float(dg["std"]), 2)], "stability": stab[(ds, a)]}
            w = TABLE_E[ds][a]
            chk(f"TableE {ds}/{a} shapley", sp["mean"], w[0], 0.0051)
            chk(f"TableE {ds}/{a} deletion gap", dg["mean"], w[1], 0.051)
            chk(f"TableE {ds}/{a} stability", stab[(ds, a)], w[2], 0.0051)
        dp = {a: pdel[(ds, a)] for a in PUB}
        above = all(dp[a][0] > 0 and dp[a][1] < 0.05 for a in PUB)
        summary["per_dataset"][ds] = {"arms": s, "deletion_gap_diff_p_vs_published": {a: list(v) for a, v in dp.items()},
                                      "deletion_gap_above_every_published": above,
                                      "p_note": "unadjusted p as printed in REPORT_rgate10.md (section 7 quotes the same values)"}
    # forage thermal plausibility
    z = dict(np.load(V4 / "main_rel.npz"))
    fk = "forage-grasses-drought"
    meta = real.load_dataset(fk, "../..")
    W = {}
    for k in sorted({k.rsplit("|", 1)[0] for k in z if k.startswith(fk + "|rgate10|")}):
        seed = int(k.split("|")[2])
        w = W.setdefault(seed, np.full((len(meta.y), len(meta.views)), np.nan))
        w[z[k + "|idx"]] = z[k + "|rel"]
    th = meta.view_names.index("thermal")
    wt = np.nanmean(np.stack([W[s][:, th] for s in sorted(W)]), 0)
    cell = pd.DataFrame({"g": meta.groups, "y": meta.y, "w": wt}).dropna().groupby(["g", "y"]).w.mean().reset_index()
    classes = sorted(cell.y.unique())
    import report_real as rr
    zj, pj = rr.jonckheere([cell[cell.y == c].w.to_numpy() for c in classes])
    means = [float(cell[cell.y == c].w.mean()) for c in classes]
    summary["forage_thermal"] = {"jt_z": float(zj), "p_one_sided": float(pj), "cells": int(len(cell)), "class_means": [round(m, 3) for m in means],
                                 "cells_per_class": [int((cell.y == c).sum()) for c in classes],
                                 "median_by_class": [round(float(cell[cell.y == c].w.median()), 3) for c in classes]}
    chk("JT z", zj, 12.2, 0.051)
    chk("JT p exponent", np.log10(pj), np.log10(2.3e-34), 0.03)
    chk("JT cells", len(cell), 834, 0.1)
    for m_, w_ in zip(means, (0.80, 0.95, 1.12)):
        chk("thermal class mean", m_, w_, 0.0051)

    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.9)
    fig = plt.figure()
    gs = fig.add_gridspec(2, 3, hspace=0.5, wspace=0.16, left=0.2, right=0.985, height_ratios=[1.35, 1])
    panels = [("shapley_spearman", "Shapley agreement\n(Spearman)", gs[0, 0]), ("deletion_gap", "deletion gap\n(points)", gs[0, 1]),
              ("stability", "stability\nacross seeds", gs[0, 2])]
    slot = 0.2
    ylab = ["CIMMYT\nyield trial", "Forage\ngrasses", "Wheat breeding\nmultimodal"]
    first = None
    for key, label, spec in panels:
        ax = fig.add_subplot(spec) if first is None else fig.add_subplot(spec, sharey=first)
        first = first or ax
        for gi, ds in enumerate(DS):
            yg = len(DS) - 1 - gi
            for ai, a in enumerate(REL4):
                v = summary["per_dataset"][ds]["arms"][a][key]
                mu, sd = (v if isinstance(v, list) else (v, None))
                yp = yg + (1.5 - ai) * slot
                mk, col, ms = STYLE[a]
                if sd is not None:
                    ax.plot([mu - sd, mu + sd], [yp, yp], color=col, lw=0.8 if a == "rgate10" else 0.5, alpha=1 if a == "rgate10" else 0.6, zorder=2)
                ax.plot(mu, yp, marker=mk, ms=ms, color=col, mec="white" if a == "rgate10" else col, mew=0.3, ls="none", zorder=3)
                if a == "rgate10" and key == "deletion_gap" and summary["per_dataset"][ds]["deletion_gap_above_every_published"]:
                    ax.annotate("*", xy=(mu, yp), xytext=(9, -3), textcoords="offset points", ha="center", va="center",
                                fontsize=plt.rcParams["axes.labelsize"] + 1, fontweight="bold")
        for yv in (0.5, 1.5):
            ax.axhline(yv, color="0.88", lw=0.6, zorder=0)
        ax.set_ylim(-0.5, 2.5)
        ax.set_yticks([2, 1, 0], ylab)
        ax.tick_params(axis="y", length=0)
        if ax is not first:
            ax.tick_params(labelleft=False)
        ax.set_xlim({"stability": (0, 1.0), "shapley_spearman": (-0.05, 0.75), "deletion_gap": (-2, 22)}[key])
        header(ax, label)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    axb = fig.add_subplot(gs[1, 0:2])
    plt.rcParams.update({"boxplot.flierprops.marker": ".", "boxplot.flierprops.markersize": 2.6, "boxplot.flierprops.markeredgewidth": 0.0, "boxplot.flierprops.markerfacecolor": "black", "boxplot.flierprops.markeredgecolor": "black", "boxplot.medianprops.color": "black"})
    data = {str(int(c)): cell[cell.y == c].w.to_numpy().tolist() for c in classes}
    kit.distribution_plot(axb, data, kind="box")
    axb.set_ylim(0, max(float(cell.w.max()), 3.0) + 1.7)
    axb.set_xlabel("drought-score class")
    axb.set_ylabel("thermal relevance weight")
    header(axb, "forage grasses, genotype-level thermal weight")
    axb.annotate(f"Jonckheere–Terpstra z = {zj:.1f}\none-sided p = {sci(pj)}\n{len(cell)} genotype × class cells",
                 xy=(0.02, 0.98), xycoords="axes fraction", ha="left", va="top", fontsize=plt.rcParams["xtick.labelsize"])
    for sp in ("top", "right"):
        axb.spines[sp].set_visible(False)
    axl = fig.add_subplot(gs[1, 2])
    axl.axis("off")
    star = object()
    handles = [mh(a) for a in REL4] + [star]
    labels = [NAME[a] for a in REL4] + ["deletion gap above\nTMC, QMF and PDF (p < 0.05)"]
    axl.legend(handles, labels, loc="center left", frameon=False, handletextpad=0.3, borderpad=0.0, handler_map={star: StarHandler()},
               bbox_to_anchor=(-0.1, 0.62))
    axl.annotate("bars: ±1 SD over the 25 pairs;\nstability has one value per arm", xy=(-0.1, 0.1), xycoords="axes fraction",
                 ha="left", va="center", fontsize=plt.rcParams["xtick.labelsize"])
    G.save_fit(fig, OUT / "rd-relevance.pdf")
    plt.close(fig)
    return summary


# ---------------------------------------------------------------- rd-regimes
REGIMES = ["clean", "aug", "aug_ln20", "aug_ln40"]
REG_LAB = ["clean", "augmented", "augmented\n+ 20 % noise", "augmented\n+ 40 % noise"]
TABLE_F = {  # (metric, regime): (chi2, rank rgate10, not separated from rgate10 after Holm)
    ("bacc", "aug"): (89.35, 2.33, {"gate", "late_avg"}), ("bacc", "clean"): (55.30, 2.79, {"gate", "hgb"}),
    ("bacc", "aug_ln20"): (76.08, 2.21, {"gate"}), ("bacc", "aug_ln40"): (96.11, 3.00, {"gate", "mgcecdl"}),
    ("nll", "aug"): (134.10, 3.33, {"consensus_mreg", "gate", "late_avg", "qmf"}),
    ("nll", "clean"): (70.48, 3.67, {"concat", "consensus_mreg", "hgb", "late_avg", "pdf", "tmc"}),
    ("nll", "aug_ln20"): (53.43, 3.04, {"gate", "hgb", "late_avg"}), ("nll", "aug_ln40"): (113.25, 3.50, {"gate", "late_avg"}),
    ("detect_auroc", "aug"): (52.16, 1.33, set()), ("detect_auroc", "clean"): (47.14, 1.10, set()),
    ("detect_auroc", "aug_ln20"): (52.06, 1.29, set()), ("detect_auroc", "aug_ln40"): (44.96, 1.57, set())}


def regimes_figure():
    R = json.load(open(V4 / "ranking.json"))
    sel = {(r["metric"], r["regime"]): r for r in R}
    summary = {}
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=1.05)
    fig, axes = plt.subplots(3, 1, sharex=True, gridspec_kw={"hspace": 0.28})
    hi = {"gate", "late_avg", "mgcecdl"}
    for ax, (m, label) in zip(axes, [("bacc", "balanced accuracy"), ("nll", "negative log-likelihood"), ("detect_auroc", "detection AUROC")]):
        arms = list(sel[(m, "aug")]["ranks"])
        n = len(arms)
        summary[m] = {}
        for ri, rg in enumerate(REGIMES):
            r = sel[(m, rg)]
            post = {p["arm"]: p for p in r["posthoc"]}
            nonsep = {a for a, p in post.items() if p["p_holm"] >= 0.05}
            summary[m][rg] = {"chi2": r["chi2"], "p": r["p"], "cd": r["cd"], "blocks": r["blocks"], "ranks": {k: round(v, 3) for k, v in r["ranks"].items()},
                              "not_separated_from_proposed_holm": sorted(nonsep),
                              "p_holm_vs_proposed": {a: p["p_holm"] for a, p in post.items()}}
            w = TABLE_F[(m, rg)]
            chk(f"TableF {m}/{rg} chi2", r["chi2"], w[0], 0.006)
            chk(f"TableF {m}/{rg} rank rgate10", r["ranks"]["rgate10"], w[1], 0.006)
            if nonsep != w[2]:
                MISMATCH.append(f"TableF {m}/{rg} not separated: recomputed {sorted(nonsep)} vs 07-results {sorted(w[2])}")
        for a in arms:
            ys = [sel[(m, rg)]["ranks"][a] for rg in REGIMES]
            prop = a == "rgate10"
            mk, col, ms = STYLE[a]
            emph = prop or a in hi
            if a in PUB:
                col = BLUE
            lw = 1.6 if prop else (1.0 if emph else 0.6)
            ax.plot(range(4), ys, color=col, lw=lw, alpha=1 if emph else 0.7, zorder=3 if prop else 2)
            for ri, rg in enumerate(REGIMES):
                post = {p["arm"]: p for p in sel[(m, rg)]["posthoc"]}
                sep = (not prop) and post[a]["p_holm"] >= 0.05
                ax.plot(ri, ys[ri], marker=mk, ms=ms + (2.2 if prop else 1.2), color=col, mfc="white" if sep else col, mew=1.2,
                        ls="none", zorder=4 if prop else 3)
        # end labels with a minimum spacing
        ends = sorted(arms, key=lambda a: sel[(m, "aug_ln40")]["ranks"][a])
        pos, last = {}, -9
        for a in ends:
            y = max(sel[(m, "aug_ln40")]["ranks"][a], last + 0.95)
            pos[a], last = y, y
        for a in arms:
            ye = sel[(m, "aug_ln40")]["ranks"][a]
            lc = RED if a == "rgate10" else "0.55"
            ax.plot([3.07, 3.2, 3.28], [ye, pos[a], pos[a]], color=lc, lw=0.5, solid_capstyle="butt", clip_on=False, zorder=1)
            ax.annotate(NAME[a], xy=(3.28, pos[a]), xytext=(3, 0), textcoords="offset points", ha="left", va="center_baseline",
                        fontsize=plt.rcParams["xtick.labelsize"], color=RED if a == "rgate10" else "black")
        mx = max(pos.values())
        ax.set_ylim(max(n, mx) + 0.6, 0.4)
        ax.set_yticks(range(1, n + 1, 1 if n <= 7 else 2))
        ax.set_xlim(-0.25, 4.15)
        ax.set_ylabel("mean Friedman rank")
        pmax = max(sel[(m, rg)]["p"] for rg in REGIMES)
        header(ax, f"{label}: Friedman p ≤ {sci(pmax)} in every regime")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[-1].set_xticks(range(4), REG_LAB)
    axes[-1].tick_params(axis="x", length=0)
    axes[-1].set_xlabel("training regime")
    handles = [Line2D([], [], marker="D", color=RED, lw=1.6, ms=5.5), Line2D([], [], color=GREY, lw=1.0),
               Line2D([], [], color=BLUE, lw=0.6), Line2D([], [], marker="X", color=BLACK, lw=0.6, ms=4.5), Line2D([], [], color=GREY, lw=0.6, alpha=0.6),
               Line2D([], [], marker="o", color="black", mfc="white", mew=1.2, ls="none", ms=5)]
    labels = ["proposed method", "gate, late_avg, mgcecdl (thicker)", "TMC, QMF, PDF", "hgb", "concat, consensus_mreg (thin)",
              "hollow marker: not separated from the proposed method (Holm)"]
    under(fig, axes[-1], handles, labels, 2, handlelength=2.2)
    G.save_fit(fig, OUT / "rd-regimes.pdf")
    plt.close(fig)
    return summary


# ---------------------------------------------------------------- rd-shift
def shift_figure():
    sh = pd.concat([pd.read_csv(V4 / "shift.csv"), pd.read_csv(REAL / "shift.csv")], ignore_index=True)
    b = sh[sh.metric == "bacc"]
    want = {"cimmyt-wheat-genomics-phenomics": (-0.23, -3.78, 3.32, 0.89, "gate"), "forage-grasses-drought": (-2.93, -15.0, 9.2, 0.61, "hgb"),
            "wheat-breeding-multimodal": (-0.02, -19.8, 19.7, 1.00, "late_avg")}
    summary = {}
    for ds in DS:
        g = b[b.dataset == ds]
        ntr = sh[(sh.dataset == ds) & (sh.metric == "n_train")].value.mean()
        nte = sh[(sh.dataset == ds) & (sh.metric == "n_test")].value.mean()
        best = g[g.arm != "rgate10"].groupby("arm").value.mean().idxmax()
        x = g[g.arm == "rgate10"].set_index(["seed", "unit"]).value
        y = g[g.arm == best].set_index(["seed", "unit"]).value
        d = (x - y.reindex(x.index)).dropna().to_numpy()
        J, m, s2 = len(d), d.mean(), d.var(ddof=1)
        se = np.sqrt((1 / J + nte / ntr) * s2)
        half = stats.t.ppf(0.975, J - 1) * se
        p = 2 * stats.t.sf(abs(m / se), J - 1)
        summary[ds] = {"proposed": round(float(x.mean()), 2), "best_other": best, "best_other_value": round(float(y.mean()), 2),
                       "difference": round(float(m), 3), "ci_lo": round(float(m - half), 3), "ci_hi": round(float(m + half), 3), "p": float(p),
                       "units": int(g.unit.nunique()), "n": int(J)}
        w = want[ds]
        chk(f"shift {ds} diff", m, w[0], 0.0051)
        chk(f"shift {ds} ci_lo", m - half, w[1], 0.051)
        chk(f"shift {ds} ci_hi", m + half, w[2], 0.051)
        chk(f"shift {ds} p", p, w[3], 0.006)
        if best != w[4]:
            MISMATCH.append(f"shift {ds} best other arm: {best} vs {w[4]}")
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.3)
    fig, ax = plt.subplots()
    for i, ds in enumerate(DS):
        v = summary[ds]
        y = len(DS) - 1 - i
        ax.plot([v["ci_lo"], v["ci_hi"]], [y, y], color=RED, lw=1.0, zorder=2)
        ax.plot(v["difference"], y, marker="D", ms=4.6, color=RED, mec="white", mew=0.3, ls="none", zorder=3)
    ax.axvline(0, color="black", lw=0.8, ls="--", zorder=1)
    ax.set_yticks([len(DS) - 1 - i for i in range(3)], [f"{DSK[d]} (vs {summary[d]['best_other']})" for d in DS])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel("proposed method minus best other arm, balanced accuracy (points)")
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    G.save_fit(fig, OUT / "rd-shift.pdf")
    plt.close(fig)
    return summary


# ---------------------------------------------------------------- rd-cost
def cost_figure():
    t = pd.concat([pd.read_csv(V4 / "main_timing.csv"), pd.read_csv(REAL / "main_timing.csv")])
    t = t[(t.regime == "aug") & t.arm.isin(MAIN10)]
    g = t.groupby(["dataset", "arm"]).seconds.agg(["median", "count"])
    assert (g["count"] == 25).all()
    summary = {ds: {a: round(float(g.loc[(ds, a), "median"]), 1) for a in MAIN10} for ds in DS}
    want = {"cimmyt-wheat-genomics-phenomics": (66.8, 29.6, 58.7), "forage-grasses-drought": (71.7, 11.9, 12.6), "wheat-breeding-multimodal": (13.9, 8.2, 11.7)}
    for ds, (p_, lo, hi_) in want.items():
        pub = [summary[ds][a] for a in PUB]
        chk(f"cost {ds} proposed", summary[ds]["rgate10"], p_, 0.051)
        chk(f"cost {ds} published min", min(pub), lo, 0.051)
        chk(f"cost {ds} published max", max(pub), hi_, 0.051)
    summary["forage_slowdown_vs_published_median"] = round(summary["forage-grasses-drought"]["rgate10"] / float(np.median([summary["forage-grasses-drought"][a] for a in PUB])), 2)
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.5)
    fig, axes = plt.subplots(1, 3, sharey=True, gridspec_kw={"wspace": 0.12})
    ypos = {a: len(MAIN10) - 1 - i for i, a in enumerate(MAIN10)}
    names = {"cimmyt-wheat-genomics-phenomics": "CIMMYT yield trial (6 views)", "forage-grasses-drought": "Forage grasses (10 views)",
             "wheat-breeding-multimodal": "Wheat breeding multimodal (5 views)"}
    for ax, ds in zip(axes, DS):
        for a in MAIN10:
            mk, col, ms = STYLE[a]
            v = summary[ds][a]
            ax.plot([0.5, v], [ypos[a]] * 2, color="0.85", lw=0.6, zorder=1)
            ax.plot(v, ypos[a], marker=mk, ms=ms + (1.2 if a == "rgate10" else 0), color=col, ls="none", zorder=3)
            if a == "rgate10":
                ax.annotate(f"{v:.1f}", xy=(v, ypos[a]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=plt.rcParams["xtick.labelsize"], color=RED)
        ax.set_xscale("log")
        ax.set_xlim(0.9, 160)
        ax.set_xticks([1, 10, 100], ["1", "10", "100"])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.set_ylim(-0.6, len(MAIN10) - 0.4)
        ax.set_yticks([ypos[a] for a in MAIN10], [NAME[a] for a in MAIN10])
        if ax is not axes[0]:
            ax.tick_params(labelleft=False)
        ax.tick_params(axis="y", length=0)
        header(ax, names[ds].replace(" (", "\n("))
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    axes[1].set_xlabel("median training time per run (s), log scale")
    under(fig, axes[1], [mh(a) for a in MAIN10], [NAME[a] for a in MAIN10], 4)
    G.save_fit(fig, OUT / "rd-cost.pdf")
    plt.close(fig)
    return summary


def main():
    OUT.mkdir(exist_ok=True)
    main_ = load_main()
    res = {"detection": detection_figure(main_), "graded": graded_figure(), "relevance": relevance_figure(main_),
           "regimes": regimes_figure(), "shift": shift_figure(), "cost": cost_figure()}
    res["note"] = ("Real data: regime aug unless stated, mean and sd over the 25 fold x seed pairs; graded set: 20 seeds. Proposed method = rgate10. "
                   "Detection asterisk: mean above TMC, QMF and PDF and largest Holm p over them < 0.05 (significance_rgate10.csv). "
                   "Relevance: clean test; deletion-gap p are the unadjusted values printed in REPORT_rgate10.md.")
    res["mismatches"] = MISMATCH
    res["rounding_notes"] = RNOTES
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    real_src = "main_metrics.csv, significance_rgate10.csv, REPORT_rgate10.md (results_real); main_metrics.csv, main_rel.npz (results_real_v4)"
    prov = {
        "rd-detection": (real_src, "07-results section 4 (Table C), 2026-12-10"),
        "rd-graded": ("results_synth_s20/graded.csv, graded_wilcoxon.csv, GRADED_TESTS.md", "07-results section 2 (Table S), 2026-12-10"),
        "rd-relevance": (real_src + "; results_real/main_rel.npz", "07-results section 7 (Table E), 2026-12-10"),
        "rd-regimes": ("results_real_v4/ranking.json, ranking_posthoc.csv, RANKING.md", "07-results section 9 (Table F), 2026-12-10"),
        "rd-shift": ("results_real_v4/shift.csv, results_real/shift.csv, REPORT_rgate10.md", "07-results section 6, 2026-12-10"),
        "rd-cost": ("results_real_v4/main_timing.csv, results_real/main_timing.csv", "07-results section 8, 2026-12-10")}
    for fid, (src, appr) in prov.items():
        provenance(fid, src, f"sections-restructure/{appr}".replace("sections-restructure/07", "sections-restructure/07-results.md", 1))
    print("mismatches:", MISMATCH or "none")
    print("rounding notes:", RNOTES or "none")


if __name__ == "__main__":
    main()
