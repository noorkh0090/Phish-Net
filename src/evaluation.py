"""Read-only development splits and contamination diagnostics. Never fetch URLs."""

from collections import Counter
from math import fsum, log2
from urllib.parse import urlsplit
from ipaddress import ip_address
from pathlib import Path
import re
import os
from functools import lru_cache
import shutil
import subprocess

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold, StratifiedKFold, train_test_split

from src.feature_extractor import (
    CLASSES, CONTROL, FEATURE_COLUMNS, WORKING_SAMPLE_PATH, _address_text,
    _split_address_text, extract_features, extract_hostname, usable_url,
)

SEED = 42
PSL_SHA1 = "d60ac92ab2057010278034ae502fe2b3d50f8068"
PSL = os.getenv("PHISHNET_PSL") or shutil.which("psl") or "psl"
if PSL == "psl" and os.name == "nt" and shutil.which("git"):
    PSL = str(Path(shutil.which("git")).parent.parent / "ucrt64/bin/psl.exe")


@lru_cache
def verify_psl(executable):
    info = subprocess.check_output([executable, "--print-info"])
    if PSL_SHA1.encode() not in info:
        raise ValueError("Offline PSL fingerprint differs from the Phase 1 snapshot.")


def url_keys(url):
    """Return exact text, conservative identity, scheme-free key and parsed host."""
    host = extract_hostname(url)
    if not host:
        return url, url, url, None
    prefix = re.match(r"(?i)^(?:https?:)?//", url.strip())
    scheme = prefix[0].lower() if prefix else ""
    address = url.strip()[len(scheme):]
    authority = re.split(r"[/#?]", address, maxsplit=1)[0]
    user, sep, server = authority.rpartition("@")
    tail = address[len(authority):]
    if not tail.startswith("/"):
        tail = "/" + tail
    key = user + sep + (server if "%" in server else server.lower()) + tail
    return url, scheme + key, key, host


def domain_host(host):
    """Canonical IP or ASCII DNS name. Ambiguous names remain unassigned."""
    if not isinstance(host, str) or not host or "%" in host:
        return None
    name = host.removesuffix(".").lower()
    try:
        return str(ip_address(name))
    except ValueError:
        pass
    if not name.isascii() or len(name) > 253 or "." not in name:
        return None
    if re.fullmatch(r"(?:0x[0-9a-f]+|[0-9]+)", name.rsplit(".", 1)[1]):
        return None
    if all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
           for label in name.split(".")):
        return name
    return None


def registrable_domains(hosts, executable=PSL):
    """Batch trusted libpsl CLI lookup, including private suffixes. No network."""
    names = sorted({h for h in map(domain_host, hosts)
                    if h and ":" not in h and not h.replace(".", "").isdigit()})
    if not names:
        return {}
    verify_psl(executable)
    result = subprocess.run(
        [executable, "--use-builtin-data", "--batch", "--print-reg-domain"],
        input="\n".join(names) + "\n", encoding="ascii", capture_output=True, check=True,
    )
    return {h: d for h, d in zip(names, result.stdout.splitlines(), strict=True)
            if d != "(null)"}


def comparison_keys(urls, features, executable=PSL):
    keys = pd.DataFrame(map(url_keys, urls), columns=["exact", "normalized", "address", "host"])
    hosts = keys.host.map(domain_host)
    keys["domain"] = hosts.map(registrable_domains(hosts, executable))
    keys["vector"] = features.groupby(list(FEATURE_COLUMNS), dropna=False, sort=False).ngroup().to_numpy()
    # Keep malformed hosts together. IPs and suffix-only hosts use their own names.
    keys["group"] = keys.domain.fillna(hosts).fillna("<ambiguous>")
    return keys


def overlap(keys, fit, evaluation, y):
    """Shared distinct values, affected evaluation rows and counts by encoded class."""
    rows = {}
    for name, values in keys.items():
        right = values.iloc[evaluation]
        shared = right.isin(values.iloc[fit].dropna())
        counts = np.bincount(np.asarray(y)[evaluation][shared.to_numpy()], minlength=len(CLASSES))
        rows[name] = [right[shared].nunique(), shared.sum(), round(100 * shared.mean(), 2), *counts]
    return pd.DataFrame.from_dict(rows, orient="index", columns=["shared", "rows", "%", *CLASSES])


def development_splits(y, groups=None):
    """Return global positional indices for outer and five inner splits."""
    y = np.asarray(y)
    rows = np.arange(len(y))
    if y.ndim != 1 or pd.isna(y).any() or len(np.unique(y)) < 2:
        raise ValueError("Need at least two classes and complete labels.")
    labels, codes, counts = np.unique(y, return_inverse=True, return_counts=True)
    if counts.min() < 6:
        raise ValueError("Need at least six rows per class.")
    if groups is None:
        train, test = train_test_split(rows, test_size=.30, random_state=SEED, stratify=y)
        cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
        inner = cv.split(train, y[train])
    else:
        groups = np.asarray(groups)
        if groups.shape != y.shape or pd.isna(groups).any():
            raise ValueError("Every row needs a group.")
        groups = np.unique(groups, return_inverse=True)[1]
        if any(len(np.unique(groups[y == c])) < 6 for c in labels):
            raise ValueError("Need six distinct groups per class for holdout plus five folds.")
        candidates = GroupShuffleSplit(n_splits=64, test_size=.30, random_state=SEED)
        best = np.inf
        for a, b in candidates.split(rows, y, groups):
            shares = np.bincount(codes[b], minlength=len(labels)) / counts
            error = max(abs(shares - .30))
            if error < best and shares.min() > 0 and all(
                len(np.unique(groups[a][y[a] == c])) >= 5 for c in labels
            ):
                best, train, test = error, a, b
        if not np.isfinite(best):
            raise ValueError("No candidate retained class coverage for holdout and folds.")
        cv = StratifiedGroupKFold(5, shuffle=True, random_state=SEED)
        inner = cv.split(train, y[train], groups[train])
    folds = [(train[a], train[b]) for a, b in inner]
    for a, b in [(train, test), *folds]:
        if any(len(np.unique(y[i])) != len(labels) for i in (a, b)):
            raise ValueError("Split lacks a class. Review group support and size imbalance.")
        if groups is not None and np.intersect1d(groups[a], groups[b]).size:
            raise AssertionError("Group crosses a partition.")
    return (train, test), folds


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
