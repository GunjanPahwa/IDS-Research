"""Diagnose the autoencoder's validation-selected operating point on UNSW-NB15 native (read-only; changes nothing).

Reproduces the autoencoder's 80/20 stratified train/validation split (random_state=42), loads the saved model and
scaler, and reports: split/scaler reproduction check; validation vs test benign reconstruction-error distributions
(KS test, percentiles); where the chosen threshold sits in each; the validation F1 curve over the exact candidate
grid that was used (1st..99th percentile of ALL validation errors) vs the F1 of flagging everything; the benign
FPR at the chosen threshold on fit / validation / test; and how far validation-benign and test-benign differ in
the (scaled) input features. Writes results/ae_threshold_diagnosis.json.
"""
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import ks_2samp
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src" / "models"))
import torch  # noqa
from src.preprocessing.utils import clean_column_name  # noqa

P = ROOT / "data" / "processed"


def load(split):
    df = pd.read_parquet(P / f"unsw-nb15_native_{split}.parquet")
    df.columns = [clean_column_name(c) for c in df.columns]
    df = df.drop(columns=[c for c in df.columns if c.lower() == "id"], errors="ignore")
    feats = [c for c in df.columns if c not in ("label", "label_multiclass")]
    return df, feats


def main():
    import __main__, autoencoder_train
    __main__.NetworkAnomalyAutoencoder = autoencoder_train.NetworkAnomalyAutoencoder
    ae = pickle.load(open(ROOT / "models" / "autoencoder_unsw-nb15_native.pkl", "rb"))
    model, scaler, thr = ae["model"].eval(), ae["scaler"], ae["threshold_f1"]
    tr, feats = load("train"); te, _ = load("test")
    X = tr[feats].to_numpy(np.float32); y = tr["label"].to_numpy().astype(int)
    idx = np.arange(len(y))
    i_fit, i_val = train_test_split(idx, test_size=0.2, random_state=42, stratify=y)
    Xfit, yfit, Xval, yval = X[i_fit], y[i_fit], X[i_val], y[i_val]
    Xte, yte = te[feats].to_numpy(np.float32), te["label"].to_numpy().astype(int)
    out = {"n_fit": int(len(yfit)), "n_val": int(len(yval)), "n_test": int(len(yte)),
           "attack_rate": {"fit": float(yfit.mean()), "val": float(yval.mean()), "test": float(yte.mean())}}
    ref = StandardScaler().fit(Xfit[yfit == 0])
    out["scaler_reproduced"] = bool(np.allclose(ref.mean_, scaler.mean_, atol=1e-5) and np.allclose(ref.scale_, scaler.scale_, atol=1e-5))

    def err(A):
        return model.reconstruction_error(torch.tensor(scaler.transform(A), dtype=torch.float32)).numpy()
    e_fit, e_val, e_te = err(Xfit), err(Xval), err(Xte)
    P_ = [1, 5, 25, 50, 75, 90, 95, 99]
    pct = lambda a: {f"p{p}": float(np.percentile(a, p)) for p in P_}
    out["threshold"] = float(thr)
    out["benign_error_percentiles"] = {"fit": pct(e_fit[yfit == 0]), "val": pct(e_val[yval == 0]), "test": pct(e_te[yte == 0])}
    out["attack_error_percentiles"] = {"val": pct(e_val[yval == 1]), "test": pct(e_te[yte == 1])}
    out["ks_val_benign_vs_test_benign"] = float(ks_2samp(e_val[yval == 0], e_te[yte == 0]).statistic)
    out["ks_fit_benign_vs_val_benign"] = float(ks_2samp(e_fit[yfit == 0], e_val[yval == 0]).statistic)
    out["fpr_at_chosen_threshold"] = {"fit_benign": float((e_fit[yfit == 0] >= thr).mean()),
                                      "val_benign": float((e_val[yval == 0] >= thr).mean()), "test_benign": float((e_te[yte == 0] >= thr).mean())}
    out["recall_at_chosen_threshold"] = {"val": float((e_val[yval == 1] >= thr).mean()), "test": float((e_te[yte == 1] >= thr).mean())}
    out["threshold_percentile_of_all_val_errors"] = float((e_val < thr).mean() * 100)
    out["auc"] = {"val": float(roc_auc_score(yval, e_val)), "test": float(roc_auc_score(yte, e_te))}

    # exact candidate grid and selection rule used by autoencoder_train.py
    cand = np.percentile(e_val, np.arange(1, 100, 1))
    f1s = np.array([f1_score(yval, (e_val >= t).astype(int), zero_division=0) for t in cand])
    best = int(np.argmax(f1s))
    p_att = yval.mean()
    out["selection"] = {"grid": "percentiles 1..99 of ALL validation errors", "best_candidate_percentile": best + 1,
                        "best_val_f1": float(f1s[best]), "val_f1_by_candidate_percentile": {str(p): float(f1s[p - 1]) for p in (1, 2, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 99)},
                        "val_f1_flag_everything": float(2 * p_att / (1 + p_att)),
                        "val_f1_at_95th_benign_threshold": float(f1_score(yval, (e_val >= np.percentile(e_val[yval == 0], 95)).astype(int))),
                        "grid_minimum_candidate_value": float(cand[0]),
                        "f1_is_monotone_decreasing_in_threshold": bool(np.all(np.diff(f1s) <= 1e-9))}
    out["test_f1_flag_everything"] = float(2 * yte.mean() / (1 + yte.mean()))
    # input-feature shift between validation benign and test benign (scaled features)
    Sv, St = scaler.transform(Xval[yval == 0]), scaler.transform(Xte[yte == 0])
    ks = sorted(((f, float(ks_2samp(Sv[:, i], St[:, i]).statistic)) for i, f in enumerate(feats)), key=lambda t: -t[1])
    out["feature_ks_val_benign_vs_test_benign_top10"] = ks[:10]
    out["feature_ks_val_benign_vs_test_benign_mean"] = float(np.mean([k for _, k in ks]))
    # what share of the error is carried by a few features on test benign vs val benign (per-feature MSE)
    def per_feat(A):
        with torch.no_grad():
            Z = torch.tensor(scaler.transform(A), dtype=torch.float32); R = model(Z)
            return ((R - Z) ** 2).mean(0).numpy()
    pv, pt = per_feat(Xval[yval == 0]), per_feat(Xte[yte == 0])
    top = np.argsort(-(pt - pv))[:5]
    out["per_feature_mse_test_minus_val_benign_top5"] = [(feats[i], float(pv[i]), float(pt[i])) for i in top]
    (ROOT / "results" / "ae_threshold_diagnosis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
