# Phase 1 | Evaluation foundation

**Development only.** Both protocols use the previously inspected 40,000 rows. Keep the original results for the course and historical comparisons. Neither partition establishes independent performance. See [Phase 0](https://github.com/noorkh0090/Phish-Net/blob/4d8a82a0ccdca65188e4c3508dc0e46849c5994e/docs/CODE_AUDIT.md) for the history of test reuse.

## Reproduction

Run from the repository root using the locked environment (scikit-learn 1.9.1). Inputs are the ordered snapshot and its aligned 18-column feature export identified by the two 40k SHA-256 entries in [data/README.md](../data/README.md). Preserve row order. Stable snapshot row IDs are the source hash plus zero-based record position.

Run [EDA](../notebooks/eda.ipynb) sections 5 and 6 in order for the split tables. Section 7 investigates the largest group.

```powershell
.venv\Scripts\python.exe -B -m unittest discover -s tests
& 'C:\Program Files\Git\ucrt64\bin\psl.exe' --version
& 'C:\Program Files\Git\ucrt64\bin\psl.exe' --print-info
```

Diagnostics reproduced identically in two runs. All 47 tests passed including eight [evaluation tests](../tests/test_evaluation.py). Additional read-only Python stdin checks counted fallback hosts and sliced saved XGBoost predictions as described below. No fits, downloads or artifact writes.

## Identity and grouping

[Evaluation code](../src/evaluation.py) operates on inert text. No DNS, redirects or content checks.

- Exact means original CSV text. Conservative identity trims surrounding whitespace, lowercases web scheme and server (preserving percent-encoded authorities), and supplies an omitted root slash. Bare, network-path, HTTP and HTTPS forms remain distinct. Keep credentials, explicit ports, path case, repeated slashes, query order, fragments and escapes. Unparseable input retains its original string.
- Address removes the leading web scheme or network prefix for comparison only. Matching addresses need not identify the same resource. Host uses the project parser, retaining www. Vectors match on all 18 exported numeric fields without URL or target.
- Group DNS hosts by registrable domain using the installed offline libpsl CLI 0.21.5, built-in list dated 2024-01-13, SHA-1 `d60ac92ab2057010278034ae502fe2b3d50f8068`. Use a trusted psl on PATH or the Git for Windows path above. Check the fingerprint before comparing runs. Missing CLI stops diagnostics and skips only its integration test. No package was installed.
- Include private suffixes. Separate tenants such as a.github.io and b.github.io, keeping subdomains of each tenant together. Unlisted shared platforms may be grouped too broadly. The snapshot can miss later rules. The prevailing wildcard for unknown suffixes is a grouping convention, not evidence of registration. Suffix-only names fall back to the full hostname.
- Remove one terminal DNS dot for grouping. Canonical IPs group by address. Keep ASCII DNS labels including Punycode. Pool missing, malformed, non-ASCII, encoded or ambiguous hosts in one conservative fallback group. This may overgroup unrelated rows and cannot resolve Unicode aliases. No rows removed.
- 16,036 distinct registrable domains. The 4,114 rows without a domain comprise 3,957 IPs and 157 ambiguous rows. Nulls never match in domain statistics. Assigned groups include these fallbacks, yielding 18,120 groups. Largest five sizes were 934, 440, 389, 374 and 323.

## Partitions

**H** reproduces [the course notebook](../notebooks/train_and_test.ipynb) using encoded classes in order benign / defacement / phishing / malware (B/D/P/M throughout), stratified 70/30, seed 42, then five shuffled stratified folds on training rows with seed 42.

**G** generates 64 seeded GroupShuffleSplit candidates reserving 30% of groups. Among candidates covering every class with at least five training groups per class, minimize the largest absolute deviation of each class's reserved fraction from 30%, first tie wins. Use no predictions or model scores. Apply shuffled StratifiedGroupKFold with five folds and seed 42 on the remainder. Require six groups per class overall. Fail on missing groups, infeasible coverage, an uncovered class or crossing groups. A finite search can fail even when some other assignment exists. Never silently revert to row splitting.

Both modes return global positional indices. Select rows directly or remap to local indices before passing CV to a training-only matrix. Fold numbers below are one-based. Deviations are percentage points against the full sample for outer partitions and their training parent for validation. Full class counts are 12,529 / 9,075 / 10,630 / 7,766.

| Partition | Rows | Parent % | Groups | Largest | B/D/P/M | Share deviations B/D/P/M |
|---|---:|---:|---:|---:|---|---|
| H train | 28000 | 70 | 13721 | 646 | 8770/6353/7441/5436 | all <0.01 absolute |
| H outer | 12000 | 30 | 7174 | 288 | 3759/2722/3189/2330 | all <0.01 absolute |
| H1–3 each | 5600 | 20 | 3839,3875,3870 | 130,127,124 | 1754/1271/1488/1087 | all <0.02 absolute |
| H4 | 5600 | 20 | 3896 | 139 | 1754/1270/1489/1087 | all <0.02 absolute |
| H5 | 5600 | 20 | 3834 | 126 | 1754/1270/1488/1088 | all <0.02 absolute |
| G train | 27913 | 69.78 | 12684 | 934 | 8776/6387/7282/5468 | +0.12/+0.19/−0.49/+0.17 |
| G outer | 12087 | 30.22 | 5436 | 389 | 3753/2688/3348/2298 | −0.27/−0.45/+1.12/−0.40 |
| G1 | 5583 | 20.00 | 2602 | 440 | 1755/1277/1457/1094 | −0.01/−0.01/+0.01/+0.01 |
| G2 | 5583 | 20.00 | 2585 | 323 | 1756/1277/1456/1094 | +0.01/−0.01/−0.01/+0.01 |
| G3 | 5582 | 20.00 | 2284 | 934 | 1755/1278/1456/1093 | 0/+0.01/0/−0.01 |
| G4 | 5583 | 20.00 | 2609 | 259 | 1755/1278/1457/1093 | −0.01/+0.01/+0.01/−0.01 |
| G5 | 5582 | 20.00 | 2604 | 153 | 1755/1277/1456/1094 | 0/0/0/+0.01 |

## Overlap diagnostics

Shared counts distinct keys present on both sides. Rows count evaluation examples with a key on the fitting side. Percentages use all evaluation rows including IPs and ambiguous hosts. Counts across key types overlap.

**Exact and conservative identity were zero throughout** (zero rows in every class). **G also had zero shared addresses, hosts, domains and assigned groups** on the outer split and every fold, verified by assertions. Only vector matches remain in G. Shared structure or infrastructure alone does not establish target leakage.

| Evaluation | Key | Shared | Rows | % | Affected B / D / P / M |
|---|---|---:|---:|---:|---|
| H outer | address | 0 | 0 | 0.00 | 0 / 0 / 0 / 0 |
| H outer | host | 2654 | 6840 | 57.00 | 1814 / 2589 / 908 / 1529 |
| H outer | domain | 2382 | 6690 | 55.75 | 2011 / 2589 / 1217 / 873 |
| H outer | vector | 2221 | 5597 | 46.64 | 1273 / 848 / 1613 / 1863 |
| H outer | group | 2775 | 7416 | 61.80 | 2040 / 2589 / 1234 / 1553 |
| H1 | address | 7 | 7 | 0.12 | 2 / 0 / 5 / 0 |
| H1 | host | 1635 | 3160 | 56.43 | 818 / 1205 / 402 / 735 |
| H1 | domain | 1498 | 3106 | 55.46 | 922 / 1205 / 543 / 436 |
| H1 | vector | 1189 | 2475 | 44.20 | 523 / 376 / 724 / 852 |
| H1 | group | 1720 | 3436 | 61.36 | 935 / 1205 / 553 / 743 |
| H2 | address | 9 | 9 | 0.16 | 3 / 0 / 5 / 1 |
| H2 | host | 1616 | 3055 | 54.55 | 778 / 1193 / 372 / 712 |
| H2 | domain | 1490 | 3052 | 54.50 | 893 / 1193 / 534 / 432 |
| H2 | vector | 1218 | 2438 | 43.54 | 537 / 379 / 681 / 841 |
| H2 | group | 1712 | 3373 | 60.23 | 907 / 1193 / 545 / 728 |
| H3 | address | 6 | 6 | 0.11 | 2 / 0 / 3 / 1 |
| H3 | host | 1589 | 3092 | 55.21 | 829 / 1175 / 378 / 710 |
| H3 | domain | 1454 | 3025 | 54.02 | 917 / 1175 / 522 / 411 |
| H3 | vector | 1215 | 2463 | 43.98 | 536 / 369 / 702 / 856 |
| H3 | group | 1670 | 3352 | 59.86 | 933 / 1175 / 530 / 714 |
| H4 | address | 2 | 2 | 0.04 | 1 / 0 / 1 / 0 |
| H4 | host | 1643 | 3067 | 54.77 | 801 / 1177 / 366 / 723 |
| H4 | domain | 1511 | 3046 | 54.39 | 895 / 1177 / 542 / 432 |
| H4 | vector | 1226 | 2445 | 43.66 | 547 / 348 / 726 / 824 |
| H4 | group | 1738 | 3371 | 60.20 | 907 / 1177 / 547 / 740 |
| H5 | address | 4 | 4 | 0.07 | 2 / 0 / 2 / 0 |
| H5 | host | 1591 | 3070 | 54.82 | 825 / 1157 / 385 / 703 |
| H5 | domain | 1452 | 3037 | 54.23 | 920 / 1157 / 544 / 416 |
| H5 | vector | 1197 | 2452 | 43.79 | 559 / 329 / 697 / 867 |
| H5 | group | 1664 | 3356 | 59.93 | 939 / 1157 / 551 / 709 |
| G outer | vector | 1265 | 3410 | 28.21 | 708 / 380 / 1211 / 1111 |
| G1 | vector | 759 | 1929 | 34.55 | 488 / 178 / 602 / 661 |
| G2 | vector | 698 | 1657 | 29.68 | 347 / 137 / 593 / 580 |
| G3 | vector | 558 | 1168 | 20.92 | 319 / 168 / 558 / 123 |
| G4 | vector | 765 | 1762 | 31.56 | 341 / 157 / 601 / 663 |
| G5 | vector | 719 | 1734 | 31.06 | 348 / 164 / 567 / 655 |

## Existing model diagnostic

Loaded only the trusted saved XGBoost through load_model. Predicted on the original H outer feature rows. Compared membership of each assigned group in H train. F1 is the equal-weight class average.

| H outer slice | Rows | F1 | Benign flagged | Phishing called benign |
|---|---:|---:|---:|---:|
| Seen group | 7416 | 85.96% | 316/2040 | 128/1234 |
| New group | 4584 | 65.79% | 681/1719 | 289/1955 |

The class mixes differ. These observational slices cannot isolate the cause of the gap. No saved model was scored as a grouped fit. Existing fits can include G outer rows.

## Future comparison and independent evaluation

1. Freeze dataset hashes, class order, grouping policy, PSL fingerprint, row IDs, partitions and fold assignments before comparisons. Reuse identical development rows and folds across all five models. Keep H as course baseline and G as a separate generalization check. Do not compare scores across different populations as paired improvements.
2. Fit learned transformations, resampling and feature selection inside each fitting fold. Tune by mean validation macro-F1. Select thresholds and ensemble rules on training-side out-of-fold scores, with separate calibration examples. Compare paired fold changes and variability, per-class precision, recall, F1, confusion matrices, benign false alerts, malicious passes and exact phishing detection. Freeze decisions before outer comparisons. Any benchmark used for iteration stays exploratory.
3. **No fresh independent four-class panel has been established.** The reused project sample, additional hosts and binary PhiUSIIL experiment cannot serve this role. Before collection, designate a separate custodian and independent provenance, source/time window, verified four-class label mapping, class support targets and homepage/interior quotas.
4. Pre-register eligibility and exclusions. Require traceable labels and usable text. Log missing records, unresolved conflicts and duplicates by stable source ID. Keep difficult cases and outliers. Compare exact, normalized, scheme-free, hostname and domain/IP keys against every development source. Quarantine address matches and ambiguous identities from the primary panel. Reserve unseen groups for primary evaluation and report seen-domain novel addresses separately. Do not silently replace failed strata.
5. Freeze a read-only manifest with source IDs, SHA-256 hashes, inclusion reasons, grouping version and strata. Restrict access. Never use final examples, labels or scores for cleaning, sampling choices, feature selection, tuning, calibration or thresholds. If provenance or class coverage fails, report the gap and defer final claims.
6. Lock candidate pipelines and rules, then evaluate each frozen candidate once. Report support and errors by class, source, domain novelty and benign homepage versus interior (root path with no query or fragment versus other pages). Report uncertainty by domain group. Retire the panel from independent use if subsequent development consults it.
