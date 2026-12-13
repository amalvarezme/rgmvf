"""Consolidated, compact results figures for the manuscript (Elsevier two-column layout, elsarticle 5p).

One command regenerates all of them (from restructure/poc/):

    .venv/bin/python v5_plots.py            # all figures
    .venv/bin/python v5_plots.py ranks      # or a subset: ranks detection relevance ablation reliability graded

Every plotted value is read from the result files (results_real, results_real_v4, results_real_v5, results_synth_s20,
results_illus_v03); nothing is typed in. Text is 7-8 pt at final size: the figures are drawn at the printed size
(text width 516 pt, column width 252 pt) and saved as tight vector PDFs through the kit (ps_figures.py).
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
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIGS = ROOT / "paper" / "Figures"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "skills/experimental-implementation/assets/kit"))
import ps_figures as kit  # noqa: E402

V5, V4, REAL, SYN, ILLUS = (HERE / "results_real_v5", HERE / "results_real_v4", HERE / "results_real",
                            HERE / "results_synth_s20", HERE / "results_illus_v03")
W_TXT, W_COL = 345.0, 252.0          # KBS elsarticle preprint text width (one column); column figures are drawn at 252 pt
BODY_PT = 9.5                        # kit body size: labels 7.6 pt, ticks and legends 7.1 pt
RUN = "amendment run, protocol experiments/experiments-methods-experimental-protocol-rebuilt-v02.md section 7A"
APPROVED = "pending operator approval"

# ------------------------------------------------------------------------------------------------ arms and colours
RED, BLUE, GREY, BLACK = "#c0282d", "#1f5fa8", "#8c8c8c", "#000000"
# (marker, colour); published baselines keep their blue, neutral baselines their grey, the two methods close to RGMVF and the amendment arms get one colour each
ARM = {"rgate10": ("D", RED), "tmc": ("o", BLUE), "qmf": ("s", BLUE), "pdf": ("^", BLUE),
       "gate": ("v", GREY), "late_avg": ("<", GREY), "concat": (">", GREY), "consensus_mreg": ("p", "#2f7d4f"),
       "mgcecdl": ("h", "#c2569a"), "hgb": ("X", BLACK),
       "energy-only": ("P", "#8a5a2b"), "agreement-only": ("*", "#1b9e9e"), "poe_agree": ("d", "#7b4fa3"),
       "sensor-check": ("8", "#d98a1b"), "keep-gate-only": ("s", "#d98a1b"), "conflict-factor-only": ("^", "#2a8c4a"),
       "loo": ("D", RED), "rgate9_vdrop": ("D", RED), "oracle": ("s", "#4d4d4d"), "bayes": ("o", "#4d4d4d")}
NAME = {"rgate10": "RGMVF (ours)", "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "gate": "gate", "late_avg": "late_avg",
        "concat": "concat", "consensus_mreg": "Consensus", "mgcecdl": "M-GCECDL", "hgb": "hgb",
        "energy-only": "energy-only", "agreement-only": "agreement-only", "poe_agree": "poe_agree",
        "sensor-check": "sensor-check", "keep-gate-only": "keep-gate-only", "conflict-factor-only": "conflict-factor-only",
        "loo": "RGMVF leave-one-out score (ours)", "rgate9_vdrop": "RGMVF, no reliability-score channel", "oracle": "oracle", "bayes": "Bayes"}
DS = ["forage-grasses-drought", "wheat-breeding-multimodal", "cimmyt-wheat-genomics-phenomics"]
DSN = {"cimmyt-wheat-genomics-phenomics": "CIMMYT", "forage-grasses-drought": "Forage", "wheat-breeding-multimodal": "WBMD"}
DSK = {"cimmyt-wheat-genomics-phenomics": "CIMMYT", "forage-grasses-drought": "Forage", "wheat-breeding-multimodal": "WBMD"}
HALF = {"cimmyt-wheat-genomics-phenomics": 3, "forage-grasses-drought": 5, "wheat-breeding-multimodal": 3}  # ceil(M/2)
MINUS = "−"


def mk(arm, ms=3.4, hollow=False, **kw):
    m, c = ARM[arm]
    return Line2D([], [], marker=m, color=c, mfc="white" if hollow else c, ms=ms, ls="none", mew=0.8, **kw)


def style(width_pt, aspect):
    return kit.apply_style(BODY_PT, 1.0, text_width_pt=width_pt, aspect=aspect)


def header(ax, text, y=1.02, **kw):
    ax.annotate(text, xy=(0.5, y), xycoords="axes fraction", ha="center", va="bottom",
                fontsize=plt.rcParams["xtick.labelsize"], **kw)


def save(fig, name, width_pt, data, summary):
    """Save at exactly `width_pt` wide (tight crop, inclusion scale 1.0) and write the provenance record."""
    fig.canvas.draw()
    for _ in range(8):
        bb = fig.get_tightbbox(fig.canvas.get_renderer())
        got = (bb.width + 2 * kit.PAD_INCHES) * 72.0
        if abs(got - width_pt) < 0.15:
            break
        fig.set_size_inches(fig.get_figwidth() + (width_pt - got) / 72.0, fig.get_figheight())
        fig.canvas.draw()
    kit.save_figure(fig, FIGS / f"{name}.pdf", png_preview=False)
    prov = {"run": RUN, "producer": "restructure/poc/v5_plots.py", "summary": summary, "data": data, "approved": APPROVED}
    (FIGS / f"{name}.provenance.json").write_text(json.dumps(prov, indent=2))
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    plt.close(fig)
    print(f"{name}.pdf  {bb.width + 2 * kit.PAD_INCHES:.2f} x {bb.height + 2 * kit.PAD_INCHES:.2f} in")


def legend_under(fig, ax, handles, labels, ncol, gap=0.01, **kw):
    fig.canvas.draw()
    bb = ax.get_tightbbox(fig.canvas.get_renderer())
    y = fig.transFigure.inverted().transform((0, bb.y0))[1] - gap
    return fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, y), ncol=ncol, frameon=False,
                      columnspacing=0.9, handletextpad=0.25, borderaxespad=0.0, borderpad=0.0, **kw)


def text_under_axes(fig, axes, text, gap=0.012):
    """Place a centered note just below the lowest tick labels of `axes`, so it never overlaps them."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    y0 = min(a.get_tightbbox(r).y0 for a in axes)
    y = fig.transFigure.inverted().transform((0, y0))[1] - gap
    return fig.text(0.5, y, text, ha="center", va="top", fontsize=plt.rcParams["xtick.labelsize"])


