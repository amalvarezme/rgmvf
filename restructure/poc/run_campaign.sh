#!/usr/bin/env bash
# Approved protocol (sections-restructure/06-methods.md): LR search -> main campaign -> shift split.
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONWARNINGS=ignore
PY=.venv/bin/python
for stage in lr main shift; do
  echo "[$(date -Is)] start $stage"
  $PY real.py "$stage" --out results_real
  echo "[$(date -Is)] done $stage"
done
