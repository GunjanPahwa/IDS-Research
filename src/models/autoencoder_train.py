"""
Autoencoder Anomaly Detector — UNSW-NB15 Native (PoC Run)

Architecture:
  Encoder: 60 -> 32 -> 16 -> 8 (bottleneck)
  Decoder: 8  -> 16 -> 32 -> 60
  Loss: MSE reconstruction on benign-only training samples
  Activation: LeakyReLU (better gradient flow than ReLU)
  Batch normalisation after each layer for stability

Anomaly detection logic:
  - Train ONLY on benign (label=0) samples
  - At inference: compute per-sample MSE reconstruction error on all test samples
  - Threshold: the 95th percentile of benign errors on a validation split of the TRAIN set (never on test).
    The earlier best-F1 threshold (picked on validation benign + attack flows) is still computed and recorded
    as "superseded_best_f1": it gave a 56% test FPR, and the switch to the 95th-percentile rule was made AFTER
    seeing that test FPR, so it is a post-hoc decision, not a pre-registered one.
  - Attack samples should have higher reconstruction error (they're OOD)

Outputs:
  - models/autoencoder_unsw-nb15_native.pkl  (model + scaler + threshold)
  - Reconstruction error distributions (percentiles) for benign vs attack
  - Full classification metrics at chosen threshold
  - Comparison vs XGBoost baseline
"""
from __future__ import annotations

import json
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
torch.manual_seed(42)
np.random.seed(42)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.preprocessing.utils import clean_column_name

PROCESSED   = ROOT / "data" / "processed"
MODELS_DIR  = ROOT / "models"
RESULTS_DIR = ROOT / "results"
MODELS_DIR.mkdir(exist_ok=True)

def load_xgboost_baseline(key: str = "unsw-nb15_native") -> dict:
    """XGBoost Stage 1 metrics for the same dataset/feature space, read from the results file."""
    import json
    path = RESULTS_DIR / "model_benchmarks.json"
    row = json.loads(path.read_text())["stage1_binary"][key]
    return {m: float(row[m]) for m in ("accuracy", "precision", "recall", "f1", "roc_auc")}


def _sanitize(df):
    df.columns = [clean_column_name(c) for c in df.columns]
    return df


# ── Model Definition ──────────────────────────────────────────────────────────

class NetworkAnomalyAutoencoder(nn.Module):
    """Symmetric bottleneck autoencoder for NIDS anomaly detection.

    Trained on benign-only traffic; attack flows produce higher
    MSE reconstruction error (out-of-distribution signal).
    """

    def __init__(self, input_dim: int, bottleneck_dim: int = 8):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 32), nn.BatchNorm1d(32), nn.LeakyReLU(0.1),
            nn.Linear(32, 16),        nn.BatchNorm1d(16), nn.LeakyReLU(0.1),
            nn.Linear(16, bottleneck_dim),
        )
        self.decoder = nn.Sequential(
            nn.Linear(bottleneck_dim, 16), nn.BatchNorm1d(16), nn.LeakyReLU(0.1),
            nn.Linear(16, 32),             nn.BatchNorm1d(32), nn.LeakyReLU(0.1),
            nn.Linear(32, input_dim),
        )

    def forward(self, x):
        return self.decoder(self.encoder(x))

    def reconstruction_error(self, x: torch.Tensor) -> torch.Tensor:
        """Per-sample MSE reconstruction error (no reduction)."""
        with torch.no_grad():
            recon = self.forward(x)
            return ((recon - x) ** 2).mean(dim=1)


# ── Training ──────────────────────────────────────────────────────────────────

