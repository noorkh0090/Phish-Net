# Feature removal experiments

In the earlier XGBoost run, `equals_count` had the highest built-in gain. It counts the equals signs in a URL, including those used to assign query-parameter values. `path_length` had the largest held-out permutation effect. Shuffling the length of the URL path reduced F1 by 10.87 percentage points on the 1,200-row test sample. These measures describe split behavior during training and predictive reliance on the test sample, respectively.

The [feature importance comparison](feature-importance.png) shows two charts and a short explanation for each classifier. The left chart shows built-in importance for XGBoost, Decision Tree, and Random Forest, or permutation importance on 1,200 training URLs for Gaussian Naive Bayes and RBF SVM. Each right chart shows the mean drop in F1 in percentage points after shuffling one feature on the same stratified sample of 1,200 held-out URLs, with five repetitions. Each chart shows all 18 features.

We evaluated all eighteen URL features by removing one feature at a time from XGBoost. Each experiment used the same five stratified validation folds within the 14,000 training URLs, the same fixed hyperparameters, and the same fold-local imputation and scaling. The 6,000 held-out test URLs were reserved. F1 is the mean across folds. Error counts are pooled across the validation predictions, with each URL counted once.

## Results

| Feature removed | Mean F1 | Change (percentage points) | False alerts among 3,500 benign URLs | Misses among 10,500 malicious URLs |
| --- | ---: | ---: | ---: | ---: |
| None (18-feature baseline) | 79.19% | 0.00 | 1,078 | 902 |
| Punycode flag | 78.97% | -0.22 | 1,069 (-9) | 943 (+41) |
| At-sign count | 78.82% | -0.37 | 1,084 (+6) | 938 (+36) |
| Percent-sign count | 78.97% | -0.22 | 1,073 (-5) | 917 (+15) |
| slash_count | 77.82% | -1.37 | 1,114 (+36) | 956 (+54) |
| path_length | 78.20% | -0.99 | 1,113 (+35) | 955 (+53) |
| url_length | 79.14% | -0.05 | 1,091 (+13) | 886 (-16) |
| digit_ratio | 79.03% | -0.16 | 1,092 (+14) | 892 (-10) |
| path_depth | 78.36% | -0.83 | 1,097 (+19) | 957 (+55) |
| hostname_length | 78.52% | -0.67 | 1,095 (+17) | 967 (+65) |
| hostname_label_count | 78.49% | -0.70 | 1,099 (+21) | 953 (+51) |
| dot_count | 78.30% | -0.89 | 1,116 (+38) | 960 (+58) |
| host_is_ip | 79.19% | +0.00 | 1,078 (+0) | 902 (+0) |
| has_nonstandard_port | 78.82% | -0.37 | 1,077 (-1) | 942 (+40) |
|  | 78.58% | -0.61 | 1,105 (+27) | 943 (+41) |
|  | 78.72% | -0.47 | 1,081 (+3) | 938 (+36) |
|  | 78.07% | -1.12 | 1,076 (-2) | 996 (+94) |
|  | 78.62% | -0.57 | 1,089 (+11) | 962 (+60) |
|  | 78.60% | -0.60 | 1,096 (+18) | 934 (+32) |

A false alert is a benign URL assigned a malicious class. A miss is a malicious URL assigned the benign class. Seventeen removals lowered XGBoost's mean F1. Removing the IP flag left all 14,000 validation predictions identical. Removing URL length or digit ratio reduced overall malicious misses while increasing false alerts. We retained the current feature set.

## Errors on URLs containing the corresponding pattern

- **Punycode.** All five Punycode URLs in the training split had malicious labels, and their validation predictions were identical in both variants. This subset provides no estimate of false alerts on benign Punycode URLs.
- **At-sign.** Misses increased from 3 to 6 of the 28 malicious URLs containing an at-sign. Both variants generated a false alert on 1 of the 6 benign URLs with this pattern.
- **Percent sign.** Within this subset, removal lowered misses from 32 to 25 of 220 malicious URLs and raised false alerts from 22 to 34 of 167 benign URLs. Overall, removal produced 15 additional malicious misses.

## Homepage comparison for URL structure features

Of the 1,414 homepages in the training folds, 388 were benign and 1,026 were malicious.

| Feature removed | False alerts among 388 benign homepages | Misses among 1,026 malicious homepages |
| --- | ---: | ---: |
| None (18-feature baseline) | 320 | 85 |
| slash_count | 320 | 97 |
| path_length | 319 | 99 |
| url_length | 322 | 76 |
| digit_ratio | 318 | 86 |
| path_depth | 321 | 94 |

Removing URL length yielded the fewest homepage misses, with two more false alerts on benign homepages. Removing slash count increased homepage misses and produced the largest overall F1 decrease. These comparisons measure complete feature removal on the existing folds. They do not isolate the effect of counting the root slash.

## Root slash counting experiment

We compared the current slash count with an alternative that excludes one slash when the parsed path is empty or consists of a single slash. Both variants kept all 18 features and used the same XGBoost parameters and training folds. Only slash count changed, on 1,460 of the 14,000 training URLs. Slashes in non-root paths, queries, and fragments retained their contribution.

| Metric | Current count | Exclude root slash |
| --- | ---: | ---: |
| Mean F1 | 79.19% | 78.87% |
| Overall false alerts among 3,500 benign URLs | 1,078 | 1,074 |
| Overall misses among 10,500 malicious URLs | 902 | 955 |
| Homepage false alerts among 388 benign URLs | 320 | 320 |
| Homepage misses among 1,026 malicious URLs | 85 | 93 |

We retained the current count. The alternative did not reduce false alerts on benign homepages and increased misses on malicious homepages. These are validation results from the existing stratified folds. The 6,000 held-out URLs were reserved.

## Homepage comparison for hostname, dot-count, and port features

| Feature removed | False alerts among 388 benign homepages | Misses among 1,026 malicious homepages |
| --- | ---: | ---: |
| None (18-feature baseline) | 320 | 85 |
| hostname_length | 320 | 84 |
| hostname_label_count | 319 | 99 |
| dot_count | 328 | 83 |
| host_is_ip | 320 | 85 |
| has_nonstandard_port | 319 | 95 |

Removing dot count caused the largest F1 decrease in this group. Removing the IP flag had no effect on any validation prediction. All 1,771 IP URLs had zero hostname labels, and zero hostname labels only occurred on IP URLs in this sample. The flag remains in the saved feature schema. The cross-model verification below tests whether the two features can be reduced to one in the shared schema.

## IP flag verification across all five models

We refit each classifier with its saved tuned settings on the same five training folds, first with all 18 features and then without the IP flag. The five baseline F1 values matched the saved results.

| Model | F1 with IP flag | F1 without IP flag | Changed predictions (of 14,000) | Change in false alerts | Change in malicious misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | 51.14% | 52.74% | 498 | +39 | -100 |
| Decision Tree | 73.90% | 73.92% | 563 | +16 | -28 |
| Random Forest | 78.97% | 78.82% | 465 | +7 | +0 |
| XGBoost | 79.19% | 79.19% | 0 | +0 | +0 |
| Support Vector Machine (SVM) | 76.48% | 76.45% | 31 | +3 | +5 |

We retained the IP flag in the common feature schema. XGBoost produced identical predictions. The other four classifiers changed their predictions, and Random Forest and SVM had lower mean F1 after removal.

## Final five features across all models

Each entry shows the change in mean F1, in percentage points, after removing the named feature. Each model used its original tuned settings. The detailed error counts appear below.

