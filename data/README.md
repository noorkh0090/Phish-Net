# Phish-Net datasets

The source is the [Malicious URLs Dataset on Kaggle](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset). Each CSV has two columns, `url` and `type`. The labels are benign, defacement, malware and phishing.

| Path relative to data/ | Rows | SHA-256 |
| --- | ---: | --- |
| raw/malicious_phish.csv | 651191 | d83ce942075dd63ed4d11560cfdcd9d512caa3d680e292f22cab484e8f074d01 |
| processed/malicious_urls_cleaned_full.csv | 640995 | e2d1115ae4114d24ca17912e55cddc22fb1d387814c227bcd895856d0d4abea6 |
| processed/malicious_urls_balanced_20k.csv | 20000 | 4feb2f138cd1323f497351a886fdfcf0ee5dd6f2f1a3366387d315825ce3190e |
| processed/malicious_urls_40k_difficulty_weighted.csv | 40000 | 0074f91547fadf2f5bf988e2e183307cfd7ff4c0e63f1fdffc2734bac7dbcde8 |
| processed/malicious_urls_40k_difficulty_weighted_features.csv | 40000 | 0843d73a76a119ef2c76a6e2770dffb40c084c63f42354b579b6d8b851963143 |

Use the balanced sample for the initial experiments. It contains 5000 URLs per class, sampled with seed 42. The full cleaned file retains the source class imbalance. The preparation audit reports trimming surrounding whitespace, excluding control characters, percent-encoding internal whitespace, excluding conflicting labels and removing duplicate URLs. Labels represent the source annotations.

The repository carries the 40,000-row working sample and its feature export. The balanced and full cleaned CSVs are reference files stored outside the repository. Verify their hashes before reusing them. Keep URLs as inert text.

## Expanded working sample

The original expanded sample combined the 20,000-row balanced sample with 20,000 rows from the full cleaned source. The four additions were sampled without replacement using pandas `sample(random_state=42)` independently per class. The quotas used the normalized error counts from the previous XGBoost test. The homepage trial below preserves these class counts.

| Class | Added | Total | Training | Test |
| --- | ---: | ---: | ---: | ---: |
| benign | 7,529 | 12,529 | 8,770 | 3,759 |
| phishing | 5,630 | 10,630 | 7,441 | 3,189 |
| defacement | 4,075 | 9,075 | 6,353 | 2,722 |
| malware | 2,766 | 7,766 | 5,436 | 2,330 |
| **Total** | **20,000** | **40,000** | **28,000** | **12,000** |

The training notebook stratifies the expanded sample with the required 70/30 split and seed 42. Before the homepage trial, the expanded test set shared 2,067 URLs with the 20,000-row experiment's test set. The earlier test scores use a different evaluation set.

Regenerate the expanded feature CSV locally with `uv run --locked python -m src.feature_extractor`.

## Homepage trial

We replaced 107 URL values while keeping 40,000 rows, the class labels at every row position, and the same stratified 28,000/12,000 split with seed 42. We added 80 curated benign homepages to training and 20 to testing. The 20 test homepage hosts are distinct and absent from both the original sample and the revised training split under the hostname comparison below. The other seven replacements came from the full cleaned source and kept their original classes.

The eight excluded test records in the previous CSV were 2201, 5078, 5379, 11370, 22130, 31130, 31689, and 38241, counting the header as record 1. They comprised five phishing, two malware, and one benign record. The benign record was replaced by one of the 20 homepages. The revised train/test split has zero exact URL matches and zero normalized address matches under the audit rule below.

We briefly refit XGBoost twice with the same saved hyperparameters and preprocessing, using the standard training rows before and after the homepage change. Both fits scored the same revised 12,000 test rows.

| Training sample | False alerts on 20 new homepages | All benign false alerts | Phishing predicted benign | F1 |
| --- | ---: | ---: | ---: | ---: |
| Before homepage replacements | 19 | 1,003 | 419 | 81.3424% |
| With 80 new homepages | 18 | 997 | 417 | 81.3350% |

