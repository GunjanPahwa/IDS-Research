# Repeated-experiment summary

mean ± std over repeats (95% CI in brackets). Test: Nadeau-Bengio corrected paired t-test, Holm-adjusted across all 70 tests listed below, alpha = 0.05. `*` = significant after Holm.

## Headline (sqrt_balanced)

| Dataset | Space | Repeats | Stage 1 F1 | Stage 1 FPR | Two-stage Macro-F1 | Unified Macro-F1 | Δ (two-stage − unified) | p (Holm) |
|---|---|---|---|---|---|---|---|---|
| cic-ids2017 | Common-5 | 10 | 0.9730 ± 0.0003 | 0.0096 ± 0.0001 | 0.7281 ± 0.0271 | 0.7471 ± 0.0235 | -0.0190 | 1 |
| cic-ids2017 | Common-7 | 10 | 0.9825 ± 0.0003 | 0.0060 ± 0.0002 | 0.7898 ± 0.0234 | 0.7861 ± 0.0209 | +0.0037 | 1 |
| cse-cic-ids2018 | Common-5 | 10 | 0.9093 ± 0.0006 | 0.0191 ± 0.0006 | 0.7421 ± 0.0045 | 0.6911 ± 0.0008 | +0.0510* | 2.94e-07 |
| cse-cic-ids2018 | Common-7 | 10 | 0.9336 ± 0.0003 | 0.0087 ± 0.0002 | 0.7687 ± 0.0089 | 0.7148 ± 0.0012 | +0.0539* | 0.000112 |
| kdd99 | Common-5 | 10 | 0.9997 ± 0.0000 | 0.0005 ± 0.0000 | 0.6025 ± 0.0373 | 0.7077 ± 0.0417 | -0.1052 | 0.417 |
| nsl-kdd | Common-5 | 10 | 0.8083 ± 0.0222 | 0.0376 ± 0.0016 | 0.3000 ± 0.0191 | 0.3125 ± 0.0271 | -0.0125 | 1 |
| unsw-nb15 | Common-5 | 10 | 0.9035 ± 0.0020 | 0.1973 ± 0.0061 | 0.5763 ± 0.0084 | 0.5658 ± 0.0124 | +0.0105 | 1 |
| unsw-nb15 | Common-7 | 10 | 0.9062 ± 0.0022 | 0.1894 ± 0.0061 | 0.5803 ± 0.0110 | 0.5695 ± 0.0130 | +0.0108 | 1 |
| uwf_zeekdata | Common-5 | 10 | 0.9960 ± 0.0001 | 0.0034 ± 0.0003 | 0.8561 ± 0.0036 | 0.8545 ± 0.0029 | +0.0015 | 1 |
| uwf_zeekdata | Common-7 | 10 | 0.9987 ± 0.0000 | 0.0025 ± 0.0001 | 0.8970 ± 0.0018 | 0.8964 ± 0.0022 | +0.0006 | 1 |

## Weighting sensitivity (Macro-F1, mean ± std)

