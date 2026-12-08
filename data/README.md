# Phish-Net datasets

The source is the [Malicious URLs Dataset on Kaggle](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset). Each CSV has two columns, `url` and `type`. The labels are benign, defacement, malware and phishing.

| Path relative to data/ | Rows | SHA-256 |
| --- | ---: | --- |
| raw/malicious_phish.csv | 651191 | d83ce942075dd63ed4d11560cfdcd9d512caa3d680e292f22cab484e8f074d01 |
| processed/malicious_urls_cleaned_full.csv | 640995 | e2d1115ae4114d24ca17912e55cddc22fb1d387814c227bcd895856d0d4abea6 |
| processed/malicious_urls_balanced_20k.csv | 20000 | 4feb2f138cd1323f497351a886fdfcf0ee5dd6f2f1a3366387d315825ce3190e |
| processed/malicious_urls_40k_difficulty_weighted.csv | 40000 | b499620af76bedadc08a570ddb7c2ba33d20ad87a0148b6be6de6f8aaa5e9155 |

Use the balanced sample for the initial experiments. It contains 5000 URLs per class, sampled with seed 42. The full cleaned file retains the source class imbalance. The preparation audit reports trimming surrounding whitespace, excluding control characters, percent-encoding internal whitespace, excluding conflicting labels and removing duplicate URLs. Labels represent the source annotations.

The 40,000-row working sample can travel with the repository. Keep the original source and full cleaned files locally by default. For full-data work, transfer the full cleaned CSV to the path above and verify its SHA-256. Keep URLs as inert text.

The [fixed XGBoost training CSV](processed/malicious_urls_xgboost_4500_train.csv) contains the adopted 28,000 training rows in fit order. It preserves the original training class counts and includes 3,150 IQR outliers. The training notebook still evaluates XGBoost on the original 12,000 held-out URLs.

## Expanded working sample

The first 20,000 rows preserve the original balanced sample in order. The final 20,000 come from the full cleaned source after excluding URLs already in the original sample. The four additions were sampled without replacement using pandas `sample(random_state=42)` independently per class, then appended in the order shown below. The quotas use the normalized error counts from the previous XGBoost test.

| Class | Added | Total | Training | Test |
| --- | ---: | ---: | ---: | ---: |
| benign | 7,529 | 12,529 | 8,770 | 3,759 |
| phishing | 5,630 | 10,630 | 7,441 | 3,189 |
| defacement | 4,075 | 9,075 | 6,353 | 2,722 |
| malware | 2,766 | 7,766 | 5,436 | 2,330 |
| **Total** | **20,000** | **40,000** | **28,000** | **12,000** |

The training notebook stratifies the expanded sample with the required 70/30 split and seed 42. The new test set shares 2,067 URLs with the previous test set. Report performance on it as results for the expanded sample. The earlier test scores use a different evaluation set.

Generate the expanded feature CSV locally with `uv run --locked python -m src.feature_extractor`. The 20,000-row sample remains available to reproduce the earlier experiments.

## Reproduce the datasets

From the repository root, run `uv run python -m src.data_prep --input data/raw/malicious_phish.csv`. The optional flags `--output`, `--per-class` and `--seed` control the new output directory, draw size and random seed. The default run writes both processed datasets and a row-level exclusion log to `data/processed/reproduced/`. Choose a fresh directory for each run.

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

The 40,000-row input remains intact and no labels were changed. The audited copy has 39,998 rows and its features use the existing 18-column order. The stratified 70/30 split with seed 42 yields 27,998 training and 12,000 test rows. The audited raw CSV, generated feature CSV and line-level review log are local under `data/processed/url_quality_audit/`.

Separately, 6,749 rows shared an identical 18-feature vector with at least one URL of a different class. This identifies ambiguity in the model inputs. The source labels on those rows remain available for training and evaluation.
