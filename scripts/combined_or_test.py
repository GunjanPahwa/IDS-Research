"""Combined XGBoost-OR-autoencoder detector on UNSW-NB15 native at matched false-positive rates (1%, 5%, 10%).

Protocol (all selection on the VALIDATION split only; test used once for reporting):
  * Validation split = the autoencoder's own split of the training set (80/20 stratified, random_state=42).
  * XGBoost Stage 1 is RETRAINED on the 80% fit part only (sqrt-balanced, same hyper-parameters), so its validation
    scores are out-of-sample. (The saved production model saw the validation rows.) The saved autoencoder (trained on
    benign fit rows only) is used unchanged.
  * Target FPR f: the budget is k = floor(f * n_benign_val) benign validation flows.
  * XGBoost alone / autoencoder alone: threshold = the score such that at most k validation benign flows are flagged.
  * OR rule: flag if xgb_score > t_x OR ae_error > t_a. For each t_a such that the autoencoder alone flags
    j = 0, k/40, 2k/40, ..., k validation benign flows, t_x is set so that the UNION flags at most k validation
    benign flows (combined FPR matched to f). The (t_a, t_x) pair with the highest validation recall is chosen.
  * Test: recall, actual FPR, precision and per-category recall with those fixed thresholds.
Writes results/combined_or_unsw_native.json and .md.
"""
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import json, pickle, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "src" / "models"))
import torch  # noqa
from src.models import chunked  # noqa
from src.preprocessing.utils import clean_column_name  # noqa

P = ROOT / "data" / "processed"
FPRS = [0.01, 0.05, 0.10]


def load(split):
    df = pd.read_parquet(P / f"unsw-nb15_native_{split}.parquet")
    df.columns = [clean_column_name(c) for c in df.columns]
    df = df.drop(columns=[c for c in df.columns if c.lower() == "id"], errors="ignore")
    return df, [c for c in df.columns if c not in ("label", "label_multiclass")]


def budget_threshold(score_benign, k):
    """Largest-score-first: threshold t such that count(score > t) <= k."""
    s = np.sort(score_benign)[::-1]
    return float(s[k]) if k < len(s) else -np.inf


