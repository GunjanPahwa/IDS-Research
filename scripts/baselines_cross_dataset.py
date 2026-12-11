"""Section 2.5: cross-dataset baselines for the binary (Stage 1) task.

Same protocol as the XGBoost cross-dataset matrix (rows = source whose train split is used, columns =
target whose TEST split is scored, binary attack-vs-benign F1), for four reference predictors:
  all-attack          predict attack for every flow (depends only on target attack prevalence)
  all-benign          predict benign for every flow (F1 = 0 by definition)
  stratified random   Bernoulli(source train attack rate) predictions, equivalent to DummyClassifier("stratified"),
                      mean over 20 seeds
  logistic regression log1p on duration/bytes/packets, standardised on the source train split, sqrt-balanced
                      sample weights, fit on <=500k random source train rows, lbfgs, max_iter=200
Also copies the XGBoost matrix from results/model_benchmarks.json. Output: results/baselines_cross_dataset.{json,md}
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.models import chunked  # noqa
from src.models.weights import class_weights_from_counts  # noqa

P = ROOT / "data" / "processed"
SETS = {"common5": ["cic-ids2017", "cse-cic-ids2018", "kdd99", "nsl-kdd", "unsw-nb15", "uwf_zeekdata"],
        "common7": ["cic-ids2017", "cse-cic-ids2018", "unsw-nb15", "uwf_zeekdata"]}
NUM = {"duration", "src_bytes", "dst_bytes", "src_packets", "dst_packets"}
rng = np.random.default_rng(0)


def load(ds, fs, split, cap=None):
    X, y = chunked.load_xy(P / f"{ds}_{fs}_{split}.parquet")
    X = np.asarray(X, dtype=np.float32); y = np.asarray(y).astype(int)
    if cap and len(y) > cap:
        i = rng.choice(len(y), cap, replace=False); X, y = X[i], y[i]
    return X, y


def f1(y, p):
    return float(f1_score(y, p, zero_division=0))


def main():
    out = {}
    xgb = json.loads((ROOT / "results" / "model_benchmarks.json").read_text())["cross_dataset_generalization"]
    for fs, names in SETS.items():
        feats = chunked.feature_names(P / f"{names[0]}_{fs}_test.parquet")
        numidx = [i for i, f in enumerate(feats) if f in NUM]
        tests = {d: load(d, fs, "test") for d in names}
        prev = {d: float(tests[d][1].mean()) for d in names}
        res = {k: np.zeros((len(names), len(names))) for k in ["xgboost", "all_attack", "all_benign", "stratified_random", "logistic_regression"]}
        res["xgboost"] = np.array(xgb[f"{fs}_matrix"]["f1_matrix"])
        assert xgb[f"{fs}_matrix"]["datasets"] == names
        for i, s in enumerate(names):
            Xtr, ytr = load(s, fs, "train", cap=500_000)
            Z = Xtr.copy(); Z[:, numidx] = np.log1p(np.clip(Z[:, numidx], 0, None))
            sc = StandardScaler().fit(Z)
            w = class_weights_from_counts(np.bincount(ytr, minlength=2), "sqrt_balanced")[ytr]
            lr = LogisticRegression(max_iter=200).fit(sc.transform(Z), ytr, sample_weight=w)
            q = float(ytr.mean())
            for j, t in enumerate(names):
                Xte, yte = tests[t]
                res["all_attack"][i, j] = f1(yte, np.ones_like(yte))
                res["all_benign"][i, j] = f1(yte, np.zeros_like(yte))
                res["stratified_random"][i, j] = np.mean([f1(yte, (np.random.default_rng(k).random(len(yte)) < q).astype(int)) for k in range(20)])
                Zt = Xte.copy(); Zt[:, numidx] = np.log1p(np.clip(Zt[:, numidx], 0, None))
                res["logistic_regression"][i, j] = f1(yte, lr.predict(sc.transform(Zt)))
            print(fs, s, "done", flush=True)
        out[fs] = {"datasets": names, "target_attack_rate": prev, **{k: v.tolist() for k, v in res.items()}}
    (ROOT / "results" / "baselines_cross_dataset.json").write_text(json.dumps(out, indent=1))
    L = ["# Cross-dataset baselines (binary F1; rows = source/train, cols = target/test split)", ""]
    for fs, r in out.items():
        names = r["datasets"]
        L += [f"## {fs}", "", "Target attack rate: " + ", ".join(f"{d} {r['target_attack_rate'][d]:.3f}" for d in names), ""]
        for k, title in [("xgboost", "XGBoost Stage 1 (saved models)"), ("logistic_regression", "Logistic regression"),
                         ("stratified_random", "Stratified random (mean of 20 seeds)"), ("all_attack", "All-attack (identical in every row)"),
                         ("all_benign", "All-benign")]:
            L += [f"### {title}", "", "| source \\ target | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
            for i, s in enumerate(names):
                L.append(f"| {s} | " + " | ".join(f"{r[k][i][j]:.3f}" for j in range(len(names))) + " |")
            L.append("")
        # off-diagonal summary: XGB minus best baseline
        L += ["### Off-diagonal: XGBoost F1 minus best of (all-attack, stratified random, logistic regression)", "",
              "| source \\ target | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
        for i, s in enumerate(names):
            row = []
            for j in range(len(names)):
                if i == j: row.append("–"); continue
                best = max(r["all_attack"][i][j], r["stratified_random"][i][j], r["logistic_regression"][i][j])
                row.append(f"{r['xgboost'][i][j]-best:+.3f}")
            L.append(f"| {s} | " + " | ".join(row) + " |")
        L.append("")
    (ROOT / "results" / "baselines_cross_dataset.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
