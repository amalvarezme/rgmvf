"""E-D1 (protocol v02, Section 7A): fair-detection re-scoring and the per-view score storage of the main stage."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from e_d1 import (ARMS, auroc_reference, auroc_zero_indicator, friedman, rebuild_zero, table_d1, zero_checked)
from real import main_job
from v5_common import family_tests

COLS = "dataset seed fold regime arm condition metric value".split()


def test_zero_checked_auroc_is_the_zero_indicator_auroc_whatever_the_arm_scores():
    rng = np.random.default_rng(0)
    for _ in range(20):
        mask = np.zeros((200, 5), bool)
        mask[np.arange(200), rng.integers(0, 5, 200)] = True  # dropout: the corrupted view is all-zero
        zero = mask | (rng.random((200, 5)) < 0.05)  # plus some naturally missing (zero) views
        score = rng.normal(0, 3, (200, 5))  # any arm's scores
        own = 100 * roc_auc_score(mask.ravel(), -zero_checked(score, zero).ravel())
        assert np.isclose(own, auroc_zero_indicator(mask, zero))


def test_reference_breaks_ties_at_random_with_a_fixed_seed():
    rng = np.random.default_rng(1)
    mask = np.zeros((100, 4), bool)
    mask[:, 0] = True
    zero = mask.copy()
    zero[:30, 1] = True  # ties between corrupted and naturally missing views
    a = auroc_reference(mask, zero, np.random.default_rng(5))
    assert a == auroc_reference(mask, zero, np.random.default_rng(5))
    assert a != auroc_reference(mask, zero, np.random.default_rng(6))
    assert abs(a - auroc_zero_indicator(mask, zero)) < 2.0
    assert auroc_reference(mask, mask, rng) == 100.0  # no ties: random breaking changes nothing


def _metrics():
    rows = []
    for seed in range(5):
        for fold in range(5):
            for cond in ("gauss1", "swap1", "drift1", "dropout1", "natural", "clean"):
                for arm, v in (("rgate10", 90), ("tmc", 70), ("qmf", 60)):
                    rows.append(("d", seed, fold, "aug", arm, cond, "detect_auroc", v + seed * 0.1 + fold * 0.01))
                rows.append(("d", seed, fold, "aug", "late_avg", cond, "bacc", 50.0))
    return pd.DataFrame(rows, columns=COLS)


def test_headline_reads_only_gauss_swap_drift_and_mean_rank_is_taken_within_each_pair():
    d1 = table_d1(_metrics())
    assert set(d1.Condition) == {"gauss1", "swap1", "drift1"}
    assert set(d1.Arm) == set(ARMS.values())
    r = d1.set_index(["Arm", "Condition"])
    assert (r.loc["rgate10 failure channel", "Mean rank"] == 1).all() and (r.loc["QMF", "Mean rank"] == 3).all()
    assert (r.loc["late_avg", "n"] == 0).all() and r.loc["late_avg", "Mean rank"].isna().all()
    assert (r.loc["TMC", "n"] == 25).all()


def test_friedman_ranks_higher_auroc_first_and_reports_the_nemenyi_cd():
    block = pd.DataFrame({"rgate10": np.arange(10) + 5.0, "tmc": np.arange(10) + 2.0, "qmf": np.arange(10) * 1.0})
    r = friedman(block)
    assert r["ranks"]["rgate10"] == 1.0 and r["blocks"] == 10 and r["arms"] == 3
    assert np.isclose(r["cd"], 2.343 * np.sqrt(3 * 4 / 60.0))


def test_family_tests_hold_holm_within_each_dataset_regime_condition():
    t = family_tests(_metrics()[lambda m: m.condition.isin(["gauss1", "swap1"])], "rgate10", ["tmc", "qmf"],
                     "detect_auroc")
    assert len(t) == 4 and set(t.groupby("condition").size()) == {2}
    assert (t.p_holm >= t.p).all() and (t.n == 25).all() and (t["mean"] > 0).all()


def test_rebuilt_dropout_masks_match_the_campaign_and_store_scores_writes_them(tiny_root, tmp_path):
    rows, _, _ = main_job("tiny-agro", str(tiny_root), "tmc", 42, 0, "aug", 3e-3, store=("dropout", "natural"),
                          h5=False, score_dir=tmp_path)
    f = tmp_path / "tiny-agro|tmc|aug|42|0.npz"
    rebuilt = {c: (m, z) for _, s, fo, c, m, z in rebuild_zero(str(tiny_root), ["tiny-agro"], [42], [0])}
    with np.load(f) as z:
        stored = {k for k in z.files}
        assert {"te", "dropout1|mask", "dropout1|rel", "dropout2|mask"} <= stored
        assert not any(k.startswith(("gauss", "swap", "drift", "clean")) for k in stored)
        for cond in ("dropout1", "dropout2"):
            mask, zero = rebuilt[cond]
            assert np.array_equal(z[f"{cond}|mask"], mask) and zero[mask].all()
            own = 100 * roc_auc_score(mask.ravel(), -zero_checked(z[f"{cond}|rel"], zero).ravel())
            assert np.isclose(own, auroc_zero_indicator(mask, zero))
    assert not any(r[6].startswith(("shapley", "rel_")) for r in rows)  # h5=False skips the explanation measures
