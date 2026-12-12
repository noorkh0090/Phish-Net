# Phase 3 | URL processing and grouped validation

**Keep the deployed representation unchanged.** The smallest consistent improvement in mean class-balanced F1 came from adding only public suffix length. It improved all five folds, but passed more phishing and malware as benign. Retain this 19-column candidate for further development only. No candidate improved the benign false-positive rate without increasing phishing passes.

## Input audit and fixes

Rechecked the [Phase 2 ledger](DATA_QUALITY_AND_COLLISIONS.md#snapshot-issue-ledger) against the original snapshot. Each listed reason, label and count matched. Its union equals all 270 flagged IDs. Reasons overlap.

- The [incoming URL check](../src/feature_extractor.py) rejects empty DNS labels, boundary hyphens and overlong names or labels after decoding the host for validation. A single trailing DNS dot is allowed. Only IDs 4801 and 9041 failed on this snapshot. They remain in the data. The historical extractor still describes raw inputs for reproducibility. [Runtime](../src/model_runtime.py) and [lab uploads](../src/tuning.py) now enforce the check before prediction or fitting. Invalid scan rows retain their positions.
- Other ambiguous hosts include 144 leading apostrophes and 11 underscores. Of 164 backslash rows, 123 also have a leading hostname apostrophe. Among 33 malformed escape rows, 32 involve the query and two the fragment, with overlap. Three also contain backslashes. Preserve for source review. No evidence establishes intent or a correct rewrite.
- 42 rows share scheme-free addresses. Six pairs agree on class. Fifteen benign/phishing pairs disagree. These are unresolved comparisons, not verified annotation errors.
- [File extraction](../src/file_extractor.py) now retains explicit authorities including credentials, escapes, ports, bracketed IPv6, paths, queries and balanced punctuation. The audit case `https://user@example.org/a(b)` survives intact. PDF URI annotations stay whole. CSV values use the selected cell. In prose an ending period and unmatched closing wrappers are treated as delimiters. Standalone tokens retain punctuation. Plain text still has ambiguous boundaries, particularly email-like userinfo, wrapped lines and sentence-final dots. No network or content checks.

## Protocol and exclusions

The [development loader](../src/collision_analysis.py) reconstructs the [Phase 1](EVALUATION_PROTOCOL.md) assignment before filtering. Full-snapshot checks are limited to data integrity, grouping and ledger verification. Only grouped training rows enter candidate extraction, collision analysis and validation. No grouped outer predictions or comparisons. No independent four-class panel exists.

The 27,913 development rows contain no confirmed invalid hosts. Quarantine all members of scheme-free groups carrying multiple labels within development. Each address stays in one fold, so validation labels never decide which training members of that address to keep. Eligibility is a retrospective labeled-data policy, unavailable for live inference. No removals for unusual syntax, outliers or collisions.

Quarantined zero-based IDs (same snapshot hash and original labels as the ledger), 12 benign and 12 phishing:

```text
1196 2360 2989 6151 10588 10928 12574 13984 14657 18982 21378 22864
23565 24058 25075 25489 26158 28534 28797 29671 29972 30344 31066 32116
```

All pooled comparisons use **27,889 identical eligible validation rows** in the original five folds (5,581 / 5,581 / 5,570 / 5,577 / 5,580). B/D/P/M means benign, defacement, phishing, malware with supports 8,764 / 6,387 / 7,270 / 5,468. The retain control includes disputed records on the fitting side only. Compared with retain, quarantine prevents 17 benign false alerts and 16 phishing passes but loses 62 exact malware detections and 0.05 F1 percentage points. This is not a basis for permanent deletion. The structural rule has no development rows on which to estimate a separate effect.

## Candidates and portability

The same feature_frame function accepts one URL or a batch. The deployed 18 columns remain untouched. Domain candidates use the [offline resolver](../src/evaluation.py), including private suffixes. Set PHISHNET_PSL to a trusted CLI path or use psl on PATH. Git for Windows discovery is relative to Git. A missing executable or different built-in list stops DNS resolution. Reference libpsl 0.21.5, built-in list SHA-1 `d60ac92ab2057010278034ae502fe2b3d50f8068` (January 2024). The snapshot may miss newer hosting rules. A host without this compatible CLI needs an approved portable PSL implementation and a matching pinned snapshot before deployment. No dependency was installed. Production prediction does not require PSL.

- **retain / base (18)** use the original columns. All other configurations apply base eligibility.
- **compact (23)** adds host and path entropy, suffix and registrable-domain length, and letter ratio. **AB (28)** adds all [Phase 2 A and B features](DATA_QUALITY_AND_COLLISIONS.md#cumulative-experiment) to base.
- **extended (28)** adds five composition values to compact. Use only the lowercase registrant label before the public suffix, excluding subdomains. Count ASCII vowels a/e/i/o/u divided by ASCII letters, longest consecutive non-vowel ASCII letter run, number of maximal letter or digit runs, distinct characters divided by label length, and adjacent equal character pairs (aaa counts twice). Empty denominators and missing domains yield zero. 2,815 eligible rows have no registrable domain. These values describe shape without encoding identity.
- **entropy (20)** adds only host and path entropy. **domain (20)** adds both DNS lengths. **core (21)** adds path entropy to domain. **suffix (19)** adds only suffix length. These secondary ablations are exploratory, chosen after inspecting earlier grouped validation results.

## Collision analysis

Exact numeric equality on eligible rows. Errors sum each vector's size minus its largest class count. Rows and root rows count members of mixed vectors. Six-decimal rounding and float32 independently produced the same sensitivity totals.

| Run | Unique | Mixed | Rows | Errors | Root rows | Rounded unique / mixed / rows / errors |
| --- | --- | --- | --- | --- | --- | --- |
| base | 17133 | 620 | 4530 | 1722 | 2520 | 17133 / 620 / 4530 / 1722 |
| compact | 22658 | 240 | 1242 | 482 | 1078 | 22648 / 243 / 1250 / 486 |
| AB | 23154 | 238 | 1225 | 478 | 1078 | 23144 / 241 / 1233 / 482 |
| extended | 23665 | 99 | 293 | 109 | 163 | 23662 / 100 / 295 / 110 |
| entropy | 22195 | 345 | 1777 | 693 | 1544 | 22180 / 351 / 1793 / 700 |
| domain | 18293 | 435 | 3158 | 1144 | 1921 | 18293 / 435 / 3158 / 1144 |
| core | 20482 | 287 | 2312 | 930 | 1921 | 20479 / 288 / 2314 / 931 |
| suffix | 17852 | 514 | 3634 | 1303 | 2148 | 17852 / 514 / 3634 / 1303 |

The two largest compact mixed groups contained 23 and 21 root URLs (examples 677/7470 and 2365/7766/9997). After adding composition, mixed root rows fell from 1,078 to 163. The largest remaining groups contained 13 and 12 non-root rows (911/21885 and 545/6830). Removing vowel ratio, consonant run, token count, unique ratio or adjacent repeats individually from extended increased the oracle error floor by 52, 54, 0, 59 and 27 respectively. Overlap between signals prevents adding these effects. Token count was not used to justify further expansion. Stop here. Character n-grams would require a separate fold-local vocabulary experiment and previously showed an unfavorable phishing trade-off in the [historical report](../report/feature-ablation.md#external-exam-with-url-character-n-grams).

## Paired XGBoost validation

Seed 42, five fixed StratifiedGroupKFold partitions, median imputation and standard scaling fitted separately inside each fold. Fixed historical XGBoost settings of 200 estimators, depth 6, learning rate 0.3, multi:softprob, mlogloss and two workers. No tuning. Historical settings were developed using the recycled sample, so these are development estimates. Mean and population SD over five equal-weight fold macro-F1 scores. Accuracy and class rates pool out-of-fold predictions. Extraction seconds cover all development rows including the control, fitting seconds sum five fits and exclude permutation time. Local timings vary. Subset runners compute their parent candidate blocks before column selection.

| Run | Fold F1 (%) | Mean ± SD | Accuracy | Extract s | Fit s |
| --- | --- | --- | --- | --- | --- |
| retain | 73.26 / 70.37 / 60.09 / 75.23 / 72.82 | 70.35 ± 5.36 | 69.97 | 1.08 | 7.74 |
| base | 72.28 / 70.53 / 60.25 / 75.45 / 73.00 | 70.30 ± 5.27 | 69.96 | 1.08 | 8.20 |
| compact | 74.95 / 74.05 / 57.60 / 79.40 / 76.33 | 72.47 ± 7.65 | 72.78 | 4.03 | 9.96 |
| AB | 75.80 / 74.80 / 58.29 / 78.55 / 76.52 | 72.79 ± 7.35 | 73.09 | 3.56 | 10.63 |
| extended | 77.72 / 73.86 / 57.45 / 79.35 / 78.55 | 73.39 ± 8.19 | 73.80 | 4.20 | 11.11 |
| entropy | 71.64 / 70.00 / 60.12 / 75.49 / 74.15 | 70.28 ± 5.43 | 69.94 | 1.96 | 8.29 |
| domain | 73.48 / 74.57 / 57.27 / 79.37 / 76.43 | 72.22 ± 7.74 | 72.62 | 2.25 | 7.69 |
| core | 73.96 / 74.78 / 58.80 / 79.64 / 76.32 | 72.70 ± 7.22 | 72.92 | 3.37 | 7.77 |
| suffix | 74.58 / 73.25 / 61.57 / 78.16 / 75.63 | 72.64 ± 5.76 | 72.46 | 2.75 | 7.31 |

Suffix improves each fold over base by 1.32–2.72 points. Adding domain length to suffix lowers mean F1. Core nearly matches AB with seven fewer columns. Entropy alone reduces collisions substantially with no mean gain. Extended has the highest mean, but falls to 57.45% in fold 3 versus 60.25% for base. A single five-fold comparison cannot establish statistical superiority.

## Error trade-offs

Benign homepages have empty or root paths without query or fragment. Denominators are 1,061 homepages and 7,703 interior URLs. P → B specifically counts phishing marked benign. Exact recalls are percentages. Other wrong malicious categories still trigger warnings.

| Run | B flagged | B home flagged | B interior flagged | P → B | P recall | D recall | M recall |
| --- | --- | --- | --- | --- | --- | --- | --- |
| retain | 2741 (31.28%) | 882 (83.13%) | 1859 (24.13%) | 1298 (17.85%) | 73.36 | 76.45 | 59.91 |
| base | 2724 (31.08%) | 889 (83.79%) | 1835 (23.82%) | 1282 (17.63%) | 73.52 | 76.89 | 58.78 |
| compact | 2176 (24.83%) | 587 (55.33%) | 1589 (20.63%) | 1456 (20.03%) | 74.36 | 81.96 | 56.13 |
| AB | 2138 (24.40%) | 596 (56.17%) | 1542 (20.02%) | 1450 (19.94%) | 74.24 | 82.72 | 56.27 |
| extended | 1771 (20.21%) | 567 (53.44%) | 1204 (15.63%) | 1560 (21.46%) | 73.45 | 79.58 | 57.90 |
| entropy | 2538 (28.96%) | 778 (73.33%) | 1760 (22.85%) | 1385 (19.05%) | 72.45 | 75.58 | 58.25 |
| domain | 2262 (25.81%) | 623 (58.72%) | 1639 (21.28%) | 1407 (19.35%) | 74.21 | 82.82 | 56.05 |
| core | 2245 (25.62%) | 609 (57.40%) | 1636 (21.24%) | 1443 (19.85%) | 73.98 | 83.28 | 57.06 |
| suffix | 2310 (26.36%) | 604 (56.93%) | 1706 (22.15%) | 1443 (19.85%) | 74.07 | 80.65 | 58.85 |

Suffix saves 414 false alerts including 285 homepages. It correctly identifies 40 more phishing examples while passing 161 more as benign because fewer phishing examples are assigned another malicious class. Malware passes also rise from 919 to 1,115. Extended saves 953 false alerts and adds 278 phishing passes. Even its homepage false alarm rate exceeds 50%. Require a predeclared safety trade-off before adoption.

### Pooled precision / recall / F1 (%)

| Run | Benign | Defacement | Phishing | Malware |
| --- | --- | --- | --- | --- |
| retain | 66.86 / 68.72 / 67.78 | 79.96 / 76.45 / 78.17 | 58.13 / 73.36 / 64.86 | 91.03 / 59.91 / 72.26 |
| base | 66.59 / 68.92 / 67.73 | 79.97 / 76.89 / 78.40 | 58.49 / 73.52 / 65.15 | 90.84 / 58.78 / 71.38 |
| compact | 65.23 / 75.17 / 69.85 | 87.82 / 81.96 / 84.79 | 63.23 / 74.36 / 68.34 | 93.62 / 56.13 / 70.18 |
| AB | 68.65 / 75.61 / 71.96 | 88.39 / 82.72 / 85.46 | 60.27 / 74.24 / 66.53 | 93.10 / 56.27 / 70.15 |
| extended | 67.41 / 79.79 / 73.08 | 89.13 / 79.58 / 84.09 | 63.17 / 73.45 / 67.93 | 94.25 / 57.90 / 71.73 |
| entropy | 64.92 / 71.04 / 67.84 | 81.51 / 75.58 / 78.43 | 59.05 / 72.45 / 65.07 | 92.13 / 58.25 / 71.37 |
| domain | 65.36 / 74.19 / 69.50 | 86.34 / 82.82 / 84.55 | 63.68 / 74.21 / 68.54 | 91.71 / 56.05 / 69.58 |
| core | 65.59 / 74.38 / 69.71 | 86.91 / 83.28 / 85.06 | 63.52 / 73.98 / 68.35 | 92.77 / 57.06 / 70.66 |
| suffix | 66.33 / 73.64 / 69.80 | 84.26 / 80.65 / 82.42 | 62.81 / 74.07 / 67.97 | 92.68 / 58.85 / 71.99 |

### Pooled confusion matrices

Each cell contains predicted counts in B / D / P / M order. Read across a run for its four true-class rows.

| Run | True B | True D | True P | True M |
| --- | --- | --- | --- | --- |
| retain | 6023 / 604 / 2011 / 126 | 824 / 4883 / 630 / 50 | 1298 / 492 / 5333 / 147 | 864 / 128 / 1200 / 3276 |
| base | 6040 / 615 / 1982 / 127 | 830 / 4911 / 603 / 43 | 1282 / 489 / 5345 / 154 | 919 / 126 / 1209 / 3214 |
| compact | 6588 / 283 / 1808 / 85 | 630 / 5235 / 484 / 38 | 1456 / 322 / 5406 / 86 | 1426 / 121 / 852 / 3069 |
| AB | 6626 / 261 / 1802 / 75 | 589 / 5283 / 468 / 47 | 1450 / 317 / 5397 / 106 | 987 / 116 / 1288 / 3077 |
| extended | 6993 / 232 / 1467 / 72 | 726 / 5083 / 550 / 28 | 1560 / 277 / 5340 / 93 | 1095 / 111 / 1096 / 3166 |
| entropy | 6226 / 493 / 1944 / 101 | 836 / 4827 / 684 / 40 | 1385 / 487 / 5267 / 131 | 1144 / 115 / 1024 / 3185 |
| domain | 6502 / 343 / 1800 / 119 | 602 / 5290 / 446 / 49 | 1407 / 359 / 5395 / 109 | 1437 / 135 / 831 / 3065 |
| core | 6519 / 337 / 1806 / 102 | 572 / 5319 / 455 / 41 | 1443 / 349 / 5378 / 100 | 1405 / 115 / 828 / 3120 |
| suffix | 6454 / 443 / 1751 / 116 | 718 / 5151 / 473 / 45 | 1443 / 349 / 5385 / 93 | 1115 / 170 / 965 / 3218 |

## Importance

Mean normalized built-in gain across fits versus mean macro-F1 drop in percentage points on a fixed stratified 1,200 examples from each validation fold, three shuffles per column, seed 42. Same samples across candidates. The Phase 3 runner printed all columns. The domain gain row was restored from that run, excluding diagnostics appended to its output.

| Run | Top three by gain | Top five by validation permutation |
|---|---|---|
| compact | equals_count 0.2369, hostname_label_count 0.0934, dot_count 0.0869 | slash_count 5.60, suffix_length 5.09, path_entropy 4.99, dot_count 4.89, hostname_label_count 4.70 |
| AB | query_parameters 0.3622, dot_count 0.0559, subdomains 0.0530 | slash_count 4.88, path_entropy 4.67, domain_length 4.20, suffix_length 4.02, subdomains 3.83 |
| extended | equals_count 0.2414, dot_count 0.0814, domain_length 0.0699 | slash_count 5.08, hostname_label_count 4.96, suffix_length 4.77, path_entropy 4.44, domain_length 3.64 |
| domain | equals_count 0.2295, hostname_label_count 0.1073, dot_count 0.0877 | path_length 7.29, slash_count 6.34, suffix_length 5.83, dot_count 5.73, domain_length 5.02 |
| core | equals_count 0.2320, hostname_label_count 0.1018, dot_count 0.0857 | slash_count 6.78, dot_count 6.33, path_entropy 6.23, suffix_length 5.40, domain_length 5.20 |
| suffix | equals_count 0.2288, hostname_label_count 0.1370, dot_count 0.0849 | path_length 9.60, slash_count 7.94, hostname_label_count 6.95, suffix_length 5.99, dot_count 5.51 |

For suffix, equals_count leads gain yet shuffling path_length produces the largest loss. For AB, query_parameters has gain 0.3622 but its permutation drop is only 0.55 points. In extended, vowel ratio contributes 1.14 points, consonant run 0.53, adjacent repeats 0.20, token count 0.10 and unique ratio −0.13. These figures depend on correlated features and the sampled validations. No feature was removed solely on ranking.

## Verification

Historical commands at revision 9e8a6bf, before consolidation. For current comparisons run section 9 of [the training notebook](../notebooks/train_and_test.ipynb) in a fresh kernel.

```powershell
.venv\Scripts\python.exe -B -u -m src.feature_validation
.venv\Scripts\python.exe -B -m unittest discover -s tests
git diff --check
```

The initial runner covered retain, base, compact, AB, extended and entropy. Follow-up Python stdin runs used the same functions for domain, core, suffix, AB and entropy, plus ledger, collision and timing checks. The archived runner at that revision includes all configurations. Repeated AB and entropy predictions reproduced the reported matrices. [Extraction tests](../tests/test_file_extractor.py) and [candidate tests](../tests/test_collision_analysis.py) cover direct/file parity, malformed hosts, PDF annotations, composition, PSL mismatch and single/batch agreement. 61 tests passed. No application UI, stored models, training notebooks or historical data were overwritten.
