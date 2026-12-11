"""Full label-mapping table per dataset: original label, mapped category, confidence, train / test counts.

Counts are of RAW rows on the published fixed split (seed 42; official split for NSL-KDD and UNSW-NB15),
obtained by re-running the chunked split into a temporary directory and applying the repo's own label code
(`_standardize_columns` + `_extract_labels`) to every row. Rows the label code drops (e.g. UWF "Duplicate")
are listed as `dropped`. For UWF the original label is `label_tactic` (falling back to `MITRE-<technique>`).
Output: results/label_mapping_table.{csv,md}
"""
from __future__ import annotations
import shutil, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.preprocessing.chunked import ChunkedDatasetProcessor, DATASET_KEYS, CHUNK_ROWS  # noqa
from src.preprocessing.artifacts import load_preprocessor  # noqa
from src.preprocessing.labels import apply_label_aliases, get_dataset_family  # noqa


def count(proc, pre, path):
    mc = ("label_multiclass" if False else None)
    acc = {}
    for b in pq.ParquetFile(path).iter_batches(batch_size=CHUNK_ROWS):
        df = proc._frame(b.to_pandas())
        std = pre._standardize_columns(df)
        # pick the same multiclass column the pipeline uses
        if "label_multiclass" in std.columns: col = "label_multiclass"
        elif proc.dataset_name.startswith("UWF") and "label_tactic" in std.columns: col = "label_tactic"
        else: col = "label"
        y, keep = pre.multiclass_processor.process_dataframe(std, proc.dataset_name, multiclass_col=col)
        orig = std[col].astype(str).str.strip()
        if proc.dataset_name.startswith("UWF"):
            tech = std.get("label_technique")
            if tech is not None:
                bad = orig.isin(["nan", "None", ""]) | std[col].isna()
                orig = orig.where(~bad, "MITRE-" + tech.astype(str).str.strip())
        t = pd.DataFrame({"o": orig.to_numpy(), "m": np.where(keep, y, "(dropped)")}).groupby(["o", "m"]).size()
        for k, v in t.items():
            acc[k] = acc.get(k, 0) + int(v)
    return acc


def main():
    rows = []
    csv = pd.read_csv(ROOT / "data" / "label_mapping.csv")
    for key, (name, _) in DATASET_KEYS.items():
        tmp = Path(tempfile.mkdtemp(dir=ROOT / "data" / "processed" / "_work"))
        try:
            proc = ChunkedDatasetProcessor(key, tmp / "p", tmp / "pre", tmp / "w", bootstrap_train=False, feature_spaces=[("Common-5", "cross-dataset")])
            proc.split_raw()
            pre = load_preprocessor(ROOT / "data" / "preprocessors" / f"{key}_common5_preprocessor.pkl")
            tr, te = count(proc, pre, proc.raw_train), count(proc, pre, proc.raw_test)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        fam = get_dataset_family(name)
        cm = csv[csv.dataset.map(get_dataset_family) == fam]
        lookup = {apply_label_aliases(fam, r.original_label): r for r in cm.itertuples()}
        for k in sorted(set(tr) | set(te)):
            o, m = k
            r = lookup.get(apply_label_aliases(fam, o))
            rows.append({"dataset": name, "original_label": o, "mapped_category": m,
                         "confidence": r.mapping_confidence if r is not None else ("(not in CSV; rule-based benign)" if m == "BENIGN" else "(not in CSV)"),
                         "train_count": tr.get(k, 0), "test_count": te.get(k, 0),
                         "reason": r.reason if r is not None else ""})
        seen = {apply_label_aliases(fam, k[0]) for k in set(tr) | set(te)}
        for lab, r in lookup.items():
            if lab not in seen:
                rows.append({"dataset": name, "original_label": r.original_label, "mapped_category": r.standardized_label,
                             "confidence": r.mapping_confidence, "train_count": 0, "test_count": 0, "reason": r.reason + " [absent from this split]"})
        print(name, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "label_mapping_table.csv", index=False)
    L = ["# Label mapping per dataset (raw-row counts on the published fixed split)", ""]
    for ds, g in df.groupby("dataset", sort=False):
        L += [f"## {ds}", "", "| Original label | Mapped category | Confidence | Train | Test |", "|---|---|---|---|---|"]
        for r in g.sort_values(["mapped_category", "original_label"]).itertuples():
            L.append(f"| {r.original_label} | {r.mapped_category} | {r.confidence} | {r.train_count:,} | {r.test_count:,} |")
        L.append("")
    (ROOT / "results" / "label_mapping_table.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
