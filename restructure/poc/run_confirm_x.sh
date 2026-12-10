#!/usr/bin/env bash
# rgate5_t2x: same model, training and LR as rgate5_t2 (lr.json copied from results_real_v2); only the reported
# reliability changes to g * M * softmax(c). No LR stage: the training is identical by construction.
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONWARNINGS=ignore
PY=.venv/bin/python
for stage in main shift; do
  echo "[$(date -Is)] start $stage"
  $PY real.py "$stage" --out results_real_v3 --arms rgate5_t2x
  echo "[$(date -Is)] done $stage"
done