| Feature removed | Gaussian Naive Bayes | Decision Tree | Random Forest | XGBoost | SVM |
| --- | ---: | ---: | ---: | ---: | ---: |
| query_length | -2.802 | +0.109 | -0.149 | -0.608 | -0.101 |
| digit_count | +2.570 | +0.057 | -0.053 | -0.466 | -0.265 |
| hyphen_count | -1.387 | -0.557 | -0.690 | -1.116 | -1.682 |
| question_mark_count | -2.715 | +0.198 | +0.001 | -0.571 | -0.133 |
| equals_count | -5.297 | +0.253 | -0.027 | -0.595 | -0.373 |

Removing digit count improved Gaussian Naive Bayes by 2.57 percentage points, with 33 fewer false alerts and 42 fewer malicious misses. XGBoost lost 0.47 points and missed 36 additional malicious URLs after the same removal. Removing hyphen count lowered F1 for all five classifiers. Keeping the shared feature set preserves the current results. Individual feature removals do not establish which features would work best if several were changed together.

### Detailed validation counts for the final five removals

| Model | Feature removed | F1 | False alerts | Malicious misses | Homepage false alerts | Homepage misses | Changed predictions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | All 18 features | 51.14% | 2603 | 828 | 383 | 20 | 0 |
| Gaussian Naive Bayes | query_length | 48.33% | 2631 | 841 | 384 | 18 | 1506 |
| Gaussian Naive Bayes | digit_count | 53.71% | 2570 | 786 | 383 | 20 | 1227 |
| Gaussian Naive Bayes | hyphen_count | 49.75% | 2372 | 1172 | 385 | 16 | 1785 |
| Gaussian Naive Bayes | question_mark_count | 48.42% | 2611 | 876 | 384 | 18 | 1786 |
| Gaussian Naive Bayes | equals_count | 45.84% | 2722 | 782 | 384 | 18 | 2314 |
| Decision Tree | All 18 features | 73.90% | 1271 | 1183 | 280 | 174 | 0 |
| Decision Tree | query_length | 74.01% | 1286 | 1147 | 283 | 170 | 754 |
| Decision Tree | digit_count | 73.95% | 1272 | 1182 | 281 | 172 | 1565 |
| Decision Tree | hyphen_count | 73.34% | 1296 | 1217 | 309 | 142 | 2670 |
| Decision Tree | question_mark_count | 74.10% | 1273 | 1148 | 281 | 175 | 582 |
| Decision Tree | equals_count | 74.15% | 1271 | 1157 | 280 | 179 | 1926 |
| Random Forest | All 18 features | 78.97% | 1021 | 981 | 313 | 82 | 0 |
| Random Forest | query_length | 78.82% | 1040 | 962 | 319 | 80 | 466 |
| Random Forest | digit_count | 78.92% | 1041 | 955 | 325 | 68 | 577 |
| Random Forest | hyphen_count | 78.28% | 1035 | 1019 | 334 | 63 | 1001 |
| Random Forest | question_mark_count | 78.97% | 1035 | 969 | 321 | 86 | 491 |
| Random Forest | equals_count | 78.94% | 1027 | 978 | 317 | 86 | 543 |
| XGBoost | All 18 features | 79.19% | 1078 | 902 | 320 | 85 | 0 |
| XGBoost | query_length | 78.58% | 1105 | 943 | 320 | 87 | 686 |
| XGBoost | digit_count | 78.72% | 1081 | 938 | 316 | 94 | 679 |
| XGBoost | hyphen_count | 78.08% | 1076 | 996 | 327 | 77 | 1112 |
| XGBoost | question_mark_count | 78.62% | 1089 | 962 | 320 | 98 | 598 |
| XGBoost | equals_count | 78.60% | 1096 | 934 | 316 | 100 | 695 |
| XGBoost | Support Vector Machine (SVM) All 18 features | 76.48% | 1222 | 1009 | 386 | 6 | 0 |
| XGBoost | query_length | 76.38% | 1223 | 1025 | 386 | 6 | 81 |
| XGBoost | digit_count | 76.21% | 1236 | 1022 | 386 | 6 | 298 |
| XGBoost | hyphen_count | 74.80% | 1194 | 1274 | 386 | 7 | 1062 |
| XGBoost | question_mark_count | 76.34% | 1230 | 997 | 386 | 6 | 276 |
| XGBoost | equals_count | 76.10% | 1250 | 1001 | 386 | 6 | 232 |

## Preprocessing audit

The exported features matched the shared extractor. The training portion contained no missing feature values. We verified that the median imputer and scaler fitted only on the 11,200 fitting rows in each fold, with 2,800 separate validation rows. We checked all 18 features with controlled URL pairs. For example, replacing a character with a slash in the query changed only the slash count, while adding the optional root slash to a domain left all features identical under the existing extractor.

| Feature | Min | Median | Max | Missing | Nonzero | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| url_length | 7.0 | 41.0000 | 421.0000 | 0 | 14000 | 279 |
| hostname_length | 4.0 | 16.0000 | 209.0000 | 0 | 14000 | 94 |
| path_length | 1.0 | 16.0000 | 371.0000 | 0 | 14000 | 180 |
| query_length | 0.0 | 0.0000 | 337.0000 | 0 | 3076 | 215 |
| digit_count | 0.0 | 3.0000 | 165.0000 | 0 | 8973 | 104 |
| digit_ratio | 0.0 | 0.0476 | 0.7778 | 0 | 8973 | 1586 |
| dot_count | 1.0 | 2.0000 | 24.0000 | 0 | 14000 | 19 |
| hyphen_count | 0.0 | 0.0000 | 31.0000 | 0 | 5011 | 27 |
| slash_count | 1.0 | 2.0000 | 22.0000 | 0 | 14000 | 17 |
| at_count | 0.0 | 0.0000 | 1.0000 | 0 | 34 | 2 |
| question_mark_count | 0.0 | 0.0000 | 2.0000 | 0 | 3079 | 3 |
| equals_count | 0.0 | 0.0000 | 20.0000 | 0 | 3089 | 18 |
| percent_count | 0.0 | 0.0000 | 114.0000 | 0 | 387 | 50 |
| path_depth | 0.0 | 2.0000 | 21.0000 | 0 | 12540 | 18 |
| hostname_label_count | 0.0 | 2.0000 | 25.0000 | 0 | 12229 | 18 |
| host_is_ip | 0.0 | 0.0000 | 1.0000 | 0 | 1771 | 2 |
| host_has_punycode | 0.0 | 0.0000 | 1.0000 | 0 | 5 | 2 |
| has_nonstandard_port | 0.0 | 0.0000 | 1.0000 | 0 | 717 | 2 |

## Homepage augmentation on unseen hosts

We used two fixed audits from the full dataset. The homepage audit contained 200 benign, 200 phishing, and 200 malware URLs. No eligible defacement homepage was available. The non-homepage audit contained 200 URLs per class. The audit hosts were absent from the original sample and the added training rows, with one URL per host in each audit. We compared the existing models with two equally sized training additions drawn from the same data source. The comparison changed the training data while keeping model settings fixed.

