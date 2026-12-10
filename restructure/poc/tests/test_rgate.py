"""Tests for the decoupled keep-gate fusion (RGate) and the training-corruption masks."""
import torch
import torch.nn.functional as F

from models import MODELS
from run import augment, augment_generic

VIEWS = [[0, 1, 2], [3, 4], [5, 6, 7, 8]]


def test_augment_returns_the_mask_of_the_views_it_corrupted():
    x = torch.zeros(400, 9)
    xb, mask = augment(x, VIEWS, torch.Generator().manual_seed(0), return_mask=True)
    for m, idx in enumerate(VIEWS):
        changed = (xb[:, idx] != 0).any(1)
        assert torch.equal(changed, mask[:, m])
    assert (mask.sum(1) < len(VIEWS)).all()  # never every view
    assert 0.3 < mask.any(1).float().mean() < 0.7  # about half the samples


def test_generic_augment_uses_noise_zeroing_and_within_batch_swaps():
    torch.manual_seed(0)
    x = torch.randn(600, 9) + 5.0  # no exact zeros, and far from the noise scale
    xb, mask = augment_generic(x, VIEWS, torch.Generator().manual_seed(1))
    zeroed = torch.stack([(xb[:, idx] == 0).all(1) for idx in VIEWS], 1)
    same = torch.stack([(xb[:, idx] == x[:, idx]).all(1) for idx in VIEWS], 1)
    assert (zeroed & mask).any() and not (zeroed & ~mask).any()
    assert torch.equal(same, ~mask)  # an untouched view is exactly the original, a corrupted one never is


def test_rgate_gates_are_independent_per_view_and_in_the_unit_interval():
    m = MODELS["rgate"](VIEWS, 3)
    m.eval()
    with torch.no_grad():
        g = m(torch.randn(16, 9))["rel"]
    assert g.shape == (16, 3) and (g > 0).all() and (g < 1).all()
    assert not torch.allclose(g.sum(1), torch.ones(16))


def test_rgate_with_open_gates_is_the_uniform_product_of_experts():
    torch.manual_seed(0)
    m = MODELS["rgate"](VIEWS, 3)
    m.eval()
    with torch.no_grad():
        m.score[-1].weight.zero_()
        m.score[-1].bias.fill_(30.0)  # every gate ~ 1
        x = torch.randn(8, 9)
        out = m(x)
        _, lg = m.view_logits(x)
        ref = F.log_softmax(F.log_softmax(lg, 2).mean(1), 1)
    assert torch.allclose(out["logp"], ref, atol=1e-4)


def test_rgate_closed_gate_removes_the_view_from_the_fusion():
    torch.manual_seed(0)
    m = MODELS["rgate"](VIEWS, 3)
    m.eval()
    x = torch.randn(8, 9)
    with torch.no_grad():
        _, lg = m.view_logits(x)
        lp = F.log_softmax(lg, 2)
        g = torch.tensor([1.0, 0.0, 1.0]).expand(8, 3)
        ref = F.log_softmax((lp[:, [0, 2]]).mean(1), 1)
        assert torch.allclose(m.fuse(lp, g), ref, atol=1e-5)


def test_supervised_gate_loss_rewards_gates_that_match_the_corruption_mask():
    torch.manual_seed(0)
    m = MODELS["rgate_sup"](VIEWS, 3)
    x, y = torch.randn(32, 9), torch.randint(0, 3, (32,))
    mask = torch.zeros(32, 3, dtype=torch.bool)
    mask[:16, 1] = True
    out = m(x)
    m.aug_mask = mask
    base = m.loss(out, y)
    good = dict(out, rel=torch.where(mask, 0.01, 0.99), gate_logit=torch.where(mask, -4.6, 4.6))
    bad = dict(out, rel=torch.where(mask, 0.99, 0.01), gate_logit=torch.where(mask, 4.6, -4.6))
    assert m.loss(good, y) < base < m.loss(bad, y)


def test_unsupervised_rgate_ignores_the_mask():
    torch.manual_seed(0)
    m = MODELS["rgate"](VIEWS, 3)
    x, y = torch.randn(32, 9), torch.randint(0, 3, (32,))
    out = m(x)
    m.aug_mask = torch.ones(32, 3, dtype=torch.bool)
    a = m.loss(out, y)
    m.aug_mask = torch.zeros(32, 3, dtype=torch.bool)
    assert torch.isclose(a, m.loss(out, y))


