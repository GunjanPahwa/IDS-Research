# Near-duplicate train/test analysis (fixed split, saved sqrt-balanced models)

Rule: protocol/service exact; duration (ms), bytes (and packets for Common-7) binned as floor(B*log2(1+x)); a test row is a near-duplicate if its binned vector occurs in train. exact ⊂ near16 (B=16) ⊂ near4 (B=4). Cells: all test rows → rows that are NOT duplicates under the rule.

Flag: TOO SMALL = <1000 rows or <100 benign or <100 attack rows; macro-F1 unreliable = some attack class has <30 rows.

| Dataset | Space | Rule | % test rows dup (benign / attack) | rows left (benign / attack) | attack recall (Stage 1) | Stage 1 F1 | Stage 1 FPR | Cascaded Macro-F1 | Unified Macro-F1 | attack classes left | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| kdd99 | common5 | exact | 95.4 (77.0 / 100.0) | 44,784 / 290 | 0.9995 → 0.9414 | 0.9997 → 0.9664 | 0.0005 → 0.0000 | 0.6623 → 0.7063 | 0.7721 → 0.6794 | 7 | macro-F1 unreliable (an attack class has <30 rows) |
| kdd99 | common5 | near16 | 99.8 (98.8 / 100.0) | 2,239 / 55 | 0.9995 → 0.7273 | 0.9997 → 0.8247 | 0.0005 → 0.0009 | 0.6623 → 0.6632 | 0.7721 → 0.6534 | 7 | TOO SMALL (<1000 rows or <100 of a class) |
| kdd99 | common5 | near4 | 99.9 (99.6 / 100.0) | 740 / 40 | 0.9995 → 0.6500 | 0.9997 → 0.7647 | 0.0005 → 0.0027 | 0.6623 → 0.6405 | 0.7721 → 0.6404 | 7 | TOO SMALL (<1000 rows or <100 of a class) |
| nsl-kdd | common5 | exact | 50.0 (30.5 / 64.7) | 6,752 / 4,530 | 0.7060 → 0.3616 | 0.8139 → 0.5257 | 0.0381 → 0.0095 | 0.3159 → 0.2647 | 0.3404 → 0.3356 | 8 | macro-F1 unreliable (an attack class has <30 rows) |
| nsl-kdd | common5 | near16 | 77.8 (92.2 / 66.8) | 756 / 4,255 | 0.7060 → 0.3328 | 0.8139 → 0.4945 | 0.0381 → 0.0741 | 0.3159 → 0.1940 | 0.3404 → 0.2693 | 8 | macro-F1 unreliable (an attack class has <30 rows) |
| nsl-kdd | common5 | near4 | 81.5 (96.2 / 70.4) | 366 / 3,796 | 0.7060 → 0.3496 | 0.8139 → 0.5138 | 0.0381 → 0.1148 | 0.3159 → 0.1799 | 0.3404 → 0.2562 | 8 | macro-F1 unreliable (an attack class has <30 rows) |
| unsw-nb15 | common5 | exact | 44.0 (23.1 / 61.0) | 28,450 / 17,672 | 0.9576 → 0.9043 | 0.9045 → 0.8095 | 0.1957 → 0.2049 | 0.5752 → 0.5372 | 0.5598 → 0.5187 | 6 |  |
| unsw-nb15 | common5 | near16 | 81.8 (80.7 / 82.7) | 7,130 / 7,840 | 0.9576 → 0.9635 | 0.9045 → 0.8863 | 0.1957 → 0.2318 | 0.5752 → 0.4673 | 0.5598 → 0.4817 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
| unsw-nb15 | common5 | near4 | 93.3 (92.0 / 94.4) | 2,966 / 2,527 | 0.9576 → 0.9561 | 0.9045 → 0.9003 | 0.1957 → 0.1430 | 0.5752 → 0.4060 | 0.5598 → 0.4023 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
| unsw-nb15 | common7 | exact | 44.0 (23.1 / 61.0) | 28,450 / 17,672 | 0.9571 → 0.9031 | 0.9080 → 0.8170 | 0.1851 → 0.1911 | 0.5823 → 0.5503 | 0.5640 → 0.5264 | 6 |  |
| unsw-nb15 | common7 | near16 | 80.6 (79.2 / 81.8) | 7,680 / 8,260 | 0.9571 → 0.9593 | 0.9080 → 0.8937 | 0.1851 → 0.2018 | 0.5823 → 0.4967 | 0.5640 → 0.4973 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
| unsw-nb15 | common7 | near4 | 91.0 (88.7 / 92.8) | 4,164 / 3,278 | 0.9571 → 0.9561 | 0.9080 → 0.9152 | 0.1851 → 0.1049 | 0.5823 → 0.4428 | 0.5640 → 0.4363 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
| uwf_zeekdata | common5 | exact | 72.6 (93.9 / 50.9) | 11,736 / 92,331 | 0.9956 → 0.9999 | 0.9961 → 0.9999 | 0.0034 → 0.0005 | 0.8552 → 0.9367 | 0.8525 → 0.9396 | 4 |  |
| uwf_zeekdata | common5 | near16 | 99.9 (99.9 / 100.0) | 151 / 85 | 0.9956 → 1.0000 | 0.9961 → 1.0000 | 0.0034 → 0.0000 | 0.8552 → 0.9434 | 0.8525 → 0.9446 | 4 | TOO SMALL (<1000 rows or <100 of a class) |
| uwf_zeekdata | common5 | near4 | 100.0 (100.0 / 100.0) | 21 / 23 | 0.9956 → 1.0000 | 0.9961 → 1.0000 | 0.0034 → 0.0000 | 0.8552 → 0.8733 | 0.8525 → 0.8782 | 4 | TOO SMALL (<1000 rows or <100 of a class) |
| uwf_zeekdata | common7 | exact | 69.8 (93.9 / 45.3) | 11,782 / 102,810 | 1.0000 → 1.0000 | 0.9988 → 0.9999 | 0.0025 → 0.0015 | 0.8958 → 0.9683 | 0.8955 → 0.9675 | 4 |  |
| uwf_zeekdata | common7 | near16 | 99.8 (99.9 / 99.7) | 159 / 555 | 1.0000 → 0.9982 | 0.9988 → 0.9991 | 0.0025 → 0.0000 | 0.8958 → 0.9472 | 0.8955 → 0.9626 | 4 | TOO SMALL (<1000 rows or <100 of a class) |
| uwf_zeekdata | common7 | near4 | 100.0 (100.0 / 100.0) | 22 / 67 | 1.0000 → 0.9851 | 0.9988 → 0.9925 | 0.0025 → 0.0000 | 0.8958 → 0.8792 | 0.8955 → 0.9090 | 4 | TOO SMALL (<1000 rows or <100 of a class) |
| cic-ids2017 | common5 | exact | 39.9 (39.1 / 43.2) | 276,919 / 63,377 | 0.9839 → 0.9843 | 0.9725 → 0.9835 | 0.0097 → 0.0040 | 0.7124 → 0.7296 | 0.7661 → 0.8029 | 8 | macro-F1 unreliable (an attack class has <30 rows) |
| cic-ids2017 | common5 | near16 | 93.3 (91.7 / 99.7) | 37,781 / 368 | 0.9839 → 0.8451 | 0.9725 → 0.8327 | 0.0097 → 0.0018 | 0.7124 → 0.6420 | 0.7661 → 0.7525 | 7 | macro-F1 unreliable (an attack class has <30 rows) |
| cic-ids2017 | common5 | near4 | 99.3 (99.2 / 100.0) | 3,653 / 48 | 0.9839 → 0.6250 | 0.9725 → 0.6522 | 0.0097 → 0.0038 | 0.7124 → 0.6585 | 0.7661 → 0.6948 | 6 | TOO SMALL (<1000 rows or <100 of a class) |
| cic-ids2017 | common7 | exact | 39.2 (38.5 / 42.3) | 279,589 / 64,379 | 0.9892 → 0.9908 | 0.9822 → 0.9907 | 0.0061 → 0.0022 | 0.8071 → 0.8148 | 0.7934 → 0.8219 | 8 | macro-F1 unreliable (an attack class has <30 rows) |
| cic-ids2017 | common7 | near16 | 88.6 (86.1 / 98.7) | 63,023 / 1,479 | 0.9892 → 0.9750 | 0.9822 → 0.9697 | 0.0061 → 0.0008 | 0.8071 → 0.8048 | 0.7934 → 0.8723 | 8 | macro-F1 unreliable (an attack class has <30 rows) |
| cic-ids2017 | common7 | near4 | 96.9 (96.2 / 99.7) | 17,150 / 296 | 0.9892 → 0.9324 | 0.9822 → 0.9185 | 0.0061 → 0.0017 | 0.8071 → 0.7009 | 0.7934 → 0.7433 | 7 | macro-F1 unreliable (an attack class has <30 rows) |
| cse-cic-ids2018 | common5 | exact | 34.2 (34.4 / 33.6) | 699,170 / 176,739 | 0.8978 → 0.9364 | 0.9098 → 0.9427 | 0.0189 → 0.0127 | 0.7453 → 0.8060 | 0.6926 → 0.7504 | 6 |  |
| cse-cic-ids2018 | common5 | near16 | 98.5 (98.2 / 99.6) | 19,411 / 1,008 | 0.8978 → 0.5526 | 0.9098 → 0.6727 | 0.0189 → 0.0047 | 0.7453 → 0.6890 | 0.6926 → 0.7226 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
| cse-cic-ids2018 | common5 | near4 | 99.8 (99.8 / 100.0) | 2,170 / 103 | 0.8978 → 0.4951 | 0.9098 → 0.5730 | 0.0189 → 0.0111 | 0.7453 → 0.7458 | 0.6926 → 0.6346 | 4 | macro-F1 unreliable (an attack class has <30 rows) |
| cse-cic-ids2018 | common7 | exact | 32.9 (33.5 / 30.5) | 708,631 / 184,998 | 0.9054 → 0.9472 | 0.9339 → 0.9632 | 0.0084 → 0.0051 | 0.7642 → 0.8263 | 0.7162 → 0.7972 | 6 |  |
| cse-cic-ids2018 | common7 | near16 | 97.0 (96.4 / 99.4) | 38,697 / 1,691 | 0.9054 → 0.5003 | 0.9339 → 0.6458 | 0.0084 → 0.0021 | 0.7642 → 0.7674 | 0.7162 → 0.7786 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
| cse-cic-ids2018 | common7 | near4 | 99.3 (99.2 / 99.9) | 9,006 / 352 | 0.9054 → 0.3835 | 0.9339 → 0.5066 | 0.0084 → 0.0051 | 0.7642 → 0.6740 | 0.7162 → 0.6827 | 6 | macro-F1 unreliable (an attack class has <30 rows) |
