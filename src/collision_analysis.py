"""Shared offline URL feature, quality and collision checks."""

from collections import Counter
from math import fsum, log2
import re
from urllib.parse import urlsplit

import numpy as np
import pandas as pd

from src.evaluation import comparison_keys, development_splits, domain_host, registrable_domains
from src.feature_extractor import (
    CLASSES, CONTROL, FEATURE_COLUMNS, WORKING_SAMPLE_PATH, _address_text,
    _split_address_text, extract_features, extract_hostname, usable_url,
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
        for group in GROUPS:
            if set(columns).intersection(GROUPS[group]):
                frame[list(GROUPS[group])] = [candidates(u, d, group) for u, d in zip(urls, domains)]
        if set(columns).intersection(COMPOSITION):
            frame[COMPOSITION] = list(map(composition, domains))
    return frame[columns]


def homepage_mask(urls):
    """Bare or root path with no query or fragment, as in Phase 3."""
    address = urls.str.replace(r"(?i)^(?:https?:)?//", "", regex=True)
    return address.str.fullmatch(r"[^/?#]+/?")


def development_data(source=WORKING_SAMPLE_PATH):
    raw = pd.read_csv(source, keep_default_na=False)
    data = pd.read_csv(source.with_name(source.stem + "_features.csv"),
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
    return dev, eligible, folds, keys.loc[train]
