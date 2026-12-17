# Class balance and 20,000 URL replacements

## Design

The O/A/B/C/D comparison runs use the same 18 numeric URL inputs and the five frozen Standard configurations from [Phase 9](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/artifacts/results.json). The label, source, date, hostname identifiers and all metadata stayed outside X. Fit median imputation and scaling inside each training partition. No new tuning, weighting, rule changes or production exports. Source URLs were processed offline. The private CSV is excluded from this report.

| Arm | Benign | Phishing | Defacement | Malware | Original URLs | New URLs |
|---|---:|---:|---:|---:|---:|---:|
| O – historical | 12,529 | 10,630 | 9,075 | 7,766 | 40,000 | 0 |
| A – 40/30/15/15 from original sources | 16,000 | 12,000 | 6,000 | 6,000 | 35,159 | 4,841 |
| B – replace half at original proportions | 12,529 | 10,630 | 9,075 | 7,766 | 20,000 | 20,000 |
| C – both changes | 16,000 | 12,000 | 6,000 | 6,000 | 20,000 | 20,000 |
| D – exact uploaded rows | 16,000 | 12,000 | 6,000 | 6,000 | 19,936 | 20,064 |

A cannot reach the target at 40,000 by rearranging existing rows. The additional check below isolates the ratio on a fixed source pool. B and C share the same 20,000 new URLs and 35,159 total URLs. D matches the [branch fingerprint](https://github.com/noorkh0090/Phish-Net/blob/3e5c5f7a864dffb45e7f3688e41ae0de448301eb/docs/INNER_PAGE_CANDIDATE_ADOPTION_2026-12-16.md). No labels were changed.

**Evaluation.** Seed 42. For each corpus, use stratified 28,000/12,000 and five shared stratified training folds. Compare models by mean validation macro F1 within each arm. O reuses verified historical scores. Test composition varies by arm, so use the matched tests for direct comparisons. The original course test and external data have been consulted before. No independent final result is claimed.

**External check.** The [Phase 11 panel](../data/external/phase11.csv) was reconstructed from its source positions. URL hashes, labels and 18 features matched. The union of all five corpora shared five benign domain groups with the panel. Exclude these same five from every external evaluation. The remaining 995 unique groups have 245 benign, 250 defacement, 250 phishing and 250 malware references. Benign sources offer proxy labels, defacement provenance is incomplete, and domain separation alone does not establish source independence.

**Reading the tables.** All metrics are percentages except one-vs-rest macro AUC (0–1), counts and seconds. P, R and F1 are macro averages. FA counts benign rows predicted malicious. Miss counts all malicious rows predicted benign. PhB is the phishing subset of Miss. An incorrect attack subtype still counts as an accuracy error.

## Findings

XGBoost on B gained 12.36 points of accuracy externally against O. False alerts on the 120 benign roots fell from 102 to 8, while missed phishing roots rose from 13 to 27 of 99. On the remaining 125 benign URLs, alerts rose from 49 to 64. The apparent improvement depends on page shape. The highest external accuracy in B came from SVM. External ranks are descriptive only.

With the training pool fixed to original rows in the smaller ratio check, XGBoost missed 181 external malicious URLs versus 148 at the original proportions. With replacements, C passed 155 versus B's 100. C also reduced false alerts from 75 to 59. On the common 4,584 unseen internal rows, O scored 69.39%, A 70.99%, B 54.17% and C 62.70%. Keep O deployed. B merits independent validation across sources and page types. No new final validation set was used.

XGBoost led mean validation F1 within each arm. With the complete uploaded rows (D), XGBoost reached 70.57% on its 12,000-row split and 62.71% externally. The corrected A run supersedes an exploratory split with equivalent addresses, where XGBoost scored 79.18% internally and 51.56% externally. The correction was triggered by overlap, independently of accuracy.

## Common external panel

Same 995 external URLs and same true labels for every run.

| Arm | Classifier | Acc | P | R | F1 | AUC | FA | Miss | PhB |
|---|---|---|---|---|---|---|---|---|---|
| O | Gaussian NB | 50.65 | 52.77 | 50.52 | 49.38 | 0.7302 | 185 | 83 | 77 |
| O | Decision Tree | 49.05 | 52.24 | 49.03 | 48.05 | 0.6864 | 134 | 152 | 90 |
| O | Random Forest | 52.86 | 59.97 | 52.80 | 52.06 | 0.7747 | 146 | 152 | 83 |
| O | XGBoost | 52.46 | 57.96 | 52.39 | 51.40 | 0.7952 | 151 | 136 | 76 |
| O | SVM | 49.55 | 49.36 | 49.47 | 45.89 | 0.7223 | 164 | 149 | 70 |
| A | Gaussian NB | 49.05 | 52.10 | 48.88 | 48.25 | 0.7326 | 208 | 48 | 47 |
| A | Decision Tree | 52.56 | 56.73 | 52.53 | 51.47 | 0.7302 | 132 | 167 | 81 |
| A | Random Forest | 51.46 | 59.01 | 51.41 | 49.68 | 0.7752 | 141 | 171 | 88 |
| A | XGBoost | 52.16 | 57.63 | 52.11 | 50.10 | 0.7951 | 142 | 160 | 84 |
| A | SVM | 49.35 | 46.79 | 49.29 | 44.98 | 0.7201 | 154 | 155 | 74 |
| B | Gaussian NB | 50.85 | 56.81 | 51.04 | 45.72 | 0.7589 | 29 | 426 | 160 |
| B | Decision Tree | 60.20 | 59.01 | 60.24 | 58.08 | 0.7530 | 77 | 116 | 63 |
| B | Random Forest | 64.22 | 64.09 | 64.24 | 62.40 | 0.8461 | 79 | 96 | 50 |
| B | XGBoost | 64.82 | 64.91 | 64.85 | 62.62 | 0.8597 | 72 | 98 | 54 |
| B | SVM | 69.05 | 69.09 | 69.06 | 68.10 | 0.8219 | 69 | 92 | 51 |
| C | Gaussian NB | 51.96 | 57.73 | 52.17 | 46.06 | 0.7730 | 16 | 438 | 166 |
| C | Decision Tree | 61.71 | 62.83 | 61.76 | 59.32 | 0.7703 | 68 | 151 | 69 |
| C | Random Forest | 62.71 | 66.68 | 62.76 | 59.29 | 0.8464 | 67 | 153 | 65 |
| C | XGBoost | 62.81 | 65.32 | 62.88 | 59.39 | 0.8594 | 61 | 150 | 67 |
| C | SVM | 64.32 | 66.93 | 64.39 | 60.75 | 0.8159 | 53 | 183 | 68 |
| D | Gaussian NB | 52.06 | 57.02 | 52.27 | 45.94 | 0.7742 | 14 | 440 | 166 |
| D | Decision Tree | 61.51 | 62.01 | 61.57 | 58.79 | 0.7537 | 66 | 160 | 72 |
| D | Random Forest | 63.22 | 66.50 | 63.28 | 59.54 | 0.8507 | 60 | 151 | 63 |
| D | XGBoost | 62.71 | 64.72 | 62.78 | 58.85 | 0.8585 | 60 | 153 | 65 |
| D | SVM | 63.52 | 66.45 | 63.60 | 59.66 | 0.8210 | 51 | 186 | 71 |

## Historical or variant-specific test

Scores for the held-out 30% of each separate corpus. The five models in an arm see identical partitions.

| Arm | Classifier | Acc | P | R | F1 | AUC | FA | Miss | PhB |
|---|---|---|---|---|---|---|---|---|---|
| O | Gaussian NB | 49.24 | 60.81 | 51.40 | 49.81 | 0.8044 | 2228 | 1239 | 523 |
| O | Decision Tree | 76.44 | 77.96 | 77.50 | 77.68 | 0.8765 | 1093 | 952 | 551 |
| O | Random Forest | 79.83 | 81.96 | 80.54 | 81.09 | 0.9505 | 935 | 851 | 454 |
| O | XGBoost | 79.78 | 81.83 | 80.66 | 81.06 | 0.9515 | 1012 | 785 | 426 |
| O | SVM | 76.28 | 78.20 | 77.01 | 77.45 | 0.9104 | 1087 | 996 | 433 |
| A | Gaussian NB | 45.11 | 58.24 | 52.07 | 48.36 | 0.7959 | 3260 | 753 | 349 |
| A | Decision Tree | 75.55 | 77.64 | 76.56 | 77.05 | 0.8710 | 1206 | 1080 | 725 |
| A | Random Forest | 79.37 | 83.15 | 79.28 | 80.94 | 0.9472 | 962 | 1050 | 640 |
| A | XGBoost | 79.28 | 82.40 | 79.62 | 80.84 | 0.9467 | 1003 | 996 | 612 |
| A | SVM | 75.98 | 79.20 | 75.77 | 77.18 | 0.9051 | 1194 | 1124 | 587 |
| B | Gaussian NB | 51.62 | 68.79 | 49.26 | 47.43 | 0.7815 | 355 | 4910 | 2573 |
| B | Decision Tree | 69.00 | 72.02 | 68.45 | 69.24 | 0.8395 | 654 | 2111 | 1128 |
| B | Random Forest | 71.80 | 74.69 | 71.25 | 72.13 | 0.8973 | 614 | 1917 | 1015 |
| B | XGBoost | 72.08 | 74.94 | 71.56 | 72.49 | 0.8998 | 640 | 1876 | 998 |
| B | SVM | 71.04 | 73.55 | 70.61 | 71.31 | 0.8691 | 685 | 1892 | 1000 |
| C | Gaussian NB | 50.24 | 65.24 | 43.70 | 42.04 | 0.7362 | 379 | 5197 | 3095 |
| C | Decision Tree | 66.67 | 69.08 | 63.59 | 65.44 | 0.8202 | 852 | 2297 | 1296 |
| C | Random Forest | 69.94 | 73.99 | 65.88 | 68.65 | 0.8821 | 681 | 2214 | 1176 |
| C | XGBoost | 70.37 | 74.08 | 66.62 | 69.23 | 0.8851 | 706 | 2131 | 1150 |
| C | SVM | 68.20 | 71.35 | 64.15 | 66.54 | 0.8488 | 702 | 2336 | 1211 |
| D | Gaussian NB | 50.22 | 64.60 | 43.66 | 42.46 | 0.7442 | 406 | 5195 | 3052 |
| D | Decision Tree | 66.76 | 69.16 | 63.73 | 65.58 | 0.8159 | 857 | 2292 | 1281 |
| D | Random Forest | 69.88 | 73.57 | 66.14 | 68.73 | 0.8812 | 696 | 2192 | 1181 |
| D | XGBoost | 70.57 | 73.87 | 67.22 | 69.64 | 0.8849 | 738 | 2071 | 1119 |
| D | SVM | 68.26 | 71.59 | 64.45 | 66.85 | 0.8489 | 737 | 2293 | 1184 |

## Common-test sensitivity check

A separate fit on 20,000 training records per arm isolates the ratio without adding any original-source records. O and A use only the original 28,000 training pool after excluding duplicate keys and keys present in its test. O and B use 6,265 benign, 5,315 phishing, 4,537 defacement and 3,883 malware. A and C use 8,000 / 6,000 / 3,000 / 3,000 respectively. B and C replace half with exactly the same 4,500 benign, 3,514 phishing, 486 defacement and 1,500 malware from the 20,000 new rows, excluding domains in the original test. All models score the same original 12,000 rows, the same 4,584 rows on domains absent from the original training pool and the same external panel. This diagnostic supplements the course split. It trades training size for comparable test data.

| Arm | Classifier | Original test Acc/F1 | Unseen Acc/F1 | External Acc/F1 | External FA | External Miss | External PhB |
|---|---|---|---|---|---|---|---|
| O | Gaussian NB | 49.66/49.90 | 36.52/41.22 | 48.34/45.99 | 186 | 92 | 86 |
| O | Decision Tree | 74.83/76.13 | 63.37/58.76 | 49.65/48.65 | 126 | 187 | 113 |
| O | Random Forest | 78.88/80.20 | 69.00/64.30 | 54.37/53.29 | 134 | 160 | 81 |
| O | XGBoost | 79.12/80.42 | 69.39/65.14 | 52.36/51.14 | 145 | 148 | 78 |
| O | SVM | 75.72/76.95 | 69.24/63.49 | 48.24/44.66 | 165 | 146 | 68 |
| A | Gaussian NB | 51.41/51.75 | 41.47/44.37 | 49.55/48.80 | 171 | 117 | 98 |
| A | Decision Tree | 74.62/75.95 | 65.73/61.50 | 52.06/49.88 | 130 | 173 | 77 |
| A | Random Forest | 77.65/79.09 | 70.77/67.56 | 52.56/50.19 | 125 | 173 | 88 |
| A | XGBoost | 78.42/79.86 | 70.99/67.33 | 51.26/49.03 | 138 | 181 | 88 |
| A | SVM | 75.04/76.36 | 70.68/66.12 | 49.05/44.67 | 157 | 158 | 76 |
| B | Gaussian NB | 48.88/47.65 | 39.90/37.17 | 49.95/44.95 | 35 | 428 | 162 |
| B | Decision Tree | 67.26/67.66 | 48.76/44.94 | 58.99/56.65 | 79 | 131 | 65 |
| B | Random Forest | 72.07/72.41 | 53.66/48.96 | 64.52/62.83 | 84 | 95 | 49 |
| B | XGBoost | 72.28/72.55 | 54.17/49.62 | 65.03/63.30 | 75 | 100 | 53 |
| B | SVM | 69.37/69.51 | 51.35/47.17 | 69.55/68.60 | 70 | 89 | 48 |
| C | Gaussian NB | 51.87/49.21 | 43.96/39.53 | 51.46/46.25 | 27 | 418 | 159 |
| C | Decision Tree | 71.12/71.95 | 57.40/52.90 | 59.20/55.52 | 65 | 157 | 73 |
| C | Random Forest | 75.01/75.81 | 63.68/58.50 | 61.11/57.61 | 69 | 150 | 69 |
| C | XGBoost | 75.27/76.04 | 62.70/58.13 | 60.70/56.35 | 59 | 155 | 72 |
| C | SVM | 72.22/72.78 | 61.23/55.75 | 62.11/57.40 | 52 | 188 | 68 |

## Cross-validation

Each pair gives accuracy/F1. SD uses the population formula. Time covers one final refit in seconds under concurrent load.

| Arm | Classifier | 1 | 2 | 3 | 4 | 5 | Mean | SD | Refit s |
|---|---|---|---|---|---|---|---|---|---|
| O | Gaussian NB | 49.73/49.73 | 49.05/49.44 | 50.59/50.88 | 51.02/51.63 | 48.89/49.92 | 49.86/50.32 | 0.83/0.81 | saved |
| O | Decision Tree | 75.89/77.26 | 74.96/76.19 | 76.45/77.76 | 76.27/77.55 | 76.16/77.55 | 75.95/77.26 | 0.52/0.56 | saved |
| O | Random Forest | 80.11/81.35 | 78.21/79.57 | 79.52/80.82 | 80.30/81.57 | 79.23/80.56 | 79.47/80.78 | 0.74/0.70 | saved |
| O | XGBoost | 80.09/81.28 | 78.71/80.05 | 80.13/81.38 | 80.48/81.75 | 79.02/80.33 | 79.69/80.96 | 0.69/0.65 | saved |
| O | SVM | 77.09/78.28 | 75.29/76.55 | 76.68/77.88 | 76.77/78.03 | 76.20/77.44 | 76.40/77.63 | 0.63/0.61 | saved |
| A | Gaussian NB | 47.86/50.77 | 45.61/48.86 | 43.98/47.32 | 46.61/49.25 | 45.34/48.59 | 45.88/48.96 | 1.30/1.11 | 0.083 |
| A | Decision Tree | 74.93/76.45 | 74.13/75.39 | 74.07/75.47 | 74.11/75.61 | 74.43/75.81 | 74.33/75.75 | 0.32/0.38 | 0.212 |
| A | Random Forest | 79.34/80.69 | 78.68/79.91 | 78.05/79.59 | 79.18/80.78 | 78.55/80.14 | 78.76/80.22 | 0.46/0.46 | 3.033 |
| A | XGBoost | 79.43/80.83 | 79.32/80.88 | 78.09/79.71 | 79.02/80.88 | 78.29/79.90 | 78.83/80.44 | 0.54/0.52 | 4.643 |
| A | SVM | 76.48/77.51 | 76.18/77.22 | 75.00/76.21 | 76.13/77.25 | 75.71/76.86 | 75.90/77.01 | 0.51/0.45 | 29.198 |
| B | Gaussian NB | 52.64/48.55 | 50.84/46.74 | 51.04/46.80 | 50.93/46.88 | 51.43/47.53 | 51.38/47.30 | 0.67/0.68 | 0.101 |
| B | Decision Tree | 69.32/69.76 | 67.82/67.91 | 68.64/68.97 | 67.16/67.32 | 67.96/68.07 | 68.18/68.41 | 0.74/0.86 | 0.199 |
| B | Random Forest | 71.52/71.90 | 71.02/71.22 | 72.20/72.60 | 70.13/70.31 | 71.96/72.28 | 71.36/71.66 | 0.74/0.82 | 2.948 |
| B | XGBoost | 72.13/72.51 | 71.50/71.68 | 72.09/72.54 | 70.61/70.87 | 71.86/72.26 | 71.64/71.97 | 0.56/0.63 | 3.875 |
| B | SVM | 70.13/70.36 | 70.09/70.16 | 70.61/70.86 | 69.52/69.59 | 69.75/69.98 | 70.02/70.19 | 0.37/0.42 | 65.806 |
| C | Gaussian NB | 50.43/42.27 | 50.80/43.08 | 50.50/43.04 | 50.59/43.32 | 50.64/43.21 | 50.59/42.98 | 0.13/0.37 | 0.074 |
| C | Decision Tree | 66.05/64.88 | 65.93/64.82 | 66.70/65.95 | 65.59/64.66 | 65.64/64.79 | 65.98/65.02 | 0.40/0.47 | 0.195 |
| C | Random Forest | 69.04/67.73 | 69.11/68.12 | 69.09/68.16 | 69.41/68.58 | 68.98/68.27 | 69.13/68.17 | 0.15/0.27 | 2.56 |
| C | XGBoost | 69.80/68.68 | 69.55/68.71 | 69.45/68.79 | 69.91/69.49 | 69.59/69.13 | 69.66/68.96 | 0.17/0.31 | 3.366 |
| C | SVM | 67.59/66.14 | 67.88/66.25 | 66.95/65.72 | 67.43/66.52 | 67.91/66.89 | 67.55/66.30 | 0.35/0.39 | 52.672 |
| D | Gaussian NB | 50.95/43.65 | 50.32/42.55 | 49.93/42.15 | 50.61/43.44 | 50.46/42.44 | 50.45/42.85 | 0.33/0.59 | 0.095 |
| D | Decision Tree | 65.68/64.28 | 65.98/64.65 | 65.59/64.58 | 66.20/65.09 | 66.11/65.01 | 65.91/64.72 | 0.24/0.30 | 0.177 |
| D | Random Forest | 69.09/68.00 | 68.88/67.62 | 68.98/68.23 | 70.50/69.38 | 69.32/68.33 | 69.35/68.31 | 0.59/0.59 | 2.653 |
| D | XGBoost | 69.71/68.90 | 68.79/67.94 | 69.00/68.52 | 70.48/69.87 | 69.39/68.68 | 69.47/68.78 | 0.60/0.63 | 3.231 |
| D | SVM | 67.64/66.37 | 67.30/65.98 | 67.18/65.71 | 68.79/67.53 | 67.77/66.43 | 67.74/66.40 | 0.57/0.62 | 49.976 |

## Domain and homepage checks

Unseen means no training domain group in that arm. These sets vary in size and composition. Homepage slices use the external panel.

| Arm | Classifier | Unseen n | Unseen Acc/F1 | Benign roots FA /120 | Other benign FA /125 | Phishing roots passed /99 | Other phishing passed /151 |
|---|---|---|---|---|---|---|---|
| O | Gaussian NB | 4584 | 38.59/42.82 | 119 | 66 | 24 | 53 |
| O | Decision Tree | 4584 | 65.77/60.94 | 77 | 57 | 33 | 57 |
| O | Random Forest | 4584 | 69.68/65.02 | 92 | 54 | 15 | 68 |
| O | XGBoost | 4584 | 70.33/65.95 | 102 | 49 | 13 | 63 |
| O | SVM | 4584 | 69.35/63.64 | 120 | 44 | 0 | 70 |
| A | Gaussian NB | 4952 | 39.10/42.57 | 120 | 88 | 23 | 24 |
| A | Decision Tree | 4952 | 65.67/61.65 | 91 | 41 | 20 | 61 |
| A | Random Forest | 4952 | 71.00/67.92 | 93 | 48 | 19 | 69 |
| A | XGBoost | 4952 | 71.51/68.14 | 102 | 40 | 13 | 71 |
| A | SVM | 4952 | 70.27/65.96 | 120 | 34 | 0 | 74 |
| B | Gaussian NB | 7350 | 47.74/34.17 | 1 | 28 | 76 | 84 |
| B | Decision Tree | 7350 | 61.06/52.29 | 10 | 67 | 29 | 34 |
| B | Random Forest | 7350 | 63.47/54.56 | 9 | 70 | 28 | 22 |
| B | XGBoost | 7350 | 63.52/55.01 | 8 | 64 | 27 | 27 |
| B | SVM | 7350 | 63.20/54.50 | 7 | 62 | 28 | 23 |
| C | Gaussian NB | 7909 | 47.76/33.10 | 1 | 15 | 79 | 87 |
| C | Decision Tree | 7909 | 60.32/51.46 | 9 | 59 | 32 | 37 |
| C | Random Forest | 7909 | 63.76/55.31 | 9 | 58 | 31 | 34 |
| C | XGBoost | 7909 | 64.04/55.70 | 7 | 54 | 27 | 40 |
| C | SVM | 7909 | 63.24/54.52 | 8 | 45 | 28 | 40 |
| D | Gaussian NB | 7905 | 48.36/33.46 | 1 | 13 | 79 | 87 |
| D | Decision Tree | 7905 | 61.08/52.42 | 9 | 57 | 28 | 44 |
| D | Random Forest | 7905 | 64.36/56.06 | 9 | 51 | 28 | 35 |
| D | XGBoost | 7905 | 64.74/56.65 | 10 | 50 | 28 | 37 |
| D | SVM | 7905 | 63.88/54.94 | 7 | 44 | 28 | 43 |

## Per-class metrics and confusion matrices

Each class cell gives precision/recall/F1. T is the internal test, E the external panel. Matrix order matches the class columns, with actual rows and predicted columns.

| Arm | Model | Set | Benign | Defacement | Phishing | Malware | Matrix rows |
|---|---|---|---|---|---|---|---|
| O | Gaussian NB | T | 55.27/40.73/46.90 | 36.19/88.46/51.37 | 56.39/22.14/31.79 | 95.40/54.25/69.17 | 1531 1765 442 21 / 292 2408 22 0 / 523 1920 706 40 / 424 560 82 1264 |
| O | Gaussian NB | E | 41.96/24.49/30.93 | 34.88/66.00/45.64 | 36.00/21.60/27.00 | 98.25/90.00/93.95 | 60 172 13 0 / 2 165 83 0 / 77 115 54 4 / 4 21 0 225 |
| O | Decision Tree | T | 73.69/70.92/72.28 | 78.46/79.21/78.83 | 67.79/72.88/70.24 | 91.89/87.00/89.37 | 2666 286 711 96 / 296 2156 232 38 / 551 269 2324 45 / 105 37 161 2027 |
| O | Decision Tree | E | 42.21/45.31/43.70 | 58.89/21.20/31.18 | 28.02/40.80/33.22 | 79.86/88.80/84.09 | 111 16 112 6 / 49 53 136 12 / 90 20 102 38 / 13 1 14 222 |
| O | Random Forest | T | 76.84/75.13/75.98 | 83.79/82.44/83.11 | 69.90/78.71/74.04 | 97.32/85.88/91.24 | 2824 193 713 29 / 265 2244 204 9 / 454 208 2510 17 / 132 33 164 2001 |
| O | Random Forest | E | 39.44/40.41/39.92 | 66.67/19.20/29.81 | 35.12/62.80/45.05 | 98.67/88.80/93.47 | 99 14 131 1 / 54 48 146 2 / 83 10 157 0 / 15 0 13 222 |
| O | XGBoost | T | 77.77/73.08/75.35 | 84.27/83.43/83.85 | 69.13/79.77/74.07 | 96.13/86.35/90.98 | 2747 192 775 45 / 247 2271 193 11 / 426 194 2544 25 / 112 38 168 2012 |
| O | XGBoost | E | 40.87/38.37/39.58 | 60.26/18.80/28.66 | 34.58/62.80/44.60 | 96.14/89.60/92.75 | 94 14 136 1 / 45 47 150 8 / 76 17 157 0 / 15 0 11 224 |
| O | SVM | T | 72.85/71.08/71.95 | 81.90/75.79/78.73 | 67.31/77.17/71.91 | 90.73/83.99/87.23 | 2672 199 781 107 / 386 2063 258 15 / 433 217 2461 78 / 177 40 156 1957 |
| O | SVM | E | 35.22/33.06/34.11 | 32.61/6.00/10.14 | 34.95/66.40/45.79 | 94.67/92.40/93.52 | 81 17 143 4 / 65 15 162 8 / 70 13 166 1 / 14 1 4 231 |
| A | Gaussian NB | T | 67.16/32.08/43.42 | 27.47/85.39/41.56 | 45.11/38.97/41.82 | 93.21/51.83/66.62 | 1540 1833 1389 38 / 161 1537 102 0 / 349 1818 1403 30 / 243 408 216 933 |
| A | Gaussian NB | E | 43.53/15.10/22.42 | 35.02/44.40/39.15 | 31.59/46.00/37.46 | 98.25/90.00/93.95 | 37 105 103 0 / 1 111 138 0 / 47 84 115 4 / 0 17 8 225 |
| A | Decision Tree | T | 76.89/74.88/75.87 | 74.46/72.72/73.58 | 67.34/72.64/69.89 | 91.87/86.00/88.84 | 3594 214 927 65 / 240 1309 231 20 / 725 208 2615 52 / 115 27 110 1548 |
| A | Decision Tree | E | 40.36/46.12/43.05 | 59.26/19.20/29.00 | 35.55/55.60/43.37 | 91.77/89.20/90.47 | 113 12 117 3 / 72 48 123 7 / 81 20 139 10 / 14 1 12 223 |
| A | Random Forest | T | 78.52/79.96/79.23 | 85.33/73.33/78.88 | 70.85/78.72/74.58 | 97.89/85.11/91.05 | 3838 99 846 17 / 274 1320 203 3 / 640 113 2834 13 / 136 15 117 1532 |
| A | Random Forest | E | 37.82/42.45/40.00 | 67.35/13.20/22.07 | 34.77/61.20/44.35 | 96.10/88.80/92.31 | 104 8 132 1 / 68 33 142 7 / 88 8 153 1 / 15 0 13 222 |
| A | XGBoost | T | 79.22/79.10/79.16 | 83.29/75.33/79.11 | 70.88/78.22/74.37 | 96.20/85.83/90.72 | 3797 102 868 33 / 258 1356 181 5 / 612 149 2816 23 / 126 21 108 1545 |
| A | XGBoost | E | 39.16/42.04/40.55 | 61.82/13.60/22.30 | 35.78/62.40/45.48 | 93.78/90.40/92.06 | 103 11 130 1 / 59 34 143 14 / 84 10 156 0 / 17 0 7 226 |
| A | SVM | T | 76.24/75.13/75.68 | 81.34/69.72/75.08 | 67.87/78.28/72.70 | 91.37/79.94/85.27 | 3606 124 997 73 / 321 1255 217 7 / 587 139 2818 56 / 216 25 120 1439 |
| A | SVM | E | 36.99/37.14/37.07 | 20.69/2.40/4.30 | 34.45/66.00/45.27 | 95.02/91.60/93.28 | 91 12 139 3 / 66 6 170 8 / 74 10 165 1 / 15 1 5 229 |
| B | Gaussian NB | T | 40.94/90.56/56.39 | 70.60/59.63/64.65 | 76.92/8.78/15.76 | 86.71/38.07/52.91 | 3404 286 32 37 / 1080 1623 10 9 / 2573 246 280 90 / 1257 144 42 887 |
| B | Gaussian NB | E | 33.64/88.16/48.70 | 0.00/0.00/0.00 | 97.01/26.00/41.01 | 96.57/90.00/93.17 | 216 24 1 4 / 249 0 1 0 / 160 21 65 4 / 17 8 0 225 |
| B | Decision Tree | T | 59.53/82.60/69.19 | 81.94/74.36/77.97 | 69.19/49.86/57.96 | 77.43/67.00/71.84 | 3105 200 303 151 / 459 2024 207 32 / 1128 199 1590 272 / 524 47 198 1561 |
| B | Decision Tree | E | 59.15/68.57/63.52 | 54.40/27.20/36.27 | 54.37/57.20/55.75 | 68.11/88.00/76.79 | 168 26 41 10 / 46 68 62 74 / 63 25 143 19 / 7 6 17 220 |
| B | Random Forest | T | 62.13/83.67/71.31 | 84.17/78.51/81.24 | 72.10/54.94/62.36 | 80.35/67.90/73.60 | 3145 167 306 141 / 401 2137 172 12 / 1015 188 1752 234 / 501 47 200 1582 |
| B | Random Forest | E | 63.36/67.76/65.48 | 64.52/32.00/42.78 | 57.19/66.80/61.62 | 71.29/90.40/79.72 | 166 20 54 5 / 41 80 52 77 / 50 24 167 9 / 5 0 19 226 |
| B | XGBoost | T | 62.44/82.97/71.26 | 84.75/79.24/81.91 | 71.38/56.38/63.00 | 81.20/67.64/73.80 | 3119 161 340 139 / 385 2157 165 15 / 998 182 1798 211 / 493 45 216 1576 |
| B | XGBoost | E | 63.84/70.61/67.05 | 66.36/29.20/40.56 | 59.79/69.60/64.33 | 69.66/90.00/78.53 | 173 21 46 5 / 42 73 51 84 / 54 13 174 9 / 2 3 20 225 |
| B | SVM | T | 61.90/81.78/70.46 | 81.80/79.28/80.52 | 71.68/54.06/61.64 | 78.80/67.34/72.62 | 3074 199 319 167 / 390 2158 157 17 / 1000 227 1724 238 / 502 54 205 1569 |
| B | SVM | E | 65.67/71.84/68.62 | 67.24/46.80/55.19 | 74.09/65.20/69.36 | 69.37/92.40/79.25 | 176 27 33 9 / 37 117 13 83 / 51 26 163 10 / 4 4 11 231 |
| C | Gaussian NB | T | 45.97/92.10/61.33 | 60.90/49.06/54.34 | 74.69/6.64/12.19 | 79.41/27.00/40.30 | 4421 308 43 28 / 913 883 2 2 / 3095 170 239 96 / 1189 89 36 486 |
| C | Gaussian NB | E | 34.33/93.47/50.22 | 2.94/0.40/0.70 | 95.38/24.80/39.37 | 98.25/90.00/93.95 | 229 14 2 0 / 248 1 1 0 / 166 18 62 4 / 24 1 0 225 |
| C | Decision Tree | T | 63.22/82.25/71.49 | 74.27/64.78/69.20 | 68.07/53.00/59.60 | 70.77/54.33/61.47 | 3948 213 474 165 / 434 1166 178 22 / 1296 179 1908 217 / 567 12 243 978 |
| C | Decision Tree | E | 53.96/72.24/61.78 | 67.39/24.80/36.26 | 54.45/61.20/57.63 | 75.51/88.80/81.62 | 177 13 45 10 / 70 62 69 49 / 69 15 153 13 / 12 2 14 222 |
| C | Random Forest | T | 65.04/85.81/74.00 | 84.08/64.83/73.21 | 71.44/59.75/65.07 | 75.39/53.11/62.32 | 4119 100 451 130 / 461 1167 163 9 / 1176 100 2151 173 / 577 21 246 956 |
| C | Random Forest | E | 53.78/72.65/61.81 | 79.31/18.40/29.87 | 54.49/70.40/61.43 | 79.15/89.60/84.05 | 178 10 51 6 / 76 46 82 46 / 65 2 176 7 / 12 0 14 224 |
| C | XGBoost | T | 65.77/85.29/74.27 | 83.37/66.83/74.19 | 71.28/60.47/65.43 | 75.90/53.89/63.03 | 4094 118 455 133 / 440 1203 150 7 / 1150 105 2177 168 / 541 17 272 970 |
| C | XGBoost | E | 55.09/75.10/63.56 | 73.44/18.80/29.94 | 55.34/68.40/61.18 | 77.43/89.20/82.90 | 184 12 44 5 / 75 47 75 53 / 67 5 171 7 / 8 0 19 223 |
| C | SVM | T | 63.69/85.38/72.96 | 81.54/62.33/70.65 | 72.07/55.78/62.89 | 68.09/53.11/59.68 | 4098 93 410 199 / 532 1122 134 12 / 1211 144 2008 237 / 593 17 234 956 |
| C | SVM | E | 51.20/78.37/61.94 | 72.31/18.80/29.84 | 70.95/68.40/69.65 | 73.25/92.00/81.56 | 192 13 33 7 / 101 47 31 71 / 68 5 171 6 / 14 0 6 230 |
| D | Gaussian NB | T | 45.82/91.54/61.07 | 60.99/47.00/53.09 | 72.15/7.56/13.68 | 79.44/28.56/42.01 | 4394 314 54 38 / 949 846 3 2 / 3052 183 272 93 / 1194 44 48 514 |
| D | Gaussian NB | E | 34.43/94.29/50.44 | 0.00/0.00/0.00 | 95.38/24.80/39.37 | 98.25/90.00/93.95 | 231 12 2 0 / 249 0 1 0 / 166 18 62 4 / 25 0 0 225 |
| D | Decision Tree | T | 63.24/82.15/71.46 | 74.02/63.94/68.61 | 68.48/53.22/59.89 | 70.89/55.61/62.33 | 3943 192 487 178 / 447 1151 180 22 / 1281 192 1916 211 / 564 20 215 1001 |
| D | Decision Tree | E | 52.80/73.06/61.30 | 62.07/21.60/32.05 | 54.93/62.40/58.43 | 78.25/89.20/83.36 | 179 20 39 7 / 77 54 75 44 / 72 11 156 11 / 11 2 14 223 |
| D | Random Forest | T | 65.18/85.50/73.97 | 83.28/63.67/72.17 | 71.61/58.78/64.56 | 74.22/56.61/64.23 | 4104 99 441 156 / 449 1146 202 3 / 1181 108 2116 195 / 562 23 196 1019 |
| D | Random Forest | E | 55.06/75.51/63.68 | 77.59/18.00/29.22 | 56.63/70.00/62.61 | 76.71/89.60/82.66 | 185 8 47 5 / 81 45 68 56 / 63 5 175 7 / 7 0 19 224 |
| D | XGBoost | T | 66.23/84.63/74.31 | 83.90/66.61/74.26 | 71.56/60.53/65.58 | 73.80/57.11/64.39 | 4062 105 467 166 / 423 1199 174 4 / 1119 107 2179 195 / 529 18 225 1028 |
| D | XGBoost | E | 54.73/75.51/63.46 | 71.19/16.80/27.18 | 57.28/69.20/62.68 | 75.68/89.60/82.05 | 185 11 44 5 / 78 42 69 61 / 65 6 173 6 / 10 0 16 224 |
| D | SVM | T | 63.92/84.65/72.84 | 83.44/60.44/70.10 | 71.30/56.17/62.83 | 67.69/56.56/61.62 | 4063 75 440 222 / 537 1088 171 4 / 1184 134 2022 260 / 572 7 203 1018 |
| D | SVM | E | 51.05/79.18/62.08 | 72.88/17.20/27.83 | 70.17/66.80/68.44 | 71.70/91.20/80.28 | 194 12 32 7 / 101 43 31 75 / 71 4 167 8 / 14 0 8 228 |

## Sampling and integrity

Reproduce with the project environment, the [evaluation utilities](../src/evaluation.py) and seed 42 for every sample. Each new arm is sorted by URL then shuffled once before splitting. O retains original order. Inputs were read in memory. No raw URLs or row-level identifiers are published.

- A retains every original benign and phishing example and samples 6,000 per remaining class. Draw 3,471 benign and 1,370 phishing records from the first 50,000 rows after shuffling the benign/phishing portion of the original full CSV. Exclude addresses already present in O or D, invalid hosts, conflicting addresses in that pool and repeated address keys. This source check does not certify label accuracy.
- The supplied D has 40,000 distinct normalized addresses. All 19,936 originals match both URL and label. The other rows comprise 9,064 benign, 7,028 phishing, 972 defacement and 3,000 malware. B and C reserve 64 randomly selected UCI PhiUSIIL benign homepages from these 9,064. This preserves the institutional swaps. C restores 64 distinct original benign addresses absent from D. B takes as many of C's original addresses per class as possible, sampling the rest from the remaining deduplicated O pool. Class samples use the same seed separately. D includes all uploaded rows.
- The original runtime validity check flags 2 records in O and A, 1 in B and none in C or D. Keep the historical training extractor and imputer. Unique project address keys are 39,979 for O, 39,981 for A and 40,000 for each other arm. Starting A had 10 shared address rows across the split. Keep each equivalent set together in the partition of its first row by swapping each crossing row with a unique same-class row there (sorted address groups, NumPy default RNG 42). This preserves both class counts and fold sizes. Report the corrected run. The O grid uses historical folds with some equivalent addresses in CV. All adjusted test splits have zero address overlap. Domain overlap remains measurable.
- Experiment inputs overlap in content across arms by design. A randomized order can move a shared row between split roles across arms. C versus D therefore cannot isolate the effect of the 64 substitutions. The difficult original domain group has different counts after resampling. No rows were selected according to prediction errors.

SHA-256 of original full CSV `e2d1115ae4114d24ca17912e55cddc22fb1d387814c227bcd895856d0d4abea6`. Private candidate SHA-256 `6db7e2008a56ab128577789cbcc9cdd1a1dcf6d46a09da27e199b9e262dc0d89`. Ordered two-column hashes below use UTF-8 URL and type CSV with header and LF line endings.

Overlap triples count validation records sharing an equivalent address, hostname or domain group, in that order.

| Arm | Domain groups | Difficult group | Train/test overlap | CV validation overlap by fold | Ordered CSV SHA-256 |
|---|---|---|---|---|---|
| O | 18120 | 934 | 0/6840/7416 | 7/3160/3436 9/3055/3373 6/3092/3352 2/3067/3371 4/3070/3356 | `0074f91547fadf2f5bf988e2e183307cfd7ff4c0e63f1fdffc2734bac7dbcde8` |
| A | 19698 | 720 | 0/6321/7048 | 0/2776/3114 0/2779/3108 0/2788/3094 0/2815/3168 0/2759/3084 | `53d63a1ef5836519f21088f5c567fa185d1080942abe575b5d981860bedbab2f` |
| B | 26604 | 581 | 0/4147/4650 | 0/1902/2123 0/1860/2076 0/1898/2127 0/1879/2099 0/1921/2138 | `5d0c5cecd6b0899041aba7cecce1d0c19492ed14621500841211024bd9735ce7` |
| C | 28415 | 359 | 0/3507/4091 | 0/1549/1817 0/1497/1754 0/1488/1766 0/1561/1845 0/1562/1830 | `32f6b37fabc88322b9d0e5637a4e3ee9fb274ff6daa55d3a5616e9546e5d7f97` |
| D | 28445 | 359 | 0/3491/4095 | 0/1484/1763 0/1513/1771 0/1517/1809 0/1566/1853 0/1551/1802 | `f2fdf0ae32fdd5e1e8288905bd82076b4ff3dc81bd8d7cec01eb8a17a8225af7` |

## Adopted sample B

The [training notebook](../notebooks/train_and_test.ipynb) reran the existing short grids after B was adopted. The [exported models](../artifacts/results.json) use the same 18 inputs and split as arm B. This table reports those refits separately from the frozen comparison. External errors use the same 995 previously inspected records. No model was selected on this panel.

| Model | CV F1 | Test accuracy | Test F1 | External accuracy | External F1 | External FA | External Miss | External PhB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gaussian Naive Bayes | 47.57 | 52.38 | 47.79 | 48.94 | 45.56 | 53 | 415 | 157 |
| Decision Tree | 68.41 | 69.00 | 69.24 | 60.20 | 58.08 | 77 | 116 | 63 |
| Random Forest | 71.66 | 71.80 | 72.13 | 64.22 | 62.40 | 79 | 96 | 50 |
| XGBoost | 72.02 | 71.95 | 72.33 | 64.52 | 62.17 | 68 | 97 | 52 |
| SVM | 70.19 | 71.04 | 71.31 | 69.05 | 68.10 | 69 | 92 | 51 |

XGBoost won on mean validation F1. SVM scored highest on the external panel. Independent validation remains outstanding.
