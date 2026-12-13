import numpy as np
import pytest
import torch
import torch.nn.functional as F

from identifiability import (all_view_twin, bound_twin, contribution, matched_exp_twin, pdf_covariance_terms, group_pvalue, qmf_confidence, qmf_twin, reweight, swap_class_shift,
                             tmc_additive_scores, trade_scale)
from models import MODELS
from toy import corrupt

VIEWS, K = [[0, 1], [2, 3, 4], [5], [6, 7]], 3


@pytest.fixture
def x():
    torch.manual_seed(0)
    torch.set_default_dtype(torch.float64)
    yield torch.randn(400, 8)
    torch.set_default_dtype(torch.float32)


def net_of(name):
    return MODELS[name](VIEWS, K, n_train=400).double().eval()


def test_trading_scale_keeps_the_fused_distribution(x):
    _, s = net_of("late_avg").view_logits(x)
    w, a = torch.rand(400, 4) + 0.1, torch.exp(torch.randn(400, 4))
    s2, w2 = trade_scale(s, w, a)
    p = F.softmax((w[..., None] * s).sum(1), 1)
    assert torch.allclose(F.softmax((w2[..., None] * s2).sum(1), 1), p)
    logp2 = F.log_softmax(s2, 2)  # the same holds when the views give normalised log-probabilities
    assert torch.allclose(F.softmax((w2[..., None] * logp2).sum(1), 1), p)


def test_a_softmax_gate_has_a_twin_with_the_reversed_ranking_and_the_same_classes(x):
    net = net_of("gate")
    h, _ = net.view_logits(x)
    o = net(x)
    u = torch.exp(torch.cat([r(a) for r, a in zip(net.rel, h)], 1))
    s2 = reweight(o["lp"], u, 1 / u)
    v2 = (1 / u) / (1 / u).sum(1, keepdim=True)
    z2 = (v2[..., None] * s2).sum(1)
    assert torch.equal(z2.argmax(1), o["logp"].argmax(1))
    assert torch.equal(v2.argsort(1), o["rel"].argsort(1).flip(1))
    temperature = (u.sum(1) / (1 / u).sum(1))[:, None]
    assert torch.allclose(F.log_softmax(z2, 1), F.log_softmax(temperature * o["logp"], 1))


def test_the_gate_twin_with_constants_stays_inside_the_published_architecture(x):
    net, twin = net_of("gate"), net_of("gate")
    twin.load_state_dict(net.state_dict())
    c = [30.0, 1.0, 0.05, 4.0]
    with torch.no_grad():
        for m, cm in enumerate(c):
            twin.rel[m].bias += np.log(cm)
            twin.head[m].weight /= cm
            twin.head[m].bias /= cm
    a, b = net(x), twin(x)
    assert torch.equal(a["logp"].argmax(1), b["logp"].argmax(1))
    assert (a["rel"].argmax(1) != b["rel"].argmax(1)).float().mean() > 0.5


def test_qmf_has_a_twin_with_any_confidence_and_the_same_distribution(x):
    net = net_of("qmf")
    _, s = net.view_logits(x)
    t = torch.exp(torch.randn(400, 4))
    s2 = qmf_twin(s, t)
    assert torch.allclose(qmf_confidence(s2), t)
    z2 = (qmf_confidence(s2)[..., None] * s2).sum(1)
    assert torch.allclose(F.log_softmax(z2, 1), net(x)["logp"])


def test_tmc_is_an_unweighted_sum_of_view_scores(x):
    o = net_of("tmc")(x)
    assert torch.allclose(torch.expm1(tmc_additive_scores(o["alphas"]).sum(1)) * K + 1, o["alpha"])


def test_centred_contributions_ignore_the_trades_that_change_the_weights(x):
    net = net_of("qmf")
    _, s = net.view_logits(x)
    T = qmf_confidence(s)[..., None] * s
    s2 = qmf_twin(s, torch.exp(torch.randn(400, 4)))
    offsets = torch.randn(4, K)
    offsets = offsets - offsets.mean(0, keepdim=True)  # sums to zero over the views
    T2 = qmf_confidence(s2)[..., None] * s2 + offsets
    cls = T.sum(1).argmax(1)
    assert torch.allclose(F.softmax(T2.sum(1), 1), F.softmax(T.sum(1), 1))
    assert not torch.allclose(contribution(T2, cls), contribution(T, cls))  # offsets move the raw contribution
    assert torch.allclose(contribution(T2, cls, T2.mean(0)), contribution(T, cls, T.mean(0)))


