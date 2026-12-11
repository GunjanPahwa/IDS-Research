"""Re-evaluate the SAVED UNSW-NB15 autoencoder at the 95th percentile of validation benign errors.

Retraining the autoencoder is not bit-reproducible (a retrain moved test AUC 0.8599 -> 0.8611), so instead of
rerunning src/models/autoencoder_train.py this script applies the new threshold rule to the already-saved model, so
the numbers stay comparable with the best-F1 result in results/autoencoder_unsw_native_results_best_f1_superseded.json.
The rule: threshold = 95th percentile of benign reconstruction errors on the validation split (the same 20%
stratified split of train, random_state=42), fixed without looking at test. The switch away from the best-F1
threshold was made AFTER seeing that its test FPR was 56%: it is a post-hoc change.
Updates results/autoencoder_unsw_native_results.json and adds the key "threshold" to the saved pickle.
"""
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import json, pickle, sys
from pathlib import Path
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src" / "models")); sys.path.insert(0, str(ROOT / "scripts"))
import torch  # noqa
from ae_threshold_diagnosis import load  # noqa

RES = ROOT / "results" / "autoencoder_unsw_native_results.json"
OLD = ROOT / "results" / "autoencoder_unsw_native_results_best_f1_superseded.json"


def main():
    import __main__, autoencoder_train
    __main__.NetworkAnomalyAutoencoder = autoencoder_train.NetworkAnomalyAutoencoder
    pkl = ROOT / "models" / "autoencoder_unsw-nb15_native.pkl"
    ae = pickle.load(open(pkl, "rb")); model, scaler = ae["model"].eval(), ae["scaler"]
    tr, feats = load("train"); te, _ = load("test")
    X, y = tr[feats].to_numpy(np.float32), tr["label"].to_numpy().astype(int)
    _, i_val = train_test_split(np.arange(len(y)), test_size=0.2, random_state=42, stratify=y)
    err = lambda A: model.reconstruction_error(torch.tensor(scaler.transform(A), dtype=torch.float32)).numpy()
    ev = err(X[i_val]); yv = y[i_val]
    Xt, yt = te[feats].to_numpy(np.float32), te["label"].to_numpy().astype(int)
    et = err(Xt)
    thr = float(np.percentile(ev[yv == 0], 95))
    assert abs(thr - ae["threshold_95pct_benign"]) < 1e-6, "validation reproduction mismatch"
    pred = (et >= thr).astype(int); cm = confusion_matrix(yt, pred)
    old = json.loads(OLD.read_text())
    new = {k: old[k] for k in ("model", "dataset", "architecture", "bottleneck_dim", "n_epochs", "training_time_sec", "roc_auc",
                               "threshold_95pct_benign", "threshold_99pct_benign", "reconstruction_error_distributions",
                               "frac_attacks_above_95pct_benign", "frac_attacks_above_99pct_benign", "xgboost_baseline")}
    new.update({
        "accuracy": accuracy_score(yt, pred), "precision": precision_score(yt, pred), "recall": recall_score(yt, pred),
        "f1": f1_score(yt, pred), "fpr": float(cm[0, 1] / cm[0].sum()), "confusion_matrix": cm.tolist(),
        "threshold": thr, "threshold_rule": "95th percentile of benign reconstruction errors on the validation split of train (20%, stratified)",
        "threshold_history_note": ("The first version used the best-F1 threshold on validation; its test FPR was 56.5%. The switch to the "
                                   "95th-percentile rule was made AFTER seeing that test FPR: it is a post-hoc change, not a pre-registered choice. "
                                   "The old result is kept in superseded_best_f1 and in autoencoder_unsw_native_results_best_f1_superseded.json."),
        "superseded_best_f1": {k: old[k] for k in ("accuracy", "precision", "recall", "f1", "confusion_matrix")} | {
            "threshold": old["threshold_best_f1"], "fpr": old["confusion_matrix"][0][1] / sum(old["confusion_matrix"][0])},
        "model_artifact_note": "saved model from the original run (not retrained); a fresh retrain is not bit-reproducible",
    })
    assert abs(roc_auc_score(yt, et) - old["roc_auc"]) < 1e-9
    RES.write_text(json.dumps(new, indent=2))
    ae["threshold"] = thr
    pickle.dump(ae, open(pkl, "wb"))
    print(json.dumps({k: new[k] for k in ("threshold", "accuracy", "precision", "recall", "f1", "fpr", "roc_auc", "confusion_matrix")}, indent=1))


if __name__ == "__main__":
    main()
