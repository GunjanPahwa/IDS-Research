"""Section 2.4: leave-one-feature-group-out ablation on Common-5 (fixed split, sqrt_balanced).

Groups: duration, src_bytes, dst_bytes, protocol (4 one-hot columns), service (10 one-hot columns).
For each dataset and each dropped group, Stage 1, Stage 2 and unified models are retrained from scratch on the
reduced training Parquet and evaluated on the same test rows as the full model. The packet-count group is
covered by the Common-5 vs Common-7 comparison in the repeats (Common-7 = Common-5 + src/dst packets).
Single fixed split, no repeats -> no CIs; differences of a few thousandths are within the repeat std in
results/repeats_summary.md. Output: results/feature_ablation/<dataset>.json (resumable) and feature_ablation.md.

    python scripts/feature_ablation.py --dataset kdd99
    python scripts/feature_ablation.py --report
"""
from __future__ import annotations
import argparse, json, shutil, sys, tempfile, time
from pathlib import Path
import pyarrow as pa, pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from run_repeats import evaluate, save_json  # noqa
from src.models import chunked  # noqa

P = ROOT / "data" / "processed"
OUT = ROOT / "results" / "feature_ablation"
DATASETS = ["nsl-kdd", "unsw-nb15", "uwf_zeekdata", "kdd99", "cic-ids2017", "cse-cic-ids2018"]
GROUPS = {"duration": ["duration"], "src_bytes": ["src_bytes"], "dst_bytes": ["dst_bytes"], "protocol": "protocol_", "service": "service_"}


def cols_of(group, feats):
    g = GROUPS[group]
    return [f for f in feats if f.startswith(g)] if isinstance(g, str) else [f for f in g if f in feats]


def subset(src: Path, dst: Path, keep: list[str]):
    w = None
    for b in pq.ParquetFile(src).iter_batches(batch_size=500_000, columns=keep + list(chunked.LABEL_COLS)):
        t = pa.Table.from_batches([b])
        w = w or pq.ParquetWriter(dst, t.schema, compression="zstd")
        w.write_table(t)
    w.close()


def run(ds):
    tr, te = P / f"{ds}_common5_train.parquet", P / f"{ds}_common5_test.parquet"
    feats = chunked.feature_names(tr)
    path = OUT / f"{ds}.json"
    res = json.loads(path.read_text()) if path.exists() else {"dataset": ds, "feature_space": "Common-5", "scheme": "sqrt_balanced", "cells": {}}
    for drop in ["(none)"] + list(GROUPS):
        if drop in res["cells"]:
            continue
        t0 = time.time()
        dropped = [] if drop == "(none)" else cols_of(drop, feats)
        keep = [f for f in feats if f not in dropped]
        tmp = Path(tempfile.mkdtemp(dir=P / "_work" if (P / "_work").exists() else None))
        try:
            subset(tr, tmp / "tr.parquet", keep); subset(te, tmp / "te.parquet", keep)
            models = (chunked.fit_stage1(tmp / "tr.parquet"), chunked.fit_stage2(tmp / "tr.parquet"), chunked.fit_unified(tmp / "tr.parquet"))
            r = evaluate(models, tmp / "te.parquet", None)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        r["dropped_columns"] = dropped; r["n_features"] = len(keep)
        r.pop("stage1_dropped_by_class", None)
        res["cells"][drop] = r
        save_json(path, res)
        print(f"{ds} drop={drop:<10} s1F1={r['stage1']['f1']:.4f} FPR={r['stage1']['fpr']} casc={r['cascaded']['macro_f1']:.4f} uni={r['unified']['macro_f1']:.4f} ({time.time()-t0:.0f}s)", flush=True)


def report():
    L = ["# Feature ablation (Common-5, leave-one-group-out, fixed split, sqrt_balanced, single run)", "",
         "Entries: value with the group removed (Δ vs full model in brackets). No repeats: see repeat std in `repeats_summary.md` before reading small Δ as real.", "",
         "| Dataset | Dropped | Stage 1 F1 | Stage 1 FPR | Two-stage Macro-F1 | Unified Macro-F1 |", "|---|---|---|---|---|---|"]
    for ds in DATASETS:
        p = OUT / f"{ds}.json"
        if not p.exists(): continue
        c = json.loads(p.read_text())["cells"]; base = c.get("(none)")
        for k, r in c.items():
            g = lambda blk, m: r[blk][m]
            def f(blk, m):
                v = g(blk, m)
                return f"{v:.4f}" + ("" if k == "(none)" or base is None else f" ({v - base[blk][m]:+.4f})")
            L.append(f"| {ds} | {k} | {f('stage1','f1')} | {f('stage1','fpr')} | {f('cascaded','macro_f1')} | {f('unified','macro_f1')} |")
    (ROOT / "results" / "feature_ablation.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dataset", choices=DATASETS); ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.dataset: run(a.dataset)
    if a.report: report()
