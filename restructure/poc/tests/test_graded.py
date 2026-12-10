"""Tests for the graded-quality synthetic set and the supervised (cross-fitted) relevance estimator."""
import numpy as np

from synth_graded import BAD_MISLEAD, BAD_NOISE, GOOD, MEDIUM, make_graded


def test_graded_set_has_known_per_sample_view_quality_and_at_least_one_good_view():
    g = make_graded(seed=0, n=3000)
    assert g.X.shape == (3000, 5 * 8) and g.quality.shape == (3000, 5)
    assert set(np.unique(g.quality)) == {GOOD, MEDIUM, BAD_NOISE, BAD_MISLEAD}
    assert ((g.quality == GOOD).sum(1) >= 1).all()
    frac = np.bincount(g.quality.ravel(), minlength=4) / g.quality.size
    assert 0.3 < frac[GOOD] < 0.55 and 0.2 < frac[MEDIUM] < 0.4 and 0.08 < frac[BAD_NOISE] < 0.22


def test_good_views_sit_on_the_true_prototype_and_misleading_views_on_a_wrong_one():
    g = make_graded(seed=1, n=3000)
    for m, idx in enumerate(g.views):
        d = ((g.X[:, idx][:, None, :] - g.prototypes[m][None]) ** 2).sum(2)  # (N, K) distance to each prototype
        nearest = d.argmin(1)
        good, mis = g.quality[:, m] == GOOD, g.quality[:, m] == BAD_MISLEAD
        assert (nearest[good] == g.y[good]).mean() > 0.6
        assert (nearest[mis] == g.y[mis]).mean() < 0.2
        assert (g.wrong_class[mis, m] != g.y[mis]).all()


def test_supervised_relevance_returns_per_view_weights_on_the_scaled_simplex():
    from relevance import fit_suprel

    g = make_graded(seed=2, n=600)
    tr, va, te = np.arange(0, 360), np.arange(360, 450), np.arange(450, 600)
    predict, _, _ = fit_suprel("rgate9", g.views, 3, g.X[tr], g.y[tr], g.X[va], g.y[va], seed=0, regime="clean",
                               lr=3e-3, n_inner=2, est_epochs=20)
    p, rel = predict(g.X[te])
    r = predict.relevance(g.X[te])
    assert p.shape == (150, 3) and rel.shape == (150, 5)
    assert r.shape == (150, 5) and np.allclose(r.sum(1), 5, atol=1e-4) and (r > 0).all()


def test_bayes_posterior_is_normalized_and_flags_bad_views_above_chance():
    from sklearn.metrics import roc_auc_score

    from synth_graded import bayes_posterior

    g = make_graded(seed=3, n=1500)
    py, pz = bayes_posterior(g, g.X)
    assert py.shape == (1500, 3) and pz.shape == (1500, 5, 4)
    assert np.allclose(py.sum(1), 1) and np.allclose(pz.sum(2), 1)
    assert (py.argmax(1) == g.y).mean() > 0.6
    bad = np.isin(g.quality, (BAD_NOISE, BAD_MISLEAD))
    assert roc_auc_score(bad.ravel(), (pz[..., BAD_NOISE] + pz[..., BAD_MISLEAD]).ravel()) > 0.75
    assert (pz[..., GOOD] == 0).all(1).sum() == 0  # every sample keeps a GOOD view possible


def test_poe_agree_leaves_missing_views_out_of_the_product_and_ranks_them_least_reliable():
    import torch

    from models import PoEAgree

    torch.manual_seed(0)
    views = [list(range(m * 4, (m + 1) * 4)) for m in range(3)]
    net = PoEAgree(views, 3).eval()
    x = torch.randn(6, 12)
    x[:, 4:8] = 0.0  # view 1 missing
    out = net(x)
    expected = torch.log_softmax(out["lp"][:, [0, 2]].sum(1), 1)
    assert torch.allclose(out["logp"], expected, atol=1e-5)
    assert (out["rel"].argmin(1) == 1).all()
    assert (out["weight"][:, 1] == 0).all() and (out["weight"][:, [0, 2]] == 1).all()


def test_poe_agree_scores_a_view_that_contradicts_the_others_lower():
    import torch

    from models import PoEAgree

    net = PoEAgree([[0], [1], [2]], 3).eval()
    lp = torch.log(torch.tensor([[[0.8, 0.1, 0.1], [0.7, 0.2, 0.1], [0.05, 0.9, 0.05]]]))
    with torch.no_grad():
        for m, hd in enumerate(net.head):  # constant heads emitting the chosen per-view posteriors
            hd.weight.zero_(); hd.bias.copy_(lp[0, m])
        out = net(torch.ones(1, 3))
    assert out["agree"][0].argmin().item() == 2
