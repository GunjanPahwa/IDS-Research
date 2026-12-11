"""Side-by-side cascade vs unified Macro-F1 under none / balanced / sqrt_balanced, from results/repeats_summary.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "results" / "repeats_summary.json").read_text())
T = {(t["dataset"], t["feature_space"], t["scheme"], t["comparison"]): t for t in S["tests"]}
L = ["# Cascade vs unified Macro-F1 by weighting scheme (10 repeats; mean [95% CI])", "",
     "Δ = two-stage − unified. p = Nadeau-Bengio corrected paired t-test, Holm-adjusted over all 70 tests. `*` = significant (<0.05).", "",
     "| Dataset | Space | Scheme | Two-stage | Unified | Δ | p (Holm) |", "|---|---|---|---|---|---|---|"]
ci = lambda m: f"{m['mean']:.4f} [{m['ci95'][0]:.4f}, {m['ci95'][1]:.4f}]"
for ds, e in S["datasets"].items():
    for fs in ("Common-5", "Common-7"):
        for sch in ("none", "balanced", "sqrt_balanced"):
            b = e["cells"].get(f"{fs}|{sch}")
            if not b: continue
            t = T[(ds, fs, sch, "cascaded vs unified (Macro-F1)")]
            L.append(f"| {ds} | {fs} | {sch} | {ci(b['cascaded_macro_f1'])} | {ci(b['unified_macro_f1'])} | "
                     f"{t['mean_diff']:+.4f}{'*' if t['significant'] else ''} | {t['p_holm']:.3g} |")
(ROOT / "results" / "scheme_comparison.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
