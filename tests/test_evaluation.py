import shutil
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluation import (
    PSL, comparison_keys, development_splits, domain_host, overlap, registrable_domains, url_keys,
)
from src.feature_extractor import FEATURE_COLUMNS


class IdentityTests(unittest.TestCase):
    def test_scheme_and_root(self):
        text = "HTTPS://EXAMPLE.org"
        exact, identity, address, host = url_keys(text)
        self.assertEqual(exact, text)
        self.assertEqual(identity, "https://example.org/")
        self.assertEqual(host, "example.org")
        for prefix in ("http://", "//", ""):
            other = url_keys(prefix + "example.org/")
            self.assertNotEqual(identity, other[1])
            self.assertEqual(address, other[2])

    def test_preserve_resource_components(self):
        for left, right in [("/A", "/a"), ("/a", "/a/"), ("/%2F", "//"),
                            ("?a=1&b=2", "?b=2&a=1"), ("?A", "?a"), ("?", ""),
                            ("#a", "#b"), (":443/", "/"), ("/%41", "/A")]:
            self.assertNotEqual(url_keys("example.org" + left)[2], url_keys("example.org" + right)[2])
        self.assertNotEqual(url_keys("User@example.org")[2], url_keys("user@example.org")[2])

    def test_ambiguous_and_ip_hosts(self):
        for name in ("localhost", "a..org", "-a.org", "a_.org", "999.0.0.1",
                     "127.1", "a%20b.org", "é.org", None):
            self.assertIsNone(domain_host(name))
        self.assertEqual(domain_host("EXAMPLE.org."), "example.org")
        self.assertEqual(domain_host(url_keys("https://[2001:0db8::1]/")[3]), "2001:db8::1")
        self.assertEqual(domain_host("192.0.2.1"), "192.0.2.1")
        self.assertIsNone(url_keys("http://a.org:99999/")[3])

    @unittest.skipUnless(Path(PSL).is_file() or shutil.which(PSL), "Offline libpsl CLI unavailable")
    def test_real_psl_private_suffix_exception_and_fallbacks(self):
        urls = ["a.example.co.uk", "example.co.uk/", "a.github.io", "b.github.io",
                "www.city.kawasaki.jp", "192.0.2.1", "x..org", "bad..com", "co.uk"]
        features = pd.DataFrame(0, index=range(len(urls)), columns=FEATURE_COLUMNS)
        keys = comparison_keys(urls, features)
        self.assertEqual(keys.group.tolist(), ["example.co.uk", "example.co.uk", "a.github.io",
                         "b.github.io", "city.kawasaki.jp", "192.0.2.1", "<ambiguous>",
                         "<ambiguous>", "co.uk"])
        self.assertTrue(keys.domain.iloc[5:].isna().all())

    def test_missing_psl_fails_closed(self):
        with self.assertRaises(FileNotFoundError):
            registrable_domains(["example.org"], "phish-net-missing-psl-tool")


class SplitTests(unittest.TestCase):
    def test_shared_groups_are_not_row_counts(self):
        keys = pd.DataFrame({"host": ["a", None, "a", "a", "b", None]})
        row = overlap(keys, [0, 1], [2, 3, 4, 5], [0, 1, 0, 2, 3, 1]).loc["host"]
        self.assertEqual(row.tolist(), [1, 2, 50, 1, 0, 1, 0])

    def test_reproducible_partitions_and_global_fold_indices(self):
        y = np.tile(np.arange(4), 40)
        groups = np.repeat(np.arange(40), 4)
        for mode in (None, groups):
            (train, test), folds = development_splits(y, mode)
            outer2, folds2 = development_splits(y, mode)
            self.assertEqual(len(folds), 5)
            self.assertEqual(len(test), 48)
            np.testing.assert_array_equal(np.sort(np.r_[train, test]), np.arange(len(y)))
            np.testing.assert_array_equal(np.sort(np.concatenate([b for _, b in folds])), np.sort(train))
            for (a, b), (c, d) in zip([(train, test), *folds], [outer2, *folds2], strict=True):
                np.testing.assert_array_equal(a, c)
                np.testing.assert_array_equal(b, d)
                self.assertFalse(set(a) & set(b))
                self.assertEqual(set(y[a]), set(y))
                self.assertEqual(set(y[b]), set(y))
                if mode is not None:
                    self.assertFalse(set(groups[a]) & set(groups[b]))

    def test_insufficient_or_missing_groups(self):
        y = np.repeat([0, 1], 12)
        for groups in (np.repeat([1, 2], 12), [None] * 24, [1, 2]):
            with self.assertRaises(ValueError):
                development_splits(y, groups)
        with self.assertRaises(ValueError):
            development_splits([0] * 20 + [1] * 3)
