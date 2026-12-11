"""Section 2.1: results with and without test rows whose feature vector also appears in train.

For every dataset and cross-dataset feature space (Common-5, Common-7 where compatible) on the fixed
split used by the saved models, a test row is "overlapping" if its exact float32 feature vector occurs in
the training set (any label). Saved Stage 1 / Stage 2 / unified models are evaluated on all test rows and on
non-overlapping rows only. Row identity uses a 64-bit multiply-xor hash of the float32 bit patterns.
Output: results/overlap_analysis.json and .md
"""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd, joblib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.metrics import compute_binary_metrics, compute_multiclass_metrics  # noqa
from src.models import chunked  # noqa

DATASETS = ["kdd99", "nsl-kdd", "unsw-nb15", "uwf_zeekdata", "cic-ids2017", "cse-cic-ids2018"]
NO_C7 = {"kdd99", "nsl-kdd"}
P = ROOT / "data" / "processed"
rng = np.random.default_rng(12345)
MULT = None


def row_hash(X: np.ndarray) -> np.ndarray:
    global MULT
    bits = np.ascontiguousarray(X, dtype=np.float32).view(np.uint32).astype(np.uint64)
    if MULT is None or len(MULT) != bits.shape[1]:
        MULT = rng.integers(1, 2**63, size=bits.shape[1], dtype=np.uint64) | np.uint64(1)
    h = (bits * MULT).sum(axis=1, dtype=np.uint64)
    return h ^ (h >> np.uint64(29))


def hashes(path, feats, with_label=False):
    hs, ys = [], []
    for df in chunked.iter_batches(path, feats + ["label"]):
        hs.append(row_hash(df[feats].to_numpy(np.float32)))
        ys.append(df["label"].to_numpy())
    return np.concatenate(hs), np.concatenate(ys)


def metrics(y_bin, y_mul, p1, pred1, pred2, predu):
    b = compute_binary_metrics(y_bin, pred1, p1)
    tn, fp = b["confusion_matrix"][0]; fn, tp = b["confusion_matrix"][1]
    casc = np.where(pred1 == 1, pred2, "BENIGN").astype(object)
    cls = pd.Series(y_mul[y_mul != "BENIGN"]).value_counts()
    n_b, n_a = int((y_bin == 0).sum()), int((y_bin == 1).sum())
    min_cls = int(cls.min()) if len(cls) else 0
    flag = ("TOO SMALL (<1000 rows or <100 of a class)" if len(y_bin) < 1000 or n_b < 100 or n_a < 100
            else "macro-F1 unreliable (an attack class has <30 rows)" if min_cls < 30 else "")
    return {"n": int(len(y_bin)), "n_benign": n_b, "n_attack": n_a, "attack_recall": b["recall"], "n_attack_classes": int(len(cls)),
            "min_attack_class_rows": min_cls, "flag": flag, "attack_fraction": float(np.mean(y_bin)),
            "stage1_f1": b["f1"], "stage1_fpr": fp / (fp + tn) if fp + tn else None,
            "stage1_recall": b["recall"],
            "cascaded_macro_f1": compute_multiclass_metrics(y_mul, casc)["macro_f1"],
            "unified_macro_f1": compute_multiclass_metrics(y_mul, predu)["macro_f1"],
            "cascaded_accuracy": float(np.mean(casc == y_mul)), "unified_accuracy": float(np.mean(predu == y_mul))}


