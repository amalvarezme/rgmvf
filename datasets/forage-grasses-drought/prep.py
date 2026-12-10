"""Prepare the forage grasses drought data (De Swaef et al. 2021, Zenodo 4415643) as one multi-view table.

Input: raw/PhenotypingData.csv (one row per plant and UAV date). Output: prepared/forage.csv and
prepared/views.json. Rows without a breeder score are dropped; missing thermal values are kept as NaN
(a naturally missing view). Climate and TDR soil-moisture files are per date or per sensor, not per plant,
and are not joined (their plot mapping is not documented in the release).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
d = pd.read_csv(here / "raw/PhenotypingData.csv", sep=";", encoding="utf-8-sig", na_values=["NA", ""])
VIEWS = {
    "rgb": ["R", "G", "B"],
    "chromatic": ["RCC", "GCC", "BCC"],
    "excess": ["ExG", "ExG2", "ExR", "ExGR"],
    "ratio": ["GRVI", "GBVI", "BRVI", "GR_Rat", "G_R", "G_B"],
    "atmospheric": ["VDVI", "VARI", "MGRVI"],
    "vegetation": ["CIVE", "VEG", "WI"],
    "hsv": ["Hue_val", "S_val", "V_val", "I_val"],
    "lab": ["L_val", "a_val", "b_val", "ab", "NDLab"],
    "luv": ["u_val", "v_val", "uv", "NDLuv"],
    "thermal": ["dT", "CWSI"],
}
feats = sum(VIEWS.values(), [])
assert len(set(feats)) == 37 and set(feats) <= set(d.columns)
d = d.dropna(subset=["Score"]).reset_index(drop=True)
out = pd.DataFrame({
    "sample_id": d.Code + "_" + d.Date.astype(str),
    "plant": d.Code,
    "genotype": d.FamKloon.astype(str),
    "species": d.Soort,
    "replicate": d.Rkap,
    "shelter": d.Code.str[0],
    "date": pd.to_datetime(d.Date.astype(str).str.zfill(6), format="%y%m%d").dt.date.astype(str),
    "score": d.Score,
    "label3": np.digitize(d.Score, [3.5, 6.5]),
})
out = pd.concat([out, d[feats]], axis=1)
(here / "prepared").mkdir(exist_ok=True)
out.to_csv(here / "prepared/forage.csv", index=False)
json.dump({"views": VIEWS, "label": "label3", "label_continuous": "score", "group": "genotype",
           "time": "date", "label3_cut_points": [3.5, 6.5]}, open(here / "prepared/views.json", "w"), indent=1)
print(out.shape, out.date.value_counts().to_dict(), "thermal missing:", int(out.dT.isna().sum()), file=sys.stderr)
