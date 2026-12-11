"""Class-weighting schemes shared by Stage 1, Stage 2 and the unified classifier.

Schemes (n = rows, K = classes present, n_c = rows of class c):
  - "none":           no weights
  - "balanced":       n / (K * n_c)               (sklearn's "balanced")
  - "sqrt_balanced":  sqrt(n / (K * n_c))         (default; moderates very rare classes)
"""

from __future__ import annotations

from typing import Optional

import numpy as np

WEIGHT_SCHEMES = ("none", "balanced", "sqrt_balanced")
DEFAULT_WEIGHT_SCHEME = "sqrt_balanced"


def class_weights_from_counts(counts: np.ndarray, scheme: str = DEFAULT_WEIGHT_SCHEME) -> np.ndarray:
    """Per-class weight vector from class counts (classes with zero rows get weight 0)."""
    if scheme not in WEIGHT_SCHEMES:
        raise ValueError(f"Unknown weight scheme {scheme!r}; expected one of {WEIGHT_SCHEMES}")
    counts = np.asarray(counts, dtype=np.float64)
    present = counts > 0
    weights = np.zeros_like(counts)
    if scheme == "none":
        weights[present] = 1.0
        return weights
    weights[present] = counts.sum() / (present.sum() * counts[present])
    if scheme == "sqrt_balanced":
        weights = np.sqrt(weights)
    return weights


def class_sample_weight(y_encoded: np.ndarray, scheme: str = DEFAULT_WEIGHT_SCHEME) -> Optional[np.ndarray]:
    """Per-row sample weights for integer-encoded labels (None for scheme "none")."""
    if scheme == "none":
        return None
    y_encoded = np.asarray(y_encoded).astype(np.int64)
    counts = np.bincount(y_encoded, minlength=int(y_encoded.max()) + 1)
    return class_weights_from_counts(counts, scheme)[y_encoded]