def main():
    import __main__, autoencoder_train
    __main__.NetworkAnomalyAutoencoder = autoencoder_train.NetworkAnomalyAutoencoder
    ae = pickle.load(open(ROOT / "models" / "autoencoder_unsw-nb15_native.pkl", "rb"))
    ae_model, scaler = ae["model"].eval(), ae["scaler"]
    tr, feats = load("train"); te, _ = load("test")
    X, y = tr[feats].to_numpy(np.float32), tr["label"].to_numpy().astype(int)
    i_fit, i_val = train_test_split(np.arange(len(y)), test_size=0.2, random_state=42, stratify=y)
    Xv, yv = X[i_val], y[i_val]
    Xt, yt, mt = te[feats].to_numpy(np.float32), te["label"].to_numpy().astype(int), te["label_multiclass"].to_numpy().astype(str)

    with tempfile.TemporaryDirectory() as d:
        fit = tr.iloc[i_fit][feats + ["label", "label_multiclass"]].copy()
        fit["label"] = fit["label"].astype("int8")
        pq.write_table(pa.Table.from_pandas(fit, preserve_index=False), Path(d) / "fit.parquet")
        xgb_model = chunked.fit_stage1(Path(d) / "fit.parquet", "sqrt_balanced")
    err = lambda A: ae_model.reconstruction_error(torch.tensor(scaler.transform(A), dtype=torch.float32)).numpy()
    xv, xt = xgb_model.predict_proba(Xv)[:, 1], xgb_model.predict_proba(Xt)[:, 1]
    ev, et = err(Xv), err(Xt)
    nb = int((yv == 0).sum())

    def report(flag_t):
        f = flag_t.astype(bool)
        tp = int((f & (yt == 1)).sum()); fp = int((f & (yt == 0)).sum())
        cats = {c: float(f[mt == c].mean()) for c in sorted(set(mt) - {"BENIGN"})}
        return {"recall": tp / int((yt == 1).sum()), "fpr": fp / int((yt == 0).sum()), "precision": tp / max(tp + fp, 1), "recall_by_category": cats}

    out = {"n_val": int(len(yv)), "n_val_benign": nb, "n_test": int(len(yt)), "n_test_benign": int((yt == 0).sum()),
           "test_category_support": {c: int((mt == c).sum()) for c in sorted(set(mt) - {"BENIGN"})},
           "xgb_val_auc_note": "XGBoost retrained on the 80% fit split only", "targets": {}}
    for f in FPRS:
        k = int(np.floor(f * nb))
        res = {"budget_val_benign_flows": k}
        tx = budget_threshold(xv[yv == 0], k)
        res["xgboost_alone"] = {"t_x": tx, "val_fpr": float((xv[yv == 0] > tx).mean()), "val_recall": float((xv[yv == 1] > tx).mean()), **report(xt > tx)}
        ta = budget_threshold(ev[yv == 0], k)
        res["autoencoder_alone"] = {"t_a": ta, "val_fpr": float((ev[yv == 0] > ta).mean()), "val_recall": float((ev[yv == 1] > ta).mean()), **report(et > ta)}
        best = None
        for j in sorted({int(round(k * q / 40)) for q in range(41)}):
            ta = budget_threshold(ev[yv == 0], j)
            A = ev[yv == 0] > ta
            rest = xv[yv == 0][~A]
            tx = budget_threshold(rest, max(k - int(A.sum()), 0))
            fl_b = A | (xv[yv == 0] > tx)
            if int(fl_b.sum()) > k:  # tie safeguard
                continue
            rec = float(((ev[yv == 1] > ta) | (xv[yv == 1] > tx)).mean())
            if best is None or rec > best["val_recall"]:
                best = {"ae_share_of_budget": j, "t_a": ta, "t_x": tx, "val_fpr": float(fl_b.mean()), "val_recall": rec}
        best.update(report((et > best["t_a"]) | (xt > best["t_x"])))
        best["test_flags_from_ae_only_fraction_of_flagged"] = float(((et > best["t_a"]) & ~(xt > best["t_x"])).sum() / max(((et > best["t_a"]) | (xt > best["t_x"])).sum(), 1))
        res["xgboost_or_autoencoder"] = best
        out["targets"][str(f)] = res
        print(f, {m: (round(res[m]["recall"], 4), round(res[m]["fpr"], 4)) for m in ("xgboost_alone", "autoencoder_alone", "xgboost_or_autoencoder")}, flush=True)
    (ROOT / "results" / "combined_or_unsw_native.json").write_text(json.dumps(out, indent=1))
    cats = list(out["test_category_support"])
    L = ["# XGBoost OR autoencoder at matched combined FPR (UNSW-NB15 native, thresholds chosen on validation only)", "",
         "Validation = 20% stratified split of train (same as the autoencoder). XGBoost retrained on the other 80%. "
         "Target FPR applies to validation benign flows; test FPR is what actually happened.", "",
         "| Target FPR | Model | val FPR | val recall | **test FPR** | **test recall** | test precision | " + " | ".join(f"recall {c} (n={out['test_category_support'][c]:,})" for c in cats) + " |",
         "|---|---|---|---|---|---|---|" + "---|" * len(cats)]
    for f, r in out["targets"].items():
        for m, name in (("xgboost_alone", "XGBoost alone"), ("autoencoder_alone", "Autoencoder alone"), ("xgboost_or_autoencoder", "XGBoost OR autoencoder")):
            x = r[m]
            L.append(f"| {float(f):.0%} | {name} | {x['val_fpr']:.4f} | {x['val_recall']:.4f} | {x['fpr']:.4f} | {x['recall']:.4f} | {x['precision']:.4f} | " + " | ".join(f"{x['recall_by_category'][c]:.3f}" for c in cats) + " |")
    (ROOT / "results" / "combined_or_unsw_native.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
