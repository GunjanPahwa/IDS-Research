"""Section 2.6: compare XGBoost, TabNet and the autoencoder at the SAME false-positive rate (UNSW-NB15 native).

Detection rate (recall / TPR) of each model at identical FPR values, read off each model's ROC curve on the
test split, so no model gets a threshold advantage. The FPR set contains the autoencoder's own operating
point (threshold chosen on validation benign traffic) plus fixed reference FPRs. Run after
src/models/tabnet_train.py and src/models/autoencoder_train.py. Writes results/matched_fpr_unsw_native.json.
"""

import os

# XGBoost and PyTorch each ship an OpenMP runtime; loading both in one process segfaults on macOS without this.
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src" / "models"))

import torch  # noqa: E402
from src.preprocessing.utils import clean_column_name  # noqa: E402

PROCESSED, MODELS, RESULTS = ROOT / "data" / "processed", ROOT / "models", ROOT / "results"


def load_test():
    te = pd.read_parquet(PROCESSED / "unsw-nb15_native_test.parquet").drop(columns=["label_multiclass"])
    te.columns = [clean_column_name(c) for c in te.columns]
    te = te.drop(columns=[c for c in te.columns if c.lower() == "id"], errors="ignore")
    feats = [c for c in te.columns if c != "label"]
    return te[feats].to_numpy(dtype=np.float32), te["label"].to_numpy().astype(int)


def tpr_at(y, score, fpr_target):
    fpr, tpr, _ = roc_curve(y, score)
    return float(np.interp(fpr_target, fpr, tpr))


def main():
    X, y = load_test()
    scores = {}
    xgb_model = pickle.load(open(MODELS / "stage1_binary_unsw-nb15_native.pkl", "rb"))
    scores["XGBoost (Stage 1, native)"] = xgb_model.predict_proba(X)[:, 1]

    tab = pickle.load(open(MODELS / "tabnet_binary_unsw-nb15_native.pkl", "rb"))
    scores["TabNet"] = tab["clf"].predict_proba(tab["scaler"].transform(X))[:, 1]

    import __main__
    import autoencoder_train

    # the artifact was pickled while autoencoder_train.py ran as a script, so the class lives under __main__
    __main__.NetworkAnomalyAutoencoder = autoencoder_train.NetworkAnomalyAutoencoder
    ae = pickle.load(open(MODELS / "autoencoder_unsw-nb15_native.pkl", "rb"))
    ae["model"].eval()
    Xs = torch.tensor(ae["scaler"].transform(X), dtype=torch.float32)
    err = ae["model"].reconstruction_error(Xs).numpy()
    scores["Autoencoder"] = err

    ae_fpr = float((err[y == 0] >= ae.get("threshold", ae["threshold_f1"])).mean())  # validation-benign p95 rule
    fprs = sorted({round(ae_fpr, 4), 0.01, 0.05, 0.10})
    out = {"autoencoder_operating_point_fpr": ae_fpr, "fprs": fprs, "models": {}}
    for name, s in scores.items():
        out["models"][name] = {
            "roc_auc": float(roc_auc_score(y, s)),
            "recall_at_fpr": {str(f): tpr_at(y, s, f) for f in fprs},
        }
    (RESULTS / "matched_fpr_unsw_native.json").write_text(json.dumps(out, indent=2))
    print(f"AE operating-point FPR = {ae_fpr:.4f}")
    print(f"{'model':<28}{'AUC':>8}" + "".join(f"{'TPR@' + str(f):>12}" for f in fprs))
    for name, r in out["models"].items():
        print(f"{name:<28}{r['roc_auc']:>8.4f}" + "".join(f"{r['recall_at_fpr'][str(f)]:>12.4f}" for f in fprs))


if __name__ == "__main__":
    main()
