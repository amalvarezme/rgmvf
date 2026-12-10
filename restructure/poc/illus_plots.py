"""Figures of the illustrative run I1 (protocol v03, Section 9), drawn from results_illus_v03 with the kit helpers.

  python illus_plots.py [--res results_illus_v03]

Writes <res>/figures/{I-b,C,I-d1,I-d2,I-d3}.pdf (+ .png previews) and <res>/figures/summary.json with the numbers each
figure shows. Every pooled quantity uses all out-of-fold test samples; no example is chosen by its error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve  # noqa: E402

KIT = Path(__file__).resolve().parents[2] / "skills/experimental-implementation/assets/kit"
sys.path.insert(0, str(KIT))
import ps_figures as kit  # noqa: E402

BODY_PT, TEXT_WIDTH_PT = 11.0, 453.54
DATASETS = {"forage-grasses-drought": "Forage grasses", "wheat-breeding-multimodal": "Wheat breeding multimodal",
            "cimmyt-wheat-genomics-phenomics": "CIMMYT yield trial"}
ARMS = {"rgate10": "proposed", "late_avg": "late_avg", "gate": "gate", "tmc": "TMC"}
TERMS = {"fused_nll": "fused NLL", "probe_nll": "probe NLL (sum)", "gate_bce": "gate BCE", "conflict_kl": "conflict KL",
         "vdrop_nll": "view-dropout NLL", "total": "total"}
KINDS = ["gauss", "dropout", "drift", "swap"]
QUALITY = {0: "good", 1: "medium", 2: "BAD\nnoise", 3: "BAD\nmisleading"}
FLOOR = -5.0  # rgate10 scores an all-zero view -50; drawn at this floor
SCORE_LABEL = "reliability score"
ROW_LABEL = {"wheat-breeding-multimodal": "Wheat multimodal"}  # short row label for the tall I-d2 panels


def small_fliers():
    plt.rcParams.update({"boxplot.flierprops.marker": ".", "boxplot.flierprops.markersize": 1.5,
                         "boxplot.flierprops.markeredgewidth": 0.0,
                         "boxplot.medianprops.color": "black"})


def header(ax, text):
    """Panel name above the axes, outside the data area (not an axes title)."""
    ax.annotate(text, xy=(0.5, 1.02), xycoords="axes fraction", ha="center", va="bottom", fontsize=plt.rcParams["xtick.labelsize"])


def save_fit(fig, path, tol_pt=0.15):
    """Save through the kit at exactly the printed width: the tight crop removes margins, so the canvas width is
    adjusted until the cropped PDF is TEXT_WIDTH_PT wide (inclusion scale 1.0, every text role keeps its kit size)."""
    for _ in range(6):
        bb = fig.get_tightbbox(fig.canvas.get_renderer())
        got = (bb.width + 2 * kit.PAD_INCHES) * 72.0  # PDF points, the unit `place` compares with \\textwidth
        if abs(got - TEXT_WIDTH_PT) < tol_pt:
            break
        fig.set_size_inches(fig.get_figwidth() + (TEXT_WIDTH_PT - got) / 72.0, fig.get_figheight())
    kit.save_figure(fig, path, png_preview=True)


def recolour_cells(ax, k):
    """Cell annotations readable on viridis: white on the dark half of the colour scale, black on the bright half
    (the kit's rule is reversed for viridis); 4x4 matrices use the tick font so neighbouring values stay apart."""
    norm = ax.images[0].norm
    for t in ax.texts:
        v = float(t.get_text())
        t.set_color("white" if norm(v) < 0.5 else "black")
        if k >= 4:
            t.set_fontsize(plt.rcParams["xtick.labelsize"])


def load(res: Path, slug: str, arm: str):
    return [dict(np.load(res / f"{slug}|{arm}|{f}.npz")) for f in range(5)]


def pooled(folds, key):
    return np.concatenate([d[key] for d in folds])


def mean_sd(h: pd.DataFrame, col: str, min_folds: int = 3):
    piv = h.pivot(index="epoch", columns="fold", values=col)
    piv = piv[piv.notna().sum(1) >= min_folds]
    return list(piv.index), piv.mean(1).tolist(), piv.std(1).fillna(0).tolist()


def fig_terms(hist, out, summary):
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.62)
    fig, axes = plt.subplots(2, 3, sharex="col", sharey="row")
    h = hist[hist.arm == "rgate10"]
    summary["I-b"] = {}
    for c, (slug, name) in enumerate(DATASETS.items()):
        hs = h[h.dataset == slug]
        for r, split in enumerate(("train", "val")):
            ax = axes[r, c]
            series, bands = {}, {}
            for term, label in TERMS.items():
                x, m, s = mean_sd(hs, f"{split}_{term}")
                series[label] = m
                bands[label] = ([a - b for a, b in zip(m, s)], [a + b for a, b in zip(m, s)])
            kit.line_plot(ax, x, series, bands=bands)
            for line in ax.get_lines():
                if line.get_label() == "total":
                    line.set_linestyle("--")
            ax.set_yscale("log")
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
            ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            if ax.get_legend():
                handles, labels = ax.get_legend_handles_labels()
                ax.get_legend().remove()
            ax.set_xlabel("epoch" if r == 1 else "")
            ax.set_ylabel(f"{split} loss" if c == 0 else "")
            if r == 0:
                header(ax, name)
            summary["I-b"][f"{slug}|{split}"] = {lab: [round(v, 4) for v in (series[lab][0], series[lab][-1])]
                                                 for lab in series}
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, borderpad=0, bbox_to_anchor=(0.5, -0.16))
    save_fit(fig, out / "I-b.pdf")
    plt.close(fig)