def note_under(fig, leg, text, gap=0.012):
    fig.canvas.draw()
    y = fig.transFigure.inverted().transform((0, leg.get_window_extent().y0))[1] - gap
    return fig.text(0.5, y, text, ha="center", va="top", fontsize=plt.rcParams["xtick.labelsize"])


def sci(p):
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    m, e = f"{p:.1e}".split("e")
    return f"{float(m):.1f}×10{str(int(e)).translate(sup)}"


# ------------------------------------------------------------------------------------------------ 1. rd-ranks
def fig_ranks():
    t = pd.read_csv(V5 / "e_s1/table_s1_by_regime.csv")
    rk = json.loads((V5 / "e_s1/ranking_e_s1.json").read_text())
    # the json (ranking_e_s1) must agree with the table on every cell it holds
    n_chk = 0
    short = {"Forage": "forage-grasses-drought", "WBMD": "wheat-breeding-multimodal"}
    for r in rk:
        sub = t[(t.Measure == r["metric"]) & (t.Regime == r["regime"])]
        ds = r["dataset"]
        sub = sub[sub.Dataset.map(lambda d: short.get(d, "cimmyt-wheat-genomics-phenomics")) == ds]
        for a, v in r["ranks"].items():
            got = sub[sub.Arm == a]["Mean rank"]
            if len(got):
                assert abs(float(got.iloc[0]) - v) < 1e-6, (ds, r["metric"], r["regime"], a)
                n_chk += 1
    print(f"ranks: {n_chk} cells of ranking_e_s1.json agree with table_s1_by_regime.csv")
    dsets = [("Forage", "Forage"), ("WBMD", "WBMD"), ("CIMMYT (held-out check)", "CIMMYT")]
    # detection ranks come from E-D1 (gauss, swap, drift only; no zero-valued view), never from the E-S1 detection blocks
    d1 = json.loads((V5 / "e_d1/ranking_e_d1.json").read_text())
    d1_key = {"Forage": "forage-grasses-drought", "WBMD": "wheat-breeding-multimodal", "CIMMYT (held-out check)": "cimmyt-wheat-genomics-phenomics"}
    d1_rank = {(d1_key_inv, r["regime"]): r["ranks"] for r in d1 if r["scope"] == "per dataset"
               for d1_key_inv in [k for k, v in d1_key.items() if v == r["dataset"]]}
    regs = ["clean", "aug", "aug_ln20", "aug_ln40"]
    reg_lab = {"clean": "clean", "aug": "aug", "aug_ln20": "aug+20%", "aug_ln40": "aug+40%"}
    meas = [("bacc", "balanced accuracy"), ("nll", "NLL"), ("detect_auroc", "detection AUROC")]
    arms = list(t.Arm.unique())
    mean_all = {a: np.nanmean(t[t.Arm == a]["Mean rank"]) for a in arms}
    arms = ["rgate10"] + sorted([a for a in arms if a != "rgate10"], key=lambda a: mean_all[a])
    style(W_TXT, 1.18)
    fig = plt.figure()
    gs = fig.add_gridspec(3, 1, hspace=0.34, left=0.2, right=0.995, top=0.95, bottom=0.13)
    cmap = plt.get_cmap("Blues_r").copy()
    cmap.set_bad("#d9d9d9")
    norm = plt.Normalize(1, 10)
    for gi, (m, mlab) in enumerate(meas):
        ax = fig.add_subplot(gs[gi, 0])
        grid = np.full((len(arms), 12), np.nan)
        for di, (dkey, _) in enumerate(dsets):
            for ri, rg in enumerate(regs):
                if m == "detect_auroc":
                    sub = pd.Series(d1_rank[(dkey, rg)])
                else:
                    sub = t[(t.Dataset == dkey) & (t.Measure == m) & (t.Regime == rg)].set_index("Arm")["Mean rank"]
                for ai, a in enumerate(arms):
                    if a in sub.index:
                        grid[ai, di * 4 + ri] = sub[a]
        ax.imshow(np.ma.masked_invalid(grid), cmap=cmap, norm=norm, aspect="auto", interpolation="nearest")
        for ai in range(len(arms)):
            for ci in range(grid.shape[1]):
                v = grid[ai, ci]
                if np.isnan(v):
                    ax.text(ci, ai, "n/a", ha="center", va="center", fontsize=plt.rcParams["xtick.labelsize"] - 0.5,
                            family="Liberation Sans Narrow", color="#555555", style="italic")
                    continue
                ax.text(ci, ai, f"{v:.1f}", ha="center", va="center", fontsize=plt.rcParams["xtick.labelsize"],
                        family="Liberation Sans Narrow", color="white" if norm(v) < 0.5 else "black")
        # blank separators and the held-out marker
        for ci in (3.5, 7.5):
            ax.axvline(ci, color="white", lw=2.5, zorder=3)
        ax.add_patch(Rectangle((-0.5, -0.5), grid.shape[1], 1, fill=False, ec=RED, lw=1.1, zorder=4, clip_on=False))
        ax.set_xticks([di * 4 + ri for di in range(3) for ri in range(4)],
                      [reg_lab[rg] if gi == len(meas) - 1 else "" for _ in range(3) for rg in regs], rotation=90,
                      fontsize=plt.rcParams["xtick.labelsize"])
        ax.tick_params(axis="x", length=0, pad=1.5)
        ax.set_yticks(range(len(arms)), [NAME[a] for a in arms])
        ax.tick_params(axis="y", length=0, pad=2)
        if True:
            lab = ax.get_yticklabels()[0]
            lab.set_color(RED)
            lab.set_fontweight("bold")
        for sp in ax.spines.values():
            sp.set_visible(False)
        header(ax, mlab, y=1.11)
        for di, (_, dl) in enumerate(dsets):
            ax.annotate(dl, xy=((di * 4 + 2.0) / grid.shape[1], 1.015), xycoords="axes fraction", ha="center", va="bottom",
                        fontsize=plt.rcParams["xtick.labelsize"], style="normal")
    text_under_axes(fig, [ax], "Cell: mean Friedman rank within dataset and training regime (1 = best); n/a: no per-view score.\n"
                    "Detection: Gaussian noise, swap and drift blocks only.", gap=0.02)
    save(fig, "rd-ranks", W_TXT, "results_real_v5/e_s1/table_s1_by_regime.csv, results_real_v5/e_s1/ranking_e_s1.json",
         "restructure/poc/results_real_v5/e_s1/summary.json")


