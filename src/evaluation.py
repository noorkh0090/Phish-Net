"""Read-only development splits and contamination diagnostics. Never fetch URLs."""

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

from src.feature_extractor import CLASSES, FEATURE_COLUMNS, WORKING_SAMPLE_PATH, extract_hostname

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


def diagnostics():
    source = Path(__file__).resolve().parents[1] / WORKING_SAMPLE_PATH
    raw = pd.read_csv(source, keep_default_na=False)
    data = pd.read_csv(source.with_name(source.stem + "_features.csv"), keep_default_na=False)
    if not raw.equals(data[["url", "type"]]) or set(raw.type) != set(CLASSES):
        raise ValueError("Expected aligned project CSVs and four classes.")
    y = pd.Categorical(raw.type, categories=CLASSES).codes
    keys = comparison_keys(raw.url, data)
    print("Missing keys", keys.isna().sum().to_dict())
    print("Largest group sizes", keys.group.value_counts().head().tolist())
    for groups in (None, keys.group):
        print("Historical" if groups is None else "Grouped")
        (train, test), folds = development_splits(y, groups)
        for name, idx in [("train", train), ("test", test), *enumerate(b for _, b in folds)]:
            counts = np.bincount(y[idx])
            reference = y if isinstance(name, str) else y[train]
            delta = 100 * (counts / len(idx) - np.bincount(reference) / len(reference))
            sizes = keys.group.iloc[idx].value_counts()
            print(name, len(idx), round(100 * len(idx) / len(reference), 2), len(sizes),
                  sizes.max(), counts, delta.round(2))
        for a, b in [(train, test), *folds]:
            table = overlap(keys, a, b, y)
            if groups is not None and table.drop(index="vector").shared.any():
                raise AssertionError("Address, host or domain crosses grouped split.")
            print(table if groups is None else table.loc[["vector"]])


if __name__ == "__main__":
    diagnostics()
