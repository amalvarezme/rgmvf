import pandas as pd
import pytest

from e_r3_fusion import paired_difference


def _rows(arm, vals, metric="deletion_gap", d="wbmd"):
    return [{"dataset": d, "seed": s, "fold": f, "arm": arm, "metric": metric, "value": v} for (s, f), v in vals.items()]


def test_leave_one_out_is_paired_with_the_fusion_weight_of_the_same_network():
    """E-R2 and E-R3 retrain the same networks; the difference is taken per (seed, fold) and the shared relevance arm
    must agree between the two files, or the pairing is refused."""
    e2 = pd.DataFrame(_rows("relevance channel", {(42, 0): 1.0, (42, 1): 2.0}) + _rows("fusion-weight relevance", {(42, 1): 0.5, (42, 0): 0.2}))
    e3 = pd.DataFrame(_rows("relevance", {(42, 0): 1.0, (42, 1): 2.0}) + _rows("leave-one-out", {(42, 0): 1.2, (42, 1): 3.0}))
    x = paired_difference(e2, e3, "wbmd", "deletion_gap")
    assert list(x) == pytest.approx([1.0, 2.5])


def test_disagreeing_relevance_arms_are_refused():
    e2 = pd.DataFrame(_rows("relevance channel", {(42, 0): 1.0}) + _rows("fusion-weight relevance", {(42, 0): 0.2}))
    e3 = pd.DataFrame(_rows("relevance", {(42, 0): 1.5}) + _rows("leave-one-out", {(42, 0): 1.2}))
    with pytest.raises(ValueError):
        paired_difference(e2, e3, "wbmd", "deletion_gap")
