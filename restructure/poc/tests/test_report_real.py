"""Tests for the statistics of report_real.py."""
import numpy as np
from scipy import stats

from report_real import corrected_ttest, holm


def test_corrected_ttest_matches_nadeau_bengio_formula():
    d = np.array([1.0, 2.0, 0.5, 1.5, 1.0, 2.5, 0.0, 1.0])
    r = corrected_ttest(d, ratio=0.25)
    J = len(d)
    se = np.sqrt((1 / J + 0.25) * d.var(ddof=1))
    t = d.mean() / se
    assert np.isclose(r["t"], t)
    assert np.isclose(r["p"], 2 * stats.t.sf(abs(t), J - 1))
    half = stats.t.ppf(0.975, J - 1) * se
    assert np.isclose(r["ci_lo"], d.mean() - half) and np.isclose(r["ci_hi"], d.mean() + half)


def test_corrected_ttest_is_more_conservative_than_the_naive_paired_ttest():
    rng = np.random.default_rng(0)
    d = rng.normal(0.5, 1, 25)
    assert corrected_ttest(d, 0.25)["p"] > stats.ttest_1samp(d, 0)[1]


def test_corrected_ttest_zero_variance_gives_p_one_or_zero():
    assert corrected_ttest(np.zeros(10), 0.25)["p"] == 1.0
    assert corrected_ttest(np.ones(10), 0.25)["p"] == 0.0


def test_holm_step_down_and_monotone():
    p = np.array([0.01, 0.04, 0.03, 0.005])
    adj = holm(p)
    assert np.allclose(adj, [0.03, 0.06, 0.06, 0.02])


def test_jonckheere_matches_a_permutation_test_on_ordered_groups():
    from report_real import jonckheere
    rng = np.random.default_rng(1)
    groups = [rng.normal(mu, 1, 15) for mu in (0.0, 0.4, 0.8)]
    z, p = jonckheere(groups)
    J = sum((a[:, None] < b[None, :]).sum() for i, a in enumerate(groups) for b in groups[i + 1:])
    allx, sizes = np.concatenate(groups), [len(g) for g in groups]
    null = []
    for _ in range(4000):
        x = rng.permutation(allx)
        gs = np.split(x, np.cumsum(sizes)[:-1])
        null.append(sum((a[:, None] < b[None, :]).sum() for i, a in enumerate(gs) for b in gs[i + 1:]))
    p_perm = (np.array(null) >= J).mean()
    assert z > 0 and abs(p - p_perm) < 0.02
