"""Bounded-memory preprocessing for all six datasets.

Same method as scratch/run_full_preprocessing.py:
  - same train/test split (official files for NSL-KDD / UNSW-NB15; stratified 80/20, seed 42, over the
    whole dataset for KDD99 and UWF and per day-file for CIC-IDS2017 / CSE-CIC-IDS2018),
  - same 200k-row preprocessor fit sample (same stratification column and seed),
  - same NIDSPreprocessor and feature spaces.
Differences: raw data is only read in chunks (CSV chunksize / Parquet batches), and processed data is
written as zstd-compressed Parquet with float32 features plus ``label`` (binary, int8) and
``label_multiclass`` (string) columns.

Stages are checkpointed in ``<work_dir>/<key>/state.json`` so a crash can resume:
  split -> fit_<fs> -> transform_<fs> (one per feature space).

Usage: python -m src.preprocessing.chunked --dataset uwf_zeekdata
Run one dataset per process so the reported peak RAM is per dataset.
"""

from __future__ import annotations

import argparse
import json
import resource
import shutil
import sys
import time
from pathlib import Path
from typing import Iterator, Optional

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.preprocessing.artifacts import save_preprocessor  # noqa: E402
from src.preprocessing.mappings import COLUMN_MAPPINGS, get_dataset_family  # noqa: E402
from src.preprocessing.pipeline import Common7IncompatibleError, NIDSPreprocessor  # noqa: E402
from src.preprocessing.utils import clean_column_name  # noqa: E402

CHUNK_ROWS = 200_000
FIT_SAMPLE_ROWS = 200_000
SEED = 42
TEST_SIZE = 0.2
MIN_FREE_BYTES = 5 * 1024**3
COMPRESSION = "zstd"
FEATURE_SPACES = [("native", "within-dataset"), ("Common-5", "cross-dataset"), ("Common-7", "cross-dataset")]

# processed-file key -> (registry/preprocessor dataset name, headerless raw files)
DATASET_KEYS = {
    "kdd99": ("KDD99", True),
    "nsl-kdd": ("NSL-KDD", True),
    "unsw-nb15": ("UNSW-NB15", False),
    "cic-ids2017": ("CIC-IDS2017", False),
    "cse-cic-ids2018": ("CSE-CIC-IDS2018", False),
    "uwf_zeekdata": ("UWF ZeekData", False),
}

_TARGET_STD = {
    "duration", "protocol", "src_bytes", "dst_bytes", "service", "src_packets", "dst_packets",
    "label", "label_binary", "label_multiclass", "label_tactic", "label_technique", "label_cve",
    "dest_port", "difficulty_score", "id", "Timestamp",
}
_STRATIFY_CANDIDATES = {"label_binary", "label", "label_multiclass", "label_tactic"}
# The committed UWF and KDD99 preprocessors were fit on a train frame built as full_df.iloc[train_idx], i.e. in
# the shuffled order returned by train_test_split, so the fit-sample draw (a draw over positions) hit different rows than it
# would in file order. We keep file order on disk and remap positions to reproduce the same sample.
_SHUFFLED_TRAIN_ORDER = {"UWF ZeekData", "KDD99"}


# ─── helpers ─────────────────────────────────────────────────────────────────
def peak_rss_mb() -> float:
    """Peak resident set size of this process in MB (macOS reports bytes, Linux KB)."""
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss / 1024**2 if sys.platform == "darwin" else rss / 1024


def free_bytes(path: Path) -> int:
    return shutil.disk_usage(path).free


def check_disk(path: Path, need_bytes: int, what: str) -> None:
    free = free_bytes(path)
    if free - need_bytes < MIN_FREE_BYTES:
        raise RuntimeError(
            f"Stopping before {what}: free {free / 1024**3:.1f} GB, need ~{need_bytes / 1024**3:.1f} GB, "
            f"would leave < {MIN_FREE_BYTES / 1024**3:.0f} GB."
        )


def _atomic_replace(tmp: Path, final: Path) -> None:
    tmp.replace(final)


def _raw_names(headerless: bool, names) -> list[str]:
    return [str(c) for c in names] if headerless else [clean_column_name(c) for c in names]


