"""Assert the exact feature list every saved preprocessor feeds to the models (no id / label / BOM columns)."""

import re
from pathlib import Path

import pytest

from src.preprocessing.artifacts import load_preprocessor

ROOT = Path(__file__).resolve().parents[1]
PRE = ROOT / "data" / "preprocessors"
DATASETS = ["kdd99", "nsl-kdd", "unsw-nb15", "cic-ids2017", "cse-cic-ids2018", "uwf_zeekdata"]
COMMON7_DATASETS = ["unsw-nb15", "cic-ids2017", "cse-cic-ids2018", "uwf_zeekdata"]

_ONE_HOT = [
    "protocol_tcp", "protocol_udp", "protocol_icmp", "protocol_other",
    "service_http", "service_ftp", "service_smtp", "service_ssh", "service_dns", "service_telnet",
    "service_dhcp", "service_ntp", "service_snmp", "service_other",
]
COMMON5 = ["duration", "src_bytes", "dst_bytes"] + _ONE_HOT
COMMON7 = ["duration", "src_bytes", "dst_bytes", "src_packets", "dst_packets"] + _ONE_HOT

FORBIDDEN = re.compile(
    r"^(id|uid|flow_?id|label.*|attack_?cat.*|difficulty.*|.*timestamp.*|datetime|ts|.*(src|dst|source|dest)_?ip.*)$",
    re.IGNORECASE,
)


def _names(dataset: str, space: str) -> list[str]:
    return [str(n) for n in load_preprocessor(PRE / f"{dataset}_{space}_preprocessor.pkl").get_feature_names()]


@pytest.mark.parametrize("dataset", DATASETS)
def test_common5_feature_list_is_exact(dataset):
    assert _names(dataset, "common5") == COMMON5


@pytest.mark.parametrize("dataset", COMMON7_DATASETS)
def test_common7_feature_list_is_exact(dataset):
    assert _names(dataset, "common7") == COMMON7


@pytest.mark.parametrize("space", ["native", "common5", "common7"])
@pytest.mark.parametrize("dataset", DATASETS)
def test_no_identifier_label_or_bom_columns(dataset, space):
    if space == "common7" and dataset not in COMMON7_DATASETS:
        pytest.skip("Common-7 is incompatible with this dataset")
    names = _names(dataset, space)
    assert len(names) == len(set(names)), "duplicate feature names"
    bad = [n for n in names if FORBIDDEN.match(n) or not re.fullmatch(r"[\x20-\x7e]+", n) or n != n.strip()]
    assert not bad, f"{dataset}/{space} has identifier/label/non-ASCII/BOM feature(s): {bad}"


@pytest.mark.parametrize("dataset", DATASETS)
def test_processed_parquet_columns_match_preprocessor(dataset):
    """If the processed Parquet files exist locally (they are not tracked), their feature columns must match."""
    import pyarrow.parquet as pq

    for space in ("native", "common5"):
        path = ROOT / "data" / "processed" / f"{dataset}_{space}_train.parquet"
        if not path.exists():
            pytest.skip("processed Parquet not present")
        cols = [c for c in pq.read_schema(path).names if c not in ("label", "label_multiclass")]
        assert cols == _names(dataset, space)
