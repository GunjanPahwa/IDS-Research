"""Binary and multiclass label processing for the two-stage IDS pipeline."""

from __future__ import annotations

import re
from enum import Enum
from typing import Optional

import numpy as np
import pandas as pd

from src.preprocessing.mappings import get_dataset_family, normalize_raw_label


class DuplicatePolicy(str, Enum):
    """Explicit policy for UWF label_binary == 'Duplicate' rows."""

    EXCLUDE = "exclude"
    ATTACK = "attack"
    BENIGN = "benign"


# UWF tactic values observed in data -> project standardized taxonomy.
# Verified against label_tactic fields; not copied blindly from stale CSV rows.
UWF_TACTIC_TO_STANDARD = {
    "Reconnaissance": "Probe/Reconnaissance",
    "Credential Access": "Credential/Access Attack",
    "Initial Access": "Infiltration",
    "Defense Evasion": "Other",
    "Persistence": "Other",
    "Privilege Escalation": "Privilege Escalation",
    "Exfiltration": "Other",
    "Execution": "Exploitation",
    "Collection": "Other",
    "Lateral Movement": "Other",
    "Command and Control": "Botnet",
    "Impact": "DoS",
    "Discovery": "Probe/Reconnaissance",
    "none": "BENIGN",
    "None": "BENIGN",
    "": "BENIGN",
}

BENIGN_KEYWORDS = {"normal", "benign", "none"}


class LabelProcessingError(ValueError):
    """Raised when a label cannot be processed under the configured policy."""


class UnknownLabelError(LabelProcessingError):
    """Raised when a raw label has no entry in data/label_mapping.csv."""