# ─── raw sources (chunked) ───────────────────────────────────────────────────
def _csv_chunks(path: Path, headerless: bool) -> Iterator[pd.DataFrame]:
    reader = pd.read_csv(
        path, header=None if headerless else 0, chunksize=CHUNK_ROWS, encoding="latin-1", low_memory=False
    )
    for chunk in reader:
        chunk.columns = _raw_names(headerless, chunk.columns)
        yield chunk


def _parquet_chunks(path: Path) -> Iterator[pd.DataFrame]:
    for batch in pq.ParquetFile(path).iter_batches(batch_size=CHUNK_ROWS):
        df = batch.to_pandas()
        df.columns = [clean_column_name(c) for c in df.columns]
        yield df


def _chain(factories) -> Iterator[pd.DataFrame]:
    for f in factories:
        yield from f()


def iter_sources(key: str):
    """Return ('predefined', {split: chunk-iterator factory}) or ('grouped', [(labels, chunk factory)]).

    A "group" is one unit over which the stratified 80/20 split is computed, exactly as in
    scratch/run_full_preprocessing.py.
    """
    root = ROOT
    family = get_dataset_family(DATASET_KEYS[key][0])
    if family == "NSL-KDD":
        d = root / "NSL KDD"
        return "predefined", {
            "train": lambda: _csv_chunks(d / "KDDTrain+.txt", True),
            "test": lambda: _csv_chunks(d / "KDDTest+.txt", True),
        }
    if family == "UNSW-NB15":
        d = root / "NB15"
        return "predefined", {
            "train": lambda: _csv_chunks(d / "UNSW_NB15_training-set.csv", False),
            "test": lambda: _csv_chunks(d / "UNSW_NB15_testing-set.csv", False),
        }
    if family == "KDD99":
        path = root / "KDD99" / "kddcup.data"
        labels = pd.read_csv(path, header=None, usecols=[41], encoding="latin-1").iloc[:, 0].astype(str).str.strip()
        return "grouped", [(labels, lambda: _csv_chunks(path, True))]
    if family == "CIC-IDS2017":
        groups = []
        for path in sorted((root / "CIC2017" / "MachineLearningCVE").glob("*.csv")):
            cols = pd.read_csv(path, nrows=1, encoding="latin-1").columns
            label_col = [c for c in cols if "label" in c.lower()][0]
            labels = pd.read_csv(path, usecols=[label_col], encoding="latin-1")[label_col].astype(str).str.strip()
            groups.append((labels, lambda p=path: _csv_chunks(p, False)))
        return "grouped", groups
    if family == "CSE-CIC-IDS2018":
        groups = []
        for path in sorted((root / "CIC2018").glob("*.parquet")):
            labels = pd.Series(pq.read_table(path, columns=["Label"]).column("Label").to_pylist())
            groups.append((labels, lambda p=path: _parquet_chunks(p)))
        return "grouped", groups
    if family == "UWF ZeekData":
        files = sorted((root / "UWF ZeekData").glob("*.parquet"))
        labels = pd.concat(
            [pq.read_table(f, columns=["label_binary"]).to_pandas()["label_binary"] for f in files],
            ignore_index=True,
        ).astype(str)
        return "grouped", [(labels, lambda: _chain([lambda p=f: _parquet_chunks(p) for f in files]))]
    raise ValueError(f"Unknown dataset family: {family}")


def estimate_raw_bytes(key: str) -> int:
    family = get_dataset_family(DATASET_KEYS[key][0])
    paths = {
        "KDD99": [ROOT / "KDD99"], "NSL-KDD": [ROOT / "NSL KDD"], "UNSW-NB15": [ROOT / "NB15"],
        "CIC-IDS2017": [ROOT / "CIC2017"], "CSE-CIC-IDS2018": [ROOT / "CIC2018"],
        "UWF ZeekData": [ROOT / "UWF ZeekData"],
    }[family]
    return sum(f.stat().st_size for p in paths for f in p.rglob("*") if f.is_file())


