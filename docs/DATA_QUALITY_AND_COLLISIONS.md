# Phase 2 | Data quality and feature collisions

**Recommendation.** Carry five additions into a later grouped validation experiment. They leave 494 unavoidable in-sample errors versus 490 with all 15 additions and 1,734 with the current representation. No classifier was trained or evaluated here. This comparison measures distinguishability, not predictive performance.

## Scope and reproduction

At revision 3decb24, used the two active [40k files](../data/README.md) in original order, [Phase 1 grouping](EVALUATION_PROTOCOL.md) and seed 42. Full-snapshot counts verify the prior audit only. Every new feature comparison, example and recommendation uses the same 27,913 grouped training IDs (8,776 benign, 6,387 defacement, 7,282 phishing, 5,468 malware). The 12,087 grouped outer rows never entered candidate extraction or selection. No new split, network access to URLs, label edits, exports or model changes.

Historical commands for revision 9e8a6bf. Current checks are in section 5 of [EDA](../notebooks/eda.ipynb).

```powershell
.venv\Scripts\python.exe -B -m src.collision_analysis
.venv\Scripts\python.exe -B -m unittest discover -s tests
```

All 54 tests passed, including seven [new tests](../tests/test_collision_analysis.py). Additional read-only Python stdin checks used the same [audit and experiment functions](../src/collision_analysis.py) for the issue ledger, address multiplicity, examples, single-column removals and compact subsets. For a subset, pass training URLs and the desired column list to feature_frame, then call collisions with the aligned labels. No labels enter candidates. All reported class tuples use **benign / defacement / phishing / malware**.

## Quality audit of 40,000 rows

- Zero missing URL or label values, unsupported labels, raw control characters, parser failures, invalid or zero ports, overlength DNS labels/hosts or boundary hyphens. The parser validates port syntax and range. These checks do not establish reachability or safety.
- Two hosts contain empty internal labels (IDs 4801 and 9041). Both parse and both violate DNS hostname structure. The other 155 ambiguous hosts include 144 leading apostrophes and 11 underscores. Review source formatting and DNS conventions before drawing conclusions. All 157 belong to the same Phase 1 fallback group.
- 33 rows have a percent sign without two following hex digits. This is a malformed escape under strict URL syntax. A literal percent or a collection artifact is possible. 164 rows contain backslashes. Preserve these observations, including potential obfuscation. No automatic URL repair.
- Zero negative, missing or nonfinite numeric entries, invalid binary flags or out-of-range digit ratios. Zero failed checks for digits versus total length, component lengths versus total, depth versus slash count or digit ratio consistency. Round-trip float parsing and recomputation with the production extractor matched every value and the two files align on URL and label.
- 270 distinct rows triggered at least one flag. See the overlapping ledger below. No evidence here determines the correct label of a disputed address.

## Baseline taxonomy and oracle

Equality uses all 18 numeric columns without rounding. Each vector contributes its row count minus its largest class count to minimum errors. The ceiling is 100 × (1 − errors / rows), attainable only by an oracle choosing each observed vector's majority class on this snapshot. Ties do not change the bound.

| Measure | Snapshot verification | Grouped training |
|---|---:|---:|
| Exact duplicates / conservative normalized duplicates | 0 / 0 | 0 / 0 |
| Same scheme-free key, consistent labels (pairs) | 6 | 5 |
| Same scheme-free key, conflicting labels (pairs) | 15 | 12 |
| Unique / repeated vectors | 23,894 / 3,844 | 17,141 / 2,722 |
| Repeated pure vectors spanning distinct scheme-free keys | 2,889 | 2,091 |
| Mixed vectors spanning distinct scheme-free keys | 942 | 620 |
| Mixed vectors confined to one scheme-free key | 10 | 8 |
| All mixed vectors | 952 | 628 |
| Rows in mixed vectors | 6,827 (17.068%) | 4,554 (16.315%) |
| Affected by class | 2383/667/3271/506 | 1659/411/2147/337 |
| Minimum errors / accuracy ceiling | 2,567 / 93.5825% | 1,734 / 93.788% |

All scheme-free conflicts are benign/phishing. The comparison omits the web prefix and supplies an omitted root slash. It cannot prove identity. No confirmed equivalent duplicates or conflicts remain under conservative identity. Pair counts and vector counts measure different things. A pair may occur inside a larger collision.