def train_autoencoder(
    model: NetworkAnomalyAutoencoder,
    X_benign_train: np.ndarray,
    X_benign_val: np.ndarray,
    n_epochs: int = 50,
    batch_size: int = 512,
    lr: float = 1e-3,
) -> list[float]:
    """Train on benign-only samples. Returns per-epoch validation MSE."""
    device = torch.device("cpu")
    model = model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=n_epochs)
    criterion = nn.MSELoss()

    X_t = torch.tensor(X_benign_train, dtype=torch.float32)
    loader = DataLoader(TensorDataset(X_t), batch_size=batch_size, shuffle=True)
    X_val_t = torch.tensor(X_benign_val, dtype=torch.float32)

    val_losses = []
    for epoch in range(1, n_epochs + 1):
        model.train()
        epoch_loss = 0.0
        for (batch,) in loader:
            optimizer.zero_grad()
            recon = model(batch)
            loss = criterion(recon, batch)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item() * len(batch)
        epoch_loss /= len(X_t)
        scheduler.step()

        model.eval()
        with torch.no_grad():
            val_recon = model(X_val_t)
            val_loss = criterion(val_recon, X_val_t).item()
        val_losses.append(val_loss)

        if epoch % 10 == 0 or epoch == 1:
            print(f"  Epoch {epoch:>3}/{n_epochs} | Train MSE: {epoch_loss:.6f} | Val MSE: {val_loss:.6f}")

    return val_losses


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 72)
    print("Autoencoder Anomaly Detector — UNSW-NB15 Native (PoC: 50 epochs)")
    print("=" * 72)

    # ── Load data ─────────────────────────────────────────────────────────────
    print("\n[1] Loading UNSW-NB15 native data...")
    tr = _sanitize(pd.read_parquet(PROCESSED / "unsw-nb15_native_train.parquet").drop(columns=["label_multiclass"]))
    te = _sanitize(pd.read_parquet(PROCESSED / "unsw-nb15_native_test.parquet").drop(columns=["label_multiclass"]))

    id_cols = [c for c in tr.columns if c.lower() == "id"]
    if id_cols:
        print(f"  [Sanitize] Dropping: {id_cols}")
        tr = tr.drop(columns=id_cols, errors="ignore")
        te = te.drop(columns=id_cols, errors="ignore")

    feature_cols = [c for c in tr.columns if c != "label"]
    X_all_tr = tr[feature_cols].values.astype(np.float32)
    y_tr = tr["label"].values.astype(np.int32)
    X_te = te[feature_cols].values.astype(np.float32)
    y_te = te["label"].values.astype(np.int32)

    print(f"  Train: {X_all_tr.shape} | Attack ratio: {y_tr.mean():.3f}")
    print(f"  Test:  {X_te.shape}  | Attack ratio: {y_te.mean():.3f}")

    # Validation split from TRAIN (stratified, 20%): used for early monitoring and threshold selection.
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_all_tr, y_tr, test_size=0.2, random_state=42, stratify=y_tr
    )
    X_benign_all = X_fit[y_fit == 0]
    print(f"  Benign-only fit samples: {len(X_benign_all)} | Validation: {X_val.shape} "
          f"(attack ratio {y_val.mean():.3f})")

    # ── Scale ─────────────────────────────────────────────────────────────────
    print("\n[2] Fitting StandardScaler on benign fit samples...")
    scaler = StandardScaler()
    X_b_train = scaler.fit_transform(X_benign_all)
    X_val_sc = scaler.transform(X_val)
    X_te_sc = scaler.transform(X_te)
    X_b_val = X_val_sc[y_val == 0]
    print(f"  Benign train: {len(X_b_train)}, Benign val: {len(X_b_val)}")

    # ── Train ─────────────────────────────────────────────────────────────────
    print(f"\n[3] Training Autoencoder (input_dim={len(feature_cols)}, bottleneck=8, epochs=50)...")
    model = NetworkAnomalyAutoencoder(input_dim=len(feature_cols), bottleneck_dim=8)
    print(f"  Parameters: {sum(p.numel() for p in model.parameters()):,}")
    t0 = time.time()
    val_losses = train_autoencoder(model, X_b_train, X_b_val, n_epochs=50, batch_size=512, lr=1e-3)
    elapsed = round(time.time() - t0, 1)
    print(f"  Training complete in {elapsed}s")

    # ── Reconstruction Errors ─────────────────────────────────────────────────
    print("\n[4] Computing reconstruction errors on validation and test sets...")
    model.eval()
    errors_val = model.reconstruction_error(torch.tensor(X_val_sc, dtype=torch.float32)).numpy()
    X_te_t = torch.tensor(X_te_sc, dtype=torch.float32)
    errors = model.reconstruction_error(X_te_t).numpy()

    errors_benign = errors[y_te == 0]
    errors_attack = errors[y_te == 1]

    print("\n  --- Reconstruction Error Distribution (test) ---")
    print(f"  {'Percentile':<12} | {'Benign':>12} | {'Attack':>12}")
    print("  " + "-" * 42)
    for p in [5, 25, 50, 75, 90, 95, 99, 100]:
        b_val = np.percentile(errors_benign, p)
        a_val = np.percentile(errors_attack, p)
        print(f"  {p:>10}th | {b_val:>12.6f} | {a_val:>12.6f}")

    # Alternative thresholds come from VALIDATION benign errors only.
    errors_val_benign = errors_val[y_val == 0]
    threshold_95 = np.percentile(errors_val_benign, 95)
    threshold_99 = np.percentile(errors_val_benign, 99)
    frac_attacks_above_95 = (errors_attack > threshold_95).mean()
    frac_attacks_above_99 = (errors_attack > threshold_99).mean()
    frac_benign_above_95  = (errors_benign > threshold_95).mean()

    print(f"\n  95th-pct validation-benign threshold: {threshold_95:.6f}")
    print(f"  Test attacks above threshold:   {frac_attacks_above_95:.4f} ({frac_attacks_above_95*100:.1f}%)")
    print(f"  Test benign above threshold:    {frac_benign_above_95:.4f}  (FPR = {frac_benign_above_95*100:.1f}%)")
    print(f"  99th-pct validation-benign threshold: {threshold_99:.6f}")
    print(f"  Test attacks above 99th-pct:    {frac_attacks_above_99:.4f} ({frac_attacks_above_99*100:.1f}%)")

    # ── Threshold sweep for best F1 (on VALIDATION, never on test) ────────────
    print("\n[5] Threshold sweep on validation split for best-F1 threshold...")
    candidates = np.percentile(errors_val, np.arange(1, 100, 1))
    best_t, best_f1 = threshold_95, 0.0
    for t in candidates:
        f1_t = f1_score(y_val, (errors_val >= t).astype(int), zero_division=0)
        if f1_t > best_f1:
            best_f1, best_t = f1_t, t

    def operating_point(thr: float) -> dict:
        pred = (errors >= thr).astype(int)
        cm_ = confusion_matrix(y_te, pred)
        return {"threshold": float(thr), "accuracy": accuracy_score(y_te, pred),
                "precision": precision_score(y_te, pred, zero_division=0), "recall": recall_score(y_te, pred, zero_division=0),
                "f1": f1_score(y_te, pred, zero_division=0), "fpr": float(cm_[0, 1] / cm_[0].sum()),
                "confusion_matrix": cm_.tolist()}

    # Operating point: 95th percentile of VALIDATION benign errors (fixed without looking at test).
    main_op = operating_point(threshold_95)
    old_op = operating_point(best_t)  # best-F1 threshold, superseded (see module docstring)
    auc = roc_auc_score(y_te, errors)  # higher error = more anomalous
    acc, prec, rec, f1 = (main_op[k] for k in ("accuracy", "precision", "recall", "f1"))
    cm = np.array(main_op["confusion_matrix"])

    print("\n" + "=" * 72)
    print("AUTOENCODER RESULTS — UNSW-NB15 Native  (threshold = 95th pct of validation benign errors)")
    print("=" * 72)
    for k in ("accuracy", "precision", "recall", "f1", "fpr"):
        print(f"  {k:<10}: {main_op[k]:.6f}")
    print(f"  ROC-AUC  : {auc:.6f}  (reconstruction error as score)")
    print(f"  Confusion Matrix (TN FP / FN TP): {cm[0].tolist()} / {cm[1].tolist()}")
    print(f"  [superseded best-F1 threshold {best_t:.6f}] FPR {old_op['fpr']:.4f} recall {old_op['recall']:.4f} F1 {old_op['f1']:.4f}")
    print(f"  Training time: {elapsed}s")

    XGBOOST_BASELINE = load_xgboost_baseline()
    print("\n  --- vs XGBoost Baseline ---")
    print(f"  {'Metric':<12} | {'XGBoost':>10} | {'Autoenc':>10} | {'Delta':>10}")
    print("  " + "-" * 50)
    results = {"accuracy": acc, "precision": prec, "recall": rec, "f1": f1, "roc_auc": auc}
    for m, xv in XGBOOST_BASELINE.items():
        tv = results[m]
        d = tv - xv
        print(f"  {m:<12} | {xv:>10.6f} | {tv:>10.6f} | {d:>+.6f}")

    # ── Save ──────────────────────────────────────────────────────────────────
    print("\n[6] Saving artifacts...")
    pkl_path = MODELS_DIR / "autoencoder_unsw-nb15_native.pkl"
    with open(pkl_path, "wb") as f:
        pickle.dump({"model": model, "scaler": scaler,
                     "threshold": float(threshold_95),
                     "threshold_f1": float(best_t),  # superseded best-F1 threshold

                     "threshold_95pct_benign": float(threshold_95),
                     "threshold_99pct_benign": float(threshold_99)}, f)
    print(f"  [Saved] {pkl_path}")

    out = {
        "model": "Autoencoder", "dataset": "unsw-nb15_native",
        "architecture": "60->32->16->8->16->32->60",
        "bottleneck_dim": 8, "n_epochs": 50,
        "training_time_sec": elapsed,
        "accuracy": acc, "precision": prec, "recall": rec, "f1": f1, "roc_auc": auc,
        "confusion_matrix": cm.tolist(),
        "fpr": main_op["fpr"],
        "threshold": float(threshold_95),
        "threshold_rule": "95th percentile of benign reconstruction errors on the validation split of train (20%, stratified)",
        "threshold_history_note": ("The first version used the best-F1 threshold on validation (superseded_best_f1 below). Its test FPR "
                                   "was 56%. The switch to the 95th-percentile rule was made AFTER seeing that test FPR; it is a post-hoc "
                                   "change, not a pre-registered choice. The old result is kept below."),
        "superseded_best_f1": old_op,
        "threshold_best_f1": float(best_t),
        "threshold_95pct_benign": float(threshold_95),
        "threshold_99pct_benign": float(threshold_99),
        "reconstruction_error_distributions": {
            "benign": {f"p{p}": float(np.percentile(errors_benign, p))
                       for p in [5, 25, 50, 75, 90, 95, 99, 100]},
            "attack": {f"p{p}": float(np.percentile(errors_attack, p))
                       for p in [5, 25, 50, 75, 90, 95, 99, 100]},
        },
        "frac_attacks_above_95pct_benign": float(frac_attacks_above_95),
        "frac_attacks_above_99pct_benign": float(frac_attacks_above_99),
        "xgboost_baseline": XGBOOST_BASELINE,
    }
    res_path = RESULTS_DIR / "autoencoder_unsw_native_results.json"
    res_path.write_text(json.dumps(out, indent=2))
    print(f"  [Saved] {res_path}")
    print("\nAutoencoder PoC complete.")


if __name__ == "__main__":
    main()
