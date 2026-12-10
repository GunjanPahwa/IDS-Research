"""Aggregate results/repeats/*.json into mean / std / 95% CI and corrected paired t-tests.

Corrected paired t-test: Nadeau & Bengio (2003) corrected resampled t-test. For k repeats with per-repeat
paired differences d_i, t = mean(d) / sqrt((1/k + n_test/n_train) * var(d)), df = k - 1. The correction
accounts for the overlap between training sets across repeats, which makes the naive paired t-test
anticonservative. p-values are two-sided; a Holm step-down adjustment is applied across ALL tests listed
in the summary (alpha = 0.05) and the adjusted decision is what is marked significant.

Comparisons (per dataset, feature space, weighting scheme unless noted):
  * cascaded two-stage vs unified, Macro-F1           (the headline question)
  * sensitivity: sqrt_balanced vs none, sqrt_balanced vs balanced, for cascaded and unified Macro-F1
Outputs: results/repeats_summary.json and results/repeats_summary.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
REPEATS = ROOT / "results" / "repeats"
ALPHA = 0.05

METRICS = {
    "stage1_f1": ("stage1", "f1"), "stage1_fpr": ("stage1", "fpr"), "stage1_fnr": ("stage1", "fnr"),
    "stage1_recall": ("stage1", "recall"), "stage1_precision": ("stage1", "precision"),
    "stage1_accuracy": ("stage1", "accuracy"), "stage1_roc_auc": ("stage1", "roc_auc"),
    "cascaded_macro_f1": ("cascaded", "macro_f1"), "cascaded_accuracy": ("cascaded", "accuracy"),
    "unified_macro_f1": ("unified", "macro_f1"), "unified_accuracy": ("unified", "accuracy"),
    "stage2_isolated_macro_f1": ("stage2_isolated", "macro_f1"),
}


def mean_std_ci(x: np.ndarray) -> dict:
    k = len(x)
    mean = float(np.mean(x))
    std = float(np.std(x, ddof=1)) if k > 1 else 0.0
    half = float(stats.t.ppf(0.975, k - 1) * std / np.sqrt(k)) if k > 1 else 0.0
    return {"mean": mean, "std": std, "ci95": [mean - half, mean + half], "n": k}


def corrected_paired_t(a: np.ndarray, b: np.ndarray, ratio: float) -> dict:
    d = a - b
    k = len(d)
    var = float(np.var(d, ddof=1))
    mean_d = float(np.mean(d))
    if var == 0.0:
        return {"mean_diff": mean_d, "t": None, "p": 1.0 if mean_d == 0 else 0.0, "df": k - 1}
    t = mean_d / np.sqrt((1.0 / k + ratio) * var)
    return {"mean_diff": mean_d, "t": float(t), "p": float(2 * stats.t.sf(abs(t), k - 1)), "df": k - 1}


def holm(pvals: list[float]) -> list[float]:
    order = np.argsort(pvals)
    m = len(pvals)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return adj.tolist()


def series(rep_map: dict, cell: str, metric: str) -> np.ndarray:
    blk, key = METRICS[metric]
    vals = [r["cells"][cell][blk][key] for r in rep_map.values() if cell in r["cells"]]
    return np.array([np.nan if v is None else v for v in vals], dtype=float)


def main() -> None:
    summary: dict = {"datasets": {}, "tests": []}
    tests = []
    for path in sorted(REPEATS.glob("*.json")):
        res = json.loads(path.read_text())
        ds = res["dataset"]
        reps = {k: v for k, v in res["repeats"].items()}
        entry = {"protocol": res["protocol"], "n_repeats": len(reps), "cells": {}}
        cells = sorted({c for r in reps.values() for c in r["cells"]})
        for cell in cells:
            fs, scheme = cell.split("|")
            ratios = [r["n_test"][fs] / r["n_train"][fs] for r in reps.values() if cell in r["cells"]]
            ratio = float(np.mean(ratios))
            block = {m: mean_std_ci(series(reps, cell, m)) for m in METRICS}
            # per-class (cascaded / unified recall + precision) and Stage-1 drops, mean over repeats
            pc: dict = {}
            for model in ("cascaded", "unified"):
                classes = sorted({c for r in reps.values() if cell in r["cells"]
                                  for c in r["cells"][cell][model]["per_class"]})
                pc[model] = {}
                for c in classes:
                    for met in ("precision", "recall"):
                        v = [r["cells"][cell][model]["per_class"][c][met] for r in reps.values()
                             if cell in r["cells"] and c in r["cells"][cell][model]["per_class"]]
                        pc[model].setdefault(c, {})[met] = mean_std_ci(np.array(v))
            drops: dict = {}
            for r in reps.values():
                if cell not in r["cells"]:
                    continue
                for c, d in r["cells"][cell]["stage1_dropped_by_class"].items():
                    drops.setdefault(c, []).append(d["dropped_by_stage1"] / d["n"] if d["n"] else np.nan)
            block["per_class"] = pc
            block["stage1_drop_fraction_by_class"] = {c: mean_std_ci(np.array(v)) for c, v in drops.items()}
            entry["cells"][cell] = block

            # headline test: cascaded vs unified
            a, b = series(reps, cell, "cascaded_macro_f1"), series(reps, cell, "unified_macro_f1")
            tests.append({"dataset": ds, "feature_space": fs, "scheme": scheme,
                          "comparison": "cascaded vs unified (Macro-F1)", **corrected_paired_t(a, b, ratio)})
            # sensitivity (only from the sqrt cell, so each pair is listed once)
            if scheme == "sqrt_balanced":
                for other in ("none", "balanced"):
                    oc = f"{fs}|{other}"
                    if oc in cells:
                        for model, m in (("cascaded", "cascaded_macro_f1"), ("unified", "unified_macro_f1")):
                            tests.append({"dataset": ds, "feature_space": fs, "scheme": f"sqrt_balanced vs {other}",
                                          "comparison": f"{model} Macro-F1", **corrected_paired_t(
                                              series(reps, cell, m), series(reps, oc, m), ratio)})
        summary["datasets"][ds] = entry

    adj = holm([t["p"] for t in tests]) if tests else []
    for t, p_adj in zip(tests, adj):
        t["p_holm"] = p_adj
        t["significant"] = bool(p_adj < ALPHA)
    summary["tests"] = tests
    (ROOT / "results" / "repeats_summary.json").write_text(json.dumps(summary, indent=1))

    # Markdown tables
    L = ["# Repeated-experiment summary", "",
         "mean ± std over repeats (95% CI in brackets). Test: Nadeau-Bengio corrected paired t-test, Holm-adjusted "
         f"across all {len(tests)} tests listed below, alpha = {ALPHA}. `*` = significant after Holm.", ""]
    L += ["## Headline (sqrt_balanced)", "",
          "| Dataset | Space | Repeats | Stage 1 F1 | Stage 1 FPR | Two-stage Macro-F1 | Unified Macro-F1 | Δ (two-stage − unified) | p (Holm) |",
          "|---|---|---|---|---|---|---|---|---|"]
    lookup = {(t["dataset"], t["feature_space"], t["scheme"], t["comparison"]): t for t in tests}
    for ds, e in summary["datasets"].items():
        for cell, b in e["cells"].items():
            fs, scheme = cell.split("|")
            if scheme != "sqrt_balanced":
                continue
            t = lookup[(ds, fs, scheme, "cascaded vs unified (Macro-F1)")]
            f = lambda m, d=4: f"{b[m]['mean']:.{d}f} ± {b[m]['std']:.{d}f}"
            star = "*" if t["significant"] else ""
            L.append(f"| {ds} | {fs} | {e['n_repeats']} | {f('stage1_f1')} | {f('stage1_fpr')} | {f('cascaded_macro_f1')} | "
                     f"{f('unified_macro_f1')} | {t['mean_diff']:+.4f}{star} | {t['p_holm']:.3g} |")
    L += ["", "## Weighting sensitivity (Macro-F1, mean ± std)", "",
          "| Dataset | Space | Scheme | Two-stage | Unified | Stage 1 F1 | Stage 1 FPR |", "|---|---|---|---|---|---|---|"]
    for ds, e in summary["datasets"].items():
        for cell, b in e["cells"].items():
            fs, scheme = cell.split("|")
            f = lambda m: f"{b[m]['mean']:.4f} ± {b[m]['std']:.4f}"
            L.append(f"| {ds} | {fs} | {scheme} | {f('cascaded_macro_f1')} | {f('unified_macro_f1')} | {f('stage1_f1')} | {f('stage1_fpr')} |")
    L += ["", "## All tests", "", "| Dataset | Space | Scheme | Comparison | mean diff | t | p | p (Holm) | sig |", "|---|---|---|---|---|---|---|---|---|"]
    for t in tests:
        tt = "n/a" if t["t"] is None else f"{t['t']:.2f}"
        L.append(f"| {t['dataset']} | {t['feature_space']} | {t['scheme']} | {t['comparison']} | {t['mean_diff']:+.4f} | {tt} | "
                 f"{t['p']:.3g} | {t['p_holm']:.3g} | {'yes' if t['significant'] else 'no'} |")
    (ROOT / "results" / "repeats_summary.md").write_text("\n".join(L) + "\n")
    print(f"Wrote results/repeats_summary.json and .md ({len(tests)} tests)")


if __name__ == "__main__":
    sys.exit(main())
