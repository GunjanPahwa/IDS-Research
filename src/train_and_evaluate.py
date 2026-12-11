"""Model training, evaluation, and cross-dataset generalization orchestrator.

Reads the processed Parquet files written by ``src/preprocessing/chunked.py`` and trains ONE model per
(dataset, feature space) on all training rows by streaming them into XGBoost (src/models/chunked.py).

Executes:
1. Stage 1 Binary Classifiers (datasets x Native, Common-5, Common-7).
2. Stage 2 Multi-Class Classifiers (trained attack-only; evaluated Isolated vs Cascaded End-to-End).
3. Unified Single-Stage Multi-Class Baseline.
4. Cross-Dataset Generalization Matrices (Common-5 6x6 & Common-7 4x4) from the saved Stage 1 models.
5. Persistence of models to models/ and results to results/.

Usage:
  python src/train_and_evaluate.py --datasets kdd99          # one dataset (merged into the results JSON)
  python src/train_and_evaluate.py --cross-dataset           # matrices only, from saved Stage 1 models
"""

from __future__ import annotations

import argparse
import gc
import json
import pickle
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.splits import load_train_test, required_columns
from src.evaluation.cross_dataset import run_cross_dataset_matrix
from src.evaluation.metrics import compute_binary_metrics, compute_multiclass_metrics
from src.models import chunked
from src.models.pipeline import TwoStageIDSPipeline
from src.preprocessing.artifacts import load_preprocessor


PROCESSED_DIR = ROOT / "data" / "processed"
PREPROCESSORS_DIR = ROOT / "data" / "preprocessors"
MODELS_DIR = ROOT / "models"
RESULTS_DIR = ROOT / "results"

MODELS_DIR.mkdir(exist_ok=True, parents=True)
RESULTS_DIR.mkdir(exist_ok=True, parents=True)

DATASETS = ["cic-ids2017", "cse-cic-ids2018", "kdd99", "nsl-kdd", "unsw-nb15", "uwf_zeekdata"]
# Processed-file keys -> names in src/data/registry.py
REGISTRY_NAMES = {
    "cic-ids2017": "CIC-IDS2017",
    "cse-cic-ids2018": "CSE-CIC-IDS2018",
    "kdd99": "KDD99",
    "nsl-kdd": "NSL-KDD",
    "unsw-nb15": "UNSW-NB15",
    "uwf_zeekdata": "UWF ZeekData",
}
COMMON7_DATASETS = ["cic-ids2017", "cse-cic-ids2018", "unsw-nb15", "uwf_zeekdata"]


def peak_rss_mb() -> float:
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(rss / 1024**2 if sys.platform == "darwin" else rss / 1024, 1)


def split_path(key: str, split: str) -> Path:
    path = PROCESSED_DIR / f"{key}_{split}.parquet"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run: python -m src.preprocessing.chunked --dataset <name>")
    return path


