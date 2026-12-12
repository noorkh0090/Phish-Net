# Phase 0 | Phish-Net code and data audit

Baseline `8ec38ab`. Read-only diagnostics on the active 40,000 URLs and trusted saved models. No fitting, web requests to dataset URLs or data edits. F1 weights the four classes equally. A false alert is any non-benign prediction on benign input. A phishing pass is phishing predicted benign, a subset of phishing classification errors.

## Verified controls

- Both active CSV hashes match [data/README.md](../data/README.md). URL and label order agree. Recomputing all 18 features with [the runtime](../src/model_runtime.py) matched the export numerically. No missing, infinite or negative features, nonbinary flags, ratios above one, digit counts above length, component lengths exceeding total length or depth exceeding slash count.
- [Training](../notebooks/train_and_test.ipynb) passes only FEATURE_COLUMNS to X and encodes type separately. GridSearchCV fits median imputation and scaling inside the pipeline. All five saved imputers matched training medians and scalers recorded 28,000 observations. [Metadata](../artifacts/results.json) selects XGBoost. Its saved confusion matrix reproduced exactly. No evidence of direct target inclusion.
- Reconstructed the notebook split in CSV order with encoded labels, stratification, seed 42 and 30% test. Recreated five shuffled stratified folds on training indices with seed 42. Address keys follow [the pair notebook](../notebooks/xgboost_random_forest.ipynb), stripping web prefixes, lowercasing authority and inserting omitted root slashes. These are comparison keys, not proof of resource identity.

## Findings

### 1. Reused evaluation data — High · Confirmed

**Problem and evidence.** [Preparation history](../data/README.md) uses prior XGBoost test errors for expansion quotas and describes replacing 107 URLs, including curated test homepages. [Experiments](../report/feature-ablation.md) repeatedly compare variants on the 12,000 rows and 400 additional hosts.

**Impact.** The current 81.34% XGBoost F1 is exploratory. Decisions informed by these scores compromise independent evaluation even with correct pipeline fitting.

**Minimal solution.** Freeze a fresh, independently sourced holdout with an access and exclusion log. Keep existing benchmarks for development and course comparisons.

### 2. Site and fold overlap — High · Confirmed

**Problem and evidence.** Zero exact or keyed train/test URL matches. Using extract_hostname, 2,654 shared hostnames cover 6,840 test rows. Removing leading www and trailing dots gives 2,664 shared hosts. Validation folds share 7, 9, 6, 2 and 4 address keys respectively with their fitting rows. The [training notebook](../notebooks/train_and_test.ipynb) checks row separation.

| Saved XGBoost test slice | Rows | F1 | False alerts | Phishing passes |
|---|---:|---:|---:|---:|
| Host seen in training | 6,840 | 86.81% | 191/1,814 | 101/908 |
| Host unseen | 5,160 | 64.67% | 806/1,945 | 316/2,281 |

**Impact.** Random scores mix familiar and novel sites. Different class and URL mixes prevent attributing the gap solely to overlap. Registrable-domain overlap remains unmeasured.

**Minimal solution.** Specify grouping for equivalent URLs, subdomains and shared hosting. Add group-disjoint development folds and evaluation alongside the course split. Assert separation and report class support.

### 3. Label conflicts and split-dependent filtering — High · Confirmed

**Problem and evidence.** [EDA](../notebooks/eda.ipynb) checks literal duplicates. Across all four classes there are zero repeated trimmed strings, 39,979 keys, 21 repeated keys and 15 mixed keys (30 rows, all benign/phishing). The [pair notebook](../notebooks/xgboost_random_forest.ipynb) consults both partitions' labels for this pair only, excluding 26 training and four test rows. The five primary models retain them.

**Impact.** Conflicting supervision and different evaluation populations complicate comparisons. No keys cross this particular holdout, so direct cross-split label influence on training exclusions was not demonstrated.

**Minimal solution.** Establish an all-class conflict policy before partitioning a new cohort. Preserve disputed rows and provenance for review. Compare candidates on identical eligible rows.

### 4. Sampling and reconstruction — Medium · Limitation

**Problem and evidence.** [Data history](../data/README.md) gives hashes, seeds and quotas, but the repository lacks the complete source-to-sample reconstruction and row-level replacement manifest. The active counts are 12,529 benign, 9,075 defacement, 10,630 phishing and 7,766 malware. [Saved metadata](../artifacts/results.json) gives split sizes without input hashes or row IDs.

**Impact.** The current export is reproducible from the snapshot. Independent reconstruction of selection and attribution of label changes remain uncertain.

**Minimal solution.** Version the selection recipe, input hashes, stable row IDs, source and exclusion reasons with each run.

