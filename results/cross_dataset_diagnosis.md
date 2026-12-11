# Cross-dataset diagnosis (Stage 1 binary; source model trained on source TRAIN, scored on target TEST)

Columns per pair. Shift: mean KS over numeric features (max feature in brackets), mean PSI. Coverage: share of target rows with service = other (protocol = other); share of target rows whose service category has <0.01% of source-train rows. Outcomes: F1 / attack recall / FPR for XGBoost (X) and logistic regression (LR).

## common5

### Attack-category mix (share of attack rows, test split)

| Dataset | Botnet | Brute Force | Credential/Access Attack | DDoS | DoS | Exploitation | Infiltration | Other | Privilege Escalation | Probe/Reconnaissance | Web Attack |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cic-ids2017 | 0.4 | 2.8 | 0.0 | 23.0 | 45.3 | 0.0 | 0.0 | 0.0 | 0.0 | 28.5 | 0.1 |
| cse-cic-ids2018 | 10.9 | 7.1 | 0.0 | 58.3 | 14.8 | 0.0 | 8.9 | 0.0 | 0.0 | 0.0 | 0.1 |
| kdd99 | 0.0 | 0.0 | 0.0 | 0.0 | 98.9 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 0.0 |
| nsl-kdd | 0.0 | 12.2 | 1.7 | 0.0 | 58.1 | 0.4 | 0.0 | 8.4 | 0.4 | 18.9 | 0.0 |
| unsw-nb15 | 0.1 | 0.0 | 0.0 | 0.0 | 9.0 | 25.4 | 1.3 | 55.0 | 0.0 | 9.2 | 0.0 |
| uwf_zeekdata | 0.0 | 0.0 | 92.6 | 0.0 | 0.0 | 0.0 | 0.5 | 0.7 | 0.0 | 6.2 | 0.0 |

### Pairs

| source → target | attack prev. src / tgt | KS mean (max feat) | PSI mean | tgt service=other (src) | tgt proto=other | unseen svc | cat. TV | X F1 / recall / FPR | LR F1 / recall / FPR |
|---|---|---|---|---|---|---|---|---|---|
| cic-ids2017 → cse-cic-ids2018 | 0.20 / 0.20 | 0.24 (duration 0.32) | 0.87 | 100% (24%) | 1% | 0.0% | 0.59 | 0.007 / 0.004 / 0.019 | 0.487 / 0.450 / 0.099 |
| cic-ids2017 → kdd99 | 0.20 / 0.80 | 0.67 (duration 0.97) | 3.69 | 85% (24%) | 0% | 2.1% | 0.54 | 0.002 / 0.001 / 0.272 | 0.004 / 0.002 / 0.092 |
| cic-ids2017 → nsl-kdd | 0.20 / 0.57 | 0.41 (duration 0.84) | 2.68 | 51% (24%) | 0% | 11.4% | 0.33 | 0.093 / 0.058 / 0.251 | 0.319 / 0.198 / 0.060 |
| cic-ids2017 → unsw-nb15 | 0.20 / 0.55 | 0.40 (src_bytes 0.66) | 2.98 | 60% (24%) | 12% | 2.3% | 0.82 | 0.001 / 0.000 / 0.000 | 0.014 / 0.007 / 0.006 |
| cic-ids2017 → uwf_zeekdata | 0.20 / 0.50 | 0.34 (duration 0.35) | 1.93 | 53% (24%) | 0% | 0.0% | 0.94 | 0.000 / 0.000 / 0.001 | 0.000 / 0.000 / 0.034 |
| cse-cic-ids2018 → cic-ids2017 | 0.20 / 0.20 | 0.24 (duration 0.32) | 0.73 | 24% (100%) | 0% | 75.8% | 0.59 | 0.048 / 0.029 / 0.044 | 0.478 / 0.591 / 0.217 |
| cse-cic-ids2018 → kdd99 | 0.20 / 0.80 | 0.62 (duration 0.98) | 2.90 | 85% (100%) | 0% | 14.9% | 0.85 | 0.005 / 0.003 / 0.083 | 0.399 / 0.280 / 0.486 |
| cse-cic-ids2018 → nsl-kdd | 0.20 / 0.57 | 0.45 (duration 0.84) | 2.03 | 51% (100%) | 0% | 49.4% | 0.78 | 0.030 / 0.016 / 0.094 | 0.595 / 0.587 / 0.510 |
| cse-cic-ids2018 → unsw-nb15 | 0.20 / 0.55 | 0.35 (src_bytes 0.47) | 1.72 | 60% (100%) | 12% | 40.5% | 0.90 | 0.022 / 0.011 / 0.009 | 0.070 / 0.037 / 0.024 |
| cse-cic-ids2018 → uwf_zeekdata | 0.20 / 0.50 | 0.35 (dst_bytes 0.44) | 1.70 | 53% (100%) | 0% | 47.3% | 0.99 | 0.035 / 0.019 / 0.034 | 0.734 / 0.620 / 0.068 |
| kdd99 → cic-ids2017 | 0.80 / 0.20 | 0.67 (duration 0.97) | 0.47 | 24% (85%) | 0% | 35.0% | 0.54 | 0.010 / 0.007 / 0.106 | 0.283 / 0.296 / 0.195 |
| kdd99 → cse-cic-ids2018 | 0.80 / 0.20 | 0.62 (duration 0.98) | 0.30 | 100% (85%) | 1% | 0.0% | 0.85 | 0.357 / 0.363 / 0.168 | 0.332 / 0.371 / 0.217 |
| kdd99 → nsl-kdd | 0.80 / 0.57 | 0.34 (src_bytes 0.47) | 0.45 | 51% (85%) | 0% | 0.0% | 0.41 | 0.813 / 0.704 / 0.037 | 0.786 / 0.657 / 0.020 |
| kdd99 → unsw-nb15 | 0.80 / 0.55 | 0.55 (duration 0.96) | 0.21 | 60% (85%) | 12% | 26.0% | 0.90 | 0.085 / 0.046 / 0.052 | 0.299 / 0.184 / 0.058 |
| kdd99 → uwf_zeekdata | 0.80 / 0.50 | 0.67 (duration 0.98) | 0.62 | 53% (85%) | 0% | 46.8% | 0.99 | 0.103 / 0.059 / 0.084 | 0.104 / 0.059 / 0.070 |
| nsl-kdd → cic-ids2017 | 0.47 / 0.20 | 0.49 (duration 0.92) | 0.50 | 24% (59%) | 0% | 35.0% | 0.33 | 0.167 / 0.147 / 0.149 | 0.282 / 0.305 / 0.211 |
| nsl-kdd → cse-cic-ids2018 | 0.47 / 0.20 | 0.49 (duration 0.92) | 0.45 | 100% (59%) | 1% | 0.0% | 0.78 | 0.377 / 0.358 / 0.135 | 0.331 / 0.372 / 0.219 |
| nsl-kdd → kdd99 | 0.47 / 0.80 | 0.27 (src_bytes 0.48) | 0.46 | 85% (59%) | 0% | 0.0% | 0.41 | 1.000 / 1.000 / 0.001 | 0.995 / 0.999 / 0.031 |
| nsl-kdd → unsw-nb15 | 0.47 / 0.55 | 0.54 (duration 0.91) | 1.65 | 60% (59%) | 12% | 26.0% | 0.73 | 0.076 / 0.040 / 0.027 | 0.012 / 0.006 / 0.063 |
| nsl-kdd → uwf_zeekdata | 0.47 / 0.50 | 0.58 (duration 0.92) | 1.24 | 53% (59%) | 0% | 46.8% | 0.91 | 0.103 / 0.059 / 0.081 | 0.104 / 0.059 / 0.070 |
| unsw-nb15 → cic-ids2017 | 0.68 / 0.20 | 0.43 (src_bytes 0.67) | 1.38 | 24% (57%) | 0% | 1.2% | 0.82 | 0.220 / 0.431 / 0.610 | 0.420 / 0.858 / 0.547 |
| unsw-nb15 → cse-cic-ids2018 | 0.68 / 0.20 | 0.38 (src_bytes 0.48) | 1.72 | 100% (57%) | 1% | 0.0% | 0.90 | 0.227 / 0.401 / 0.531 | 0.251 / 0.456 / 0.543 |
| unsw-nb15 → kdd99 | 0.68 / 0.80 | 0.54 (duration 0.96) | 4.14 | 85% (57%) | 0% | 0.1% | 0.90 | 0.000 / 0.000 / 0.233 | 0.395 / 0.281 / 0.571 |
| unsw-nb15 → nsl-kdd | 0.68 / 0.57 | 0.48 (duration 0.83) | 3.47 | 51% (57%) | 0% | 7.2% | 0.73 | 0.286 / 0.181 / 0.112 | 0.771 / 0.853 / 0.474 |
| unsw-nb15 → uwf_zeekdata | 0.68 / 0.50 | 0.39 (duration 0.46) | 2.83 | 53% (57%) | 0% | 0.4% | 0.93 | 0.417 / 0.466 / 0.757 | 0.129 / 0.089 / 0.291 |
| uwf_zeekdata → cic-ids2017 | 0.50 / 0.20 | 0.34 (duration 0.35) | 1.53 | 24% (53%) | 0% | 1.4% | 0.94 | 0.356 / 0.527 / 0.352 | 0.506 / 0.988 / 0.471 |
| uwf_zeekdata → cse-cic-ids2018 | 0.50 / 0.20 | 0.35 (dst_bytes 0.44) | 1.62 | 100% (53%) | 1% | 0.0% | 0.99 | 0.349 / 0.742 / 0.627 | 0.398 / 0.703 / 0.458 |
| uwf_zeekdata → kdd99 | 0.50 / 0.80 | 0.67 (duration 0.98) | 4.38 | 85% (53%) | 0% | 2.2% | 0.99 | 0.002 / 0.001 / 0.726 | 0.382 / 0.279 / 0.725 |
| uwf_zeekdata → nsl-kdd | 0.50 / 0.57 | 0.54 (duration 0.84) | 3.43 | 51% (53%) | 0% | 14.5% | 0.91 | 0.244 / 0.222 / 0.782 | 0.617 / 0.702 / 0.760 |
| uwf_zeekdata → unsw-nb15 | 0.50 / 0.55 | 0.38 (duration 0.42) | 2.23 | 60% (53%) | 12% | 4.4% | 0.93 | 0.345 / 0.336 / 0.753 | 0.334 / 0.310 / 0.672 |