def fig_convergence(hist, out, summary):
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.32)
    fig, axes = plt.subplots(1, 3)
    summary["C"] = {}
    for ax, (slug, name) in zip(axes, DATASETS.items()):
        series, bands, xs = {}, {}, None
        cut = None
        for arm, label in ARMS.items():
            x, _, _ = mean_sd(hist[(hist.dataset == slug) & (hist.arm == arm)], "val_bacc")
            cut = len(x) if cut is None else min(cut, len(x))
        for arm, label in ARMS.items():
            x, m, s = mean_sd(hist[(hist.dataset == slug) & (hist.arm == arm)], "val_bacc")
            xs = x[:cut]
            series[label] = m[:cut]
            bands[label] = ([a - b for a, b in zip(m[:cut], s[:cut])], [a + b for a, b in zip(m[:cut], s[:cut])])
            summary["C"][f"{slug}|{label}"] = round(max(m), 2)
        kit.line_plot(ax, xs, series, bands=bands)
        handles, labels = ax.get_legend_handles_labels()
        if ax.get_legend():
            ax.get_legend().remove()
        ax.set_xlabel("epoch")
        ax.set_ylabel("val. balanced accuracy (%)" if ax is axes[0] else "")
        header(ax, name)
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, borderpad=0, bbox_to_anchor=(0.5, -0.24))
    save_fit(fig, out / "C.pdf")
    plt.close(fig)


def fig_confusion(res, out, summary):
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.95)
    fig, axes = plt.subplots(3, 3, gridspec_kw={"wspace": 0.55})
    summary["I-d1"] = {}
    for r, (slug, name) in enumerate(DATASETS.items()):
        for c, arm in enumerate(("rgate10", "late_avg")):
            f = load(res, slug, arm)
            y, p = pooled(f, "y"), pooled(f, "clean|p")
            K = p.shape[1]
            cm = confusion_matrix(y, p.argmax(1), labels=list(range(K)))
            kit.confusion_matrix_plot(axes[r, c], cm.tolist(), [f"c{k}" for k in range(K)], normalize=True)
            recolour_cells(axes[r, c], K)
            axes[r, c].set_xlabel(f"predicted ({ARMS[arm]})" if r == 2 else "")
            axes[r, c].set_ylabel(f"{name}\ntrue" if c == 0 else "")
            summary["I-d1"][f"{slug}|{arm}|diag"] = [round(float(v), 3) for v in cm.diagonal() / cm.sum(1)]
        f = load(res, slug, "rgate10")
        y, p = pooled(f, "y"), pooled(f, "clean|p")
        curves = {}
        for k in range(p.shape[1]):
            fpr, tpr, _ = roc_curve(y == k, p[:, k])
            auc = roc_auc_score(y == k, p[:, k])
            curves[f"c{k}"] = (fpr.tolist(), tpr.tolist(), float(auc))
            summary["I-d1"][f"{slug}|rgate10|auc_c{k}"] = round(float(auc), 3)
        kit.roc_plot(axes[r, 2], curves)
        handles, labels = axes[r, 2].get_legend_handles_labels()
        labels = [t.replace(" (AUC = ", "  ").rstrip(")") for t in labels]  # compact: "c0  0.96" under an AUC title
        axes[r, 2].legend(handles, labels, title="AUC", loc="lower right", framealpha=0.9, facecolor="white",
                          edgecolor="none", handlelength=1.2, borderpad=0.3)
        axes[r, 2].set_xlabel("false positive rate" if r == 2 else "")
        axes[r, 2].set_ylabel("true positive rate")
    save_fit(fig, out / "I-d1.pdf")
    plt.close(fig)


