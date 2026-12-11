"""Multi-view fusion models for the proof of concept.

Every model maps a standardized input X (N, P) and a list of view column indices to
``{"logp": (N, K) fused log-probabilities, "rel": (N, M) per-view reliability score or None}``
and exposes ``loss(out, y, epoch, idx)``.

Published baselines are reimplemented with a shared encoder and harness; their method equations were audited
against the official code on 2026-12-06 and the mismatches fixed (see REPLICATION.md):

* TMC   - Han et al., Trusted Multi-View Classification, ICLR 2021 (Dirichlet evidence, reduced Dempster-Shafer).
* QMF   - Zhang et al., Provable Dynamic Fusion for Low-Quality Multimodal Data, ICML 2023 (energy confidence,
          ranking regularizer on accumulated per-sample loss).
* PDF   - Cao et al., Predictive Dynamic Fusion, ICML 2024 (mono- and holo-confidence, relative calibration).

``gate`` and ``mgcecdl`` follow the thesis chapter 9 equations as reimplemented in restructure/pilot/mg_aug.py
(the latent correlation term L_corr is omitted).
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn
import torch.nn.functional as F

HID, LAT = 64, 32


def encoder(d: int) -> nn.Module:
    return nn.Sequential(nn.Linear(d, HID), nn.BatchNorm1d(HID), nn.ReLU(), nn.Linear(HID, LAT), nn.ReLU())


class Base(nn.Module):
    def __init__(self, views, K, n_train=0):
        super().__init__()
        self.views, self.K, self.M = [list(v) for v in views], K, len(views)
        self.enc = nn.ModuleList([encoder(len(v)) for v in self.views])
        self.head = nn.ModuleList([nn.Linear(LAT, K) for _ in self.views])
        self.test_mode = False  # set by the runner for final test predictions only

    def view_logits(self, x):
        h = [e(x[:, v]) for e, v in zip(self.enc, self.views)]
        return h, torch.stack([hd(a) for hd, a in zip(self.head, h)], 1)  # (N, M, K)


class Concat(nn.Module):
    def __init__(self, views, K, n_train=0):
        super().__init__()
        P = sum(len(v) for v in views)
        self.net = nn.Sequential(encoder(P), nn.Linear(LAT, K))

    def forward(self, x):
        return {"logp": F.log_softmax(self.net(x), 1), "rel": None}

    def loss(self, out, y, epoch=0, idx=None):
        return F.nll_loss(out["logp"], y)


class LateAvg(Base):
    """Uniform product of experts: mean of per-view log-probabilities, renormalized."""

    def forward(self, x):
        _, lg = self.view_logits(x)
        lp = F.log_softmax(lg, 2)
        return {"logp": F.log_softmax(lp.mean(1), 1), "rel": None, "lp": lp}

    def loss(self, out, y, epoch=0, idx=None):
        return F.nll_loss(out["logp"], y)


def gce(logp_true, q):
    return (1 - torch.exp(q * logp_true)) / q if q > 0 else -logp_true


class Gate(Base):
    """Thesis M-GCECDL fusion: softmax reliability over views, reliability-weighted product of experts."""

    def __init__(self, views, K, n_train=0, full=False, q=0.605, T=1.0):
        super().__init__(views, K, n_train)
        self.rel = nn.ModuleList([nn.Linear(LAT, 1) for _ in self.views])
        self.full, self.q, self.T = full, q, T

    def forward(self, x):
        h, lg = self.view_logits(x)
        lp = F.log_softmax(lg, 2)
        v = F.softmax(torch.cat([r(a) for r, a in zip(self.rel, h)], 1) / self.T, 1)
        return {"logp": F.log_softmax((v[..., None] * lp).sum(1), 1), "rel": v, "lp": lp}

    def loss(self, out, y, epoch=0, idx=None):
        f, lp, v = out["logp"], out["lp"], out["rel"]
        if not self.full:
            return F.nll_loss(f, y)
        q = self.q
        l = gce(f.gather(1, y[:, None])[:, 0], q).mean()
        lt = lp.gather(2, y[:, None, None].expand(-1, lp.shape[1], 1))[..., 0]
        l = l + 0.5 * (v * gce(lt, q)).sum(1).mean()
        P = lp.exp()
        H = lambda p: -(p * torch.log(p + 1e-8)).sum(-1)  # noqa: E731
        mix = (v[..., None] * P).sum(1)
        l = l + 0.191 * (H(mix) - (v * H(P)).sum(1)).mean()
        kl = (v * torch.log(v * v.shape[1] + 1e-8)).sum(1)
        return l + 0.1 * (0.2 * kl + 0.5 * (v * H(P)).sum(1)).mean()


def MGCECDL(views, K, n_train=0):
    return Gate(views, K, n_train, full=True)


# ---------------------------------------------------------------- TMC (ICLR 2021)
def ds_combine(a1, a2):
    """Reduced Dempster-Shafer combination of two Dirichlet opinions given by their concentrations."""
    K = a1.shape[1]
    S1, S2 = a1.sum(1, keepdim=True), a2.sum(1, keepdim=True)
    b1, b2 = (a1 - 1) / S1, (a2 - 1) / S2
    u1, u2 = K / S1, K / S2
    bb = b1[:, :, None] * b2[:, None, :]
    C = bb.sum((1, 2)) - torch.diagonal(bb, dim1=1, dim2=2).sum(1)
    norm = (1 - C)[:, None]
    b = (b1 * b2 + b1 * u2 + b2 * u1) / norm
    u = u1 * u2 / norm
    S = K / u
    return b * S + 1


def _kl_dirichlet_uniform(alpha):
    K = alpha.shape[1]
    S = alpha.sum(1, keepdim=True)
    lnB = torch.lgamma(S) - torch.lgamma(alpha).sum(1, keepdim=True)
    lnB_uni = -math.lgamma(K)
    dg = torch.digamma(alpha) - torch.digamma(S)
    return ((alpha - 1) * dg).sum(1, keepdim=True) + lnB + lnB_uni


def _tmc_ce(alpha, y, coef):
    K = alpha.shape[1]
    onehot = F.one_hot(y, K).float()
    S = alpha.sum(1, keepdim=True)
    A = (onehot * (torch.digamma(S) - torch.digamma(alpha))).sum(1, keepdim=True)
    alp = (alpha - 1) * (1 - onehot) + 1
    return (A + coef * _kl_dirichlet_uniform(alp)).mean()


class TMC(Base):
    annealing_epochs = 10  # TPAMI TMC (--annealing_epoch 10); 50 in ICLR code with 500 fixed epochs

    def forward(self, x):
        _, lg = self.view_logits(x)
        alphas = F.softplus(lg) + 1
        a = alphas[:, 0]
        for m in range(1, self.M):
            a = ds_combine(a, alphas[:, m])
        S_v = alphas.sum(2)
        return {"logp": torch.log(a / a.sum(1, keepdim=True)), "rel": 1 - self.K / S_v, "alphas": alphas, "alpha": a}

    def loss(self, out, y, epoch=0, idx=None):
        coef = min(1.0, epoch / self.annealing_epochs)
        l = _tmc_ce(out["alpha"], y, coef)
        for m in range(self.M):
            l = l + _tmc_ce(out["alphas"][:, m], y, coef)
        return l


# ---------------------------------------------------------------- QMF (ICML 2023)
def qmf_rank_loss(conf, hist, idx):
    """Ranking regulariser of the official QMF code (RGBD-scene-recognition, train_QMF_nyud2.rank_loss, crl_utils).

    hist: accumulated per-sample CE loss of one view over the whole training set (min-max normalized here).
    A sample with a larger past loss is pushed to a lower confidence than its partner (the next sample).
    """
    lo, hi = hist.min(), hist.max()
    if hi - lo <= 0:  # empty history (first batch): the official code divides 0 by 0 here
        return conf.sum() * 0.0
    h = (hist - lo) / (hi - lo)
    t1, t2 = h[idx], h[torch.roll(idx, -1)]
    target = torch.sign(t1 - t2)
    nonzero = torch.where(target == 0, torch.ones_like(target), target)
    input2 = torch.roll(conf, -1) + (t1 - t2).abs() / nonzero
    return F.margin_ranking_loss(conf, input2, -target, margin=0.0)


class QMF(Base):
    """Official QMF, RGBD variant: energy confidence (not detached) weights each view's logits; loss = fused CE +
    per-view CE + 0.1 * per-view ranking of the confidence against the accumulated per-sample CE loss."""

    rank_weight = 0.1

    def __init__(self, views, K, n_train=0):
        super().__init__(views, K, n_train)
        self.register_buffer("hist", torch.zeros(max(n_train, 1), self.M))

    def forward(self, x):
        _, lg = self.view_logits(x)
        conf = torch.logsumexp(lg, 2) / 10  # -0.1 * energy, temperature 1
        return {"logp": F.log_softmax((conf[..., None] * lg).sum(1), 1), "rel": conf, "lg": lg}

    def loss(self, out, y, epoch=0, idx=None):
        lg = out["lg"]
        l = F.nll_loss(out["logp"], y) + sum(F.cross_entropy(lg[:, m], y) for m in range(self.M))
        if idx is None or not self.training:
            return l
        for m in range(self.M):
            l = l + self.rank_weight * qmf_rank_loss(out["rel"][:, m], self.hist[:, m], idx)
        with torch.no_grad():  # update after the ranking loss, as the official code does
            self.hist[idx] += torch.stack([F.cross_entropy(lg[:, m], y, reduction="none") for m in range(self.M)], 1)
        return l


# ---------------------------------------------------------------- PDF (ICML 2024)
def pdf_weights(conf, probs, calibrate=True):
    """Fusion weights from predicted true-class confidence (N, M) and per-view probabilities (N, M, K)."""
    mono = conf
    L = -torch.log(conf.clamp(1e-6, 1.0))
    total = L.sum(1, keepdim=True).clamp(min=1e-8)
    holo = (total - L) / total
    cb = mono + holo
    if calibrate:  # relative calibration with distribution uniformity (official code; paper Eq. 26-27 for M > 2)
        K, M = probs.shape[2], probs.shape[1]
        du = (probs - 1.0 / K).abs().mean(2)
        rc = (du * (M - 1) / (du.sum(1, keepdim=True) - du).clamp(min=1e-8)).clamp(max=1.0)
        cb = cb * rc
    return F.softmax(cb, 1)


class PDF(Base):
    def __init__(self, views, K, n_train=0):
        super().__init__(views, K, n_train)
        self.conf = nn.ModuleList([nn.Linear(LAT, 1) for _ in self.views])

    def forward(self, x):
        h, lg = self.view_logits(x)
        probs = F.softmax(lg, 2)
        conf = torch.sigmoid(torch.cat([c(a.detach()) for c, a in zip(self.conf, h)], 1))
        w = pdf_weights(conf.detach(), probs.detach(), calibrate=self.test_mode)  # RC only in the final test
        return {"logp": F.log_softmax((w[..., None] * lg).sum(1), 1), "rel": w, "lg": lg, "conf": conf}

    def loss(self, out, y, epoch=0, idx=None):
        lg = out["lg"]
        tcp = F.softmax(lg, 2).gather(2, y[:, None, None].expand(-1, self.M, 1))[..., 0].detach()
        l = F.nll_loss(out["logp"], y) + sum(F.cross_entropy(lg[:, m], y) for m in range(self.M))
        # official code: L1 per view, summed over views (the paper writes MSE)
        return l + sum(F.l1_loss(out["conf"][:, m], tcp[:, m]) for m in range(self.M))


# ---------------------------------------------------------------- proposed: consensus reliability
class Consensus(Base):
    """Reliability from cross-view consistency, scored without access to the raw view.

    For each view m the score sees only detached, scale-free consistency features:
    * cross-view residual: 1 - cos(h_m, g_{j->m}(h_j)) for every other view j (pairwise predictors);
      min over j (robust to one corrupted partner) and mean over j;
    * agreement: sum_k p_m(k) p_j(k), max and mean over j;
    * normalized entropy of p_m.
    A shared MLP maps the features to a logit; v = softmax over views; fusion is the reliability-weighted
    product of experts. Training: CE on the fused prediction and on every view, cross-view regression
    (targets detached, so the encoder cannot collapse), and a correctness distillation that pulls v towards
    softmax(log p_m(y) / tau), the view that predicts the label best.
    """

    rec_weight, rel_weight, tau = 1.0, 1.0, 0.5

    def __init__(self, views, K, n_train=0, use_res=True, use_agr=True, distill=True, q=0.0, use_typ=False, mreg=False,
                 mask_missing=False):
        super().__init__(views, K, n_train)
        self.mreg = mreg
        self.mask_missing = mask_missing  # masked ablation: a view whose features are all exactly 0 gets weight 0
        M = self.M
        self.use_typ = use_typ
        # running robust statistics (median, MAD) of each view's log energy, for two-sided typicality
        self.register_buffer("ld_med", torch.zeros(M))
        self.register_buffer("ld_mad", torch.ones(M))
        self.register_buffer("ld_init", torch.zeros(()))
        self.pairs = [(j, m) for j in range(M) for m in range(M) if j != m]
        self.pred = nn.ModuleList([nn.Sequential(nn.Linear(LAT, LAT), nn.ReLU(), nn.Linear(LAT, LAT)) for _ in self.pairs])
        self.use_res, self.use_agr, self.distill, self.q = use_res, use_agr, distill, q
        n_feat = 1 + 2 * use_res + 2 * use_agr + use_typ
        self.score = nn.Sequential(nn.Linear(n_feat, 16), nn.ReLU(), nn.Linear(16, 1))

    def features(self, x):
        """Detached, scale-free consistency features per view: (N, M, n_feat), plus log-probs and diagnostics."""
        h, lg = self.view_logits(x)
        H = torch.stack(h, 1)  # (N, M, L)
        lp = F.log_softmax(lg, 2)
        p = lp.exp()
        N, M = H.shape[0], self.M
        R = torch.full((N, M, M), float("nan"), device=x.device)  # R[:, j, m]: residual of m predicted from j
        rec = []
        for (j, m), g in zip(self.pairs, self.pred):
            hat = g(H[:, j].detach())
            rec.append(1 - F.cosine_similarity(hat, H[:, m].detach(), dim=1, eps=1e-6))
            R[:, j, m] = rec[-1]
        rec = torch.stack(rec, 1)
        Rd = R.detach()
        res_min = torch.stack([Rd[:, [j for j in range(M) if j != m], m].min(1).values for m in range(M)], 1)
        res_mean = torch.stack([Rd[:, [j for j in range(M) if j != m], m].mean(1) for m in range(M)], 1)
        pd_ = p.detach()
        lp_probe = None
        if getattr(self, "use_probe", False):  # detached probes: individually calibrated view predictions
            lp_probe = F.log_softmax(torch.stack([pr(a.detach()) for pr, a in zip(self.probe, h)], 1), 2)
            pd_ = lp_probe.exp().detach()
        A = torch.einsum("njk,nmk->njm", pd_, pd_)
        agr_max = torch.stack([A[:, [j for j in range(M) if j != m], m].max(1).values for m in range(M)], 1)
        agr_mean = torch.stack([A[:, [j for j in range(M) if j != m], m].mean(1) for m in range(M)], 1)
        ent = -(pd_ * torch.log(pd_.clamp(min=1e-8))).sum(2) / math.log(self.K)
        e = torch.stack([torch.log((x[:, v] ** 2).mean(1) + 1e-6) for v in self.views], 1)  # (N, M)
        if self.training:
            with torch.no_grad():
                med = e.median(0).values
                mad = (e - med).abs().median(0).values
                if self.ld_init.item() == 0:
                    self.ld_med.copy_(med); self.ld_mad.copy_(mad); self.ld_init.fill_(1)
                else:
                    self.ld_med.mul_(0.9).add_(0.1 * med); self.ld_mad.mul_(0.9).add_(0.1 * mad)
        typ = ((e - self.ld_med).abs() / (1.4826 * self.ld_mad + 1e-3)).detach()
        feats = [ent]
        if self.use_typ:
            ft = torch.log1p(typ)
            p_drop = getattr(self, "typ_drop", 0.0)
            if self.training and p_drop > 0:  # hide typicality so the scorer must also learn from agreement
                ft = ft.masked_fill(torch.rand_like(ft) < p_drop, 0.0)
            feats.append(ft)
        if self.use_res:
            feats += [res_min, res_mean]
        if self.use_agr:
            feats += [agr_max, agr_mean]
        return torch.stack(feats, 2), lp, {"rec": rec, "res_min": res_min, "typ": typ, "lp_probe": lp_probe}

    def forward(self, x):
        feats, lp, extra = self.features(x)
        s = self.score(feats)[..., 0]
        if self.mask_missing:
            missing = torch.stack([(x[:, idx] == 0).all(1) for idx in self.views], 1)
            missing = missing & ~missing.all(1, keepdim=True)  # keep the weights defined when every view is missing
            s = s.masked_fill(missing, float("-inf"))
        v = F.softmax(s, 1)
        return {"logp": F.log_softmax((v[..., None] * lp).sum(1), 1), "rel": v, "lp": lp, **extra}

    def loss(self, out, y, epoch=0, idx=None):
        f, lp, v = out["logp"], out["lp"], out["rel"]
        lt = lp.gather(2, y[:, None, None].expand(-1, self.M, 1))[..., 0]  # (N, M) log p_m(y)
        if self.q > 0:
            l = gce(f.gather(1, y[:, None])[:, 0], self.q).mean() + gce(lt, self.q).mean(0).sum()
        else:
            l = F.nll_loss(f, y) - lt.mean(0).sum()
        if self.use_res:
            l = l + self.rec_weight * out["rec"].mean()
        if self.mreg:  # the thesis M-GCECDL regularisers (Gate.loss, full=True), same weights
            P = lp.exp()
            H = lambda p: -(p * torch.log(p + 1e-8)).sum(-1)  # noqa: E731
            l = l + 0.5 * (v * gce(lt, self.q)).sum(1).mean()
            mix = (v[..., None] * P).sum(1)
            l = l + 0.191 * (H(mix) - (v * H(P)).sum(1)).mean()
            kl = (v * torch.log(v * self.M + 1e-8)).sum(1)
            l = l + 0.1 * (0.2 * kl + 0.5 * (v * H(P)).sum(1)).mean()
        if self.distill:
            target = F.softmax(lt.detach() / self.tau, 1)
            l = l + self.rel_weight * (target * (torch.log(target.clamp(min=1e-8)) - torch.log(v.clamp(min=1e-8)))).sum(1).mean()
        return l


class RGate(Consensus):
    """Decoupled keep-gates: detection and fusion weighting separated.

    Each view gets an independent gate g_m = sigmoid(score(features_m)) in (0, 1), scored from the same detached
    consistency features as Consensus (agreement, two-sided typicality, entropy). Fusion is the gated product of
    experts, normalized by the open gates (norm="mean": all gates open == uniform product of experts, late_avg) or
    not (norm="sum"). A closed gate removes a view without taking weight from the others, so the fusion keeps every
    clean view instead of concentrating on one. Loss: CE on the fused prediction and on every view; with sup=True,
    a binary cross-entropy that teaches the gate the training-corruption mask (1 = clean view), which the training
    loop provides as `aug_mask`.
    """

    wants_mask = True

    def __init__(self, views, K, n_train=0, sup=False, norm="mean", sup_weight=1.0, aug_kind="gauss", pv=None,
                 miss_target=False, probe=False, cor_target=False, typ_drop=0.0):
        super().__init__(views, K, n_train, use_typ=True, use_res=False, distill=False)
        self.typ_drop = typ_drop
        self.cor_target = cor_target  # a clean view whose probe misclassifies the sample gets target 0.5
        self.use_probe = probe  # agreement and entropy from detached per-view probes instead of the fusion heads
        if probe:
            self.probe = nn.ModuleList([nn.Linear(LAT, K) for _ in self.views])
        self.sup, self.norm, self.sup_weight, self.aug_kind = sup, norm, sup_weight, aug_kind
        self.pv = pv  # None: per-view CE summed over views (as Consensus); a float: that weight times the mean over views
        self.miss_target = miss_target  # an all-zero (imputed) view counts as unreliable in the gate target
        self.aug_mask = None
        nn.init.constant_(self.score[-1].bias, 2.0)  # start with the gates mostly open (~0.88)

    def fuse(self, lp, g):
        z = (g[..., None] * lp).sum(1)
        if self.norm == "mean":
            z = z / g.sum(1, keepdim=True).clamp(min=1e-6)
        return F.log_softmax(z, 1)

    def forward(self, x):
        feats, lp, extra = self.features(x)
        s = self.score(feats)[..., 0]
        g = torch.sigmoid(s)
        zero = torch.stack([(x[:, idx] == 0).all(1) for idx in self.views], 1)
        return {"logp": self.fuse(lp, g), "rel": g, "gate_logit": s, "lp": lp, "zero_view": zero, **extra}

    def loss(self, out, y, epoch=0, idx=None):
        lt = out["lp"].gather(2, y[:, None, None].expand(-1, self.M, 1))[..., 0]
        l = F.nll_loss(out["logp"], y)
        l = l - (lt.mean(0).sum() if self.pv is None else self.pv * lt.mean())
        if self.use_probe:
            lpp = out["lp_probe"]
            l = l - lpp.gather(2, y[:, None, None].expand(-1, self.M, 1))[..., 0].mean(0).sum()
        if self.sup and self.aug_mask is not None:
            l = l + self.sup_weight * F.binary_cross_entropy_with_logits(out["gate_logit"], self.gate_target(out, y))
        return l

    def gate_target(self, out, y):
        bad = self.aug_mask | out["zero_view"] if self.miss_target else self.aug_mask
        t = (~bad).float()
        if self.cor_target:
            src = out["lp_probe"] if out.get("lp_probe") is not None else out["lp"]
            right = (src.argmax(2) == y[:, None]).float().detach()
            t = t * (0.5 + 0.5 * right)
        return t


class RGateConflict(RGate):
    """RGate plus a relative conflict score.

    The absolute keep-gate g (noise, missing views) is kept. A second scorer on the same detached features gives a
    conflict logit c_m per view, trained like the Consensus distillation: KL(softmax(log p_probe_m(y) / tau) || softmax(c)),
    a target relative across the views of the sample. The fusion weight is w = g * min(1, M * softmax(c)): a view loses
    weight only when its conflict share falls below the uniform 1/M, so clean, agreeing views stay fully open.
    """

    def __init__(self, views, K, n_train=0, conflict_tau=1.0, rel_out="weight", conflict_beta=None, relevance_lam=None,
                 vdrop=0.0, vdrop_weight=0.5, fusion="both", **kw):
        super().__init__(views, K, n_train, **kw)
        # fusion: which components set the fusion weight. "both": w = g * conflict factor (every arm before E-A1);
        # "gate": w = g, the keep gate only; "conflict": w = conflict factor only. Both scorers keep training in every
        # case: their inputs are detached, so the unused scorer's loss term changes nothing else (E-A1 ablation).
        if fusion not in ("both", "gate", "conflict"):
            raise ValueError(f"unknown fusion {fusion!r}")
        self.fusion = fusion
        # relevance_lam: in eval, also report a relevance channel, the label-free loss-optimal weights for the fused
        # prediction (loss_optimal_weights(lp, y_hat, relevance_lam)); "rel" stays the failure channel.
        self.relevance_lam = relevance_lam
        # vdrop: extra fused NLL on a random view subset (each view kept with probability 1 - vdrop, at least one)
        self.vdrop, self.vdrop_weight = vdrop, vdrop_weight
        self.conflict_tau = conflict_tau
        # None: clamped factor min(1, M softmax(c)); a number: tempered, unclamped (M softmax(c)) ** beta, so the relative
        # score also raises the weight of views above their uniform share (beta = 1 is fully relative weighting).
        self.conflict_beta = conflict_beta
        # "weight": report the fusion weight; "share": report g * M * softmax(c), unclamped, so clean views are ranked
        # by their relative share while failed views stay low. The fusion itself is the same in both cases.
        self.rel_out = rel_out
        n_feat = self.score[0].in_features
        self.score_c = nn.Sequential(nn.Linear(n_feat, 16), nn.ReLU(), nn.Linear(16, 1))

    def conflict_factor(self, c):
        share = self.M * F.softmax(c, 1)
        return share.clamp(max=1.0) if self.conflict_beta is None else share ** self.conflict_beta

    def fusion_weight(self, g, c):
        if self.fusion == "gate":
            return g
        if self.fusion == "conflict":
            return self.conflict_factor(c)
        return g * self.conflict_factor(c)

    def forward(self, x):
        feats, lp, extra = self.features(x)
        s = self.score(feats)[..., 0]
        c = self.score_c(feats)[..., 0]
        g = torch.sigmoid(s)
        w = self.fusion_weight(g, c)
        rel = g * self.M * F.softmax(c, 1) if self.rel_out == "share" else w
        zero = torch.stack([(x[:, idx] == 0).all(1) for idx in self.views], 1)
        out = {"logp": self.fuse(lp, w), "rel": rel, "weight": w, "gate": g, "gate_logit": s, "conflict_logit": c,
               "lp": lp, "zero_view": zero, **extra}
        if self.relevance_lam is not None and not self.training:
            out["relevance"] = loss_optimal_weights(lp.detach(), out["logp"].argmax(1), self.relevance_lam)
        return out

    def loss(self, out, y, epoch=0, idx=None):
        l = super().loss(out, y, epoch, idx)
        src = out["lp_probe"] if out.get("lp_probe") is not None else out["lp"]
        lt = src.gather(2, y[:, None, None].expand(-1, self.M, 1))[..., 0].detach()
        tgt = F.softmax(lt / self.conflict_tau, 1)
        l = l + (tgt * (torch.log(tgt.clamp(min=1e-8)) - F.log_softmax(out["conflict_logit"], 1))).sum(1).mean()
        if self.vdrop > 0:
            w = out["weight"]
            keep = torch.rand_like(w) >= self.vdrop
            none = ~keep.any(1)
            keep[none, torch.randint(0, self.M, (int(none.sum()),))] = True
            l = l + self.vdrop_weight * F.nll_loss(self.fuse(out["lp"], w * keep), y)
        return l



def fusion_shapley(lp, w, y):
    """Exact Shapley value (N, M) of each view for the fused true-class probability, in fusion space.

    Coalition S fuses as softmax(sum_{m in S} w_m lp_m) (the gate-weighted product of experts with norm="sum"); the
    empty coalition is the uniform prediction 1/K. Weights and log-probabilities are used as given (pass them detached).
    """
    from itertools import combinations

    N, M, K = lp.shape
    rows = torch.arange(N)
    value = {}
    for s in range(M + 1):
        for S in combinations(range(M), s):
            if S:
                z = (w[:, list(S), None] * lp[:, list(S)]).sum(1)
                value[S] = F.softmax(z, 1)[rows, y]
            else:
                value[S] = torch.full((N,), 1.0 / K, dtype=lp.dtype, device=lp.device)
    phi = torch.zeros(N, M, dtype=lp.dtype, device=lp.device)
    for m in range(M):
        others = [j for j in range(M) if j != m]
        for s in range(M):
            c = math.factorial(s) * math.factorial(M - s - 1) / math.factorial(M)
            for S in combinations(others, s):
                phi[:, m] += c * (value[tuple(sorted(S + (m,)))] - value[S])
    return phi



@torch.no_grad()
def loss_optimal_weights(lp, y, lam=1.0, steps=60, damp=0.5):
    """Per-sample view weights that minimise the fused NLL, w* = M q*, with

        q* = argmin_{q in simplex} -log softmax(sum_m M q_m lp_m)[y] + lam * KL(q || uniform).

    The objective is convex in q (log-sum-exp of an affine map). It is solved by damped fixed-point iteration of the
    optimality condition q = softmax(-M * grad_q NLL / lam), where d NLL / d w_m = E_p[lp_m] - lp_m[y] under the fused
    prediction p: a view gains weight when it supports the label more than the fused belief expects. Uses labels, so
    it serves only as a training target or a diagnostic. lp is (N, M, K) per-view log-probabilities.
    """
    N, M, K = lp.shape
    q = torch.full((N, M), 1.0 / M, dtype=lp.dtype, device=lp.device)
    lp_y = lp.gather(2, y[:, None, None].expand(-1, M, 1))[..., 0]
    for _ in range(steps):
        p = F.softmax((M * q[..., None] * lp).sum(1), 1)
        grad_w = (p[:, None, :] * lp).sum(2) - lp_y
        q = (1 - damp) * q + damp * F.softmax(-M * grad_w / lam, 1)
    return M * q


class RGateRelevance(RGateConflict):
    """RGateConflict plus a relevance head for the reported per-view score.

    The fusion (keep-gate g times the clamped conflict factor) is unchanged. A third scorer on the detached features
    gives a relevance logit r_m, trained by KL(softmax(phi / rel_tau) || softmax(r)), where phi is the exact fusion-space
    Shapley value of each view for the fused true-class probability (detached). The reported reliability is
    g * M * softmax(r): failed views stay low through g, clean views are ranked by their predicted contribution.
    """

    def __init__(self, views, K, n_train=0, rel_tau=0.05, **kw):
        super().__init__(views, K, n_train, **kw)
        self.rel_tau = rel_tau
        n_feat = self.score[0].in_features
        self.score_r = nn.Sequential(nn.Linear(n_feat, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, x):
        feats, lp, extra = self.features(x)
        s = self.score(feats)[..., 0]
        c = self.score_c(feats)[..., 0]
        r = self.score_r(feats.detach())[..., 0]
        g = torch.sigmoid(s)
        w = g * self.conflict_factor(c)
        zero = torch.stack([(x[:, idx] == 0).all(1) for idx in self.views], 1)
        return {"logp": self.fuse(lp, w), "rel": g * self.M * F.softmax(r, 1), "weight": w, "gate": g,
                "gate_logit": s, "conflict_logit": c, "rel_logit": r, "lp": lp, "zero_view": zero, **extra}

    def loss(self, out, y, epoch=0, idx=None):
        l = super().loss(out, y, epoch, idx)
        phi = fusion_shapley(out["lp"].detach(), out["weight"].detach(), y)
        tgt = F.softmax(phi / self.rel_tau, 1)
        return l + (tgt * (torch.log(tgt.clamp(min=1e-8)) - F.log_softmax(out["rel_logit"], 1))).sum(1).mean()


def loo_agreement(lp, present):
    """Expected log-probability of each view under the leave-one-out consensus of the other present views.

    lp: (N, M, K) per-view log-probabilities; present: (N, M) float, 0 for a missing view. Returns (N, M), detached."""
    lp = lp.detach()
    pres = present[..., None]
    tot = (pres * lp).sum(1, keepdim=True)
    loo = F.softmax(tot - pres * lp, 2)
    return (loo * lp).sum(2)


class EnergyTypicality(nn.Module):
    """One-sided robust z-score of each view's log energy, (e_m - median_m) / (1.4826 MAD_m), with the running median
    and MAD taken over clean training rows only (not augmented, not missing). High = out-of-distribution energy."""

    def __init__(self, M):
        super().__init__()
        self.M = M
        self.register_buffer("med", torch.zeros(M))
        self.register_buffer("mad", torch.ones(M))
        self.register_buffer("init", torch.zeros(()))

    def forward(self, x, views, clean=None):
        e = torch.stack([torch.log((x[:, v] ** 2).mean(1) + 1e-6) for v in views], 1)
        if self.training and clean is not None:
            with torch.no_grad():
                med, mad = self.med.clone(), self.mad.clone()
                for m in range(self.M):
                    v = e[clean[:, m], m]
                    if len(v) >= 8:
                        med[m] = v.median()
                        mad[m] = (v - med[m]).abs().median()
                if self.init.item() == 0:
                    self.med.copy_(med); self.mad.copy_(mad); self.init.fill_(1)
                else:
                    self.med.mul_(0.9).add_(0.1 * med); self.mad.mul_(0.9).add_(0.1 * mad)
        return ((e - self.med) / (1.4826 * self.mad + 1e-3)).detach()


MISSING_PENALTY = 50.0


def agree_reliability(lp, x, views, etyp, aug_mask=None):
    """Two-signal reliability (higher = more reliable): rel_m = agree_m - relu(z_m), with agree_m the leave-one-out
    agreement (conflict: a misleading view scores low) and z_m the one-sided energy typicality (noise scores low). A
    missing (all-zero) view gets -MISSING_PENALTY. Returns rel, agree, z, zero."""
    zero = torch.stack([(x[:, idx] == 0).all(1) for idx in views], 1)
    agree = loo_agreement(lp, (~zero).float())
    clean = ~zero if aug_mask is None else ~(zero | aug_mask)
    z = etyp(x, views, clean)
    rel = (agree - F.relu(z)).masked_fill(zero, -MISSING_PENALTY)
    return rel, agree, z, zero


class PoEAgree(Base):
    """Calibrated product of experts with the two-signal reliability of `agree_reliability`.

    Each view head is trained only by its own cross-entropy, so p_m(y | x_m) is an individually calibrated posterior;
    when the views are conditionally independent given y, the Bayes posterior is their product (uniform class
    prior), so the fusion is log_softmax(sum_m log p_m) with no learned weights. An all-zero (missing) view carries no
    likelihood and is left out of the product.
    """

    wants_mask = True

    def __init__(self, views, K, n_train=0):
        super().__init__(views, K, n_train)
        self.etyp = EnergyTypicality(self.M)
        self.aug_mask = None

    def forward(self, x):
        _, lg = self.view_logits(x)
        lp = F.log_softmax(lg, 2)
        rel, agree, z, zero = agree_reliability(lp, x, self.views, self.etyp, self.aug_mask if self.training else None)
        present = (~zero).float()
        pd_ = lp.detach().exp()
        ent = -(pd_ * lp.detach()).sum(2) / math.log(self.K)
        return {"logp": F.log_softmax((present[..., None] * lp).sum(1), 1), "rel": rel, "weight": present, "lp": lp,
                "agree": agree, "ent": ent, "typ": z, "zero_view": zero}

    def loss(self, out, y, epoch=0, idx=None):
        lt = out["lp"].gather(2, y[:, None, None].expand(-1, self.M, 1))[..., 0]
        return -lt.mean(0).sum()


def failure_scores(agree, z, zero):
    """The failure scores of protocol E-A1 from the terms of `agree_reliability` (higher = more reliable), each with
    the same zero check (an all-zero view gets -MISSING_PENALTY):
    * "two_signal": agree - relu(z), the rgate10 failure channel;
    * "agreement": the leave-one-out agreement term alone (agreement-only arm);
    * "energy": -relu(z), the rectified one-sided energy z-score alone (energy-only arm)."""
    return {"two_signal": (agree - F.relu(z)).masked_fill(zero, -MISSING_PENALTY),
            "agreement": agree.masked_fill(zero, -MISSING_PENALTY),
            "energy": (-F.relu(z)).masked_fill(zero, -MISSING_PENALTY)}


class RGateAgree(RGateConflict):
    """RGateConflict whose reported failure channel is the two-signal reliability of `agree_reliability`, computed on
    the detached, individually trained probes. The jointly trained gated fusion (and so the accuracy) is unchanged;
    the reliability no longer comes from the fusion weight.

    score selects the reported failure channel (`failure_scores`): "two_signal" (rgate10), "agreement" or "energy".
    The reported score enters no loss, so the three choices train the same network (E-A1 (a))."""

    def __init__(self, views, K, n_train=0, score="two_signal", **kw):
        super().__init__(views, K, n_train, probe=True, **kw)
        if score not in ("two_signal", "agreement", "energy"):
            raise ValueError(f"unknown failure score {score!r}")
        self.score_kind = score
        self.etyp = EnergyTypicality(self.M)

    def forward(self, x):
        out = super().forward(x)
        rel, agree, z, zero = agree_reliability(out["lp_probe"], x, self.views, self.etyp,
                                                self.aug_mask if self.training else None)
        if self.score_kind != "two_signal":
            rel = failure_scores(agree, z, zero)[self.score_kind]
        out.update(rel=rel, agree=agree, typ_one=z)
        return out


class SensorCheck:
    """E-A1 sensor-check detector: the zero check plus the energy z-score, with no trained model.

    fit() takes the median and MAD of each view's log energy, log(mean(x_m^2) + 1e-6), over the training rows whose
    view is not all-zero (exact statistics, not the running average of EnergyTypicality). score() returns, per view,
    -relu(z) with z = (e - median) / (1.4826 MAD + 1e-3), the one-sided z-score the protocol's A1 note defines
    (two_sided=True uses -|z| instead), and -MISSING_PENALTY for an all-zero view. Higher = more reliable. It has no
    prediction and is read only as a detector."""

    def __init__(self, views, two_sided=False):
        self.views, self.two_sided = [list(v) for v in views], two_sided
        self.med = self.mad = None

    def _energy(self, X):
        X = torch.as_tensor(X, dtype=torch.float32)
        e = torch.stack([torch.log((X[:, v] ** 2).mean(1) + 1e-6) for v in self.views], 1)
        zero = torch.stack([(X[:, v] == 0).all(1) for v in self.views], 1)
        return e, zero

    def fit(self, X):
        e, zero = self._energy(X)
        med, mad = [], []
        for m in range(len(self.views)):
            v = e[~zero[:, m], m]
            if len(v) == 0:
                med.append(torch.tensor(0.0)); mad.append(torch.tensor(1.0))
                continue
            med.append(v.median()); mad.append((v - med[-1]).abs().median())
        self.med, self.mad = torch.stack(med), torch.stack(mad)
        return self

    def score(self, X):
        e, zero = self._energy(X)
        z = (e - self.med) / (1.4826 * self.mad + 1e-3)
        s = -z.abs() if self.two_sided else -F.relu(z)
        return s.masked_fill(zero, -MISSING_PENALTY).numpy()


MODELS = {
    "poe_agree": PoEAgree,
    "rgate": RGate,
    "rgate_sup": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True),
    "rgate_sup_sum": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum"),
    # trained also on zeroed views and within-batch view swaps: makes dropout and swap *seen* corruptions
    # round 2: per-view CE weight and missing-aware gate target
    "rgate2": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.0, miss_target=True),
    "rgate2_pv": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.2, miss_target=True),
    "rgate2_mean": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="mean", pv=0.0, miss_target=True),
    # round 3: detached probes for the agreement features
    "rgate3": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.0, miss_target=True, probe=True),
    "rgate3_pv": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.2, miss_target=True, probe=True),
    "rgate3_cor": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.0, miss_target=True, probe=True,
                                                cor_target=True),
    # round 4: typicality dropout (swap stays unseen); generic training corruptions (dropout and swap become seen)
    "rgate4": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.0, miss_target=True, probe=True,
                                            typ_drop=0.5),
    "rgate4_gen": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, norm="sum", pv=0.0, miss_target=True, probe=True,
                                                aug_kind="generic"),
    # round 5: relative conflict score on top of the absolute keep-gate
    "rgate5": lambda v, K, n_train=0: RGateConflict(v, K, n_train, conflict_tau=1.0, sup=True, norm="sum", pv=0.0,
                                                    miss_target=True, probe=True),
    "rgate5_t2": lambda v, K, n_train=0: RGateConflict(v, K, n_train, conflict_tau=2.0, sup=True, norm="sum", pv=0.0,
                                                       miss_target=True, probe=True),
    # same model and training as rgate5_t2; only the reported reliability changes (explanation output)
    "rgate5_t2x": lambda v, K, n_train=0: RGateConflict(v, K, n_train, conflict_tau=2.0, sup=True, norm="sum", pv=0.0,
                                                        miss_target=True, probe=True, rel_out="share"),
    # round 7: relevance head trained towards the fusion-space Shapley value of each view (fusion as rgate5_t2)
    **{name: (lambda tau: lambda v, K, n_train=0: RGateRelevance(
        v, K, n_train, rel_tau=tau, conflict_tau=2.0, sup=True, norm="sum", pv=0.0, miss_target=True, probe=True))(tau)
       for name, tau in (("rgate6", 0.05), ("rgate6_t02", 0.02), ("rgate6_t10", 0.1))},
    # round 9: accuracy / relevance trade-off curve through how strongly the relative score shapes the fusion
    **{name: (lambda beta: lambda v, K, n_train=0: RGateConflict(
        v, K, n_train, conflict_beta=beta, conflict_tau=2.0, sup=True, norm="sum", pv=0.0, miss_target=True, probe=True))(b)
       for name, b in (("rgate7_b25", 0.25), ("rgate7_b50", 0.5), ("rgate7_b100", 1.0))},
    # round 10: two-channel output (failure = fusion weight, relevance = label-free loss-optimal weights) + regularisers
    **{name: (lambda kw: lambda v, K, n_train=0: RGateConflict(
        v, K, n_train, conflict_tau=2.0, sup=True, norm="sum", miss_target=True, probe=True, relevance_lam=0.3,
        **{"pv": 0.0, **kw}))(kw)
       for name, kw in (("rgate9", {}), ("rgate9_pv", {"pv": 0.2}), ("rgate9_vdrop", {"vdrop": 0.3}))},
    # round 13: rgate9_vdrop fusion, failure channel = probe LOO agreement - relu(one-sided energy z)
    "rgate10": lambda v, K, n_train=0: RGateAgree(v, K, n_train, conflict_tau=2.0, sup=True, norm="sum", pv=0.0,
                                                  miss_target=True, relevance_lam=0.3, vdrop=0.3),
    # E-A1 (protocol v02, Section 7A): rgate10 with one failure-score term or one fusion component; labels as declared
    **{name: (lambda kw: lambda v, K, n_train=0: RGateAgree(
        v, K, n_train, conflict_tau=2.0, sup=True, norm="sum", pv=0.0, miss_target=True, relevance_lam=0.3, vdrop=0.3,
        **kw))(kw)
       for name, kw in (("agreement-only", {"score": "agreement"}), ("energy-only", {"score": "energy"}),
                        ("keep-gate-only", {"fusion": "gate"}), ("conflict-factor-only", {"fusion": "conflict"}))},
    "rgate_sup_gen": lambda v, K, n_train=0: RGate(v, K, n_train, sup=True, aug_kind="generic"),
    "consensus": Consensus,
    "consensus_nores": lambda v, K, n_train=0: Consensus(v, K, n_train, use_res=False),
    "consensus_noagr": lambda v, K, n_train=0: Consensus(v, K, n_train, use_agr=False),
    "consensus_nodistill": lambda v, K, n_train=0: Consensus(v, K, n_train, distill=False),
    "consensus_gce": lambda v, K, n_train=0: Consensus(v, K, n_train, q=0.605),
    "consensus_typ": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True),
    "consensus_typ_nores": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True, use_res=False),
    # consensus scorer (agreement + typicality + entropy, no residual) with the M-GCECDL regularisers
    "consensus_mreg": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True, use_res=False, mreg=True),
    "consensus_mreg_gce": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True, use_res=False, mreg=True, q=0.605),
    "consensus_mreg_nodistill": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True, use_res=False, mreg=True, distill=False),
    "consensus_mreg_notyp": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=False, use_res=False, mreg=True),
    "consensus_mreg_noagr": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True, use_res=False, use_agr=False, mreg=True),
    "consensus_mreg_masked": lambda v, K, n_train=0: Consensus(v, K, n_train, use_typ=True, use_res=False, mreg=True, mask_missing=True),
    "concat": Concat,
    "late_avg": LateAvg,
    "gate": Gate,
    "mgcecdl": MGCECDL,
    "tmc": TMC,
    "qmf": QMF,
    "pdf": PDF,
}
