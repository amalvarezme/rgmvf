"""Prepare the CIMMYT 2018 Yield Trial (YT) as one multi-view table, one row per plot.

Source: Togninalli et al. 2023, Dryad doi:10.5061/dryad.kprr4xh5p (CC0), version /api/v2/versions/235830.
Only tabular members were extracted (raw/MANIFEST.json). The Elite Yield Trial (EYT) tables are kept in raw/
for provenance but not prepared: the record has no grain yield for EYT plots.

Views (plot-level values are the median over all orthorectified images that contain the plot):
* ms_early, ms_mid, ms_late: 8 MicaSense traits (BLUE, GREEN, RED, REDEDGE, NIR, NDVI, NDRE, GNDVI) in three
  windows. The three field sections were flown on different dates, so each window takes, per section, the
  flight listed in WINDOWS (all within 4-7 days of each other). The January flight is not used: its plot-level
  table is missing for section 142-320.
* thermal: canopy temperature (median over images) on two flights per section.
* agronomic: days to heading, days to maturity, plant height (ground measurements; recorded for about half of
  the plots, kept as a naturally missing view).
* genomic: the first N_PC principal components of the SNP genotypes of the YT lines (unsupervised, computed on
  the genotypes only; labels are not used).

Targets: grain yield GRYLD (kg/plot) and yield3, its tertile class (0 low, 1 mid, 2 high) with global cut points.
Group for splits: gid (genotype), so a genotype never appears in two folds.
"""
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
raw = here / "raw"
out = here / "prepared"
YT = raw / "YT"
N_PC = 30
BANDS = ["BLUE", "GREEN", "RED", "REDEDGE", "NIR", "NDVI", "NDRE", "GNDVI"]
WINDOWS = {  # window -> section -> flight date used
    "ms_early": {"1-60": "20180302", "61-141": "20180226", "142-320": "20180301"},
    "ms_mid": {"1-60": "20180307", "61-141": "20180305", "142-320": "20180307"},
    "ms_late": {"1-60": "20180319", "61-141": "20180315", "142-320": "20180320"},
}
THERMAL = {"ct1": {"1-60": "20180302", "61-141": "20180308", "142-320": "20180308"},
           "ct2": {"1-60": "20180319", "61-141": "20180318", "142-320": "20180318"}}


def find_one(pattern):
    hits = sorted(YT.glob(pattern))
    if len(hits) != 1:
        raise FileNotFoundError(f"{pattern}: {len(hits)} matches")
    return hits[0]


def multispec(window, plan):
    parts = []
    for section, date in plan.items():
        cols = []
        for band in BANDS:
            f = find_one(f"Plot-level_VI/18MX_YT_{section}_Rededge_{date}/*/{band}_ByPlot.csv")
            d = pd.read_csv(f, usecols=["Plot_ID", "Mean"])
            cols.append(d.groupby("Plot_ID").Mean.median().rename(f"{window}_{band}"))
        parts.append(pd.concat(cols, axis=1))
    return pd.concat(parts)


def thermal(name, plan):
    parts = []
    for section, date in plan.items():
        f = find_one(f"Thermal/*/*/{date}_18MX_YT_{section}_CT_or_by_plot.csv")
        d = pd.read_csv(f, usecols=["Plot_ID", "Median"])
        parts.append(d.groupby("Plot_ID").Median.median().rename(name))
    return pd.concat(parts)