def test_an_own_view_score_cannot_see_a_swap_between_balanced_classes():
    from sklearn.metrics import roc_auc_score

    rng = np.random.default_rng(0)
    y = np.repeat([0, 1, 2], 4000)
    assert swap_class_shift(y) == pytest.approx(0)
    X = rng.normal(size=(len(y), 8)) + y[:, None]
    Xc, mask = corrupt(X, y, VIEWS, "swap", 1, rng)
    own = np.stack([(Xc[:, v] ** 2).sum(1) for v in VIEWS], 1)
    for m in range(4):
        assert abs(roc_auc_score(mask[:, m], own[:, m]) - 0.5) < 0.02


def test_group_pvalues_hold_the_level_under_strong_within_group_dependence_and_row_pvalues_do_not():
    rng = np.random.default_rng(1)
    level = {"group": [], "row": []}
    for _ in range(3000):
        size = rng.integers(1, 20, 41)
        g = np.repeat(np.arange(41), size)
        s = rng.normal(size=41)[g] + 0.1 * rng.normal(size=len(g))
        test = rng.choice(np.where(g == 40)[0], 1)
        cal = g < 40
        level["group"].append(group_pvalue(s[cal], g[cal], s[test])[0] <= 0.05)
        level["row"].append(group_pvalue(s[cal], np.arange(cal.sum()), s[test])[0] <= 0.05)
    assert np.mean(level["group"]) <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / 3000)
    assert np.mean(level["row"]) > np.mean(level["group"])


def test_group_pvalue_equals_its_definition():
    rng = np.random.default_rng(2)
    cal, g, s = rng.integers(0, 6, 50).astype(float), rng.integers(0, 7, 50), np.arange(-1.0, 8.0)
    want = [(1 + sum((cal[g == k] >= t).mean() for k in np.unique(g))) / (len(np.unique(g)) + 1) for t in s]
    assert np.allclose(group_pvalue(cal, g, s), want)


# Proposition 6: the covariance terms of the QMF and PDF bounds are not functions of the classifier.

def _bound_sample():
    rng = np.random.default_rng(0)
    y = rng.choice([-1.0, 1.0], 5000)
    eta = np.stack([1.5 * (y + rng.uniform(0.3, 3, 5000) * rng.standard_normal(5000)),
                    1.2 * (0.6 * y + rng.uniform(0.3, 3, 5000) * rng.standard_normal(5000))], 1)
    return y, eta, np.abs(eta[:, 0]) < 1.0


def _cov(a, b):
    return float((a * b).mean() - a.mean() * b.mean())


def _logistic(s, y):
    return np.logaddexp(0.0, -y * s)


def test_bound_twin_keeps_every_fused_and_unimodal_decision():
    y, eta, in_a = _bound_sample()
    for eps in (1e-1, 1e-3, 1e-5):
        pi, eta2, _ = bound_twin(eta, 0.5, in_a, eps)
        assert np.allclose(pi.sum(1), 1.0) and (pi > 0).all()
        assert (np.sign((pi * eta2).sum(1)) == np.sign((0.5 * eta).sum(1))).all()
        assert (np.sign(eta2) == np.sign(eta)).all()


def test_bound_twin_keeps_the_mean_weights_of_the_static_fusion():
    y, eta, in_a = _bound_sample()
    for omega1 in (0.3, 0.5):
        pi, _, _ = bound_twin(eta, omega1, in_a, 1e-4)
        assert np.isclose(pi[:, 0].mean(), omega1) and np.isclose(pi[:, 1].mean(), 1 - omega1)