| Classes sharing a vector | Snapshot vectors | Training vectors |
|---|---:|---:|
| Benign / defacement | 174 | 101 |
| Benign / phishing | 530 | 359 |
| Benign / malware | 115 | 80 |
| Defacement / phishing | 273 | 179 |
| Defacement / malware | 29 | 20 |
| Phishing / malware | 120 | 91 |

Count each vector once per represented pair. Three-class vectors contribute to three pairs.

| Vector population | 1 | 2 | 3–5 | 6–10 | 11–50 | 51+ | Maximum |
|---|---:|---:|---:|---:|---:|---:|---:|
| Snapshot all | 20050 | 2059 | 1248 | 322 | 171 | 44 | 456 |
| Snapshot mixed | 0 | 400 | 336 | 112 | 83 | 21 | 180 |
| Training all | 14419 | 1517 | 849 | 204 | 122 | 30 | 310 |
| Training mixed | 0 | 274 | 213 | 59 | 67 | 15 | 125 |

## What the collisions hide

Training examples are identified by row ID to avoid exposing clickable samples.

- IDs 19 and 30233 have different labels and matching original vectors. Host and path character distributions, registrable length, subdomain count and suffix length separate them. The old counts lose character composition and DNS boundaries.
- IDs 1196 and 29671 share an address key and a vector despite different protocol presence and opposite labels. Verify timestamps and original annotations. Changes in content, normalization and annotation errors remain competing explanations.
- A 125-row vector containing IDs 179, 855 and 3758 mixes 35 benign, 79 phishing and 11 malware rows. In the baseline mixed population, 2,520 rows have root path and empty query. After all additions, 1,078 of 1,251 do. IDs 677 and 7470 still collide despite different hostname text. Entropy loses character order. URL text alone cannot reliably establish compromise, redirects or page content.
- All 411 defacement rows in baseline mixed groups include an explicit web prefix versus 72/1,659 benign. This is consistent with source formatting differences. Row-level provenance remains incomplete. Avoid learning a shortcut from protocol presence.

## Cumulative experiment

Reuse production whitespace encoding, prefix treatment and root slash insertion. All additions use only URL text and the offline suffix list. Reuse these functions if later validating training and inference.

- **A** adds Shannon entropy in bits for lowercase host, encoded path and query, URL alphabetic ratio and hostname ASCII digit ratio. Empty entropy is zero. Letter and ASCII digit ratios determine the residual symbol ratio. A separate Unicode non-alphanumeric ratio tested via isalnum changed no collision totals. ID 36507 contains a non-ASCII numeric character, so the two definitions are not universally interchangeable.
- **B** adds registrable length including suffix, subdomain label count, full suffix length including internal dots, count of nonempty ampersand-separated query fields and longest ASCII digit run in the address. DNS features use zero for IPs and unresolved names. Root-only path is recoverable from normalized path length one on parseable web URLs. Use query length separately. The Phase 1 private-suffix policy and libpsl fingerprint apply. A trusted local CLI is required. Snapshot age, unlisted hosting and ambiguous hosts limit portability.
- **C** adds valid %HH count, %25 followed by two hex digits as a possible double-escape indicator, literal backslash, authority userinfo and total ampersands. Invalid percent count equals deployed percent count minus valid escapes, verified on training. No decoding or assertion of intent.

| Cumulative | Features | Unique | Repeated | Mixed | Affected rows (%) | Min errors | Ceiling | Affected B/D/P/M | Extraction seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| Base | 18 | 17141 | 2722 | 628 | 4554 (16.315%) | 1734 | 93.788% | 1659/411/2147/337 | 1.078 |
| + A | 23 | 22725 | 1635 | 340 | 1762 (6.312%) | 688 | 97.535% | 651/24/957/130 | 2.055 |
| + A + B | 28 | 23164 | 1569 | 249 | 1251 (4.482%) | 490 | 98.245% | 488/8/652/103 | 3.517 |
| + A + B + C | 33 | 23164 | 1569 | 249 | 1251 (4.482%) | 490 | 98.245% | 488/8/652/103 | 4.007 |

