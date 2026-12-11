"""Section (b): near-duplicate train/test analysis on the fixed split with the saved sqrt-balanced models.

RULE. Categorical columns (protocol_*, service_* one-hots) must match exactly. Each numeric column
(duration, src_bytes, dst_bytes, and src/dst_packets for Common-7) is mapped to a log-scale bin
        bin(x) = floor(B * log2(1 + max(x, 0) * s))      s = 1000 for duration (seconds -> ms), else 1
and a test row is a NEAR-DUPLICATE if its binned vector equals the binned vector of at least one training row.
Two granularities are reported: B = 4 (bins ~19% wide in relative terms; coarse) and B = 16 (~4.4% wide; fine).
"Exact" (identical float32 vector) is the 2.1 definition. Exact ⊂ near-16 ⊂ near-4. Zero values stay in bin 0.
Metrics (Stage 1 F1/FPR, cascaded / unified Macro-F1) are reported on all test rows and on the rows that are NOT
duplicates under each definition. Output: results/near_duplicate_analysis.{json,md}
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, joblib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from overlap_analysis import row_hash, metrics, DATASETS, NO_C7, P  # noqa
from src.models import chunked  # noqa

NUM = {"duration", "src_bytes", "dst_bytes", "src_packets", "dst_packets"}


def binned(X, feats, B):
    Z = np.asarray(X, dtype=np.float64).copy()
    for i, f in enumerate(feats):
        if f in NUM:
            s = 1000.0 if f == "duration" else 1.0
            Z[:, i] = np.floor(B * np.log2(1.0 + np.clip(Z[:, i], 0, None) * s))
    return Z.astype(np.float32)


def key_hashes(path, feats, B):
    out = []
    for df in chunked.iter_batches(path, feats):
        X = df[feats].to_numpy(np.float32)
        out.append(row_hash(X if B is None else binned(X, feats, B)))
    return np.concatenate(out)


def main():
    out = {}
    for ds in DATASETS:
        for fs in ["common5"] + ([] if ds in NO_C7 else ["common7"]):
            key = f"{ds}_{fs}"
            tr, te = P / f"{key}_train.parquet", P / f"{key}_test.parquet"
            feats = chunked.feature_names(te)
            flags = {}
            for name, B in (("exact", None), ("near16", 16), ("near4", 4)):
                htr = key_hashes(tr, feats, B)
                hte = key_hashes(te, feats, B)
                flags[name] = np.isin(hte, np.unique(htr))
            s1 = joblib.load(ROOT / "models" / f"stage1_binary_{key}.pkl")
            s2 = joblib.load(ROOT / "models" / f"stage2_multiclass_{key}.pkl")
            un = joblib.load(ROOT / "models" / f"unified_singlestage_{key}.pkl")
            parts = {k: [] for k in ["yb", "ym", "p1", "d1", "d2", "du"]}
            for df in chunked.iter_batches(te, feats + ["label", "label_multiclass"]):
                X = df[feats].to_numpy(np.float32)
                parts["yb"].append(df["label"].to_numpy()); parts["ym"].append(df["label_multiclass"].to_numpy().astype(str))
                parts["p1"].append(s1.predict_proba(X)[:, 1]); parts["d1"].append(s1.predict(X).astype(int))
                parts["d2"].append(s2.predict(X).astype(str)); parts["du"].append(un.predict(X).astype(str))
            a = {k: np.concatenate(v) for k, v in parts.items()}
            sub = lambda m: metrics(a["yb"][m], a["ym"][m], a["p1"][m], a["d1"][m], a["d2"][m], a["du"][m])
            rec = {"n_test": int(len(a["yb"])), "all_rows": sub(np.ones(len(a["yb"]), bool))}
            for name, f in flags.items():
                keep = ~f
                rec[name] = {"fraction_duplicate": float(f.mean()),
                             "fraction_duplicate_benign": float(f[a["yb"] == 0].mean()), "fraction_duplicate_attack": float(f[a["yb"] == 1].mean()),
                             "non_duplicate_rows": sub(keep) if keep.sum() > 0 and len(set(a["yb"][keep])) > 1 else None,
                             "attack_classes_left_in_non_duplicate": sorted(set(a["ym"][keep]) - {"BENIGN"})}
            out[key] = rec
            print(key, {k: round(rec[k]["fraction_duplicate"], 3) for k in flags}, flush=True)
    (ROOT / "results" / "near_duplicate_analysis.json").write_text(json.dumps(out, indent=1))
    L = ["# Near-duplicate train/test analysis (fixed split, saved sqrt-balanced models)", "",
         "Rule: protocol/service exact; duration (ms), bytes (and packets for Common-7) binned as floor(B*log2(1+x)); "
         "a test row is a near-duplicate if its binned vector occurs in train. exact ⊂ near16 (B=16) ⊂ near4 (B=4). "
         "Cells: all test rows → rows that are NOT duplicates under the rule.", "",
         "Flag: TOO SMALL = <1000 rows or <100 benign or <100 attack rows; macro-F1 unreliable = some attack class has <30 rows.", "",
         "| Dataset | Space | Rule | % test rows dup (benign / attack) | rows left (benign / attack) | attack recall (Stage 1) | Stage 1 F1 | Stage 1 FPR | Cascaded Macro-F1 | Unified Macro-F1 | attack classes left | Flag |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in out.items():
        A = r["all_rows"]
        for name in ("exact", "near16", "near4"):
            x = r[name]; n = x["non_duplicate_rows"]
            f = lambda m: f"{A[m]:.4f} → " + (f"{n[m]:.4f}" if n and n[m] is not None else "n/a")
            L.append(f"| {k.rsplit('_',1)[0]} | {k.rsplit('_',1)[1]} | {name} | {100*x['fraction_duplicate']:.1f} ({100*x['fraction_duplicate_benign']:.1f} / {100*x['fraction_duplicate_attack']:.1f}) | "
                     f"{(n['n_benign'] if n else 0):,} / {(n['n_attack'] if n else 0):,} | {f('attack_recall')} | {f('stage1_f1')} | {f('stage1_fpr')} | {f('cascaded_macro_f1')} | {f('unified_macro_f1')} | {len(x['attack_classes_left_in_non_duplicate'])} | {(n['flag'] if n else 'TOO SMALL')} |")
    (ROOT / "results" / "near_duplicate_analysis.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