def test_bound_twin_covariances_follow_proposition_6():
    y, eta, in_a = _bound_sample()
    omega1 = 0.5
    wrong = in_a & (y * eta[:, 0] < 0)
    lead = omega1 * np.mean(np.abs(eta[:, 0]) * wrong)
    assert lead > 0
    for eps in (1e-4, 1e-6):
        pi, eta2, _ = bound_twin(eta, omega1, in_a, eps)
        l1 = _logistic(eta2[:, 0], y)
        own, cross = _cov(pi[:, 0], l1), _cov(pi[:, 1], l1)
        assert own < 0 < cross and np.isclose(cross, -own)
        assert abs(own * eps / (-omega1 * lead) - 1) < 1e-2          # Cov = -(omega1^2 / eps) E[|eta_1| 1_W] + O(1)
        assert abs(l1.mean() * eps / lead - 1) < 1e-2                 # E[l'_1] = (omega1 / eps) E[|eta_1| 1_W] + O(1)
        assert (pi[:, 0] * l1).mean() < 10                            # E[pi_1 l'_1] stays bounded


def test_static_fusion_has_zero_covariance_for_the_same_classifier():
    y, eta, _ = _bound_sample()
    l1 = _logistic(eta[:, 0], y)
    assert _cov(np.full(len(y), 0.5), l1) == pytest.approx(0.0, abs=1e-12)


def test_simplex_weights_make_the_cross_covariances_a_function_of_the_own_ones():
    """Lemma 6.1: with weights on the simplex, PDF's covariance part equals sum_m Cov(w_m, L_m) and AC = M times it."""
    rng = np.random.default_rng(1)
    w = rng.dirichlet(np.ones(4), 3000)
    L = rng.exponential(1.0, (3000, 4)) + w[:, ::-1]
    own = sum(_cov(w[:, m], L[:, m]) for m in range(4))
    for m in range(4):
        assert abs(sum(_cov(w[:, j], L[:, m]) for j in range(4))) < 1e-12
    part, ac = pdf_covariance_terms(w, L)
    assert np.isclose(part, own) and np.isclose(ac, 4 * own)


def test_plus_minus_one_outputs_fix_the_weighted_unimodal_loss():
    """Lemma 6.2: with outputs in {-1, 1} and simplex weights, sum_m w_m L(f_m, y) depends only on the fused f and y."""
    rng = np.random.default_rng(2)
    y = rng.choice([-1.0, 1.0], 2000)
    f = rng.choice([-1.0, 1.0], (2000, 3))
    w = rng.dirichlet(np.ones(3), 2000)
    fused = (w * f).sum(1)
    lhs = (w * _logistic(f, y[:, None])).sum(1)
    rhs = (1 + fused) / 2 * _logistic(1.0, y) + (1 - fused) / 2 * _logistic(-1.0, y)
    assert np.allclose(lhs, rhs)


def test_two_view_twin_meets_both_views_with_matched_means():
    """The two-view illustration of Section 9.5: targets omega_m c_m exp(-|eta_m|), with c_1 set so that E[w'] = (1/2, 1/2),
    keep every decision and give Cov(w'_m, L'_m) < 0 < Cov(w'_m, L'_j) for both views."""
    y, eta, _ = _bound_sample()
    pi, eta2 = matched_exp_twin(eta)
    assert np.allclose(pi.mean(0), 0.5)
    assert (np.sign((pi * eta2).sum(1)) == np.sign(eta.sum(1))).all()
    L = _logistic(eta2, y[:, None])
    for m in range(2):
        assert _cov(pi[:, m], L[:, m]) < 0 < _cov(pi[:, 1 - m], L[:, m])


def _multiclass_sample(n=200_000, seed=7):
    """M = 3 views, K = 3 classes; view m is noisier on its set A_m = {u_m < 0.4}, a nuisance feature of x^(m)."""
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 3, n)
    u = rng.random((n, 3))
    in_a = u < 0.4
    noise = rng.normal(0.0, 1.0, (n, 3, 3)) * np.where(in_a, 3.0, 1.0)[:, :, None]
    eta = 2.0 * np.eye(3)[y][:, None, :] + noise
    return y, eta, in_a