| Audit | Model | Training variant | False alerts | Malicious misses | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Homepage | Decision Tree | Add 1,000 benign homepages | 28 | 252 | 0.4114 |
| Homepage | Decision Tree | Add 1,000 benign non-homepages | 138 | 57 | 0.3881 |
| Homepage | Decision Tree | Saved baseline | 138 | 63 | 0.3885 |
| Homepage | Gaussian Naive Bayes | Add 1,000 benign homepages | 76 | 264 | 0.2012 |
| Homepage | Gaussian Naive Bayes | Add 1,000 benign non-homepages | 198 | 4 | 0.1668 |
| Homepage | Gaussian Naive Bayes | Saved baseline | 198 | 4 | 0.1730 |
| Homepage | Random Forest | Add 1,000 benign homepages | 24 | 260 | 0.4199 |
| Homepage | Random Forest | Add 1,000 benign non-homepages | 175 | 24 | 0.3378 |
| Homepage | Random Forest | Saved baseline | 168 | 32 | 0.3478 |
| Homepage | Support Vector Machine (SVM) | Add 1,000 benign homepages | 11 | 298 | 0.3976 |
| Homepage | Support Vector Machine (SVM) | Add 1,000 benign non-homepages | 198 | 0 | 0.2661 |
| Homepage | Support Vector Machine (SVM) | Saved baseline | 199 | 0 | 0.2606 |
| Homepage | XGBoost | Add 1,000 benign homepages | 16 | 272 | 0.4293 |
| Homepage | XGBoost | Add 1,000 benign non-homepages | 151 | 33 | 0.3913 |
| Homepage | XGBoost | Saved baseline | 163 | 27 | 0.3713 |
| Non-homepage | Decision Tree | Add 1,000 benign homepages | 93 | 55 | 0.6941 |
| Non-homepage | Decision Tree | Add 1,000 benign non-homepages | 80 | 86 | 0.6800 |
| Non-homepage | Decision Tree | Saved baseline | 101 | 61 | 0.6688 |
| Non-homepage | Gaussian Naive Bayes | Add 1,000 benign homepages | 114 | 67 | 0.5176 |
| Non-homepage | Gaussian Naive Bayes | Add 1,000 benign non-homepages | 151 | 33 | 0.4953 |
| Non-homepage | Gaussian Naive Bayes | Saved baseline | 146 | 37 | 0.5083 |
| Non-homepage | Random Forest | Add 1,000 benign homepages | 70 | 53 | 0.7462 |
| Non-homepage | Random Forest | Add 1,000 benign non-homepages | 57 | 77 | 0.7520 |
| Non-homepage | Random Forest | Saved baseline | 72 | 46 | 0.7455 |
| Non-homepage | Support Vector Machine (SVM) | Add 1,000 benign homepages | 76 | 55 | 0.7320 |
| Non-homepage | Support Vector Machine (SVM) | Add 1,000 benign non-homepages | 64 | 77 | 0.7270 |
| Non-homepage | Support Vector Machine (SVM) | Saved baseline | 80 | 51 | 0.7276 |
| Non-homepage | XGBoost | Add 1,000 benign homepages | 73 | 54 | 0.7587 |
| Non-homepage | XGBoost | Add 1,000 benign non-homepages | 65 | 67 | 0.7590 |
| Non-homepage | XGBoost | Saved baseline | 78 | 50 | 0.7421 |

Adding benign homepage examples reduced homepage false alerts across all five models and increased malicious misses. For XGBoost, false alerts fell from 163 to 16 and misses rose from 27 to 272. We retained the saved baseline.

## Balanced homepage augmentation

We compared the current XGBoost training set (A) with two additions of 400 URLs each. B added homepages and C added interior pages. Both additions contained 200 benign, 100 phishing, and 100 malware URLs. The three variants used the same 18 features, imputation, scaling, and saved XGBoost settings (200 estimators, maximum depth 6, learning rate 0.3). The two experimental pipelines started with the exact saved training feature CSV. The refitted baseline matched the saved model's predictions on both audits.

We drew the audits and additions from the cleaned full dataset. We excluded every host in the original 20,000-URL sample, normalized a leading www. and a trailing dot for grouping, and used one URL per host per pool after excluding conflicting host labels within that pool. We reserved both audits before sampling either addition and verified that all five host sets were pairwise disjoint. The sampling seeds for homepage audit, interior audit, homepage addition, and interior addition were 871, 919, 967, and 1013, respectively, incremented by class index within each draw. The homepage audit contained 200 benign, 200 phishing and 200 malware URLs. The interior audit contained 200 URLs per class, including defacement. These are draws from the original data source. Overlap with the earlier audit was not checked. The 6,000 held-out test URLs stayed reserved.

| Audit | Variant | False alerts | Malicious misses | F1 |
| --- | --- | ---: | ---: | ---: |
| Homepage | A: Baseline | 163/200 (81.50%) | 28/400 (7.00%) | 38.36% |
| Homepage | B: Add homepages | 136/200 (68.00%) | 67/400 (16.75%) | 42.53% |
| Homepage | C: Add interior pages | 161/200 (80.50%) | 28/400 (7.00%) | 38.47% |
| Interior | A: Baseline | 76/200 (38.00%) | 64/600 (10.67%) | 74.81% |
| Interior | B: Add homepages | 82/200 (41.00%) | 72/600 (12.00%) | 73.39% |
| Interior | C: Add interior pages | 72/200 (36.00%) | 67/600 (11.17%) | 74.22% |


B reduced homepage false alerts by 27 but added 39 malicious homepage misses, comprising 25 phishing and 14 malware URLs. It also increased both error counts on interior pages. C left homepage misses unchanged and prevented two homepage false alerts; on interior pages it prevented four false alerts and added three misses. We kept the original XGBoost model because B failed the requirement to reduce false alerts without increasing malicious misses, and C showed a small, mixed change.

## XGBoost tree count

We cloned the saved XGBoost pipeline for each run and set `xgbclassifier__n_estimators` to 200, 300, or 400. Each variant used the 28,000 training rows and the same five stratified validation folds with seed 42. We kept the maximum depth at 6 and the learning rate at 0.3. Imputation and scaling were fitted within each fold. The 12,000 held-out rows and the external exam were reserved.

For the error counts, we kept only validation URLs whose normalized hostname was absent from the corresponding fold's training rows. Host normalization folded a leading `www.`, trailing DNS dots, internationalized domains, and equivalent IP spellings. A non-benign prediction counts as an alert. The F1 columns use all rows in each respective fold split.

| Trees | Mean train F1 | Mean validation F1 | False alerts on 956 benign homepages | Misses on 5,445 phishing URLs | Misses on the 1,917 phishing homepages within those URLs | Mean fit time per fold |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 | 89.71% | 81.29% | 788 | 814 | 162 | 1.64 s |
| 300 | 91.60% | 81.28% | 784 | 837 | 180 | 2.55 s |
| 400 | 92.63% | 81.10% | 757 | 859 | 194 | 3.43 s |

The training score rose with tree count while the validation score declined slightly. At 400 trees, there were 31 fewer false alerts and 45 additional missed phishing URLs. We kept the 200-tree configuration because it retained the best phishing detection and the highest mean validation F1 in these runs.

## Manual XGBoost settings on the balanced sample

We used the user-supplied balanced 20,000-URL CSV and the Tuning lab defaults. Seed 42 produced the project split of 14,000 training and 6,000 reserved URLs. A further stratified split of the training partition set aside 2,800 validation URLs. Each run fitted the same 5,000-row quick sample drawn from the remaining 11,200 URLs. Each variant changed one parameter from the defaults. The validation partition had 700 benign URLs, including 82 homepages, and 700 phishing URLs. Hosts were not grouped for this diagnostic.