def test_missing_aware_target_marks_an_all_zero_view_as_unreliable():
    torch.manual_seed(0)
    m = MODELS["rgate2"](VIEWS, 3)
    x, y = torch.randn(32, 9), torch.randint(0, 3, (32,))
    x[:16, 3:5] = 0.0  # view 1 naturally missing (imputed) in half the batch
    m.aug_mask = torch.zeros(32, 3, dtype=torch.bool)
    out = m(x)
    assert torch.equal(out["zero_view"][:, 1], torch.arange(32) < 16)
    closed = dict(out, gate_logit=torch.where(out["zero_view"], -4.6, 4.6))
    opened = dict(out, gate_logit=torch.full_like(out["gate_logit"], 4.6))
    assert m.loss(closed, y) < m.loss(opened, y)


def test_per_view_weight_zero_trains_only_the_fused_prediction():
    torch.manual_seed(0)
    m = MODELS["rgate2"](VIEWS, 3)
    m.aug_mask = torch.zeros(8, 3, dtype=torch.bool)
    x, y = torch.randn(8, 9), torch.randint(0, 3, (8,))
    out = m(x)
    sup = F.binary_cross_entropy_with_logits(out["gate_logit"], torch.ones(8, 3))
    assert torch.isclose(m.loss(out, y), F.nll_loss(out["logp"], y) + sup)


def test_probes_feed_the_agreement_features_without_gradient_into_the_encoders():
    torch.manual_seed(0)
    m = MODELS["rgate3"](VIEWS, 3)
    m.aug_mask = torch.zeros(16, 3, dtype=torch.bool)
    x, y = torch.randn(16, 9), torch.randint(0, 3, (16,))
    out = m(x)
    assert out["lp_probe"].shape == (16, 3, 3)
    probe_ce = -out["lp_probe"].gather(2, y[:, None, None].expand(-1, 3, 1)).mean()
    m.zero_grad()
    probe_ce.backward()
    assert all(p.grad is None or p.grad.abs().sum() == 0 for p in m.enc.parameters())
    assert any(p.grad is not None and p.grad.abs().sum() > 0 for p in m.probe.parameters())


def test_probe_loss_is_part_of_the_training_loss():
    torch.manual_seed(0)
    m = MODELS["rgate3"](VIEWS, 3)
    m.aug_mask = torch.zeros(8, 3, dtype=torch.bool)
    x, y = torch.randn(8, 9), torch.randint(0, 3, (8,))
    out = m(x)
    sup = F.binary_cross_entropy_with_logits(out["gate_logit"], torch.ones(8, 3))
    probe = -out["lp_probe"].gather(2, y[:, None, None].expand(-1, 3, 1))[..., 0].mean(0).sum()
    assert torch.isclose(m.loss(out, y), F.nll_loss(out["logp"], y) + sup + probe)


def test_correctness_target_halves_the_target_of_a_clean_view_whose_probe_is_wrong():
    torch.manual_seed(0)
    m = MODELS["rgate3_cor"](VIEWS, 3)
    mask = torch.zeros(4, 3, dtype=torch.bool)
    mask[0, 2] = True
    m.aug_mask = mask
    out = m(torch.randn(4, 9))
    y = out["lp_probe"].argmax(2)[:, 0]  # view 0's probe is right by construction
    t = m.gate_target(out, y)
    assert torch.all(t[:, 0] == 1.0)
    assert t[0, 2] == 0.0
    wrong = out["lp_probe"].argmax(2) != y[:, None]
    assert torch.all(t[wrong & ~mask] == 0.5)


def test_typicality_dropout_hides_the_feature_only_in_training():
    torch.manual_seed(0)
    m = MODELS["rgate4"](VIEWS, 3)
    m.typ_drop = 1.0
    x = torch.randn(16, 9) * 5
    m.train()
    f_tr, _, _ = m.features(x)
    assert torch.all(f_tr[..., 1] == 0)  # column 0 entropy, column 1 log1p(typicality)
    m.eval()
    f_ev, _, _ = m.features(x)
    assert torch.any(f_ev[..., 1] != 0)