| Dataset | Space | Scheme | Two-stage | Unified | Stage 1 F1 | Stage 1 FPR |
|---|---|---|---|---|---|---|
| cic-ids2017 | Common-5 | balanced | 0.7415 ± 0.0257 | 0.6398 ± 0.0253 | 0.9672 ± 0.0004 | 0.0138 ± 0.0003 |
| cic-ids2017 | Common-5 | none | 0.7203 ± 0.0149 | 0.7532 ± 0.0367 | 0.9733 ± 0.0004 | 0.0069 ± 0.0003 |
| cic-ids2017 | Common-5 | sqrt_balanced | 0.7281 ± 0.0271 | 0.7471 ± 0.0235 | 0.9730 ± 0.0003 | 0.0096 ± 0.0001 |
| cic-ids2017 | Common-7 | balanced | 0.7952 ± 0.0210 | 0.6643 ± 0.0293 | 0.9803 ± 0.0002 | 0.0077 ± 0.0001 |
| cic-ids2017 | Common-7 | none | 0.7818 ± 0.0212 | 0.8024 ± 0.0286 | 0.9833 ± 0.0003 | 0.0043 ± 0.0001 |
| cic-ids2017 | Common-7 | sqrt_balanced | 0.7898 ± 0.0234 | 0.7861 ± 0.0209 | 0.9825 ± 0.0003 | 0.0060 ± 0.0002 |
| cse-cic-ids2018 | Common-5 | balanced | 0.6850 ± 0.0027 | 0.6322 ± 0.0028 | 0.9014 ± 0.0004 | 0.0262 ± 0.0004 |
| cse-cic-ids2018 | Common-5 | none | 0.7198 ± 0.0166 | 0.7431 ± 0.0060 | 0.9123 ± 0.0002 | 0.0124 ± 0.0002 |
| cse-cic-ids2018 | Common-5 | sqrt_balanced | 0.7421 ± 0.0045 | 0.6911 ± 0.0008 | 0.9093 ± 0.0006 | 0.0191 ± 0.0006 |
| cse-cic-ids2018 | Common-7 | balanced | 0.6960 ± 0.0014 | 0.6521 ± 0.0014 | 0.9256 ± 0.0004 | 0.0145 ± 0.0002 |
| cse-cic-ids2018 | Common-7 | none | 0.7565 ± 0.0108 | 0.7723 ± 0.0038 | 0.9347 ± 0.0001 | 0.0046 ± 0.0001 |
| cse-cic-ids2018 | Common-7 | sqrt_balanced | 0.7687 ± 0.0089 | 0.7148 ± 0.0012 | 0.9336 ± 0.0003 | 0.0087 ± 0.0002 |
| kdd99 | Common-5 | balanced | 0.5136 ± 0.0224 | 0.6161 ± 0.0202 | 0.9997 ± 0.0000 | 0.0005 ± 0.0000 |
| kdd99 | Common-5 | none | 0.6034 ± 0.0686 | 0.7010 ± 0.0345 | 0.9997 ± 0.0000 | 0.0006 ± 0.0001 |
| kdd99 | Common-5 | sqrt_balanced | 0.6025 ± 0.0373 | 0.7077 ± 0.0417 | 0.9997 ± 0.0000 | 0.0005 ± 0.0000 |
| nsl-kdd | Common-5 | balanced | 0.3147 ± 0.0442 | 0.3691 ± 0.0435 | 0.8119 ± 0.0160 | 0.0377 ± 0.0015 |
| nsl-kdd | Common-5 | none | 0.3089 ± 0.0440 | 0.3126 ± 0.0544 | 0.8120 ± 0.0188 | 0.0377 ± 0.0016 |
| nsl-kdd | Common-5 | sqrt_balanced | 0.3000 ± 0.0191 | 0.3125 ± 0.0271 | 0.8083 ± 0.0222 | 0.0376 ± 0.0016 |
| unsw-nb15 | Common-5 | balanced | 0.5720 ± 0.0162 | 0.5474 ± 0.0148 | 0.9165 ± 0.0018 | 0.1277 ± 0.0048 |
| unsw-nb15 | Common-5 | none | 0.5164 ± 0.0131 | 0.5312 ± 0.0165 | 0.8841 ± 0.0021 | 0.2862 ± 0.0066 |
| unsw-nb15 | Common-5 | sqrt_balanced | 0.5763 ± 0.0084 | 0.5658 ± 0.0124 | 0.9035 ± 0.0020 | 0.1973 ± 0.0061 |
| unsw-nb15 | Common-7 | balanced | 0.5781 ± 0.0168 | 0.5542 ± 0.0140 | 0.9185 ± 0.0019 | 0.1233 ± 0.0055 |
| unsw-nb15 | Common-7 | none | 0.5234 ± 0.0130 | 0.5373 ± 0.0156 | 0.8856 ± 0.0025 | 0.2825 ± 0.0061 |
| unsw-nb15 | Common-7 | sqrt_balanced | 0.5803 ± 0.0110 | 0.5695 ± 0.0130 | 0.9062 ± 0.0022 | 0.1894 ± 0.0061 |
| uwf_zeekdata | Common-5 | balanced | 0.8237 ± 0.0034 | 0.7965 ± 0.0023 | 0.9960 ± 0.0001 | 0.0035 ± 0.0003 |
| uwf_zeekdata | Common-5 | none | 0.8520 ± 0.0037 | 0.8530 ± 0.0037 | 0.9960 ± 0.0001 | 0.0034 ± 0.0002 |
| uwf_zeekdata | Common-5 | sqrt_balanced | 0.8561 ± 0.0036 | 0.8545 ± 0.0029 | 0.9960 ± 0.0001 | 0.0034 ± 0.0003 |
| uwf_zeekdata | Common-7 | balanced | 0.8861 ± 0.0025 | 0.8861 ± 0.0032 | 0.9987 ± 0.0000 | 0.0025 ± 0.0001 |
| uwf_zeekdata | Common-7 | none | 0.8893 ± 0.0035 | 0.8841 ± 0.0037 | 0.9987 ± 0.0000 | 0.0025 ± 0.0001 |
| uwf_zeekdata | Common-7 | sqrt_balanced | 0.8970 ± 0.0018 | 0.8964 ± 0.0022 | 0.9987 ± 0.0000 | 0.0025 ± 0.0001 |

