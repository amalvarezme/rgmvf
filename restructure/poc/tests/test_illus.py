import numpy as np
import torch

from illus import rgate10_terms
from models import MODELS


def test_rgate10_terms_sum_to_the_model_loss():
    torch.manual_seed(0)
    views = [list(range(0, 4)), list(range(4, 7)), list(range(7, 12))]
    net = MODELS["rgate10"](views, 3, n_train=64)
    net.train()
    x = torch.tensor(np.random.default_rng(0).normal(size=(32, 12)), dtype=torch.float32)
    y = torch.randint(0, 3, (32,))
    net.aug_mask = torch.zeros(32, 3, dtype=torch.bool)
    out = net(x)
    torch.manual_seed(7)
    ref = net.loss(out, y)
    torch.manual_seed(7)
    terms = rgate10_terms(net, out, y)
    assert {"fused_nll", "probe_nll", "gate_bce", "conflict_kl", "vdrop_nll"} <= set(terms)
    assert torch.allclose(sum(terms.values()), ref, atol=1e-6)