### Recall per target attack class (XGBoost / logistic regression)

| source → target | class | support | XGBoost recall | LR recall |
|---|---|---|---|---|
| cic-ids2017 → cse-cic-ids2018 | Botnet | 28,907 | 0.002 | 0.005 |
| cic-ids2017 → cse-cic-ids2018 | Brute Force | 18,820 | 0.000 | 0.000 |
| cic-ids2017 → cse-cic-ids2018 | DDoS | 155,191 | 0.000 | 0.738 |
| cic-ids2017 → cse-cic-ids2018 | DoS | 39,314 | 0.011 | 0.082 |
| cic-ids2017 → cse-cic-ids2018 | Infiltration | 23,697 | 0.020 | 0.078 |
| cic-ids2017 → cse-cic-ids2018 | Web Attack | 176 | 0.023 | 0.011 |
| cic-ids2017 → kdd99 | Brute Force | 11 | 0.000 | 0.091 |
| cic-ids2017 → kdd99 | Credential/Access Attack | 5 | 0.000 | 0.600 |
| cic-ids2017 → kdd99 | DoS | 776,675 | 0.001 | 0.002 |
| cic-ids2017 → kdd99 | Exploitation | 6 | 0.000 | 0.333 |
| cic-ids2017 → kdd99 | Other | 208 | 0.000 | 0.111 |
| cic-ids2017 → kdd99 | Privilege Escalation | 5 | 0.000 | 0.800 |
| cic-ids2017 → kdd99 | Probe/Reconnaissance | 8,220 | 0.001 | 0.048 |
| cic-ids2017 → kdd99 | Web Attack | 1 | 1.000 | 1.000 |
| cic-ids2017 → nsl-kdd | Brute Force | 1,562 | 0.004 | 0.083 |
| cic-ids2017 → nsl-kdd | Credential/Access Attack | 213 | 0.023 | 0.075 |
| cic-ids2017 → nsl-kdd | DoS | 7,458 | 0.094 | 0.162 |
| cic-ids2017 → nsl-kdd | Exploitation | 53 | 0.075 | 0.491 |
| cic-ids2017 → nsl-kdd | Other | 1,079 | 0.001 | 0.463 |
| cic-ids2017 → nsl-kdd | Privilege Escalation | 45 | 0.089 | 0.756 |
| cic-ids2017 → nsl-kdd | Probe/Reconnaissance | 2,421 | 0.010 | 0.259 |
| cic-ids2017 → nsl-kdd | Web Attack | 2 | 1.000 | 1.000 |
| cic-ids2017 → unsw-nb15 | Botnet | 44 | 0.000 | 0.000 |
| cic-ids2017 → unsw-nb15 | DoS | 4,089 | 0.001 | 0.003 |
| cic-ids2017 → unsw-nb15 | Exploitation | 11,510 | 0.001 | 0.017 |
| cic-ids2017 → unsw-nb15 | Infiltration | 583 | 0.000 | 0.000 |
| cic-ids2017 → unsw-nb15 | Other | 24,933 | 0.000 | 0.005 |
| cic-ids2017 → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.000 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.000 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Infiltration | 953 | 0.000 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Other | 1,330 | 0.000 | 0.002 |
| cic-ids2017 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.000 | 0.000 |
| cse-cic-ids2018 → cic-ids2017 | Botnet | 393 | 0.204 | 0.631 |
| cse-cic-ids2018 → cic-ids2017 | Brute Force | 3,069 | 0.033 | 0.269 |
| cse-cic-ids2018 → cic-ids2017 | DDoS | 25,605 | 0.001 | 0.635 |
| cse-cic-ids2018 → cic-ids2017 | DoS | 50,533 | 0.058 | 0.331 |
| cse-cic-ids2018 → cic-ids2017 | Exploitation | 2 | 0.000 | 0.000 |
| cse-cic-ids2018 → cic-ids2017 | Infiltration | 7 | 0.286 | 0.000 |
| cse-cic-ids2018 → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.001 | 0.998 |
| cse-cic-ids2018 → cic-ids2017 | Web Attack | 134 | 0.276 | 0.948 |
| cse-cic-ids2018 → kdd99 | Brute Force | 11 | 0.091 | 0.091 |
| cse-cic-ids2018 → kdd99 | Credential/Access Attack | 5 | 0.000 | 0.800 |
| cse-cic-ids2018 → kdd99 | DoS | 776,675 | 0.000 | 0.276 |
| cse-cic-ids2018 → kdd99 | Exploitation | 6 | 0.000 | 0.000 |
| cse-cic-ids2018 → kdd99 | Other | 208 | 0.043 | 0.019 |
| cse-cic-ids2018 → kdd99 | Privilege Escalation | 5 | 0.000 | 0.400 |
| cse-cic-ids2018 → kdd99 | Probe/Reconnaissance | 8,220 | 0.238 | 0.614 |
| cse-cic-ids2018 → kdd99 | Web Attack | 1 | 0.000 | 1.000 |
| cse-cic-ids2018 → nsl-kdd | Brute Force | 1,562 | 0.066 | 0.269 |
| cse-cic-ids2018 → nsl-kdd | Credential/Access Attack | 213 | 0.000 | 0.023 |
| cse-cic-ids2018 → nsl-kdd | DoS | 7,458 | 0.002 | 0.688 |
| cse-cic-ids2018 → nsl-kdd | Exploitation | 53 | 0.019 | 0.245 |
| cse-cic-ids2018 → nsl-kdd | Other | 1,079 | 0.006 | 0.104 |
| cse-cic-ids2018 → nsl-kdd | Privilege Escalation | 45 | 0.022 | 0.089 |
| cse-cic-ids2018 → nsl-kdd | Probe/Reconnaissance | 2,421 | 0.034 | 0.765 |
| cse-cic-ids2018 → nsl-kdd | Web Attack | 2 | 0.000 | 1.000 |
| cse-cic-ids2018 → unsw-nb15 | Botnet | 44 | 0.000 | 0.159 |
| cse-cic-ids2018 → unsw-nb15 | DoS | 4,089 | 0.031 | 0.021 |
| cse-cic-ids2018 → unsw-nb15 | Exploitation | 11,510 | 0.017 | 0.127 |
| cse-cic-ids2018 → unsw-nb15 | Infiltration | 583 | 0.022 | 0.002 |
| cse-cic-ids2018 → unsw-nb15 | Other | 24,933 | 0.006 | 0.004 |
| cse-cic-ids2018 → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.006 | 0.001 |
| cse-cic-ids2018 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.008 | 0.611 |
| cse-cic-ids2018 → uwf_zeekdata | Infiltration | 953 | 0.002 | 0.002 |
| cse-cic-ids2018 → uwf_zeekdata | Other | 1,330 | 0.071 | 0.820 |
| cse-cic-ids2018 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.177 | 0.774 |
| kdd99 → cic-ids2017 | Botnet | 393 | 0.170 | 0.631 |
| kdd99 → cic-ids2017 | Brute Force | 3,069 | 0.190 | 0.437 |
| kdd99 → cic-ids2017 | DDoS | 25,605 | 0.000 | 0.000 |
| kdd99 → cic-ids2017 | DoS | 50,533 | 0.000 | 0.000 |
| kdd99 → cic-ids2017 | Exploitation | 2 | 0.000 | 0.000 |
| kdd99 → cic-ids2017 | Infiltration | 7 | 0.000 | 0.000 |
| kdd99 → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.005 | 0.989 |
| kdd99 → cic-ids2017 | Web Attack | 134 | 0.022 | 0.000 |
| kdd99 → cse-cic-ids2018 | Botnet | 28,907 | 0.010 | 0.015 |
| kdd99 → cse-cic-ids2018 | Brute Force | 18,820 | 0.003 | 0.003 |
| kdd99 → cse-cic-ids2018 | DDoS | 155,191 | 0.416 | 0.413 |
| kdd99 → cse-cic-ids2018 | DoS | 39,314 | 0.689 | 0.701 |
| kdd99 → cse-cic-ids2018 | Infiltration | 23,697 | 0.196 | 0.280 |
| kdd99 → cse-cic-ids2018 | Web Attack | 176 | 0.369 | 0.369 |
| kdd99 → nsl-kdd | Brute Force | 1,562 | 0.232 | 0.063 |
| kdd99 → nsl-kdd | Credential/Access Attack | 213 | 0.005 | 0.014 |
| kdd99 → nsl-kdd | DoS | 7,458 | 0.837 | 0.801 |
| kdd99 → nsl-kdd | Exploitation | 53 | 0.302 | 0.075 |
| kdd99 → nsl-kdd | Other | 1,079 | 0.358 | 0.306 |
| kdd99 → nsl-kdd | Privilege Escalation | 45 | 0.133 | 0.044 |
| kdd99 → nsl-kdd | Probe/Reconnaissance | 2,421 | 0.836 | 0.831 |
| kdd99 → nsl-kdd | Web Attack | 2 | 0.000 | 0.000 |
| kdd99 → unsw-nb15 | Botnet | 44 | 0.000 | 0.000 |
| kdd99 → unsw-nb15 | DoS | 4,089 | 0.066 | 0.667 |
| kdd99 → unsw-nb15 | Exploitation | 11,510 | 0.083 | 0.255 |
| kdd99 → unsw-nb15 | Infiltration | 583 | 0.034 | 0.880 |
| kdd99 → unsw-nb15 | Other | 24,933 | 0.032 | 0.050 |
| kdd99 → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.012 | 0.218 |
| kdd99 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.006 | 0.006 |
| kdd99 → uwf_zeekdata | Infiltration | 953 | 0.002 | 0.002 |
| kdd99 → uwf_zeekdata | Other | 1,330 | 0.772 | 0.772 |
| kdd99 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.774 | 0.774 |
| nsl-kdd → cic-ids2017 | Botnet | 393 | 0.547 | 0.631 |
| nsl-kdd → cic-ids2017 | Brute Force | 3,069 | 0.192 | 0.701 |
| nsl-kdd → cic-ids2017 | DDoS | 25,605 | 0.000 | 0.000 |
| nsl-kdd → cic-ids2017 | DoS | 50,533 | 0.000 | 0.000 |
| nsl-kdd → cic-ids2017 | Exploitation | 2 | 0.000 | 0.000 |
| nsl-kdd → cic-ids2017 | Infiltration | 7 | 0.000 | 0.000 |
| nsl-kdd → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.489 | 0.994 |
| nsl-kdd → cic-ids2017 | Web Attack | 134 | 0.022 | 0.000 |
| nsl-kdd → cse-cic-ids2018 | Botnet | 28,907 | 0.010 | 0.015 |
| nsl-kdd → cse-cic-ids2018 | Brute Force | 18,820 | 0.003 | 0.003 |
| nsl-kdd → cse-cic-ids2018 | DDoS | 155,191 | 0.403 | 0.413 |
| nsl-kdd → cse-cic-ids2018 | DoS | 39,314 | 0.685 | 0.703 |
| nsl-kdd → cse-cic-ids2018 | Infiltration | 23,697 | 0.227 | 0.285 |
| nsl-kdd → cse-cic-ids2018 | Web Attack | 176 | 0.517 | 0.369 |
| nsl-kdd → kdd99 | Brute Force | 11 | 0.909 | 0.000 |
| nsl-kdd → kdd99 | Credential/Access Attack | 5 | 0.600 | 0.600 |
| nsl-kdd → kdd99 | DoS | 776,675 | 1.000 | 0.999 |
| nsl-kdd → kdd99 | Exploitation | 6 | 1.000 | 0.000 |
| nsl-kdd → kdd99 | Other | 208 | 0.976 | 0.596 |
| nsl-kdd → kdd99 | Privilege Escalation | 5 | 1.000 | 0.400 |
| nsl-kdd → kdd99 | Probe/Reconnaissance | 8,220 | 0.998 | 0.991 |
| nsl-kdd → kdd99 | Web Attack | 1 | 1.000 | 0.000 |
| nsl-kdd → unsw-nb15 | Botnet | 44 | 0.045 | 0.000 |
| nsl-kdd → unsw-nb15 | DoS | 4,089 | 0.060 | 0.031 |
| nsl-kdd → unsw-nb15 | Exploitation | 11,510 | 0.076 | 0.009 |
| nsl-kdd → unsw-nb15 | Infiltration | 583 | 0.043 | 0.019 |
| nsl-kdd → unsw-nb15 | Other | 24,933 | 0.026 | 0.001 |
| nsl-kdd → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.012 | 0.004 |
| nsl-kdd → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.006 | 0.006 |
| nsl-kdd → uwf_zeekdata | Infiltration | 953 | 0.002 | 0.002 |
| nsl-kdd → uwf_zeekdata | Other | 1,330 | 0.774 | 0.772 |
| nsl-kdd → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.774 | 0.774 |
| unsw-nb15 → cic-ids2017 | Botnet | 393 | 0.349 | 0.771 |
| unsw-nb15 → cic-ids2017 | Brute Force | 3,069 | 0.280 | 0.616 |
| unsw-nb15 → cic-ids2017 | DDoS | 25,605 | 0.635 | 0.545 |
| unsw-nb15 → cic-ids2017 | DoS | 50,533 | 0.608 | 0.944 |
| unsw-nb15 → cic-ids2017 | Exploitation | 2 | 1.000 | 0.000 |
| unsw-nb15 → cic-ids2017 | Infiltration | 7 | 0.857 | 1.000 |
| unsw-nb15 → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.002 | 0.998 |
| unsw-nb15 → cic-ids2017 | Web Attack | 134 | 0.052 | 1.000 |
| unsw-nb15 → cse-cic-ids2018 | Botnet | 28,907 | 0.986 | 0.315 |
| unsw-nb15 → cse-cic-ids2018 | Brute Force | 18,820 | 0.000 | 0.003 |
| unsw-nb15 → cse-cic-ids2018 | DDoS | 155,191 | 0.376 | 0.416 |
| unsw-nb15 → cse-cic-ids2018 | DoS | 39,314 | 0.184 | 0.909 |
| unsw-nb15 → cse-cic-ids2018 | Infiltration | 23,697 | 0.522 | 0.495 |
| unsw-nb15 → cse-cic-ids2018 | Web Attack | 176 | 0.625 | 0.989 |
| unsw-nb15 → kdd99 | Brute Force | 11 | 1.000 | 0.909 |
| unsw-nb15 → kdd99 | Credential/Access Attack | 5 | 0.200 | 0.800 |
| unsw-nb15 → kdd99 | DoS | 776,675 | 0.000 | 0.276 |
| unsw-nb15 → kdd99 | Exploitation | 6 | 0.333 | 1.000 |
| unsw-nb15 → kdd99 | Other | 208 | 0.269 | 0.774 |
| unsw-nb15 → kdd99 | Privilege Escalation | 5 | 0.000 | 0.400 |
| unsw-nb15 → kdd99 | Probe/Reconnaissance | 8,220 | 0.007 | 0.690 |
| unsw-nb15 → kdd99 | Web Attack | 1 | 1.000 | 0.000 |
| unsw-nb15 → nsl-kdd | Brute Force | 1,562 | 0.297 | 0.949 |
| unsw-nb15 → nsl-kdd | Credential/Access Attack | 213 | 0.925 | 0.178 |
| unsw-nb15 → nsl-kdd | DoS | 7,458 | 0.106 | 0.857 |
| unsw-nb15 → nsl-kdd | Exploitation | 53 | 0.642 | 0.868 |
| unsw-nb15 → nsl-kdd | Other | 1,079 | 0.677 | 0.993 |
| unsw-nb15 → nsl-kdd | Privilege Escalation | 45 | 0.711 | 0.933 |
| unsw-nb15 → nsl-kdd | Probe/Reconnaissance | 2,421 | 0.031 | 0.775 |
| unsw-nb15 → nsl-kdd | Web Attack | 2 | 0.500 | 0.500 |
| unsw-nb15 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.502 | 0.033 |
| unsw-nb15 → uwf_zeekdata | Infiltration | 953 | 0.045 | 1.000 |
| unsw-nb15 → uwf_zeekdata | Other | 1,330 | 0.171 | 0.883 |
| unsw-nb15 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.001 | 0.775 |
| uwf_zeekdata → cic-ids2017 | Botnet | 393 | 0.623 | 0.987 |
| uwf_zeekdata → cic-ids2017 | Brute Force | 3,069 | 0.482 | 0.630 |
| uwf_zeekdata → cic-ids2017 | DDoS | 25,605 | 0.726 | 1.000 |
| uwf_zeekdata → cic-ids2017 | DoS | 50,533 | 0.757 | 1.000 |
| uwf_zeekdata → cic-ids2017 | Exploitation | 2 | 1.000 | 1.000 |
| uwf_zeekdata → cic-ids2017 | Infiltration | 7 | 1.000 | 0.000 |
| uwf_zeekdata → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.005 | 0.996 |
| uwf_zeekdata → cic-ids2017 | Web Attack | 134 | 0.052 | 1.000 |
| uwf_zeekdata → cse-cic-ids2018 | Botnet | 28,907 | 0.995 | 0.997 |
| uwf_zeekdata → cse-cic-ids2018 | Brute Force | 18,820 | 0.997 | 1.000 |
| uwf_zeekdata → cse-cic-ids2018 | DDoS | 155,191 | 0.654 | 0.631 |
| uwf_zeekdata → cse-cic-ids2018 | DoS | 39,314 | 0.940 | 0.857 |
| uwf_zeekdata → cse-cic-ids2018 | Infiltration | 23,697 | 0.482 | 0.322 |
| uwf_zeekdata → cse-cic-ids2018 | Web Attack | 176 | 0.511 | 0.648 |
| uwf_zeekdata → kdd99 | Brute Force | 11 | 1.000 | 1.000 |
| uwf_zeekdata → kdd99 | Credential/Access Attack | 5 | 0.600 | 1.000 |
| uwf_zeekdata → kdd99 | DoS | 776,675 | 0.001 | 0.276 |
| uwf_zeekdata → kdd99 | Exploitation | 6 | 1.000 | 0.000 |
| uwf_zeekdata → kdd99 | Other | 208 | 0.976 | 0.288 |
| uwf_zeekdata → kdd99 | Privilege Escalation | 5 | 0.400 | 0.400 |
| uwf_zeekdata → kdd99 | Probe/Reconnaissance | 8,220 | 0.010 | 0.597 |
| uwf_zeekdata → kdd99 | Web Attack | 1 | 1.000 | 1.000 |
| uwf_zeekdata → nsl-kdd | Brute Force | 1,562 | 0.423 | 0.771 |
| uwf_zeekdata → nsl-kdd | Credential/Access Attack | 213 | 0.108 | 0.052 |
| uwf_zeekdata → nsl-kdd | DoS | 7,458 | 0.153 | 0.731 |
| uwf_zeekdata → nsl-kdd | Exploitation | 53 | 0.811 | 0.434 |
| uwf_zeekdata → nsl-kdd | Other | 1,079 | 0.694 | 0.572 |
| uwf_zeekdata → nsl-kdd | Privilege Escalation | 45 | 0.933 | 0.378 |
| uwf_zeekdata → nsl-kdd | Probe/Reconnaissance | 2,421 | 0.075 | 0.694 |
| uwf_zeekdata → nsl-kdd | Web Attack | 2 | 0.500 | 1.000 |
| uwf_zeekdata → unsw-nb15 | Botnet | 44 | 0.864 | 0.864 |
| uwf_zeekdata → unsw-nb15 | DoS | 4,089 | 0.258 | 0.233 |
| uwf_zeekdata → unsw-nb15 | Exploitation | 11,510 | 0.690 | 0.625 |
| uwf_zeekdata → unsw-nb15 | Infiltration | 583 | 0.087 | 0.087 |
| uwf_zeekdata → unsw-nb15 | Other | 24,933 | 0.170 | 0.157 |
| uwf_zeekdata → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.461 | 0.458 |