# ─── chunk normalisation (stable Arrow schema across chunks/files) ───────────
def _kind(series: pd.Series) -> str:
    """"int" (integer dtype), "float" (other numeric) or "string". Integers must stay integers: the
    pipeline derives categories from str(value), e.g. CIC-2018 Protocol 6 -> "6" (not "6.0")."""
    if pd.api.types.is_bool_dtype(series):
        return "string"
    if pd.api.types.is_integer_dtype(series):
        return "int"
    return "float" if pd.api.types.is_numeric_dtype(series) else "string"


def normalise(df: pd.DataFrame, kinds: dict[str, str], stats: dict) -> pd.DataFrame:
    """Integer columns -> int64, other numeric -> float64 (coerce), everything else -> string (nulls kept)."""
    out = {}
    for col in kinds:
        s = df[col]
        if kinds[col] == "int":
            num = pd.to_numeric(s, errors="coerce")
            stats["coerced_cells"] += int((s.notna() & num.isna()).sum())
            out[col] = num.astype("Int64")  # raises (loudly) if a later chunk holds fractional values
        elif kinds[col] == "float":
            num = pd.to_numeric(s, errors="coerce").astype("float64")
            stats["coerced_cells"] += int((s.notna() & num.isna()).sum())
            out[col] = num
        else:
            obj = s.astype("object")
            out[col] = obj.where(obj.isna(), obj.astype(str))
    return pd.DataFrame(out)


def _to_table(df: pd.DataFrame, schema: pa.Schema) -> pa.Table:
    return pa.Table.from_pandas(df, schema=schema, preserve_index=False)