def genomic_pcs(gids):
    """Encode HapMap single-letter calls as alt-allele dosage for the requested gids, filter, and return PCs."""
    f = raw / "Genotypes" / "cimmyt2013_2020-SNPs-1filter-passed.hmp.txt.gz"
    het = set(b"RYSWKM")
    with gzip.open(f, "rb") as fh:
        header = fh.readline().rstrip(b"\n").split(b"\t")
        samples = [h.decode().removeprefix("GID") for h in header[11:]]
        pos = {g: i for i, g in enumerate(samples)}
        keep = [g for g in gids if g in pos]
        idx = np.array([pos[g] for g in keep])
        rows = []
        for line in fh:
            line = line.rstrip(b"\n")
            cut = 0
            for _ in range(11):
                cut = line.index(b"\t", cut) + 1
            alleles = line.split(b"\t", 2)[1]
            calls = np.frombuffer(line[cut:], dtype=np.uint8)[::2]
            if calls.size != len(samples):
                raise ValueError("unexpected HapMap field width")
            c = calls[idx]
            ref, alt = alleles[0], alleles[2]
            dose = np.full(c.size, np.nan, dtype=np.float32)
            dose[c == ref] = 0.0
            dose[c == alt] = 2.0
            dose[np.isin(c, list(het))] = 1.0
            rows.append(dose)
    G = np.vstack(rows).T  # (lines, markers)
    miss = np.isnan(G).mean(0)
    freq = np.nanmean(G, 0) / 2
    maf = np.minimum(freq, 1 - freq)
    ok = (miss <= 0.5) & (maf >= 0.05)
    G = G[:, ok]
    mu = np.nanmean(G, 0)
    G = np.where(np.isnan(G), mu, G) - mu
    G /= G.std(0) + 1e-6
    U, S, _ = np.linalg.svd(G, full_matrices=False)
    pcs = U[:, :N_PC] * S[:N_PC]
    info = {"markers_total": len(rows), "markers_kept": int(ok.sum()), "lines": len(keep),
            "explained_variance_ratio": (S[:N_PC] ** 2 / (S ** 2).sum()).round(4).tolist()}
    return pd.DataFrame(pcs, index=keep, columns=[f"PC{i + 1}" for i in range(N_PC)]), info


def main():
    key = pd.read_csv(YT / "KEY-FILE_18-OBR-YTBW_20190315.csv",
                      usecols=["PlotID", "Path", "gid", "trial", "rep", "plot_no", "col", "row", "GRYLD", "DTHD", "DAYSMT", "PH"])
    key["section"] = key.Path.str.extract(r"18MX_YT_([0-9-]+)_Rededge")[0]
    plots = key.drop_duplicates("PlotID").drop(columns="Path").set_index("PlotID")
    plots = plots[plots.GRYLD.notna()]
    views = {}
    for w, plan in WINDOWS.items():
        m = multispec(w, plan)
        plots = plots.join(m)
        views[w] = list(m.columns)
    for name, plan in THERMAL.items():
        plots = plots.join(thermal(name, plan))
    views["thermal"] = list(THERMAL)
    views["agronomic"] = ["DTHD", "DAYSMT", "PH"]
    gids = sorted(plots.gid.astype(str).unique())
    pcs, ginfo = genomic_pcs(gids)
    plots = plots.join(pcs, on=plots.gid.astype(str))
    views["genomic"] = list(pcs.columns)
    cuts = plots.GRYLD.quantile([1 / 3, 2 / 3]).round(4).tolist()
    plots["yield3"] = np.digitize(plots.GRYLD, cuts).astype(int)
    plots = plots.reset_index().rename(columns={"PlotID": "plot_id"})
    meta = ["plot_id", "gid", "trial", "section", "rep", "plot_no", "col", "row", "GRYLD", "yield3"]
    feats = [c for v in views.values() for c in v]
    plots = plots[meta + [c for c in feats if c not in meta]]
    out.mkdir(exist_ok=True)
    plots.to_csv(out / "cimmyt_yt.csv", index=False)
    spec = {"views": views, "label": "yield3", "label_continuous": "GRYLD", "group": "gid",
            "yield3_cut_points": cuts, "windows": WINDOWS, "thermal_flights": THERMAL, "genomic": ginfo}
    (out / "views.json").write_text(json.dumps(spec, indent=1))
    miss = {v: round(float(plots[c].isna().all(axis=1).mean()), 4) for v, c in views.items()}
    print(json.dumps({"rows": len(plots), "gids": int(plots.gid.nunique()), "views_missing_share": miss,
                      "genomic": {k: ginfo[k] for k in ("markers_total", "markers_kept", "lines")}}, indent=1))


if __name__ == "__main__":
    main()