The small homepage sample suggests a limited improvement on that specific group. The five saved deployment models were retuned and refitted on the revised shared split after the [11.25% outlier comparison](../report/feature-ablation.md#shared-data-comparison-at-1125-outliers).

### 450-homepage trial in the Tuning lab

We chose 530 distinct homepage hosts absent from the current CSV. Each homepage had a `benign` or `legitimate` annotation in the local labeled sources. We excluded hosts with a conflicting homepage label and used [Tranco snapshot 8PNVV](https://tranco-list.eu/list/8PNVV) to rank candidates by popularity. The selected hosts fell within the first 2,707 ranks. We reserved 80 sites and replaced 450 benign interior URLs in the training portion with the remaining homepages.

The two temporary lab uploads arranged rows so the lab reserved the same 12,000 URLs as the notebook. We verified zero normalized address overlap with training and checked that all 450 new homepages entered training. Both XGBoost fits used the lab defaults. The other four models used their saved tuned settings for both fits. All fits used the full 28,000-row training partition. F1 averages the four class scores equally.

| Model | False alerts on 80 new homepages, before → after | All benign false alerts on the 12,000 test URLs, before → after | Phishing predicted benign on the 12,000 test URLs, before → after | Test F1, before → after |
| --- | ---: | ---: | ---: | ---: |
| XGBoost | 69 → 21 | 996 → 971 | 427 → 493 | 81.37% → 81.03% |
| Random Forest | 67 → 12 | 950 → 891 | 461 → 536 | 80.94% → 80.82% |
| Decision Tree | 65 → 11 | 1,093 → 1,076 | 551 → 662 | 77.68% → 77.41% |
| Support Vector Machine | 80 → 27 | 1,087 → 1,055 | 433 → 474 | 77.45% → 77.37% |
| Gaussian Naive Bayes | 80 → 22 | 2,228 → 1,968 | 523 → 716 | 49.81% → 49.58% |

Each model reduced false alerts on the 80 new homepages, missed more phishing URLs on the reused 12,000-URL test set, and scored lower in F1. We kept the baseline dataset and saved model files for prediction.

### Phishing label check

We compared the phishing labels in the active 40,000-row sample with `benign` and `legitimate` labels. We processed URLs as text. We normalized the web prefix, case in the authority, and omitted root path while preserving paths, queries, and fragments.

| Comparison source | Exact shared URL texts | Shared normalized addresses |
| --- | ---: | ---: |
| Active sample with a benign label | 0 | 15 |
| `Malicious URL Detection (1).csv` | 2 | 256 |
| `malicious_urls_cleaned_full.csv` | 0 | 469 |

The sources flag 471 distinct normalized addresses across these checks. The counts overlap, and the full cleaned file shares provenance with the active sample. We found no `phishing` labels on the root URLs of the ten well-known sites checked, including GitHub, Facebook, and YouTube. The conflicts identify addresses for review. We kept the phishing URL text and labels intact for the homepage experiment.

We separately tested excluding all 30 rows associated with the 15 internal conflicts. We excluded the four affected test rows from the scoring set for both versions and retrained on the remaining 27,974 training rows for the removal version. The original CSV and deployed models were kept in place. See the [paired results and excluded record numbers](../report/feature-ablation.md#removing-internal-label-conflicts).

### 1,000-homepage trial

We kept the 450 substitutions from the first trial and replaced another 550 benign training URLs with labeled benign homepages from new hosts. The additional candidates were selected from the same sources and Tranco snapshot, up to rank 7,259. All fits kept the same parameters, 28,000 training rows by class, the same 12,000 test URLs, and the same 80 reserved homepage hosts. We checked zero normalized address overlap between training and test.

| Model | Homepage false alerts, 450 → 1,000 | Phishing predicted benign, 450 → 1,000 | Test F1, 450 → 1,000 |
| --- | ---: | ---: | ---: |
| XGBoost | 21 → 5 | 493 → 631 | 81.03% → 80.46% |
| Random Forest | 12 → 8 | 536 → 639 | 80.82% → 80.30% |
| Decision Tree | 11 → 7 | 662 → 693 | 77.41% → 76.67% |
| Support Vector Machine | 27 → 4 | 474 → 658 | 77.37% → 76.99% |
| Gaussian Naive Bayes | 22 → 5 | 716 → 1,021 | 49.58% → 47.61% |

Every model reduced homepage false alerts further, missed more phishing URLs, and had lower F1 on the reused test set. The 1,000-homepage CSV was prepared for a temporary lab run. The active CSV and saved prediction models stay on the baseline.

## Training and test leakage audit

This section records the audit of the sample and saved models before the homepage trial.

The [training notebook](../notebooks/train_and_test.ipynb) gives each model only the 18 numeric features extracted from URL text. It uses `type` as the target for stratification, fitting and scoring. All five validation folds stay within the training partition. Imputation and scaling are inside the fitted pipelines. Refitting the preprocessing alone on the corresponding training rows reproduced the saved imputer medians and scaler statistics for all five models. Their predictions on the recreated 12,000-row test split also reproduced the recorded F1 scores.

The comparison below recreates the notebook split using seed 42 and its numeric class order `benign`, `defacement`, `phishing`, `malware`. For the normalized address check, strip the web prefix, lowercase the authority and fill an omitted root path with `/`, preserving the path, query and fragment. For the hostname check, compare the parsed host after removing a leading `www.` and trailing dot.

| Test rows also represented in training | Standard 28,000-row split | Fixed XGBoost training CSV |
| --- | ---: | ---: |
| Exact URL text | 0 | 0 |
| Normalized address | 8 | 8 |
| Hostname | 6,893 | 6,851 |

The split tests unseen rows and includes previously seen hosts and equivalent URL spellings. The 12,000-row test was also consulted in earlier [outlier-composition experiments](../report/feature-ablation.md#midpoint-run-at-1125), so it is no longer an independent final exam for the adopted XGBoost configuration. A fresh evaluation requires reserving normalized addresses and domains before model and data-composition decisions.

## Historical preparation audit

The reference run excluded 10,082 same-label duplicates, 102 rows with internal control characters and 12 rows with conflicting labels. The two resulting dataset files match the SHA-256 values above. The exclusion counts agree with the historical report. Byte equality of the exclusion logs was not reproduced.

Open [the EDA notebook](../notebooks/eda.ipynb) for the executed sample analysis and [the distribution charts](../notebooks/figures/sample_distributions.png).

## URL and label audit of the expanded sample

Reviewed all 40,000 rows as text with the shared URL extractor and the existing CSV cleaning rules. No URLs were empty, repeated exactly or missing a supported label. The audit used a conservative comparison that preserved the scheme, path, query and fragment, and treated an empty path and a single root slash as equivalent. It found no repeated address with conflicting labels under those rules.

| Check | Rows | Outcome |
| --- | ---: | --- |
| Empty label inside the hostname, caused by consecutive dots | 2 | Excluded from the audited copy |
| Inconsistent labels after ignoring protocol or an omitted protocol | 36 | Flagged for review |
| Percent sign without two hexadecimal digits | 33 | Flagged for review |
| Underscore in the hostname | 11 | Flagged for review |

The historical audited copy had 39,998 rows and used the existing 18-column feature order. No labels were changed. Its stratified 70/30 split with seed 42 yielded 27,998 training and 12,000 test rows. The table records the findings from that separate audit.

Separately, 6,749 rows shared an identical 18-feature vector with at least one URL of a different class. This identifies ambiguity in the model inputs. The source labels on those rows remain available for training and evaluation.

## PhiUSIIL source experiment

The separate [PhiUSIIL notebook](../notebooks/phiusiil_40k.ipynb) starts with the [UCI archive](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset). Its two labels are `1` for benign and `0` for phishing. The notebook saves its sample, feature export, metrics, and fitted binary pipelines locally under `data/processed/phiusiil_trial/`.

The raw file contained 235,795 rows and no missing values. It contained 425 repeated URL strings. After URL normalization, we excluded 86 rows from 43 conflicting addresses, then removed 2,627 same-address repeats among the rest. Those counts represent different checks. We excluded another 2,372 rows on hosts from the working Phish-Net sample and removed 12,611 extra rows on repeated hosts. This left 218,099 eligible rows. The balanced sample contains 20,000 benign and 20,000 phishing URLs on distinct normalized hostnames. Neither a normalized address nor a hostname crosses the 28,000/12,000 split.

All 134,850 benign URLs in the original archive are root-only. On the PhiUSIIL test, XGBoost led by validation F1 (77.43%) and Random Forest led by test F1 (76.52%). The saved Phish-Net pair gave 4,880 false alerts on the 6,000 benign PhiUSIIL test URLs. In the reverse check, the PhiUSIIL XGBoost gave false alerts on all 3,312 benign interior URLs in the old project test split. The notebook records the tuned settings, metrics, and charts. We kept the experiment separate from the four-class prediction dataset and models.