def load_multiclass_data(dataset_name: str, feature_space: str = "Common-5") -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Extract aligned matrices straight from the raw data for the same train/test split Stage 1 uses.

    Loads the whole split into memory, so it is only meant for the smaller datasets / diagnostics
    (scripts/weighting_study.py). The training pipeline streams the processed Parquet instead.
    """
    print(f"  [Loader] Extracting multiclass targets for {dataset_name} ({feature_space})...")
    registry_name = REGISTRY_NAMES[dataset_name]
    fs_key = feature_space.lower().replace("-", "")
    pre = load_preprocessor(PREPROCESSORS_DIR / f"{dataset_name}_{fs_key}_preprocessor.pkl")

    columns = None if feature_space == "native" else required_columns(registry_name)
    df_train_raw, df_test_raw = load_train_test(registry_name, ROOT, columns=columns)

    def _transform_chunked(df):
        X_parts, y_bin_parts, y_mul_parts = [], [], []
        chunk_size = 300000
        for i in range(0, len(df), chunk_size):
            chunk = df.iloc[i : i + chunk_size]
            Xc, ybc, ymc = pre.transform(chunk)
            X_parts.append(Xc)
            y_bin_parts.append(ybc)
            y_mul_parts.append(ymc)
        return np.vstack(X_parts), np.concatenate(y_bin_parts), np.concatenate(y_mul_parts)

    X_train, y_bin_train, y_mul_train = _transform_chunked(df_train_raw)
    X_test, y_bin_test, y_mul_test = _transform_chunked(df_test_raw)

    del df_train_raw, df_test_raw
    gc.collect()

    return X_train, y_bin_train.astype(int), y_mul_train, X_test, y_bin_test.astype(int), y_mul_test


def save_model_artifact(model_obj: Any, name: str):
    path = MODELS_DIR / f"{name}.pkl"
    with open(path, "wb") as f:
        pickle.dump(model_obj, f)
    print(f"    [Model Saved] {path}")


def load_model_artifact(name: str) -> Any:
    with open(MODELS_DIR / f"{name}.pkl", "rb") as f:
        return pickle.load(f)


def evaluate_stage1(clf, test_path: Path) -> dict[str, Any]:
    """Stream the test split through a Stage 1 model and compute binary metrics."""
    feats = chunked.feature_names(test_path)
    y_true, y_pred, y_prob = [], [], []
    for df in chunked.iter_batches(test_path, feats + ["label"]):
        X = df[feats].to_numpy(dtype=np.float32)
        y_true.append(df["label"].to_numpy().astype(int))
        y_pred.append(clf.predict(X))
        y_prob.append(clf.predict_proba(X)[:, 1])
    return compute_binary_metrics(np.concatenate(y_true), np.concatenate(y_pred), np.concatenate(y_prob))


def run_stage1_binary_benchmarks() -> dict[str, Any]:
    print("\n" + "=" * 80)
    print("STAGE 1: BINARY CLASSIFIER BENCHMARKS (DATASETS x FEATURE SPACES)")
    print("=" * 80)

    results: dict[str, dict] = {}
    runs = []
    for ds in DATASETS:
        runs.append((ds, "native", f"{ds}_native"))
        runs.append((ds, "Common-5", f"{ds}_common5"))
        if ds in COMMON7_DATASETS:
            runs.append((ds, "Common-7", f"{ds}_common7"))

    print(f"{'Dataset Key':<30} | {'Acc':>8} | {'Prec':>8} | {'Rec':>8} | {'F1':>8} | {'ROC-AUC':>8} | {'Time(s)':>7}")
    print("-" * 88)

    for ds_name, fs, key in runs:
        t0 = time.time()
        clf = chunked.fit_stage1(split_path(key, "train"))
        metrics = evaluate_stage1(clf, split_path(key, "test"))
        metrics["training_time_sec"] = round(time.time() - t0, 1)

        results[key] = metrics
        save_model_artifact(clf, f"stage1_binary_{key}")

        auc_str = f"{metrics['roc_auc']:.4f}" if metrics["roc_auc"] is not None else "N/A"
        print(f"{key:<30} | {metrics['accuracy']:>8.4f} | {metrics['precision']:>8.4f} | {metrics['recall']:>8.4f} | {metrics['f1']:>8.4f} | {auc_str:>8} | {metrics['training_time_sec']:>7.1f}")

    return results


def run_stage2_and_unified_benchmarks(suffix: str = "common5") -> dict[str, Any]:
    print("\n" + "=" * 80)
    print(f"STAGE 2 & UNIFIED BENCHMARKS ({suffix.upper()} FEATURE SPACE)")
    print("=" * 80)

    results: dict[str, dict] = {}

    print(f"{'Dataset':<16} | {'Two-Stage (Cascaded) Macro F1':>30} | {'Unified Single-Stage Macro F1':>30} | {'Stage 2 Isolated Macro F1':>26}")
    print("-" * 110)

    for ds in (DATASETS if suffix == "common5" else COMMON7_DATASETS):
        t0 = time.time()
        key = f"{ds}_{suffix}"
        train_path, test_path = split_path(key, "train"), split_path(key, "test")

        # Stage 2 attack-only classifier (trained exclusively on ground-truth attacks) and unified baseline.
        stage2_clf = chunked.fit_stage2(train_path)
        save_model_artifact(stage2_clf, f"stage2_multiclass_{ds}_{suffix}")
        unified_clf = chunked.fit_unified(train_path)
        save_model_artifact(unified_clf, f"unified_singlestage_{ds}_{suffix}")

        stage1_clf = load_model_artifact(f"stage1_binary_{key}")
        pipeline = TwoStageIDSPipeline(stage1_clf, stage2_clf)

        feats = chunked.feature_names(test_path)
        y_true, p_cascaded, p_unified, iso_true, iso_pred = [], [], [], [], []
        for df in chunked.iter_batches(test_path, feats + ["label_multiclass"]):
            X = df[feats].to_numpy(dtype=np.float32)
            y = df["label_multiclass"].to_numpy().astype(str)
            y_true.append(y)
            p_cascaded.append(pipeline.predict(X))        # (b) cascaded end-to-end
            p_unified.append(unified_clf.predict(X))
            atk = y != "BENIGN"                           # (a) isolated: ground-truth attacks only
            if atk.any():
                iso_true.append(y[atk])
                iso_pred.append(stage2_clf.predict(X[atk]))

        cascaded_metrics = compute_multiclass_metrics(np.concatenate(y_true), np.concatenate(p_cascaded))
        unified_metrics = compute_multiclass_metrics(np.concatenate(y_true), np.concatenate(p_unified))
        isolated_metrics = compute_multiclass_metrics(np.concatenate(iso_true), np.concatenate(iso_pred))

        results[ds] = {
            "two_stage_cascaded": cascaded_metrics,
            "unified_single_stage": unified_metrics,
            "stage2_isolated_attack_only": isolated_metrics,
            "elapsed_sec": round(time.time() - t0, 1),
        }

        print(
            f"{ds:<16} | "
            f"{cascaded_metrics['macro_f1']:>30.4f} | "
            f"{unified_metrics['macro_f1']:>30.4f} | "
            f"{isolated_metrics['macro_f1']:>26.4f}"
        )

    return results


def run_cross_dataset_generalization_benchmarks() -> dict[str, Any]:
    """Cross-dataset matrices from the saved Stage 1 models (nothing is retrained)."""
    print("\n" + "=" * 80)
    print("CROSS-DATASET GENERALIZATION BENCHMARKS")
    print("=" * 80)

    out = {}
    for label, suffix, names in [("common5_matrix", "common5", DATASETS), ("common7_matrix", "common7", COMMON7_DATASETS)]:
        print(f"\n--- {suffix} feature space ({len(names)}x{len(names)} matrix) ---")
        models = {ds: load_model_artifact(f"stage1_binary_{ds}_{suffix}") for ds in names}
        data = {ds: chunked.load_xy(split_path(f"{ds}_{suffix}", "test")) for ds in names}
        res = run_cross_dataset_matrix(models, data)

        print(f"\n{suffix} Binary F1-Score Matrix (Rows = Train Source, Cols = Test Target):")
        header = f"{'Source':<18}" + "".join(f"{d:>16}" for d in res["datasets"])
        print(header)
        print("-" * len(header))
        for i, src in enumerate(res["datasets"]):
            print(f"{src:<18}" + "".join(f"{res['f1_matrix'][i][j]:>16.4f}" for j in range(len(res["datasets"]))))
        out[label] = res
    return out


def main():
    global DATASETS, COMMON7_DATASETS

    parser = argparse.ArgumentParser(description="Train and evaluate the NIDS model suite.")
    parser.add_argument(
        "--datasets", nargs="+", choices=DATASETS, default=None,
        help="Run only these datasets (default: all). Partial runs update their entries in "
             "results/model_benchmarks.json and skip the cross-dataset matrices.",
    )
    parser.add_argument(
        "--cross-dataset", action="store_true",
        help="Only (re)compute the cross-dataset matrices from the saved Stage 1 models.",
    )
    args = parser.parse_args()
    results_json = RESULTS_DIR / "model_benchmarks.json"

    if args.cross_dataset:
        full_output = json.loads(results_json.read_text())
        full_output["cross_dataset_generalization"] = run_cross_dataset_generalization_benchmarks()
        results_json.write_text(json.dumps(full_output, indent=2))
        print(f"[✓] Cross-dataset results saved to {results_json}")
        return

    partial = args.datasets is not None and set(args.datasets) != set(DATASETS)
    if args.datasets:
        DATASETS = [d for d in DATASETS if d in args.datasets]
        COMMON7_DATASETS = [d for d in COMMON7_DATASETS if d in args.datasets]

    print("================================================================================")
    print("STARTING NIDS MODEL TRAINING & EVALUATION SUITE")
    print("================================================================================")
    start_total_time = time.time()

    stage1_results = run_stage1_binary_benchmarks()
    multiclass_results = run_stage2_and_unified_benchmarks()
    multiclass_results_c7 = run_stage2_and_unified_benchmarks("common7") if COMMON7_DATASETS else {}
    cross_dataset_results = None if partial else run_cross_dataset_generalization_benchmarks()

    total_elapsed = round(time.time() - start_total_time, 1)
    run_info = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "datasets": DATASETS,
        "seconds": total_elapsed,
        "peak_rss_mb": peak_rss_mb(),
    }
    if results_json.exists():
        full_output = json.loads(results_json.read_text())
        full_output.setdefault("meta", {}).setdefault("runs", []).append(run_info)
        full_output["stage1_binary"].update(stage1_results)
        full_output["stage2_multiclass_and_unified"].update(multiclass_results)
        full_output.setdefault("stage2_multiclass_and_unified_common7", {}).update(multiclass_results_c7)
        if cross_dataset_results is not None:
            full_output["cross_dataset_generalization"] = cross_dataset_results
    else:
        full_output = {
            "meta": {"runs": [run_info]},
            "stage1_binary": stage1_results,
            "stage2_multiclass_and_unified": multiclass_results,
            "stage2_multiclass_and_unified_common7": multiclass_results_c7,
            "cross_dataset_generalization": cross_dataset_results,
        }

    results_json.write_text(json.dumps(full_output, indent=2))
    print("\n" + "=" * 80)
    print(f"[✓] EXPERIMENTS COMPLETE. Results saved to {results_json}")
    print(f"Total time elapsed: {total_elapsed}s | peak RAM: {run_info['peak_rss_mb']} MB")
    print("=" * 80)


if __name__ == "__main__":
    main()
