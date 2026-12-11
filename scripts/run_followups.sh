#!/bin/bash
# Runs after overlap analysis: baselines (2.5), then feature ablation (2.4) one process per dataset.
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=. KMP_DUPLICATE_LIB_OK=TRUE
.venv/bin/python scripts/baselines_cross_dataset.py > logs/baselines.log 2>&1 || { echo "FAILED: baselines" >> logs/followups.log; exit 1; }
for d in nsl-kdd unsw-nb15 uwf_zeekdata kdd99 cic-ids2017 cse-cic-ids2018; do
  .venv/bin/python scripts/feature_ablation.py --dataset $d > logs/ablation_$d.log 2>&1 || { echo "FAILED: ablation $d" >> logs/followups.log; exit 1; }
done
.venv/bin/python scripts/feature_ablation.py --report
echo "FOLLOWUPS DONE" >> logs/followups.log
