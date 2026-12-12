# Phish-Net project plan

Given a URL, predict one of four dataset labels: `benign`, `phishing`, `malware` or `defacement`. Use the same classifier for a typed URL and each URL extracted from a file. Treat URLs as text throughout.

## Ready to reuse

- [x] **DONE** Phase 11 [Standard external challenge, section 14](notebooks/train_and_test.ipynb) and [frozen panel](data/external/phase11.csv). 1,000 distinct domain groups, 250 per class. All 5,000 predictions match Standard. 62 tests passed. Published benign proxies and incomplete incident provenance limit final claims. Independent verification of legitimate downloads remains open.
- [x] **DONE** Phase 10 [Standard audit, importance, pruning, replacements and tuning](notebooks/train_and_test.ipynb) section 13. Verified stored metrics and [regression checks](tests/test_model_runtime.py). Completed 800 paired fold fits on 27,889 eligible rows, including the full 934 group. No alternative met all predeclared criteria. Keep the five Phase 9 models and 18 inputs. Plus and ensemble frozen.
- Verified Standard URL, CSV column selection, PDF, TXT, exported predictions, displayed scores and temporary default training with AppTest. Verified phish locally and ran phishtest (62 passed). Two malformed records remain preserved. No independent external evaluation.

- [x] **DONE** Phase 9 [optimization and refit, section 12](notebooks/train_and_test.ipynb), [five models](artifacts/models/), [results](artifacts/results.json), [importance](report/feature-importance.png) and [optional pair](notebooks/xgboost_random_forest.ipynb). Frozen 40,000 rows and 18 features. Seed 42 with the same 28,000 training rows, median imputation and scaling inside each fold. Evaluated 11 configurations including the five prior grid winners. No feature, weighting, dataset or interface changes.
- XGBoost won mean course CV macro-F1 with 0.809599 versus 0.809545 before. Depth 6, 300 trees, learning rate 0.15. Four other models retained their settings. Historical test F1 fell to 0.81063. Grouped F1 was 0.70459 with 3,004 malicious passes. All 934 target rows remained in Fold 3. No independent external claim.
- Executed in fresh kernels via jupyter_client, checked the five staged pipelines, compared the saved results table in both modes with AppTest, then verified local phish and phishplus scans, results and the Plus pair using the Streamlit agent API. Fixed float rounding in returned probabilities and Windows export permissions. phishtest passed all 61 tests. git diff --check passed. Live deployment remains unverified.

