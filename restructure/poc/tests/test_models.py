import numpy as np
import pytest
import torch
import torch.nn.functional as F

from explain import deletion_gap, view_shapley
from models import MODELS, ds_combine, pdf_weights, qmf_rank_loss

VIEWS = [[0, 1, 2], [3, 4], [5, 6, 7, 8]]
K = 3


def batch(n=64, seed=0):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(n, 9, generator=g), torch.randint(0, K, (n,), generator=g)


@pytest.mark.parametrize("name", sorted(MODELS))
def test_forward_gives_log_probs_and_reliability(name):
    torch.manual_seed(0)
    m = MODELS[name](VIEWS, K, n_train=64)
    x, y = batch()
    out = m(x)
    assert out["logp"].shape == (64, K)
    assert torch.allclose(out["logp"].exp().sum(1), torch.ones(64), atol=1e-4)
    if out["rel"] is not None:
        assert out["rel"].shape == (64, len(VIEWS))


@pytest.mark.parametrize("name", ["gate", "mgcecdl", "pdf"])
def test_fusion_weights_sum_to_one(name):
    m = MODELS[name](VIEWS, K, n_train=64)
    x, _ = batch()
    w = m(x)["rel"]
    assert torch.allclose(w.sum(1), torch.ones(64), atol=1e-5) and (w >= 0).all()


@pytest.mark.parametrize("name", sorted(MODELS))
def test_training_steps_reduce_loss(name):
    torch.manual_seed(0)
    m = MODELS[name](VIEWS, K, n_train=64)
    x, y = batch()
    idx = torch.arange(64)
    opt = torch.optim.AdamW(m.parameters(), 1e-2)
    m.train()
    first = None
    for step in range(60):
        loss = m.loss(m(x), y, epoch=step, idx=idx)
        first = loss.item() if first is None else first
        opt.zero_grad(); loss.backward(); opt.step()
    assert loss.item() < first


def test_ds_combine_opinion_sums_to_one_and_vacuous_is_neutral():
    alpha1 = torch.tensor([[5.0, 2.0, 1.0]])
    vacuous = torch.ones(1, 3)
    a = ds_combine(alpha1, vacuous)
    assert torch.allclose(a, alpha1, atol=1e-5)
    a2 = ds_combine(alpha1, torch.tensor([[1.0, 4.0, 2.0]]))
    S = a2.sum(1, keepdim=True)
    assert torch.allclose(((a2 - 1) / S).sum(1) + 3 / S[:, 0], torch.ones(1), atol=1e-5)


def test_pdf_relative_calibration_only_down_weights():
    conf = torch.tensor([[0.9, 0.5, 0.2]])
    probs = torch.tensor([[[0.98, 0.01, 0.01], [0.4, 0.3, 0.3], [0.34, 0.33, 0.33]]])
    w_rc = pdf_weights(conf, probs, calibrate=True)
    w_no = pdf_weights(conf, probs, calibrate=False)
    assert torch.allclose(w_rc.sum(1), torch.ones(1))
    assert w_rc[0, 0] >= w_no[0, 0] and w_rc[0, 2] <= w_no[0, 2]


def test_view_shapley_is_efficient():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(20, 9)).astype(np.float32)
    y = rng.integers(0, K, 20)
    W = rng.normal(size=(9, K))

    def proba(Z):
        e = np.exp(Z @ W)
        return e / e.sum(1, keepdims=True)

    phi = view_shapley(proba, X, y, VIEWS)
    full = proba(X)[np.arange(20), y]
    empty = proba(np.zeros_like(X))[np.arange(20), y]
    assert np.allclose(phi.sum(1), full - empty, atol=1e-6)


def test_deletion_gap_positive_when_ranking_follows_true_relevance():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(50, 9)).astype(np.float32)
    y = np.zeros(50, dtype=int)

    def proba(Z):  # only view 0 matters
        s = Z[:, 0:3].sum(1) * 0 + 3.0 * (np.abs(Z[:, 0:3]).sum(1) > 0)
        p0 = 1 / (1 + np.exp(-s))
        return np.stack([p0, (1 - p0) / 2, (1 - p0) / 2], 1)

    good = np.tile([1.0, 0.0, 0.0], (50, 1))
    bad = np.tile([0.0, 0.0, 1.0], (50, 1))
    assert deletion_gap(proba, X, y, VIEWS, good)["gap"] > 0.3
    assert deletion_gap(proba, X, y, VIEWS, bad)["gap"] < -0.3


