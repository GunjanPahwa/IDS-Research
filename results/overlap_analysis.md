# Train/test overlap (exact Common-5/Common-7 feature vector in train), fixed split, saved sqrt-balanced models

Cells: all test rows → rows NOT overlapping train. Flag: TOO SMALL = <1000 rows or <100 benign or <100 attack rows; macro-F1 unreliable = some attack class has <30 rows.

| Dataset | Space | % overlap (benign / attack) | label agrees w/ train | rows left (benign / attack) | attack recall (Stage 1) all → non-overlap | Stage1 F1 | Stage 1 FPR | Cascaded Macro-F1 | Unified Macro-F1 | Flag |
|---|---|---|---|---|---|---|---|---|---|---|
| kdd99 | common5 | 77.0 / 100.0 | 100.0% | 44,784 / 290 | 0.9995 → 0.9414 | 0.9997 → 0.9664 | 0.0005 → 0.0000 | 0.6623 → 0.7063 | 0.7721 → 0.6794 | macro-F1 unreliable (an attack class has <30 rows) |
| nsl-kdd | common5 | 30.5 / 64.7 | 89.5% | 6,752 / 4,530 | 0.7060 → 0.3616 | 0.8139 → 0.5257 | 0.0381 → 0.0095 | 0.3159 → 0.2647 | 0.3404 → 0.3356 | macro-F1 unreliable (an attack class has <30 rows) |
| unsw-nb15 | common5 | 23.1 / 61.0 | 94.9% | 28,450 / 17,672 | 0.9576 → 0.9043 | 0.9045 → 0.8095 | 0.1957 → 0.2049 | 0.5752 → 0.5372 | 0.5598 → 0.5187 |  |
| unsw-nb15 | common7 | 23.1 / 61.0 | 94.9% | 28,450 / 17,672 | 0.9571 → 0.9031 | 0.9080 → 0.8170 | 0.1851 → 0.1911 | 0.5823 → 0.5503 | 0.5640 → 0.5264 |  |
| uwf_zeekdata | common5 | 93.9 / 50.9 | 99.4% | 11,736 / 92,331 | 0.9956 → 0.9999 | 0.9961 → 0.9999 | 0.0034 → 0.0005 | 0.8552 → 0.9367 | 0.8525 → 0.9396 |  |
| uwf_zeekdata | common7 | 93.9 / 45.3 | 99.8% | 11,782 / 102,810 | 1.0000 → 1.0000 | 0.9988 → 0.9999 | 0.0025 → 0.0015 | 0.8958 → 0.9683 | 0.8955 → 0.9675 |  |
| cic-ids2017 | common5 | 39.1 / 43.2 | 98.3% | 276,919 / 63,377 | 0.9839 → 0.9843 | 0.9725 → 0.9835 | 0.0097 → 0.0040 | 0.7124 → 0.7296 | 0.7661 → 0.8029 | macro-F1 unreliable (an attack class has <30 rows) |
| cic-ids2017 | common7 | 38.5 / 42.3 | 98.8% | 279,589 / 64,379 | 0.9892 → 0.9908 | 0.9822 → 0.9907 | 0.0061 → 0.0022 | 0.8071 → 0.8148 | 0.7934 → 0.8219 | macro-F1 unreliable (an attack class has <30 rows) |
| cse-cic-ids2018 | common5 | 34.4 / 33.6 | 91.8% | 699,170 / 176,739 | 0.8978 → 0.9364 | 0.9098 → 0.9427 | 0.0189 → 0.0127 | 0.7453 → 0.8060 | 0.6926 → 0.7504 |  |
| cse-cic-ids2018 | common7 | 33.5 / 30.5 | 93.1% | 708,631 / 184,998 | 0.9054 → 0.9472 | 0.9339 → 0.9632 | 0.0084 → 0.0051 | 0.7642 → 0.8263 | 0.7162 → 0.7972 |  |