# ------------------------------------------------------------------------------------------------ 2. rd-detection
D1_NAME = {"rgate10 failure channel": "rgate10", "TMC": "tmc", "QMF": "qmf", "PDF": "pdf", "gate": "gate",
           "mgcecdl": "mgcecdl", "consensus_mreg": "consensus_mreg"}
DET_ARMS = ["rgate10", "tmc", "qmf", "pdf", "gate", "mgcecdl", "consensus_mreg", "energy-only", "agreement-only", "poe_agree",
            "sensor-check"]


def fig_detection():
    d1 = pd.read_csv(V5 / "e_d1/table_d1.csv")
    d1 = d1[(d1.Regime == "aug") & d1.Arm.isin(D1_NAME)].assign(arm=lambda d: d.Arm.map(D1_NAME))
    a1 = pd.read_csv(V5 / "e_a1/table_a1.csv")
    a1 = a1[a1.Arm.isin(DET_ARMS) & ~a1.Arm.isin(["rgate10"])].rename(columns={"Arm": "arm"})
    d1 = d1.rename(columns={"Detection AUROC mean": "mean", "sd": "sd"})
    a1 = a1.rename(columns={"Detection AUROC mean": "mean"})
    both = pd.concat([d1[["arm", "Dataset", "Condition", "mean", "sd", "n"]], a1[["arm", "Dataset", "Condition", "mean", "sd", "n"]]])
    assert (both.n == 25).all()
    slots = [("gauss", "1", 0.0), ("swap", "1", 1.0), ("drift", "1", 2.0), ("gauss", "H", 3.45), ("drift", "H", 4.45)]
    style(W_TXT, 0.62)
    fig, axes = plt.subplots(3, 1, sharex=True, gridspec_kw={"hspace": 0.3, "left": 0.085, "right": 0.995, "top": 0.93, "bottom": 0.2})
    n = len(DET_ARMS)
    span = 0.8
    offs = (np.arange(n) - (n - 1) / 2) * span / n
    for ax, ds in zip(axes, DS):
        for kind, k, x in slots:
            cond = f"{kind}1" if k == "1" else f"{kind}{HALF[ds]}"
            sub = both[(both.Dataset == ds) & (both.Condition == cond)].set_index("arm")
            missing = [a for a in DET_ARMS if a not in sub.index]
            assert not missing, f"{ds} {cond}: in the legend and not in the data: {missing}"
            for i, a in enumerate(DET_ARMS):
                m, c = ARM[a]
                big = a == "rgate10"
                ax.errorbar(x + offs[i], sub.loc[a, "mean"], yerr=sub.loc[a, "sd"], color=c, lw=0.55, capsize=0, fmt="none", zorder=2)
                ax.plot(x + offs[i], sub.loc[a, "mean"], marker=m, ms=3.6 if big else 2.6, color=c, mec="white" if big else c, mew=0.25,
                        ls="none", zorder=4 if big else 3)
        ax.axvline(2.725, color="0.8", lw=0.6)
        ax.set_ylim(28, 106)
        ax.set_yticks([50, 100])
        ax.axhline(50, color="0.85", lw=0.5, zorder=0)
        ax.set_ylabel(f"{DSK[ds]}\nAUROC (%)", labelpad=2)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[-1].set_xlim(-0.55, 5.0)
    axes[-1].set_xticks([s[2] for s in slots], [s[0] for s in slots])
    header(axes[0], "one view corrupted", y=1.0)
    axes[0].texts[-1].set_position((0.30, 1.0))
    axes[0].annotate("half of the views corrupted", xy=(3.95, 1.0), xycoords=("data", "axes fraction"), ha="center", va="bottom",
                     fontsize=plt.rcParams["xtick.labelsize"])
    handles = [mk(a, ms=4.2 if a == "rgate10" else 3.4) for a in DET_ARMS]
    leg = legend_under(fig, axes[-1], handles, [NAME[a] for a in DET_ARMS], 4)
    note_under(fig, leg, "Dot: mean over 25 pairs, bar: ±1 SD. Dropout and natural are not shown:\nthe zero check alone reaches them.")
    save(fig, "rd-detection-v5", W_TXT, "results_real_v5/e_d1/table_d1.csv (aug regime); results_real_v5/e_a1/table_a1.csv",
         "restructure/poc/results_real_v5/e_d1/summary.json, restructure/poc/results_real_v5/e_a1/summary.json")


