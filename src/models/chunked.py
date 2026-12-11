"""Train ONE XGBoost model on all rows of a processed Parquet file without loading it into memory.

Rows are streamed in batches through ``xgboost.DataIter`` into a ``QuantileDMatrix``. Only the
quantised feature matrix (1 byte per value) is kept in memory, which fits comfortably for every
dataset here, so external memory is not needed (no downsampling, no per-chunk models).

The result is wrapped in the repo's Stage1BinaryClassifier / Stage2MultiClassClassifier /
UnifiedSingleStageClassifier so prediction, the FastAPI service and the evaluation code are unchanged.
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Callable, Iterator, Optional

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

from src.models.binary import Stage1BinaryClassifier
from src.models.multiclass import Stage2MultiClassClassifier, UnifiedSingleStageClassifier
from src.models.weights import DEFAULT_WEIGHT_SCHEME, class_weights_from_counts

BATCH_ROWS = 500_000
LABEL_COLS = ("label", "label_multiclass")
XGB_PARAMS = dict(n_estimators=200, max_depth=6, learning_rate=0.1, tree_method="hist", random_state=42, verbosity=0)


def feature_names(path: Path) -> list[str]:
    return [n for n in pq.read_schema(path).names if n not in LABEL_COLS]


def iter_batches(path: Path, columns: list[str], batch_rows: int = BATCH_ROWS) -> Iterator[pd.DataFrame]:
    for batch in pq.ParquetFile(path).iter_batches(batch_size=batch_rows, columns=columns):
        yield batch.to_pandas()


class ParquetDataIter(xgb.DataIter):
    """Feeds (features, encoded label, sample weight) batches to a QuantileDMatrix."""

    def __init__(
        self,
        path: Path,
        features: list[str],
        target: str,
        classes: np.ndarray,
        class_weights: Optional[np.ndarray],
        attack_only: bool = False,
    ):
        super().__init__()
        self.path, self.features, self.target = Path(path), features, target
        self.class_to_code = {c: i for i, c in enumerate(classes)}
        self.class_weights = class_weights
        self.attack_only = attack_only
        self._it: Optional[Iterator[pd.DataFrame]] = None

    def reset(self) -> None:
        self._it = None

    def next(self, input_data: Callable) -> bool:
        if self._it is None:
            cols = self.features + list(dict.fromkeys([self.target, "label_multiclass"]))
            self._it = iter_batches(self.path, cols)
        for df in self._it:
            if self.attack_only:
                df = df[df["label_multiclass"] != "BENIGN"]
            if len(df) == 0:
                continue
            y = df[self.target].map(self.class_to_code).to_numpy() if self.target == "label_multiclass" \
                else df[self.target].to_numpy()
            w = None if self.class_weights is None else self.class_weights[y.astype(np.int64)]
            input_data(data=np.ascontiguousarray(df[self.features].to_numpy(dtype=np.float32)), label=y, weight=w)
            return True
        return False


def class_counts(path: Path, target: str, attack_only: bool = False) -> pd.Series:
    """Row count per class (sorted by class), reading only the label columns."""
    total: dict = {}
    cols = list(dict.fromkeys([target, "label_multiclass"]))
    for df in iter_batches(path, cols):
        if attack_only:
            df = df[df["label_multiclass"] != "BENIGN"]
        for k, v in df[target].value_counts().items():
            total[k] = total.get(k, 0) + int(v)
    return pd.Series(total).sort_index()


def _fit_booster(
    path: Path, target: str, attack_only: bool, class_weight: str, binary: bool
) -> tuple[XGBClassifier, np.ndarray]:
    counts = class_counts(path, target, attack_only)
    classes = counts.index.to_numpy()
    weights = class_weights_from_counts(counts.to_numpy(), class_weight) if class_weight != "none" else None
    feats = feature_names(path)
    it = ParquetDataIter(path, feats, target, classes, weights, attack_only)
    dtrain = xgb.QuantileDMatrix(it, max_bin=256)

    params = dict(
        eta=XGB_PARAMS["learning_rate"], max_depth=XGB_PARAMS["max_depth"],
        tree_method="hist", seed=XGB_PARAMS["random_state"], verbosity=0,
    )
    if binary:
        params.update(objective="binary:logistic", eval_metric="logloss")
    else:
        params.update(objective="multi:softprob", num_class=len(classes))
    booster = xgb.train(params, dtrain, num_boost_round=XGB_PARAMS["n_estimators"])

    # Wrap in the scikit-learn estimator the rest of the repo uses.
    clf = XGBClassifier(
        n_estimators=XGB_PARAMS["n_estimators"], max_depth=XGB_PARAMS["max_depth"],
        learning_rate=XGB_PARAMS["learning_rate"], tree_method="hist", random_state=42, verbosity=0,
        objective=params["objective"],
    )
    with tempfile.TemporaryDirectory() as tmp:
        booster.save_model(Path(tmp) / "m.ubj")
        clf.load_model(Path(tmp) / "m.ubj")
    clf.n_classes_ = len(classes)
    return clf, classes


def fit_stage1(train_path: Path, class_weight: str = DEFAULT_WEIGHT_SCHEME) -> Stage1BinaryClassifier:
    clf, _ = _fit_booster(train_path, "label", False, class_weight, binary=True)
    wrapper = Stage1BinaryClassifier(model_type="xgboost", class_weight=class_weight)
    wrapper.model, wrapper.is_fitted = clf, True
    return wrapper


def _fit_multiclass(cls, train_path: Path, attack_only: bool, class_weight: str):
    clf, classes = _fit_booster(train_path, "label_multiclass", attack_only, class_weight, binary=False)
    wrapper = cls(model_type="xgboost", class_weight=class_weight)
    wrapper.label_encoder = LabelEncoder().fit(classes)
    wrapper.model, wrapper.is_fitted = clf, True
    return wrapper


def fit_stage2(train_path: Path, class_weight: str = DEFAULT_WEIGHT_SCHEME) -> Stage2MultiClassClassifier:
    return _fit_multiclass(Stage2MultiClassClassifier, train_path, True, class_weight)


def fit_unified(train_path: Path, class_weight: str = DEFAULT_WEIGHT_SCHEME) -> UnifiedSingleStageClassifier:
    return _fit_multiclass(UnifiedSingleStageClassifier, train_path, False, class_weight)


def load_xy(path: Path, with_multiclass: bool = False):
    """Load a whole processed split into memory (use for test splits only)."""
    feats = feature_names(path)
    cols = feats + (["label", "label_multiclass"] if with_multiclass else ["label"])
    df = pq.read_table(path, columns=cols).to_pandas()
    X = df[feats].to_numpy(dtype=np.float32)
    y = df["label"].to_numpy().astype(int)
    return (X, y, df["label_multiclass"].to_numpy().astype(str)) if with_multiclass else (X, y)
