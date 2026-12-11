"""Common-5 vs Common-7, per class, from results/repeats/*.json (sqrt_balanced; Common-7 datasets only).

Rare class = class whose mean share of the test rows is < 1%; majority otherwise (BENIGN is majority).
For each class and model (cascaded / unified) and metric (recall, precision, F1): mean over repeats under
Common-5 and Common-7, paired difference (C7 - C5, same split in a repeat), Nadeau-Bengio corrected t-test
(p-values Holm-adjusted across ALL per-class tests in this file, alpha 0.05). Only repeats where the class
has support > 0 are used (>= 5 such repeats required). Output: results/c5_vs_c7_per_class.{json,md}
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate_repeats import corrected_paired_t, holm  # noqa

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ["unsw-nb15", "uwf_zeekdata", "cic-ids2017", "cse-cic-ids2018"]
RARE = 0.01
rows = []
for ds in DATASETS:
    res = json.loads((ROOT / "results" / "repeats" / f"{ds}.json").read_text())
    reps = list(res["repeats"].values())
    c5, c7 = "Common-5|sqrt_balanced", "Common-7|sqrt_balanced"
    classes = sorted({c for r in reps for c in r["cells"][c5]["unified"]["per_class"]})
    for model in ("cascaded", "unified"):
        for c in classes:
            use = [r for r in reps if r["cells"][c5][model]["per_class"].get(c, {}).get("support", 0) > 0
                   and r["cells"][c7][model]["per_class"].get(c, {}).get("support", 0) > 0]
            if len(use) < 5:
                continue
            share = float(np.mean([r["cells"][c5][model]["per_class"][c]["support"] / r["n_test"]["Common-5"] for r in use]))
            ratio = float(np.mean([r["n_test"]["Common-5"] / r["n_train"]["Common-5"] for r in use]))
            rec = {"dataset": ds, "model": model, "class": c, "n_repeats": len(use), "test_share": share,
                   "group": "rare" if share < RARE else "majority"}
            for m in ("recall", "precision", "f1"):
                a = np.array([r["cells"][c5][model]["per_class"][c][m] for r in use])
                b = np.array([r["cells"][c7][model]["per_class"][c][m] for r in use])
                t = corrected_paired_t(b, a, ratio)
                rec[m] = {"c5": float(a.mean()), "c7": float(b.mean()), "diff": t["mean_diff"], "p": t["p"]}
            rows.append(rec)
flat = [(i, m) for i, r in enumerate(rows) for m in ("recall", "precision", "f1")]
adj = holm([rows[i][m]["p"] for i, m in flat])
for (i, m), p in zip(flat, adj):
    rows[i][m]["p_holm"] = p
(ROOT / "results" / "c5_vs_c7_per_class.json").write_text(json.dumps(rows, indent=1))

L = ["# Common-5 vs Common-7 per class (sqrt_balanced, 10 repeats)", "",
     f"Rare = mean test share < {RARE:.0%}. Δ = C7 − C5. `*` = Holm-adjusted p < 0.05 (Nadeau-Bengio corrected paired t-test; "
     f"Holm over {len(flat)} per-class tests). Columns are recall, with F1 in the last column.", "", "## Group summary (macro mean of per-class Δ)", "",
     "| Dataset | Model | Group | #classes | mean Δ recall | mean Δ precision | mean Δ F1 | #classes with significant Δ F1 |", "|---|---|---|---|---|---|---|---|"]
for ds in DATASETS:
    for model in ("cascaded", "unified"):
        for g in ("majority", "rare"):
            s = [r for r in rows if r["dataset"] == ds and r["model"] == model and r["group"] == g]
            if s:
                L.append(f"| {ds} | {model} | {g} | {len(s)} | {np.mean([r['recall']['diff'] for r in s]):+.4f} | "
                         f"{np.mean([r['precision']['diff'] for r in s]):+.4f} | {np.mean([r['f1']['diff'] for r in s]):+.4f} | "
                         f"{sum(r['f1']['p_holm'] < .05 for r in s)} |")
L += ["", "## Per class", "", "| Dataset | Model | Class | Group | test share | recall C5 → C7 (Δ) | F1 C5 → C7 (Δ) |", "|---|---|---|---|---|---|---|"]
for r in rows:
    st = lambda m: f"{r[m]['c5']:.3f} → {r[m]['c7']:.3f} ({r[m]['diff']:+.3f}{'*' if r[m]['p_holm'] < .05 else ''})"
    L.append(f"| {r['dataset']} | {r['model']} | {r['class']} | {r['group']} | {100*r['test_share']:.3f}% | {st('recall')} | {st('f1')} |")
(ROOT / "results" / "c5_vs_c7_per_class.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:30]))
