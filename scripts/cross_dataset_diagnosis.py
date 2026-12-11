"""Section (a): diagnosis of the cross-dataset Stage 1 results, XGBoost (saved source models) vs logistic regression.

For every ordered (source, target) pair, feature space Common-5 (6 datasets) and Common-7 (4 datasets), the source
model is trained on the source TRAIN split and scored on the target TEST split. Measured, per pair:
  * shift: KS statistic per numeric feature (source train vs target test, <=200k-row random samples) and PSI
    (10 source-quantile bins, eps 1e-4); mean/max over features;
  * categorical coverage: share of target rows with protocol == other / service == other (and the same share in the
    source), and share of target rows whose protocol or service category has < 0.01% of source-train rows
    ("unseen in source");
  * label mix: attack prevalence in source train and target test; total-variation distance between the two
    datasets' attack-category distributions (standardised category names are shared across datasets);
  * outcomes for XGBoost and logistic regression: F1, attack recall, FPR on target benign rows, and recall for each
    target attack class.
Logistic regression = log1p on duration/bytes/packets, standardise on source train, sqrt-balanced weights,
<=500k random source rows. Then rank correlations across pairs (correlational evidence only).
Output: results/cross_dataset_diagnosis.{json,md}
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, joblib
from scipy.stats import ks_2samp, spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.models import chunked  # noqa
from src.models.weights import class_weights_from_counts  # noqa

P = ROOT / "data" / "processed"
SETS = {"common5": ["cic-ids2017", "cse-cic-ids2018", "kdd99", "nsl-kdd", "unsw-nb15", "uwf_zeekdata"],
        "common7": ["cic-ids2017", "cse-cic-ids2018", "unsw-nb15", "uwf_zeekdata"]}
NUM = ["duration", "src_bytes", "dst_bytes", "src_packets", "dst_packets"]
rng = np.random.default_rng(0)


def read(ds, fs, split):
    path = P / f"{ds}_{fs}_{split}.parquet"
    feats = chunked.feature_names(path)
    df = pd.concat(list(chunked.iter_batches(path, feats + ["label", "label_multiclass"])), ignore_index=True)
    return df, feats


def sample(a, n=200_000):
    return a if len(a) <= n else a[rng.choice(len(a), n, replace=False)]


def psi(src, tgt, bins=10):
    edges = np.unique(np.quantile(src, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        edges = np.array([-np.inf, np.median(src), np.inf]) if np.ptp(src) > 0 else np.array([-np.inf, src[0], np.inf])
    edges = edges.copy(); edges[0], edges[-1] = -np.inf, np.inf
    p = np.histogram(src, edges)[0] / len(src) + 1e-4
    q = np.histogram(tgt, edges)[0] / len(tgt) + 1e-4
    return float(np.sum((q - p) * np.log(q / p)))


def category(df, prefix):
    cols = [c for c in df.columns if c.startswith(prefix)]
    M = df[cols].to_numpy()
    idx = M.argmax(1); none = M.max(1) == 0
    names = np.array([c[len(prefix):] for c in cols] + ["(none)"])
    idx = np.where(none, len(cols), idx)
    return names[idx]


def main():
    out = {}
    for fs, names in SETS.items():
        data = {d: read(d, fs, "test") for d in names}
        trn = {d: read(d, fs, "train") for d in names}
        feats = data[names[0]][1]
        numf = [f for f in feats if f in NUM]
        fi = [feats.index(f) for f in numf]
        # attack-category distribution per dataset (test split), shares among attack rows
        mix = {}
        for d in names:
            y = data[d][0]["label_multiclass"]; y = y[y != "BENIGN"]
            mix[d] = (y.value_counts(normalize=True)).to_dict()
        cats = sorted({c for m in mix.values() for c in m})
        pairs = []
        for s in names:
            dtr = trn[s][0]
            Xs_all = dtr[feats].to_numpy(np.float32)
            ys_all = dtr["label"].to_numpy().astype(int)
            sub = rng.choice(len(ys_all), min(500_000, len(ys_all)), replace=False)
            Z = Xs_all[sub].copy(); Z[:, fi] = np.log1p(np.clip(Z[:, fi], 0, None))
            sc = StandardScaler().fit(Z); ys = ys_all[sub]
            w = class_weights_from_counts(np.bincount(ys, minlength=2), "sqrt_balanced")[ys]
            lr = LogisticRegression(max_iter=200).fit(sc.transform(Z), ys, sample_weight=w)
            xgbm = joblib.load(ROOT / "models" / f"stage1_binary_{s}_{fs}.pkl")
            s_proto, s_serv = category(dtr, "protocol_"), category(dtr, "service_")
            s_proto_share = pd.Series(s_proto).value_counts(normalize=True)
            s_serv_share = pd.Series(s_serv).value_counts(normalize=True)
            for t in names:
                dte = data[t][0]
                Xt = dte[feats].to_numpy(np.float32); yt = dte["label"].to_numpy().astype(int); ym = dte["label_multiclass"].to_numpy().astype(str)
                Zt = Xt.copy(); Zt[:, fi] = np.log1p(np.clip(Zt[:, fi], 0, None))
                pred = {"xgboost": xgbm.predict(Xt).astype(int), "logistic_regression": lr.predict(sc.transform(Zt))}
                rec = {"source": s, "target": t, "same_dataset": s == t,
                       "attack_prevalence_source_train": float(ys_all.mean()), "attack_prevalence_target_test": float(yt.mean())}
                if s != t:
                    ks, ps = {}, {}
                    for f, i in zip(numf, fi):
                        a, b = sample(Xs_all[:, i]), sample(Xt[:, i])
                        ks[f] = float(ks_2samp(a, b).statistic); ps[f] = psi(a, b)
                    rec["ks"], rec["psi"] = ks, ps
                    rec["ks_mean"], rec["ks_max"] = float(np.mean(list(ks.values()))), float(max(ks.values()))
                    rec["psi_mean"] = float(np.mean(list(ps.values())))
                    t_proto, t_serv = category(dte, "protocol_"), category(dte, "service_")
                    rec["target_protocol_other_share"] = float((t_proto == "other").mean())
                    rec["target_service_other_share"] = float((t_serv == "other").mean())
                    rec["source_protocol_other_share"] = float(s_proto_share.get("other", 0.0))
                    rec["source_service_other_share"] = float(s_serv_share.get("other", 0.0))
                    rec["target_unseen_protocol_share"] = float(np.mean([s_proto_share.get(c, 0.0) < 1e-4 for c in t_proto]))
                    rec["target_unseen_service_share"] = float(np.mean([s_serv_share.get(c, 0.0) < 1e-4 for c in t_serv]))
                    ms, mt = mix[s], mix[t]
                    rec["attack_category_tv_distance"] = float(0.5 * sum(abs(ms.get(c, 0) - mt.get(c, 0)) for c in cats))
                for m, p in pred.items():
                    tn = int(((yt == 0) & (p == 0)).sum()); fp = int(((yt == 0) & (p == 1)).sum())
                    rec[m] = {"f1": float(f1_score(yt, p, zero_division=0)),
                              "attack_recall": float(((yt == 1) & (p == 1)).sum() / max((yt == 1).sum(), 1)),
                              "fpr": fp / max(fp + tn, 1),
                              "predicted_attack_rate": float(p.mean()),
                              "recall_by_class": {c: float((p[ym == c] == 1).mean()) for c in sorted(set(ym) - {"BENIGN"})},
                              "support_by_class": {c: int((ym == c).sum()) for c in sorted(set(ym) - {"BENIGN"})}}
                pairs.append(rec)
            print(fs, s, "done", flush=True)
        # correlations across off-diagonal pairs
        off = [p for p in pairs if not p["same_dataset"]]
        cors = {}
        for model in ("xgboost", "logistic_regression"):
            for outcome in ("f1", "attack_recall", "fpr"):
                for pred_name in ("ks_mean", "ks_max", "psi_mean", "target_service_other_share", "target_unseen_service_share",
                                  "attack_category_tv_distance"):
                    x = [p[pred_name] for p in off]; y = [p[model][outcome] for p in off]
                    r, pv = spearmanr(x, y)
                    cors[f"{model}:{outcome}~{pred_name}"] = {"rho": float(r), "p": float(pv), "n": len(off)}
        # target-prevalence effect (attack prevalence in target test) on outcomes
        for model in ("xgboost", "logistic_regression"):
            r, pv = spearmanr([p["attack_prevalence_target_test"] for p in off], [p[model]["f1"] for p in off])
            cors[f"{model}:f1~target_attack_prevalence"] = {"rho": float(r), "p": float(pv), "n": len(off)}
        out[fs] = {"datasets": names, "attack_category_mix_test": mix, "pairs": pairs, "correlations": cors}
    (ROOT / "results" / "cross_dataset_diagnosis.json").write_text(json.dumps(out, indent=1))
    write_md(out)


def write_md(out):
    L = ["# Cross-dataset diagnosis (Stage 1 binary; source model trained on source TRAIN, scored on target TEST)", "",
         "Columns per pair. Shift: mean KS over numeric features (max feature in brackets), mean PSI. Coverage: share of target rows with "
         "service = other (protocol = other); share of target rows whose service category has <0.01% of source-train rows. "
         "Outcomes: F1 / attack recall / FPR for XGBoost (X) and logistic regression (LR).", ""]
    for fs, r in out.items():
        L += [f"## {fs}", "", "### Attack-category mix (share of attack rows, test split)", ""]
        cats = sorted({c for m in r["attack_category_mix_test"].values() for c in m})
        L += ["| Dataset | " + " | ".join(cats) + " |", "|---|" + "---|" * len(cats)]
        for d, m in r["attack_category_mix_test"].items():
            L.append(f"| {d} | " + " | ".join(f"{100*m.get(c,0):.1f}" for c in cats) + " |")
        L += ["", "### Pairs", "", "| source → target | attack prev. src / tgt | KS mean (max feat) | PSI mean | tgt service=other (src) | tgt proto=other | unseen svc | cat. TV | X F1 / recall / FPR | LR F1 / recall / FPR |", "|---|---|---|---|---|---|---|---|---|---|"]
        for p in r["pairs"]:
            if p["same_dataset"]:
                continue
            mk = max(p["ks"], key=p["ks"].get)
            f = lambda m: f"{p[m]['f1']:.3f} / {p[m]['attack_recall']:.3f} / {p[m]['fpr']:.3f}"
            L.append(f"| {p['source']} → {p['target']} | {p['attack_prevalence_source_train']:.2f} / {p['attack_prevalence_target_test']:.2f} | "
                     f"{p['ks_mean']:.2f} ({mk} {p['ks'][mk]:.2f}) | {p['psi_mean']:.2f} | {100*p['target_service_other_share']:.0f}% ({100*p['source_service_other_share']:.0f}%) | "
                     f"{100*p['target_protocol_other_share']:.0f}% | {100*p['target_unseen_service_share']:.1f}% | {p['attack_category_tv_distance']:.2f} | {f('xgboost')} | {f('logistic_regression')} |")
        L += ["", "### Recall per target attack class (XGBoost / logistic regression)", "",
              "| source → target | class | support | XGBoost recall | LR recall |", "|---|---|---|---|---|"]
        for p in r["pairs"]:
            if p["same_dataset"]:
                continue
            for c, v in p["xgboost"]["recall_by_class"].items():
                L.append(f"| {p['source']} → {p['target']} | {c} | {p['xgboost']['support_by_class'][c]:,} | {v:.3f} | {p['logistic_regression']['recall_by_class'][c]:.3f} |")
        L += ["", "### Spearman correlations across off-diagonal pairs (correlational)", "", "| outcome ~ measure | rho | p | n |", "|---|---|---|---|"]
        for k, v in r["correlations"].items():
            L.append(f"| {k} | {v['rho']:+.2f} | {v['p']:.3g} | {v['n']} |")
        L.append("")
    (ROOT / "results" / "cross_dataset_diagnosis.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
