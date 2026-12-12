"""Offline representation experiments. No model fitting or artifact writes."""

from collections import Counter
from math import fsum, log2
import re
from time import perf_counter
from urllib.parse import urlsplit

import numpy as np
import pandas as pd

from src.evaluation import comparison_keys, development_splits, domain_host, registrable_domains
from src.feature_extractor import (
    CLASSES, CONTROL, FEATURE_COLUMNS, WORKING_SAMPLE_PATH, _address_text,
    _split_address_text, extract_features,
)

GROUPS = {
    "A": ("host_entropy", "path_entropy", "query_entropy", "letter_ratio", "host_digit_ratio"),
    "B": ("domain_length", "subdomains", "suffix_length", "query_parameters", "digit_run"),
    "C": ("valid_escapes", "double_escape", "backslash", "userinfo", "ampersands"),
}
ESCAPE = re.compile(r"%[0-9a-fA-F]{2}")


def entropy(text):
    if not text:
        return 0.0
    n = len(text)
    return fsum((c / n) * log2(n / c) for c in Counter(text).values())


def candidates(url, domain, group):
    """Use a Phase 1 registrable domain or None for IPs and unresolved hosts."""
    address = _address_text(url)
    parts = _split_address_text(address, url)
    if not parts:
        raise ValueError("A parseable web address is required.")
    host = parts.hostname
    if not parts.path:
        end = len(parts.netloc)
        address = address[:end] + "/" + address[end:]
    if group == "A":
        return (entropy(host), entropy(parts.path or "/"), entropy(parts.query),
                sum(c.isalpha() for c in address) / len(address),
                len(re.findall("[0-9]", host)) / len(host))
    if group == "B":
        structure = (0, 0, 0)
        if domain:
            depth = domain_host(host).count(".") - domain.count(".")
            structure = (len(domain), depth, len(domain.partition(".")[2]))
        fields = sum(bool(field) for field in parts.query.split("&"))
        longest = max(map(len, re.findall("[0-9]+", address)), default=0)
        return (*structure, fields, longest)
    if group == "C":
        return (len(ESCAPE.findall(address)), int(bool(re.search(r"%25[0-9a-fA-F]{2}", address))),
                int("\\" in address), int("@" in parts.netloc), address.count("&"))
    raise ValueError("Unknown candidate group.")


def collisions(frame, labels):
    """Counts by exact numeric vector and class, retaining original row IDs."""
    if not frame.index.equals(labels.index) or not labels.isin(CLASSES).all():
        raise ValueError("Expected aligned rows with project labels.")
    ids = frame.groupby(list(frame), dropna=False, sort=False).ngroup()
    counts = pd.crosstab(ids, labels).reindex(columns=CLASSES, fill_value=0)
    mixed = counts.gt(0).sum(axis=1).gt(1)
    errors = int(len(frame) - counts.max(axis=1).sum())
    return ids, counts, mixed, errors


def quality_flags(raw, stored, keys, base):
    host = keys.host.fillna("")
    url = raw.url
    # The shared parser checks port syntax and range. Separate failures for review.

    def invalid_port(value):
        try:
            parts = urlsplit("//" + _address_text(value))
        except ValueError:
            return False
        try:
            return parts.port == 0
        except ValueError:
            return True

    flags = {
        "port_review": url.map(invalid_port),
        "missing": url.str.strip().eq("") | raw.type.str.strip().eq(""),
        "unsupported": ~raw.type.isin(CLASSES),
        "control": url.str.contains(CONTROL),
        "parse": keys.host.isna(),
        "empty_label": host.str.contains(r"^\.|\.\."),
        "length": host.str.rstrip(".").str.len().gt(253) | host.str.contains(r"[^.]{64}"),
        "hyphen": host.str.contains(r"(?:^|\.)-|-(?:\.|$)"),
        "ambiguous": keys.group.eq("<ambiguous>"),
        "escape": url.str.contains(r"%(?![0-9a-fA-F]{2})"),
        "backslash": url.str.contains("\\", regex=False),
        "numeric": (~np.isfinite(stored) | (stored < 0)).any(axis=1)
                   | ~stored.iloc[:, -3:].isin([0, 1]).all(axis=1)
                   | ~stored.digit_ratio.between(0, 1),
        "relationships": (stored.digit_count > stored.url_length)
                         | (stored.path_depth > stored.slash_count)
                         | (stored.hostname_length + stored.path_length + stored.query_length > stored.url_length)
                         | (stored.digit_ratio != stored.digit_count / stored.url_length),
        "mismatch": stored.ne(base).any(axis=1),
    }
    for key in ("exact", "normalized", "address"):
        flags[key] = keys[key].duplicated(False)
        flags[key + "_conflict"] = raw.type.groupby(keys[key]).transform("nunique").gt(1)
    return pd.DataFrame(flags)