| Setting | Validation F1 | False alerts on benign URLs | False alerts on benign homepages | Missed phishing alerts |
| --- | ---: | ---: | ---: | ---: |
| Lab defaults | 77.07% | 207 | 68 | 102 |
| Maximum depth = 4 | 77.05% | 219 | 70 | 97 |
| L2 regularization = 3 | 76.91% | 215 | 69 | 100 |
| Rows sampled per tree = 0.8 | 76.13% | 217 | 71 | 109 |
| Learning rate = 0.15 | 77.15% | 207 | 70 | 99 |
| Minimum child weight = 3 | 76.32% | 216 | 69 | 108 |
| Minimum gain to split (gamma) = 0.25 | 78.10% | 196 | 68 | 91 |

Gamma at 0.25 reduced both overall false alerts and missed phishing alerts by 11 on this validation partition. The benign homepage false-alert count stayed at 68. The 6,000 reserved URLs and the external exam were held out. These were temporary comparisons with no model export.

## External exam with URL character n-grams

We compared the saved XGBoost pipeline with logistic regression using the same 18 numeric features and character n-grams. The experimental model used the 28,000 training rows from the 40k run. The external exam used 100 benign homepages and 100 phishing URLs on different hosts, excluding all hosts from the 40k project sample. The comparison model reduced benign false alerts from 88 to 75 and increased missed phishing alerts from 31 to 40. The saved XGBoost configuration stayed in service.

## XGBoost sweep across ten hyperparameters

The sweep used the same balanced 20,000-URL CSV as the manual experiment. Each configuration used the full 14,000-row training partition through five stratified folds, with preprocessing fitted within each fold. The 6,000-row test partition was scored after validation ranking. Each sweep changed one parameter and evaluated ten values around the Tuning lab defaults. The 100 sweep entries represented 91 unique configurations because they shared one baseline.

The [sensitivity chart](xgboost-hyperparameter-sensitivity.png) ranks the tested parameters by the difference between their highest and lowest mean CV F1, in percentage points. Interpret the ranking within the tested ranges and fixed baseline settings. The comparison below tracks false alerts on benign pages and missed phishing alerts.

The largest validation swings came from maximum depth (3.15 points), gamma (2.20), and learning rate (2.14). Depth 6 already gave the best score in its own sweep. The highest mean validation result came from `colsample_bytree = 0.65`, with 79.13% F1 versus 78.91% for the baseline.

| Setting | Held-out F1 | False alerts on 1,500 benign URLs | False alerts on 179 benign homepages | Misses on 1,500 phishing URLs |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 79.83% | 455 | 145 | 203 |
| CV winner, colsample_bytree = 0.65 | 79.67% | 458 | 152 | 194 |

The validation winner detected nine additional phishing URLs in the held-out partition. It also increased false alerts and scored slightly lower on held-out F1. We kept the app's saved configuration.

## External comparison of the XGBoost sweep winners

The comparison used the saved app pipeline from the 40k run and nine unique settings from the ten sweeps. The depth and row-sampling sweeps preferred the 20k baseline. Each experimental pipeline was trained on the same 14,000 rows from the balanced sample. The saved app pipeline was loaded directly.

We scored 600 URLs from the separately supplied labeled CSV and 600 from the cleaned full CSV, a same-origin check. Each set contains 100 examples from each of six groups: benign homepages, benign interior URLs, phishing homepages, phishing interior URLs, malware, and defacement. We excluded hosts in both project samples and the earlier 200-URL exam. The source pools shared 172,188 eligible hosts, so the two sampled exams were drawn with distinct hosts across both sets. The PDF was a separate qualitative check on 16 links.

| Configuration | External CSV F1 | Same-origin CSV F1 | Benign homepage false alerts / 200 | Benign interior false alerts / 200 | Missed phishing alerts / 400 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current app | 67.64% | 72.73% | 175 | 40 | 74 |
| 20k defaults | 63.02% | 71.68% | 165 | 66 | 74 |
| CV winner, colsample_bytree = 0.65 | 64.12% | 72.06% | 171 | 64 | 68 |
| gamma = 0.01 | 64.14% | 72.84% | 166 | 63 | 70 |
| reg_lambda = 5 | 64.02% | 73.97% | 165 | 58 | 71 |

The app achieved the highest combined F1 at 70.19%, followed by `reg_lambda = 5` at 68.96%. On the external CSV, the CV winner fixed one benign-homepage false alert and introduced four. It caught 13 phishing URLs the app missed and missed nine the app caught. It classified 299 of the 400 phishing URLs with the exact phishing label across both tests, compared with 300 for the app. Its alert gain includes phishing URLs predicted as another harmful class.

`gamma = 0.01` and `reg_alpha = 0.1` satisfied the gate of no additional benign-homepage false alerts or missed phishing alerts on either source. Both increased false alerts on benign interior pages. The homepage improvement for `gamma = 0.01` came from the same-origin CSV, where it fixed 11 existing homepage errors and introduced two. On the external CSV it fixed three and introduced three.

In the PDF check, all ten configurations classified all seven public homepage examples as phishing, including NASA, Wikipedia, and GitHub. On the synthetic software-download example, the app and the strongest 20k candidate (`reg_lambda = 5`) predicted defacement, while the CV winner predicted benign. We used these as examples of prediction behavior. The overall comparison favored keeping the saved model.

## XGBoost with URL-length IQR outliers removed from training

We compared the current XGBoost pipeline with a refit that excluded all training rows outside the raw-length IQR fences for their class. This matches the raw-length rule in the [EDA](../notebooks/eda.ipynb), using Q1 − 1.5 × IQR and Q3 + 1.5 × IQR. Each CV fold computed the fences on its 22,400 fitting rows. For the final fit the fences came from the 28,000-row training partition. Both variants used the same stratified 70/30 split and five folds with seed 42, 200 trees, depth 6, learning rate 0.3, and the same preprocessing fitted on their respective training rows. Every validation and test row was scored. The full-data refit reproduced all 12,000 predictions and probability vectors from the app's saved model exactly.

### Rows flagged by class

| Class | Lower fence | Upper fence | Training before | Training removed | Training after | Test flagged |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Benign | -30.5 | 133.5 | 8,770 | 337 | 8,433 | 160 |
| Defacement | -22.5 | 181.5 | 6,353 | 202 | 6,151 | 111 |
| Malware | 4.5 | 80.5 | 5,436 | 461 | 4,975 | 182 |
| Phishing | -12.5 | 87.5 | 7,441 | 663 | 6,778 | 273 |
| **Total** | | | **28,000** | **1,663** | **26,337** | **726** |

### Validation and held-out metrics

| Metric | All training rows | Training IQR outliers removed |
| --- | ---: | ---: |
| CV accuracy, mean ± SD | 80.06% ± 0.67 pp | 76.84% ± 0.75 pp |
| CV F1, mean ± SD | 81.29% ± 0.64 pp | 78.03% ± 0.73 pp |
| CV Macro ROC-AUC OvR, mean ± SD | 0.9500 ± 0.0026 | 0.9192 ± 0.0030 |
| Test accuracy (12,000 URLs) | 80.23% | 77.15% |
| Test F1 | 81.45% | 78.42% |
| Test Macro ROC-AUC OvR | 0.9524 | 0.9204 |

