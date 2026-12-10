"""Train/test splits shared by Stage 1 (scratch/run_full_preprocessing.py) and Stage 2 / unified training.

The split logic mirrors scratch/run_full_preprocessing.py exactly so that every model is
trained and evaluated on the same rows:
  - NSL-KDD, UNSW-NB15: official predefined train/test files.
  - KDD99, UWF ZeekData: one stratified 80/20 split (random_state=42) over the whole dataset.
  - CIC-IDS2017, CSE-CIC-IDS2018: stratified 80/20 split (random_state=42) per day-file.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.model_selection import train_test_split

from src.data.registry import get_loader
from src.preprocessing.mappings import COLUMN_MAPPINGS, get_dataset_family

SPLIT_SEED = 42
TEST_SIZE = 0.2

_TARGET_STD_COLS = {
    "duration", "protocol", "src_bytes", "dst_bytes", "service",
    "src_packets", "dst_packets", "label", "label_binary", "label_multiclass",
    "label_tactic", "label_technique", "label_cve", "dest_port",
    "difficulty_score", "id", "Timestamp",
}


def required_columns(dataset_name: str) -> list:
    """Raw columns needed for the Common-5/Common-7 feature spaces (plus labels)."""
    mapping = COLUMN_MAPPINGS[get_dataset_family(dataset_name)]
    return [raw for raw, std in mapping.items() if std in _TARGET_STD_COLS]


def _stratified_indices(labels: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    idx = np.arange(len(labels))
    try:
        return train_test_split(idx, test_size=TEST_SIZE, random_state=SPLIT_SEED, stratify=labels)
    except ValueError:
        return train_test_split(idx, test_size=TEST_SIZE, random_state=SPLIT_SEED)


def _split_frame(df: pd.DataFrame, labels: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    train_idx, test_idx = _stratified_indices(labels)
    train_mask = np.zeros(len(df), dtype=bool)
    train_mask[train_idx] = True
    test_mask = np.zeros(len(df), dtype=bool)
    test_mask[test_idx] = True
    return df[train_mask], df[test_mask]


def _keep_columns(df: pd.DataFrame, columns: Optional[list]) -> pd.DataFrame:
    """Keep requested raw columns, matching header names after whitespace stripping."""
    if columns is None:
        return df
    wanted = {str(c).strip() for c in columns}
    keep = [c for c in df.columns if str(c).strip() in wanted or c in columns]
    return df[keep]


def load_train_test(
    dataset_name: str,
    root_dir: Path,
    columns: Optional[list] = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return raw (train_df, test_df) for ``dataset_name`` (registry name, e.g. 'KDD99').

    ``columns`` restricts the raw columns kept in memory (None keeps all).
    """
    loader = get_loader(dataset_name, root_dir)
    family = get_dataset_family(dataset_name)

    if family in {"NSL-KDD", "UNSW-NB15"}:
        parts = {}
        for split in ("train", "test"):
            chunks = [_keep_columns(c, columns) for c, _ in loader.iter_chunks(split=split)]
            parts[split] = pd.concat(chunks, ignore_index=True)
        return parts["train"], parts["test"]

    train_parts: list[pd.DataFrame] = []
    test_parts: list[pd.DataFrame] = []

    if family == "KDD99":
        labels = pd.read_csv(
            loader.data_file, header=None, usecols=[41], encoding="latin-1"
        ).iloc[:, 0].astype(str).str.strip()
        train_idx, test_idx = _stratified_indices(labels)
        is_train = np.zeros(len(labels), dtype=bool)
        is_train[train_idx] = True
        row = 0
        for chunk, _ in loader.iter_chunks():
            mask = is_train[row : row + len(chunk)]
            row += len(chunk)
            chunk = _keep_columns(chunk, columns)
            train_parts.append(chunk[mask])
            test_parts.append(chunk[~mask])

    elif family == "CIC-IDS2017":
        for path in loader.list_sources():
            df = pd.read_csv(path, encoding="latin-1", low_memory=False)
            label_col = [c for c in df.columns if "label" in str(c).lower()][0]
            train_df, test_df = _split_frame(df, df[label_col].astype(str).str.strip())
            train_parts.append(_keep_columns(train_df, columns))
            test_parts.append(_keep_columns(test_df, columns))

    elif family == "CSE-CIC-IDS2018":
        for path in loader.list_sources():
            df = pq.read_table(path).to_pandas()
            train_df, test_df = _split_frame(df, df["Label"].astype(str))
            train_parts.append(_keep_columns(train_df, columns))
            test_parts.append(_keep_columns(test_df, columns))

    elif family == "UWF ZeekData":
        df = pd.concat([pd.read_parquet(p) for p in loader.list_sources()], ignore_index=True)
        train_df, test_df = _split_frame(df, df["label_binary"].astype(str))
        train_parts.append(_keep_columns(train_df, columns))
        test_parts.append(_keep_columns(test_df, columns))

    else:
        raise ValueError(f"No split defined for dataset: {dataset_name}")

    return (
        pd.concat(train_parts, ignore_index=True),
        pd.concat(test_parts, ignore_index=True),
    )