# ─── processor ───────────────────────────────────────────────────────────────
class ChunkedDatasetProcessor:
    def __init__(self, key: str, processed_dir: Path, preprocessors_dir: Path, work_dir: Path,
                 seed: int = SEED, bootstrap_train: bool = False, feature_spaces=None):
        """``seed`` drives the stratified split and the fit-sample draw (42 = the published split).
        ``bootstrap_train`` resamples the training rows with replacement (used for datasets that ship an
        official test set: NSL-KDD, UNSW-NB15). ``feature_spaces`` restricts the feature spaces built."""
        self.seed = seed
        self.bootstrap_train = bootstrap_train
        self.feature_spaces = feature_spaces or FEATURE_SPACES
        self.key = key
        self.dataset_name, self.headerless = DATASET_KEYS[key]
        self.processed_dir = Path(processed_dir)
        self.preprocessors_dir = Path(preprocessors_dir)
        self.work = Path(work_dir) / key
        for d in (self.processed_dir, self.preprocessors_dir, self.work):
            d.mkdir(parents=True, exist_ok=True)
        self.state_path = self.work / "state.json"
        self.state = json.loads(self.state_path.read_text()) if self.state_path.exists() else {"done": {}}
        self.raw_train = self.work / "raw_train.parquet"
        self.raw_test = self.work / "raw_test.parquet"
        self.mapping = COLUMN_MAPPINGS[get_dataset_family(self.dataset_name)]
        self.label_csv = str(ROOT / "data" / "label_mapping.csv")

    def _save_state(self) -> None:
        self.state_path.write_text(json.dumps(self.state, indent=2))

    def _done(self, stage: str) -> bool:
        return stage in self.state["done"]

    def _mark(self, stage: str, info: dict) -> None:
        self.state["done"][stage] = info
        self._save_state()

    # -- stage 1: split raw data into train/test intermediate parquet -----------
    def split_raw(self) -> None:
        if self._done("split") and self.raw_train.exists() and self.raw_test.exists():
            print("  [resume] split already done", flush=True)
            return
        t0 = time.time()
        mode, sources = iter_sources(self.key)
        stats = {"coerced_cells": 0}
        tmp_train, tmp_test = self.raw_train.with_suffix(".tmp"), self.raw_test.with_suffix(".tmp")
        writers: dict[str, Optional[pq.ParquetWriter]] = {"train": None, "test": None}
        kinds: Optional[dict[str, str]] = None
        schema: Optional[pa.Schema] = None
        counts = {"train": 0, "test": 0}

        def emit(split: str, df: pd.DataFrame):
            nonlocal kinds, schema
            if kinds is None:
                kinds = {c: _kind(df[c]) for c in df.columns}
                schema = pa.schema(
                    [(c, {"int": pa.int64(), "float": pa.float64()}.get(k, pa.string())) for c, k in kinds.items()]
                )
            if len(df) == 0:
                return
            if split not in writers or writers[split] is None:
                writers[split] = pq.ParquetWriter(tmp_train if split == "train" else tmp_test, schema, compression=COMPRESSION)
            writers[split].write_table(_to_table(normalise(df, kinds, stats), schema))
            counts[split] += len(df)

        if mode == "predefined":
            for split in ("train", "test"):
                for chunk in sources[split]():
                    emit(split, chunk)
        else:
            for gi, (labels, chunks) in enumerate(sources):
                idx = np.arange(len(labels))
                try:
                    tr_idx, te_idx = train_test_split(idx, test_size=TEST_SIZE, random_state=self.seed, stratify=labels)
                except ValueError:
                    tr_idx, te_idx = train_test_split(idx, test_size=TEST_SIZE, random_state=self.seed)
                is_train = np.zeros(len(labels), dtype=bool)
                is_train[tr_idx] = True
                if get_dataset_family(self.dataset_name) in _SHUFFLED_TRAIN_ORDER:
                    assert len(sources) == 1, "shuffled-order remap assumes a single split group"
                    # position in the original (shuffled) train frame -> position in our file-ordered file
                    np.save(self.work / "train_order.npy", np.searchsorted(np.sort(tr_idx), tr_idx))
                row = 0
                for chunk in chunks():
                    m = is_train[row: row + len(chunk)]
                    row += len(chunk)
                    emit("train", chunk[m])
                    emit("test", chunk[~m])
                assert row == len(labels), f"group {gi}: read {row} rows, labels have {len(labels)}"
                print(f"    group {gi + 1}/{len(sources)}: {len(labels):,} rows", flush=True)
        for w in writers.values():
            if w is not None:
                w.close()
        _atomic_replace(tmp_train, self.raw_train)
        _atomic_replace(tmp_test, self.raw_test)
        if self.bootstrap_train:
            # Same size, drawn with replacement (datasets with a fixed official test set). Small datasets only.
            tbl = pq.read_table(self.raw_train)
            idx = np.random.default_rng(self.seed).integers(0, tbl.num_rows, size=tbl.num_rows)
            tmp = self.raw_train.with_suffix(".tmp")
            pq.write_table(tbl.take(pa.array(idx)), tmp, compression=COMPRESSION)
            _atomic_replace(tmp, self.raw_train)
        self._mark("split", {"train_rows": counts["train"], "test_rows": counts["test"],
                             "coerced_cells": stats["coerced_cells"], "seconds": round(time.time() - t0, 1)})
        print(f"  [split] train={counts['train']:,} test={counts['test']:,} "
              f"coerced_cells={stats['coerced_cells']} ({time.time() - t0:.0f}s)", flush=True)

    # -- column selection --------------------------------------------------------
    def _schema_names(self) -> list[str]:
        return pq.read_schema(self.raw_train).names

    def required_columns(self, feature_space: str) -> Optional[list[str]]:
        """Raw columns needed for a feature space (None = all), mirroring get_required_columns()."""
        if feature_space == "native":
            return None
        names = set(self._schema_names())
        req = [raw for raw, std in self.mapping.items() if std in _TARGET_STD and str(raw) in names]
        return sorted({str(c) for c in req}, key=(lambda c: int(c)) if self.headerless else None)

    def _frame(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.headerless:
            df.columns = [int(c) for c in df.columns]
        return df

    def _stratify_column(self, feature_space: str) -> Optional[str]:
        """First column (in the frame order the old pipeline used) mapped to a label candidate."""
        if get_dataset_family(self.dataset_name) == "CIC-IDS2017":
            # The original pipeline read CIC-2017 headers with their leading space (' Label'), so its
            # label lookup missed and the fit sample was a plain random sample. Reproduced as-is.
            return None
        cols = self._schema_names() if feature_space == "native" else self.required_columns(feature_space)
        for c in cols:
            mapped = self.mapping.get(int(c) if self.headerless else c, self.mapping.get(c, c))
            if mapped in _STRATIFY_CANDIDATES:
                return c
        return None

    # -- stage 2: fit preprocessor on the fixed-size sample ----------------------
    def _fit_positions(self, n_train: int, feature_space: str) -> Optional[np.ndarray]:
        if n_train <= FIT_SAMPLE_ROWS:
            return None
        order_path = self.work / "train_order.npy"
        order = np.load(order_path) if order_path.exists() else None  # original position -> file position
        col = self._stratify_column(feature_space)
        pos = None
        if col is not None:
            y = pq.read_table(self.raw_train, columns=[col]).column(col).to_pandas().fillna("MISSING")
            if order is not None:
                y = y.iloc[order].reset_index(drop=True)
            counts = y.value_counts()
            if (counts >= 2).all() and len(counts) > 1:
                try:
                    _, pos = train_test_split(np.arange(n_train), test_size=FIT_SAMPLE_ROWS, random_state=self.seed, stratify=y)
                except Exception as e:  # noqa: BLE001 - same fallback as the original pipeline
                    print(f"    stratified fit sample failed ({e}); random sample", flush=True)
        if pos is None:
            pos = pd.Series(np.arange(n_train)).sample(n=FIT_SAMPLE_ROWS, random_state=self.seed).to_numpy()
        return order[pos] if order is not None else pos

    def _fit_sample(self, feature_space: str, columns: Optional[list[str]]) -> pd.DataFrame:
        n_train = self.state["done"]["split"]["train_rows"]
        pos = self._fit_positions(n_train, feature_space)
        pf = pq.ParquetFile(self.raw_train)
        parts, row = [], 0
        wanted = None if pos is None else np.sort(pos)
        for batch in pf.iter_batches(batch_size=CHUNK_ROWS, columns=columns):
            df = batch.to_pandas()
            if wanted is None:
                parts.append(df)
            else:
                lo, hi = row, row + len(df)
                sel = wanted[(wanted >= lo) & (wanted < hi)] - lo
                if len(sel):
                    parts.append(df.iloc[sel])
            row += len(df)
        return self._frame(pd.concat(parts, ignore_index=True))

    def fit(self, feature_space: str, mode: str, key: str) -> None:
        stage = f"fit_{feature_space}"
        pkl = self.preprocessors_dir / f"{key}_preprocessor.pkl"
        if self._done(stage) and pkl.exists():
            print(f"  [resume] {stage} already done", flush=True)
            return
        t0 = time.time()
        cols = self.required_columns(feature_space)
        sample = self._fit_sample(feature_space, cols)
        pre = NIDSPreprocessor(
            dataset_name=self.dataset_name, preprocessing_mode=mode, feature_space=feature_space,
            label_mapping_csv=self.label_csv,
        )
        pre.fit(sample)
        save_preprocessor(pre, pkl)
        self._mark(stage, {"fit_rows": len(sample), "seconds": round(time.time() - t0, 1)})
        print(f"  [fit {feature_space}] sample={len(sample):,} rows ({time.time() - t0:.0f}s)", flush=True)

    # -- stage 3: transform both splits into processed parquet -------------------
    def transform(self, feature_space: str, key: str) -> dict:
        stage = f"transform_{feature_space}"
        train_out = self.processed_dir / f"{key}_train.parquet"
        test_out = self.processed_dir / f"{key}_test.parquet"
        if self._done(stage) and train_out.exists() and test_out.exists():
            print(f"  [resume] {stage} already done", flush=True)
            return self.state["done"][stage]
        t0 = time.time()
        from src.preprocessing.artifacts import load_preprocessor
        pre = load_preprocessor(self.preprocessors_dir / f"{key}_preprocessor.pkl")
        names = [str(n) for n in pre.get_feature_names()]
        schema = pa.schema(
            [(n, pa.float32()) for n in names] + [("label", pa.int8()), ("label_multiclass", pa.string())]
        )
        cols = self.required_columns(feature_space)
        info: dict = {"feature_names": names}
        for split, src, dst in (("train", self.raw_train, train_out), ("test", self.raw_test, test_out)):
            tmp = dst.with_suffix(".tmp")
            writer = pq.ParquetWriter(tmp, schema, compression=COMPRESSION)
            raw_rows = kept = 0
            bin_counts: dict[str, int] = {}
            mul_counts: dict[str, int] = {}
            for batch in pq.ParquetFile(src).iter_batches(batch_size=CHUNK_ROWS, columns=cols):
                df = self._frame(batch.to_pandas())
                raw_rows += len(df)
                X, y_bin, y_mul = pre.transform(df)
                assert np.isfinite(X).all(), "NaN/Inf in processed features"
                kept += len(X)
                for v, c in zip(*np.unique(y_bin.astype(int), return_counts=True)):
                    bin_counts[str(v)] = bin_counts.get(str(v), 0) + int(c)
                for v, c in zip(*np.unique(y_mul.astype(str), return_counts=True)):
                    mul_counts[str(v)] = mul_counts.get(str(v), 0) + int(c)
                cols_out = [pa.array(X[:, i].astype(np.float32)) for i in range(X.shape[1])]
                cols_out += [pa.array(y_bin.astype(np.int8)), pa.array(y_mul.astype(str), type=pa.string())]
                writer.write_table(pa.Table.from_arrays(cols_out, schema=schema))
            writer.close()
            _atomic_replace(tmp, dst)
            info[split] = {"raw_rows": raw_rows, "rows": kept, "binary": bin_counts, "multiclass": mul_counts}
        info["seconds"] = round(time.time() - t0, 1)
        self._mark(stage, info)
        print(f"  [transform {feature_space}] train={info['train']['rows']:,} test={info['test']['rows']:,} "
              f"features={len(names)} ({info['seconds']:.0f}s)", flush=True)
        return info

    # -- driver ------------------------------------------------------------------
    def run(self, keep_raw: bool = False) -> dict:
        t0 = time.time()
        raw_bytes = estimate_raw_bytes(self.key)
        # intermediate parquet ~ raw size; processed float32 parquet ~ rows x features x 4 B x ~0.6.
        check_disk(self.work, int(raw_bytes * 1.2 + raw_bytes * 2.0), f"{self.key} processing")
        self.split_raw()
        results = {}
        n_train = self.state["done"]["split"]["train_rows"]
        for fs, mode in self.feature_spaces:
            key = f"{self.key}_{fs.lower().replace('-', '')}"
            print(f"\n  Feature space: {fs}", flush=True)
            try:
                check_disk(self.processed_dir, int(n_train * 1.25 * 100 * 4 * 0.6), f"{key} transform")
                self.fit(fs, mode, key)
                results[fs] = self.transform(fs, key)
            except Common7IncompatibleError as e:
                results[fs] = {"status": "INCOMPATIBLE", "reason": str(e)}
                print(f"    [INCOMPATIBLE] {e}", flush=True)
        if not keep_raw:
            for p in (self.raw_train, self.raw_test):
                p.unlink(missing_ok=True)
        summary = {
            "dataset": self.dataset_name, "seconds": round(time.time() - t0, 1),
            "peak_rss_mb": round(peak_rss_mb(), 1), "free_disk_gb": round(free_bytes(self.processed_dir) / 1024**3, 1),
        }
        (self.work / "summary.json").write_text(json.dumps({**summary, "feature_spaces": results}, indent=2))
        return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Chunked preprocessing for one dataset.")
    parser.add_argument("--dataset", required=True, choices=list(DATASET_KEYS))
    parser.add_argument("--processed-dir", default=str(ROOT / "data" / "processed"))
    parser.add_argument("--preprocessors-dir", default=str(ROOT / "data" / "preprocessors"))
    parser.add_argument("--work-dir", default=str(ROOT / "data" / "processed" / "_work"))
    parser.add_argument("--keep-raw", action="store_true", help="keep the intermediate raw split parquet")
    args = parser.parse_args()
    proc = ChunkedDatasetProcessor(args.dataset, args.processed_dir, args.preprocessors_dir, args.work_dir)
    summary = proc.run(keep_raw=args.keep_raw)
    print(f"\n{args.dataset}: {summary['seconds']}s | peak RAM {summary['peak_rss_mb']} MB | "
          f"free disk {summary['free_disk_gb']} GB", flush=True)


if __name__ == "__main__":
    main()