@pytest.mark.parametrize("name", ["consensus", "consensus_nores", "consensus_noagr", "consensus_nodistill", "consensus_gce", "consensus_typ", "consensus_mreg", "consensus_mreg_gce", "consensus_mreg_nodistill"])
def test_consensus_weights_sum_to_one(name):
    m = MODELS[name](VIEWS, K, n_train=64)
    x, _ = batch()
    w = m(x)["rel"]
    assert torch.allclose(w.sum(1), torch.ones(64), atol=1e-5) and (w >= 0).all()


def test_consensus_score_cannot_shortcut_through_the_encoder():
    """The reliability score sees only detached consistency features, never the raw view."""
    m = MODELS["consensus"](VIEWS, K, n_train=64)
    x, _ = batch()
    m(x)["rel"][:, 0].sum().backward()
    enc_grads = [p.grad for p in m.enc.parameters() if p.grad is not None and p.grad.abs().sum() > 0]
    assert enc_grads == []
    assert any(p.grad is not None and p.grad.abs().sum() > 0 for p in m.score.parameters())


def test_consensus_min_residual_flags_a_swapped_view():
    """After fitting on consistent views, a view replaced by an inconsistent one gets the largest residual."""
    torch.manual_seed(0)
    g = torch.Generator().manual_seed(1)
    z = torch.randn(512, 2, generator=g)
    x = torch.cat([z @ torch.randn(2, 3, generator=g), z @ torch.randn(2, 2, generator=g), z @ torch.randn(2, 4, generator=g)], 1)
    y = (z[:, 0] > 0).long() + (z[:, 1] > 0).long()
    m = MODELS["consensus"](VIEWS, K, n_train=512)
    opt = torch.optim.AdamW(m.parameters(), 1e-2)
    m.train()
    for step in range(300):
        loss = m.loss(m(x), y, epoch=step, idx=torch.arange(512))
        opt.zero_grad(); loss.backward(); opt.step()
    m.eval()
    xs = x.clone()
    xs[:, 3:5] = x[torch.randperm(512, generator=g), 3:5]
    with torch.no_grad():
        r = m(xs)["res_min"]
    assert (r.argmax(1) == 1).float().mean() > 0.6


def test_typicality_flags_both_huge_and_zero_views():
    """Two-sided typicality: a view far above or far below its usual magnitude is atypical; a usual one is not."""
    torch.manual_seed(0)
    m = MODELS["consensus_typ"](VIEWS, K, n_train=256)
    g = torch.Generator().manual_seed(3)
    m.train()
    for _ in range(50):  # running robust statistics of each view's log energy
        m(torch.randn(256, 9, generator=g))
    m.eval()
    x = torch.randn(300, 9, generator=g)
    x[:100, 0:3] *= 5.0   # huge view 0
    x[100:200, 0:3] = 0.0  # silent view 0
    with torch.no_grad():
        z = m(x)["typ"]
    from sklearn.metrics import roc_auc_score
    flagged = np.r_[np.ones(200), np.zeros(100)]
    assert roc_auc_score(flagged[np.r_[0:100, 200:300]], z[np.r_[0:100, 200:300], 0].numpy()) > 0.95  # huge
    assert roc_auc_score(flagged[100:], z[100:, 0].numpy()) > 0.95  # silent
    assert torch.allclose(m(x)["rel"].sum(1), torch.ones(300), atol=1e-5)


def test_mgcecdl_regularisers_alone_move_weight_to_the_informative_view():
    """Without distillation, the reliability-weighted per-view loss must still pull weight to the view that predicts y."""
    torch.manual_seed(0)
    g = torch.Generator().manual_seed(5)
    n = 600
    y = torch.randint(0, K, (n,), generator=g)
    x = torch.randn(n, 9, generator=g)
    x[:, 3:5] += 3.0 * F.one_hot(y, K).float()[:, :2]  # only view 1 carries the class
    m = MODELS["consensus_mreg_nodistill"](VIEWS, K, n_train=n)
    opt = torch.optim.AdamW(m.parameters(), 1e-2)
    m.train()
    for step in range(200):
        loss = m.loss(m(x), y, epoch=step, idx=torch.arange(n))
        opt.zero_grad(); loss.backward(); opt.step()
    m.eval()
    with torch.no_grad():
        w = m(x)["rel"].mean(0)
    assert w.argmax().item() == 1 and w[1] > 0.5


