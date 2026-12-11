"""Print the markdown tables used in README.md, generated from results/*.json (so no number is typed by hand)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
R = lambda n: json.loads((ROOT / "results" / n).read_text())
S, B = R("repeats_summary.json"), R("model_benchmarks.json")
T = {(t["dataset"], t["feature_space"], t["scheme"], t["comparison"]): t for t in S["tests"]}
NAMES = {"kdd99": "KDD99", "nsl-kdd": "NSL-KDD", "unsw-nb15": "UNSW-NB15", "cic-ids2017": "CIC-IDS2017", "cse-cic-ids2018": "CSE-CIC-IDS2018", "uwf_zeekdata": "UWF-ZeekData24"}
ORDER = list(NAMES)
ms = lambda m, d=3: f"{m['mean']:.{d}f} ± {m['std']:.{d}f}"
out = []

out.append("### TABLE_STAGE1")
out.append("| Dataset | Feature space | Accuracy | F1 | FPR | Recall |\n| :--- | :--- | :---: | :---: | :---: | :---: |")
for ds in ORDER:
    nb = B["stage1_binary"][f"{ds}_native"]
    out.append(f"| **{NAMES[ds]}** | Native (single split) | {nb['accuracy']:.4f} | {nb['f1']:.4f} | n/a | {nb['recall']:.4f} |")
    for fs in ("Common-5", "Common-7"):
        c = S["datasets"][ds]["cells"].get(f"{fs}|sqrt_balanced")
        if c:
            out.append(f"| | {fs} (10 repeats) | {ms(c['stage1_accuracy'],4)} | {ms(c['stage1_f1'],4)} | {ms(c['stage1_fpr'],4)} | {ms(c['stage1_recall'],4)} |")

out.append("### TABLE_SCHEMES")
out.append("| Dataset | Space | Weights | Two-Stage Macro-F1 | Unified Macro-F1 | Δ (two-stage − unified) | p (Holm) |\n| :--- | :--- | :--- | :---: | :---: | :---: | :---: |")
for ds in ORDER:
    for fs in ("Common-5", "Common-7"):
        for sch in ("sqrt_balanced", "none", "balanced"):
            c = S["datasets"][ds]["cells"].get(f"{fs}|{sch}")
            if not c: continue
            t = T[(ds, fs, sch, "cascaded vs unified (Macro-F1)")]
            star = " **\\***" if t["significant"] else ""
            out.append(f"| {NAMES[ds]} | {fs} | {sch} | {ms(c['cascaded_macro_f1'])} | {ms(c['unified_macro_f1'])} | {t['mean_diff']:+.3f}{star} | {t['p_holm']:.2g} |")

out.append("### TABLE_WEIGHT_SENS")
out.append("| Dataset | Space | Model | sqrt vs none (Δ, p Holm) | sqrt vs balanced (Δ, p Holm) |\n| :--- | :--- | :--- | :---: | :---: |")
for ds in ORDER:
    for fs in ("Common-5", "Common-7"):
        if f"{fs}|sqrt_balanced" not in S["datasets"][ds]["cells"]: continue
        for model in ("cascaded", "unified"):
            cells = []
            for other in ("none", "balanced"):
                t = T[(ds, fs, f"sqrt_balanced vs {other}", f"{model} Macro-F1")]
                cells.append(f"{t['mean_diff']:+.3f}{' **\\***' if t['significant'] else ''} ({t['p_holm']:.2g})")
            out.append(f"| {NAMES[ds]} | {fs} | {model} | {cells[0]} | {cells[1]} |")

out.append("### TABLE_CROSS")
cm = B["cross_dataset_generalization"]["common5_matrix"]
names = cm["datasets"]
out.append("| Train ↓ / Test → | " + " | ".join(NAMES[n] for n in names) + " |\n| :--- |" + " :---: |" * len(names))
for i, s in enumerate(names):
    out.append(f"| **{NAMES[s]}** | " + " | ".join(f"**{cm['f1_matrix'][i][j]:.3f}**" if i == j else f"{cm['f1_matrix'][i][j]:.3f}" for j in range(len(names))) + " |")
bl = R("baselines_cross_dataset.json")["common5"]
out.append("### TABLE_CROSS_BASE (all-attack F1 per target)")
out.append("| Target | " + " | ".join(NAMES[n] for n in bl["datasets"]) + " |\n| :--- |" + " :---: |" * len(names))
out.append("| All-attack F1 | " + " | ".join(f"{bl['all_attack'][0][j]:.3f}" for j in range(len(names))) + " |")
out.append("| Target attack rate | " + " | ".join(f"{bl['target_attack_rate'][n]:.3f}" for n in bl["datasets"]) + " |")

out.append("### TABLE_OVERLAP")
ov = R("overlap_analysis.json")
out.append("| Dataset | Common-5 test rows also in train | Stage 1 F1: all → non-overlapping | Attack recall: all → non-overlapping | Non-overlapping rows (benign / attack) |\n| :--- | :---: | :---: | :---: | :---: |")
for ds in ORDER:
    r = ov[f"{ds}_common5"]; a, n = r["all_rows"], r["non_overlapping_rows"]
    out.append(f"| {NAMES[ds]} | {100*r['overlap_fraction']:.1f}% | {a['stage1_f1']:.3f} → {n['stage1_f1']:.3f} | {a['attack_recall']:.3f} → {n['attack_recall']:.3f} | {n['n_benign']:,} / {n['n_attack']:,} |")

out.append("### TABLE_TABNET_AE")
tn, ae, mf = R("tabnet_unsw_native_results.json"), R("autoencoder_unsw_native_results.json"), R("matched_fpr_unsw_native.json")
xb = tn["xgboost_baseline"]
out.append("| Model (UNSW-NB15 native, test) | Accuracy | Precision | Recall | F1 | ROC-AUC | Test FPR |\n| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
cmx = lambda cm: cm[0][1] / sum(cm[0])
out.append(f"| XGBoost Stage 1 | {xb['accuracy']:.4f} | {xb['precision']:.4f} | {xb['recall']:.4f} | {xb['f1']:.4f} | {xb['roc_auc']:.4f} | {cmx(B['stage1_binary']['unsw-nb15_native']['confusion_matrix']):.4f} |")
out.append(f"| TabNet (threshold 0.3 chosen on validation) | {tn['accuracy']:.4f} | {tn['precision']:.4f} | {tn['recall']:.4f} | {tn['f1']:.4f} | {tn['roc_auc']:.4f} | {cmx(tn['confusion_matrix']):.4f} |")
out.append(f"| Autoencoder, validation-benign 95th percentile | {ae['accuracy']:.4f} | {ae['precision']:.4f} | {ae['recall']:.4f} | {ae['f1']:.4f} | {ae['roc_auc']:.4f} | {ae['fpr']:.4f} |")
o = ae["superseded_best_f1"]
out.append(f"| Autoencoder, best-F1 threshold (superseded) | {o['accuracy']:.4f} | {o['precision']:.4f} | {o['recall']:.4f} | {o['f1']:.4f} | {ae['roc_auc']:.4f} | {o['fpr']:.4f} |")
out.append("### TABLE_MATCHED")
fp = [str(f) for f in mf["fprs"]]
out.append("| Model | ROC-AUC | " + " | ".join(f"Recall @ {float(f):.0%} FPR" for f in fp) + " |\n| :--- | :---: |" + " :---: |" * len(fp))
for k, v in mf["models"].items():
    out.append(f"| {k} | {v['roc_auc']:.4f} | " + " | ".join(f"{v['recall_at_fpr'][f]:.4f}" for f in fp) + " |")
out.append("### TABLE_OR")
co = R("combined_or_unsw_native.json")
out.append("| Target FPR | Detector | Test FPR | Test recall | Test precision |\n| :--- | :--- | :---: | :---: | :---: |")
for f, r in co["targets"].items():
    for m, nm in (("xgboost_alone", "XGBoost alone"), ("autoencoder_alone", "Autoencoder alone"), ("xgboost_or_autoencoder", "XGBoost OR autoencoder")):
        x = r[m]; out.append(f"| {float(f):.0%} | {nm} | {x['fpr']:.4f} | {x['recall']:.4f} | {x['precision']:.4f} |")
print("\n".join(out))
