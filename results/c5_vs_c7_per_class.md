# Common-5 vs Common-7 per class (sqrt_balanced, 10 repeats)

Rare = mean test share < 1%. Δ = C7 − C5. `*` = Holm-adjusted p < 0.05 (Nadeau-Bengio corrected paired t-test; Holm over 168 per-class tests). Columns are recall, with F1 in the last column.

## Group summary (macro mean of per-class Δ)

| Dataset | Model | Group | #classes | mean Δ recall | mean Δ precision | mean Δ F1 | #classes with significant Δ F1 |
|---|---|---|---|---|---|---|---|
| unsw-nb15 | cascaded | majority | 5 | +0.0033 | +0.0050 | +0.0043 | 0 |
| unsw-nb15 | cascaded | rare | 2 | +0.0033 | -0.0037 | +0.0031 | 0 |
| unsw-nb15 | unified | majority | 5 | +0.0036 | +0.0041 | +0.0040 | 0 |
| unsw-nb15 | unified | rare | 2 | +0.0014 | +0.0065 | +0.0027 | 0 |
| uwf_zeekdata | cascaded | majority | 3 | -0.0061 | +0.0280 | +0.0105 | 3 |
| uwf_zeekdata | cascaded | rare | 2 | +0.2744 | -0.0435 | +0.0866 | 1 |
| uwf_zeekdata | unified | majority | 3 | -0.0125 | +0.0399 | +0.0138 | 3 |
| uwf_zeekdata | unified | rare | 2 | +0.2683 | -0.0369 | +0.0839 | 1 |
| cic-ids2017 | cascaded | majority | 4 | +0.0035 | +0.0086 | +0.0062 | 3 |
| cic-ids2017 | cascaded | rare | 5 | +0.1151 | +0.1722 | +0.1062 | 0 |
| cic-ids2017 | unified | majority | 4 | +0.0034 | +0.0108 | +0.0073 | 3 |
| cic-ids2017 | unified | rare | 5 | +0.0573 | +0.0853 | +0.0642 | 1 |
| cse-cic-ids2018 | cascaded | majority | 6 | +0.0126 | +0.0328 | +0.0242 | 5 |
| cse-cic-ids2018 | cascaded | rare | 1 | +0.0227 | +0.1145 | +0.0407 | 0 |
| cse-cic-ids2018 | unified | majority | 6 | +0.0131 | +0.0273 | +0.0286 | 6 |
| cse-cic-ids2018 | unified | rare | 1 | +0.0562 | -0.0047 | -0.0059 | 0 |

## Per class

