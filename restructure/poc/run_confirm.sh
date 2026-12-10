#!/usr/bin/env bash
# Confirmation of the development winner under the approved protocol (same LR budget, folds, seeds, regimes).
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONWARNINGS=ignore
PY=.venv/bin/python
for stage in lr main shift; do
  echo "[$(date -Is)] start $stage"
  $PY real.py "$stage" --out results_real_v2 --arms rgate5_t2
  echo "[$(date -Is)] done $stage"
done
