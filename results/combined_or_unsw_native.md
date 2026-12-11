# XGBoost OR autoencoder at matched combined FPR (UNSW-NB15 native, thresholds chosen on validation only)

Validation = 20% stratified split of train (same as the autoencoder). XGBoost retrained on the other 80%. Target FPR applies to validation benign flows; test FPR is what actually happened.

| Target FPR | Model | val FPR | val recall | **test FPR** | **test recall** | test precision | recall Botnet (n=44) | recall DoS (n=4,089) | recall Exploitation (n=11,510) | recall Infiltration (n=583) | recall Other (n=24,933) | recall Probe/Reconnaissance (n=4,173) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1% | XGBoost alone | 0.0100 | 0.8804 | 0.0339 | 0.9053 | 0.9703 | 0.955 | 0.971 | 0.958 | 0.976 | 0.857 | 0.975 |
| 1% | Autoencoder alone | 0.0100 | 0.3410 | 0.0195 | 0.2647 | 0.9433 | 0.023 | 0.073 | 0.052 | 0.051 | 0.441 | 0.019 |
| 1% | XGBoost OR autoencoder | 0.0100 | 0.8805 | 0.0339 | 0.9053 | 0.9703 | 0.955 | 0.971 | 0.958 | 0.976 | 0.857 | 0.975 |
| 5% | XGBoost alone | 0.0500 | 0.9544 | 0.1771 | 0.9714 | 0.8705 | 1.000 | 0.998 | 0.992 | 0.998 | 0.953 | 0.994 |
| 5% | Autoencoder alone | 0.0500 | 0.6684 | 0.0900 | 0.6714 | 0.9014 | 0.318 | 0.787 | 0.461 | 0.907 | 0.814 | 0.258 |
| 5% | XGBoost OR autoencoder | 0.0500 | 0.9544 | 0.1771 | 0.9714 | 0.8705 | 1.000 | 0.998 | 0.992 | 0.998 | 0.953 | 0.994 |
| 10% | XGBoost alone | 0.1000 | 0.9842 | 0.2921 | 0.9910 | 0.8061 | 1.000 | 1.000 | 0.997 | 1.000 | 0.985 | 0.998 |
| 10% | Autoencoder alone | 0.1000 | 0.7444 | 0.1683 | 0.7556 | 0.8462 | 0.682 | 0.844 | 0.670 | 0.921 | 0.846 | 0.342 |
| 10% | XGBoost OR autoencoder | 0.1000 | 0.9842 | 0.2921 | 0.9910 | 0.8061 | 1.000 | 1.000 | 0.997 | 1.000 | 0.985 | 0.998 |