| Fold | Training rows removed | Accuracy before → after | F1 before → after | Macro ROC-AUC OvR before → after |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,353 | 80.07% → 77.48% | 81.27% → 78.63% | 0.9500 → 0.9217 |
| 2 | 1,340 | 78.95% → 75.52% | 80.25% → 76.75% | 0.9466 → 0.9152 |
| 3 | 1,295 | 80.68% → 77.16% | 81.88% → 78.30% | 0.9489 → 0.9159 |
| 4 | 1,364 | 80.80% → 77.52% | 82.04% → 78.75% | 0.9544 → 0.9219 |
| 5 | 1,350 | 79.80% → 76.50% | 81.03% → 77.69% | 0.9500 → 0.9215 |

### Error counts on the same test URLs

An alert is any non-benign prediction. A miss is a known harmful URL labeled benign.

| Test error | All training rows | Training IQR outliers removed |
| --- | ---: | ---: |
| False alerts / 3,759 benign URLs | 989 | 1,011 |
| False alerts / 427 benign homepages | 358 | 355 |
| Missed phishing / 3,189 phishing URLs | 419 | 581 |
| Missed harmful URLs / 8,241 harmful URLs | 769 | 1,016 |

The 726 test rows flagged by the training fences had 79.48% versus 23.55% accuracy and 79.99% versus 17.98% F1. In this subset, false alerts rose from 36 to 102 among 160 benign URLs, and phishing misses rose from 50 to 194 among 273 phishing URLs. On the 11,274 URLs inside the fences, accuracy moved from 80.27% to 80.60%, and F1 moved from 81.54% to 81.88%. Across the full test set, filtering corrected 217 predictions and turned 586 correct predictions into errors. The test flags were applied retrospectively for this breakdown using the known labels.

### Per-class test results

| Class | Support | Precision before → after | Recall before → after | F1 before → after |
| --- | ---: | ---: | ---: | ---: |
| Benign | 3,759 | 78.27% → 73.01% | 73.69% → 73.10% | 75.91% → 73.06% |
| Defacement | 2,722 | 84.41% → 78.44% | 83.73% → 83.54% | 84.06% → 80.91% |
| Phishing | 3,189 | 70.03% → 69.20% | 80.09% → 73.41% | 74.72% → 71.24% |
| Malware | 2,330 | 95.74% → 96.98% | 86.87% → 81.33% | 91.09% → 88.47% |

Confusion matrices in class order benign, defacement, phishing, and malware, with each row showing the actual class.

| Actual | Predicted counts with all training rows | Predicted counts after filtering |
| --- | --- | --- |
| Benign | 2,770, 202, 738, 49 | 2,748, 291, 690, 30 |
| Defacement | 241, 2,279, 190, 12 | 233, 2,274, 205, 10 |
| Phishing | 419, 187, 2,554, 29 | 581, 248, 2,341, 19 |
| Malware | 109, 32, 165, 2,024 | 202, 86, 147, 1,895 |

The comparison ran as an inline script with the project interpreter `.venv\Scripts\python.exe -u -`. It fit ten CV pipelines and two final pipelines and scored the saved app model for the baseline equivalence check.

## XGBoost with 12.5% URL-length IQR outliers in training

We applied the proposed 5,000/40,000 ratio (12.5%) to each training partition: 2,800 of 22,400 rows per CV fit and 3,500 of 28,000 rows in the final fit. We computed raw-length IQR fences by class on the original fitting rows, then froze those fences for selecting and evaluating replacements. The 70/30 split, five validation folds, seed 42, 18 features, and saved XGBoost settings were the same as in the preceding experiment. The fitted baseline agreed with all 12,000 saved-model class predictions.

We drew replacement URLs from the cleaned full corpus and excluded all URLs and normalized hosts in the original 40,000-row sample. Each added URL came from a distinct new host. We allocated additions to the classes with the fewest outliers until those classes exhausted their eligible host pools, then continued with the other classes. Replacements always had the same label as the removed row. The matched control removed the same in-fence rows and replaced them with other in-fence URLs of the same class.

| Class | Training rows per arm | Original outliers | Outlier replacements | Outliers after enrichment | Eligible distinct outlier hosts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benign | 8,770 | 337 | 968 | 1,305 | 3,936 |
| Defacement | 6,353 | 202 | 11 | 213 | 11 |
| Malware | 5,436 | 461 | 217 | 678 | 217 |
| Phishing | 7,441 | 663 | 641 | 1,304 | 2,153 |
| **Total** | **28,000** | **1,663** | **1,837** | **3,500** | |

The two replacement arms removed the same 1,837 ordinary examples, including 94 benign and 190 phishing homepages. The 12,000 test rows were scored as supplied, including 726 outside the training fences.

| Metric | Current baseline | Regular replacements | 12.5% outliers |
| --- | ---: | ---: | ---: |
| CV accuracy, mean ± SD | 80.06% ± 0.67 pp | 79.87% ± 0.39 pp | 79.81% ± 0.64 pp |
| CV F1, mean ± SD | 81.29% ± 0.64 pp | 81.11% ± 0.38 pp | 81.02% ± 0.60 pp |
| CV Macro ROC-AUC OvR, mean | 0.9500 | 0.9496 | 0.9491 |
| Test accuracy | 80.23% | 80.04% | 80.07% |
| Test F1 | 81.45% | 81.24% | 81.29% |
| Test Macro ROC-AUC OvR | 0.9524 | 0.9521 | 0.9511 |
| False alerts / 3,759 benign | 989 | 898 | 999 |
| False alerts / 427 benign homepages | 358 | 295 | 336 |
| Misses / 3,189 phishing | 419 | 503 | 431 |
| Misses / 8,241 harmful URLs | 769 | 886 | 772 |

| Fold | Matched replacements | Baseline F1 | Regular replacement F1 | Enriched F1 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,447 | 81.27% | 81.37% | 81.16% |
| 2 | 1,460 | 80.25% | 80.49% | 80.09% |
| 3 | 1,505 | 81.88% | 81.35% | 81.43% |
| 4 | 1,436 | 82.04% | 81.49% | 81.79% |
| 5 | 1,450 | 81.03% | 80.84% | 80.65% |

| Test group | Metric | Current baseline | Regular replacements | 12.5% outliers |
| --- | --- | ---: | ---: | ---: |
| Outside IQR fences (726) | F1 | 79.99% | 81.36% | 85.84% |
| Outside IQR fences | Benign false alerts | 36 | 30 | 9 |
| Outside IQR fences | Missed phishing | 50 | 43 | 46 |
| Inside IQR fences (11,274) | F1 | 81.54% | 81.23% | 81.01% |
| Inside IQR fences | Benign false alerts | 953 | 868 | 990 |
| Inside IQR fences | Missed phishing | 369 | 460 | 385 |

| Test class | Baseline F1 | Regular replacement F1 | Enriched F1 |
| --- | ---: | ---: | ---: |
| Benign | 75.91% | 76.23% | 75.71% |
| Defacement | 84.06% | 83.62% | 83.92% |
| Phishing | 74.72% | 74.11% | 74.31% |
| Malware | 91.09% | 91.01% | 91.21% |

Enrichment corrected 259 baseline errors and introduced 278 new ones. It improved performance on unusual lengths and reduced benign-homepage false alerts by 22, while missing 12 more phishing URLs overall. Regular replacements reduced benign-homepage false alerts by 63 and missed 84 more phishing URLs overall. The original baseline had the highest overall F1 on both validation and test and missed the fewest phishing URLs.

The comparison ran as an inline script with `.venv\Scripts\python.exe -u -` and completed 15 CV fits and three final fits.

### Follow-up with a 17.5% training target

