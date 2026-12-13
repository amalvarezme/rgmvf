import numpy as np

from e_r1 import load_relevance
from e_r1_loo import to_e_r1_arrays


def test_leave_one_out_arrays_feed_e_r1_with_the_stored_predicted_class(tmp_path):
    """E-R1 with leave-one-out: the loo scores replace the relevance channel under E-R1's own keys, and the predicted
    class comes from the stored ablation file of the same network (E-R3 retrains it identically)."""
    key = "forage-grasses-drought|rgate10|42|0|"
    idx = np.array([3, 1, 4])
    loo = np.array([[0.1, 0.9], [0.2, 0.8], [0.3, 0.7]], np.float32)
    stored = {key + "idx": idx, key + "rel": np.ones((3, 2)), key + "pred": np.array([0, 1, 1])}
    np.savez(tmp_path / "ablation_rel.npz", **stored)
    arrays = {key + "idx": idx, key + "leave-one-out": loo, key + "relevance": np.ones((3, 2), np.float32),
              "wbmd|rgate10|42|0|idx": idx}
    out = to_e_r1_arrays(arrays, tmp_path / "ablation_rel.npz")
    assert set(out) == {key + "idx", key + "rel", key + "pred"}
    np.savez(tmp_path / "loo.npz", **out)
    W, P, _ = load_relevance([tmp_path / "loo.npz"], 6, view=1)
    assert np.allclose(W[42][idx], loo[:, 1]) and np.isnan(W[42][[0, 2, 5]]).all()
    assert (P[42][idx] == [0, 1, 1]).all()


def test_mismatched_test_fold_is_refused(tmp_path):
    key = "forage-grasses-drought|rgate10|42|0|"
    np.savez(tmp_path / "ablation_rel.npz", **{key + "idx": np.array([1, 2]), key + "pred": np.array([0, 1])})
    import pytest
    with pytest.raises(ValueError):
        to_e_r1_arrays({key + "idx": np.array([2, 1]), key + "leave-one-out": np.zeros((2, 2))}, tmp_path / "ablation_rel.npz")
