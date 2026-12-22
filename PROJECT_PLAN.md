# Phish-Net project plan

Given a URL, predict one of four dataset labels: `benign`, `phishing`, `malware` or `defacement`. Use the same classifier for a typed URL and each URL extracted from a file. Treat URLs as text throughout.

## Ready to reuse

- [x] **DONE** Condense [EDA](notebooks/eda.ipynb) and move overlap checks to optional section 7 of [training](notebooks/train_and_test.ipynb).

- [x] **DONE** Simplify [EDA](notebooks/eda.ipynb), [training inputs](notebooks/train_and_test.ipynb) and [scanning](streamlit_app.py). Nonblank, non-comment Python lines in the app, modules and notebook code cells fell from 1,664 to 1,442 (13.34%). All 62 tests passed. The 40,000 feature rows, folds and predicted classes on 12,007 inputs matched the pre-refactor checkout.

- [x] **DONE** Compare 18 versus 16 inputs on the [previous 40k sample](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/processed/malicious_urls_40k_difficulty_weighted.csv). Retain both features. All four non-GNB models missed more phishing as benign on the historical test and grouped folds.

<details>
<summary>Joint removal of at_count and host_has_punycode</summary>

Same Phase 9 settings and seed 42. Reused saved fold controls, verified all five test matrices and refitted 16-input pipelines from scratch. Accuracy/macro F1 in percent. C uses five stratified folds on 28,000 training rows. G uses five domain folds on 27,889 eligible rows including all 934 difficult URLs. SD is population SD.

| Model | Split | Folds 1 to 5 | Mean | SD |
|---|---|---|---|---|
| GNB 18 | C | 49.73/49.73 49.05/49.44 50.59/50.88 51.02/51.63 48.89/49.92 | 49.86/50.32 | 0.83/0.81 |
| GNB 18 | G | 50.92/50.34 48.88/49.70 41.81/36.64 50.39/51.46 53.14/54.49 | 49.03/48.53 | 3.86/6.17 |
| GNB 16 | C | 54.41/54.97 53.05/53.70 54.23/54.95 55.07/55.71 53.21/53.85 | 54.00/54.64 | 0.76/0.76 |
| GNB 16 | G | 57.12/58.17 52.50/53.22 47.70/43.23 56.64/57.03 55.52/56.45 | 53.90/53.62 | 3.49/5.45 |
| Tree 18 | C | 75.89/77.26 74.96/76.19 76.45/77.76 76.27/77.55 76.16/77.55 | 75.95/77.26 | 0.52/0.56 |
| Tree 18 | G | 67.57/68.79 62.57/63.46 54.99/52.86 69.46/70.51 66.11/67.53 | 64.14/64.63 | 5.10/6.33 |
| Tree 16 | C | 75.98/77.34 74.91/76.12 76.30/77.65 76.32/77.65 76.21/77.61 | 75.95/77.27 | 0.53/0.59 |
| Tree 16 | G | 67.00/68.27 62.64/63.43 54.92/52.60 69.81/70.88 65.81/67.19 | 64.03/64.47 | 5.10/6.40 |
| RF 18 | C | 80.11/81.35 78.21/79.57 79.52/80.82 80.30/81.58 79.23/80.56 | 79.47/80.78 | 0.74/0.70 |
| RF 18 | G | 71.92/73.08 70.60/70.77 62.33/60.05 74.88/75.82 71.95/73.04 | 70.34/70.55 | 4.24/5.49 |
| RF 16 | C | 80.00/81.25 78.50/79.84 79.75/81.04 79.95/81.26 79.38/80.69 | 79.51/80.81 | 0.55/0.53 |
| RF 16 | G | 71.64/72.80 70.36/70.53 65.21/64.96 74.56/75.48 71.43/72.60 | 70.64/71.27 | 3.05/3.53 |
| XGB 18 | C | 80.09/81.28 78.71/80.05 80.13/81.38 80.48/81.75 79.02/80.33 | 79.69/80.96 | 0.69/0.65 |
| XGB 18 | G | 69.97/71.53 71.44/71.60 62.66/60.48 74.25/75.30 72.33/73.39 | 70.13/70.46 | 3.98/5.18 |
| XGB 16 | C | 79.91/81.14 78.80/80.14 79.71/81.02 80.48/81.77 79.36/80.65 | 79.65/80.94 | 0.56/0.54 |
| XGB 16 | G | 70.13/71.70 71.26/71.39 62.57/60.39 74.50/75.60 72.13/73.19 | 70.12/70.46 | 4.04/5.25 |
| SVM 18 | C | 77.09/78.28 75.29/76.55 76.68/77.88 76.77/78.03 76.20/77.44 | 76.40/77.63 | 0.63/0.61 |
| SVM 18 | G | 68.21/70.00 70.02/70.19 65.37/64.96 69.82/71.14 71.70/72.61 | 69.03/69.78 | 2.14/2.58 |
| SVM 16 | C | 77.05/78.24 75.32/76.58 76.54/77.71 76.77/78.04 76.20/77.41 | 76.38/77.60 | 0.60/0.58 |
| SVM 16 | G | 68.11/69.89 69.97/70.11 65.37/64.97 69.88/71.19 71.47/72.41 | 68.96/69.71 | 2.09/2.54 |

Reused historical test (12,000) and [external panel](data/external/phase11.csv) (1,000). Errors are false alerts / malicious passed / phishing passed. Recall order is benign / defacement / phishing / malware. Only 41 historical test rows had either feature active. XGBoost got 32 of those right with both features and 19 without them.