# ------------------------------------------------------------------------------------------------ 3. rd-relevance
REL4 = ["rgate10", "tmc", "qmf", "pdf"]
PUB = ["tmc", "qmf", "pdf"]
REL_OWN = ["mgcecdl", "gate"]                  # methods close to RGMVF, read on their own networks
RELARMS = ["loo", "rgate10", "fw"] + PUB + REL_OWN   # the leave-one-out arm first and drawn largest; the others are comparators
REL_LABEL = {"loo": "RGMVF leave-one-out score (ours)", "rgate10": "Relevance weight (comparator)", "fw": "Fusion weight $w_m$",
             "tmc": "TMC", "qmf": "QMF", "pdf": "PDF", "mgcecdl": "M-GCECDL", "gate": "gate"}
R2A = V5 / "e_r2/table_r2a.csv"                  # E-R2: the fusion-weight ranking of the same RGMVF networks
R3A = V5 / "e_r3/table_r3a.csv"                  # faithfulness of every relevance arm (leave-one-out, head, relevance, converged)
R1_LOO_DIR = V5 / "e_r1_loo/run"                 # E-R1 rerun with the leave-one-out score


def load_loo_arm():
    """Mean and SD over the 25 pairs of the leave-one-out arm, per dataset (table_r3a.csv); stability has no SD."""
    t = pd.read_csv(R3A)
    t = t[t.arm == "leave-one-out"].set_index("dataset")
    assert set(DS) <= set(t.index), "table_r3a.csv has no leave-one-out row for every dataset"
    return {ds: {"shapley_spearman": (float(t.loc[ds, "shapley_spearman_mean"]), float(t.loc[ds, "shapley_spearman_std"])),
                 "deletion_gap": (float(t.loc[ds, "deletion_gap_mean"]), float(t.loc[ds, "deletion_gap_std"])),
                 "stability": (float(t.loc[ds, "stability"]), None)} for ds in DS}


def load_r1_loo():
    """E-R1 cells of the thermal leave-one-out score, its mixed-model date slope and Page's trend test."""
    cells = pd.read_csv(R1_LOO_DIR / "fig_r1_cells.csv")
    mm = json.loads((R1_LOO_DIR / "mixed_model.json").read_text())["date_order"]
    page = json.loads((R1_LOO_DIR / "summary.json").read_text())["page"]
    return cells, mm, page


def relevance_top():
    """Faithfulness values exactly as the old rd-relevance computed them (rd_contrib_plots.relevance_figure)."""
    main = pd.concat([pd.read_csv(V4 / "main_metrics.csv"), pd.read_csv(REAL / "main_metrics.csv")])
    main = main[main.regime == "aug"]
    rep = (REAL / "REPORT_rgate10.md").read_text()
    sec = rep[rep.index("## E. Explanation"):]
    sec = sec[: sec.index("\n## ", 5)] if "\n## " in sec[5:] else sec
    stab = {}
    for m in re.finditer(r"\| \('([^']+)', '([^']+)'\)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|\s*([-\w.]+)\s*\|", sec):
        stab[(m.group(1), m.group(2))] = float(m.group(7))
    pdel = {}
    for m in re.finditer(r"- (\S+) deletion gap rgate10 - (\w+): (-?[\d.]+), p ([\d.e-]+)", sec):
        pdel[(m.group(1), m.group(2))] = (float(m.group(3)), float(m.group(4)))
    rel = main[(main.condition == "clean") & main.metric.isin(["rel_shapley_spearman", "rel_deletion_gap"]) & main.arm.isin(REL4 + REL_OWN)]
    g = rel.groupby(["metric", "dataset", "arm"]).value.agg(["mean", "std", "count"])
    out = {}
    for ds in DS:
        out[ds] = {"above": all(pdel[(ds, a)][0] > 0 and pdel[(ds, a)][1] < 0.05 for a in PUB)}
        for a in REL4 + REL_OWN:
            sp, dg = g.loc[("rel_shapley_spearman", ds, a)], g.loc[("rel_deletion_gap", ds, a)]
            assert sp["count"] == 25 and dg["count"] == 25
            out[ds][a] = {"shapley_spearman": (float(sp["mean"]), float(sp["std"])), "deletion_gap": (float(dg["mean"]), float(dg["std"])),
                          "stability": (stab[(ds, a)], None)}
    return out


