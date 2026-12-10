"""Repeated-experiment runner (section 2.2 / 2.3).

For ONE dataset, run N repeats. Every repeat:
  1. builds a fresh train/test partition (chunked, bounded memory) and refits the preprocessor on that
     repeat's training rows;
       - KDD99, UWF, CIC-IDS2017, CSE-CIC-IDS2018: new stratified 80/20 split (seed = 100 + repeat);
       - NSL-KDD, UNSW-NB15 (official test set): the training rows are bootstrap-resampled and the official
         test rows are bootstrap-resampled for evaluation (same test indices for every model in the repeat);
  2. for Common-5 and Common-7 (Common-7 only where compatible; native is skipped) and for each weighting
     scheme (sqrt_balanced = default, none and balanced = sensitivity analysis), RETRAINS Stage 1,
     Stage 2 (attack-only) and the unified model on that repeat's training split. No saved model is reused;
  3. evaluates on that repeat's test split and stores binary metrics (incl. FPR/FNR), cascaded and
     unified multiclass metrics (incl. per-class precision/recall and confusion matrices), the Stage-2
     isolated result, and how many attacks of each class Stage 1 drops.

Results are written to results/repeats/<dataset>.json after every (repeat, feature space, scheme) cell,
so an interrupted run resumes where it stopped. Run one dataset per process (peak RAM is per process):

    python scripts/run_repeats.py --dataset unsw-nb15 --repeats 10
"""

from __future__ import annotations

import argparse
import json
import resource
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluation.metrics import compute_binary_metrics, compute_multiclass_metrics  # noqa: E402
from src.models import chunked  # noqa: E402
from src.preprocessing.chunked import ChunkedDatasetProcessor, DATASET_KEYS, FEATURE_SPACES  # noqa: E402

RESULTS_DIR = ROOT / "results" / "repeats"
WORK_ROOT = ROOT / "data" / "processed" / "_work"
SCHEMES = ["sqrt_balanced", "none", "balanced"]
PREDEFINED = {"nsl-kdd", "unsw-nb15"}          # official test set -> bootstrap
NO_COMMON7 = {"kdd99", "nsl-kdd"}
SEED_BASE = 100


def peak_rss_mb() -> float:
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(rss / 1024**2 if sys.platform == "darwin" else rss / 1024, 1)


def save_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    tmp.replace(path)


def per_class_report(y_true, y_pred, labels):
    p, r, f, s = precision_recall_fscore_support(y_true, y_pred, labels=labels, zero_division=0)
    return {l: {"precision": round(float(p[i]), 6), "recall": round(float(r[i]), 6),
                "f1": round(float(f[i]), 6), "support": int(s[i])} for i, l in enumerate(labels)}


def multiclass_block(y_true, y_pred):
    m = compute_multiclass_metrics(y_true, y_pred)
    m["per_class"] = per_class_report(y_true, y_pred, m["labels"])
    return m


def predict_all(models, test_path: Path, boot_idx):
    """Stream the test split through the three models once; return aligned label/prediction arrays."""
    s1, s2, uni = models
    feats = chunked.feature_names(test_path)
    parts = {"y_bin": [], "y_mul": [], "p1": [], "pred1": [], "pred2": [], "predu": []}
    for df in chunked.iter_batches(test_path, feats + ["label", "label_multiclass"]):
        X = df[feats].to_numpy(dtype=np.float32)
        parts["y_bin"].append(df["label"].to_numpy().astype(int))
        parts["y_mul"].append(df["label_multiclass"].to_numpy().astype(str))
        parts["p1"].append(s1.predict_proba(X)[:, 1])
        parts["pred1"].append(s1.predict(X).astype(int))
        parts["pred2"].append(s2.predict(X).astype(str))
        parts["predu"].append(uni.predict(X).astype(str))
    out = {k: np.concatenate(v) for k, v in parts.items()}
    if boot_idx is not None:
        out = {k: v[boot_idx] for k, v in out.items()}
    return out


