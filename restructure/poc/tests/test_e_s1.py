"""E-S1 (protocol v02, Section 7A): per-dataset Friedman rankings, CIMMYT reported separately."""
import numpy as np
import pandas as pd

from e_s1 import HELD_OUT, per_dataset, table
from stats_ranking import ranking

COLS = "dataset seed fold regime arm condition metric value".split()
ARMS = ["rgate10", "tmc", "qmf", "late_avg"]


def _metrics(datasets=("forage-grasses-drought", HELD_OUT), natural_value=None):
    rng = np.random.default_rng(0)
    rows = []
    for ds in datasets:
        for reg in ("clean", "aug"):
            for cond in ("clean", "gauss1", "dropout1", "swap1", "natural"):
                for i, arm in enumerate(ARMS):
                    for seed in range(2):
                        for fold in range(2):
                            v = 80 - 5 * i + rng.normal(0, 0.1)
                            if cond == "natural" and natural_value is not None:
                                v = natural_value[i]
                            rows.append((ds, seed, fold, reg, arm, cond, "bacc", v))
    return pd.DataFrame(rows, columns=COLS)


def test_one_friedman_per_dataset_pooled_and_per_regime_with_cimmyt_last():
    rows = per_dataset(_metrics(), metrics=["bacc"], regimes=["clean", "aug"])
    keys = [(r["dataset"], r["regime"]) for r in rows]
    assert keys == [("forage-grasses-drought", "pooled"), ("forage-grasses-drought", "clean"),
                    ("forage-grasses-drought", "aug"), (HELD_OUT, "pooled"), (HELD_OUT, "clean"), (HELD_OUT, "aug")]
    assert [r["held_out"] for r in rows] == [False] * 3 + [True] * 3
    pooled = rows[0]
    assert pooled["blocks"] == 2 * 4 and pooled["ranks"]["rgate10"] == 1.0  # regime x condition, natural excluded
    assert rows[1]["blocks"] == 4
    t = table([pooled], with_regime=False)
    assert list(t.columns) == ["Dataset", "Measure", "Arm", "Mean rank", "Friedman statistic", "p",
                               "Critical difference", "Blocks"]
    assert set(table([rows[1]], with_regime=True).columns) >= {"Regime"}


def test_natural_rows_are_excluded_from_the_ranking():
    a = per_dataset(_metrics(natural_value=None), metrics=["bacc"], regimes=["aug"])
    b = per_dataset(_metrics(natural_value=[0, 100, 100, 100]), metrics=["bacc"], regimes=["aug"])
    assert [r["ranks"] for r in a] == [r["ranks"] for r in b]


def test_section7_ranking_default_blocks_are_dataset_by_condition():
    m = _metrics(datasets=("a", "b", "c"))
    r = ranking(m, "bacc", "aug")
    assert r["blocks"] == 3 * 4 and r["ranks"]["rgate10"] == 1.0