def load_fw_arm():
    """E-R2 fusion-weight ranking of the RGMVF networks (table_r2a.csv): mean and SD over the 25 pairs."""
    t = pd.read_csv(R2A)
    t = t[t.arm == "fusion-weight relevance"].set_index("dataset")
    assert set(DS) <= set(t.index) and (t.deletion_gap_count == 25).all()
    return {ds: {"shapley_spearman": (float(t.loc[ds, "shapley_spearman_mean"]), float(t.loc[ds, "shapley_spearman_std"])),
                 "deletion_gap": (float(t.loc[ds, "deletion_gap_mean"]), float(t.loc[ds, "deletion_gap_std"])),
                 "stability": (float(t.loc[ds, "stability"]), None)} for ds in DS}


def fig_relevance():
    top = relevance_top()
    for ds, v in load_loo_arm().items():
        top[ds]["loo"] = v
    for ds, v in load_fw_arm().items():
        top[ds]["fw"] = v
    cells, mm, page = load_r1_loo()
    z = (mm["ci_high"] - mm["ci_low"]) / (2 * mm["se"])
    assert abs(z - 1.96) < 0.01, f"CI is not a 95% Wald interval (z={z:.3f})"
    style(W_TXT, 0.9)
    fig = plt.figure()
    gs = fig.add_gridspec(3, 3, hspace=0.9, wspace=0.32, left=0.21, right=0.98, top=0.92, bottom=0.02, height_ratios=[1.75, 1, 0.75])
    panels = [("shapley_spearman", "Shapley agreement\n(Spearman)", (-0.05, 0.75)), ("deletion_gap", "deletion gap\n(points)", (-2, 32)),
              ("stability", "stability\nacross seeds", (0, 1.0))]
    ylab = [DSK[ds] for ds in DS]
    slot, first = 0.115, None
    for key, label, xl in panels:
        spec = gs[0, panels.index((key, label, xl))]
        ax = fig.add_subplot(spec) if first is None else fig.add_subplot(spec, sharey=first)
        first = first or ax
        for gi, ds in enumerate(DS):
            yg = len(DS) - 1 - gi
            for ai, a in enumerate(RELARMS):
                mu, sd = top[ds][a][key]
                yp = yg + ((len(RELARMS) - 1) / 2 - ai) * slot
                m, c = ARM["rgate10"] if a == "fw" else ARM[a]
                big = a == "loo"
                if a == "rgate10":
                    c = "#e8a0a3"                  # the solved weight is a comparator now: same family, lighter
                if a == "fw":
                    m, c = "P", "#7a1a1e"          # the fusion weight of the same networks: same family, darker
                if sd is not None:
                    ax.plot([mu - sd, mu + sd], [yp, yp], color=c, lw=0.8 if big else 0.5, alpha=1 if big else 0.6, zorder=2)
                ax.plot(mu, yp, marker=m, ms=4.2 if big else 3.0, color=c, mec="white" if big else c, mew=0.3, ls="none", zorder=3)
                if a == "rgate10" and key == "deletion_gap" and top[ds]["above"]:
                    ax.annotate("*", xy=(mu, yp), xytext=(8, -1), textcoords="offset points", ha="center", va="center",
                                fontsize=plt.rcParams["axes.labelsize"] + 1, fontweight="bold", color="#c0505b")
        for yv in (0.5, 1.5):
            ax.axhline(yv, color="0.88", lw=0.6, zorder=0)
        ax.set_ylim(-0.5, 2.5)
        ax.set_yticks([2, 1, 0], ylab)
        ax.tick_params(axis="y", length=0)
        if ax is not first:
            ax.tick_params(labelleft=False)
        ax.set_xlim(*xl)
        ax.set_xticks({"shapley_spearman": [0, 0.5], "deletion_gap": [0, 10, 20, 30], "stability": [0, 0.5, 1]}[key])
        header(ax, label)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    # bottom: E-R1, genotype-aggregated thermal-view relevance by date, ordered by soil-water deficit
    axb = fig.add_subplot(gs[1, :])
    plt.rcParams.update({"boxplot.flierprops.marker": ".", "boxplot.flierprops.markersize": 2.2, "boxplot.flierprops.markeredgewidth": 0.0,
                         "boxplot.medianprops.color": "black"})
    order = cells.sort_values("date_order").drop_duplicates("date")["date"].tolist()
    data = {d: cells[cells.date == d].w.to_numpy().tolist() for d in order}
    kit.distribution_plot(axb, data, kind="box")
    axb.set_xlabel("date, ordered by increasing soil-water deficit")
    axb.set_ylabel("thermal $\\Delta$")
    for sp in ("top", "right"):
        axb.spines[sp].set_visible(False)
    for patch in axb.patches:
        patch.set_facecolor("0.82")
    header(axb, f"Forage, genotype-level. Page's trend test: p = {sci(page['p_one_sided'])} ({page['n_genotypes']} genotypes);\n"
                f"mixed-model slope {mm['estimate']:.3f} per date, 95% CI [{mm['ci_low']:.3f}, {mm['ci_high']:.3f}]")
    axl = fig.add_subplot(gs[2, :])
    axl.axis("off")
    handles = [mk("rgate10" if a == "fw" else a, ms=4.2 if a == "loo" else 3.4) for a in RELARMS]
    handles[RELARMS.index("fw")].set_marker("P")
    handles[RELARMS.index("fw")].set_color("#7a1a1e")
    handles[RELARMS.index("fw")].set_markerfacecolor("#7a1a1e")
    handles[RELARMS.index("rgate10")].set_color("#e8a0a3")
    handles[RELARMS.index("rgate10")].set_markerfacecolor("#e8a0a3")
    handles += [Line2D([], [], marker=r"$*$", color="#c0505b", ls="none", ms=6)]
    labels = [REL_LABEL[a] for a in RELARMS] + ["relevance-weight gap above TMC, QMF, PDF (p < 0.05)"]
    axl.legend(handles, labels, loc="upper center", frameon=False, handletextpad=0.3, borderpad=0.0, bbox_to_anchor=(0.4, 1.0),
               labelspacing=0.35, ncol=2, columnspacing=0.9)
    axl.annotate("top: bars ±1 SD over 25 pairs; stability has one value per arm", xy=(0.4, -0.55), xycoords="axes fraction",
                 ha="center", va="top", fontsize=plt.rcParams["xtick.labelsize"])
    save(fig, "rd-relevance-v5", W_TXT,
         "results_real/main_metrics.csv, results_real/REPORT_rgate10.md, results_real_v4/main_metrics.csv (top); "
         "results_real_v5/e_r3/table_r3a.csv (leave-one-out arm, top); results_real_v5/e_r2/table_r2a.csv (fusion weight, top); "
         "results_real_v5/e_r1_loo/run/fig_r1_cells.csv, results_real_v5/e_r1_loo/run/mixed_model.json, results_real_v5/e_r1_loo/run/summary.json (bottom)",
         "restructure/poc/results_real_v5/e_r1_loo/run/summary.json")