We repeated the same protocol at 7,000/40,000 (17.5%): 3,920 flagged URLs in each 22,400-row fold fit and 4,900 in the final 28,000-row fit. The final enrichment replaced 3,237 in-fence URLs with outliers from new hosts. All labels stayed fixed within each replacement. Additions were 1,668 benign, 11 defacement, 1,341 phishing, and 217 malware. The defacement and malware pools reached the same distinct-host limits as the 12.5% run.

| Metric | Current baseline | 12.5% outliers | 17.5% outliers |
| --- | ---: | ---: | ---: |
| CV F1, mean ± SD | 81.29% ± 0.64 pp | 81.02% ± 0.60 pp | 80.80% ± 0.69 pp |
| Test accuracy | 80.23% | 80.07% | 79.62% |
| Test F1 | 81.45% | 81.29% | 80.83% |
| Test Macro ROC-AUC OvR | 0.9524 | 0.9511 | 0.9497 |
| F1 outside IQR fences (726 URLs) | 79.99% | 85.84% | 85.28% |
| F1 inside IQR fences (11,274 URLs) | 81.54% | 81.01% | 80.57% |
| False alerts / 3,759 benign | 989 | 999 | 1,028 |
| False alerts / 427 benign homepages | 358 | 336 | 349 |
| Missed phishing / 3,189 phishing | 419 | 431 | 431 |
| Missed harmful URLs / 8,241 harmful | 769 | 772 | 761 |

At 17.5%, the classifier missed 40 phishing URLs outside the fences versus 46 at 12.5%, and 391 inside the fences versus 385 at 12.5%. The six additional catches in one group were offset by six additional misses in the other. The 17.5% matched control replaced the same rows with in-fence URLs and reached 81.01% test F1, with 321 benign-homepage false alerts and 495 missed phishing URLs. The baseline reproduced all saved-model class predictions on the test partition.

### Follow-up with 7.5% and 10% training targets

We repeated the same protocol at the equivalent of 3,000 and 4,000 outliers per 40,000 URLs. These doses correspond to 2,100 and 2,800 outliers in the 28,000-row fit. Each replacement used a distinct new host and replaced an in-fence row of the same class. The 7.5% run added 275 benign, 11 defacement, 0 phishing, and 151 malware outliers. The 10% run added 618 benign, 11 defacement, 291 phishing, and 217 malware outliers. The experiment reused the validation folds and the same untouched 12,000 test rows.

| Metric | Current baseline | 7.5% outliers | 10% outliers | 12.5% outliers | 17.5% outliers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Outliers in training | 1,663 | 2,100 | 2,800 | 3,500 | 4,900 |
| CV F1 | 81.29% | 81.17% | 81.11% | 81.02% | 80.80% |
| Test F1 | 81.45% | 81.31% | 81.25% | 81.29% | 80.83% |
| Test F1 outside IQR fences | 79.99% | 81.48% | 85.23% | 85.84% | 85.28% |
| False alerts on benign homepages | 358 | 359 | 344 | 336 | 349 |
| Missed phishing alerts | 419 | 439 | 426 | 431 | 431 |

The 7.5% and 10% runs reached 80.08% and 80.04% test accuracy, and 0.9518 and 0.9515 test Macro ROC-AUC OvR. Their matched in-fence controls reached 81.38% and 81.51% test F1, with 347 and 323 homepage false alerts and 450 and 462 missed phishing alerts, respectively. Among enrichment variants that lowered homepage false alerts, 10% added the fewest phishing misses. The original configuration retained the fewest phishing misses overall and the highest F1 of the outlier-enrichment runs. The 25% target was outside these experiments.

### Exploratory runs at 25% and 37.5%

We applied the 10,000/40,000 and 15,000/40,000 ratios to the same 28,000 training rows, reaching 7,000 and 10,500 outliers under fixed training fences. Replacements preserved class counts. The 25% arm added 5,337 URLs with one per new host. The 37.5% arm needed up to two URLs per host in the CV folds and four per host in the final fit. These were the smallest feasible caps. The final 8,837 additions in that arm represented 6,034 distinct new hosts. Its results reflect the higher outlier share and the host reuse needed to reach it.

| Additions by class | 25% outliers | 37.5% outliers |
| --- | ---: | ---: |
| Benign | 3,003 | 5,404 |
| Defacement | 11 | 24 |
| Phishing | 2,106 | 3,170 |
| Malware | 217 | 239 |

| Metric | Current baseline | 25% outliers | 37.5% outliers |
| --- | ---: | ---: | ---: |
| CV F1, mean ± SD | 81.29% ± 0.64 pp | 80.06% ± 0.53 pp | 78.12% ± 0.77 pp |
| Test accuracy | 80.23% | 79.09% | 76.89% |
| Test F1 | 81.45% | 80.26% | 77.93% |
| Test Macro ROC-AUC OvR | 0.9524 | 0.9483 | 0.9430 |
| Test F1 outside IQR fences | 79.99% | 86.94% | 87.83% |
| Test F1 inside IQR fences | 81.54% | 79.86% | 77.34% |
| False alerts / 3,759 benign | 989 | 1,130 | 1,509 |
| False alerts / 427 benign homepages | 358 | 355 | 413 |
| Missed phishing / 3,189 phishing | 419 | 395 | 268 |
| Missed harmful URLs / 8,241 harmful URLs | 769 | 682 | 454 |

The matched in-fence controls scored 80.85% and 80.44% test F1 at the same replacement sizes. Their homepage false alerts were 253 and 159, and their missed phishing alerts were 610 and 741, respectively. Both enrichment doses improved the outlier subgroup and reduced missed phishing alerts relative to the original baseline. Both produced more false alerts across all benign URLs. In both runs, the baseline predictions matched the saved app model on all 12,000 test URLs.

### Midpoint run at 11.25%

The 4,500/40,000 target corresponds to 3,150 outliers in the 28,000-row final fit. We followed the same fold-local IQR rules and replaced 1,487 in-fence training URLs with outliers of the same class, one per new host. The additions were 793 benign, 11 defacement, 466 phishing, and 217 malware. The baseline again reproduced the app's predictions exactly on the 12,000 test URLs.

| Metric | Current baseline | 10% outliers | 11.25% outliers | 12.5% outliers |
| --- | ---: | ---: | ---: | ---: |
| CV F1 | 81.29% | 81.11% | 81.06% | 81.02% |
| Test F1 | 81.45% | 81.25% | 81.48% | 81.29% |
| Test F1 outside IQR | 79.99% | 85.23% | 86.00% | 85.84% |
| Test false alerts on all benign URLs | 989 | 985 | 991 | 999 |
| Test false alerts on benign homepages | 358 | 344 | 354 | 336 |
| Test missed phishing alerts | 419 | 426 | 417 | 431 |

The midpoint test accuracy was 80.26% and Macro ROC-AUC OvR was 0.9518. It corrected 227 baseline errors and introduced 223 new ones. Its matched in-fence control reached 81.49% test F1, with 321 homepage false alerts and 477 missed phishing URLs. The midpoint met the two target error criteria on the reused test split by narrow margins. The baseline scored higher across CV folds. Treat the midpoint as a candidate for a fresh external evaluation.

The team originally chose the 4,500-equivalent fit for the app and trained XGBoost from a separate 28,000-row CSV. The figures above describe the original fold-local replacement experiment. The active [training notebook](../notebooks/train_and_test.ipynb) uses a shared CSV for all five models.

## Shared-data comparison at 11.25% outliers

