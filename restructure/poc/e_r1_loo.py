"""E-R1 with leave-one-out (judge round 12, revision 1): the trend test and the mixed model of E-R1, with the thermal
view's leave-one-out score of Equation (eq:loo-view) in place of the relevance weight.

The 25 Forage rgate10 networks of E-R2 are retrained exactly as in E-R3 (e_r3.job; E-R3 reproduced the stored relevance
weights with difference 0.0), the leave-one-out scores of each clean test fold are written under E-R1's own keys, the
predicted class is taken from the stored ablation file of the same network, and e_r1.py runs unchanged on that file.
Outputs go to results_real_v5/e_r1_loo/ (e_r1.py writes its significance file one level above --out, so --out is
results_real_v5/e_r1_loo/run and the published results_real_v5/significance_e_r1.json is never touched).
    OMP_NUM_THREADS=1 .venv/bin/python e_r1_loo.py --jobs 12
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

STORED = "results_real_v5/ablation_rel.npz"
SLUG = "forage-grasses-drought"


def to_e_r1_arrays(arrays, stored=STORED):
    """Map E-R3 job arrays to E-R1 keys: |idx, |rel (the leave-one-out scores) and |pred (from the stored file)."""
    out = {}
    with np.load(stored) as z:
        for k in [k for k in arrays if k.startswith(SLUG + "|") and k.endswith("|idx")]:
            base = k[:-3]
            if not np.array_equal(z[base + "idx"], arrays[k]):
                raise ValueError(f"test fold of {base} differs from the stored ablation file")
            out[base + "idx"] = arrays[k]
            out[base + "rel"] = np.asarray(arrays[base + "leave-one-out"], np.float32)
            out[base + "pred"] = z[base + "pred"]
    return out


def main():
    from joblib import Parallel, delayed

    from e_r3 import job
    from partial import learning_rates
    from real import SEEDS
    from solver_check import ARM

    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../..")
    ap.add_argument("--out", default="results_real_v5/e_r1_loo")
    ap.add_argument("--jobs", type=int, default=12)
    a = ap.parse_args()
    out, t0 = Path(a.out), time.time()
    out.mkdir(parents=True, exist_ok=True)
    lr = learning_rates(Path(__file__).resolve().parent)[SLUG][ARM]
    R = Parallel(a.jobs)(delayed(job)(SLUG, a.root, s, f, lr) for s in SEEDS for f in range(5))
    arrays = {k: v for _, z in R for k, v in z.items()}
    with np.load(STORED) as z:
        diff = max(float(np.abs(z[k[:-9] + "rel"] - v).max()) for k, v in arrays.items() if k.endswith("|relevance"))
    np.savez(out / "forage_loo.npz", **to_e_r1_arrays(arrays))
    subprocess.run([sys.executable, "e_r1.py", "--rel", str(out / "forage_loo.npz"), "--root", a.root,
                    "--out", str(out / "run")], check=True)
    (out / "summary.json").write_text(json.dumps({"networks": len(R), "max_difference_from_stored_weights": diff,
                                                  "seconds": round(time.time() - t0)}, indent=1))
    print("largest difference from the stored relevance weights", diff, "seconds", round(time.time() - t0))


if __name__ == "__main__":
    main()
