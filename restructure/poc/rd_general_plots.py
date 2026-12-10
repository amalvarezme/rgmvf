"""Figures of the general task (block results-and-discussion.rd-general-task), drawn with the kit helpers.

  cd restructure/poc && .venv/bin/python -W ignore rd_general_plots.py

Writes results_general_figs/{rd-general-accuracy,rd-general-ranking}.{pdf,png}, the provenance JSONs and summary.json.
Every number is recomputed from results_real_v4 (proposed method, rgate10) and results_real (other arms,
significance_rgate10.csv) and checked against the approved Table A (section 3) and Table F / section 9 of
sections-restructure/07-results.md; a difference is recorded in summary.json under "mismatches", never corrected.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.legend_handler import HandlerBase  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.text import Text  # noqa: E402

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1] / "skills/experimental-implementation/assets/kit"
sys.path.insert(0, str(KIT))
import ps_figures as kit  # noqa: E402

OUT = HERE / "results_general_figs"
V4, REAL = HERE / "results_real_v4", HERE / "results_real"
BODY_PT, TEXT_WIDTH_PT = 11.0, 453.54
DATASETS = {"forage-grasses-drought": "Forage grasses", "wheat-breeding-multimodal": "Wheat breeding multimodal",
            "cimmyt-wheat-genomics-phenomics": "CIMMYT yield trial"}
CONDS = [("clean", "clean"), ("natural", "natural"), ("dropout1", "dropout"),
         ("drift1", "drift"), ("swap1", "swap")]
PUB = ["tmc", "qmf", "pdf"]
# plotting order inside a condition group
ORDER = ["rgate10", "tmc", "qmf", "pdf", "gate", "late_avg", "concat", "consensus_mreg", "mgcecdl", "hgb"]
NAME = {"rgate10": "proposed method", "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "gate": "gate", "late_avg": "late_avg",
        "concat": "concat", "consensus_mreg": "consensus_mreg", "mgcecdl": "mgcecdl", "hgb": "hgb"}
RED, BLUE, GREY, BLACK = "#c0282d", "#1f5fa8", "#8c8c8c", "#000000"
STYLE = {"rgate10": ("D", RED, 4.4), "tmc": ("o", BLUE, 3.2), "qmf": ("s", BLUE, 3.0), "pdf": ("^", BLUE, 3.4),
         "gate": ("v", GREY, 3.2), "late_avg": ("<", GREY, 3.2), "concat": (">", GREY, 3.2),
         "consensus_mreg": ("p", GREY, 3.4), "mgcecdl": ("h", GREY, 3.4), "hgb": ("X", BLACK, 3.6)}

# Approved numbers copied from sections-restructure/07-results.md section 3 (Table A) and section 9 (Table F, text).
TABLE_A = {  # (dataset, condition): (rgate10, best published, difference, max adjusted p)
    ("cimmyt-wheat-genomics-phenomics", "dropout1"): (59.6, 58.1, 1.4, 0.112),
    ("cimmyt-wheat-genomics-phenomics", "swap1"): (55.0, 54.3, 0.7, 1.0),
    ("cimmyt-wheat-genomics-phenomics", "drift1"): (58.6, 57.6, 1.0, 0.30),
    ("cimmyt-wheat-genomics-phenomics", "natural"): (60.7, 59.7, 1.0, 0.557),
    ("forage-grasses-drought", "dropout1"): (74.3, 71.1, 3.2, 0.017),
    ("forage-grasses-drought", "swap1"): (71.8, 69.8, 1.9, 0.587),
    ("forage-grasses-drought", "drift1"): (73.4, 72.3, 1.1, 1.0),
    ("forage-grasses-drought", "natural"): (56.3, 51.3, 5.0, 1.0),
    ("wheat-breeding-multimodal", "dropout1"): (65.1, 56.8, 8.4, 2.8e-08),
    ("wheat-breeding-multimodal", "swap1"): (57.2, 51.4, 5.8, 3.3e-05),
    ("wheat-breeding-multimodal", "drift1"): (61.6, 56.9, 4.7, 0.0043),
    ("wheat-breeding-multimodal", "natural"): (57.1, 50.9, 6.2, 0.00093),
}
TABLE_F = {"bacc": {"chi2": 89.35, "p": 2.2e-15, "rank_rgate10": 2.33, "gate": 3.17, "late_avg": 3.54,
                    "consensus_mreg": 4.88, "qmf": 5.71, "hgb": 6.00, "pdf": 6.75, "concat": 7.42, "tmc": 7.46,
                    "mgcecdl": 7.75, "cd": 2.77},
           "nll": {"chi2": 134.10, "p": 1.7e-24, "rank_rgate10": 3.33, "gate": 2.88}}
GUARD = {"cimmyt-wheat-genomics-phenomics": -0.6, "forage-grasses-drought": 0.4, "wheat-breeding-multimodal": -1.6}
MISMATCH: list[str] = []


def header(ax, text):
    ax.annotate(text, xy=(0.5, 1.02), xycoords="axes fraction", ha="center", va="bottom", fontsize=plt.rcParams["xtick.labelsize"])


def save_fit(fig, path, tol_pt=0.15):
    for _ in range(6):
        bb = fig.get_tightbbox(fig.canvas.get_renderer())
        got = (bb.width + 2 * kit.PAD_INCHES) * 72.0
        if abs(got - TEXT_WIDTH_PT) < tol_pt:
            break
        fig.set_size_inches(fig.get_figwidth() + (TEXT_WIDTH_PT - got) / 72.0, fig.get_figheight())
    kit.save_figure(fig, path, png_preview=True)


class StarHandler(HandlerBase):
    """Legend glyph: the same bold text asterisk the panels draw."""
    def create_artists(self, legend, orig_handle, xdescent, ydescent, width, height, fontsize, trans):
        return [Text(width / 2 - xdescent, height / 2 - ydescent - 0.15 * fontsize, "*", ha="center", va="center",
                     fontsize=fontsize + 1.5, fontweight="bold", transform=trans)]


def legend_below(fig, ax, handles, ncol, **kw):
    """Legend just under the x-axis label (measured, no empty band)."""
    fig.canvas.draw()
    bb = ax.xaxis.label.get_window_extent()
    y = fig.transFigure.inverted().transform((0, bb.y0))[1] - 0.012
    return fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, y), ncol=ncol, frameon=False,
                      columnspacing=kw.get("columnspacing", 0.8), handletextpad=0.3, borderaxespad=0.0, borderpad=0.0,
                      handler_map=kw.get("handler_map"))


def check(label, got, want, tol):
    if abs(got - want) > tol:
        MISMATCH.append(f"{label}: recomputed {got:.4g} vs 07-results {want}")


def check_p(label, got, want):
    """07-results rounds p to 2-3 significant figures."""
    if abs(got - want) > max(0.0006 * 1, 0.0505 * want) and abs(np.log10(max(got, 1e-300)) - np.log10(want)) > 0.03:
        MISMATCH.append(f"{label}: recomputed {got:.3g} vs 07-results {want}")


def load():
    d = pd.concat([pd.read_csv(V4 / "main_metrics.csv"), pd.read_csv(REAL / "main_metrics.csv")])
    d = d[(d.regime == "aug") & (d.metric == "bacc") & d.arm.isin(ORDER)]
    n = d.groupby(["dataset", "condition", "arm"]).size()
    assert (n == 25).all(), "each cell must hold the 25 fold x seed pairs"
    g = d.groupby(["dataset", "condition", "arm"]).value.agg(["mean", "std"]).reset_index()
    s = pd.read_csv(REAL / "significance_rgate10.csv")
    s = s[(s.regime == "aug") & (s.metric == "bacc")]
    return g, s


def accuracy_figure(g, s):
    cells, summary = {}, {}
    for ds in DATASETS:
        for c, _ in CONDS:
            x = g[(g.dataset == ds) & (g.condition == c)].set_index("arm")
            ss = s[(s.dataset == ds) & (s.condition == c)].set_index("other")
            bp = x.loc[PUB, "mean"].max()
            tied = [a for a in PUB if abs(x.loc[a, "mean"] - bp) < 0.05]
            maxp = float(ss.loc[PUB, "p_holm"].max())
            cells[(ds, c)] = dict(x=x, maxp=maxp)
            allother = x.drop(index="rgate10")["mean"]
            summary[f"{ds}|{c}"] = {
                "proposed": round(float(x.loc["rgate10", "mean"]), 2), "proposed_sd": round(float(x.loc["rgate10", "std"]), 2),
                "best_published": round(float(bp), 2), "best_published_arms": tied,
                "difference": round(float(x.loc["rgate10", "mean"] - bp), 2), "max_p_holm_vs_published": maxp,
                "significant_vs_every_published": bool(maxp < 0.05),
                "asterisk_drawn": bool((ds, c) in TABLE_A and maxp < 0.05),
                "best_other_arm_any": allother.idxmax(), "best_other_arm_any_value": round(float(allother.max()), 2),
                "difference_vs_best_other_any": round(float(x.loc["rgate10", "mean"] - allother.max()), 2),
                "hgb": round(float(x.loc["hgb", "mean"]), 2), "p_holm_vs_hgb": float(ss.loc["hgb", "p_holm"]),
                "arms": {a: [round(float(x.loc[a, "mean"]), 2), round(float(x.loc[a, "std"]), 2)] for a in ORDER},
                "in_07_results_table_A": (ds, c) in TABLE_A}
            if (ds, c) in TABLE_A:
                a, b, dif, p = TABLE_A[(ds, c)]
                check(f"TableA {ds}/{c} rgate10", x.loc["rgate10", "mean"], a, 0.051)
                check(f"TableA {ds}/{c} best published", bp, b, 0.051)
                check(f"TableA {ds}/{c} difference", x.loc["rgate10", "mean"] - bp, dif, 0.051)
                check_p(f"TableA {ds}/{c} max p", maxp, p)
    for ds, v in GUARD.items():
        clean = cells[(ds, "clean")]["x"]["mean"]
        check(f"guard {ds}", clean["rgate10"] - clean.drop("rgate10").max(), v, 0.051)

    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=1.0)
    fig, axes = plt.subplots(3, 1, sharex=True, gridspec_kw={"hspace": 0.34, "height_ratios": [1.35, 1.0, 0.85]})
    slot = 0.8 / len(ORDER)
    for ax, (ds, label) in zip(axes, DATASETS.items()):
        top = -1e9
        for gi, (c, _) in enumerate(CONDS):
            x, hi = cells[(ds, c)]["x"], -1e9
            for ai, a in enumerate(ORDER):
                m, sd = float(x.loc[a, "mean"]), float(x.loc[a, "std"])
                xp = gi + (ai - (len(ORDER) - 1) / 2) * slot
                mk, col, ms = STYLE[a]
                prop = a == "rgate10"
                ax.plot([xp, xp], [m - sd, m + sd], color=col, lw=0.9 if prop else 0.5, alpha=1 if prop else 0.55, zorder=2)
                ax.plot(xp, m, marker=mk, ms=ms, color=col, mec="white" if prop else col, mew=0.3, ls="none", zorder=4 if prop else 3)
                hi = max(hi, m + sd)
            if (ds, c) in TABLE_A and cells[(ds, c)]["maxp"] < 0.05:
                ax.annotate("*", xy=(gi, hi), xytext=(0, 1), textcoords="offset points", ha="center", va="bottom",
                            fontsize=plt.rcParams["axes.labelsize"] + 1, fontweight="bold")
            top = max(top, hi)
        for gi in range(1, len(CONDS)):
            ax.axvline(gi - 0.5, color="0.85", lw=0.6, zorder=0)
        lo = float(min((cells[(ds, c)]["x"]["mean"] - cells[(ds, c)]["x"]["std"]).min() for c, _ in CONDS))
        ax.set_ylim(np.floor((lo - 0.5) / 5) * 5, np.ceil((top + 2.5) / 5) * 5)
        ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5))
        ax.set_xlim(-0.5, len(CONDS) - 0.5)
        ax.set_ylabel("balanced accuracy (%)")
        header(ax, label)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[-1].set_xticks(range(len(CONDS)), [lab for _, lab in CONDS])
    axes[-1].tick_params(axis="x", length=0)
    axes[-1].set_xlabel("test condition (one corrupted view for dropout, drift and swap)")
    handles = [Line2D([], [], marker=STYLE[a][0], color=STYLE[a][1], ms=STYLE[a][2] + 1, ls="none") for a in ORDER]
    star = object()
    handles.append(star)
    labels = [NAME[a] for a in ORDER] + ["Holm p < 0.05 vs TMC, QMF, PDF"]
    fig.canvas.draw()
    bb = axes[-1].xaxis.label.get_window_extent()
    y = fig.transFigure.inverted().transform((0, bb.y0))[1] - 0.012
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, y), ncol=4, frameon=False, columnspacing=0.8,
               handletextpad=0.3, borderaxespad=0.0, borderpad=0.0, handler_map={star: StarHandler()})
    save_fit(fig, OUT / "rd-general-accuracy.pdf")
    plt.close(fig)
    return summary


def ranking_figure():
    R = json.load(open(V4 / "ranking.json"))
    sel = {m: next(r for r in R if r["metric"] == m and r["regime"] == "aug") for m in ("bacc", "nll")}
    summary = {}
    for m, r in sel.items():
        post = {p["arm"]: p for p in r["posthoc"]}
        summary[m] = {"chi2": r["chi2"], "p": r["p"], "blocks": r["blocks"], "cd": r["cd"],
                      "ranks": {k: round(v, 3) for k, v in r["ranks"].items()},
                      "holm_vs_proposed": {a: {"p_holm": p["p_holm"], "beyond_cd": p["beyond_cd"], "mean_diff": p["mean_diff"]}
                                           for a, p in post.items()}}
        t = TABLE_F[m]
        check(f"TableF {m} chi2", r["chi2"], t["chi2"], 0.006)
        check(f"TableF {m} rank rgate10", r["ranks"]["rgate10"], t["rank_rgate10"], 0.006)
        check(f"TableF {m} rank gate", r["ranks"]["gate"], t["gate"], 0.006)
    for k, v in TABLE_F["bacc"].items():
        if k in sel["bacc"]["ranks"]:
            check(f"TableF bacc rank {k}", sel["bacc"]["ranks"][k], v, 0.0051)
    check("TableF bacc CD", sel["bacc"]["cd"], 2.77, 0.006)

    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.62)
    fig, axes = plt.subplots(2, 1, gridspec_kw={"hspace": 0.55})
    for ax, (m, label) in zip(axes, [("bacc", "balanced accuracy"), ("nll", "negative log-likelihood")]):
        r = sel[m]
        post = {p["arm"]: p for p in r["posthoc"]}
        arms = sorted(r["ranks"], key=r["ranks"].get)
        ypos = {a: len(arms) - 1 - i for i, a in enumerate(arms)}
        rp, cd = r["ranks"]["rgate10"], r["cd"]
        ax.axvspan(rp, rp + cd, color=RED, alpha=0.10, lw=0, zorder=0)
        yb = len(arms) - 0.15
        ax.plot([rp, rp + cd], [yb, yb], color="black", lw=0.9, zorder=2, solid_capstyle="butt")
        ax.plot([rp, rp + cd], [yb, yb], color="black", marker="|", ms=4, ls="none", zorder=2)
        ax.annotate(f"CD = {cd:.2f}", xy=(rp + cd, len(arms) - 0.15), xytext=(4, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=plt.rcParams["xtick.labelsize"])
        for a in arms:
            mk, col, ms = STYLE[a]
            sig = a == "rgate10" or post[a]["p_holm"] < 0.05
            ax.plot([1.15, r["ranks"][a]], [ypos[a]] * 2, color="0.8", lw=0.6, zorder=1)
            ax.plot(r["ranks"][a], ypos[a], marker=mk, ms=ms + 1.2, color=col, mfc=col if sig else "white", mew=1.0,
                    ls="none", zorder=3)
            ax.annotate(f"{r['ranks'][a]:.2f}", xy=(r["ranks"][a], ypos[a]), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=plt.rcParams["xtick.labelsize"])
        ax.set_yticks([ypos[a] for a in arms], [NAME[a] for a in arms])
        ax.set_xlim(1, 11.2)
        ax.set_ylim(-0.6, len(arms) + 0.55)
        ax.set_xticks(range(1, 11))
        ax.tick_params(axis="y", length=0, pad=7)
        mant, exp = f"{r['p']:.1e}".split("e")
        sup = str.maketrans("-0123456789", "\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")
        header(ax, f"{label}: Friedman \u03c7\u00b2 = {r['chi2']:.2f}, p = {float(mant):.1f} \u00d7 10{str(int(exp)).translate(sup)}")
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    axes[-1].set_xlabel("mean Friedman rank over the 24 dataset x condition blocks (1 = best)")
    def dot(col, label, mfc=None, mk="o"):
        return Line2D([], [], marker=mk, color=col, mfc=col if mfc is None else mfc, mew=1.0, ls="none", ms=4.5, label=label)
    handles = [dot(RED, "reference (proposed method)", mk="D"),
               dot(BLUE, "published multi-view baselines (TMC, QMF, PDF)"),
               dot(GREY, "other neural arms"),
               dot(BLACK, "non-neural reference (hgb)", mk="X"),
               dot("black", "Holm p < 0.05 vs the proposed method"),
               dot("black", "not separated (Holm p $\\geq$ 0.05)", mfc="white"),
               Patch(facecolor=RED, alpha=0.10, label="within the CD of the proposed method")]
    legend_below(fig, axes[-1], handles, 2, columnspacing=1.0)
    save_fit(fig, OUT / "rd-general-ranking.pdf")
    plt.close(fig)
    return summary


def main():
    OUT.mkdir(exist_ok=True)
    g, s = load()
    acc = accuracy_figure(g, s)
    rk = ranking_figure()
    out = {"note": "Regime aug. Mean and sd over the 25 fold x seed pairs; proposed method = rgate10 (results_real_v4), other arms from results_real. "
                   "Holm p from significance_rgate10.csv (corrected repeated k-fold t-test, family dataset x regime x condition, 9 comparisons). "
                   "'max_p_holm_vs_published' is the largest Holm p over TMC, QMF and PDF (the Table A convention). Only the 12 Table A cells carry an asterisk; "
                   "clean (read through the clean-accuracy guard) and gauss (seen corruption, not plotted) are not in Table A. Gauss was dropped from the figure.",
           "accuracy_aug": acc, "ranking_aug": rk, "mismatches": MISMATCH}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    prov = {"run": "confirmation run, protocol experiments/mgcecdl-rgate-v02.md (amendment A1)",
            "results_dir": "restructure/poc/results_real_v4 (proposed method) and restructure/poc/results_real (other arms)",
            "producer": "restructure/poc/rd_general_plots.py",
            "summary": "restructure/poc/results_general_figs/summary.json",
            "data": "main_metrics.csv, significance_rgate10.csv, REPORT_rgate10.md (results_real); ranking.json, ranking_posthoc.csv, RANKING.md (results_real_v4)",
            "approved": "sections-restructure/07-results.md section 3 (Table A) and section 9 (Table F), approved 2026-12-10"}
    for fid in ("rd-general-accuracy", "rd-general-ranking"):
        (OUT / f"{fid}.provenance.json").write_text(json.dumps(prov, indent=2))
    print("mismatches:", MISMATCH or "none")


if __name__ == "__main__":
    main()
