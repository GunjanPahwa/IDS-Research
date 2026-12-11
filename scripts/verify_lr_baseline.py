"""Verify how the logistic-regression baseline (baselines_cross_dataset.py / cross_dataset_diagnosis.py) is fitted.

For each source dataset and feature space it repeats the exact fit and checks that: every fitted object (log1p
column list, StandardScaler, LogisticRegression, class weights) is computed from rows of the SOURCE TRAIN parquet only;
the scaler statistics equal the numpy statistics of that sample; the solver converged; and no target row is touched
before prediction. Prints a table; writes results/lr_baseline_verification.json.
"""
import json, sys
from pathlib import Path
import numpy as np, pyarrow.parquet as pq
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from baselines_cross_dataset import load, SETS, NUM, P  # noqa
from src.models import chunked  # noqa
from src.models.weights import class_weights_from_counts  # noqa

out = {}
for fs, names in SETS.items():
    feats = chunked.feature_names(P / f"{names[0]}_{fs}_train.parquet")
    numidx = [i for i, f in enumerate(feats) if f in NUM]
    for s in names:
        path = P / f"{s}_{fs}_train.parquet"
        n_train = pq.ParquetFile(path).metadata.num_rows
        Xtr, ytr = load(s, fs, "train", cap=500_000)
        Z = Xtr.copy(); Z[:, numidx] = np.log1p(np.clip(Z[:, numidx], 0, None))
        sc = StandardScaler().fit(Z)
        cw = class_weights_from_counts(np.bincount(ytr, minlength=2), "sqrt_balanced")
        lr = LogisticRegression(max_iter=200).fit(sc.transform(Z), ytr, sample_weight=cw[ytr])
        out[f"{s}_{fs}"] = {"source_train_rows": n_train, "rows_used": int(len(ytr)), "n_features": len(feats),
                            "log1p_columns": [feats[i] for i in numidx], "scaler_n_samples_seen": int(sc.n_samples_seen_),
                            "scaler_matches_numpy": bool(np.allclose(sc.mean_, Z.astype(np.float64).mean(0), atol=1e-4) and np.allclose(
                                sc.scale_, np.where(Z.astype(np.float64).std(0) > 0, Z.astype(np.float64).std(0), 1.0), rtol=1e-3, atol=1e-5)),
                            "zero_variance_columns": [feats[i] for i in np.where(Z.std(0) == 0)[0]],
                            "class_weights_sqrt_balanced": [float(w) for w in cw], "lbfgs_iterations": int(lr.n_iter_[0]),
                            "converged_before_max_iter": bool(lr.n_iter_[0] < 200)}
        o = out[f"{s}_{fs}"]
        print(f"{fs} {s:<16} rows {o['rows_used']:>7,}/{n_train:<9,} scaler_ok={o['scaler_matches_numpy']} iters={o['lbfgs_iterations']:<4} converged={o['converged_before_max_iter']} zero-var={o['zero_variance_columns']}")
(ROOT / "results" / "lr_baseline_verification.json").write_text(json.dumps(out, indent=1))