### Spearman correlations across off-diagonal pairs (correlational)

| outcome ~ measure | rho | p | n |
|---|---|---|---|
| xgboost:f1~ks_mean | -0.27 | 0.153 | 30 |
| xgboost:f1~ks_max | -0.20 | 0.296 | 30 |
| xgboost:f1~psi_mean | -0.45 | 0.0123 | 30 |
| xgboost:f1~target_service_other_share | -0.06 | 0.763 | 30 |
| xgboost:f1~target_unseen_service_share | -0.36 | 0.0536 | 30 |
| xgboost:f1~attack_category_tv_distance | -0.05 | 0.804 | 30 |
| xgboost:attack_recall~ks_mean | -0.32 | 0.0878 | 30 |
| xgboost:attack_recall~ks_max | -0.25 | 0.186 | 30 |
| xgboost:attack_recall~psi_mean | -0.45 | 0.0135 | 30 |
| xgboost:attack_recall~target_service_other_share | -0.08 | 0.674 | 30 |
| xgboost:attack_recall~target_unseen_service_share | -0.37 | 0.0441 | 30 |
| xgboost:attack_recall~attack_category_tv_distance | -0.00 | 0.985 | 30 |
| xgboost:fpr~ks_mean | +0.29 | 0.125 | 30 |
| xgboost:fpr~ks_max | +0.17 | 0.367 | 30 |
| xgboost:fpr~psi_mean | +0.33 | 0.0738 | 30 |
| xgboost:fpr~target_service_other_share | -0.03 | 0.873 | 30 |
| xgboost:fpr~target_unseen_service_share | -0.20 | 0.292 | 30 |
| xgboost:fpr~attack_category_tv_distance | +0.28 | 0.137 | 30 |
| logistic_regression:f1~ks_mean | -0.37 | 0.047 | 30 |
| logistic_regression:f1~ks_max | -0.26 | 0.162 | 30 |
| logistic_regression:f1~psi_mean | -0.09 | 0.626 | 30 |
| logistic_regression:f1~target_service_other_share | -0.17 | 0.368 | 30 |
| logistic_regression:f1~target_unseen_service_share | -0.12 | 0.521 | 30 |
| logistic_regression:f1~attack_category_tv_distance | -0.09 | 0.633 | 30 |
| logistic_regression:attack_recall~ks_mean | -0.43 | 0.0172 | 30 |
| logistic_regression:attack_recall~ks_max | -0.36 | 0.0538 | 30 |
| logistic_regression:attack_recall~psi_mean | -0.24 | 0.201 | 30 |
| logistic_regression:attack_recall~target_service_other_share | -0.19 | 0.325 | 30 |
| logistic_regression:attack_recall~target_unseen_service_share | -0.25 | 0.182 | 30 |
| logistic_regression:attack_recall~attack_category_tv_distance | -0.08 | 0.684 | 30 |
| logistic_regression:fpr~ks_mean | +0.23 | 0.215 | 30 |
| logistic_regression:fpr~ks_max | +0.14 | 0.467 | 30 |
| logistic_regression:fpr~psi_mean | +0.40 | 0.0282 | 30 |
| logistic_regression:fpr~target_service_other_share | +0.02 | 0.92 | 30 |
| logistic_regression:fpr~target_unseen_service_share | -0.08 | 0.676 | 30 |
| logistic_regression:fpr~attack_category_tv_distance | +0.30 | 0.11 | 30 |
| xgboost:f1~target_attack_prevalence | -0.23 | 0.215 | 30 |
| logistic_regression:f1~target_attack_prevalence | +0.12 | 0.518 | 30 |