# ------------------------------------------------------------------------------------------------ 4. rd-ablation
ABL = ["rgate10", "keep-gate-only", "conflict-factor-only", "poe_agree"]


def fig_ablation():
    a2 = pd.read_csv(V5 / "e_a1/table_a2.csv")
    a2 = a2[a2.Arm.isin(ABL)]
    # table_a2 holds one mean and sd per test condition; the error bar below is the sd over the 25 pairs of the
    # condition-averaged score, recomputed from the raw rows the table was built from (ablation_metrics.csv).
    raw = pd.read_csv(V5 / "ablation_metrics.csv")
    raw = raw[(raw.metric == "bacc") & raw.arm.isin(ABL) & (raw.regime == "aug")]
    conds = sorted(a2.Condition.unique())
    assert set(raw.condition) >= set(conds)
    raw = raw[raw.condition.isin(conds)]
    per_pair = raw.groupby(["dataset", "arm", "seed", "fold"]).value.mean().reset_index()
    stat = per_pair.groupby(["dataset", "arm"]).value.agg(["mean", "std", "count"])
    tab = a2.groupby(["Dataset", "Arm"])["Balanced accuracy mean"].mean()
    assert (stat["count"] == 25).all()
    for (ds, a), r in stat.iterrows():
        assert abs(r["mean"] - tab[(ds, a)]) < 1e-6, (ds, a, r["mean"], tab[(ds, a)])  # same mean as table_a2 over its conditions
    style(W_COL, 0.62)
    fig, ax = plt.subplots(gridspec_kw={"left": 0.17, "right": 0.99, "top": 0.97, "bottom": 0.3})
    n = len(ABL)
    offs = (np.arange(n) - (n - 1) / 2) * 0.17
    for gi, ds in enumerate(DS):
        for i, a in enumerate(ABL):
            r = stat.loc[(ds, a)]
            m, c = ARM[a]
            ax.errorbar(gi + offs[i], r["mean"], yerr=r["std"], color=c, lw=0.7, capsize=1.5, capthick=0.6, fmt="none", zorder=2)
            ax.plot(gi + offs[i], r["mean"], marker=m, ms=4.4 if a == "rgate10" else 3.4, color=c, mec="white" if a == "rgate10" else c, mew=0.3,
                    ls="none", zorder=3)
    ax.set_xticks(range(3), [DSK[ds] for ds in DS])
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylabel("balanced accuracy (%)")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.yaxis.grid(True, color="0.9", lw=0.5)
    ax.set_axisbelow(True)
    leg = legend_under(fig, ax, [mk(a, ms=4.2 if a == "rgate10" else 3.4) for a in ABL], [NAME[a] for a in ABL], 2, gap=0.04)
    note_under(fig, leg, "Mean over the test conditions;\nbar: ±1 SD over 25 pairs.")
    save(fig, "rd-ablation", W_COL, "results_real_v5/e_a1/table_a2.csv; results_real_v5/ablation_metrics.csv (error bars)",
         "restructure/poc/results_real_v5/e_a1/summary.json")