| Dataset | Model | Class | Group | test share | recall C5 → C7 (Δ) | F1 C5 → C7 (Δ) |
|---|---|---|---|---|---|---|
| unsw-nb15 | cascaded | BENIGN | majority | 44.919% | 0.803 → 0.811 (+0.008) | 0.865 → 0.870 (+0.005) |
| unsw-nb15 | cascaded | Botnet | rare | 0.053% | 0.647 → 0.651 (+0.004) | 0.428 → 0.434 (+0.006) |
| unsw-nb15 | cascaded | DoS | majority | 4.937% | 0.702 → 0.704 (+0.002) | 0.453 → 0.456 (+0.003) |
| unsw-nb15 | cascaded | Exploitation | majority | 14.031% | 0.635 → 0.640 (+0.005) | 0.660 → 0.670 (+0.010) |
| unsw-nb15 | cascaded | Infiltration | rare | 0.714% | 0.065 → 0.067 (+0.002) | 0.097 → 0.097 (+0.001) |
| unsw-nb15 | cascaded | Other | majority | 30.271% | 0.854 → 0.856 (+0.002) | 0.816 → 0.820 (+0.003) |
| unsw-nb15 | cascaded | Probe/Reconnaissance | majority | 5.075% | 0.695 → 0.695 (+0.000) | 0.716 → 0.717 (+0.001) |
| unsw-nb15 | unified | BENIGN | majority | 44.919% | 0.766 → 0.769 (+0.003) | 0.843 → 0.846 (+0.003) |
| unsw-nb15 | unified | Botnet | rare | 0.053% | 0.662 → 0.666 (+0.004) | 0.444 → 0.450 (+0.006) |
| unsw-nb15 | unified | DoS | majority | 4.937% | 0.702 → 0.705 (+0.004) | 0.450 → 0.454 (+0.005) |
| unsw-nb15 | unified | Exploitation | majority | 14.031% | 0.626 → 0.634 (+0.008) | 0.663 → 0.671 (+0.008) |
| unsw-nb15 | unified | Infiltration | rare | 0.714% | 0.067 → 0.066 (-0.001) | 0.096 → 0.096 (-0.000) |
| unsw-nb15 | unified | Other | majority | 30.271% | 0.865 → 0.868 (+0.003) | 0.811 → 0.813 (+0.002) |
| unsw-nb15 | unified | Probe/Reconnaissance | majority | 5.075% | 0.695 → 0.694 (-0.000) | 0.654 → 0.656 (+0.002) |
| uwf_zeekdata | cascaded | BENIGN | majority | 50.464% | 0.997 → 0.998 (+0.001*) | 0.996 → 0.999 (+0.003*) |
| uwf_zeekdata | cascaded | Credential/Access Attack | majority | 45.882% | 0.999 → 1.000 (+0.001*) | 1.000 → 1.000 (+0.000*) |
| uwf_zeekdata | cascaded | Infiltration | rare | 0.243% | 0.999 → 0.999 (+0.000) | 0.999 → 1.000 (+0.000) |
| uwf_zeekdata | cascaded | Other | rare | 0.348% | 0.341 → 0.889 (+0.549*) | 0.408 → 0.581 (+0.173*) |
| uwf_zeekdata | cascaded | Probe/Reconnaissance | majority | 3.063% | 0.889 → 0.869 (-0.020) | 0.877 → 0.905 (+0.028*) |
| uwf_zeekdata | unified | BENIGN | majority | 50.464% | 0.993 → 0.998 (+0.004*) | 0.995 → 0.999 (+0.004*) |
| uwf_zeekdata | unified | Credential/Access Attack | majority | 45.882% | 0.999 → 1.000 (+0.001*) | 1.000 → 1.000 (+0.000*) |
| uwf_zeekdata | unified | Infiltration | rare | 0.243% | 0.999 → 0.999 (+0.000) | 0.999 → 1.000 (+0.001) |
| uwf_zeekdata | unified | Other | rare | 0.348% | 0.348 → 0.884 (+0.537*) | 0.412 → 0.579 (+0.167*) |
| uwf_zeekdata | unified | Probe/Reconnaissance | majority | 3.063% | 0.911 → 0.869 (-0.042*) | 0.867 → 0.905 (+0.038*) |
| cic-ids2017 | cascaded | BENIGN | majority | 80.301% | 0.990 → 0.994 (+0.004*) | 0.993 → 0.996 (+0.002*) |
| cic-ids2017 | cascaded | Botnet | rare | 0.069% | 0.480 → 0.573 (+0.093) | 0.572 → 0.597 (+0.025) |
| cic-ids2017 | cascaded | Brute Force | rare | 0.542% | 0.902 → 0.904 (+0.002) | 0.942 → 0.945 (+0.003) |
| cic-ids2017 | cascaded | DDoS | majority | 4.523% | 0.998 → 0.999 (+0.000) | 0.997 → 0.999 (+0.002*) |
| cic-ids2017 | cascaded | DoS | majority | 8.926% | 0.979 → 0.989 (+0.009*) | 0.952 → 0.972 (+0.020*) |
| cic-ids2017 | cascaded | Exploitation | rare | 0.000% | 0.800 → 0.900 (+0.100) | 0.867 → 0.933 (+0.067) |
| cic-ids2017 | cascaded | Infiltration | rare | 0.001% | 0.157 → 0.514 (+0.357) | 0.235 → 0.626 (+0.391) |
| cic-ids2017 | cascaded | Probe/Reconnaissance | majority | 5.614% | 0.998 → 0.999 (+0.001) | 0.995 → 0.995 (+0.001) |
| cic-ids2017 | cascaded | Web Attack | rare | 0.024% | 0.000 → 0.023 (+0.023) | 0.000 → 0.045 (+0.045) |
| cic-ids2017 | unified | BENIGN | majority | 80.301% | 0.981 → 0.986 (+0.005*) | 0.989 → 0.992 (+0.003*) |
| cic-ids2017 | unified | Botnet | rare | 0.069% | 0.624 → 0.623 (-0.001) | 0.538 → 0.540 (+0.002) |
| cic-ids2017 | unified | Brute Force | rare | 0.542% | 0.926 → 0.935 (+0.009) | 0.847 → 0.858 (+0.010) |
| cic-ids2017 | unified | DDoS | majority | 4.523% | 0.999 → 0.999 (+0.001*) | 0.997 → 0.999 (+0.002*) |
| cic-ids2017 | unified | DoS | majority | 8.926% | 0.986 → 0.992 (+0.006*) | 0.946 → 0.970 (+0.024*) |
| cic-ids2017 | unified | Exploitation | rare | 0.000% | 0.900 → 0.900 (+0.000) | 0.933 → 0.933 (+0.000) |
| cic-ids2017 | unified | Infiltration | rare | 0.001% | 0.457 → 0.686 (+0.229) | 0.406 → 0.708 (+0.302*) |
| cic-ids2017 | unified | Probe/Reconnaissance | majority | 5.614% | 0.998 → 0.999 (+0.001*) | 0.995 → 0.995 (+0.000) |
| cic-ids2017 | unified | Web Attack | rare | 0.024% | 0.782 → 0.832 (+0.050) | 0.072 → 0.079 (+0.007) |
| cse-cic-ids2018 | cascaded | BENIGN | majority | 80.021% | 0.981 → 0.991 (+0.010*) | 0.978 → 0.984 (+0.006*) |
| cse-cic-ids2018 | cascaded | Botnet | majority | 2.170% | 0.988 → 0.990 (+0.002*) | 0.994 → 0.995 (+0.001*) |
| cse-cic-ids2018 | cascaded | Brute Force | majority | 1.413% | 0.997 → 0.997 (+0.000) | 0.998 → 0.998 (+0.000) |
| cse-cic-ids2018 | cascaded | DDoS | majority | 11.652% | 0.927 → 0.938 (+0.011*) | 0.929 → 0.955 (+0.026*) |
| cse-cic-ids2018 | cascaded | DoS | majority | 2.952% | 0.910 → 0.939 (+0.028*) | 0.749 → 0.820 (+0.071*) |
| cse-cic-ids2018 | cascaded | Infiltration | majority | 1.779% | 0.015 → 0.039 (+0.024*) | 0.029 → 0.070 (+0.042*) |
| cse-cic-ids2018 | cascaded | Web Attack | rare | 0.013% | 0.373 → 0.396 (+0.023) | 0.518 → 0.558 (+0.041) |
| cse-cic-ids2018 | unified | BENIGN | majority | 80.021% | 0.974 → 0.986 (+0.012*) | 0.975 → 0.982 (+0.007*) |
| cse-cic-ids2018 | unified | Botnet | majority | 2.170% | 0.989 → 0.991 (+0.002*) | 0.994 → 0.995 (+0.001*) |
| cse-cic-ids2018 | unified | Brute Force | majority | 1.413% | 0.997 → 0.998 (+0.001*) | 0.998 → 0.997 (-0.002*) |
| cse-cic-ids2018 | unified | DDoS | majority | 11.652% | 0.929 → 0.937 (+0.007*) | 0.924 → 0.953 (+0.029*) |
| cse-cic-ids2018 | unified | DoS | majority | 2.952% | 0.921 → 0.934 (+0.013*) | 0.738 → 0.816 (+0.078*) |
| cse-cic-ids2018 | unified | Infiltration | majority | 1.779% | 0.037 → 0.079 (+0.043*) | 0.065 → 0.123 (+0.059*) |
| cse-cic-ids2018 | unified | Web Attack | rare | 0.013% | 0.584 → 0.640 (+0.056*) | 0.143 → 0.137 (-0.006) |
