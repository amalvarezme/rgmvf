"""E-R1, external validity of view relevance (protocol v02, Section 7A, [exp:E-R1]).

Forage grasses drought, rgate10, regime aug, clean test fold, out-of-fold: the relevance channel's weight of the
thermal view, averaged over the five seeds per sample, then aggregated per genotype and date. The dates are ordered
by the soil-water deficit of De Swaef et al. 2021 (T2 2013-07-16 < T4 2013-08-28 < T5 2013-09-06); the model never
sees the date.

* Primary: Page's trend test (scipy.stats.page_trend_test), genotypes as blocks, the three dates as treatments with
  predicted ranks T2 < T4 < T5, one-sided for an increasing trend; only genotypes observed on all three dates enter.
* Secondary: linear mixed model thermal_relevance ~ date_order + predicted_class + (1 | genotype), fitted by REML
  (random_intercept_reml below; statsmodels is not used), on the sample rows (plant x date), date_order 0, 1, 2,
  predicted_class categorical (the modal out-of-fold prediction over the seeds, reference class 0). Reports the date
  slope with its Wald 95 % CI and a Wald chi-square for the predicted-class effect. It needs the predicted class per
  sample, which results_real_v4/main_rel.npz does not hold: it is stored by `real.py ablation` (ablation_rel.npz).
* Consistency check (Section 6, internal only): Jonckheere-Terpstra of the thermal weight across the drought-score
  classes, weights aggregated per genotype first (report_real.jonckheere, as report_real.h5_extra).

Rows whose thermal view is naturally missing (all thermal features NaN) are left out by default: the view was not
measured there (--include-missing-thermal keeps them, as report_real.h5_extra did).

Writes under --out (default results_real_v5/e_r1): table_r1.{csv,md}, fig_r1_cells.csv (Figure R-1 raw material:
thermal relevance per genotype and date, and the per-date median), mixed_model.json, summary.json, and
../significance_e_r1.json.

usage: python e_r1.py [--rel results_real_v5/ablation_rel.npz results_real_v4/main_rel.npz] [--check]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

from report_real import jonckheere
from v5_common import write_json, write_table

__provenance__ = {
    "experiments": ["page_test_is_one_sided_increasing_over_t2_t4_t5", "reml_matches_ols_without_group_variance",
                    "reml_recovers_a_known_slope", "relevance_is_averaged_over_seeds_before_aggregation",
                    "missing_thermal_rows_are_left_out_by_default", "mixed_model_refuses_without_predicted_class"],
    "sections": ["E-R1"],
}

SLUG = "forage-grasses-drought"
ARM = "rgate10"
VIEW = "thermal"
DATE_ORDER = {"2013-07-16": 0, "2013-08-28": 1, "2013-09-06": 2}  # T2, T4, T5 (De Swaef et al. 2021, Table 1)
DATE_LABEL = {0: "T2", 1: "T4", 2: "T5"}


def random_intercept_reml(y, X, groups):
    """REML fit of y = X b + u_g + e, u_g ~ N(0, s2u), e ~ N(0, s2e). Returns b, its covariance, s2u, s2e.

    With lambda = s2u / s2e the per-group covariance is s2e (I + lambda 1 1'), whose inverse is
    (I - c_g 1 1') / s2e with c_g = lambda / (1 + lambda n_g). The restricted log-likelihood profiled over b and s2e,
        -0.5 [(N - p) log s2e + sum_g log(1 + lambda n_g) + log det(X' H^-1 X)],  s2e = r' H^-1 r / (N - p),
    is maximised over log lambda (bounded), and lambda = 0 is compared as the boundary."""
    y, X = np.asarray(y, float), np.asarray(X, float)
    codes, g = np.unique(np.asarray(groups), return_inverse=True)
    N, p = X.shape
    n_g = np.bincount(g)
    Sx = np.zeros((len(codes), p))
    np.add.at(Sx, g, X)
    Sy = np.bincount(g, weights=y)
    XtX, Xty = X.T @ X, X.T @ y

    def fit(lam):
        c = lam / (1 + lam * n_g)
        A = XtX - (Sx * c[:, None]).T @ Sx
        bvec = np.linalg.solve(A, Xty - Sx.T @ (c * Sy))
        r = y - X @ bvec
        Sr = np.bincount(g, weights=r)
        Q = r @ r - (c * Sr ** 2).sum()
        s2e = Q / (N - p)
        ll = -0.5 * ((N - p) * np.log(s2e) + np.log1p(lam * n_g).sum() + np.linalg.slogdet(A)[1])
        return ll, bvec, s2e, A

    res = optimize.minimize_scalar(lambda t: -fit(np.exp(t))[0], bounds=(-15, 8), method="bounded")
    lam = np.exp(res.x) if -res.fun > fit(0.0)[0] else 0.0
    ll, bvec, s2e, A = fit(lam)
    return {"beta": bvec, "cov": s2e * np.linalg.inv(A), "s2u": lam * s2e, "s2e": s2e, "reml_ll": ll,
            "n": N, "groups": len(codes)}


def load_relevance(files, n_rows: int, view: int):
    """Per seed: the thermal relevance (n_rows, NaN outside the test folds) and, when stored, the predicted class."""
    W, P, src = {}, {}, {}
    for f in files:
        with np.load(f) as z:
            keys = sorted({k.rsplit("|", 1)[0] for k in z.files})
            for k in keys:
                d, a, seed, _ = k.split("|")
                if d != SLUG or a != ARM:
                    continue
                seed = int(seed)
                if seed in src and src[seed] != str(f):
                    continue  # the first file listed that holds a seed provides it
                src[seed] = str(f)
                w = W.setdefault(seed, np.full(n_rows, np.nan))
                w[z[k + "|idx"]] = z[k + "|rel"][:, view]
                if k + "|pred" in z.files:
                    pr = P.setdefault(seed, np.full(n_rows, -1, dtype=np.int64))
                    pr[z[k + "|idx"]] = z[k + "|pred"]
    return W, P, src


def build(files, root: str, include_missing: bool):
    from real import load_dataset, natural_missing

    ds = load_dataset(SLUG, root)
    th = ds.view_names.index(VIEW)
    W, P, src = load_relevance(files, len(ds.y), th)
    if not W:
        raise SystemExit(f"no {SLUG}|{ARM} relevance in {files}")
    seeds = sorted(W)
    df = pd.DataFrame({"genotype": ds.groups, "date": ds.meta["date"].astype(str).to_numpy(), "y": ds.y,
                       "w": np.nanmean(np.stack([W[s] for s in seeds]), 0),
                       "n_seeds": np.isfinite(np.stack([W[s] for s in seeds])).sum(0)})
    df["thermal_missing"] = natural_missing(ds.X, ds.views)[:, th]
    if P and set(P) == set(seeds):
        preds = np.stack([P[s] for s in seeds])
        df["pred"] = [np.bincount(c[c >= 0]).argmax() if (c >= 0).any() else -1 for c in preds.T]
    df["date_order"] = df.date.map(DATE_ORDER)
    keep = df.w.notna() & df.date_order.notna() & (include_missing | ~df.thermal_missing)
    return df[keep].reset_index(drop=True), {"seeds": seeds, "sources": src, "rows_total": len(df),
                                             "rows_thermal_missing": int(df.thermal_missing.sum()),
                                             "rows_used": int(keep.sum())}


def page(cells: pd.DataFrame) -> dict:
    wide = cells.pivot(index="genotype", columns="date_order", values="w").dropna()
    r = stats.page_trend_test(wide[[0, 1, 2]].to_numpy(), predicted_ranks=[1, 2, 3])
    return {"L": float(r.statistic), "p_one_sided": float(r.pvalue), "method": r.method, "n_genotypes": len(wide)}


def mixed(df: pd.DataFrame) -> dict:
    if "pred" not in df or (df.pred < 0).any():
        return {"status": "owed", "reason": "the predicted class per sample is not stored in the relevance files given; "
                "run `real.py ablation --datasets forage-grasses-drought --arms rgate10` (ablation_rel.npz) first"}
    classes = sorted(df.pred.unique())
    X = np.column_stack([np.ones(len(df)), df.date_order.to_numpy(float)]
                        + [(df.pred == c).to_numpy(float) for c in classes[1:]])
    f = random_intercept_reml(df.w.to_numpy(), X, df.genotype.to_numpy())
    se = np.sqrt(np.diag(f["cov"]))
    z = stats.norm.ppf(0.975)
    slope = {"estimate": f["beta"][1], "se": se[1], "ci_low": f["beta"][1] - z * se[1], "ci_high": f["beta"][1] + z * se[1],
             "z": f["beta"][1] / se[1], "p_two_sided": 2 * stats.norm.sf(abs(f["beta"][1] / se[1]))}
    idx = list(range(2, X.shape[1]))
    if idx:
        b, V = f["beta"][idx], f["cov"][np.ix_(idx, idx)]
        chi = float(b @ np.linalg.solve(V, b))
        cls = {"wald_chi2": chi, "df": len(idx), "p": float(stats.chi2.sf(chi, len(idx))),
               "coefficients": {f"class {c} - class {classes[0]}": float(v) for c, v in zip(classes[1:], b)}}
    else:
        cls = {"wald_chi2": np.nan, "df": 0, "p": np.nan, "coefficients": {}}
    return {"status": "fitted", "formula": "thermal_relevance ~ date_order + C(predicted_class) + (1 | genotype)",
            "method": "REML, random intercept (e_r1.random_intercept_reml)", "date_order": slope,
            "predicted_class": cls, "s2_genotype": f["s2u"], "s2_residual": f["s2e"], "n_rows": f["n"],
            "n_genotypes": f["groups"], "classes": [int(c) for c in classes]}


def jt(df: pd.DataFrame) -> dict:
    cell = df.groupby(["genotype", "y"]).w.mean().reset_index()
    zj, pj = jonckheere([cell[cell.y == c].w.to_numpy() for c in sorted(cell.y.unique())])
    return {"z": float(zj), "p_one_sided": float(pj), "cells": len(cell), "n_genotypes": cell.genotype.nunique()}


def cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rel", nargs="+", default=["results_real_v5/ablation_rel.npz", "results_real_v4/main_rel.npz"],
                    help="relevance files; the first that holds a seed provides it (missing files are skipped)")
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_real_v5/e_r1")
    ap.add_argument("--include-missing-thermal", action="store_true")
    ap.add_argument("--check", action="store_true", help="validate the inputs only; compute nothing")
    a = ap.parse_args()
    files = [f for f in a.rel if Path(f).exists()]
    df, info = build(files, a.root, a.include_missing_thermal)
    info["predicted_class_stored"] = "pred" in df
    if a.check:
        print(info, {"rows_by_date": df.date.value_counts().to_dict(),
                     "genotypes_all_dates": int((df.groupby("genotype").date_order.nunique() == 3).sum())})
        return
    out = Path(a.out)
    cells = df.groupby(["genotype", "date_order"]).w.mean().reset_index()
    pg, mm, j = page(cells), mixed(df), jt(df)
    fig = cells.assign(date=cells.date_order.map(DATE_LABEL))
    med = fig.groupby("date").w.median().rename("date_median")
    out.mkdir(parents=True, exist_ok=True)
    fig.merge(med, on="date").to_csv(out / "fig_r1_cells.csv", index=False)
    fitted = mm["status"] == "fitted"
    s, c = (mm["date_order"], mm["predicted_class"]) if fitted else ({}, {})
    rows = [{"Quantity": "Page's trend test, dates ordered by soil-water deficit", "Estimate": np.nan, "CI lower": np.nan,
             "CI upper": np.nan, "Statistic": pg["L"], "p": pg["p_one_sided"], "n genotypes": pg["n_genotypes"]},
            {"Quantity": "Mixed model, date_order slope", "Estimate": s.get("estimate", np.nan),
             "CI lower": s.get("ci_low", np.nan), "CI upper": s.get("ci_high", np.nan), "Statistic": s.get("z", np.nan),
             "p": s.get("p_two_sided", np.nan), "n genotypes": mm.get("n_genotypes", np.nan)},
            {"Quantity": "Mixed model, predicted_class effect", "Estimate": np.nan, "CI lower": np.nan,
             "CI upper": np.nan, "Statistic": c.get("wald_chi2", np.nan), "p": c.get("p", np.nan),
             "n genotypes": mm.get("n_genotypes", np.nan)},
            {"Quantity": "Jonckheere-Terpstra against drought-score class (internal consistency only)",
             "Estimate": np.nan, "CI lower": np.nan, "CI upper": np.nan, "Statistic": j["z"], "p": j["p_one_sided"],
             "n genotypes": j["n_genotypes"]}]
    write_table(pd.DataFrame(rows), out / "table_r1", "Table R1, trend and mixed model (E-R1)",
                "Page: L statistic, one-sided p. Mixed model slope: Wald z and two-sided p (the criterion reads its CI). "
                "Predicted class: Wald chi-square over the class contrasts. JT: z, one-sided p."
                + ("" if fitted else " Mixed model owed: " + mm["reason"]), nd=4)
    write_json(out / "mixed_model.json", mm)
    sig = [{"comparison": "E-R1 Page trend thermal relevance T2<T4<T5", "test": "Page's L trend test (one-sided)",
            "statistic": pg["L"], "p_value": pg["p_one_sided"], "p_adjusted": pg["p_one_sided"], "correction": "none",
            "effect_size": None, "effect_size_name": "none", "ci_low": None, "ci_high": None, "n": pg["n_genotypes"],
            "alpha": 0.05, "hypothesis": "E-R1 external relevance", "experiment": "E-R1"}]
    if fitted:
        sig.append({"comparison": "E-R1 mixed model date_order slope", "test": "linear mixed model, REML, Wald z",
                    "statistic": s["z"], "p_value": s["p_two_sided"], "p_adjusted": s["p_two_sided"],
                    "correction": "none", "effect_size": s["estimate"], "effect_size_name": "date_order slope",
                    "ci_low": s["ci_low"], "ci_high": s["ci_high"], "n": mm["n_rows"], "alpha": 0.05,
                    "hypothesis": "E-R1 external relevance", "experiment": "E-R1"})
    write_json(out.parent / "significance_e_r1.json", sig)
    write_json(out / "summary.json", {"experiment": "E-R1", **info, "page": pg, "jonckheere": j,
                                      "mixed_model_status": mm["status"]})
    print("wrote", out)


if __name__ == "__main__":
    cli()
