"""Shared fixtures: a tiny prepared dataset in the layout real.load_dataset reads (datasets/<slug>/...)."""
import json

import numpy as np
import pandas as pd
import pytest

TINY = "tiny-agro"


def write_tiny(root, n=240, seeds=(42, 123), missing_share=0.15, seed=0):
    """3 views (3, 2, 2 columns), 3 classes, 24 groups, the third view (thermal) entirely missing on a share of rows,
    two dates, so the real-data runner and the E-* analysis scripts run end to end in seconds."""
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 3, n)
    proto = rng.normal(0, 1.5, (3, 7))
    X = proto[y] + rng.normal(0, 1, (n, 7))
    miss = rng.random(n) < missing_share
    X[miss, 5:7] = np.nan
    groups = np.array([f"g{i % 24}" for i in range(n)])
    cols = ["a1", "a2", "a3", "b1", "b2", "c1", "c2"]
    df = pd.DataFrame(X, columns=cols)
    df.insert(0, "label3", y)
    df.insert(0, "genotype", groups)
    df.insert(0, "date", np.where(np.arange(n) % 2 == 0, "2013-07-16", "2013-08-28"))
    base = root / "datasets" / TINY
    (base / "prepared").mkdir(parents=True, exist_ok=True)
    df.to_csv(base / "prepared" / "tiny.csv", index=False)
    (base / "prepared" / "views.json").write_text(json.dumps({"views": {"va": cols[:3], "vb": cols[3:5], "thermal": cols[5:]}}))
    reps = []
    for s in seeds:
        g = np.random.default_rng(s).permutation(24)
        reps.append({"seed": s, "assignment": {f"g{i}": int(g[i] % 5) for i in range(24)}})
    (base / "splits.json").write_text(json.dumps({"file": f"datasets/{TINY}/prepared/tiny.csv", "label": "label3",
                                                  "group": "genotype", "repetitions": reps}))
    return root


@pytest.fixture(scope="session")
def tiny_root(tmp_path_factory):
    return write_tiny(tmp_path_factory.mktemp("tiny"))