We compared the current 40,000-row dataset with an alternative that used more URL-length outliers in training. Both variants used the same 12,000 test URLs, class counts, outer split with seed 42, and five validation folds. We held each model's previously tuned hyperparameters constant for the comparison and refit its imputer and scaler with each fit.

We calculated the raw URL-length IQR fences per class using only each fold's fitting rows. We replaced ordinary training rows with outliers of the same class from distinct hosts absent from the working sample. The fitting subset in each fold contained 2,520 outliers after enrichment. The 28,000-row final comparison went from 1,668 to 3,150 outliers, the 11.25% ratio corresponding to 4,500 per 40,000. It used 788 benign, 11 defacement, 466 phishing, and 217 malware replacements. The 80 curated training homepages and all test rows were kept in both versions.

| Model | Current CV F1 | Enriched CV F1 | CV change (pp) | Current test F1 | Enriched test F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | 50.320% | 38.554% | -11.766 | 49.807% | 37.934% |
| Decision Tree | 77.262% | 76.587% | -0.675 | 77.681% | 76.830% |
| Random Forest | 80.692% | 80.722% | +0.030 | 81.100% | 81.121% |
| XGBoost | 80.954% | 80.890% | -0.064 | 81.335% | 81.238% |
| Support Vector Machine (SVM) | 77.634% | 77.227% | -0.407 | 77.454% | 77.133% |

Only Random Forest improved in cross-validation, by 0.030 percentage points. Its false alerts on all benign test URLs rose from 950 to 967 and its phishing misses fell from 430 to 422. We kept the current 40,000 rows for shared training. The same test split has been used in earlier experiments, so the test scores are descriptive. The selection rule used the paired CV results and required improvement for at least three models.

## Removing internal label conflicts

We removed both labels for each of the 15 internally disputed normalized addresses. This excluded 26 training rows and four test rows, split evenly between benign and phishing in each partition. We held the original stratified partition assignments fixed. We compared the five saved models trained on 28,000 rows with the same pipelines refitted on 27,974 rows. We scored both groups on the same 11,996 test URLs. All five refits used their previously tuned parameters. The comparison kept the current homepage sample and did not use the 1,000-homepage variant.

Test support was 3,757 benign, 2,722 defacement, 3,187 phishing, and 2,330 malware URLs. F1, precision, and recall give the four classes equal weight. Each cell shows the score before removal followed by the score after removal.

| Model | Accuracy | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | 49.26% ? 49.36% | 60.85% ? 60.92% | 51.40% ? 51.49% | 49.83% ? 49.96% |
| Decision Tree | 76.45% ? 76.68% | 77.96% ? 78.13% | 77.51% ? 77.75% | 77.69% ? 77.89% |
| Random Forest | 79.83% ? 79.97% | 81.97% ? 82.14% | 80.55% ? 80.68% | 81.10% ? 81.24% |
| XGBoost | 80.10% ? 80.09% | 82.00% ? 81.95% | 81.00% ? 80.95% | 81.34% ? 81.31% |
| Support Vector Machine (SVM) | 76.28% ? 76.27% | 78.20% ? 78.19% | 77.02% ? 77.00% | 77.46% ? 77.45% |

| Model | Benign false alerts | Phishing predicted benign | Phishing predicted as another class | False alerts on 80 separate homepages |
| --- | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | 2,226 ? 2,220 | 523 ? 521 | 2,481 ? 2,471 | 80 ? 80 |
| Decision Tree | 1,091 ? 1,092 | 551 ? 542 | 865 ? 851 | 65 ? 65 |
| Random Forest | 934 ? 938 | 453 ? 439 | 678 ? 654 | 68 ? 68 |
| XGBoost | 997 ? 981 | 415 ? 425 | 643 ? 654 | 69 ? 68 |
| Support Vector Machine (SVM) | 1,086 ? 1,088 | 432 ? 433 | 727 ? 727 | 80 ? 80 |

| Model | Benign F1 | Defacement F1 | Phishing F1 | Malware F1 |
| --- | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | 46.91% ? 47.03% | 51.38% ? 51.43% | 31.81% ? 32.14% | 69.20% ? 69.22% |
| Decision Tree | 72.30% ? 72.50% | 78.83% ? 79.41% | 70.25% ? 70.43% | 89.37% ? 89.23% |
| Random Forest | 75.99% ? 76.12% | 83.11% ? 83.11% | 74.06% ? 74.31% | 91.24% ? 91.41% |
| XGBoost | 75.81% ? 75.95% | 83.87% ? 83.80% | 74.41% ? 74.38% | 91.28% ? 91.09% |
| Support Vector Machine (SVM) | 71.97% ? 71.92% | 78.73% ? 78.71% | 71.92% ? 71.92% | 87.23% ? 87.23% |

Decision Tree, Random Forest, and Gaussian Naive Bayes improved slightly in F1. XGBoost lost 0.037 percentage points and passed 10 additional phishing URLs as benign. SVM lost 0.015 percentage points. The primary prediction model and active dataset remain on the baseline. The 471 addresses disputed across sources were outside this removal experiment.

Excluded CSV record numbers count the header as record 1.

| Partition | Label | Record numbers |
| --- | --- | --- |
| Training | benign | 1198, 10590, 10930, 18984, 21380, 22667, 22866, 23567, 24060, 24365, 25077, 25491, 26160 |
| Training | phishing | 2362, 2991, 12737, 13986, 14659, 28536, 28799, 29673, 29974, 30346, 30993, 31068, 32118 |
| Test | benign | 6153, 24563 |
| Test | phishing | 2171, 12576 |

## Improving phishing detection with a false alert cap

We compared two decision rules using the existing 18 features. The first let Random Forest override XGBoost only when the predicted classes were benign or phishing and the two scores were close. We selected its conditions on five validation folds. The rule reduced false alerts on the reused test set from 997 to 977 compared with the saved model, and increased phishing predicted as benign from 415 to 424, so it missed the joint goal.

The second rule combined the four class scores from 20% XGBoost and 80% Random Forest, then added 0.05 to the phishing score before taking the highest score. We chose the weight and offset using out-of-fold predictions on the training portion only. The search required fewer phishing URLs predicted as benign, at least as many correctly identified phishing URLs, and no increase in benign false alerts relative to the original XGBoost training protocol. Both component models were trained on the same 27,974 training rows after the conflicting labels were excluded. The four disputed test rows were excluded from scoring in both versions.

| Evaluation group and measure | Saved XGBoost | Combined scores |
| --- | ---: | ---: |
| Same 11,996 test URLs, benign false alerts | 997 | 991 |
| Same test URLs, phishing predicted benign | 415 | 395 |
| Same test URLs, phishing correctly identified | 2,544 | 2,609 |
| Same test URLs, F1 | 81.34% | 81.46% |
| Earlier 80 benign homepages, false alerts | 69 | 69 |
| Additional 100 benign homepages, false alerts | 85 | 84 |
| Additional 100 benign interior pages, false alerts | 23 | 22 |
| Additional 200 phishing URLs, predicted benign | 96 | 90 |
| Additional 200 phishing URLs, correctly identified | 73 | 88 |

The 400 additional URLs were sampled once from the labeled `Malicious URL Detection (1).csv` file with seed 90271. We used one URL per hostname after removing a leading `www.` and trailing dot, excluded hosts present anywhere in the active sample and the 80-homepage check, and excluded hosts with conflicting labels in that source. The model settings were fixed before drawing or scoring this additional sample. The source labels were used as references. The high false alert count on homepages remains a limitation. This was an offline evaluation. The active dataset and prediction app are unchanged.

