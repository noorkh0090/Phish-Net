# Phish-Net datasets

## Expanded working sample

Standard uses arm B from the [data comparison](https://github.com/noorkh0090/Phish-Net/blob/4d8a82a0ccdca65188e4c3508dc0e46849c5994e/report/data-comparison.md). The original filenames are retained for compatibility. Only the 18 numeric columns enter the models. Treat all URLs as inert text.

| File | Rows | SHA-256 |
| --- | ---: | --- |
| [Sample](processed/malicious_urls_40k_difficulty_weighted.csv) | 40,000 | `5d0c5cecd6b0899041aba7cecce1d0c19492ed14621500841211024bd9735ce7` |
| [Feature export](processed/malicious_urls_40k_difficulty_weighted_features.csv) | 40,000 | `bcbb954993b2632c947e31f2a473971d71229c500ef70b70ac4e4714502c7051` |

| Class | Retained | New | Total | Train | Test |
|---|---:|---:|---:|---:|---:|
| Benign | 3,529 | 9,000 | 12,529 | 8,770 | 3,759 |
| Phishing | 3,602 | 7,028 | 10,630 | 7,441 | 3,189 |
| Defacement | 8,103 | 972 | 9,075 | 6,353 | 2,722 |
| Malware | 4,766 | 3,000 | 7,766 | 5,436 | 2,330 |
| **Total** | **20,000** | **20,000** | **40,000** | **28,000** | **12,000** |

The earlier sample used [Kaggle](https://www.kaggle.com/datasets/sid321axn/malicious-urls-dataset) and curated examples. The additional rows come from the private inner782 candidate with PhiUSIIL, OpenWebSearch, OpenPhish, Attrition and institutional sitemap labels. Excluding 64 UCI benign homepages with seed 42 yields exactly 20,000 additions. The [sampling record](https://github.com/noorkh0090/Phish-Net/blob/4d8a82a0ccdca65188e4c3508dc0e46849c5994e/report/data-comparison.md#sampling-and-integrity) documents selection and ordering. No labels changed. The standalone additions file is outside the repository. Training uses only the combined sample and its export.

Regenerate the export from the project root with `uv run --locked python -m src.feature_extractor`. Paths derive from `WORKING_SAMPLE_PATH` in [feature_extractor.py](../src/feature_extractor.py).

## URL and label audit of the expanded sample

The sample has 40,000 unique address keys and no label conflicts on those keys. The [EDA notebook](../notebooks/eda.ipynb) finds 18,073 rows in mixed-label feature vectors. One URL fails runtime host validation. Keep all 40,000 rows for the course split to reproduce arm B. The grouped diagnostic excludes that single invalid row from its 28,024 development rows.

The seed-42 stratified test has zero shared address keys and 4,650 rows with domain groups present in training. Scores are exploratory. The [historical external panel](external/phase11.csv) stays separate from training. Five of its groups overlap B, leaving 995 for comparison.

See the [archived sampling and audit notes](https://github.com/noorkh0090/Phish-Net/blob/4acc8173a49a27f58a471a523dae359f6309392d/data/README.md) for earlier sample checksums and results.