## common7

### Attack-category mix (share of attack rows, test split)

| Dataset | Botnet | Brute Force | Credential/Access Attack | DDoS | DoS | Exploitation | Infiltration | Other | Probe/Reconnaissance | Web Attack |
|---|---|---|---|---|---|---|---|---|---|---|
| cic-ids2017 | 0.4 | 2.8 | 0.0 | 23.0 | 45.3 | 0.0 | 0.0 | 0.0 | 28.5 | 0.1 |
| cse-cic-ids2018 | 10.9 | 7.1 | 0.0 | 58.3 | 14.8 | 0.0 | 8.9 | 0.0 | 0.0 | 0.1 |
| unsw-nb15 | 0.1 | 0.0 | 0.0 | 0.0 | 9.0 | 25.4 | 1.3 | 55.0 | 9.2 | 0.0 |
| uwf_zeekdata | 0.0 | 0.0 | 92.6 | 0.0 | 0.0 | 0.0 | 0.5 | 0.7 | 6.2 | 0.0 |

### Pairs

| source → target | attack prev. src / tgt | KS mean (max feat) | PSI mean | tgt service=other (src) | tgt proto=other | unseen svc | cat. TV | X F1 / recall / FPR | LR F1 / recall / FPR |
|---|---|---|---|---|---|---|---|---|---|
| cic-ids2017 → cse-cic-ids2018 | 0.20 / 0.20 | 0.24 (duration 0.32) | 0.51 | 100% (24%) | 1% | 0.0% | 0.59 | 0.149 / 0.087 / 0.020 | 0.564 / 0.575 / 0.116 |
| cic-ids2017 → unsw-nb15 | 0.20 / 0.55 | 0.36 (src_bytes 0.66) | 2.53 | 60% (24%) | 12% | 2.3% | 0.82 | 0.003 / 0.002 / 0.009 | 0.001 / 0.001 / 0.001 |
| cic-ids2017 → uwf_zeekdata | 0.20 / 0.50 | 0.38 (dst_packets 0.44) | 1.59 | 53% (24%) | 0% | 0.0% | 0.94 | 0.000 / 0.000 / 0.001 | 0.062 / 0.034 / 0.069 |
| cse-cic-ids2018 → cic-ids2017 | 0.20 / 0.20 | 0.24 (duration 0.32) | 0.54 | 24% (100%) | 0% | 75.8% | 0.59 | 0.037 / 0.022 / 0.036 | 0.481 / 0.594 / 0.214 |
| cse-cic-ids2018 → unsw-nb15 | 0.20 / 0.55 | 0.33 (src_bytes 0.47) | 1.73 | 60% (100%) | 12% | 40.5% | 0.90 | 0.026 / 0.014 / 0.082 | 0.040 / 0.021 / 0.019 |
| cse-cic-ids2018 → uwf_zeekdata | 0.20 / 0.50 | 0.39 (src_packets 0.45) | 1.72 | 53% (100%) | 0% | 47.3% | 0.99 | 0.010 / 0.005 / 0.034 | 0.128 / 0.073 / 0.070 |
| unsw-nb15 → cic-ids2017 | 0.68 / 0.20 | 0.38 (src_bytes 0.67) | 1.21 | 24% (57%) | 0% | 1.2% | 0.82 | 0.139 / 0.262 / 0.612 | 0.421 / 0.857 / 0.544 |
| unsw-nb15 → cse-cic-ids2018 | 0.68 / 0.20 | 0.35 (src_bytes 0.48) | 1.33 | 100% (57%) | 1% | 0.0% | 0.90 | 0.240 / 0.402 / 0.484 | 0.243 / 0.415 / 0.500 |
| unsw-nb15 → uwf_zeekdata | 0.68 / 0.50 | 0.38 (duration 0.46) | 2.52 | 53% (57%) | 0% | 0.4% | 0.93 | 0.505 / 0.466 / 0.370 | 0.163 / 0.107 / 0.202 |
| uwf_zeekdata → cic-ids2017 | 0.50 / 0.20 | 0.38 (dst_packets 0.44) | 1.74 | 24% (53%) | 0% | 1.4% | 0.94 | 0.365 / 0.535 / 0.342 | 0.242 / 0.362 / 0.400 |
| uwf_zeekdata → cse-cic-ids2018 | 0.50 / 0.20 | 0.39 (src_packets 0.45) | 1.97 | 100% (53%) | 1% | 0.0% | 0.99 | 0.333 / 0.591 / 0.490 | 0.332 / 0.633 / 0.545 |
| uwf_zeekdata → unsw-nb15 | 0.50 / 0.55 | 0.38 (duration 0.42) | 2.12 | 60% (53%) | 12% | 4.4% | 0.93 | 0.358 / 0.336 / 0.661 | 0.355 / 0.347 / 0.741 |