def evaluate(models, test_path: Path, boot_idx) -> dict:
    a = predict_all(models, test_path, boot_idx)
    b = compute_binary_metrics(a["y_bin"], a["pred1"], a["p1"])
    tn, fp = b["confusion_matrix"][0]
    fn, tp = b["confusion_matrix"][1]
    b["fpr"] = round(fp / (fp + tn), 6) if fp + tn else None
    b["fnr"] = round(fn / (fn + tp), 6) if fn + tp else None

    # How many attacks of each class does Stage 1 discard (predict benign)?
    drops = {}
    for c in sorted(set(a["y_mul"]) - {"BENIGN"}):
        m = a["y_mul"] == c
        drops[c] = {"n": int(m.sum()), "dropped_by_stage1": int((a["pred1"][m] == 0).sum())}

    cascaded_pred = np.where(a["pred1"] == 1, a["pred2"], "BENIGN").astype(object)
    atk = a["y_mul"] != "BENIGN"
    return {
        "stage1": b,
        "stage1_dropped_by_class": drops,
        "cascaded": multiclass_block(a["y_mul"], cascaded_pred),
        "unified": multiclass_block(a["y_mul"], a["predu"]),
        "stage2_isolated": compute_multiclass_metrics(a["y_mul"][atk], a["pred2"][atk]) | {},
        "n_test_rows_evaluated": int(len(a["y_bin"])),
    }


def run_repeat(dataset: str, r: int, results: dict, out_path: Path) -> None:
    seed = SEED_BASE + r
    spaces = [("Common-5", "cross-dataset")] + ([] if dataset in NO_COMMON7 else [("Common-7", "cross-dataset")])
    needed = [f"{fs}|{sch}" for fs, _ in spaces for sch in SCHEMES]
    rep = results["repeats"].setdefault(str(r), {"seed": seed, "cells": {}})
    if all(c in rep["cells"] for c in needed):
        print(f"[repeat {r}] already complete", flush=True)
        return

    t0 = time.time()
    work = WORK_ROOT / f"repeat_{dataset}"
    shutil.rmtree(work, ignore_errors=True)
    proc = ChunkedDatasetProcessor(
        dataset, work / "processed", work / "pre", work / "work",
        seed=seed, bootstrap_train=dataset in PREDEFINED, feature_spaces=spaces,
    )
    proc.run()
    info = proc.state["done"]
    rep["n_train_raw"] = info["split"]["train_rows"]
    rep["n_test_raw"] = info["split"]["test_rows"]
    print(f"[repeat {r}] seed={seed} preprocess {time.time() - t0:.0f}s", flush=True)

    boot_idx = None
    for fs, _ in spaces:
        key = f"{dataset}_{fs.lower().replace('-', '')}"
        train_path, test_path = work / "processed" / f"{key}_train.parquet", work / "processed" / f"{key}_test.parquet"
        rep.setdefault("n_train", {})[fs] = info[f"transform_{fs}"]["train"]["rows"]
        rep.setdefault("n_test", {})[fs] = info[f"transform_{fs}"]["test"]["rows"]
        if dataset in PREDEFINED:  # one bootstrap of the official test rows per (repeat, feature space)
            n = rep["n_test"][fs]
            boot_idx = np.random.default_rng(seed + 10_000).integers(0, n, size=n)
        for scheme in SCHEMES:
            cell = f"{fs}|{scheme}"
            if cell in rep["cells"]:
                continue
            t1 = time.time()
            models = (chunked.fit_stage1(train_path, scheme), chunked.fit_stage2(train_path, scheme),
                      chunked.fit_unified(train_path, scheme))
            train_s = time.time() - t1
            res = evaluate(models, test_path, boot_idx)
            res["train_seconds"] = round(train_s, 1)
            rep["cells"][cell] = res
            save_json(out_path, results)
            print(f"[repeat {r}] {cell:<28} s1F1={res['stage1']['f1']:.4f} FPR={res['stage1']['fpr']} "
                  f"cascM-F1={res['cascaded']['macro_f1']:.4f} uniM-F1={res['unified']['macro_f1']:.4f} "
                  f"({time.time() - t1:.0f}s)", flush=True)
    shutil.rmtree(work, ignore_errors=True)
    rep["seconds"] = round(time.time() - t0, 1)
    save_json(out_path, results)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=list(DATASET_KEYS))
    ap.add_argument("--repeats", type=int, default=10)
    args = ap.parse_args()

    out_path = RESULTS_DIR / f"{args.dataset}.json"
    results = json.loads(out_path.read_text()) if out_path.exists() else {
        "dataset": args.dataset,
        "protocol": "bootstrap of train and of the official test set" if args.dataset in PREDEFINED
                    else "new stratified 80/20 split per repeat",
        "schemes": SCHEMES, "seed_base": SEED_BASE, "repeats": {},
    }
    t0 = time.time()
    for r in range(args.repeats):
        run_repeat(args.dataset, r, results, out_path)
    results.setdefault("runs", []).append(
        {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": round(time.time() - t0, 1), "peak_rss_mb": peak_rss_mb()}
    )
    save_json(out_path, results)
    print(f"\n{args.dataset}: {time.time() - t0:.0f}s | peak RAM {peak_rss_mb()} MB", flush=True)


if __name__ == "__main__":
    main()