## Adding Decision Tree to the two-model combination

We trained Decision Tree on the same rows used for the XGBoost and Random Forest comparison and held each model's hyperparameters fixed. We tried 3,591 combinations of positive weights and phishing-score offsets using the same five validation folds. Of those, 1,161 met the two-model false alert cap. None improved phishing detection or phishing-to-benign errors without worsening the other measure. We carried forward the setting with the most correctly identified phishing URLs under the false alert cap. It used 30% XGBoost, 65% Random Forest, and 5% Decision Tree, with an offset of 0.045 on the phishing score.

| Evaluation group and measure | Two models | Three models |
| --- | ---: | ---: |
| Training-fold validation, benign false alerts | 2,225 | 2,218 |
| Training-fold validation, phishing predicted benign | 949 | 981 |
| Training-fold validation, phishing correctly identified | 6,034 | 5,988 |
| Same 11,996 test URLs, benign false alerts | 991 | 989 |
| Same test URLs, phishing predicted benign | 395 | 388 |
| Same test URLs, phishing correctly identified | 2,609 | 2,606 |
| Same test URLs, F1 | 81.46% | 81.63% |
| Earlier 80 benign homepages, false alerts | 69 | 69 |
| Additional 200 benign URLs, false alerts | 106 | 107 |
| Additional 200 phishing URLs, predicted benign | 90 | 96 |
| Additional 200 phishing URLs, correctly identified | 88 | 83 |

On the reused test set, ten more phishing URLs received another malicious label. That accounts for the combination of fewer phishing URLs predicted benign and fewer correctly identified as phishing. We kept the two-model combination as the stronger candidate for the phishing-and-benign goal based on validation and results on the same 400 additional hosts. The app and saved pipelines were left unchanged.

## Adding SVM to the two-model combination

For the SVM trial, we kept the same five validation folds, cleaned training rows, and evaluation sets. Inside each fitting partition, we trained SVM on a stratified 80% split and fit a logistic calibrator on its scores for the remaining 20%. This converted the SVM decision scores to ordered class probabilities. We used the same protocol for the final fit. XGBoost and Random Forest used the entire fitting partition.

We evaluated 3,591 combinations of positive weights and phishing-score offsets. Of these, 1,155 stayed within the two-model validation cap for benign false alerts. None improved phishing detection or phishing-to-benign errors while holding the other phishing measure at least steady. We selected the setting with the most correctly identified phishing URLs under the cap. It used 30% XGBoost, 65% Random Forest, and 5% calibrated SVM, plus 0.045 to the phishing score.

| Evaluation group and measure | Two models | Three models with SVM |
| --- | ---: | ---: |
| Training-fold validation, benign false alerts | 2,225 | 2,224 |
| Training-fold validation, phishing predicted benign | 949 | 962 |
| Training-fold validation, phishing correctly identified | 6,034 | 6,019 |
| Same 11,996 test URLs, benign false alerts | 991 | 989 |
| Same test URLs, phishing predicted benign | 395 | 389 |
| Same test URLs, phishing correctly identified | 2,609 | 2,609 |
| Same test URLs, F1 | 81.46% | 81.61% |
| Earlier 80 benign homepages, false alerts | 69 | 69 |
| Additional 200 benign URLs, false alerts | 106 | 107 |
| Additional 200 phishing URLs, predicted benign | 90 | 96 |
| Additional 200 phishing URLs, correctly identified | 88 | 81 |

The SVM combination improved aggregate F1 on the reused test rows. The two-model combination caught more phishing on validation and the additional hosts. We kept the two-model candidate and left the saved models and application unchanged.

## Comparing XGBoost plus SVM with XGBoost plus Random Forest

We used the same cleaned rows, five validation folds, and SVM calibration protocol as in the three-model trial. We evaluated 399 combinations of positive XGBoost and SVM weights and phishing-score offsets on validation predictions. Of those, 29 met the XGBoost plus Random Forest false alert cap, and none improved the phishing measures under that cap. The best setting under the cap identified 5,793 phishing URLs, compared with 6,034 for XGBoost plus Random Forest, and passed 1,059 phishing URLs as benign, compared with 949. The selected setting used 75% XGBoost, 25% calibrated SVM, and a phishing-score offset of −0.03.

| Evaluation group and measure | XGBoost + Random Forest | XGBoost + SVM |
| --- | ---: | ---: |
| Same 11,996 test URLs, F1 | 81.46% | 81.14% |
| Same test URLs, benign false alerts | 991 | 966 |
| Same test URLs, phishing predicted benign | 395 | 451 |
| Same test URLs, phishing correctly identified | 2,609 | 2,492 |
| Earlier 80 benign homepages, false alerts | 69 | 69 |
| Additional 100 benign homepages, false alerts | 84 | 89 |
| Additional 100 benign interior pages, false alerts | 22 | 22 |
| Additional 200 phishing URLs, predicted benign | 90 | 106 |
| Additional 200 phishing URLs, correctly identified | 88 | 61 |

We kept XGBoost plus Random Forest as the candidate. The SVM pair caught fewer phishing URLs in both evaluation sets and produced more false alerts on the additional hosts. The saved models and application were kept in place.

## Five URL features adapted from PhiUSIIL

We compared the existing 18 features with 23 on the original four-class sample. The five additions were terminal hostname label length (zero for IP addresses), letter ratio, non-alphanumeric character ratio, ampersand count, and count of valid percent-encoded triplets. These adapt ideas in the PhiUSIIL columns `TLDLength`, `LetterRatioInURL`, `SpacialCharRatioInURL`, `NoOfAmpersandInURL`, and `NoOfObfuscatedChar`. We calculated the additions from the original project URL text, using the same prefix and root-path treatment as the existing extractor. Neither webpage attributes nor PhiUSIIL labels entered model training.

We used the same 27,974 cleaned training URLs and 11,996 test URLs in both versions. Each of the five models was refit with the same previously tuned parameters and training-only preprocessing. The ensemble kept its original weights and phishing-score offset. This was a fixed-parameter feature comparison. We also scored the ensemble on the same 400 additional hosts used in the earlier experiment.

| Model | Test F1, 18 → 23 features | Benign false alerts, 18 → 23 | Phishing predicted benign, 18 → 23 |
| --- | ---: | ---: | ---: |
| Gaussian Naive Bayes | 49.96% → 55.93% | 2,220 → 2,758 | 521 → 240 |
| Decision Tree | 77.89% → 78.99% | 1,092 → 976 | 542 → 636 |
| Random Forest | 81.24% → 82.92% | 938 → 847 | 439 → 473 |
| XGBoost | 81.31% → 83.26% | 981 → 845 | 425 → 500 |
| SVM | 77.45% → 81.02% | 1,088 → 928 | 433 → 483 |
| XGBoost + Random Forest | 81.46% → 83.26% | 991 → 896 | 395 → 422 |

| Additional-host ensemble check | 18 features | 23 features |
| --- | ---: | ---: |
| Benign false alerts out of 200 | 106 | 91 |
| Homepage false alerts out of 100 | 84 | 66 |
| Phishing predicted benign out of 200 | 90 | 87 |
| Phishing correctly identified out of 200 | 88 | 83 |

The expanded representation raised F1 for every model on the reused project test set. The ensemble reduced benign false alerts there and on the additional hosts. It let more phishing URLs pass as benign on the project test set and correctly identified fewer phishing URLs on the additional hosts. We kept the deployed feature schema and models unchanged.