def normalize_cic2017_web_attack_label(label: str) -> str:
    """Normalize corrupted Web Attack separators (U+FFFD / en-dash) to ASCII hyphen."""
    text = str(label).strip()
    # "ï¿½" is how U+FFFD appears when the CSV is read as latin-1.
    text = re.sub(r"\s(?:[\u2013\u2014\ufffd\u00ad]|\u00ef\u00bf\u00bd)\s", " - ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def apply_label_aliases(dataset_family: str, label: str) -> str:
    """Apply dataset-specific label aliases before taxonomy lookup."""
    lbl = normalize_raw_label(label)
    if dataset_family == "CIC-IDS2017":
        lbl = normalize_cic2017_web_attack_label(lbl)
    if dataset_family == "CSE-CIC-IDS2018" and lbl == "Infilteration":
        lbl = "Infiltration"
    return lbl


class BinaryLabelProcessor:
    """Stage 1: BENIGN (0) vs ATTACK (1)."""

    def __init__(
        self,
        mapping_csv_path: Optional[str] = None,
        duplicate_policy: DuplicatePolicy = DuplicatePolicy.EXCLUDE,
        on_missing: str = "raise",
    ):
        self.duplicate_policy = duplicate_policy
        self.on_missing = on_missing
        self.lookup: dict[tuple[str, str], str] = {}
        if mapping_csv_path:
            mapping_df = pd.read_csv(mapping_csv_path)
            for _, row in mapping_df.iterrows():
                ds_family = get_dataset_family(row["dataset"])
                orig_lbl = apply_label_aliases(ds_family, row["original_label"])
                self.lookup[(ds_family, orig_lbl)] = row["standardized_label"]

    def _uwf_binary(self, label_val) -> Optional[int]:
        lbl = str(label_val).strip()
        if lbl == "False":
            return 0
        if lbl == "True":
            return 1
        if lbl == "Duplicate":
            if self.duplicate_policy == DuplicatePolicy.EXCLUDE:
                return None
            if self.duplicate_policy == DuplicatePolicy.ATTACK:
                return 1
            if self.duplicate_policy == DuplicatePolicy.BENIGN:
                return 0
        return None

    def to_binary(self, label_val, dataset_name: str) -> Optional[int]:
        if pd.isna(label_val):
            if self.on_missing == "raise":
                raise LabelProcessingError(f"Missing label for dataset {dataset_name}")
            return None

        ds_family = get_dataset_family(dataset_name)

        if ds_family == "UWF ZeekData":
            lbl = str(label_val).strip()
            if lbl == "Duplicate" and self.duplicate_policy == DuplicatePolicy.EXCLUDE:
                return None
            uwf = self._uwf_binary(label_val)
            if uwf is not None:
                return uwf

        if ds_family == "UNSW-NB15":
            if str(label_val).strip() in {"0", "0.0"}:
                return 0
            if str(label_val).strip() in {"1", "1.0"}:
                return 1

        lbl_str = apply_label_aliases(ds_family, label_val)
        std_lbl = self.lookup.get((ds_family, lbl_str))

        if std_lbl is None:
            lbl_lower = lbl_str.lower()
            if lbl_lower in BENIGN_KEYWORDS or lbl_str in {"0", "False"}:
                std_lbl = "BENIGN"
            elif lbl_str in {"1", "True"}:
                std_lbl = "Other"
            else:
                raise UnknownLabelError(
                    f"Label {lbl_str!r} for dataset {ds_family} is not in the label mapping."
                )

        return 0 if std_lbl == "BENIGN" else 1

    def process_series(self, series: pd.Series, dataset_name: str) -> tuple[np.ndarray, np.ndarray]:
        """Return (y_binary, keep_mask). keep_mask False where rows should be dropped.

        Vectorized: the scalar rule runs once per unique label value, then results are broadcast.
        """
        codes, uniques = pd.factorize(series, use_na_sentinel=False)
        unique_vals = np.full(len(uniques), np.nan, dtype=float)
        unique_keep = np.zeros(len(uniques), dtype=bool)
        for i, label in enumerate(uniques):
            binary = self.to_binary(label, dataset_name)
            if binary is not None:
                unique_vals[i] = binary
                unique_keep[i] = True
        return unique_vals[codes], unique_keep[codes]


class MulticlassLabelProcessor:
    """Stage 2: standardized attack category/tactic (BENIGN for benign rows)."""

    def __init__(
        self,
        mapping_csv_path: Optional[str] = None,
        on_missing: str = "raise",
    ):
        self.on_missing = on_missing
        self.lookup: dict[tuple[str, str], str] = {}
        if mapping_csv_path:
            mapping_df = pd.read_csv(mapping_csv_path)
            for _, row in mapping_df.iterrows():
                ds_family = get_dataset_family(row["dataset"])
                orig_lbl = apply_label_aliases(ds_family, row["original_label"])
                self.lookup[(ds_family, orig_lbl)] = row["standardized_label"]

    def _uwf_multiclass(self, row: pd.Series) -> Optional[str]:
        tactic = row.get("label_tactic")
        if pd.notna(tactic):
            tactic_str = str(tactic).strip()
            if tactic_str in UWF_TACTIC_TO_STANDARD:
                return UWF_TACTIC_TO_STANDARD[tactic_str]
            return tactic_str if tactic_str else None

        technique = row.get("label_technique")
        if pd.notna(technique) and str(technique).strip() not in {"", "Duplicate", "none", "None"}:
            return f"MITRE-{str(technique).strip()}"

        binary = row.get("label_binary")
        if pd.notna(binary):
            if str(binary).strip() == "False":
                return "BENIGN"
            if str(binary).strip() == "Duplicate":
                return None
        return None

    def to_standard(self, label_val, dataset_name: str, row: Optional[pd.Series] = None) -> Optional[str]:
        if pd.isna(label_val):
            if self.on_missing == "raise":
                raise LabelProcessingError(f"Missing multiclass label for dataset {dataset_name}")
            return None

        ds_family = get_dataset_family(dataset_name)

        if ds_family == "UWF ZeekData" and row is not None:
            uwf = self._uwf_multiclass(row)
            if uwf is not None:
                return uwf

        if ds_family == "UNSW-NB15":
            lbl_str = str(label_val).strip()
            if lbl_str == "Normal":
                return "BENIGN"
            std = self.lookup.get((ds_family, lbl_str))
            if std is None:
                raise UnknownLabelError(
                    f"Label {lbl_str!r} for dataset {ds_family} is not in the label mapping."
                )
            return std

        lbl_str = apply_label_aliases(ds_family, label_val)
        std_lbl = self.lookup.get((ds_family, lbl_str))

        if std_lbl is not None:
            return std_lbl

        lbl_lower = lbl_str.lower()
        if lbl_lower in BENIGN_KEYWORDS:
            return "BENIGN"
        raise UnknownLabelError(
            f"Label {lbl_str!r} for dataset {ds_family} is not in the label mapping."
        )

    def process_dataframe(
        self,
        df: pd.DataFrame,
        dataset_name: str,
        multiclass_col: str = "label",
    ) -> tuple[np.ndarray, np.ndarray]:
        """Vectorized: the scalar rule runs once per unique (label[, UWF tactic/technique/binary]) combination."""
        n = len(df)
        if n == 0:
            return np.array([], dtype=object), np.array([], dtype=bool)

        key_cols = [multiclass_col]
        if get_dataset_family(dataset_name) == "UWF ZeekData":
            key_cols += [
                c for c in ("label_tactic", "label_technique", "label_binary")
                if c in df.columns and c != multiclass_col
            ]
        group_ids = df[key_cols].groupby(key_cols, sort=False, dropna=False).ngroup().to_numpy()
        _, first_pos = np.unique(group_ids, return_index=True)

        unique_vals = np.empty(len(first_pos), dtype=object)
        unique_keep = np.zeros(len(first_pos), dtype=bool)
        for g, pos in enumerate(first_pos):
            row = df.iloc[pos]
            try:
                std = self.to_standard(row[multiclass_col], dataset_name, row=row)
            except UnknownLabelError:
                raise
            except LabelProcessingError:
                std = None
            if std is not None:
                unique_vals[g] = std
                unique_keep[g] = True
        return unique_vals[group_ids], unique_keep[group_ids]