### Recall per target attack class (XGBoost / logistic regression)

| source → target | class | support | XGBoost recall | LR recall |
|---|---|---|---|---|
| cic-ids2017 → cse-cic-ids2018 | Botnet | 28,907 | 0.727 | 0.008 |
| cic-ids2017 → cse-cic-ids2018 | Brute Force | 18,820 | 0.000 | 0.000 |
| cic-ids2017 → cse-cic-ids2018 | DDoS | 155,191 | 0.000 | 0.785 |
| cic-ids2017 → cse-cic-ids2018 | DoS | 39,314 | 0.041 | 0.725 |
| cic-ids2017 → cse-cic-ids2018 | Infiltration | 23,697 | 0.021 | 0.102 |
| cic-ids2017 → cse-cic-ids2018 | Web Attack | 176 | 0.125 | 0.375 |
| cic-ids2017 → unsw-nb15 | Botnet | 44 | 0.000 | 0.000 |
| cic-ids2017 → unsw-nb15 | DoS | 4,089 | 0.008 | 0.001 |
| cic-ids2017 → unsw-nb15 | Exploitation | 11,510 | 0.003 | 0.001 |
| cic-ids2017 → unsw-nb15 | Infiltration | 583 | 0.000 | 0.000 |
| cic-ids2017 → unsw-nb15 | Other | 24,933 | 0.000 | 0.000 |
| cic-ids2017 → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.000 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.000 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Infiltration | 953 | 0.000 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Other | 1,330 | 0.001 | 0.000 |
| cic-ids2017 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.000 | 0.557 |
| cse-cic-ids2018 → cic-ids2017 | Botnet | 393 | 0.198 | 0.631 |
| cse-cic-ids2018 → cic-ids2017 | Brute Force | 3,069 | 0.010 | 0.269 |
| cse-cic-ids2018 → cic-ids2017 | DDoS | 25,605 | 0.001 | 0.635 |
| cse-cic-ids2018 → cic-ids2017 | DoS | 50,533 | 0.043 | 0.339 |
| cse-cic-ids2018 → cic-ids2017 | Exploitation | 2 | 0.000 | 0.000 |
| cse-cic-ids2018 → cic-ids2017 | Infiltration | 7 | 0.000 | 0.000 |
| cse-cic-ids2018 → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.003 | 0.995 |
| cse-cic-ids2018 → cic-ids2017 | Web Attack | 134 | 0.022 | 0.948 |
| cse-cic-ids2018 → unsw-nb15 | Botnet | 44 | 0.000 | 0.000 |
| cse-cic-ids2018 → unsw-nb15 | DoS | 4,089 | 0.050 | 0.013 |
| cse-cic-ids2018 → unsw-nb15 | Exploitation | 11,510 | 0.022 | 0.071 |
| cse-cic-ids2018 → unsw-nb15 | Infiltration | 583 | 0.036 | 0.000 |
| cse-cic-ids2018 → unsw-nb15 | Other | 24,933 | 0.004 | 0.002 |
| cse-cic-ids2018 → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.012 | 0.000 |
| cse-cic-ids2018 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.005 | 0.007 |
| cse-cic-ids2018 → uwf_zeekdata | Infiltration | 953 | 0.002 | 0.002 |
| cse-cic-ids2018 → uwf_zeekdata | Other | 1,330 | 0.008 | 0.772 |
| cse-cic-ids2018 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.000 | 0.999 |
| unsw-nb15 → cic-ids2017 | Botnet | 393 | 0.321 | 0.656 |
| unsw-nb15 → cic-ids2017 | Brute Force | 3,069 | 0.300 | 0.616 |
| unsw-nb15 → cic-ids2017 | DDoS | 25,605 | 0.496 | 0.545 |
| unsw-nb15 → cic-ids2017 | DoS | 50,533 | 0.303 | 0.942 |
| unsw-nb15 → cic-ids2017 | Exploitation | 2 | 1.000 | 1.000 |
| unsw-nb15 → cic-ids2017 | Infiltration | 7 | 0.857 | 1.000 |
| unsw-nb15 → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.004 | 0.998 |
| unsw-nb15 → cic-ids2017 | Web Attack | 134 | 0.052 | 1.000 |
| unsw-nb15 → cse-cic-ids2018 | Botnet | 28,907 | 0.989 | 0.015 |
| unsw-nb15 → cse-cic-ids2018 | Brute Force | 18,820 | 0.000 | 0.003 |
| unsw-nb15 → cse-cic-ids2018 | DDoS | 155,191 | 0.376 | 0.416 |
| unsw-nb15 → cse-cic-ids2018 | DoS | 39,314 | 0.207 | 0.870 |
| unsw-nb15 → cse-cic-ids2018 | Infiltration | 23,697 | 0.492 | 0.468 |
| unsw-nb15 → cse-cic-ids2018 | Web Attack | 176 | 0.625 | 0.949 |
| unsw-nb15 → uwf_zeekdata | Credential/Access Attack | 174,237 | 0.501 | 0.052 |
| unsw-nb15 → uwf_zeekdata | Infiltration | 953 | 0.031 | 1.000 |
| unsw-nb15 → uwf_zeekdata | Other | 1,330 | 0.123 | 0.910 |
| unsw-nb15 → uwf_zeekdata | Probe/Reconnaissance | 11,581 | 0.001 | 0.775 |
| uwf_zeekdata → cic-ids2017 | Botnet | 393 | 0.420 | 0.623 |
| uwf_zeekdata → cic-ids2017 | Brute Force | 3,069 | 0.830 | 0.248 |
| uwf_zeekdata → cic-ids2017 | DDoS | 25,605 | 0.487 | 0.661 |
| uwf_zeekdata → cic-ids2017 | DoS | 50,533 | 0.254 | 0.440 |
| uwf_zeekdata → cic-ids2017 | Exploitation | 2 | 1.000 | 1.000 |
| uwf_zeekdata → cic-ids2017 | Infiltration | 7 | 0.857 | 0.714 |
| uwf_zeekdata → cic-ids2017 | Probe/Reconnaissance | 31,786 | 0.996 | 0.005 |
| uwf_zeekdata → cic-ids2017 | Web Attack | 134 | 0.060 | 0.104 |
| uwf_zeekdata → cse-cic-ids2018 | Botnet | 28,907 | 0.988 | 0.990 |
| uwf_zeekdata → cse-cic-ids2018 | Brute Force | 18,820 | 1.000 | 0.997 |
| uwf_zeekdata → cse-cic-ids2018 | DDoS | 155,191 | 0.586 | 0.587 |
| uwf_zeekdata → cse-cic-ids2018 | DoS | 39,314 | 0.230 | 0.535 |
| uwf_zeekdata → cse-cic-ids2018 | Infiltration | 23,697 | 0.418 | 0.365 |
| uwf_zeekdata → cse-cic-ids2018 | Web Attack | 176 | 0.449 | 0.534 |
| uwf_zeekdata → unsw-nb15 | Botnet | 44 | 0.864 | 0.864 |
| uwf_zeekdata → unsw-nb15 | DoS | 4,089 | 0.258 | 0.299 |
| uwf_zeekdata → unsw-nb15 | Exploitation | 11,510 | 0.690 | 0.708 |
| uwf_zeekdata → unsw-nb15 | Infiltration | 583 | 0.087 | 0.115 |
| uwf_zeekdata → unsw-nb15 | Other | 24,933 | 0.169 | 0.172 |
| uwf_zeekdata → unsw-nb15 | Probe/Reconnaissance | 4,173 | 0.460 | 0.469 |