# ------------------------------------------------------------------------------------------------ 5. rd-view-reliability-col
KINDS = ["gauss", "dropout", "drift", "swap"]
MISSING_PENALTY = None  # read from models.py below


def missing_penalty():
    m = re.search(r"^MISSING_PENALTY\s*=\s*([\d.]+)", (HERE / "models.py").read_text(), re.M)
    return float(m.group(1))


def failure_samples(slug, arm):
    s = {"intact": []} | {k: [] for k in KINDS}
    for f in range(5):
        d = dict(np.load(ILLUS / f"{slug}|{arm}|{f}.npz"))
        for key in d:
            if not key.endswith("|mask") or key.startswith("clean"):
                continue
            cond = key.split("|")[0]
            kind = cond.rstrip("0123456789")
            m, rel = d[key].astype(bool), d[f"{cond}|rel"]
            s["intact"].append(rel[~m])
            s[kind].append(rel[m])
    return {k: np.concatenate(v) for k, v in s.items()}


def fig_reliability():
    floor = -missing_penalty()
    style(W_COL, 1.0)
    plt.rcParams.update({"boxplot.flierprops.marker": ".", "boxplot.flierprops.markersize": 1.2, "boxplot.flierprops.markeredgewidth": 0.0,
                         "boxplot.medianprops.color": "black"})
    fig, axes = plt.subplots(3, 2, sharex=True, gridspec_kw={"hspace": 0.16, "wspace": 0.42, "left": 0.2, "right": 0.99, "top": 0.93, "bottom": 0.17})
    slugs = [("forage-grasses-drought", "Forage"), ("wheat-breeding-multimodal", "WBMD"), ("cimmyt-wheat-genomics-phenomics", "CIMMYT")]
    n_below = {}
    for r, (slug, name) in enumerate(slugs):
        for c, arm in enumerate(("rgate10", "tmc")):
            ax = axes[r, c]
            s = failure_samples(slug, arm)
            kit.distribution_plot(ax, {k: v.tolist() for k, v in s.items()}, kind="box")
            for patch in ax.patches:
                patch.set_facecolor("0.82")
            if arm == "rgate10":
                ax.set_yscale("symlog", linthresh=5, linscale=1.0)
                ax.axhline(floor, color="0.4", ls="--", lw=0.6)
                ax.set_ylim(min(v.min() for v in s.values()) * 1.6, 3)
                ax.set_yticks([0, -5, floor, -150] if r != 2 or True else [0, -5, floor])
                ax.set_yticklabels(["0", f"{MINUS}5", f"{MINUS}{int(-floor)}", f"{MINUS}150"])
                ax.minorticks_off()
                n_below[slug] = int(sum((v < -5).sum() for v in s.values()))
            else:
                ax.set_ylim(-0.04, 1.04)
            ax.set_ylabel(f"{name}\nreliability score" if c == 0 else "belief", labelpad=1)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            if r == 0:
                header(ax, "RGMVF (ours) score" if c == 0 else "TMC belief", y=1.03)
    for ax in axes[-1]:
        ax.tick_params(axis="x", labelrotation=45)
        for t in ax.get_xticklabels():
            t.set_ha("right")
            t.set_rotation_mode("anchor")
    text_under_axes(fig, list(axes[-1]), f"Dashed: floor {MINUS}{int(-floor)}, the score of an all-zero view.\n"
                    f"Axis linear in [{MINUS}5, 5], logarithmic beyond.", gap=0.02)
    save(fig, "rd-view-reliability-col", W_COL, "results_illus_v03/<dataset>|rgate10|<fold>.npz and <dataset>|tmc|<fold>.npz (rel, mask)",
         "restructure/poc/models.py (MISSING_PENALTY)")


# ------------------------------------------------------------------------------------------------ 6. rd-graded-col
GR_ARMS = ["oracle", "bayes", "poe_agree", "rgate10", "rgate9_vdrop", "late_avg", "consensus_mreg", "gate", "tmc", "qmf"]
GR_LAB = {**NAME, "rgate9_vdrop": "RGMVF w/o reliability ch."}