def _cross_entropy(eta, y):
    s = eta - eta.max(-1, keepdims=True)
    return np.log(np.exp(s).sum(-1)) - np.take_along_axis(s, y[:, None, None].repeat(eta.shape[1], 1), -1)[..., 0]


def test_all_view_twin_keeps_decisions_and_mean_weights():
    """Proposition 7: the twin keeps the fused and the per-view argmax on every sample and E[w'_m] = omega_m for every view."""
    y, eta, in_a = _multiclass_sample()
    omega = np.array([0.5, 0.3, 0.2])
    w, eta2 = all_view_twin(eta, in_a, omega, 1e-5)
    assert np.allclose(w.mean(0), omega, atol=1e-9)
    z = (omega[None, :, None] * eta).sum(1)
    z2 = (w[:, :, None] * eta2).sum(1)
    assert (z.argmax(-1) == z2.argmax(-1)).all() and (eta.argmax(-1) == eta2.argmax(-1)).all()


def test_all_view_twin_makes_every_own_covariance_negative_at_the_stated_rate():
    """Proposition 7: Cov(w'_m, L'_m) = (omega_m / eps)(a_m - b_m) + O(1) < 0 for every m at once, with
    a_m = E[delta_m 1_F], b_m = E[delta_m 1_{E_m}], and the other weights covary positively with L'_m in sum."""
    y, eta, in_a = _multiclass_sample()
    omega, eps = np.array([0.5, 0.3, 0.2]), 1e-5
    w, eta2 = all_view_twin(eta, in_a, omega, eps)
    L = _cross_entropy(eta2, y)
    delta = eta.max(-1) - np.take_along_axis(eta, y[:, None, None].repeat(3, 1), -1)[..., 0]
    f = in_a.all(1)
    for m in range(3):
        lead = omega[m] / eps * ((delta[:, m] * f).mean() - (delta[:, m] * in_a[:, m]).mean())
        own = _cov(w[:, m], L[:, m])
        assert lead < 0 and abs(own / lead - 1) < 0.01
        assert sum(_cov(w[:, j], L[:, m]) for j in range(3) if j != m) > 0


def test_all_view_twin_does_not_lower_the_qmf_core():
    """The twin meets QMF Theorem 2's premise for every view, yet its core sum_m E[w'_m L'_m] exceeds the static one."""
    y, eta, in_a = _multiclass_sample()
    omega = np.array([0.5, 0.3, 0.2])
    static = (omega * _cross_entropy(eta, y)).sum(1).mean()
    w, eta2 = all_view_twin(eta, in_a, omega, 1e-3)
    assert (w * _cross_entropy(eta2, y)).sum(1).mean() > static


def test_all_view_twin_refuses_when_no_mean_matching_constants_exist():
    """Condition (Ec. 15): a view outside its set too rarely cannot carry its mean weight."""
    y, eta, in_a = _multiclass_sample(20_000)
    in_a[:, 0] = np.random.default_rng(3).random(20_000) < 0.9
    with pytest.raises(ValueError):
        all_view_twin(eta, in_a, np.array([0.8, 0.1, 0.1]), 1e-5)


def test_all_view_twin_fused_risk_grows_at_the_stated_rate():
    """Corollary 7: same decisions on every sample, yet the fused cross-entropy of the twin is eps^-1 E[Lambda_z 1_N] + O(1),
    with Lambda_z the margin of the fused score and N the event that every view is inside its set."""
    y, eta, in_a = _multiclass_sample()
    omega, eps = np.array([0.5, 0.3, 0.2]), 1e-5
    w, eta2 = all_view_twin(eta, in_a, omega, eps)
    z = (omega[None, :, None] * eta).sum(1)
    z2 = (w[:, :, None] * eta2).sum(1)
    assert (z.argmax(-1) == z2.argmax(-1)).all()
    risk = _cross_entropy(z2[:, None, :], y)[:, 0].mean()
    margin = z.max(-1) - z[np.arange(len(y)), y]
    lead = (margin * in_a.all(1)).mean() / eps
    assert lead > 0 and abs(risk / lead - 1) < 0.01
    assert risk > 100 * _cross_entropy(z[:, None, :], y)[:, 0].mean()