- [x] **DONE** Phase 8 [shared scans, exports and session training](README.md#local-setup) and [section 11 comparison](notebooks/train_and_test.ipynb). Verified both modes, all four input paths, CSV exports, Standard session training, Plus controls and 61 tests. Exactly 30 development fits. Phase 9 retains the 18 inputs and updates the fitted pipelines.

- [x] **DONE** Phase 7 [model and feature review](docs/FEATURE_VALIDATION.md#phase-7-review) and [URL-only feature extraction](streamlit_app.py). Verified both local modes and 61 tests. Phase 8 supersedes the earlier training layout. See Phase 8 for the executed comparison.

- [x] **DONE** Phase 6 [Standard and Plus modes](README.md#local-setup). Direct deployment defaults to Standard with URL prediction and saved results. Both modes verified locally with all 61 suite tests passing.
- [x] **DONE** Phase 6 [paired grouped validation](notebooks/train_and_test.ipynb) section 10. Retain unweighted 18 inputs. B improved every fold but lacks benign executable coverage. C increased false alerts and malicious passes.

- [x] **DONE** [Core, extended and test commands](README.md#local-setup) and [EDA sections 6 and 7](notebooks/eda.ipynb). Verified both app modes, saved pipelines and 61 tests. All 934 Fold 3 addresses retained. No retraining.

- [x] **DONE** Phase 4 [EDA section 5](notebooks/eda.ipynb) and [training section 9](notebooks/train_and_test.ipynb). Compared the same five grouped folds with 18, 19 and 23 inputs. Fold 3 retained its 934-row group. Keep 18 deployed. Suffix length improved every fold's F1 but added 245 malicious passes.
- Verification used the project Python with `-B -m unittest discover -s tests` (61 passed), Python stdin with jupyter_client for the two fresh-kernel sections and Streamlit AppTest for local sign-in, scan, results and lab views. Loaded five saved models and the optional pair. Checked notebook syntax and links and ran `git diff --check`. Skipped the full historical grid, artifact export and live deployment check. Historical scores remain separate from independent evaluation.

- [x] **DONE** Phase 3 [input fixes and grouped XGBoost validation](docs/FEATURE_VALIDATION.md). The suffix-only addition improved F1 across all five folds but increased phishing passes. Kept the deployed schema unchanged.

- [x] **DONE** Phase 2 [data quality and collision analysis](docs/DATA_QUALITY_AND_COLLISIONS.md). Compared URL-only candidates on grouped training rows and simulated exclusions in memory. No deployment changes.

- [x] **DONE** Repository cleanup and path checks. Verified the [feature export](src/feature_extractor.py) against all 40,000 rows, checked the [compressed forest](artifacts/models/random_forest.joblib) for prediction parity and ran the [39 tests](tests/) and local Streamlit smoke checks.

- [x] **DONE** Project setup and Streamlit entrypoint. [Setup](README.md) Dependency synchronization is recorded below.
- [x] **DONE** Cleaned data and balanced working sample of 20,000 URLs (5,000 per class). [Data and preparation audit](data/README.md#historical-preparation-audit)
- [x] **DONE** Step-by-step data exploration. The [EDA notebook](notebooks/eda.ipynb) inspects column types and summaries, checks missing values and duplicates, and explains class balance, URL lengths, and prefix handling. See the [distribution charts](notebooks/figures/sample_distributions.png) and [IQR and P99 boxplots](notebooks/figures/url_length_outliers.png).
- [x] **DONE** One shared extractor returns 18 numeric features in `FEATURE_COLUMNS` order. [Code](src/feature_extractor.py) and [tests](tests/test_feature_extractor.py)

## Project structure

```text
Phish-Net/
├── streamlit_app.py              # B: demo sign-in, Predict, Data and results, Train model
├── src/
│   ├── feature_extractor.py      # A: one URL → 18 features; batch CSV export
│   ├── file_extractor.py         # B: uploaded CSV/PDF/TXT → URLs with source locations
│   ├── feature_importance.py     # Feature-importance plots
│   ├── model_runtime.py          # Load saved pipelines and predict on ordered features
│   ├── cli.py                    # phish, phishplus and phishtest
│   ├── evaluation.py             # Offline grouping, quality, collisions and historical candidates
│   └── tuning.py                 # Train experimental models from a labeled upload
├── data/
│   ├── README.md                 # Provenance, file paths and reproduction
│   └── processed/
│       ├── malicious_urls_40k_difficulty_weighted.csv     # Current sample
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
| 3. Data and results | Preview the approved dataset and class balance. Show saved CV and test results side by side, the selected model's confusion matrix and ROC curves, and feature-importance charts. |
| 4. Train model | Upload a labeled CSV, select one of five classifiers, train with defaults and scan URLs. Plus adds advanced controls. |

## Team progress

| Done | Owner | Task | Deliverable |
| --- | --- | --- | --- |
| [x] **DONE** | A | Export all unscaled features with `python -m src.feature_extractor`. Regenerate after changing feature definitions. | [Feature export instructions](data/README.md). Verified source rows, labels, column order and feature values. The expanded feature export is the current training input. |
| [x] **DONE** | A | In `notebooks/train_and_test.ipynb`, load the exported CSV. Use `FEATURE_COLUMNS` as X and `type` as y. Keep `url` for traceability. Use a fixed stratified 70/30 split (seed 42) and the same five stratified training folds for all models. Fit imputation and scaling inside each fold. Encode categorical inputs if introduced. | [Executed baseline notebook](notebooks/train_and_test.ipynb) with a table for Naive Bayes, Decision Tree, Random Forest, XGBoost and SVM, with mean and standard deviation of accuracy and F1. |
| [x] **DONE** | B | In parallel, build sign-in and the two app views. Use the existing EDA and extractor. Support CSV column selection, PDF text and link annotations, and clear feedback for unreadable files or empty results. | [App](streamlit_app.py), [file extraction](src/file_extractor.py), and [tests](tests/test_file_extractor.py). |
| [x] **DONE** | A | Tune all five models with GridSearchCV on the same training folds. Select by mean CV F1. | [Executed tuning and comparison](notebooks/train_and_test.ipynb) with 31 configurations, best parameters, and tuned CV scores. XGBoost ranked first. |
| [x] **DONE** | A | Run training, tuning, final evaluation and export from one notebook. | [Executed notebook](notebooks/train_and_test.ipynb), [saved pipelines](artifacts/models/) and [results](artifacts/results.json). On the same 6,000 held-out rows, root-normalized XGBoost achieved 79.63% accuracy and 79.77% F1. |
| [x] **DONE** | A | Add one-vs-rest ROC curves and macro ROC-AUC for all five models on the held-out set. | [Notebook evaluation](notebooks/train_and_test.ipynb). Verified four class curves per model against the 6,000 held-out rows using the saved pipelines. |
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
| [x] **DONE** | A | Prepare the expanded 40,000-URL sample and connect the new dataset paths. | [Raw working sample](data/processed/malicious_urls_40k_difficulty_weighted.csv), [class counts](data/README.md#expanded-working-sample), and [training notebook](notebooks/train_and_test.ipynb). Verified 40,000 unique URLs, feature export, and a stratified 28,000/12,000 split. |
| [x] **DONE** | A | Train and evaluate the five models on the expanded sample. | [Training notebook](notebooks/train_and_test.ipynb), [saved pipelines](artifacts/models/) and [results](artifacts/results.json). Verified the 28,000/12,000 split, model settings and feature schema. XGBoost reached 81.45% Test F1 on the expanded sample. |
| [x] **DONE** | A | Audit all expanded-sample URLs for malformed hosts, duplicates and label conflicts. | [Audit results](data/README.md#url-and-label-audit-of-the-expanded-sample). Prepared a local 39,998-row copy and matching feature CSV. Logged 2 exclusions and 80 rows for review. |
| [x] **DONE** | B | Replace the app password check with demo sign-in. | [App](streamlit_app.py). Verified locally that two different name and demo-password pairs open both app tabs and that empty entries show feedback. |
| [x] **DONE** | A + B | Show two horizontal feature importance charts per model with an explanation underneath. | [Notebook](notebooks/train_and_test.ipynb), [comparison figure](report/feature-importance.png), and [app](streamlit_app.py). Show built-in importance for the tree models and training permutation importance for Gaussian Naive Bayes and RBF SVM on the left. Show held-out test permutation importance on the right for all five models. |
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
| [x] **DONE** | A | Audit the training and test split for leakage. | [Audit results](data/README.md#training-and-test-leakage-audit). Verified the model inputs, fitted preprocessing, and validation folds. Recorded equivalent URL and hostname overlap and prior use of the test split. |
| [x] **DONE** | A | Remove cross-split equivalent addresses and test a small curated homepage sample. | [Updated data and XGBoost comparison](data/README.md#homepage-trial). Retained just the raw 40,000-row sample and its matching features. |
| [x] **DONE** | A | Compare shared training data with and without 11.25% URL-length outliers. | [Five-model comparison](report/feature-ablation.md#shared-data-comparison-at-1125-outliers). Random Forest improved slightly and four models scored lower in CV, so the current data were retained. |
| [x] **DONE** | A | Retune and export all five models using the same current training rows. | [Executed notebook](notebooks/train_and_test.ipynb), [saved pipelines](artifacts/models/), and [results](artifacts/results.json). Verified preprocessing statistics against the same 28,000 training rows in all five pipelines and reproduced the test scores. XGBoost won by CV F1 and scored 81.34% test F1. |
| [x] **DONE** | A | Evaluate 450 additional benign homepages across all five models. | [Trial results](data/README.md#450-homepage-trial-in-the-tuning-lab). All five produced fewer homepage false alerts and more phishing misses. Kept the saved models on the current baseline. |
| [x] **DONE** | A | Label the equal-weight F1 score as F1 in the app, notebook, and report. | [Results view](streamlit_app.py), [notebook](notebooks/train_and_test.ipynb), and [feature importance figure](report/feature-importance.png). Verified that the displayed scores match the saved values. |
| [x] **DONE** | A | Check phishing labels against benign labels in the working sample and reference sources. | [Label check](data/README.md#phishing-label-check). Found 15 internal conflicts after address normalization and 471 distinct disputed addresses across the checks. |
| [x] **DONE** | A | Test removal of the 15 internal benign/phishing conflicts across all five models. | [Paired results and exclusions](report/feature-ablation.md#removing-internal-label-conflicts). Three models gained slightly in F1. XGBoost missed ten additional phishing URLs, so the primary model and active CSV were kept. |
| [x] **DONE** | A | Test phishing decision rules with a cap on benign false alerts. | [Validation and additional-host results](report/feature-ablation.md#improving-phishing-detection-with-a-false-alert-cap). Combining XGBoost and Random Forest scores improved phishing detection on both trial sets while reducing benign false alerts. |
| [x] **DONE** | A | Compare a three-model combination with the two-model candidate. | [Decision Tree comparison](report/feature-ablation.md#adding-decision-tree-to-the-two-model-combination). F1 increased slightly on the reused test set, and phishing detection declined on validation and the 400 additional hosts. Kept the two-model candidate. |
| [x] **DONE** | A | Compare XGBoost and Random Forest with and without calibrated SVM scores. | [SVM comparison](report/feature-ablation.md#adding-svm-to-the-two-model-combination). F1 increased slightly on the reused test rows, and correct phishing predictions fell from 88 to 81 on additional hosts. Kept the two-model candidate. |
| [x] **DONE** | A | Compare XGBoost plus calibrated SVM with XGBoost plus Random Forest. | [Two-model comparison](report/feature-ablation.md#comparing-xgboost-plus-svm-with-xgboost-plus-random-forest). The Random Forest pair caught more phishing in both evaluation sets and produced fewer false alerts on additional hosts. |
| [x] **DONE** | A | Add the tested XGBoost and Random Forest combination to Predict. | [Executed notebook](notebooks/xgboost_random_forest.ipynb), [saved pair](artifacts/models/xgboost_random_forest.joblib), and [Predict view](streamlit_app.py). Verified direct URL, CSV, TXT, and PDF predictions in Streamlit. |
| [x] **DONE** | A | Compare 18 features with five PhiUSIIL-inspired URL features added to the original sample. | [Paired results](report/feature-ablation.md#five-url-features-adapted-from-phiusiil). All five models gained test F1. The ensemble raised fewer benign false alerts and passed more phishing URLs as benign on the project test set. |
| [x] **DONE** | A | Compare 1,000 benign homepage replacements across all five models. | [Trial results](data/README.md#1000-homepage-trial). All five missed more phishing URLs than with 450 replacements. Kept the baseline models and data. |
| [x] **DONE** | A + B | Verify local app predictions against the saved pipelines. | Streamlit app test verified sign-in and matching predictions for all five models through direct URL, CSV, TXT and PDF. The results tab loaded the adopted XGBoost score. The unit suite passed all 40 tests at that revision. |

## Phase 4 course compliance

- **DONE** [EDA](notebooks/eda.ipynb) covers sample provenance and balance, missingness, duplicate and label checks, structural distributions, collisions and charts. [Data notes](data/README.md) record sampling history.
- **DONE** [Course workflow](notebooks/train_and_test.ipynb), sections 1-8. Ordered numeric inputs, encoded target, fold-local median imputation and standard scaling, seed 42 stratified 70/30, five shared stratified folds, accuracy and F1 means and population SD, five algorithms and GridSearchCV. Mean validation macro-F1 selects the winner. Historical CV versus test tables, precision, recall, confusion matrices, ROC/AUC and importance plots are available. The reused test results are exploratory.
- **DONE** [Grouped comparison](notebooks/train_and_test.ipynb), section 9. Supplemental development evaluation only. Optional [ensemble](notebooks/xgboost_random_forest.ipynb) remains separate. [Saved models](artifacts/models/) load without fitting.
- **Partial** [Streamlit](streamlit_app.py) supports the approved dataset preview, saved predictions, model selection for results and session training, confusion matrices, ROC and importance. The default scan uses all five models. The optional pair is separate.
- **Partial** Source, [README](README.md), [requirements](requirements.txt) and initial deployment link exist. Current online release, instructor access and publication of local changes remain unverified. Missing final media and documents are tracked below.

## Course submission checklist

The technical submission uses the five saved pipelines, the 70/30 split with seed 42, fold-local preprocessing, five-fold stratified validation, and the best settings from tuning. The [training notebook](notebooks/train_and_test.ipynb) contains the validation summary, test accuracy, precision, recall, F1, confusion matrices, and ROC/AUC. The [EDA notebook](notebooks/eda.ipynb) describes the data and class balance. The 18 model inputs are numeric; the notebook also encodes the four target labels.

| Done | Owner | Requirement | Evidence or remaining work |
| --- | --- | --- | --- |
| [x] **DONE** | A + B | GitHub repository and local run instructions | Repository and [README](README.md). Publishing the current revision is tracked above. |
| [x] **DONE** | B | Synchronize dependency pins before submission | Exported [requirements.txt](requirements.txt) from the verified [uv.lock](uv.lock). A clean Python 3.14 install passed all 40 tests and a Streamlit smoke test covering sign-in, URL prediction, and ROC display. |
| [x] **DONE** | B | Show the ROC curve in the web app | [Data and results](streamlit_app.py) displays four held-out ROC curves and Macro-AUC below the selected confusion matrix. Verified the plots for all five saved models locally. |
| [ ] | A | Submit the PDF report | Assemble the dataset, preprocessing, split, CV, best parameters, final scores, model choice and feature explanation from the notebooks and [experiment report](report/feature-ablation.md). |
| [ ] | A + B | Submit the PowerPoint and short demo | Cover the problem, objective, solution, results and a demonstration of the final app. |
| [ ] | B | Capture application screenshots and record a short video | Use the final build and include the shared deployment link in the submission. |
| [ ] | A + B | Prepare for the online presentation | Rehearse and present together using the PowerPoint. |

Mark a row **DONE** and link its output once verified. The local scan parity check and final deployment are separate checkpoints.
