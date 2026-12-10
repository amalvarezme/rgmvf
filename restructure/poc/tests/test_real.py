"""Tests for the real-dataset runner (real.py) and the masked ablation."""
import numpy as np
import pytest
import torch

from models import MODELS
from real import fold_indices, inner_split, load_dataset, natural_missing, standardize

ROOT = "../.."


@pytest.fixture(scope="module")
def forage():
    return load_dataset("forage-grasses-drought", ROOT)


def test_loader_maps_views_labels_and_groups(forage):
    ds = forage
    assert ds.X.shape[0] == len(ds.y) == len(ds.groups)
    assert len(ds.views) == 10 and sorted(c for v in ds.views for c in v) == list(range(ds.X.shape[1]))
    assert set(np.unique(ds.y)) == {0, 1, 2}


def test_outer_folds_never_share_a_group(forage):
    for seed in (42, 1024):
        for f in range(5):
            tr, te = fold_indices(forage, seed, f)
            assert len(set(tr) & set(te)) == 0 and len(tr) + len(te) == len(forage.y)
            assert not set(forage.groups[tr]) & set(forage.groups[te])


def test_inner_validation_split_is_grouped_and_inside_the_training_fold(forage):
    tr, te = fold_indices(forage, 42, 0)
    itr, iva = inner_split(forage, tr, seed=42)
    assert set(itr) | set(iva) == set(tr) and not set(itr) & set(iva)
    assert not set(forage.groups[itr]) & set(forage.groups[iva])
    assert 0.1 < len(iva) / len(tr) < 0.3


def test_standardize_uses_training_rows_only_and_imputes_the_training_mean():
    X = np.array([[1.0, np.nan], [3.0, 2.0], [100.0, 4.0], [np.nan, 1000.0]])
    Z = standardize(X, np.array([0, 1, 2]))
    assert np.isfinite(Z).all()
    assert Z[3, 0] == 0.0  # missing -> training mean -> 0
    tr = Z[:3]
    assert np.allclose(np.nanmean(np.where(np.isnan(X[:3]), np.nan, tr), 0), 0, atol=1e-6)


def test_natural_missing_marks_views_that_are_entirely_missing():
    X = np.array([[np.nan, np.nan, 1.0], [np.nan, 2.0, 3.0]])
    m = natural_missing(X, [[0, 1], [2]])
    assert m.tolist() == [[True, False], [False, False]]


def test_masked_ablation_gives_zero_weight_to_an_all_zero_view():
    m = MODELS["consensus_mreg_masked"]([[0, 1, 2], [3, 4], [5, 6, 7, 8]], 3, n_train=8)
    m.eval()
    x = torch.randn(8, 9)
    x[:4, 3:5] = 0.0
    with torch.no_grad():
        w = m(x)["rel"]
    assert torch.all(w[:4, 1] == 0) and torch.allclose(w.sum(1), torch.ones(8), atol=1e-5)
    assert torch.all(w[4:, 1] > 0)
