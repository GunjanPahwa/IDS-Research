# Cross-dataset baselines (binary F1; rows = source/train, cols = target/test split)

## common5

Target attack rate: cic-ids2017 0.197, cse-cic-ids2018 0.200, kdd99 0.801, nsl-kdd 0.569, unsw-nb15 0.551, uwf_zeekdata 0.495

### XGBoost Stage 1 (saved models)

| source \ target | cic-ids2017 | cse-cic-ids2018 | kdd99 | nsl-kdd | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|---|---|
| cic-ids2017 | 0.972 | 0.007 | 0.002 | 0.093 | 0.001 | 0.000 |
| cse-cic-ids2018 | 0.048 | 0.910 | 0.005 | 0.030 | 0.022 | 0.035 |
| kdd99 | 0.010 | 0.357 | 1.000 | 0.813 | 0.085 | 0.103 |
| nsl-kdd | 0.167 | 0.377 | 1.000 | 0.814 | 0.076 | 0.103 |
| unsw-nb15 | 0.220 | 0.227 | 0.000 | 0.286 | 0.905 | 0.417 |
| uwf_zeekdata | 0.356 | 0.349 | 0.002 | 0.244 | 0.345 | 0.996 |

### Logistic regression

| source \ target | cic-ids2017 | cse-cic-ids2018 | kdd99 | nsl-kdd | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|---|---|
| cic-ids2017 | 0.674 | 0.487 | 0.004 | 0.319 | 0.014 | 0.000 |
| cse-cic-ids2018 | 0.478 | 0.486 | 0.399 | 0.595 | 0.070 | 0.744 |
| kdd99 | 0.284 | 0.332 | 0.997 | 0.785 | 0.299 | 0.104 |
| nsl-kdd | 0.282 | 0.331 | 0.995 | 0.800 | 0.012 | 0.104 |
| unsw-nb15 | 0.420 | 0.249 | 0.395 | 0.771 | 0.755 | 0.129 |
| uwf_zeekdata | 0.506 | 0.390 | 0.382 | 0.640 | 0.337 | 0.982 |

### Stratified random (mean of 20 seeds)

| source \ target | cic-ids2017 | cse-cic-ids2018 | kdd99 | nsl-kdd | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|---|---|
| cic-ids2017 | 0.197 | 0.198 | 0.315 | 0.292 | 0.290 | 0.282 |
| cse-cic-ids2018 | 0.198 | 0.200 | 0.319 | 0.296 | 0.293 | 0.284 |
| kdd99 | 0.316 | 0.320 | 0.802 | 0.666 | 0.653 | 0.613 |
| nsl-kdd | 0.277 | 0.280 | 0.589 | 0.514 | 0.505 | 0.480 |
| unsw-nb15 | 0.306 | 0.309 | 0.736 | 0.621 | 0.609 | 0.574 |
| uwf_zeekdata | 0.282 | 0.285 | 0.613 | 0.533 | 0.522 | 0.496 |

### All-attack (identical in every row)

| source \ target | cic-ids2017 | cse-cic-ids2018 | kdd99 | nsl-kdd | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|---|---|
| cic-ids2017 | 0.329 | 0.333 | 0.890 | 0.725 | 0.710 | 0.663 |
| cse-cic-ids2018 | 0.329 | 0.333 | 0.890 | 0.725 | 0.710 | 0.663 |
| kdd99 | 0.329 | 0.333 | 0.890 | 0.725 | 0.710 | 0.663 |
| nsl-kdd | 0.329 | 0.333 | 0.890 | 0.725 | 0.710 | 0.663 |
| unsw-nb15 | 0.329 | 0.333 | 0.890 | 0.725 | 0.710 | 0.663 |
| uwf_zeekdata | 0.329 | 0.333 | 0.890 | 0.725 | 0.710 | 0.663 |

### All-benign

| source \ target | cic-ids2017 | cse-cic-ids2018 | kdd99 | nsl-kdd | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|---|---|
| cic-ids2017 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| cse-cic-ids2018 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| kdd99 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| nsl-kdd | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| unsw-nb15 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| uwf_zeekdata | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