def experiment(raw, keys, train):
    """Extract only the supplied development rows, preserving their original indices."""
    urls = raw.loc[train, "url"]
    start = perf_counter()
    frame = pd.DataFrame(map(extract_features, urls), index=urls.index)
    yield "18", frame, perf_counter() - start
    for group, columns in GROUPS.items():
        start = perf_counter()
        domains = [None] * len(urls)
        if group == "B":
            hosts = keys.loc[train, "host"].map(domain_host)
            lookup = registrable_domains(hosts)
            domains = hosts.map(lookup.get)
        values = (candidates(u, d if isinstance(d, str) else None, group)
                  for u, d in zip(urls, domains, strict=True))
        extra = pd.DataFrame(values, columns=columns, index=urls.index)
        frame = pd.concat([frame, extra], axis=1)
        yield group, frame, perf_counter() - start


def audit():
    raw = pd.read_csv(WORKING_SAMPLE_PATH, keep_default_na=False)
    data = pd.read_csv(WORKING_SAMPLE_PATH.with_name(WORKING_SAMPLE_PATH.stem + "_features.csv"),
                       keep_default_na=False, float_precision="round_trip")
    if not raw.equals(data[["url", "type"]]):
        raise ValueError("Feature export is misaligned.")
    stored = data[list(FEATURE_COLUMNS)]
    keys = comparison_keys(raw.url, stored)
    base = pd.DataFrame(map(extract_features, raw.url))
    flags = quality_flags(raw, stored, keys, base)
    print(flags.sum())
    y = pd.Categorical(raw.type, categories=CLASSES).codes
    (train, outer), _ = development_splits(y, keys.group)
    if set(keys.group.iloc[train]) & set(keys.group.iloc[outer]):
        raise AssertionError("Development groups overlap.")
    return raw, keys, flags, base, train

def summarize(frame, labels):
    ids, counts, mixed, errors = collisions(frame, labels)
    sizes = counts.sum(axis=1)
    affected = counts[mixed].sum()
    print("features, unique, repeated, mixed, affected, %, errors, ceiling, classes",
          frame.shape[1], len(counts), int((sizes > 1).sum()), int(mixed.sum()),
          int(affected.sum()), round(100 * affected.sum() / len(frame), 3), errors,
          round(100 * (1 - errors / len(frame)), 3), affected.tolist())
    if frame.shape[1] == 18:
        present = counts.gt(0).astype(int)
        print(present.T @ present)
        for values in (sizes, sizes[mixed]):
            print(pd.cut(values, [0, 1, 2, 5, 10, 50, np.inf]).value_counts(sort=False).tolist(),
                  "max", values.max())
    return ids, ids.isin(mixed.index[mixed])


def policies(labels, keys, flags, ids, mixed):
    masks = {
        "retain": pd.Series(False, index=labels.index),
        "duplicate": keys.normalized.duplicated() & ~flags.normalized_conflict,
        "conflict": flags.address_conflict,
        "invalid": flags.empty_label | flags.length | flags.hyphen,
        "mixed": mixed,
    }
    shares = labels.value_counts(normalize=True).reindex(CLASSES)
    for name, mask in masks.items():
        delta = labels[~mask].value_counts(normalize=True).reindex(CLASSES) - shares
        print(name, int(mask.sum()), keys.group[mask].nunique(), ids[mask].nunique(),
              labels[mask].value_counts().reindex(CLASSES, fill_value=0).tolist(),
              (100 * delta).round(4).tolist())


if __name__ == "__main__":
    raw, keys, flags, base, train = audit()
    print("Snapshot")
    ids, mixed = summarize(base, raw.type)
    policies(raw.type, keys, flags, ids, mixed)
    labels = raw.type.loc[train]
    for stage, frame, seconds in experiment(raw, keys, train):
        print(stage, round(seconds, 3))
        ids, mixed = summarize(frame, labels)
        if stage == "18":
            policies(labels, keys.loc[train], flags.loc[train], ids, mixed)
        for precision, values in [("6 decimals", frame.round(6)), ("float32", frame.astype("float32"))]:
            _, counts, mask, errors = collisions(values, labels)
            print(precision, len(counts), int(mask.sum()), int(counts[mask].sum().sum()), errors)