## All tests

| Dataset | Space | Scheme | Comparison | mean diff | t | p | p (Holm) | sig |
|---|---|---|---|---|---|---|---|---|
| cic-ids2017 | Common-5 | balanced | cascaded vs unified (Macro-F1) | +0.1017 | 6.66 | 9.28e-05 | 0.00455 | yes |
| cic-ids2017 | Common-5 | none | cascaded vs unified (Macro-F1) | -0.0329 | -1.76 | 0.112 | 1 | no |
| cic-ids2017 | Common-5 | sqrt_balanced | cascaded vs unified (Macro-F1) | -0.0190 | -1.22 | 0.255 | 1 | no |
| cic-ids2017 | Common-5 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0078 | 0.60 | 0.564 | 1 | no |
| cic-ids2017 | Common-5 | sqrt_balanced vs none | unified Macro-F1 | -0.0061 | -0.33 | 0.748 | 1 | no |
| cic-ids2017 | Common-5 | sqrt_balanced vs balanced | cascaded Macro-F1 | -0.0134 | -1.10 | 0.302 | 1 | no |
| cic-ids2017 | Common-5 | sqrt_balanced vs balanced | unified Macro-F1 | +0.1074 | 8.63 | 1.2e-05 | 0.000636 | yes |
| cic-ids2017 | Common-7 | balanced | cascaded vs unified (Macro-F1) | +0.1310 | 8.97 | 8.74e-06 | 0.000489 | yes |
| cic-ids2017 | Common-7 | none | cascaded vs unified (Macro-F1) | -0.0206 | -2.11 | 0.0643 | 1 | no |
| cic-ids2017 | Common-7 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0037 | 0.57 | 0.584 | 1 | no |
| cic-ids2017 | Common-7 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0080 | 1.13 | 0.287 | 1 | no |
| cic-ids2017 | Common-7 | sqrt_balanced vs none | unified Macro-F1 | -0.0164 | -1.44 | 0.185 | 1 | no |
| cic-ids2017 | Common-7 | sqrt_balanced vs balanced | cascaded Macro-F1 | -0.0054 | -1.07 | 0.314 | 1 | no |
| cic-ids2017 | Common-7 | sqrt_balanced vs balanced | unified Macro-F1 | +0.1218 | 9.69 | 4.64e-06 | 0.000264 | yes |
| cse-cic-ids2018 | Common-5 | balanced | cascaded vs unified (Macro-F1) | +0.0527 | 21.92 | 4.04e-09 | 2.62e-07 | yes |
| cse-cic-ids2018 | Common-5 | none | cascaded vs unified (Macro-F1) | -0.0232 | -2.11 | 0.0641 | 1 | no |
| cse-cic-ids2018 | Common-5 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0510 | 21.60 | 4.6e-09 | 2.94e-07 | yes |
| cse-cic-ids2018 | Common-5 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0223 | 2.54 | 0.0316 | 1 | no |
| cse-cic-ids2018 | Common-5 | sqrt_balanced vs none | unified Macro-F1 | -0.0520 | -15.88 | 6.86e-08 | 4.32e-06 | yes |
| cse-cic-ids2018 | Common-5 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0571 | 15.28 | 9.59e-08 | 5.95e-06 | yes |
| cse-cic-ids2018 | Common-5 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0589 | 28.40 | 4.05e-10 | 2.67e-08 | yes |
| cse-cic-ids2018 | Common-7 | balanced | cascaded vs unified (Macro-F1) | +0.0439 | 49.51 | 2.8e-12 | 1.93e-10 | yes |
| cse-cic-ids2018 | Common-7 | none | cascaded vs unified (Macro-F1) | -0.0158 | -2.79 | 0.0212 | 0.741 | no |
| cse-cic-ids2018 | Common-7 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0539 | 10.79 | 1.9e-06 | 0.000112 | yes |
| cse-cic-ids2018 | Common-7 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0122 | 1.90 | 0.0902 | 1 | no |
| cse-cic-ids2018 | Common-7 | sqrt_balanced vs none | unified Macro-F1 | -0.0575 | -30.79 | 1.97e-10 | 1.34e-08 | yes |
| cse-cic-ids2018 | Common-7 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0727 | 13.19 | 3.43e-07 | 2.09e-05 | yes |
| cse-cic-ids2018 | Common-7 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0627 | 57.00 | 7.93e-13 | 5.55e-11 | yes |
| kdd99 | Common-5 | balanced | cascaded vs unified (Macro-F1) | -0.1025 | -11.09 | 1.5e-06 | 8.99e-05 | yes |
| kdd99 | Common-5 | none | cascaded vs unified (Macro-F1) | -0.0976 | -3.62 | 0.00559 | 0.229 | no |
| kdd99 | Common-5 | sqrt_balanced | cascaded vs unified (Macro-F1) | -0.1052 | -3.21 | 0.0107 | 0.417 | no |
| kdd99 | Common-5 | sqrt_balanced vs none | cascaded Macro-F1 | -0.0009 | -0.02 | 0.982 | 1 | no |
| kdd99 | Common-5 | sqrt_balanced vs none | unified Macro-F1 | +0.0067 | 0.24 | 0.816 | 1 | no |
| kdd99 | Common-5 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0889 | 4.17 | 0.00242 | 0.104 | no |
| kdd99 | Common-5 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0916 | 3.29 | 0.00932 | 0.373 | no |
| nsl-kdd | Common-5 | balanced | cascaded vs unified (Macro-F1) | -0.0544 | -2.12 | 0.0635 | 1 | no |
| nsl-kdd | Common-5 | none | cascaded vs unified (Macro-F1) | -0.0037 | -0.19 | 0.852 | 1 | no |
| nsl-kdd | Common-5 | sqrt_balanced | cascaded vs unified (Macro-F1) | -0.0125 | -1.11 | 0.297 | 1 | no |
| nsl-kdd | Common-5 | sqrt_balanced vs none | cascaded Macro-F1 | -0.0090 | -0.36 | 0.728 | 1 | no |
| nsl-kdd | Common-5 | sqrt_balanced vs none | unified Macro-F1 | -0.0001 | -0.00 | 0.997 | 1 | no |
| nsl-kdd | Common-5 | sqrt_balanced vs balanced | cascaded Macro-F1 | -0.0148 | -0.59 | 0.567 | 1 | no |
| nsl-kdd | Common-5 | sqrt_balanced vs balanced | unified Macro-F1 | -0.0566 | -2.55 | 0.0313 | 1 | no |
| unsw-nb15 | Common-5 | balanced | cascaded vs unified (Macro-F1) | +0.0246 | 4.34 | 0.00189 | 0.0851 | no |
| unsw-nb15 | Common-5 | none | cascaded vs unified (Macro-F1) | -0.0148 | -1.47 | 0.176 | 1 | no |
| unsw-nb15 | Common-5 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0105 | 1.63 | 0.137 | 1 | no |
| unsw-nb15 | Common-5 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0599 | 7.73 | 2.92e-05 | 0.00149 | yes |
| unsw-nb15 | Common-5 | sqrt_balanced vs none | unified Macro-F1 | +0.0346 | 2.85 | 0.0189 | 0.701 | no |
| unsw-nb15 | Common-5 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0043 | 0.47 | 0.653 | 1 | no |
| unsw-nb15 | Common-5 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0184 | 2.55 | 0.0312 | 1 | no |
| unsw-nb15 | Common-7 | balanced | cascaded vs unified (Macro-F1) | +0.0239 | 3.96 | 0.00329 | 0.138 | no |
| unsw-nb15 | Common-7 | none | cascaded vs unified (Macro-F1) | -0.0139 | -1.84 | 0.0992 | 1 | no |
| unsw-nb15 | Common-7 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0108 | 2.07 | 0.0688 | 1 | no |
| unsw-nb15 | Common-7 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0570 | 7.28 | 4.65e-05 | 0.00232 | yes |
| unsw-nb15 | Common-7 | sqrt_balanced vs none | unified Macro-F1 | +0.0322 | 2.84 | 0.0195 | 0.701 | no |
| unsw-nb15 | Common-7 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0022 | 0.25 | 0.811 | 1 | no |
| unsw-nb15 | Common-7 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0153 | 2.12 | 0.0627 | 1 | no |
| uwf_zeekdata | Common-5 | balanced | cascaded vs unified (Macro-F1) | +0.0272 | 9.73 | 4.49e-06 | 0.000261 | yes |
| uwf_zeekdata | Common-5 | none | cascaded vs unified (Macro-F1) | -0.0010 | -5.43 | 0.000416 | 0.0191 | yes |
| uwf_zeekdata | Common-5 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0015 | 1.12 | 0.29 | 1 | no |
| uwf_zeekdata | Common-5 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0041 | 3.19 | 0.011 | 0.419 | no |
| uwf_zeekdata | Common-5 | sqrt_balanced vs none | unified Macro-F1 | +0.0015 | 1.18 | 0.268 | 1 | no |
| uwf_zeekdata | Common-5 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0324 | 8.71 | 1.12e-05 | 0.000615 | yes |
| uwf_zeekdata | Common-5 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0580 | 30.78 | 1.97e-10 | 1.34e-08 | yes |
| uwf_zeekdata | Common-7 | balanced | cascaded vs unified (Macro-F1) | +0.0000 | 0.01 | 0.996 | 1 | no |
| uwf_zeekdata | Common-7 | none | cascaded vs unified (Macro-F1) | +0.0052 | 5.61 | 0.000329 | 0.0155 | yes |
| uwf_zeekdata | Common-7 | sqrt_balanced | cascaded vs unified (Macro-F1) | +0.0006 | 1.49 | 0.172 | 1 | no |
| uwf_zeekdata | Common-7 | sqrt_balanced vs none | cascaded Macro-F1 | +0.0077 | 4.33 | 0.00191 | 0.0851 | no |
| uwf_zeekdata | Common-7 | sqrt_balanced vs none | unified Macro-F1 | +0.0122 | 6.28 | 0.000144 | 0.00692 | yes |
| uwf_zeekdata | Common-7 | sqrt_balanced vs balanced | cascaded Macro-F1 | +0.0109 | 8.05 | 2.11e-05 | 0.0011 | yes |
| uwf_zeekdata | Common-7 | sqrt_balanced vs balanced | unified Macro-F1 | +0.0103 | 8.70 | 1.12e-05 | 0.000615 | yes |
