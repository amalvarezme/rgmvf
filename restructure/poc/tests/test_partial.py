"""E-P1 (protocol rebuilt-v04, Section 7A): the partial corruption, the present-view AUROC and the score variants."""
import numpy as np
import pandas as pd
import torch

import partial as P
from models import SensorCheck
from real import main_job

VIEWS = [[0, 1], [2, 3, 4, 5], [6, 7, 8, 9, 10, 11, 12, 13]]


def _X(n=300, seed=0):
    return np.random.default_rng(seed).normal(0, 1, (n, 14)).astype(np.float32)


def test_partial_blanks_the_share_of_observed_features_never_all():
    X = _X()
    for share, want in ((0.25, (1, 1, 2)), (0.5, (1, 2, 4)), (0.75, (1, 3, 6))):
        Xc, mask = P.blank_partial(X, VIEWS, share, 1, np.random.default_rng(1))
        assert (mask.sum(1) == 1).all()
        for m, v in enumerate(VIEWS):
            blanks = (Xc[:, v] == 0).sum(1)
            assert (blanks[mask[:, m]] == want[m]).all() and (blanks[~mask[:, m]] == 0).all()
        assert (Xc[Xc != 0] == X[Xc != 0]).all()


def test_half_the_views_are_chosen_among_eligible_and_observed_features_only():
    X = _X()
    X[:100, 0:2] = 0  # view 0 absent
    X[100:200, 2:5] = 0  # view 1 keeps one observed feature: not eligible
    Xc, mask = P.blank_partial(X, VIEWS, 0.5, 2, np.random.default_rng(1))
    assert not mask[:100, 0].any() and not mask[100:200, 1].any()
    assert (mask.sum(1) == 2).all()
    assert all((Xc[mask[:, m]][:, v] != 0).any(1).all() for m, v in enumerate(VIEWS))


def test_absent_views_enter_neither_class():
    X = _X(50)
    X[:, 0:2] = 0
    mask = np.zeros((50, 3), bool)
    mask[:, 1] = True
    rel = np.tile([-50.0, 0.0, 1.0], (50, 1))
    assert P.present_auroc(mask, rel, X, VIEWS) == 100
    assert np.isnan(P.present_auroc(np.zeros((50, 3), bool), rel, X, VIEWS))


def test_one_sided_misses_and_two_sided_sees_a_low_energy():
    X = _X(2000)
    Xc, mask = P.attenuate(X, VIEWS, np.random.default_rng(0), factor=0.05)
    assert (mask.sum(1) == 1).all()
    one = P.present_auroc(mask, SensorCheck(VIEWS).fit(X).score(Xc), Xc, VIEWS)
    two = P.present_auroc(mask, SensorCheck(VIEWS, two_sided=True).fit(X).score(Xc), Xc, VIEWS)
    assert one < 50 < 90 < two


def test_clean_rows_reproduce_the_campaign_and_every_score_is_reported(tiny_root):
    for arm in ("rgate10", "tmc", "qmf"):
        rows, _ = P.job("tiny-agro", tiny_root, arm, 42, 0, 1e-3)
        m = pd.DataFrame(rows, columns="dataset seed fold arm condition metric value".split())
        old = pd.DataFrame(main_job("tiny-agro", tiny_root, arm, 42, 0, "aug", 1e-3, h5=False)[0],
                           columns="dataset seed fold regime arm condition metric value".split())
        for cond in ("clean", "gauss1", "swap1"):
            q = "condition == @cond and metric == 'bacc'"
            assert np.isclose(m.query(q).value.item(), old.query(q).value.item())
        want = {P.PUBLISHED, "agreement", "energy", P.TWO_SIDED, "sensor1", "sensor2", "zero-share"} if arm == "rgate10" else {arm}
        assert set(m[(m.condition == P.PRIMARY) & (m.metric == "detect_auroc")].arm) == want


def test_verdicts_read_the_declared_criteria():
    rng, rows = np.random.default_rng(0), []
    for i, ds in enumerate(P.DATASETS):
        for seed in range(5):
            for fold in range(5):
                e = rng.normal(0, 0.1)
                for arm, c, metric, v in ((P.PUBLISHED, P.PRIMARY, "detect_auroc", 40 if i else 70),
                                          (P.TWO_SIDED, P.PRIMARY, "detect_auroc", 80), ("rgate10", "clean", "bacc", 60),
                                          ("rgate10", P.PRIMARY, "bacc", 50 if i == 1 else 60)):
                    rows.append((ds, seed, fold, arm, c, metric, v + e * rng.normal()))
    v = P.verdicts(P.analyse(pd.DataFrame(rows, columns="dataset seed fold arm condition metric value".split())))
    d = list(P.DATASETS)
    assert v["blind_spot_confirmed"] == d[1:] and v["accuracy_drop"] == [d[1]] and v["two_sided_helps"]


def test_a_changed_clean_row_is_reported():
    idx = pd.MultiIndex.from_tuples([("d", 1, 0, "tmc"), ("d", 1, 1, "tmc")], names=["dataset", "seed", "fold", "arm"])
    m = pd.DataFrame({"dataset": "d", "seed": 1, "fold": [0, 1], "arm": "tmc", "condition": "clean", "metric": "bacc", "value": [50.0, 60.0]})
    assert len(P.check_clean(m, pd.Series([50.0, 61.0], idx))) == 1
    assert len(P.check_clean(m, pd.Series([50.0], idx[:1]))) == 1  # a pair with no stored value is not a match