### Spearman correlations across off-diagonal pairs (correlational)

| outcome ~ measure | rho | p | n |
|---|---|---|---|
| xgboost:f1~ks_mean | +0.02 | 0.948 | 12 |
| xgboost:f1~ks_max | -0.15 | 0.633 | 12 |
| xgboost:f1~psi_mean | +0.25 | 0.43 | 12 |
| xgboost:f1~target_service_other_share | +0.06 | 0.841 | 12 |
| xgboost:f1~target_unseen_service_share | -0.30 | 0.339 | 12 |
| xgboost:f1~attack_category_tv_distance | +0.16 | 0.629 | 12 |
| xgboost:attack_recall~ks_mean | +0.14 | 0.665 | 12 |
| xgboost:attack_recall~ks_max | -0.02 | 0.948 | 12 |
| xgboost:attack_recall~psi_mean | +0.19 | 0.557 | 12 |
| xgboost:attack_recall~target_service_other_share | +0.13 | 0.688 | 12 |
| xgboost:attack_recall~target_unseen_service_share | -0.42 | 0.179 | 12 |
| xgboost:attack_recall~attack_category_tv_distance | +0.24 | 0.452 | 12 |
| xgboost:fpr~ks_mean | +0.21 | 0.513 | 12 |
| xgboost:fpr~ks_max | +0.20 | 0.527 | 12 |
| xgboost:fpr~psi_mean | +0.17 | 0.602 | 12 |
| xgboost:fpr~target_service_other_share | +0.04 | 0.894 | 12 |
| xgboost:fpr~target_unseen_service_share | -0.11 | 0.727 | 12 |
| xgboost:fpr~attack_category_tv_distance | +0.14 | 0.661 | 12 |
| logistic_regression:f1~ks_mean | -0.24 | 0.457 | 12 |
| logistic_regression:f1~ks_max | -0.47 | 0.124 | 12 |
| logistic_regression:f1~psi_mean | -0.59 | 0.0415 | 12 |
| logistic_regression:f1~target_service_other_share | +0.00 | 1 | 12 |
| logistic_regression:f1~target_unseen_service_share | -0.20 | 0.524 | 12 |
| logistic_regression:f1~attack_category_tv_distance | -0.40 | 0.203 | 12 |
| logistic_regression:attack_recall~ks_mean | +0.03 | 0.914 | 12 |
| logistic_regression:attack_recall~ks_max | -0.17 | 0.602 | 12 |
| logistic_regression:attack_recall~psi_mean | -0.52 | 0.08 | 12 |
| logistic_regression:attack_recall~target_service_other_share | -0.06 | 0.841 | 12 |
| logistic_regression:attack_recall~target_unseen_service_share | -0.33 | 0.293 | 12 |
| logistic_regression:attack_recall~attack_category_tv_distance | -0.20 | 0.538 | 12 |
| logistic_regression:fpr~ks_mean | +0.20 | 0.527 | 12 |
| logistic_regression:fpr~ks_max | -0.13 | 0.681 | 12 |
| logistic_regression:fpr~psi_mean | -0.06 | 0.863 | 12 |
| logistic_regression:fpr~target_service_other_share | +0.02 | 0.947 | 12 |
| logistic_regression:fpr~target_unseen_service_share | -0.25 | 0.44 | 12 |
| logistic_regression:fpr~attack_category_tv_distance | +0.16 | 0.629 | 12 |
| xgboost:f1~target_attack_prevalence | -0.28 | 0.377 | 12 |
| logistic_regression:f1~target_attack_prevalence | -0.65 | 0.0228 | 12 |