def test_conflict_factor_only_reduces_views_below_their_uniform_share():
    torch.manual_seed(0)
    m = MODELS["rgate5"](VIEWS, 3)
    m.eval()
    with torch.no_grad():
        m.score_c[-1].weight.zero_()
        m.score_c[-1].bias.zero_()  # uniform conflict scores -> factor 1 everywhere
        out = m(torch.randn(8, 9))
    assert torch.allclose(out["rel"], out["gate"], atol=1e-6)
    c = torch.tensor([[2.0, 0.0, -3.0]])
    f = m.conflict_factor(c)
    assert f[0, 0] == 1.0 and f[0, 2] < 0.1 and 0 < f[0, 1] <= 1.0


def test_conflict_head_is_trained_towards_the_view_that_predicts_the_label():
    torch.manual_seed(0)
    m = MODELS["rgate5"](VIEWS, 3)
    m.aug_mask = torch.zeros(16, 3, dtype=torch.bool)
    x, y = torch.randn(16, 9), torch.randint(0, 3, (16,))
    out = m(x)
    lt = out["lp_probe"].gather(2, y[:, None, None].expand(-1, 3, 1))[..., 0].detach()
    tgt = F.softmax(lt / m.conflict_tau, 1)
    good = dict(out, conflict_logit=torch.log(tgt))
    bad = dict(out, conflict_logit=-torch.log(tgt))
    assert m.loss(good, y) < m.loss(bad, y)


def test_explanation_variant_reports_gate_times_relative_share_and_fuses_like_rgate5_t2():
    torch.manual_seed(0)
    base = MODELS["rgate5_t2"](VIEWS, 3)
    expl = MODELS["rgate5_t2x"](VIEWS, 3)
    expl.load_state_dict(base.state_dict())
    base.eval(), expl.eval()
    x = torch.randn(8, 9)
    with torch.no_grad():
        ob, oe = base(x), expl(x)
    assert torch.allclose(ob["logp"], oe["logp"])  # fusion unchanged
    share = 3 * F.softmax(oe["conflict_logit"], 1)
    assert torch.allclose(oe["rel"], oe["gate"] * share, atol=1e-6)  # unclamped: ranks clean views too
    assert not torch.allclose(oe["rel"], ob["rel"])


def test_fusion_space_shapley_is_exact_and_efficient():
    from models import fusion_shapley
    torch.manual_seed(0)
    lp = F.log_softmax(torch.randn(5, 3, 4), 2)
    w = torch.rand(5, 3)
    y = torch.randint(0, 4, (5,))
    phi = fusion_shapley(lp, w, y)
    full = F.softmax((w[..., None] * lp).sum(1), 1).gather(1, y[:, None])[:, 0]
    assert torch.allclose(phi.sum(1), full - 0.25, atol=1e-5)  # efficiency: sum = v(all) - v(empty), v(empty) = 1/K
    w0 = w.clone()
    w0[:, 1] = 0
    assert torch.allclose(fusion_shapley(lp, w0, y)[:, 1], torch.zeros(5), atol=1e-6)  # null view gets zero


def test_relevance_head_reports_gate_times_share_and_is_trained_towards_fusion_shapley():
    from models import fusion_shapley
    torch.manual_seed(0)
    m = MODELS["rgate6"](VIEWS, 3)
    m.aug_mask = torch.zeros(16, 3, dtype=torch.bool)
    x, y = torch.randn(16, 9), torch.randint(0, 3, (16,))
    out = m(x)
    assert torch.allclose(out["rel"], out["gate"] * 3 * F.softmax(out["rel_logit"], 1), atol=1e-6)
    tgt = F.softmax(fusion_shapley(out["lp"].detach(), out["weight"].detach(), y) / m.rel_tau, 1)
    good = dict(out, rel_logit=torch.log(tgt))
    bad = dict(out, rel_logit=-torch.log(tgt))
    assert m.loss(good, y) < m.loss(bad, y)


def test_tempered_conflict_factor_is_unclamped_power_of_the_relative_share():
    torch.manual_seed(0)
    c = torch.tensor([[2.0, 0.0, -3.0]])
    share = 3 * F.softmax(c, 1)
    for name, beta in (("rgate7_b25", 0.25), ("rgate7_b50", 0.5), ("rgate7_b100", 1.0)):
        m = MODELS[name](VIEWS, 3)
        assert torch.allclose(m.conflict_factor(c), share ** beta)
        m.eval()
        with torch.no_grad():
            out = m(torch.randn(8, 9))
        assert torch.allclose(out["rel"], out["gate"] * m.conflict_factor(out["conflict_logit"]), atol=1e-6)
    assert torch.allclose(MODELS["rgate5_t2"](VIEWS, 3).conflict_factor(c), share.clamp(max=1.0))  # default unchanged


