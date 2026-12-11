#!/bin/bash
# Runs the 10-repeat experiments for every dataset, one process per dataset (per-dataset peak RAM).
# Stops at the first failure. Safe to re-run: completed cells are skipped.
cd "$(dirname "$0")/.." || exit 1
source .venv/bin/activate
for d in nsl-kdd unsw-nb15 uwf_zeekdata kdd99 cic-ids2017 cse-cic-ids2018; do
  echo "=== $d $(date +%H:%M:%S) ==="
  python -u scripts/run_repeats.py --dataset "$d" --repeats 10 2>&1 | grep -v "Warn\|warnings.warn\|scikit-learn.org\|group \|\[split\]\|Feature space\|\[fit \|\[transform\|^$" | tee "logs/repeats_$d.log" 
  if [ "${PIPESTATUS[0]}" -ne 0 ]; then echo "FAILED: $d"; exit 1; fi
done
echo "ALL REPEATS DONE $(date +%H:%M:%S)"