| Model | Test | Errors | Recall % | External | Errors | Recall % |
|---|---|---|---|---|---|---|
| GNB 18 | 49.24/49.81 | 2228/1239/523 | 40.729/88.464/22.139/54.249 | 50.40/49.20 | 190/83/77 | 24/66/21.6/90 |
| GNB 16 | 53.47/53.93 | 3000/524/172 | 20.192/57.825/88.304/54.378 | 44.90/37.03 | 235/18/17 | 6/0/83.6/90 |
| Tree 18 | 76.44/77.68 | 1093/952/551 | 70.923/79.206/72.876/86.996 | 49.00/48.05 | 137/152/90 | 45.2/21.2/40.8/88.8 |
| Tree 16 | 76.33/77.55 | 1114/953/556 | 70.364/79.17/72.97/87.21 | 49.10/47.92 | 133/156/90 | 46.8/19.2/41.6/88.8 |
| RF 18 | 79.83/81.09 | 935/851/454 | 75.126/82.439/78.708/85.88 | 52.80/52.08 | 149/152/83 | 40.4/19.2/62.8/88.8 |
| RF 16 | 79.72/81.00 | 940/851/463 | 74.993/82.55/78.269/86.052 | 53.30/52.38 | 144/153/81 | 42.4/18.8/63.2/88.8 |
| XGB 18 | 79.78/81.06 | 1012/785/426 | 73.078/83.431/79.774/86.352 | 52.40/51.41 | 154/136/76 | 38.4/18.8/62.8/89.6 |
| XGB 16 | 79.63/80.93 | 1010/803/438 | 73.131/82.954/79.617/86.266 | 52.20/51.10 | 154/141/78 | 38.4/18/62.4/90 |
| SVM 18 | 76.28/77.45 | 1087/996/433 | 71.083/75.79/77.172/83.991 | 49.30/45.72 | 169/149/70 | 32.4/6/66.4/92.4 |
| SVM 16 | 76.29/77.47 | 1077/1011/443 | 71.349/75.863/77.015/83.777 | 49.20/45.65 | 169/150/70 | 32.4/6/66.4/92 |

</details>

