"""Prepare the Wheat Breeding Multimodal Dataset (Yang et al., Zenodo 14841928) as one multi-view table.

One row per (site, plot, date) over the union of acquisition dates; a view not measured on a date is NaN
(naturally missing views). Targets: weed level (4 ordered classes, both sites), lodging (both sites),
yield and wheat-head density (Yuhang only, per plot). Weather is aggregated over the 7 days up to each date.
Source quirk: SPAD_Yuhang.xlsx labels its dates 2022.x although the Yuhang season is 2022-23 and the same
month-days appear as 2023 dates in LAI_Yuhang.xlsx; they are mapped to 2023.
Germplasm, cultivation, plant-protection and seed-price files are not per plot and are not joined.
"""
import json
import sys
from pathlib import Path

import pandas as pd

here = Path(__file__).resolve().parent
raw = here / "raw"
SITES = {"Changxing": "2021-22", "Yuhang": "2022-23"}


def wide(f, value, rename_first=True):
    d = pd.read_excel(raw / f)
    d = d.rename(columns={d.columns[0]: "plot"})
    d = d.melt(id_vars="plot", var_name="date", value_name=value)
    d["date"] = pd.to_datetime(d.date.astype(str), format="%Y.%m.%d")
    return d.dropna(subset=["plot"])


def cv(f):
    d = pd.read_excel(raw / f, header=None)
    dates, kinds = d.iloc[0].ffill(), d.iloc[1]
    rows = []
    body = d.iloc[2:]
    for j in range(1, d.shape[1]):
        k = "CV_lowest" if "lowest" in str(kinds[j]) else "CV_average"
        rows.append(pd.DataFrame({"plot": body[0].values, "date": pd.to_datetime(str(dates[j]), format="%Y.%m.%d"), "kind": k, "v": pd.to_numeric(body[j], errors="coerce").values}))
    r = pd.concat(rows)
    return r.pivot_table(index=["plot", "date"], columns="kind", values="v").reset_index()


def vis(f, prefix):
    x = pd.ExcelFile(raw / f)
    parts = []
    for sh in x.sheet_names:
        d = x.parse(sh).rename(columns={"Plot number": "plot"})
        d["date"] = pd.to_datetime(sh, format="%Y.%m.%d")
        parts.append(d.rename(columns={c: f"{prefix}_{c}" for c in d.columns if c not in ("plot", "date")}))
    return pd.concat(parts)


def weather(f, dates):
    w = pd.read_excel(raw / f)
    w["date"] = pd.to_datetime(w.Date.astype(str), format="%Y%m%d")
    cols = {"Average temperature (℃)": "W_tmean", "Maximum temperature 2m (℃)": "W_tmax", "Minimum temperature 2m (℃)": "W_tmin",
            "Precipitation (mm)": "W_precip", "Dew point temperature (℃)": "W_dewpoint", "Average wind speed (m/s)": "W_wind",
            "Total solar radiation intensity (down, J/m2)": "W_radiation"}
    out = []
    for t in dates:
        win = w[(w.date > t - pd.Timedelta(days=7)) & (w.date <= t)]
        row = {"date": t}
        for c, n in cols.items():
            row[n] = win[c].sum() if n in ("W_precip", "W_radiation") else win[c].mean()
        out.append(row)
    return pd.DataFrame(out)


tables = []
for site, season in SITES.items():
    parts = [vis(f"MS_VIs_{site}.xlsx", "MS"), wide(f"CH_{site}.xlsx", "CH"), cv(f"CV_{site}.xlsx"), wide(f"FVC_{site}.xlsx", "FVC"),
             wide(f"LAI_{site}.xlsx", "LAI"), wide(f"PL_{site}.xlsx", "lodging"), wide(f"WL_{site}.xlsx", "weed")]
    if site == "Yuhang":
        parts.append(vis("HS_VIs_Yuhang.xlsx", "HS"))
        spad = wide("SPAD_Yuhang.xlsx", "SPAD")
        spad["date"] = spad.date + pd.DateOffset(years=1)  # source quirk, see docstring
        parts.append(spad)
    t = parts[0]
    for p in parts[1:]:
        t = t.merge(p, on=["plot", "date"], how="outer")
    t = t.merge(weather(f"Weather_{site}.xls" if site != "Yuhang" else "Weather_Yuhang.xls", sorted(t.date.unique())), on="date", how="left")
    if site == "Yuhang":
        y = pd.read_excel(raw / "Yield_Yuhang.xlsx").rename(columns={"Yield": "plot", "kg/ha": "yield_kg_ha"})
        h = pd.read_excel(raw / "Wheat_head_Yuhang.xlsx").rename(columns={"Plot number": "plot", "Numbers/0.16 m2": "heads_per_016m2"})
        t = t.merge(y, on="plot", how="left").merge(h, on="plot", how="left")
    t.insert(0, "season", season)
    t.insert(0, "site", site)
    tables.append(t)
d = pd.concat(tables, ignore_index=True)
WEED = {"No weed": 0, "Slight weed": 1, "Moderate weed": 2, "Severe weed": 3}
LODGE = {"No lodging": 0, "Slight lodging": 1, "Severe lodging": 2}
d["weed_level"] = d.weed.map(WEED)
d["lodging_level"] = d.lodging.map(LODGE)  # 'Special (no crops or only a few crops)' -> NaN
d["no_crop_flag"] = d.lodging.astype(str).str.startswith("Special").astype(int)
d["date"] = d.date.dt.date.astype(str)
d.insert(0, "sample_id", d.site + "_" + d["plot"].astype(str) + "_" + d.date)
for c in ["CH", "FVC", "LAI", "SPAD", "CV_lowest", "CV_average", "yield_kg_ha", "heads_per_016m2"]:
    if c in d:
        d[c] = pd.to_numeric(d[c], errors="coerce")
VIEWS = {
    "multispectral": [c for c in d.columns if c.startswith("MS_")],
    "hyperspectral": [c for c in d.columns if c.startswith("HS_")],
    "structure": ["CH", "CV_lowest", "CV_average", "FVC"],
    "physiology": ["LAI", "SPAD"],
    "weather": [c for c in d.columns if c.startswith("W_")],
}
(here / "prepared").mkdir(exist_ok=True)
d.to_csv(here / "prepared/wbmd.csv", index=False)
json.dump({"views": VIEWS, "label": "weed_level", "label_alternatives": ["lodging_level", "yield_kg_ha", "heads_per_016m2"],
           "group": "plot", "time": "date", "site": "site",
           "notes": "plot codes are assumed to denote the same variety at both sites (not verified in the release)"},
          open(here / "prepared/views.json", "w"), indent=1)
print(d.shape, d.groupby("site").size().to_dict(), {k: int(d[v].notna().all(1).sum()) for k, v in VIEWS.items()}, file=sys.stderr)
