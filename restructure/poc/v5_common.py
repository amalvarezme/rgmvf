"""Shared pieces of the protocol v02 Section 7A analyses (E-D1, E-A1, E-R1, E-S1).

* family_tests: corrected repeated k-fold t-test (Nadeau and Bengio 2003; report_real.corrected_ttest, variance
  correction n_test/n_train = 1/4) of a proposal against each other arm over the paired fold x seed pairs, Holm within
  each family;
* sig_rows: the same rows in the Results significance shape (comparison, test, statistic, p_value, p_adjusted,
  correction, effect_size, effect_size_name, ci_low, ci_high, n, alpha, hypothesis, experiment);
* write_table: one table as CSV plus Markdown with the protocol's declared column headers.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from report_real import corrected_ttest, holm

ALPHA = 0.05
TEST_NAME = "corrected repeated k-fold t-test (Nadeau and Bengio 2003), n_test/n_train = 1/4"


def paired_diff(g: pd.DataFrame, a: str, b: str) -> np.ndarray:
    """Paired differences a - b over the (seed, fold) pairs both arms have."""
    x = g[g.arm == a].groupby(["seed", "fold"]).value.mean()
    y = g[g.arm == b].groupby(["seed", "fold"]).value.mean()
    j = x.index.intersection(y.index)
    return (x[j] - y[j]).to_numpy()


def family_tests(m: pd.DataFrame, proposal: str, others, metric: str, family_keys=("dataset", "regime", "condition"),
                 min_pairs: int = 3) -> pd.DataFrame:
    """One family per value of family_keys; within it, proposal - other for every other arm present, Holm-adjusted."""
    rows = []
    sub = m[m.metric == metric]
    for key, g in sub.groupby(list(family_keys)):
        key = key if isinstance(key, tuple) else (key,)
        fam = []
        for o in others:
            if proposal not in g.arm.values or o not in g.arm.values:
                continue
            d = paired_diff(g, proposal, o)
            if len(d) < min_pairs:
                continue
            fam.append({**dict(zip(family_keys, key)), "metric": metric, "proposal": proposal, "other": o,
                        **corrected_ttest(d, 0.25)})
        if fam:
            for r, a in zip(fam, holm([r["p"] for r in fam])):
                r["p_holm"] = float(a)
            rows += fam
    return pd.DataFrame(rows)


def sig_rows(tests: pd.DataFrame, experiment: str, hypothesis: str, label) -> list[dict]:
    """Results significance rows; label(row) names the comparison (unique across the file)."""
    out = []
    for r in tests.to_dict("records"):
        out.append({"comparison": label(r), "test": TEST_NAME, "statistic": _num(r["t"]), "p_value": _num(r["p"]),
                    "p_adjusted": _num(r["p_holm"]), "correction": "holm", "effect_size": _num(r["mean"]),
                    "effect_size_name": f"mean paired difference in {r['metric']} (proposal - other)",
                    "ci_low": _num(r["ci_lo"]), "ci_high": _num(r["ci_hi"]), "n": int(r["n"]), "alpha": ALPHA,
                    "hypothesis": hypothesis, "experiment": experiment})
    return out


def _num(x):
    x = float(x)
    return None if not np.isfinite(x) else x


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def write_table(df: pd.DataFrame, path_stem: Path, title: str, note: str = "", nd: int = 2) -> None:
    """<stem>.csv and <stem>.md; the columns of df are the protocol's declared headers, in order."""
    path_stem.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path_stem.with_suffix(".csv"), index=False)
    md = df.copy()
    for c in md.columns:
        if pd.api.types.is_float_dtype(md[c]):
            md[c] = md[c].map(lambda v: "" if pd.isna(v) else f"{v:.{nd}f}" if abs(v) >= 1e-3 or v == 0 else f"{v:.2e}")
    lines = [f"# {title}", ""] + ([note, ""] if note else []) + [md.to_markdown(index=False), ""]
    path_stem.with_suffix(".md").write_text("\n".join(lines))


def load_metrics(folders, name: str = "main_metrics.csv") -> pd.DataFrame:
    return pd.concat([pd.read_csv(Path(f) / name) for f in folders], ignore_index=True)