# ---- fidelity to the official baseline code (audit of 2026-12-06) ----

def test_tmc_kl_annealing_finishes_within_patience():
    """TPAMI TMC anneals the KL term over 10 epochs, so early stopping cannot pick a half-annealed model."""
    assert MODELS["tmc"].annealing_epochs == 10


def test_pdf_relative_calibration_uses_distribution_uniformity():
    """Official PDF: DU_m = mean_k |p_mk - 1/K|, k_m = min(1, DU_m (M-1) / sum_{i!=m} DU_i)."""
    conf = torch.tensor([[0.7, 0.6, 0.5]])
    probs = torch.tensor([[[0.9, 0.05, 0.05], [0.5, 0.3, 0.2], [0.4, 0.35, 0.25]]])
    du = (probs - 1 / 3).abs().mean(2)
    k = (du * 2 / (du.sum(1, keepdim=True) - du)).clamp(max=1.0)
    L = -torch.log(conf)
    cb = conf + (L.sum(1, keepdim=True) - L) / L.sum(1, keepdim=True)
    assert torch.allclose(pdf_weights(conf, probs, calibrate=True), F.softmax(cb * k, 1), atol=1e-6)


def test_pdf_calibrates_only_in_test_mode():
    """Official PDF trains and selects the checkpoint without RC; RC is applied only by the final test."""
    torch.manual_seed(0)
    m = MODELS["pdf"](VIEWS, K, n_train=64)
    x, _ = batch()
    m.eval()
    with torch.no_grad():
        w_val = m(x)["rel"]
        m.test_mode = True
        w_test = m(x)["rel"]
    h, lg = m.view_logits(x)
    conf = torch.sigmoid(torch.cat([c(a) for c, a in zip(m.conf, h)], 1))
    assert torch.allclose(w_val, pdf_weights(conf, F.softmax(lg, 2), calibrate=False), atol=1e-5)
    assert torch.allclose(w_test, pdf_weights(conf, F.softmax(lg, 2), calibrate=True), atol=1e-5)


def test_qmf_rank_loss_matches_the_official_formula():
    """Official QMF (RGBD variant): history holds accumulated CE loss, min-max normalized over the whole history;
    target = sign(l1 - l2); input2 += margin / target_nonzero; MarginRankingLoss(margin=0)(c1, input2, -target)."""
    hist = torch.tensor([0.0, 4.0, 1.0, 2.0, 3.0, 0.5])
    idx = torch.tensor([1, 2, 3, 4])
    conf = torch.tensor([0.9, 0.2, 0.5, 0.4], requires_grad=True)
    h = (hist - hist.min()) / (hist.max() - hist.min())
    t1, t2 = h[idx], h[torch.roll(idx, -1)]
    target = torch.sign(t1 - t2)
    nz = torch.where(target == 0, torch.ones_like(target), target)
    ref = F.margin_ranking_loss(conf, torch.roll(conf, -1) + (t1 - t2).abs() / nz, -target, margin=0.0)
    got = qmf_rank_loss(conf, hist, idx)
    assert torch.allclose(got, ref)
    got.backward()
    assert conf.grad[0] > 0  # sample 1 has the highest past loss: its confidence is pushed down


def test_qmf_history_accumulates_per_sample_loss_and_ranks_live_energy():
    torch.manual_seed(0)
    m = MODELS["qmf"](VIEWS, K, n_train=64)
    x, y = batch()
    m.train()
    out = m(x)
    assert out["rel"].requires_grad  # the energy confidence is not detached
    idx = torch.arange(64)
    m.loss(out, y, epoch=0, idx=idx)
    expected = torch.stack([F.cross_entropy(out["lg"][:, v], y, reduction="none") for v in range(m.M)], 1)
    assert torch.allclose(m.hist[idx], expected.detach(), atol=1e-5)