### 5. Source shift — High · Confirmed

**Problem and evidence.** Explicit HTTP(S) occurs on 1,109/12,529 benign and 9,075/9,075 defacement URLs. [Extraction](../src/feature_extractor.py) strips this prefix. Other source cues may persist. The [PhiUSIIL experiment](../notebooks/phiusiil_40k.ipynb) has root-only benign examples. Replaying its local 12,000-row binary split with the current saved models gave:

| Model | False alerts / 6,000 | Phishing passes / 6,000 | Exact phishing / 6,000 |
|---|---:|---:|---:|
| XGBoost | 5,001 | 846 | 4,983 |
| Weighted pair | 4,880 | 813 | 5,060 |

**Impact.** Severe homepage false alarms on this source. The sample cannot measure benign interior pages or four-class deployment performance. Prefix prevalence alone does not establish feature leakage.

**Minimal solution.** Evaluate independent sources by class, homepage versus interior, URL form and host novelty. Keep this binary panel diagnostic.

### 6. Invalid hosts and file parsing — Medium · Confirmed

**Problem and evidence.** [Host parsing](../src/feature_extractor.py) accepted all rows, including consecutive dots inside hosts at zero-based indices 4801 and 9041. [File extraction](../src/file_extractor.py) returned `example.org/a(b` for inert text `https://user@example.org/a(b)`, removing user information and a balanced parenthesis.

**Impact.** Structural invalidity can pass validation. Typed and extracted versions can yield different features before the shared predictor runs.

**Minimal solution.** Define supported structures, record invalid cases and test direct/file parity for credentials, balanced punctuation and malformed labels before changing parsing.

### 7. Indistinguishable inputs — High · Limitation

**Problem and evidence.** Grouping [the feature export](../data/processed/malicious_urls_40k_difficulty_weighted_features.csv) by all 18 numeric columns yields 23,894 vectors. 952 vectors span multiple classes and cover 6,827 rows. 5,597 test rows share a vector with training.

**Impact.** Any deterministic classifier of these vectors must misclassify at least 2,567 current rows even with a per-vector majority oracle. This is an in-sample bound. Shared vectors alone do not establish leakage or incorrect labels.

**Minimal solution.** Profile collisions by class and URL shape on development data before proposing representation changes.

### 8. Importance and ablation — Medium · Limitation

**Problem and evidence.** [Plots](../src/feature_importance.py) mix gain, impurity and training permutation with test permutation (1,200 rows, five repeats). [Earlier removals](../report/feature-ablation.md) used fixed settings on 14,000 training rows. Later additions used a different cohort and reused tests.

**Impact.** Rankings answer different questions. Correlated counts and lengths can substitute for each other. Repeated use of test rankings for selection would bias evaluation.

**Minimal solution.** Compare paired validation-fold changes on the same cohort, include uncertainty and class errors, and reserve final test interpretation for frozen models.

### 9. Ensemble score contract — Medium · Confirmed

**Problem and evidence.** [Runtime](../src/model_runtime.py) combines 0.20 XGBoost and 0.80 forest probabilities then adds 0.05 to phishing before argmax. Both saved estimators have IDs 0–3 in order and 27,974 training observations. The bundle stores models, schema and class order but omits weights and offset. Runtime assumes estimator columns align. SVM uses decision scores for ROC and is outside this pair.

**Impact.** Scores sum to approximately 1.05 and cannot be read as calibrated probabilities. Current prediction uses only argmax. Configuration drift could change decisions without changing the bundle.

**Minimal solution.** Persist and verify the rule and class mapping. Require independent calibration evidence before displaying probabilities.

### 10. Regression coverage — Medium · Confirmed

**Problem and evidence.** `.venv\Scripts\python.exe -B -m unittest discover -s tests` passed 39 tests. [Tests](../tests/) cover extraction, export, model loading, invalid-row alignment and score combination. They lack automated cohort and fold checks, full-data parity, calibration/column-order failures and [upload training](../src/tuning.py) split checks.

**Impact.** Green tests cannot guarantee evaluation independence or detect a changed cohort.

**Minimal solution.** Add small deterministic split, parser, schema, preprocessing isolation and score-order fixtures, plus a separate read-only artifact audit.

## Priorities for subsequent phases

1. Define evaluation populations, grouping, leakage checks and independent holdout governance before changing data or models.
2. Establish provenance and all-class conflict review, then test URL validity and extraction parity.
3. Measure source shift and collisions on grouped development folds. Evaluate representation changes against both false alerts and phishing passes.
4. Version ensemble decisions and verify calibration if needed. Run the independent evaluation only after choices are frozen.