Single local wall-clock run, cumulative sums of extraction stages, including B's offline lookup, excluding file loading, precomputed host parsing for grouping, splitting and collision analysis. Incremental costs were 0.977, 1.462 and 0.490 seconds. No throughput guarantee.

**Precision sensitivity.** Six-decimal rounding and float32 conversion independently produced the same summary counts. Base unchanged. A had 22,710 unique, 346 mixed, 1,778 affected and 695 errors. A+B and A+B+C each had 23,154 unique, 252 mixed, 1,259 affected and 494 errors. Treat tiny entropy differences cautiously.

**Compact comparison.** Dropping one addition at a time from its cumulative stage increased minimum errors most for host entropy (+612), path entropy (+101), suffix length (+112), domain length (+20) and letter ratio (+15). These effects depend on the other columns. The four without letter ratio gave 506 errors and 1,297 affected rows. All five together gave **23 features, 22,668 unique vectors, 251 mixed, 1,269 affected, 494 errors, 98.230% ceiling**, 498 errors rounded. Prioritize these five for later validation against the 18-column baseline and A+B. Defer C for this purpose. Zero incremental separation does not imply zero predictive value. The [prior five-feature trial](../report/feature-ablation.md#five-url-features-adapted-from-phiusiil) used different columns and increased phishing passes despite higher F1.

## Exclusion simulations

Each policy starts independently from unchanged rows. Groups count affected assigned Phase 1 groups, including partial groups. Vectors count touched baseline vectors. Changes are retained class shares minus original shares in percentage points. Full-snapshot rows are descriptive checks only.

| Population / policy | Removed | Groups | Vectors | Removed B/D/P/M | Share changes B/D/P/M |
|---|---:|---:|---:|---|---|
| Both, retain all | 0 | 0 | 0 | 0/0/0/0 | 0/0/0/0 |
| Both, confirmed same-label duplicate extras | 0 | 0 | 0 | 0/0/0/0 | 0/0/0/0 |
| Snapshot, disputed address keys | 30 | 12 | 14 | 15/0/15/0 | −0.0140/+0.0170/−0.0176/+0.0146 |
| Snapshot, invalid DNS structure | 2 | 1 | 1 | 0/0/0/2 | +0.0016/+0.0011/+0.0013/−0.0040 |
| Snapshot, mixed vectors | 6827 | 5487 | 952 | 2383/667/3271/506 | −0.7374/+2.6584/−4.3913/+2.4703 |
| Training, disputed address keys | 24 | 9 | 11 | 12/0/12/0 | −0.0160/+0.0197/−0.0206/+0.0169 |
| Training, invalid DNS structure | 0 | 0 | 0 | 0/0/0/0 | 0/0/0/0 |
| Training, mixed vectors | 4554 | 3573 | 628 | 1659/411/2147/337 | −0.9726/+2.7015/−4.1052/+2.3764 |

Retain the baseline. Review both sides of disputed keys with independent evidence. Keep invalid DNS cases traceable and separate from ambiguous punctuation. Removing mixed groups would erase hard examples and materially change phishing prevalence. Never use collision membership alone to delete or relabel a URL. A genuinely independent four-class benchmark remains unavailable.

## Snapshot issue ledger

IDs are zero-based CSV data positions under SHA-256 `0074f91547fadf2f5bf988e2e183307cfd7ff4c0e63f1fdffc2734bac7dbcde8`. Each entry preserves the original label. Reasons overlap. Address means a repeated scheme-free key and address_conflict is its disputed subset. For any representation the complete mixed-row index is recoverable from the returned vector IDs with `ids[ids.isin(mixed.index[mixed])].index` using collisions(). Mixed membership is a representation property, not a quality flag.

- **ambiguous** benign (103) — 1095, 1814, 2997, 3365, 4003, 4402, 4927, 5020, 6224, 7465, 7630, 8013, 9008, 9156, 9373, 10173, 10298, 10411, 10593, 10747, 12212, 12331, 13321, 13374, 14429, 14668, 15016, 15689, 15755, 17976, 18052, 18218, 18628, 19136, 19367, 19544, 19973, 20119, 20293, 20503, 20617, 20794, 20795, 20870, 20985, 21024, 21035, 21354, 21455, 21534, 21587, 21604, 21611, 21648, 21662, 21932, 22113, 22316, 22361, 22407, 22735, 22946, 23079, 23251, 23262, 23514, 23688, 23807, 23820, 24002, 24172, 24276, 24305, 24405, 24453, 24470, 24572, 24676, 24718, 25345, 25647, 25748, 25906, 26080, 26137, 26140, 26156, 26162, 26231, 26320, 26323, 26409, 26544, 27058, 27145, 27150, 27183, 27227, 27365, 27376, 27394, 27464, 27518
- **ambiguous** phishing (52) — 2656, 2695, 3072, 3645, 4031, 4092, 4523, 5380, 6890, 6944, 7085, 7666, 7734, 8503, 8731, 8769, 9624, 10281, 10357, 10531, 10885, 11928, 13484, 15239, 15379, 17492, 17738, 18020, 27851, 27869, 28149, 28257, 28807, 29110, 29149, 29406, 29676, 29692, 29736, 29845, 29961, 30191, 31081, 31157, 31658, 31846, 31869, 32396, 32486, 32549, 33041, 33147
- **ambiguous** malware (2) — 4801, 9041
- **escape** benign (8) — 4402, 5411, 7630, 20145, 21932, 22288, 23763, 25713
- **escape** defacement (11) — 3690, 6851, 11241, 12456, 18375, 18688, 33300, 33589, 34167, 34733, 36795
- **escape** phishing (4) — 2622, 29408, 30665, 31182
- **escape** malware (10) — 800, 2295, 2914, 6396, 7282, 13528, 13677, 37665, 38967, 39776
- **backslash** benign (99) — 1095, 1814, 2997, 3365, 4003, 4402, 4927, 5020, 6224, 7630, 8013, 9008, 9156, 10173, 10298, 10411, 10593, 10747, 12212, 12331, 13321, 13374, 14429, 14668, 15016, 15689, 15755, 17976, 18052, 18218, 18628, 19136, 19367, 19544, 19973, 20119, 20293, 20503, 20794, 20795, 20870, 20985, 21024, 21035, 21354, 21455, 21534, 21587, 21604, 21611, 21648, 21662, 21932, 22113, 22316, 22361, 22407, 22735, 22946, 23079, 23251, 23262, 23514, 23688, 23807, 23820, 24002, 24172, 24276, 24305, 24405, 24453, 24470, 24572, 24676, 24718, 25345, 25647, 25748, 25906, 26080, 26137, 26140, 26156, 26162, 26231, 26320, 26323, 26409, 26544, 27058, 27145, 27150, 27227, 27365, 27376, 27394, 27464, 27518
- **backslash** defacement (41) — 96, 198, 4654, 5523, 6489, 7116, 8393, 9370, 10002, 11026, 13774, 14330, 14703, 15085, 15318, 15727, 16566, 17350, 18576, 18579, 18683, 33176, 33324, 33910, 34183, 34474, 34916, 35355, 35436, 36223, 36253, 36482, 36507, 36543, 36699, 36738, 36872, 36979, 37058, 37093, 37119
- **backslash** phishing (24) — 2695, 3072, 4031, 4092, 7085, 7666, 7734, 8503, 8769, 9624, 10357, 10531, 11928, 13484, 15239, 15379, 28807, 29110, 29149, 29406, 29676, 31157, 32549, 33041
- **address** benign (15) — 1196, 6151, 10588, 10928, 18982, 21378, 22665, 22864, 23565, 24058, 24363, 24561, 25075, 25489, 26158
- **address** phishing (23) — 2169, 2360, 2989, 5967, 8703, 12574, 12735, 13984, 14657, 19019, 19659, 27567, 28534, 28797, 29671, 29768, 29972, 30344, 30991, 31066, 32116, 32539, 32644
- **address** malware (4) — 9705, 18423, 37448, 38535
- **address_conflict** benign (15) — 1196, 6151, 10588, 10928, 18982, 21378, 22665, 22864, 23565, 24058, 24363, 24561, 25075, 25489, 26158
- **address_conflict** phishing (15) — 2169, 2360, 2989, 12574, 12735, 13984, 14657, 28534, 28797, 29671, 29972, 30344, 30991, 31066, 32116
- **empty_label** malware (2) — 4801, 9041