def failure_samples(folds, arm):
    """Per-view failure scores of intact views and of corrupted views by kind, pooled over the corrupted test
    conditions and folds."""
    s = {"intact": []} | {k: [] for k in KINDS}
    for d in folds:
        for key in d:
            if not key.endswith("|mask") or key.startswith("clean"):
                continue
            cond = key.split("|")[0]
            kind = cond.rstrip("0123456789")
            m, rel = d[key].astype(bool), d[f"{cond}|rel"]
            s["intact"].append(rel[~m])
            s[kind].append(rel[m])
    s = {k: np.concatenate(v) for k, v in s.items()}
    if arm == "rgate10":
        s = {k: np.maximum(v, FLOOR) for k, v in s.items()}
    return s


def fig_failure_real(res, out, summary):
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.85)
    small_fliers()
    fig, axes = plt.subplots(3, 2)
    summary["I-d2"] = {}
    for r, (slug, name) in enumerate(DATASETS.items()):
        for c, arm in enumerate(("rgate10", "tmc")):
            s = failure_samples(load(res, slug, arm), arm)
            kit.distribution_plot(axes[r, c], {k: v.tolist() for k, v in s.items()}, kind="box")
            axes[r, c].set_ylabel(f"{ROW_LABEL.get(slug, name)}\n{SCORE_LABEL}" if c == 0 else "")
            if arm == "rgate10":
                axes[r, c].axhline(FLOOR, color="0.4", linestyle="--", linewidth=0.6)
                axes[r, c].set_ylim(bottom=FLOOR - 0.35)
            if r == 0:
                header(axes[r, c], f"{ARMS[arm]} ({'failure channel' if arm == 'rgate10' else 'belief, 1 - uncertainty'})")
            for k, v in s.items():
                if k == "intact":
                    continue
                y = np.r_[np.zeros(len(s["intact"])), np.ones(len(v))]
                summary["I-d2"][f"{slug}|{arm}|auroc_{k}"] = round(
                    float(roc_auc_score(y, -np.r_[s["intact"], v])), 3)
            summary["I-d2"][f"{slug}|{arm}|median"] = {k: round(float(np.median(v)), 3) for k, v in s.items()}
    save_fit(fig, out / "I-d2.pdf")
    plt.close(fig)


def fig_failure_graded(res, out, summary):
    kit.apply_style(BODY_PT, 1.0, text_width_pt=TEXT_WIDTH_PT, aspect=0.34)
    small_fliers()
    d = np.load(res / "graded|seed42.npz")
    q = d["quality"]
    fig, axes = plt.subplots(1, 2)
    summary["I-d3"] = {}
    for ax, arm, label in ((axes[0], "rgate10", "proposed method"), (axes[1], "bayes", "Bayes reference")):
        sc = d[arm] if arm == "bayes" else np.maximum(d[arm], FLOOR)
        s = {QUALITY[c]: sc[q == c].tolist() for c in QUALITY}
        kit.distribution_plot(ax, s, kind="box")
        ax.set_ylabel(SCORE_LABEL if ax is axes[0] else "posterior P(good view)")
        header(ax, label)
        summary["I-d3"][arm] = {k: round(float(np.median(v)), 3) for k, v in s.items()}
    save_fit(fig, out / "I-d3.pdf")
    plt.close(fig)


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="results_illus_v03")
    res = Path(ap.parse_args().res)
    out = res / "figures"
    out.mkdir(exist_ok=True)
    hist = pd.read_csv(res / "history.csv")
    summary = {}
    fig_terms(hist, out, summary)
    fig_convergence(hist, out, summary)
    fig_confusion(res, out, summary)
    fig_failure_real(res, out, summary)
    fig_failure_graded(res, out, summary)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: (v if k in ("I-d3", "C") else len(v)) for k, v in summary.items()}, indent=1))


if __name__ == "__main__":
    cli()
