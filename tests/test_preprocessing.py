"""Tests for label mapping strictness and Common-5/Common-7 scaling behaviour."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.preprocessing.artifacts import load_preprocessor
from src.preprocessing.labels import (
    MulticlassLabelProcessor,
    BinaryLabelProcessor,
    UnknownLabelError,
    normalize_cic2017_web_attack_label,
)
from src.preprocessing.pipeline import NIDSPreprocessor

ROOT = Path(__file__).resolve().parents[1]
LABEL_CSV = str(ROOT / "data" / "label_mapping.csv")

NSL_LABELS_ADDED = [
    "warezmaster", "httptunnel", "buffer_overflow", "land", "imap", "rootkit", "loadmodule",
    "ftp_write", "multihop", "phf", "perl", "spy", "xlock", "worm",
]


def _kdd_frame() -> pd.DataFrame:
    """Tiny headerless KDD99-style frame using the raw column indices the loader produces."""
    return pd.DataFrame({
        0: [0, 10, 200, 3],
        1: ["tcp", "udp", "icmp", "tcp"],
        2: ["http", "domain_u", "ecr_i", "ftp"],
        4: [100, 5000, 1032, 0],
        5: [200, 0, 0, 10],
        41: ["normal.", "normal.", "smurf.", "neptune."],
    })


@pytest.mark.parametrize("label", NSL_LABELS_ADDED)
def test_nsl_kdd_labels_are_mapped(label):
    """Every previously-missing NSL-KDD label resolves through the mapping (no silent 'Other')."""
    proc = MulticlassLabelProcessor(LABEL_CSV)
    proc.to_standard(label, "NSL-KDD")  # must not raise
    assert ("NSL-KDD", label) in proc.lookup


def test_unknown_label_raises():
    with pytest.raises(UnknownLabelError):
        MulticlassLabelProcessor(LABEL_CSV).to_standard("totally_new_attack", "NSL-KDD")
    with pytest.raises(UnknownLabelError):
        BinaryLabelProcessor(LABEL_CSV).to_binary("totally_new_attack", "NSL-KDD")


def test_cic2017_latin1_web_attack_label_is_normalized():
    """The U+FFFD separator appears as 'ï¿½' when the CSV is read as latin-1."""
    assert normalize_cic2017_web_attack_label("Web Attack ï¿½ XSS") == "Web Attack - XSS"
    proc = MulticlassLabelProcessor(LABEL_CSV)
    assert proc.to_standard("Web Attack ï¿½ XSS", "CIC-IDS2017") == "Web Attack"


@pytest.mark.parametrize("feature_space", ["Common-5"])
def test_common_feature_space_is_not_scaled(feature_space):
    """Common-5 numeric features stay in raw units (no per-dataset scaler)."""
    df = _kdd_frame()
    pre = NIDSPreprocessor("KDD99", "cross-dataset", feature_space, label_mapping_csv=LABEL_CSV)
    assert pre.scaler is None
    pre.fit(df)
    X, _, _ = pre.transform(df)
    names = pre.get_feature_names()
    np.testing.assert_allclose(X[:, names.index("duration")], df[0].to_numpy(dtype=float))
    np.testing.assert_allclose(X[:, names.index("src_bytes")], df[4].to_numpy(dtype=float))
    np.testing.assert_allclose(X[:, names.index("dst_bytes")], df[5].to_numpy(dtype=float))


def test_native_feature_space_still_scaled():
    pre = NIDSPreprocessor("KDD99", "within-dataset", "native", label_mapping_csv=LABEL_CSV)
    assert pre.scaler is not None


@pytest.mark.parametrize("key", [
    "kdd99_common5", "nsl-kdd_common5", "unsw-nb15_common5",
    "cic-ids2017_common5", "cse-cic-ids2018_common5", "uwf_zeekdata_common5",
])
def test_saved_common5_preprocessors_are_unscaled(key):
    """Artifacts loaded by the FastAPI app must have been regenerated without scaling."""
    path = ROOT / "data" / "preprocessors" / f"{key}_preprocessor.pkl"
    pre = load_preprocessor(path)
    assert getattr(pre, "scaler", None) is None, f"{path.name} still contains a fitted scaler"