- [x] **DONE** Select [inner782](https://github.com/noorkh0090/Phish-Net/blob/3e5c5f7a864dffb45e7f3688e41ae0de448301eb/docs/INNER_PAGE_CANDIDATE_ADOPTION_2026-12-16.md) as the experimental data candidate. Keep 16,000 benign, 12,000 phishing, 6,000 defacement and 6,000 malware, including the 782 benign inner-page swaps. Retain the 18-input control and default decision rule. Exclude the 560-swap variant.
- [x] **DONE** Verified the private inner782 SHA-256 and [compared class balance, 20,000 replacements, both changes and the exact upload](report/data-comparison.md) across the five Standard models. The upload contains 20,064 new rows. See the subsequent B adoption below.
- [x] **DONE** Adopt [sample B](data/README.md) with 20,000 retained and 20,000 new URLs. Regenerated the 18 features, [EDA](notebooks/eda.ipynb), [five fitted pipelines](artifacts/models/), fixed pair and [results](artifacts/results.json). The [training notebook](notebooks/train_and_test.ipynb) selected XGBoost by validation macro F1 (72.02%). The comparison above used frozen settings.
- [x] **DONE** Screen Standard features on the [previous 40k sample](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/processed/malicious_urls_40k_difficulty_weighted.csv). Results below.

<details>
<summary>Standard feature screen on the current corpus, 17 Dec 2026</summary>

Exploratory only. Input SHA-256 `0074f91547fadf2f5bf988e2e183307cfd7ff4c0e63f1fdffc2734bac7dbcde8`. The inner782 file was unavailable. No replacement, tuning or export. Reused the [notebook](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb) sections 12 and 14, Phase 9 pipeline settings, saved 18-input fold matrices, seed 42 and fold-local preprocessing. Verified the original saved models against their test matrices. Stratified 70/30 had 0 equivalent addresses but 7,416 of 12,000 test rows shared domain groups with training. Inner stratified folds shared 7, 9, 6, 2 and 4 address rows respectively. Domain folds use 27,889 eligible development rows, excluding 24 conflicting rows per the established protocol. No grouped outer scores.

22 adds longest host label and path segment lengths and host and encoded path digit counts. 37 adds existing evaluation groups A, B and composition. 150 and 549 append 128 or 512 binary character 3-4 grams to 22 or 37 respectively. Strip web prefixes, lowercase, minimum 40 training documents and chi-squared selection within each fit. Each accuracy/F1 pair is in percent with macro averaging. Means and population SD use folds rounded to two decimals. Extra numeric and text screens target grouped validation, with a dash for unrun stratified CV.

| Model and inputs | Domain folds 1 to 5 | Mean | SD | Stratified folds 1 to 5 | Mean | SD |
|---|---|---|---|---|---|---|
| GNB 18 | 50.92/50.34 48.88/49.70 41.81/36.64 50.39/51.46 53.14/54.49 | 49.03/48.53 | 3.86/6.17 | 49.73/49.73 49.05/49.44 50.59/50.88 51.02/51.63 48.89/49.92 | 49.86/50.32 | 0.84/0.81 |
| GNB 22 | 45.51/45.06 42.57/42.43 37.07/31.25 44.99/44.94 48.23/48.89 | 43.67/42.51 | 3.76/6.00 | 42.86/41.97 43.73/43.75 44.43/44.22 43.77/43.42 44.95/45.38 | 43.95/43.75 | 0.71/1.11 |
| Tree 18 | 67.57/68.79 62.57/63.46 54.99/52.86 69.46/70.51 66.11/67.53 | 64.14/64.63 | 5.10/6.33 | 75.89/77.26 74.96/76.19 76.45/77.76 76.27/77.55 76.16/77.55 | 75.95/77.26 | 0.53/0.56 |
| Tree 22 | 70.49/71.57 65.58/66.15 61.24/61.14 72.05/72.86 69.41/70.66 | 67.75/68.48 | 3.89/4.31 | 77.00/78.20 75.57/76.78 77.02/78.16 77.55/78.76 76.88/78.02 | 76.80/77.98 | 0.66/0.65 |
| RF 18 | 71.92/73.08 70.60/70.77 62.33/60.05 74.88/75.82 71.95/73.04 | 70.34/70.55 | 4.24/5.49 | 80.11/81.35 78.21/79.57 79.52/80.82 80.30/81.57 79.23/80.56 | 79.47/80.77 | 0.74/0.70 |
| RF 22 | 71.73/72.94 72.23/72.18 66.32/66.02 75.99/76.85 72.53/73.62 | 71.76/72.32 | 3.11/3.53 | 81.73/82.91 80.29/81.52 80.80/82.02 81.39/82.62 80.95/82.18 | 81.03/82.25 | 0.50/0.48 |
| RF 37 | 76.69/77.73 74.75/74.65 63.07/57.81 79.02/79.86 74.68/75.62 | 73.64/73.13 | 5.52/7.87 | - | - | - |
| XGB 18 | 69.97/71.53 71.44/71.60 62.66/60.48 74.25/75.30 72.33/73.39 | 70.13/70.46 | 3.98/5.18 | 80.09/81.28 78.71/80.05 80.12/81.38 80.48/81.75 79.02/80.33 | 79.68/80.96 | 0.69/0.65 |
| XGB 22 | 69.43/70.70 73.14/73.26 65.01/62.48 77.68/78.42 73.92/74.87 | 71.84/71.95 | 4.30/5.35 | 83.88/84.97 81.75/82.96 82.71/83.82 82.75/83.86 82.55/83.70 | 82.73/83.86 | 0.68/0.64 |
| XGB 37 | 78.16/79.19 75.13/75.10 63.82/58.63 79.02/79.92 75.65/76.60 | 74.36/73.89 | 5.47/7.82 | - | - | - |
| XGB 150 | 80.79/81.86 76.96/77.23 69.30/68.11 80.11/81.01 77.72/78.66 | 76.98/77.37 | 4.09/4.92 | - | - | - |
| XGB 549 | 84.95/85.77 81.06/80.93 85.57/86.70 83.92/84.37 83.91/84.47 | 83.88/84.45 | 1.55/1.96 | 90.11/90.86 89.41/90.21 89.45/90.12 89.77/90.48 89.29/90.05 | 89.61/90.34 | 0.30/0.30 |
| SVM 18 | 68.21/70.00 70.02/70.19 65.37/64.96 69.82/71.14 71.70/72.61 | 69.02/69.78 | 2.14/2.58 | 77.09/78.28 75.29/76.55 76.68/77.88 76.77/78.03 76.20/77.44 | 76.41/77.64 | 0.63/0.61 |
| SVM 22 | 69.00/70.40 72.80/72.77 68.65/68.66 75.08/76.07 73.94/74.71 | 71.89/72.52 | 2.61/2.71 | 80.02/81.18 79.30/80.56 79.30/80.49 80.57/81.76 79.00/80.28 | 79.64/80.85 | 0.57/0.54 |

Historical test and [Phase 11](data/external/phase11.csv) results. Error counts are benign alerts / malicious passed / phishing passed. Recall order is benign / defacement / phishing / malware.

| Model and inputs | Test accuracy/F1 | Test errors | External accuracy/F1 | External errors | External recall (%) |
|---|---|---|---|---|---|
| GNB 18 | 49.24/49.81 | 2228/1239/523 | 50.40/49.20 | 190/83/77 | 24/66/21.6/90 |
| GNB 22 | 43.32/43.07 | 2786/766/308 | 53.00/48.93 | 216/62/62 | 13.6/88/20.4/90 |
| Tree 18 | 76.44/77.68 | 1093/952/551 | 49.00/48.05 | 137/152/90 | 45.2/21.2/40.8/88.8 |
| Tree 22 | 77.78/78.91 | 998/906/549 | 50.50/49.01 | 137/155/84 | 45.2/18.8/50.4/87.6 |
| RF 18 | 79.82/81.09 | 935/851/454 | 52.80/52.08 | 149/152/83 | 40.4/19.2/62.8/88.8 |
| RF 22 | 81.62/82.81 | 827/798/441 | 54.40/53.17 | 130/160/80 | 48/17.2/64/88.4 |
| RF 37 | 84.89/85.91 | 638/736/445 | 55.70/54.57 | 129/150/75 | 48.4/20.4/65.6/88.4 |
| XGB 18 | 79.78/81.06 | 1012/785/426 | 52.40/51.41 | 154/136/76 | 38.4/18.8/62.8/89.6 |
| XGB 22 | 83.24/84.33 | 816/697/401 | 53.80/52.52 | 149/140/84 | 40.4/19.2/65.2/90.4 |
| XGB 37 | 85.97/86.90 | 633/641/439 | 53.30/51.27 | 147/129/58 | 41.2/18.8/64/89.2 |
| XGB 150 | 85.49/86.57 | 671/656/433 | 60.30/56.50 | 75/167/78 | 70/10.4/68/92.8 |
| XGB 549 | 89.62/90.34 | 402/524/385 | 53.30/50.95 | 120/144/75 | 52/13.2/53.6/94.4 |
| SVM 18 | 76.28/77.45 | 1087/996/433 | 49.30/45.72 | 169/149/70 | 32.4/6/66.4/92.4 |
| SVM 22 | 79.43/80.64 | 945/919/464 | 50.00/48.73 | 167/178/97 | 33.2/15.6/60/91.2 |

Second XGBoost check on 800 different groups from the same source pools. Exclude all Phase 11 groups from section 14's one-per-group sample, shuffle with seed 117 and take 200 per class. Ordered comma-joined origin ID SHA-256 `b742204c88266a9824b30026f92435107ceff703068c86a11eeeace661bf4dc9`. Only 18 benign roots versus 125 in Phase 11. Neither sample establishes independent real-world performance.

| Inputs | Accuracy/F1 | Errors | Recall (%) |
|---|---|---|---|
| 18 | 56.62/54.26 | 113/99/52 | 43.5/16.5/69.5/97 |
| 22 | 57.38/55.82 | 111/103/58 | 44.5/22.5/65.5/97 |
| 37 | 52.88/49.18 | 122/85/38 | 39/11/64.5/97 |
| 150 | 53.00/50.27 | 126/123/61 | 37/11/67/97 |
| 549 | 47.50/44.95 | 132/118/63 | 34/9.5/48.5/98 |

Keep the 18 inputs. No configuration reached 80% on grouped folds and 60% on both external panels. No paired internal and external improvement exceeded 10 percentage points.

</details>

- [x] **DONE** Phase 11 [Standard external challenge, section 14](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb) and [frozen panel](data/external/phase11.csv). 1,000 distinct domain groups, 250 per class. All 5,000 predictions match Standard. 62 tests passed. Published benign proxies and incomplete incident provenance limit final claims. Independent verification of legitimate downloads remains open.
- [x] **DONE** Phase 10 [Standard audit, importance, pruning, replacements and tuning](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb) section 13. Verified stored metrics and [regression checks](tests/test_model_runtime.py). Completed 800 paired fold fits on 27,889 eligible rows, including the full 934 group. No alternative met all predeclared criteria. Keep the five Phase 9 models and 18 inputs. Plus and ensemble frozen.
- Verified Standard URL, CSV column selection, PDF, TXT, exported predictions, displayed scores and temporary default training with AppTest. Verified phish locally and ran phishtest (62 passed). Two malformed records remain preserved. No independent external evaluation.

- [x] **DONE** Phase 9 [optimization and refit, section 12](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb), [five models](artifacts/models/), [results](artifacts/results.json), [importance](report/feature-importance.png) and [optional pair](notebooks/xgboost_random_forest.ipynb). Frozen 40,000 rows and 18 features. Seed 42 with the same 28,000 training rows, median imputation and scaling inside each fold. Evaluated 11 configurations including the five prior grid winners. No feature, weighting, dataset or interface changes.
- XGBoost won mean course CV macro-F1 with 0.809599 versus 0.809545 before. Depth 6, 300 trees, learning rate 0.15. Four other models retained their settings. Historical test F1 fell to 0.81063. Grouped F1 was 0.70459 with 3,004 malicious passes. All 934 target rows remained in Fold 3. No independent external claim.
- Executed in fresh kernels via jupyter_client, checked the five staged pipelines, compared the saved results table in both modes with AppTest, then verified local phish and phishplus scans, results and the Plus pair using the Streamlit agent API. Fixed float rounding in returned probabilities and Windows export permissions. phishtest passed all 61 tests. git diff --check passed. Live deployment remains unverified.

- [x] **DONE** Phase 8 [shared scans, exports and session training](README.md#local-setup) and [section 11 comparison](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb). Verified both modes, all four input paths, CSV exports, Standard session training, Plus controls and 61 tests. Exactly 30 development fits. Phase 9 retains the 18 inputs and updates the fitted pipelines.

- [x] **DONE** Phase 7 [model and feature review](docs/FEATURE_VALIDATION.md#phase-7-review) and [URL-only feature extraction](streamlit_app.py). Verified both local modes and 61 tests. Phase 8 supersedes the earlier training layout. See Phase 8 for the executed comparison.

- [x] **DONE** Phase 6 [Standard and Plus modes](README.md#local-setup). Direct deployment defaults to Standard with URL prediction and saved results. Both modes verified locally with all 61 suite tests passing.
- [x] **DONE** Phase 6 [paired grouped validation](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb) section 10. Retain unweighted 18 inputs. B improved every fold but lacks benign executable coverage. C increased false alerts and malicious passes.

- [x] **DONE** [Core, extended and test commands](README.md#local-setup) and [archived EDA sections 6 and 7](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/eda.ipynb). Verified both app modes, saved pipelines and 61 tests. All 934 Fold 3 addresses retained. No retraining.

- [x] **DONE** Phase 4 [EDA section 5](notebooks/eda.ipynb) and [training section 9](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb). Compared the same five grouped folds with 18, 19 and 23 inputs. Fold 3 retained its 934-row group. Keep 18 deployed. Suffix length improved every fold's F1 but added 245 malicious passes.
- Verification used the project Python with `-B -m unittest discover -s tests` (61 passed), Python stdin with jupyter_client for the two fresh-kernel sections and Streamlit AppTest for local sign-in, scan, results and lab views. Loaded five saved models and the optional pair. Checked notebook syntax and links and ran `git diff --check`. Skipped the full historical grid, artifact export and live deployment check. Historical scores remain separate from independent evaluation.

- [x] **DONE** Phase 3 [input fixes and grouped XGBoost validation](docs/FEATURE_VALIDATION.md). The suffix-only addition improved F1 across all five folds but increased phishing passes. Kept the deployed schema unchanged.

- [x] **DONE** Phase 2 [data quality and collision analysis](docs/DATA_QUALITY_AND_COLLISIONS.md). Compared URL-only candidates on grouped training rows and simulated exclusions in memory. No deployment changes.

- [x] **DONE** Repository cleanup and path checks. Verified the [feature export](src/feature_extractor.py) against all 40,000 rows, checked the [compressed forest](artifacts/models/random_forest.joblib) for prediction parity and ran the [39 tests](tests/) and local Streamlit smoke checks.

- [x] **DONE** Project setup and Streamlit entrypoint. [Setup](README.md) Dependency synchronization is recorded below.
- [x] **DONE** Cleaned data and balanced working sample of 20,000 URLs (5,000 per class). [Data and preparation audit](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#historical-preparation-audit)
- [x] **DONE** Step-by-step data exploration. The [EDA notebook](notebooks/eda.ipynb) inspects column types and summaries, checks missing values and duplicates, and explains class balance, URL lengths, and prefix handling. See the [distribution charts](notebooks/figures/sample_distributions.png) and [IQR and P99 boxplots](notebooks/figures/url_length_outliers.png).
- [x] **DONE** One shared extractor returns 18 numeric features in `FEATURE_COLUMNS` order. [Code](src/feature_extractor.py) and [tests](tests/test_feature_extractor.py)

## Project structure

```text
Phish-Net/
├── streamlit_app.py              # B: demo sign-in, Predict, Data and results, Train model
├── src/
│   ├── feature_extractor.py      # A: one URL → 18 features; batch CSV export
│   ├── file_extractor.py         # B: uploaded CSV/PDF/TXT → URLs with source locations
│   ├── feature_importance.py     # Feature importance heatmap
│   ├── model_runtime.py          # Load saved pipelines and predict on ordered features
│   ├── cli.py                    # phish, phishplus and phishtest
│   ├── evaluation.py             # Offline grouping, quality, collisions and historical candidates
│   └── tuning.py                 # Train experimental models from a labeled upload
├── data/
│   ├── README.md                 # Provenance, file paths and reproduction
│   └── processed/
│       ├── malicious_urls_40k_difficulty_weighted.csv     # Active sample B
│       └── malicious_urls_40k_difficulty_weighted_features.csv  # 18 extracted features
├── notebooks/
│   ├── eda.ipynb                 # Dataset exploration and figures
│   ├── train_and_test.ipynb       # A: training, tuning and final evaluation
│   └── xgboost_random_forest.ipynb         # A: fit and export the tested two-model option
├── artifacts/                    # Generated by the final training run
│   ├── models/                   # Five fitted pipelines and the optional pair
│   └── results.json              # Scores, class/feature order and data for result plots
├── tests/                        # Tests alongside each implemented workflow
└── report/                       # Team explanations and course deliverables
```

## Streamlit interface

Keep the Predict and Data and results tabs in `streamlit_app.py`. In the default Predict mode, the five saved pipelines score every URL and the CV winner supplies the primary prediction. Direct deployment and phish use Standard Mode. Both modes support file scans and session training. Plus adds the pair and advanced training controls. The XGBoost + Random Forest option loads the separately trained pair and returns one combined prediction per URL. Each tab renders when selected. Train model fits a temporary model using the user's labeled CSV and scans the supplied URLs with that fitted model.

| Screen | What the user can do |
| --- | --- |
| 1. Sign in | Enter any name and a made-up password to continue through the demo screen. Manage access to the deployed app in the hosting platform. |
| 2. Predict | Scan a URL with automatic feature extraction. Both modes scan CSV, text-based PDF and TXT files and export predictions to CSV. Show the primary class for each URL and its source row/page where applicable. Expand the results to compare all five predictions. |
| 3. Data and results | Preview the approved dataset and class balance. Show saved CV and test results side by side, the selected model's confusion matrix and ROC curves, and one feature importance heatmap. |
| 4. Train model | Upload a labeled CSV, select one of five classifiers, train with defaults and scan URLs. Plus adds advanced controls. |

## Team progress

| Done | Owner | Task | Deliverable |
| --- | --- | --- | --- |
| [x] **DONE** | A | Export all unscaled features with `python -m src.feature_extractor`. Regenerate after changing feature definitions. | [Feature export instructions](data/README.md). Verified source rows, labels, column order and feature values. The expanded feature export is the current training input. |
| [x] **DONE** | A | In `notebooks/train_and_test.ipynb`, load the exported CSV. Use `FEATURE_COLUMNS` as X and `type` as y. Keep `url` for traceability. Use a fixed stratified 70/30 split (seed 42) and the same five stratified training folds for all models. Fit imputation and scaling inside each fold. Encode categorical inputs if introduced. | [Executed baseline notebook](notebooks/train_and_test.ipynb) with a table for Naive Bayes, Decision Tree, Random Forest, XGBoost and SVM, with mean and standard deviation of accuracy and F1. |
| [x] **DONE** | B | In parallel, build sign-in and the two app views. Use the existing EDA and extractor. Support CSV column selection, PDF text and link annotations, and clear feedback for unreadable files or empty results. | [App](streamlit_app.py), [file extraction](src/file_extractor.py), and [tests](tests/test_file_extractor.py). |
| [x] **DONE** | A | Tune all five models with GridSearchCV on the same training folds. Select by mean CV F1. | [Executed tuning and comparison](notebooks/train_and_test.ipynb) with 11 shortlisted configurations, best parameters, and tuned CV scores. XGBoost ranked first. |
| [x] **DONE** | A | Run training, tuning, final evaluation and export from one notebook. | [Executed notebook](notebooks/train_and_test.ipynb), [saved pipelines](artifacts/models/) and [results](artifacts/results.json). On sample B, XGBoost scored 71.95% accuracy and 72.33% macro F1 on 12,000 exploratory test rows. |
| [x] **DONE** | A | Add one-vs-rest ROC curves and macro ROC-AUC for all five models on the held-out set. | [Notebook evaluation](notebooks/train_and_test.ipynb). Verified four class curves per model against the 12,000 held-out rows using the saved pipelines. |
| [x] **DONE** | B | Preserve the query string when extracting URLs from PDF or text, including URLs with no explicit path. | [Shared text extraction](src/file_extractor.py) and [query-preservation test](tests/test_file_extractor.py). |
| [x] **DONE** | B | Connect the five saved pipelines to a single scan action and show the CV winner's class first. | [App](streamlit_app.py), [batch prediction](src/model_runtime.py), and [runtime tests](tests/test_model_runtime.py). Direct URL, CSV, PDF and TXT flows verified locally. |
| [x] **DONE** | A + B | Restore local XGBoost model loading and return SVM probabilities only when available. | [Rebuilt XGBoost artifact](artifacts/models/xgboost.joblib) and [runtime tests](tests/test_model_runtime.py). |
| [x] **DONE** | B | Skip inputs without a usable web hostname. Show invalid rows separately and display flagged predictions as warnings. | [Runtime regression test](tests/test_model_runtime.py) and [scan UI](streamlit_app.py). |
| [x] **DONE** | A | Normalize omitted root paths in shared extraction, regenerate the feature CSV, and rebuild the five pipelines. | [Extraction tests](tests/test_feature_extractor.py) and [runtime tests](tests/test_model_runtime.py). Equivalent root URL spellings yield identical features and predictions. |
| [x] **DONE** | A | Audit the current preprocessing before comparing root-slash variants. | [Experiment report](report/feature-ablation.md). Reproduced the split and checked the five fold fits. Compared all 18 features on URL pairs before and after scaling, and recorded training coverage for each feature. |
| [x] **DONE** | A | Compare XGBoost with and without the Punycode flag on identical training folds. | [Experiment report](report/feature-ablation.md). Removal reduced false alerts by 9 and added 41 malicious misses. Kept the current feature. |
| [x] **DONE** | A | Compare XGBoost with and without at-sign count on identical training folds. | [Experiment report](report/feature-ablation.md). Removal added 6 false alerts and 36 malicious misses. Kept the current feature. |
| [x] **DONE** | A | Compare XGBoost with and without percent-sign count and document the three ablations. | [Experiment report](report/feature-ablation.md). Removal lowered mean F1 and added 15 malicious misses. Kept the current feature. |
| [x] **DONE** | A | Compare five URL structure features with one removal per XGBoost variant. | [Experiment report](report/feature-ablation.md). Each removal lowered mean F1. Kept the current feature set. |
| [x] **DONE** | A | Compare counting and excluding the root slash with the other 17 features fixed. | [Experiment report](report/feature-ablation.md). Exclusion left homepage false alerts at 320 and added eight homepage misses. Kept the current count. |
| [x] **DONE** | A | Compare five host-related URL features one removal at a time. | [Experiment report](report/feature-ablation.md). Four removals lowered mean F1. The IP flag removal left all 14,000 validation predictions identical. |
| [x] **DONE** | A | Verify whether the IP flag can be removed from the shared feature schema. | [Experiment report](report/feature-ablation.md). Four classifiers changed their predictions. Kept the IP flag. |
| [x] **DONE** | A | Test the final five individual feature removals across all five classifiers. | [Experiment report](report/feature-ablation.md). All 18 individual removals have now been evaluated for XGBoost; the shared feature set was retained. |
| [x] **DONE** | A | Measure errors on unseen homepage hosts and compare benign homepage augmentation with a same-size non-homepage control. | [Experiment report](report/feature-ablation.md). Fewer false alerts came with many more malicious misses. The audit uses disjoint hosts from the same data source. |
| [x] **DONE** | A | Compare matched benign and malicious homepage augmentation with an interior-page control. | [Experiment report](report/feature-ablation.md#balanced-homepage-augmentation). Homepage augmentation reduced false alerts by 27 and added 39 malicious misses. Kept the original XGBoost model. |
| [x] **DONE** | B | Publish and document the initial deployment. | [Live link](https://appapppy-fuemtajyxnwj3moq95qk73.streamlit.app/) and [README](README.md). The initial release was verified previously; the current version and instructor access are tracked in the final-release task. |
| [x] **DONE** | A | Prepare the expanded 40,000-URL sample and connect the new dataset paths. | [previous 40k sample](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/processed/malicious_urls_40k_difficulty_weighted.csv), [class counts](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#expanded-working-sample), and [training notebook](notebooks/train_and_test.ipynb). Verified 40,000 unique URLs, feature export, and a stratified 28,000/12,000 split. |
| [x] **DONE** | A | Train and evaluate the five models on the expanded sample. | [Training notebook](notebooks/train_and_test.ipynb), [saved pipelines](artifacts/models/) and [results](artifacts/results.json). Verified the 28,000/12,000 split, model settings and feature schema. XGBoost reached 81.45% Test F1 on the expanded sample. |
| [x] **DONE** | A | Audit all expanded-sample URLs for malformed hosts, duplicates and label conflicts. | [Audit results](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#url-and-label-audit-of-the-expanded-sample). Prepared a local 39,998-row copy and matching feature CSV. Logged 2 exclusions and 80 rows for review. |
| [x] **DONE** | B | Replace the app password check with demo sign-in. | [App](streamlit_app.py). Verified locally that two different name and demo-password pairs open both app tabs and that empty entries show feedback. |
| [x] **DONE** | A + B | Compare all five models in one feature importance heatmap. | [Notebook](notebooks/train_and_test.ipynb), [image](report/feature-importance.png) and [app](streamlit_app.py) use the mean F1 drop on the same 1,200 test URLs. |
| [ ] | B | Verify the final deployment and instructor access. | The [shared link](https://appapppy-fuemtajyxnwj3moq95qk73.streamlit.app/) redirects unauthenticated visitors to Streamlit sign-in. Verify the final build and the instructor's access in an authorized session. |
| [x] **DONE** | A | Compare saved XGBoost with numeric and character n-gram logistic regression on an external exam. | [Experiment report](report/feature-ablation.md#external-exam-with-url-character-n-grams). Used 100 benign homepages and 100 phishing URLs on distinct unseen hosts. False alerts fell from 88 to 75, while missed phishing alerts rose from 31 to 40. The comparison model missed the success criterion. |
| [x] **DONE** | A | Check whether increasing XGBoost from 200 to 300 or 400 trees improves validation results. | [Tree-count comparison](report/feature-ablation.md#xgboost-tree-count). Both increases raised missed phishing alerts on unseen validation hosts. Kept 200 trees. |
| [x] **DONE** | B | Add a manual hyperparameter lab for the five classifiers with user-supplied training data. | [Tuning lab](streamlit_app.py) and [training logic](src/tuning.py). Includes all notebook grid parameters, additional controls, a stratified 70/30 upload split, and a quick mode capped at 5,000 training rows. Verified fitting and scanning all five classifiers using uploaded data, replacing uploads, and rendering only the active tab. |
| [x] **DONE** | A | Compare the default XGBoost lab settings with one-parameter changes on the balanced sample. | [Validation comparison](report/feature-ablation.md#manual-xgboost-settings-on-the-balanced-sample). Gamma 0.25 reduced overall false alerts and missed phishing alerts by 11 each. Benign homepage false alerts stayed at 68. |
| [x] **DONE** | A | Sweep ten values each for ten XGBoost hyperparameters on the balanced sample. | [Sensitivity chart](report/xgboost-hyperparameter-sensitivity.png) and [held-out comparison](report/feature-ablation.md#xgboost-sweep-across-ten-hyperparameters). The winner by CV reached 79.13% F1. Its held-out F1 was 79.67%, compared with 79.83% for the baseline. |
| [x] **DONE** | A | Compare the ten XGBoost sweep winners with the saved app model on unseen hosts and PDF examples. | [Comparison report](report/feature-ablation.md#external-comparison-of-the-xgboost-sweep-winners). Tested 1,200 labeled URLs on distinct hosts and 16 qualitative PDF examples. The current app had the highest combined F1. |
| [x] **DONE** | A | Compare XGBoost with and without all raw-length IQR outliers in training. | [Full experiment results](report/feature-ablation.md#xgboost-with-url-length-iqr-outliers-removed-from-training). Removing 1,663 training URLs reduced held-out F1 from 81.45% to 78.42% and increased missed phishing alerts from 419 to 581. |
| [x] **DONE** | A | Compare the current XGBoost with 12.5% IQR outliers and a matched same-class regular replacement control. | [Experiment report](report/feature-ablation.md#xgboost-with-125-url-length-iqr-outliers-in-training). Replaced 1,837 training URLs per arm. The enriched fit improved flagged-subset F1 from 79.99% to 85.84%; the baseline retained the best overall F1 and fewest phishing misses. |
| [x] **DONE** | A | Compare XGBoost at a 17.5% outlier training target with the 12.5% target and the current baseline. | [Three-way comparison](report/feature-ablation.md#follow-up-with-a-175-training-target). Test F1 was 80.83% at 17.5%, 81.29% at 12.5%, and 81.45% for the baseline. |
| [x] **DONE** | A | Compare lower outlier training targets of 7.5% and 10% against the existing XGBoost runs. | [Five-way comparison](report/feature-ablation.md#follow-up-with-75-and-10-training-targets). The 10% fit prevented 14 benign-homepage false alerts and missed seven additional phishing URLs versus baseline. |
| [x] **DONE** | A | Measure the exploratory 25% and 37.5% outlier targets for XGBoost. | [High-dose comparison](report/feature-ablation.md#exploratory-runs-at-25-and-375). Both targets reduced missed phishing alerts and increased overall benign false alerts. The 37.5% final fit used up to four URLs per new host. |
| [x] **DONE** | A | Compare the 11.25% midpoint outlier target with the 10% and 12.5% targets. | [Midpoint comparison](report/feature-ablation.md#midpoint-run-at-1125). The midpoint prevented four homepage false alerts and two phishing misses on the reused test split, with lower CV F1 than the baseline. |
| [x] **DONE** | A | Evaluate and adopt the 4,500-equivalent XGBoost training composition in the earlier run. | [Historical experiment](report/feature-ablation.md#midpoint-run-at-1125). The shared training run supersedes the separate XGBoost fit. |
| [x] **DONE** | A | Audit the training and test split for leakage. | [Audit results](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#training-and-test-leakage-audit). Verified the model inputs, fitted preprocessing, and validation folds. Recorded equivalent URL and hostname overlap and prior use of the test split. |
| [x] **DONE** | A | Remove cross-split equivalent addresses and test a small curated homepage sample. | [Updated data and XGBoost comparison](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#homepage-trial). Retained just the raw 40,000-row sample and its matching features. |
| [x] **DONE** | A | Compare shared training data with and without 11.25% URL-length outliers. | [Five-model comparison](report/feature-ablation.md#shared-data-comparison-at-1125-outliers). Random Forest improved slightly and four models scored lower in CV, so the current data were retained. |
| [x] **DONE** | A | Retune and export all five models using the same current training rows. | [Executed notebook](notebooks/train_and_test.ipynb), [saved pipelines](artifacts/models/), and [results](artifacts/results.json). Verified preprocessing statistics against the same 28,000 training rows in all five pipelines and reproduced the test scores. XGBoost won by CV F1 and scored 81.34% test F1. |
| [x] **DONE** | A | Evaluate 450 additional benign homepages across all five models. | [Trial results](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#450-homepage-trial-in-the-tuning-lab). All five produced fewer homepage false alerts and more phishing misses. Kept the saved models on the current baseline. |
| [x] **DONE** | A | Label the equal-weight F1 score as F1 in the app, notebook, and report. | [Results view](streamlit_app.py), [notebook](notebooks/train_and_test.ipynb), and [feature importance figure](report/feature-importance.png). Verified that the displayed scores match the saved values. |
| [x] **DONE** | A | Check phishing labels against benign labels in the working sample and reference sources. | [Label check](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#phishing-label-check). Found 15 internal conflicts after address normalization and 471 distinct disputed addresses across the checks. |
| [x] **DONE** | A | Test removal of the 15 internal benign/phishing conflicts across all five models. | [Paired results and exclusions](report/feature-ablation.md#removing-internal-label-conflicts). Three models gained slightly in F1. XGBoost missed ten additional phishing URLs, so the primary model and active CSV were kept. |
| [x] **DONE** | A | Test phishing decision rules with a cap on benign false alerts. | [Validation and additional-host results](report/feature-ablation.md#improving-phishing-detection-with-a-false-alert-cap). Combining XGBoost and Random Forest scores improved phishing detection on both trial sets while reducing benign false alerts. |
| [x] **DONE** | A | Compare a three-model combination with the two-model candidate. | [Decision Tree comparison](report/feature-ablation.md#adding-decision-tree-to-the-two-model-combination). F1 increased slightly on the reused test set, and phishing detection declined on validation and the 400 additional hosts. Kept the two-model candidate. |
| [x] **DONE** | A | Compare XGBoost and Random Forest with and without calibrated SVM scores. | [SVM comparison](report/feature-ablation.md#adding-svm-to-the-two-model-combination). F1 increased slightly on the reused test rows, and correct phishing predictions fell from 88 to 81 on additional hosts. Kept the two-model candidate. |
| [x] **DONE** | A | Compare XGBoost plus calibrated SVM with XGBoost plus Random Forest. | [Two-model comparison](report/feature-ablation.md#comparing-xgboost-plus-svm-with-xgboost-plus-random-forest). The Random Forest pair caught more phishing in both evaluation sets and produced fewer false alerts on additional hosts. |
| [x] **DONE** | A | Add the tested XGBoost and Random Forest combination to Predict. | [Executed notebook](notebooks/xgboost_random_forest.ipynb), [saved pair](artifacts/models/xgboost_random_forest.joblib), and [Predict view](streamlit_app.py). Verified direct URL, CSV, TXT, and PDF predictions in Streamlit. |
| [x] **DONE** | A | Compare 18 features with five PhiUSIIL-inspired URL features added to the original sample. | [Paired results](report/feature-ablation.md#five-url-features-adapted-from-phiusiil). All five models gained test F1. The ensemble raised fewer benign false alerts and passed more phishing URLs as benign on the project test set. |
| [x] **DONE** | A | Compare 1,000 benign homepage replacements across all five models. | [Trial results](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md#1000-homepage-trial). All five missed more phishing URLs than with 450 replacements. Kept the baseline models and data. |
| [x] **DONE** | A + B | Verify local app predictions against the saved pipelines. | Streamlit app test verified sign-in and matching predictions for all five models through direct URL, CSV, TXT and PDF. The results tab loaded the adopted XGBoost score. The unit suite passed all 40 tests at that revision. |

## Phase 4 course compliance

- **DONE** [EDA](notebooks/eda.ipynb) covers sample provenance and balance, missingness, duplicate and label checks, structural distributions, collisions and charts. [Data notes](data/README.md) record sampling history.
- **DONE** [Course workflow](notebooks/train_and_test.ipynb), sections 1-6. Ordered numeric inputs, encoded target, fold-local median imputation and standard scaling, seed 42 stratified 70/30, five shared stratified folds, accuracy and F1 means and population SD, five algorithms and GridSearchCV. Mean validation macro-F1 selects the winner. Historical CV versus test tables, precision, recall, confusion matrices, ROC/AUC and importance plots are available. The reused test results are exploratory.
- **DONE** [Grouped comparison](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/notebooks/train_and_test.ipynb), section 9. Supplemental development evaluation only. Optional [ensemble](notebooks/xgboost_random_forest.ipynb) remains separate. [Saved models](artifacts/models/) load without fitting.
- **Partial** [Streamlit](streamlit_app.py) supports the approved dataset preview, saved predictions, model selection for results and session training, confusion matrices, ROC and importance. The default scan uses all five models. The optional pair is separate.
- **Partial** Source, [README](README.md), [requirements](requirements.txt) and initial deployment link exist. Current online release, instructor access and publication of local changes remain unverified. The checklist below tracks the report, presentation and remaining media.

## Course submission checklist

The technical submission uses the five saved pipelines, the 70/30 split with seed 42, fold-local preprocessing, five-fold stratified validation, and the best settings from tuning. The [training notebook](notebooks/train_and_test.ipynb) contains the validation summary, test accuracy, precision, recall, F1, confusion matrices, and ROC/AUC. The [EDA notebook](notebooks/eda.ipynb) describes the data and class balance. The 18 model inputs are numeric; the notebook also encodes the four target labels.

| Done | Owner | Requirement | Evidence or remaining work |
| --- | --- | --- | --- |
| [x] **DONE** | A + B | GitHub repository and local run instructions | Repository and [README](README.md). Publishing the current revision is tracked above. |
| [x] **DONE** | B | Synchronize dependency pins before submission | Exported [requirements.txt](requirements.txt) from the verified [uv.lock](uv.lock). A clean Python 3.14 install passed all 40 tests and a Streamlit smoke test covering sign-in, URL prediction, and ROC display. |
| [x] **DONE** | B | Show the ROC curve in the web app | [Data and results](streamlit_app.py) displays four held-out ROC curves and Macro-AUC below the selected confusion matrix. Verified the plots for all five saved models locally. |
| [x] **DONE** | A | Prepare the PDF report | [Phish-Net project report](report/Phish-Net-Report.pdf) covers Sample B, preprocessing, the split, all five folds, selected settings, model choice, errors, feature importance and external performance. Verified the five test confusion matrices against the saved pipelines. |
| [ ] | A | Submit the PDF report | Submit the prepared report through the course submission channel. |
| [ ] | A + B | Submit the PowerPoint and short demo | Review the [interactive PDF slides](report/Phish-Net.pdf), [PowerPoint](report/Phish-Net.pptx) and [offline browser version](report/Phish-Net.html) together. Include a short demonstration of the final app. |
| [x] **DONE** | B | Capture application screenshots and record a short video | The [three-minute showcase](report/Phish-Net-Showcase.mp4) uses local Standard Mode captures and includes English narration and [captions](report/Phish-Net-Captions.en.srt). Include the [shared deployment link](README.md#deployment) in the submission. |
| [ ] | A + B | Prepare for the online presentation | Rehearse and present together using the PowerPoint. |

Mark a row **DONE** and link its output once verified. The local scan parity check and final deployment are separate checkpoints.
