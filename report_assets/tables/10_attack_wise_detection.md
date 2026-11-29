# Attack-category detection and benign false positives

Unlabeled fractional rates remain fractions unless the column explicitly states percent; changes are signed, not evidence of significance.

| experiment | model | model display name | attack category | records | flagged malicious | missed attacks | detection recall | benign false positive rate | held out category |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| standard | random_forest | Random Forest | BENIGN | 31636 | 54 | 0 | Unavailable | 0.00170692 | False |
| standard | random_forest | Random Forest | Bot | 215 | 211 | 4 | 0.981395 | Unavailable | False |
| standard | random_forest | Random Forest | DDoS | 2106 | 2103 | 3 | 0.998575 | Unavailable | False |
| standard | random_forest | Random Forest | DoS GoldenEye | 340 | 340 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | DoS Hulk | 2777 | 2774 | 3 | 0.99892 | Unavailable | False |
| standard | random_forest | Random Forest | DoS Slowhttptest | 264 | 264 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | FTP-Patator | 274 | 274 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | Infiltration | 7 | 6 | 1 | 0.857143 | Unavailable | False |
| standard | random_forest | Random Forest | PortScan | 1540 | 1540 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | SSH-Patator | 234 | 234 | 0 | 1 | Unavailable | False |
| standard | random_forest | Random Forest | Web Attack - Brute Force | 207 | 206 | 1 | 0.995169 | Unavailable | False |
| standard | random_forest | Random Forest | Web Attack - Sql Injection | 4 | 3 | 1 | 0.75 | Unavailable | False |
| standard | random_forest | Random Forest | Web Attack - XSS | 131 | 129 | 2 | 0.984733 | Unavailable | False |
| standard | xgboost | XGBoost | BENIGN | 31636 | 40 | 0 | Unavailable | 0.00126438 | False |
| standard | xgboost | XGBoost | Bot | 215 | 206 | 9 | 0.95814 | Unavailable | False |
| standard | xgboost | XGBoost | DDoS | 2106 | 2102 | 4 | 0.998101 | Unavailable | False |
| standard | xgboost | XGBoost | DoS GoldenEye | 340 | 338 | 2 | 0.994118 | Unavailable | False |
| standard | xgboost | XGBoost | DoS Hulk | 2777 | 2775 | 2 | 0.99928 | Unavailable | False |
| standard | xgboost | XGBoost | DoS Slowhttptest | 264 | 264 | 0 | 1 | Unavailable | False |
| standard | xgboost | XGBoost | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| standard | xgboost | XGBoost | FTP-Patator | 274 | 273 | 1 | 0.99635 | Unavailable | False |
| standard | xgboost | XGBoost | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | xgboost | XGBoost | Infiltration | 7 | 6 | 1 | 0.857143 | Unavailable | False |
| standard | xgboost | XGBoost | PortScan | 1540 | 1540 | 0 | 1 | Unavailable | False |
| standard | xgboost | XGBoost | SSH-Patator | 234 | 233 | 1 | 0.995726 | Unavailable | False |
| standard | xgboost | XGBoost | Web Attack - Brute Force | 207 | 206 | 1 | 0.995169 | Unavailable | False |
| standard | xgboost | XGBoost | Web Attack - Sql Injection | 4 | 4 | 0 | 1 | Unavailable | False |
| standard | xgboost | XGBoost | Web Attack - XSS | 131 | 129 | 2 | 0.984733 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | BENIGN | 31636 | 2017 | 0 | Unavailable | 0.0637565 | False |
| standard | isolation_forest | Isolation Forest | Bot | 215 | 2 | 213 | 0.00930233 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | DDoS | 2106 | 1209 | 897 | 0.574074 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | DoS GoldenEye | 340 | 189 | 151 | 0.555882 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | DoS Hulk | 2777 | 2453 | 324 | 0.883327 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | DoS Slowhttptest | 264 | 214 | 50 | 0.810606 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | DoS slowloris | 266 | 156 | 110 | 0.586466 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | FTP-Patator | 274 | 0 | 274 | 0 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | Infiltration | 7 | 7 | 0 | 1 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | PortScan | 1540 | 4 | 1536 | 0.0025974 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | SSH-Patator | 234 | 0 | 234 | 0 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | Web Attack - Brute Force | 207 | 11 | 196 | 0.0531401 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | Web Attack - Sql Injection | 4 | 0 | 4 | 0 | Unavailable | False |
| standard | isolation_forest | Isolation Forest | Web Attack - XSS | 131 | 2 | 129 | 0.0152672 | Unavailable | False |
| standard | autoencoder | Autoencoder | BENIGN | 31636 | 1688 | 0 | Unavailable | 0.0533569 | False |
| standard | autoencoder | Autoencoder | Bot | 215 | 2 | 213 | 0.00930233 | Unavailable | False |
| standard | autoencoder | Autoencoder | DDoS | 2106 | 1302 | 804 | 0.618234 | Unavailable | False |
| standard | autoencoder | Autoencoder | DoS GoldenEye | 340 | 241 | 99 | 0.708824 | Unavailable | False |
| standard | autoencoder | Autoencoder | DoS Hulk | 2777 | 2442 | 335 | 0.879366 | Unavailable | False |
| standard | autoencoder | Autoencoder | DoS Slowhttptest | 264 | 252 | 12 | 0.954545 | Unavailable | False |
| standard | autoencoder | Autoencoder | DoS slowloris | 266 | 161 | 105 | 0.605263 | Unavailable | False |
| standard | autoencoder | Autoencoder | FTP-Patator | 274 | 0 | 274 | 0 | Unavailable | False |
| standard | autoencoder | Autoencoder | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | autoencoder | Autoencoder | Infiltration | 7 | 5 | 2 | 0.714286 | Unavailable | False |
| standard | autoencoder | Autoencoder | PortScan | 1540 | 139 | 1401 | 0.0902597 | Unavailable | False |
| standard | autoencoder | Autoencoder | SSH-Patator | 234 | 1 | 233 | 0.0042735 | Unavailable | False |
| standard | autoencoder | Autoencoder | Web Attack - Brute Force | 207 | 11 | 196 | 0.0531401 | Unavailable | False |
| standard | autoencoder | Autoencoder | Web Attack - Sql Injection | 4 | 0 | 4 | 0 | Unavailable | False |
| standard | autoencoder | Autoencoder | Web Attack - XSS | 131 | 4 | 127 | 0.0305344 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | BENIGN | 31636 | 42 | 0 | Unavailable | 0.0013276 | False |
| standard | rf_if | Random Forest + Isolation Forest | Bot | 215 | 203 | 12 | 0.944186 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | DDoS | 2106 | 2102 | 4 | 0.998101 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | DoS GoldenEye | 340 | 340 | 0 | 1 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | DoS Hulk | 2777 | 2772 | 5 | 0.998199 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | DoS Slowhttptest | 264 | 264 | 0 | 1 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | FTP-Patator | 274 | 273 | 1 | 0.99635 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | Infiltration | 7 | 6 | 1 | 0.857143 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | PortScan | 1540 | 1540 | 0 | 1 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | SSH-Patator | 234 | 233 | 1 | 0.995726 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | Web Attack - Brute Force | 207 | 206 | 1 | 0.995169 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | Web Attack - Sql Injection | 4 | 3 | 1 | 0.75 | Unavailable | False |
| standard | rf_if | Random Forest + Isolation Forest | Web Attack - XSS | 131 | 129 | 2 | 0.984733 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | BENIGN | 31636 | 39 | 0 | Unavailable | 0.00123277 | False |
| standard | xgb_if | XGBoost + Isolation Forest | Bot | 215 | 206 | 9 | 0.95814 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | DDoS | 2106 | 2102 | 4 | 0.998101 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | DoS GoldenEye | 340 | 339 | 1 | 0.997059 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | DoS Hulk | 2777 | 2775 | 2 | 0.99928 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | DoS Slowhttptest | 264 | 264 | 0 | 1 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | FTP-Patator | 274 | 273 | 1 | 0.99635 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | Infiltration | 7 | 6 | 1 | 0.857143 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | PortScan | 1540 | 1540 | 0 | 1 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | SSH-Patator | 234 | 233 | 1 | 0.995726 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | Web Attack - Brute Force | 207 | 206 | 1 | 0.995169 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | Web Attack - Sql Injection | 4 | 4 | 0 | 1 | Unavailable | False |
| standard | xgb_if | XGBoost + Isolation Forest | Web Attack - XSS | 131 | 129 | 2 | 0.984733 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | BENIGN | 31636 | 43 | 0 | Unavailable | 0.00135921 | False |
| standard | rf_ae | Random Forest + Autoencoder | Bot | 215 | 208 | 7 | 0.967442 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | DDoS | 2106 | 2102 | 4 | 0.998101 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | DoS GoldenEye | 340 | 340 | 0 | 1 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | DoS Hulk | 2777 | 2772 | 5 | 0.998199 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | DoS Slowhttptest | 264 | 264 | 0 | 1 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | FTP-Patator | 274 | 273 | 1 | 0.99635 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | Infiltration | 7 | 6 | 1 | 0.857143 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | PortScan | 1540 | 1540 | 0 | 1 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | SSH-Patator | 234 | 233 | 1 | 0.995726 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | Web Attack - Brute Force | 207 | 206 | 1 | 0.995169 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | Web Attack - Sql Injection | 4 | 3 | 1 | 0.75 | Unavailable | False |
| standard | rf_ae | Random Forest + Autoencoder | Web Attack - XSS | 131 | 129 | 2 | 0.984733 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | BENIGN | 31636 | 53 | 0 | Unavailable | 0.00167531 | False |
| unseen_attack | random_forest | Random Forest | Bot | 215 | 213 | 2 | 0.990698 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | DDoS | 10530 | 6702 | 3828 | 0.636467 | Unavailable | True |
| unseen_attack | random_forest | Random Forest | DoS GoldenEye | 340 | 337 | 3 | 0.991176 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | DoS Hulk | 2777 | 2773 | 4 | 0.99856 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | DoS Slowhttptest | 264 | 262 | 2 | 0.992424 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | DoS slowloris | 266 | 264 | 2 | 0.992481 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | FTP-Patator | 274 | 274 | 0 | 1 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | Infiltration | 7 | 5 | 2 | 0.714286 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | PortScan | 1540 | 1539 | 1 | 0.999351 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | SSH-Patator | 234 | 234 | 0 | 1 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | Web Attack - Brute Force | 207 | 207 | 0 | 1 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | Web Attack - Sql Injection | 4 | 4 | 0 | 1 | Unavailable | False |
| unseen_attack | random_forest | Random Forest | Web Attack - XSS | 131 | 130 | 1 | 0.992366 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | BENIGN | 31636 | 34 | 0 | Unavailable | 0.00107472 | False |
| unseen_attack | xgboost | XGBoost | Bot | 215 | 212 | 3 | 0.986047 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | DDoS | 10530 | 6441 | 4089 | 0.611681 | Unavailable | True |
| unseen_attack | xgboost | XGBoost | DoS GoldenEye | 340 | 337 | 3 | 0.991176 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | DoS Hulk | 2777 | 2774 | 3 | 0.99892 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | DoS Slowhttptest | 264 | 263 | 1 | 0.996212 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | FTP-Patator | 274 | 274 | 0 | 1 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | Infiltration | 7 | 3 | 4 | 0.428571 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | PortScan | 1540 | 1537 | 3 | 0.998052 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | SSH-Patator | 234 | 232 | 2 | 0.991453 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | Web Attack - Brute Force | 207 | 207 | 0 | 1 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | Web Attack - Sql Injection | 4 | 3 | 1 | 0.75 | Unavailable | False |
| unseen_attack | xgboost | XGBoost | Web Attack - XSS | 131 | 131 | 0 | 1 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | BENIGN | 31636 | 1555 | 0 | Unavailable | 0.0491529 | False |
| unseen_attack | isolation_forest | Isolation Forest | Bot | 215 | 2 | 213 | 0.00930233 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | DDoS | 10530 | 5296 | 5234 | 0.502944 | Unavailable | True |
| unseen_attack | isolation_forest | Isolation Forest | DoS GoldenEye | 340 | 138 | 202 | 0.405882 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | DoS Hulk | 2777 | 2406 | 371 | 0.866403 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | DoS Slowhttptest | 264 | 213 | 51 | 0.806818 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | DoS slowloris | 266 | 156 | 110 | 0.586466 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | FTP-Patator | 274 | 0 | 274 | 0 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | Infiltration | 7 | 5 | 2 | 0.714286 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | PortScan | 1540 | 1 | 1539 | 0.000649351 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | SSH-Patator | 234 | 0 | 234 | 0 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | Web Attack - Brute Force | 207 | 13 | 194 | 0.0628019 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | Web Attack - Sql Injection | 4 | 0 | 4 | 0 | Unavailable | False |
| unseen_attack | isolation_forest | Isolation Forest | Web Attack - XSS | 131 | 6 | 125 | 0.0458015 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | BENIGN | 31636 | 790 | 0 | Unavailable | 0.0249716 | False |
| unseen_attack | autoencoder | Autoencoder | Bot | 215 | 2 | 213 | 0.00930233 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | DDoS | 10530 | 6275 | 4255 | 0.595916 | Unavailable | True |
| unseen_attack | autoencoder | Autoencoder | DoS GoldenEye | 340 | 206 | 134 | 0.605882 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | DoS Hulk | 2777 | 2399 | 378 | 0.863882 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | DoS Slowhttptest | 264 | 251 | 13 | 0.950758 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | DoS slowloris | 266 | 169 | 97 | 0.635338 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | FTP-Patator | 274 | 0 | 274 | 0 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | Infiltration | 7 | 5 | 2 | 0.714286 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | PortScan | 1540 | 6 | 1534 | 0.0038961 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | SSH-Patator | 234 | 0 | 234 | 0 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | Web Attack - Brute Force | 207 | 13 | 194 | 0.0628019 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | Web Attack - Sql Injection | 4 | 0 | 4 | 0 | Unavailable | False |
| unseen_attack | autoencoder | Autoencoder | Web Attack - XSS | 131 | 7 | 124 | 0.0534351 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | BENIGN | 31636 | 38 | 0 | Unavailable | 0.00120116 | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | Bot | 215 | 208 | 7 | 0.967442 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | DDoS | 10530 | 6699 | 3831 | 0.636182 | Unavailable | True |
| unseen_attack | rf_if | Random Forest + Isolation Forest | DoS GoldenEye | 340 | 337 | 3 | 0.991176 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | DoS Hulk | 2777 | 2768 | 9 | 0.996759 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | DoS Slowhttptest | 264 | 262 | 2 | 0.992424 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | DoS slowloris | 266 | 264 | 2 | 0.992481 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | FTP-Patator | 274 | 274 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | Infiltration | 7 | 5 | 2 | 0.714286 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | PortScan | 1540 | 1538 | 2 | 0.998701 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | SSH-Patator | 234 | 232 | 2 | 0.991453 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | Web Attack - Brute Force | 207 | 207 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | Web Attack - Sql Injection | 4 | 3 | 1 | 0.75 | Unavailable | False |
| unseen_attack | rf_if | Random Forest + Isolation Forest | Web Attack - XSS | 131 | 130 | 1 | 0.992366 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | BENIGN | 31636 | 38 | 0 | Unavailable | 0.00120116 | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | Bot | 215 | 212 | 3 | 0.986047 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | DDoS | 10530 | 6620 | 3910 | 0.62868 | Unavailable | True |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | DoS GoldenEye | 340 | 337 | 3 | 0.991176 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | DoS Hulk | 2777 | 2775 | 2 | 0.99928 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | DoS Slowhttptest | 264 | 263 | 1 | 0.996212 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | DoS slowloris | 266 | 266 | 0 | 1 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | FTP-Patator | 274 | 274 | 0 | 1 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | Infiltration | 7 | 4 | 3 | 0.571429 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | PortScan | 1540 | 1537 | 3 | 0.998052 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | SSH-Patator | 234 | 232 | 2 | 0.991453 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | Web Attack - Brute Force | 207 | 207 | 0 | 1 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | Web Attack - Sql Injection | 4 | 4 | 0 | 1 | Unavailable | False |
| unseen_attack | xgb_if | XGBoost + Isolation Forest | Web Attack - XSS | 131 | 131 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | BENIGN | 31636 | 40 | 0 | Unavailable | 0.00126438 | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | Bot | 215 | 209 | 6 | 0.972093 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | DDoS | 10530 | 6699 | 3831 | 0.636182 | Unavailable | True |
| unseen_attack | rf_ae | Random Forest + Autoencoder | DoS GoldenEye | 340 | 337 | 3 | 0.991176 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | DoS Hulk | 2777 | 2770 | 7 | 0.997479 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | DoS Slowhttptest | 264 | 262 | 2 | 0.992424 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | DoS slowloris | 266 | 264 | 2 | 0.992481 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | FTP-Patator | 274 | 274 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | Heartbleed | 2 | 2 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | Infiltration | 7 | 5 | 2 | 0.714286 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | PortScan | 1540 | 1538 | 2 | 0.998701 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | SSH-Patator | 234 | 232 | 2 | 0.991453 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | Web Attack - Brute Force | 207 | 207 | 0 | 1 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | Web Attack - Sql Injection | 4 | 3 | 1 | 0.75 | Unavailable | False |
| unseen_attack | rf_ae | Random Forest + Autoencoder | Web Attack - XSS | 131 | 130 | 1 | 0.992366 | Unavailable | False |

Sources: [attack_wise_performance.csv](../../results/comparison/phase4/attack_wise_performance.csv).

CSV retains original fractional rates; Markdown percentage columns are labeled explicitly.
