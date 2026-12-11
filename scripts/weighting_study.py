"""Class-weighting study for the unified Common-5 classifier (KDD99, NSL-KDD, UNSW-NB15).

Compares no weights, balanced and square-root-balanced sample weights on a stratified validation
split carved out of TRAIN (the official/held-out test set is never used for the comparison).
Also checks whether removing the RobustScaler (Common-5 is now unscaled) changes anything, and
reports label conflicts among identical Common-5 vectors (an upper bound on achievable accuracy).

Usage: python scripts/weighting_study.py [--stage unified|stage1] [--datasets kdd99 nsl-kdd unsw-nb15]
Output: results/weighting_study.json (unified results at the top level of each dataset entry,
Stage 1 binary results under the "stage1" key, including false-positive rate).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, RobustScaler
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.train_and_evaluate import load_multiclass_data  # noqa: E402

OUT = ROOT / "results" / "weighting_study.json"

XGB_PARAMS = dict(
    n_estimators=200, max_depth=6, learning_rate=0.1, tree_method="hist",
    n_jobs=-1, random_state=42, verbosity=0,
)


def make_weights(y_enc: np.ndarray, scheme: str) -> np.ndarray | None:
    if scheme == "none":
        return None
    w = compute_sample_weight("balanced", y_enc)
    return np.sqrt(w) if scheme == "sqrt_balanced" else w


def evaluate(y_true: np.ndarray, y_pred: np.ndarray, classes: list[str]) -> dict:
    labels = list(range(len(classes)))
    p, r, f, s = precision_recall_fscore_support(y_true, y_pred, labels=labels, zero_division=0)
    present = s > 0
    return {
        "accuracy": float((y_true == y_pred).mean()),
        "macro_f1_present_classes": float(f[present].mean()),
        "weighted_f1": float(np.average(f, weights=s)),
        "per_class": {
            c: {"support": int(s[i]), "precision": float(p[i]), "recall": float(r[i]), "f1": float(f[i])}
            for i, c in enumerate(classes)
        },
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
    }


def conflict_stats(X: np.ndarray, y_enc: np.ndarray) -> dict:
    """Share of rows whose identical feature vector carries more than one label + accuracy ceiling."""
    keys = pd.util.hash_pandas_object(pd.DataFrame(X), index=False).to_numpy()
    df = pd.DataFrame({"k": keys, "y": y_enc})
    counts = df.groupby(["k", "y"]).size().rename("n").reset_index()
    per_key = counts.groupby("k")["n"].agg(["sum", "max", "count"])
    return {
        "rows": int(len(df)),
        "unique_vectors": int(len(per_key)),
        "rows_in_conflicting_vectors": int(per_key.loc[per_key["count"] > 1, "sum"].sum()),
        "accuracy_ceiling_majority_label_per_vector": float(per_key["max"].sum() / per_key["sum"].sum()),
    }


def fit_eval(X_fit, y_fit, X_val, y_val, classes, scheme) -> dict:
    t0 = time.time()
    model = XGBClassifier(objective="multi:softprob", **XGB_PARAMS)
    model.fit(X_fit, y_fit, sample_weight=make_weights(y_fit, scheme))
    res = evaluate(y_val, model.predict(X_val), classes)
    res["fit_seconds"] = round(time.time() - t0, 1)
    return res


def run_stage1(ds: str) -> dict:
    """Stage 1 (binary) three-way weighting comparison on a stratified validation split of train."""
    print(f"\n{'=' * 80}\n{ds} — Stage 1 binary\n{'=' * 80}", flush=True)
    X_tr, y_bin, _, _, _, _ = load_multiclass_data(ds, "Common-5")
    y_bin = y_bin.astype(int)
    idx_fit, idx_val = train_test_split(
        np.arange(len(y_bin)), test_size=0.2, random_state=42, stratify=y_bin
    )
    X_fit, X_val, y_fit, y_val = X_tr[idx_fit], X_tr[idx_val], y_bin[idx_fit], y_bin[idx_val]
    print(f"fit attack share: {y_fit.mean():.4f}")
    out = {}
    for scheme in ["none", "balanced", "sqrt_balanced"]:
        t0 = time.time()
        model = XGBClassifier(objective="binary:logistic", eval_metric="logloss", **XGB_PARAMS)
        model.fit(X_fit, y_fit, sample_weight=make_weights(y_fit, scheme))
        pred = model.predict(X_val)
        tn, fp, fn, tp = confusion_matrix(y_val, pred, labels=[0, 1]).ravel()
        res = {
            "accuracy": float((pred == y_val).mean()),
            "precision": float(tp / max(tp + fp, 1)),
            "recall": float(tp / max(tp + fn, 1)),
            "f1": float(2 * tp / max(2 * tp + fp + fn, 1)),
            "false_positive_rate": float(fp / max(fp + tn, 1)),
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
            "fit_seconds": round(time.time() - t0, 1),
        }
        out[scheme] = res
        print(f"[{scheme:<14}] acc={res['accuracy']:.4f} P={res['precision']:.4f} R={res['recall']:.4f} "
              f"F1={res['f1']:.4f} FPR={res['false_positive_rate']:.4f}", flush=True)
    return out


def run(ds: str) -> dict:
    print(f"\n{'=' * 80}\n{ds}\n{'=' * 80}", flush=True)
    X_tr, _, y_mul_tr, _, _, _ = load_multiclass_data(ds, "Common-5")
    enc = LabelEncoder().fit(y_mul_tr)
    classes = list(enc.classes_)
    y_enc = enc.transform(y_mul_tr)

    counts = np.bincount(y_enc, minlength=len(classes))
    n, k = len(y_enc), len(classes)
    class_info = {
        c: {
            "train_count": int(counts[i]),
            "balanced_weight": float(n / (k * counts[i])),
            "sqrt_balanced_weight": float(np.sqrt(n / (k * counts[i]))),
        }
        for i, c in enumerate(classes)
    }
    print(f"{'class':<26}{'train n':>10}{'balanced w':>14}{'sqrt-bal w':>12}")
    for c, v in class_info.items():
        print(f"{c:<26}{v['train_count']:>10}{v['balanced_weight']:>14.3f}{v['sqrt_balanced_weight']:>12.3f}")

    try:
        idx_fit, idx_val = train_test_split(np.arange(n), test_size=0.2, random_state=42, stratify=y_enc)
    except ValueError:
        idx_fit, idx_val = train_test_split(np.arange(n), test_size=0.2, random_state=42)
    X_fit, X_val, y_fit, y_val = X_tr[idx_fit], X_tr[idx_val], y_enc[idx_fit], y_enc[idx_val]

    conflicts = conflict_stats(X_fit, y_fit)
    print("label conflicts among identical Common-5 vectors (fit split):", conflicts, flush=True)

    out = {"classes": class_info, "conflicts": conflicts, "schemes": {}, "scaler_check": {}}
    for scheme in ["none", "balanced", "sqrt_balanced"]:
        res = fit_eval(X_fit, y_fit, X_val, y_val, classes, scheme)
        out["schemes"][scheme] = res
        print(f"[{scheme:<14}] val acc={res['accuracy']:.4f} macroF1={res['macro_f1_present_classes']:.4f} "
              f"weightedF1={res['weighted_f1']:.4f} ({res['fit_seconds']}s)", flush=True)

    # Scaler check: same model/weights, RobustScaler fitted on the fit split (the old pipeline behaviour).
    scaler = RobustScaler().fit(X_fit)
    for scheme in ["none", "balanced"]:
        res = fit_eval(scaler.transform(X_fit), y_fit, scaler.transform(X_val), y_val, classes, scheme)
        out["scaler_check"][scheme] = {k: res[k] for k in ("accuracy", "macro_f1_present_classes", "weighted_f1")}
        print(f"[scaled+{scheme:<9}] val acc={res['accuracy']:.4f} macroF1={res['macro_f1_present_classes']:.4f} "
              f"weightedF1={res['weighted_f1']:.4f}", flush=True)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--datasets", nargs="+", default=["unsw-nb15", "nsl-kdd", "kdd99"])
    parser.add_argument("--stage", choices=["unified", "stage1"], default="unified")
    args = parser.parse_args()
    results = json.loads(OUT.read_text()) if OUT.exists() else {}
    for ds in args.datasets:
        if args.stage == "stage1":
            results.setdefault(ds, {})["stage1"] = run_stage1(ds)
        else:
            results.setdefault(ds, {}).update(run(ds))
        OUT.write_text(json.dumps(results, indent=2))
    print(f"\nSaved {OUT}")


if __name__ == "__main__":
    main()