### Off-diagonal: XGBoost F1 minus best of (all-attack, stratified random, logistic regression)

| source \ target | cic-ids2017 | cse-cic-ids2018 | kdd99 | nsl-kdd | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|---|---|
| cic-ids2017 | – | -0.480 | -0.888 | -0.632 | -0.710 | -0.663 |
| cse-cic-ids2018 | -0.430 | – | -0.885 | -0.696 | -0.689 | -0.709 |
| kdd99 | -0.319 | +0.024 | – | +0.027 | -0.625 | -0.560 |
| nsl-kdd | -0.162 | +0.044 | +0.004 | – | -0.634 | -0.559 |
| unsw-nb15 | -0.200 | -0.106 | -0.889 | -0.486 | – | -0.246 |
| uwf_zeekdata | -0.150 | -0.041 | -0.888 | -0.481 | -0.365 | – |

## common7

Target attack rate: cic-ids2017 0.197, cse-cic-ids2018 0.200, unsw-nb15 0.551, uwf_zeekdata 0.495

### XGBoost Stage 1 (saved models)

| source \ target | cic-ids2017 | cse-cic-ids2018 | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|
| cic-ids2017 | 0.982 | 0.149 | 0.003 | 0.000 |
| cse-cic-ids2018 | 0.037 | 0.934 | 0.026 | 0.010 |
| unsw-nb15 | 0.139 | 0.240 | 0.908 | 0.505 |
| uwf_zeekdata | 0.365 | 0.333 | 0.358 | 0.999 |

### Logistic regression

| source \ target | cic-ids2017 | cse-cic-ids2018 | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|
| cic-ids2017 | 0.814 | 0.564 | 0.001 | 0.062 |
| cse-cic-ids2018 | 0.482 | 0.545 | 0.040 | 0.128 |
| unsw-nb15 | 0.421 | 0.243 | 0.754 | 0.163 |
| uwf_zeekdata | 0.246 | 0.315 | 0.358 | 0.999 |

### Stratified random (mean of 20 seeds)

| source \ target | cic-ids2017 | cse-cic-ids2018 | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|
| cic-ids2017 | 0.197 | 0.199 | 0.291 | 0.282 |
| cse-cic-ids2018 | 0.198 | 0.200 | 0.293 | 0.285 |
| unsw-nb15 | 0.306 | 0.309 | 0.609 | 0.574 |
| uwf_zeekdata | 0.282 | 0.285 | 0.522 | 0.496 |

### All-attack (identical in every row)

| source \ target | cic-ids2017 | cse-cic-ids2018 | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|
| cic-ids2017 | 0.329 | 0.333 | 0.710 | 0.663 |
| cse-cic-ids2018 | 0.329 | 0.333 | 0.710 | 0.663 |
| unsw-nb15 | 0.329 | 0.333 | 0.710 | 0.663 |
| uwf_zeekdata | 0.329 | 0.333 | 0.710 | 0.663 |

### All-benign

| source \ target | cic-ids2017 | cse-cic-ids2018 | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|
| cic-ids2017 | 0.000 | 0.000 | 0.000 | 0.000 |
| cse-cic-ids2018 | 0.000 | 0.000 | 0.000 | 0.000 |
| unsw-nb15 | 0.000 | 0.000 | 0.000 | 0.000 |
| uwf_zeekdata | 0.000 | 0.000 | 0.000 | 0.000 |

### Off-diagonal: XGBoost F1 minus best of (all-attack, stratified random, logistic regression)

| source \ target | cic-ids2017 | cse-cic-ids2018 | unsw-nb15 | uwf_zeekdata |
|---|---|---|---|---|
| cic-ids2017 | – | -0.415 | -0.707 | -0.663 |
| cse-cic-ids2018 | -0.445 | – | -0.685 | -0.653 |
| unsw-nb15 | -0.281 | -0.093 | – | -0.157 |
| uwf_zeekdata | +0.036 | -0.000 | -0.352 | – |