def test_loss_optimal_weights_favour_the_view_that_supports_the_label_and_stay_on_the_scaled_simplex():
    from models import loss_optimal_weights
    lp = torch.log(torch.tensor([[[0.8, 0.1, 0.1], [0.1, 0.8, 0.1], [0.34, 0.33, 0.33]]]))  # views: right, wrong, flat
    y = torch.tensor([0])
    w = loss_optimal_weights(lp, y, lam=0.5)
    assert torch.allclose(w.sum(1), torch.tensor([3.0]), atol=1e-4) and (w >= 0).all()
    assert w[0, 0] > w[0, 2] > w[0, 1]
    nll = lambda v: -F.log_softmax((v[..., None] * lp).sum(1), 1)[0, 0]  # noqa: E731
    assert nll(w) < nll(torch.ones(1, 3))  # better than uniform weights
    assert torch.allclose(loss_optimal_weights(lp, y, lam=1e4), torch.ones(1, 3), atol=1e-2)  # strong prior -> uniform


def test_two_channel_output_reports_pseudo_label_loss_optimal_relevance_in_eval_only():
    from models import loss_optimal_weights
    torch.manual_seed(0)
    m = MODELS["rgate9"](VIEWS, 3)
    x = torch.randn(8, 9)
    m.eval()
    with torch.no_grad():
        out = m(x)
    expected = loss_optimal_weights(out["lp"], out["logp"].argmax(1), 0.3)
    assert torch.allclose(out["relevance"], expected)
    assert torch.allclose(out["rel"], out["gate"] * m.conflict_factor(out["conflict_logit"]))  # failure channel unchanged
    m.train()
    assert "relevance" not in m(x)


def test_view_subset_regulariser_adds_a_fused_nll_on_a_random_view_subset():
    torch.manual_seed(0)
    base, vd = MODELS["rgate9"](VIEWS, 3), MODELS["rgate9_vdrop"](VIEWS, 3)
    vd.load_state_dict(base.state_dict())
    for m in (base, vd):
        m.aug_mask = torch.zeros(16, 3, dtype=torch.bool)
    x, y = torch.randn(16, 9), torch.randint(0, 3, (16,))
    torch.manual_seed(1)
    lb = base.loss(base(x), y)
    torch.manual_seed(1)
    lv = vd.loss(vd(x), y)
    assert lv > lb  # an extra non-negative NLL term


def test_predict_exposes_the_relevance_channel():
    import numpy as np
    from run import train_torch
    rng = np.random.default_rng(0)
    X, y = rng.normal(size=(60, 9)).astype(np.float32), rng.integers(0, 3, 60)
    predict, _ = train_torch("rgate9", VIEWS, 3, X[:40], y[:40], X[40:], y[40:], 0, "clean")
    r = predict.relevance(X[40:])
    assert r.shape == (20, 3) and np.allclose(r.sum(1), 3, atol=1e-3)


def test_rgate10_keeps_the_rgate9_vdrop_fusion_and_reports_the_probe_agreement_reliability():
    import torch

    from models import MODELS

    torch.manual_seed(0)
    views = [list(range(m * 4, (m + 1) * 4)) for m in range(3)]
    a = MODELS["rgate9_vdrop"](views, 3).eval()
    b = MODELS["rgate10"](views, 3).eval()
    b.load_state_dict({**a.state_dict(), **{k: v for k, v in b.state_dict().items() if k.startswith("etyp.")}})
    x = torch.randn(8, 12)
    x[:2, 4:8] = 0.0  # view 1 missing in two samples
    oa, ob = a(x), b(x)
    assert torch.allclose(oa["logp"], ob["logp"]) and torch.allclose(oa["weight"], ob["weight"])
    assert (ob["rel"][:2].argmin(1) == 1).all()
    assert torch.allclose(ob["relevance"], oa["relevance"])


def test_relevance_channel_reads_the_two_channel_output_and_falls_back_to_the_reliability():
    import numpy as np

    from real import relevance_channel

    def predict(X):
        return None, np.zeros((len(X), 2))

    X = np.ones((3, 4))
    rel = np.full((3, 2), 7.0)
    assert relevance_channel(predict, X, rel) is rel
    predict.relevance = lambda Z: np.full((len(Z), 2), 1.0)
    assert (relevance_channel(predict, X, rel) == 1.0).all()
