# Feature removal experiments

We evaluated all eighteen URL features by removing one feature at a time from XGBoost. Each experiment used the same five stratified validation folds within the 14,000 training URLs, the same fixed hyperparameters, and the same fold-local imputation and scaling. The 6,000 held-out test URLs were reserved. Macro-F1 is the mean across folds. Error counts are pooled across the validation predictions, with each URL counted once.

## Results

| Feature removed | Mean Macro-F1 | Change (percentage points) | False alerts among 3,500 benign URLs | Misses among 10,500 malicious URLs |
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

A false alert is a benign URL assigned a malicious class. A miss is a malicious URL assigned the benign class. Seventeen removals lowered XGBoost's mean Macro-F1. Removing the IP flag left all 14,000 validation predictions identical. Removing URL length or digit ratio reduced overall malicious misses while increasing false alerts. We retained the current feature set.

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

Removing URL length yielded the fewest homepage misses, with two more false alerts on benign homepages. Removing slash count increased homepage misses and produced the largest overall Macro-F1 decrease. These comparisons measure complete feature removal on the existing folds. They do not isolate the effect of counting the root slash.

## Root slash counting experiment

We compared the current slash count with an alternative that excludes one slash when the parsed path is empty or consists of a single slash. Both variants kept all 18 features and used the same XGBoost parameters and training folds. Only slash count changed, on 1,460 of the 14,000 training URLs. Slashes in non-root paths, queries, and fragments retained their contribution.

| Metric | Current count | Exclude root slash |
| --- | ---: | ---: |
| Mean Macro-F1 | 79.19% | 78.87% |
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

Removing dot count caused the largest Macro-F1 decrease in this group. Removing the IP flag had no effect on any validation prediction. All 1,771 IP URLs had zero hostname labels, and zero hostname labels only occurred on IP URLs in this sample. The flag remains in the saved feature schema. The cross-model verification below tests whether the two features can be reduced to one in the shared schema.

## IP flag verification across all five models

We refit each classifier with its saved tuned settings on the same five training folds, first with all 18 features and then without the IP flag. The five baseline Macro-F1 values matched the saved results.

| Model | Macro-F1 with IP flag | Macro-F1 without IP flag | Changed predictions (of 14,000) | Change in false alerts | Change in malicious misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gaussian Naive Bayes | 51.14% | 52.74% | 498 | +39 | -100 |
| Decision Tree | 73.90% | 73.92% | 563 | +16 | -28 |
| Random Forest | 78.97% | 78.82% | 465 | +7 | +0 |
| XGBoost | 79.19% | 79.19% | 0 | +0 | +0 |
| Support Vector Machine (SVM) | 76.48% | 76.45% | 31 | +3 | +5 |

We retained the IP flag in the common feature schema. XGBoost produced identical predictions. The other four classifiers changed their predictions, and Random Forest and SVM had lower mean Macro-F1 after removal.

## Final five features across all models

Each entry shows the change in mean Macro-F1, in percentage points, after removing the named feature. Each model used its original tuned settings. The detailed error counts appear below.

| Feature removed | Gaussian Naive Bayes | Decision Tree | Random Forest | XGBoost | SVM |
| --- | ---: | ---: | ---: | ---: | ---: |
| query_length | -2.802 | +0.109 | -0.149 | -0.608 | -0.101 |
| digit_count | +2.570 | +0.057 | -0.053 | -0.466 | -0.265 |
| hyphen_count | -1.387 | -0.557 | -0.690 | -1.116 | -1.682 |
| question_mark_count | -2.715 | +0.198 | +0.001 | -0.571 | -0.133 |
| equals_count | -5.297 | +0.253 | -0.027 | -0.595 | -0.373 |

Removing digit count improved Gaussian Naive Bayes by 2.57 percentage points, with 33 fewer false alerts and 42 fewer malicious misses. XGBoost lost 0.47 points and missed 36 additional malicious URLs after the same removal. Removing hyphen count lowered Macro-F1 for all five classifiers. Keeping the shared feature set preserves the current results. Individual feature removals do not establish which features would work best if several were changed together.

### Detailed validation counts for the final five removals

| Model | Feature removed | Macro-F1 | False alerts | Malicious misses | Homepage false alerts | Homepage misses | Changed predictions |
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

| Audit | Model | Training variant | False alerts | Malicious misses | Macro-F1 |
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

| Audit | Variant | False alerts | Malicious misses | Macro-F1 |
| --- | --- | ---: | ---: | ---: |
| Homepage | A: Baseline | 163/200 (81.50%) | 28/400 (7.00%) | 38.36% |
| Homepage | B: Add homepages | 136/200 (68.00%) | 67/400 (16.75%) | 42.53% |
| Homepage | C: Add interior pages | 161/200 (80.50%) | 28/400 (7.00%) | 38.47% |
| Interior | A: Baseline | 76/200 (38.00%) | 64/600 (10.67%) | 74.81% |
| Interior | B: Add homepages | 82/200 (41.00%) | 72/600 (12.00%) | 73.39% |
| Interior | C: Add interior pages | 72/200 (36.00%) | 67/600 (11.17%) | 74.22% |


B reduced homepage false alerts by 27 but added 39 malicious homepage misses, comprising 25 phishing and 14 malware URLs. It also increased both error counts on interior pages. C left homepage misses unchanged and prevented two homepage false alerts; on interior pages it prevented four false alerts and added three misses. We kept the original XGBoost model because B failed the requirement to reduce false alerts without increasing malicious misses, and C showed a small, mixed change.
