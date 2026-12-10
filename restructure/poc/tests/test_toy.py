import numpy as np
import pytest

from toy import CORRUPTIONS, corrupt, make_toy


@pytest.mark.parametrize("name", ["blocks", "latent"])
def test_same_seed_same_bytes(name):
    a, b = make_toy(name, seed=3), make_toy(name, seed=3)
    assert np.array_equal(a.X, b.X) and np.array_equal(a.y, b.y)
    assert not np.array_equal(a.X, make_toy(name, seed=4).X)


def test_blocks_matches_thesis_shape_and_balance():
    t = make_toy("blocks", seed=0)
    assert t.X.shape == (3000, 18) and [len(v) for v in t.views] == [6, 6, 6]
    assert np.bincount(t.y).tolist() == [1000, 1000, 1000]
    # thesis 9.1.1: class K carries its signal in block K only
    assert np.array_equal(t.relevant_view, t.y)


def test_latent_matches_thesis_shape_and_missing_rate():
    t = make_toy("latent", seed=0)
    assert t.X.shape == (6000, 18) and len(t.views) == 3
    missing = np.all(t.X[:, t.views[2]] == 0, axis=1).mean()
    assert 0.22 < missing < 0.28  # 25 % missing at random in the spurious view
    assert t.relevant_view is None


@pytest.mark.parametrize("kind", [c for c in CORRUPTIONS if c != "spurious_shift"])
def test_corruption_changes_only_masked_views(kind):
    t = make_toy("blocks", seed=0)
    rng = np.random.default_rng(0)
    Xc, mask = corrupt(t.X, t.y, t.views, kind, k=1, rng=rng)
    assert mask.shape == (len(t.X), 3) and mask.dtype == bool
    assert (mask.sum(1) == (0 if kind == "clean" else 1)).all()
    for v, idx in enumerate(t.views):
        untouched = ~mask[:, v]
        assert np.array_equal(Xc[untouched][:, idx], t.X[untouched][:, idx])
        if kind not in ("clean",):
            changed = ~np.all(np.isclose(Xc[mask[:, v]][:, idx], t.X[mask[:, v]][:, idx]), axis=1)
            assert changed.mean() > 0.95


def test_swap_takes_view_from_other_class():
    t = make_toy("blocks", seed=0)
    Xc, mask = corrupt(t.X, t.y, t.views, "swap", k=1, rng=np.random.default_rng(1))
    rows = np.where(mask.any(1))[0][:200]
    for n in rows:
        v = int(np.where(mask[n])[0][0])
        donors = np.where(np.all(t.X[:, t.views[v]] == Xc[n, t.views[v]], axis=1))[0]
        assert len(donors) >= 1 and t.y[donors[0]] != t.y[n]


def test_spurious_shift_breaks_only_the_nuisance_part():
    t = make_toy("latent", seed=0)
    Xc, mask = corrupt(t.X, t.y, t.views, "spurious_shift", k=1, rng=np.random.default_rng(0), toy=t)
    assert mask[:, 2].all() and not mask[:, :2].any()
    assert np.array_equal(Xc[:, :12], t.X[:, :12])
