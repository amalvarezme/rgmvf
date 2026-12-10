#!/usr/bin/env bash
# Confirmation of rgate10 under protocol 06 with amendment A1 (same LR budget, folds, seeds, regimes as the campaign).
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONWARNINGS=ignore
PY=.venv/bin/python
for stage in lr main shift; do
  echo "[$(date -Is)] start $stage"
  $PY real.py "$stage" --out results_real_v4 --arms rgate10
  echo "[$(date -Is)] done $stage"
done
