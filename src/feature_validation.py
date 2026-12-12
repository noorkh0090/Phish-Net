"""Phase 3 grouped training diagnostics. Prints results without saving models."""

import re
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from src.collision_analysis import GROUPS, candidates, collisions
from src.evaluation import SEED, comparison_keys, development_splits, domain_host, registrable_domains
from src.feature_extractor import CLASSES, FEATURE_COLUMNS, WORKING_SAMPLE_PATH, extract_features, extract_hostname, usable_url

COMPACT = ["host_entropy", "path_entropy", "suffix_length", "domain_length", "letter_ratio"]
COMPOSITION = ["vowel_ratio", "consonant_run", "token_count", "unique_ratio", "adjacent_repeats"]
BASE = list(FEATURE_COLUMNS)


def composition(domain):
    label = domain.partition(".")[0] if domain else ""
    letters = re.findall("[a-z]", label)
    return (sum(c in "aeiou" for c in letters) / max(1, len(letters)),
            max(map(len, re.findall("[b-df-hj-np-tv-z]+", label)), default=0),
            len(re.findall("[a-z]+|[0-9]+", label)),
            len(set(label)) / max(1, len(label)),
            sum(a == b for a, b in zip(label, label[1:])))


def feature_frame(urls, columns):
    """Shared experimental path for a Series of one or many eligible URLs."""
    frame = pd.DataFrame(map(extract_features, urls), index=urls.index)
    if set(columns) - set(BASE):
        domains = [None] * len(urls)
        if set(columns).intersection(GROUPS["B"] + tuple(COMPOSITION)):
            hosts = urls.map(extract_hostname).map(domain_host)
            lookup = registrable_domains(hosts)
            domains = [lookup.get(h) for h in hosts]
        for group in ("A", "B"):
            if set(columns).intersection(GROUPS[group]):
                frame[list(GROUPS[group])] = [candidates(u, d, group) for u, d in zip(urls, domains)]
        if set(columns).intersection(COMPOSITION):
            frame[COMPOSITION] = list(map(composition, domains))
    return frame[columns]


def development_data():
    raw = pd.read_csv(WORKING_SAMPLE_PATH, keep_default_na=False)
    data = pd.read_csv(WORKING_SAMPLE_PATH.with_name(WORKING_SAMPLE_PATH.stem + "_features.csv"),
                       keep_default_na=False, float_precision="round_trip")
    if not raw.equals(data[["url", "type"]]):
        raise ValueError("Misaligned source and export")
    keys = comparison_keys(raw.url, data)
    codes = pd.Categorical(raw.type, categories=CLASSES).codes
    (train, _), folds = development_splits(codes, keys.group)
    if len(train) != 27913 or not np.array_equal(np.sort(np.concatenate([b for _, b in folds])), train):
        raise ValueError("Check Phase 1 split")
    dev = raw.loc[train]
    conflict = dev.type.groupby(keys.address.loc[train]).transform("nunique").gt(1)
    invalid = ~dev.url.map(usable_url)
    print("Conflict IDs", dev.index[conflict].tolist(), "invalid", dev.index[invalid].tolist())
    eligible = dev.index[~(invalid | conflict)]
    if len(eligible) != 27889 or invalid.any():
        raise ValueError("Unexpected eligibility change. Re-audit before comparing runs.")
    assert data.loc[train, BASE].equals(feature_frame(dev.url, BASE))
    return dev, eligible, folds


def collision_report(frame, labels, root):
    for x in (frame, frame.round(6), frame.astype("float32")):
        ids, counts, mixed, errors = collisions(x, labels)
        affected = ids.isin(mixed.index[mixed])
        print(len(counts), int(mixed.sum()), int(affected.sum()), errors,
              int((affected & root).sum()), counts[mixed].sum().tolist())


def validate(frame, y, eligible, folds, home, retain=False, importance=False):
    scores, timings, gains, drops = [], [], [], []
    predictions = pd.Series(index=eligible, dtype=int)
    for fit, val in folds:
        if not retain:
            fit = fit[np.isin(fit, eligible)]
        val = val[np.isin(val, eligible)]
        model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                              XGBClassifier(n_estimators=200, max_depth=6, learning_rate=.3,
                                            objective="multi:softprob", eval_metric="mlogloss",
                                            random_state=SEED, n_jobs=2))
        start = perf_counter()
        model.fit(frame.loc[fit], y.loc[fit])
        timings.append(perf_counter() - start)
        predictions.loc[val] = model.predict(frame.loc[val])
        scores.append(f1_score(y.loc[val], predictions.loc[val], average="macro"))
        if importance:
            sample, _ = train_test_split(val, train_size=1200, stratify=y.loc[val], random_state=SEED)
            gains.append(model[-1].feature_importances_)
            drops.append(permutation_importance(model, frame.loc[sample], y.loc[sample],
                         scoring="f1_macro", n_repeats=3, random_state=SEED).importances_mean)
    assert predictions.notna().all()
    truth = y.loc[eligible]
    print("F1", np.round(scores, 5), np.mean(scores), np.std(scores), "fit seconds", sum(timings))
    matrix = confusion_matrix(truth, predictions)
    print(matrix, "accuracy", matrix.trace() / matrix.sum())
    print("P/R/F", np.array(precision_recall_fscore_support(truth, predictions)[:3]).T.round(5))
    for is_home in (True, False):
        part = predictions[(truth == 0) & (home.loc[eligible] == is_home)]
        print("benign home", is_home, int((part != 0).sum()), len(part))
    if importance:
        print(pd.DataFrame({"gain": np.mean(gains, axis=0), "drop_pp": 100*np.mean(drops, axis=0)},
                           index=frame.columns).sort_values("drop_pp", ascending=False).round(4))


if __name__ == "__main__":
    dev, eligible, folds = development_data()
    y = dev.type.map(dict(zip(CLASSES, range(4))))
    home = ~dev.url.str.contains(r"[?#]") & dev.url.str.replace(
        r"(?i)^(?:https?:)?//", "", regex=True).str.fullmatch(r"[^/]+/?")
    compact = BASE + COMPACT
    configs = {"base": BASE, "compact": compact, "AB": BASE + list(GROUPS["A"] + GROUPS["B"]),
               "extended": compact + COMPOSITION, "entropy": BASE + COMPACT[:2],
               "domain": BASE + COMPACT[2:4], "core": BASE + COMPACT[1:4],
               "suffix": BASE + ["suffix_length"]}
    for name, cols in configs.items():
        start = perf_counter()
        frame = feature_frame(dev.url, cols)
        print(name, "extraction", perf_counter()-start, flush=True)
        collision_report(frame.loc[eligible], dev.type.loc[eligible], home.loc[eligible])
        if name == "base":
            print("Unfiltered training")
            validate(frame, y, eligible, folds, home, retain=True)
        print("Eligible training", name, flush=True)
        validate(frame, y, eligible, folds, home,
                 importance=name in ("compact", "extended", "AB", "core", "domain", "suffix"))