def fig_graded():
    gr = pd.read_csv(SYN / "graded.csv")
    wl = pd.read_csv(SYN / "graded_wilcoxon.csv")
    stat = gr.groupby(["arm", "metric"]).value.agg(["mean", "std", "count"])
    metrics = [("bacc", "balanced\naccuracy (%)"), ("auroc_bad", "AUROC (%), failed and\nconflicting views"),
               ("auroc_noise", "AUROC (%),\nfailed views"), ("auroc_mislead", "AUROC (%),\nconflicting views")]
    style(W_COL, 1.15)
    fig, axes = plt.subplots(2, 2, gridspec_kw={"hspace": 0.5, "wspace": 0.28, "left": 0.3, "right": 0.95, "top": 0.9, "bottom": 0.2})
    ypos = {a: len(GR_ARMS) - 1 - i for i, a in enumerate(GR_ARMS)}
    lim = {"bacc": (65, 92), "auroc_bad": (45, 100), "auroc_noise": (40, 105), "auroc_mislead": (45, 85)}
    hollow = {"oracle", "bayes", "rgate9_vdrop"}
    for ax, (m, label) in zip(axes.ravel(), metrics):
        for a in GR_ARMS:
            if (a, m) not in stat.index:
                continue
            r = stat.loc[(a, m)]
            assert r["count"] == 20
            mkr, col = ARM[a]
            ax.plot([r["mean"] - r["std"]] * 1 + [r["mean"] + r["std"]], [ypos[a]] * 2, color=col, lw=0.8 if a == "rgate10" else 0.55, zorder=2)
            ax.plot(r["mean"], ypos[a], marker=mkr, ms=4.0 if a == "rgate10" else 3.2, color=col, mfc="white" if a in hollow else col, mew=0.8,
                    ls="none", zorder=3)
            if a != "rgate10":
                row = wl[(wl.metric == m) & (wl.arm == a)].iloc[0]
                mark = ("+" if row.mean_diff < 0 else MINUS) if row.p_holm < 0.05 else "="
                ax.annotate(mark, xy=(1.0, ypos[a]), xycoords=("axes fraction", "data"), xytext=(2, 0), textcoords="offset points",
                            ha="left", va="center", fontsize=plt.rcParams["axes.labelsize"])
        ax.axhspan(ypos["rgate10"] - 0.5, ypos["rgate10"] + 0.5, color=RED, alpha=0.08, lw=0, zorder=0)
        ax.set_xlim(*lim[m])
        ax.set_ylim(-0.6, len(GR_ARMS) - 0.4)
        ax.set_yticks([ypos[a] for a in GR_ARMS], [GR_LAB[a] if ax in axes[:, 0] else "" for a in GR_ARMS])
        ax.tick_params(axis="y", length=0, pad=2)
        ax.tick_params(axis="x", pad=1.5)
        header(ax, label)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    fig.canvas.draw()
    fig.text(0.5, 0.0, "Dot: mean, bar: ±1 SD over 20 seeds. Mark against RGMVF\nafter Holm: + above, " + MINUS + " below, = not separated.",
             ha="center", va="bottom", fontsize=plt.rcParams["xtick.labelsize"])
    save(fig, "rd-graded-col", W_COL, "results_synth_s20/graded.csv, graded_wilcoxon.csv", "restructure/poc/results_synth_s20/graded_summary.md")


# ------------------------------------------------------------------------------------------------ 7. rd-shift
SHIFT_UNITS = {"cimmyt-wheat-genomics-phenomics": "sections", "forage-grasses-drought": "dates", "wheat-breeding-multimodal": "sites"}


def fig_shift():
    """Shift test on held-out units: RGMVF minus the best other arm, corrected 95 % CI (Nadeau and Bengio), aug regime."""
    from scipy import stats
    sh = pd.concat([pd.read_csv(V4 / "shift.csv"), pd.read_csv(REAL / "shift.csv")], ignore_index=True)
    b = sh[sh.metric == "bacc"]
    order = ["forage-grasses-drought", "wheat-breeding-multimodal", "cimmyt-wheat-genomics-phenomics"]
    rows = {}
    for ds in order:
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
        rows[ds] = dict(best=best, m=m, lo=m - half, hi=m + half, p=2 * stats.t.sf(abs(m / se), J - 1),
                        units=int(g.unit.nunique()), rg=x.mean(), bo=y.mean())
    style(W_COL, 0.42)
    fig, ax = plt.subplots()
    for i, ds in enumerate(order):
        r, yy = rows[ds], len(order) - 1 - i
        ax.plot([r["lo"], r["hi"]], [yy, yy], color=RED, lw=1.0, zorder=2)
        ax.plot(r["m"], yy, marker="D", ms=4.0, color=RED, mec="white", mew=0.3, ls="none", zorder=3)
        ax.annotate(f"{r['m']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}], p = {r['p']:.2f}".replace("-", MINUS),
                    xy=(0, yy), xytext=(0, 4.5), textcoords="offset points", ha="center", va="bottom",
                    fontsize=plt.rcParams["xtick.labelsize"], zorder=4,
                    bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"))
    ax.axvline(0, color=BLACK, lw=0.7, ls="--", zorder=1)
    ax.set_yticks([len(order) - 1 - i for i in range(len(order))],
                  [f"{DSK[ds]}, {rows[ds]['units']} {SHIFT_UNITS[ds]}\nvs {NAME[rows[ds]['best']]}" for ds in order])
    ax.tick_params(axis="y", length=0, pad=2)
    ax.set_ylim(-0.5, len(order) - 0.2)
    ax.set_xlim(-22, 22)
    ax.set_xlabel("balanced-accuracy difference (points)")
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    summary = {ds: {k: (float(v) if not isinstance(v, str) else v) for k, v in r.items()} for ds, r in rows.items()}
    save(fig, "rd-shift-col", W_COL, "results_real_v4/shift.csv, results_real/shift.csv", summary)
    return summary


FIGS_ALL = {"ranks": fig_ranks, "detection": fig_detection, "relevance": fig_relevance, "ablation": fig_ablation,
            "reliability": fig_reliability, "graded": fig_graded, "shift": fig_shift}

if __name__ == "__main__":
    for name in (sys.argv[1:] or FIGS_ALL):
        FIGS_ALL[name]()
