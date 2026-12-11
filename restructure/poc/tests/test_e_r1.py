"""E-R1 (protocol v02, Section 7A): Page's trend test, the REML random-intercept model and the relevance loader."""
import numpy as np
import pandas as pd

import e_r1
from e_r1 import mixed, page, random_intercept_reml


def test_reml_matches_ols_without_group_variance():
    rng = np.random.default_rng(0)
    n = 600
    X = np.column_stack([np.ones(n), rng.normal(size=n)])
    y = X @ [1.0, 0.5] + rng.normal(0, 1, n)
    g = rng.integers(0, 60, n)
    f = random_intercept_reml(y, X, g)
    ols = np.linalg.lstsq(X, y, rcond=None)[0]
    assert np.allclose(f["beta"], ols, atol=0.02)
    assert f["s2u"] < 0.05


def test_reml_recovers_a_known_slope_and_group_variance():
    rng = np.random.default_rng(1)
    G, per = 300, 3
    g = np.repeat(np.arange(G), per)
    date = np.tile(np.arange(per), G).astype(float)
    u = rng.normal(0, 1.0, G)[g]
    y = 0.2 + 0.3 * date + u + rng.normal(0, 0.5, len(g))
    f = random_intercept_reml(y, np.column_stack([np.ones(len(g)), date]), g)
    se = np.sqrt(f["cov"][1, 1])
    assert abs(f["beta"][1] - 0.3) < 3 * se and se < 0.03
    assert 0.7 < f["s2u"] < 1.3 and 0.2 < f["s2e"] < 0.3


def test_page_test_is_one_sided_increasing_over_t2_t4_t5():
    rng = np.random.default_rng(2)
    up = pd.DataFrame([{"genotype": i, "date_order": d, "w": d * 0.2 + rng.normal(0, 0.3)}
                       for i in range(40) for d in range(3)])
    down = up.assign(w=-up.w)
    assert page(up)["p_one_sided"] < 0.01 and page(down)["p_one_sided"] > 0.5
    assert page(up)["n_genotypes"] == 40
    assert page(up[~((up.genotype == 0) & (up.date_order == 2))])["n_genotypes"] == 39  # incomplete blocks leave


def _write_rel(path, slug, n, seeds, idx_by_seed, value_by_seed, pred=True, view=2):
    arrays = {}
    for s in seeds:
        idx = idx_by_seed[s]
        rel = np.zeros((len(idx), 3), np.float32)
        rel[:, view] = value_by_seed[s]
        arrays[f"{slug}|rgate10|{s}|0|idx"] = idx
        arrays[f"{slug}|rgate10|{s}|0|rel"] = rel
        if pred:
            arrays[f"{slug}|rgate10|{s}|0|pred"] = np.full(len(idx), s % 3, np.int8)
    np.savez(path, **arrays)


def test_relevance_is_averaged_over_seeds_and_missing_thermal_rows_leave_by_default(tiny_root, tmp_path, monkeypatch):
    from real import load_dataset, natural_missing

    monkeypatch.setattr(e_r1, "SLUG", "tiny-agro")
    monkeypatch.setattr(e_r1, "DATE_ORDER", {"2013-07-16": 0, "2013-08-28": 1})
    ds = load_dataset("tiny-agro", str(tiny_root))
    n = len(ds.y)
    idx = np.arange(n)
    f = tmp_path / "rel.npz"
    _write_rel(f, "tiny-agro", n, [42, 123], {42: idx, 123: idx}, {42: 1.0, 123: 3.0})
    df, info = e_r1.build([f], str(tiny_root), include_missing=False)
    miss = natural_missing(ds.X, ds.views)[:, 2]
    assert info["rows_used"] == n - miss.sum() == len(df) and info["rows_thermal_missing"] == miss.sum() > 0
    assert np.allclose(df.w, 2.0) and (df.n_seeds == 2).all()
    assert set(df.pred) == {0}  # modal prediction over seeds 42 (class 0) and 123 (class 0)
    df_all, _ = e_r1.build([f], str(tiny_root), include_missing=True)
    assert len(df_all) == n


def test_mixed_model_refuses_without_predicted_class_and_fits_with_it():
    rng = np.random.default_rng(3)
    df = pd.DataFrame({"genotype": np.repeat(np.arange(80), 3), "date_order": np.tile([0, 1, 2], 80)})
    df["w"] = 0.1 * df.date_order + rng.normal(0, 0.1, len(df))
    assert mixed(df)["status"] == "owed"
    df["pred"] = rng.integers(0, 3, len(df))
    r = mixed(df)
    assert r["status"] == "fitted" and r["predicted_class"]["df"] == 2
    assert r["date_order"]["ci_low"] < 0.1 < r["date_order"]["ci_high"] and r["date_order"]["ci_low"] > 0


def test_reml_equals_the_anova_estimator_in_a_balanced_one_way_design():
    rng = np.random.default_rng(4)
    G, n = 50, 4
    g = np.repeat(np.arange(G), n)
    y = 1.0 + rng.normal(0, 0.8, G)[g] + rng.normal(0, 1.0, G * n)
    means = np.bincount(g, weights=y) / n
    msw = ((y - means[g]) ** 2).sum() / (G * (n - 1))
    msb = n * ((means - y.mean()) ** 2).sum() / (G - 1)
    f = random_intercept_reml(y, np.ones((G * n, 1)), g)
    assert np.isclose(f["s2e"], msw, rtol=1e-4) and np.isclose(f["s2u"], (msb - msw) / n, rtol=1e-3)
    assert np.isclose(f["beta"][0], y.mean()) and np.isclose(f["cov"][0, 0], msb / (G * n), rtol=1e-3)