def main():
    out = {}
    for ds in DATASETS:
        for fs in ["common5"] + ([] if ds in NO_C7 else ["common7"]):
            key = f"{ds}_{fs}"
            tr, te = P / f"{key}_train.parquet", P / f"{key}_test.parquet"
            feats = chunked.feature_names(te)
            htr, ytr = hashes(tr, feats)
            s = pd.DataFrame({"h": htr, "y": ytr}).groupby("h")["y"].agg(["mean", "size"])
            hte, yte = hashes(te, feats)
            idx = s.index.get_indexer(hte)
            overlap = idx >= 0
            # label agreement of overlapping rows with the training majority label for the same vector
            maj = np.where(overlap, (s["mean"].to_numpy()[np.maximum(idx, 0)] >= 0.5).astype(int), -1)
            s1 = joblib.load(ROOT / "models" / f"stage1_binary_{key}.pkl")
            s2 = joblib.load(ROOT / "models" / f"stage2_multiclass_{key}.pkl")
            un = joblib.load(ROOT / "models" / f"unified_singlestage_{key}.pkl")
            parts = {k: [] for k in ["ym", "p1", "d1", "d2", "du"]}
            for df in chunked.iter_batches(te, feats + ["label_multiclass"]):
                X = df[feats].to_numpy(np.float32)
                parts["ym"].append(df["label_multiclass"].to_numpy().astype(str))
                parts["p1"].append(s1.predict_proba(X)[:, 1]); parts["d1"].append(s1.predict(X).astype(int))
                parts["d2"].append(s2.predict(X).astype(str)); parts["du"].append(un.predict(X).astype(str))
            a = {k: np.concatenate(v) for k, v in parts.items()}
            args = lambda m: (yte[m], a["ym"][m], a["p1"][m], a["d1"][m], a["d2"][m], a["du"][m])
            allm = np.ones(len(yte), bool)
            rec = {"n_test": int(len(yte)), "overlap_fraction": float(overlap.mean()),
                   "overlap_fraction_benign": float(overlap[yte == 0].mean()),
                   "overlap_fraction_attack": float(overlap[yte == 1].mean()),
                   "overlap_label_agrees_with_train_majority": float((maj[overlap] == yte[overlap]).mean()) if overlap.any() else None,
                   "unique_train_vectors": int(len(s)), "n_train": int(len(htr)),
                   "all_rows": metrics(*args(allm)),
                   "overlapping_rows": metrics(*args(overlap)) if overlap.any() else None,
                   "non_overlapping_rows": metrics(*args(~overlap)) if (~overlap).sum() > 0 and len(set(yte[~overlap])) > 1 else None}
            out[key] = rec
            print(key, f"overlap={rec['overlap_fraction']:.3f}", flush=True)
    (ROOT / "results" / "overlap_analysis.json").write_text(json.dumps(out, indent=1))
    L = ["# Train/test overlap (exact Common-5/Common-7 feature vector in train), fixed split, saved sqrt-balanced models", "",
         "Cells: all test rows → rows NOT overlapping train. Flag: TOO SMALL = <1000 rows or <100 benign or <100 attack rows; "
         "macro-F1 unreliable = some attack class has <30 rows.", "",
         "| Dataset | Space | % overlap (benign / attack) | label agrees w/ train | rows left (benign / attack) | attack recall (Stage 1) all → non-overlap | Stage1 F1 | Stage 1 FPR | Cascaded Macro-F1 | Unified Macro-F1 | Flag |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in out.items():
        n = r["non_overlapping_rows"]; A = r["all_rows"]
        f = lambda m: f"{A[m]:.4f} → " + (f"{n[m]:.4f}" if n and n[m] is not None else "n/a")
        ag = r["overlap_label_agrees_with_train_majority"]
        L.append(f"| {k.rsplit('_',1)[0]} | {k.rsplit('_',1)[1]} | {100*r['overlap_fraction_benign']:.1f} / {100*r['overlap_fraction_attack']:.1f} | {'n/a' if ag is None else f'{100*ag:.1f}%'} | "
                 f"{(n['n_benign'] if n else 0):,} / {(n['n_attack'] if n else 0):,} | {f('attack_recall')} | {f('stage1_f1')} | {f('stage1_fpr')} | {f('cascaded_macro_f1')} | {f('unified_macro_f1')} | {(n['flag'] if n else 'TOO SMALL')} |")
    (ROOT / "results" / "overlap_analysis.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
