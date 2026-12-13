"""Data assembly of the relevance figure (rd-relevance-v5): the leave-one-out arm and the e_r1_loo cells."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v5_plots  # noqa: E402


def test_relevance_loo_arm_is_read_from_table_r3a():
    loo = v5_plots.load_loo_arm()
    assert set(loo) == set(v5_plots.DS)
    for ds in v5_plots.DS:
        assert set(loo[ds]) == {"shapley_spearman", "deletion_gap", "stability"}
        mu, sd = loo[ds]["deletion_gap"]
        assert mu > 0 and sd > 0
        assert loo[ds]["stability"][1] is None


def test_relevance_r1_uses_the_loo_cells():
    cells, mm, page = v5_plots.load_r1_loo()
    assert "e_r1_loo" in str(v5_plots.R1_LOO_DIR)
    assert list(cells.columns[:3]) == ["genotype", "date_order", "w"]
    assert set(cells.date) == {"T2", "T4", "T5"}
    assert 0.02 < mm["estimate"] < 0.04          # loo slope per date, not the e_r1 weight slope
    assert page["n_genotypes"] == 383
