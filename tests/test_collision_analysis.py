import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.collision_analysis import GROUPS, candidates, collisions, entropy, experiment, quality_flags
from src.feature_extractor import FEATURE_COLUMNS, extract_features


class CandidateTests(unittest.TestCase):
    def test_empty_components_and_ip(self):
        self.assertEqual(entropy(""), 0)
        self.assertEqual(entropy("abab"), 1)
        for url in ("192.0.2.1", "https://[2001:db8::1]/"):
            a = candidates(url, None, "A")
            self.assertEqual(a[1:3], (0, 0))
            self.assertEqual(candidates(url, None, "B")[:4], (0, 0, 0, 0))
            self.assertTrue(all(0 <= value <= 1 for value in a[3:]))
        with self.assertRaises(ValueError):
            candidates("https://", None, "A")

    def test_host_path_query_and_encoding(self):
        url = "https://u@a2.example.co.uk/ab?x=%2520&n=1234&&"
        domain = "example.co.uk"
        a = candidates(url, domain, "A")
        self.assertAlmostEqual(a[0], entropy("a2.example.co.uk"))
        self.assertAlmostEqual(a[1], entropy("/ab"))
        self.assertAlmostEqual(a[2], entropy("x=%2520&n=1234&&"))
        self.assertEqual(a[4], 1 / len("a2.example.co.uk"))
        self.assertEqual(candidates(url, domain, "B"), (13, 1, 5, 2, 4))
        self.assertEqual(candidates(url, domain, "C"), (1, 1, 0, 1, 3))
        odd = r"example.org/a\b/%2F/%zz?mail=a@b"
        self.assertEqual(candidates(odd, "example.org", "C"), (1, 0, 1, 0, 0))
        self.assertEqual(extract_features(odd)["percent_count"] - 1, 1)

    def test_deterministic_root_variants(self):
        for group in GROUPS:
            values = candidates("example.org", "example.org", group)
            self.assertEqual(values, candidates("https://example.org/", "example.org", group))
            self.assertTrue(np.isfinite(values).all())
            self.assertGreaterEqual(min(values), 0)

    @patch("src.collision_analysis.registrable_domains", return_value={"example.org": "example.org"})
    def test_only_development_urls_no_labels_or_outer_rows(self, lookup):
        raw = pd.DataFrame({"url": ["example.org", "https://", "example.org/a"]})
        keys = pd.DataFrame({"host": ["example.org", None, "example.org"]})
        expected = pd.DataFrame(map(extract_features, raw.url.loc[[2, 0]]), index=[2, 0])
        for _, frame, _ in experiment(raw, keys, [2, 0]):
            pd.testing.assert_frame_equal(frame[list(FEATURE_COLUMNS)], expected)
            self.assertTrue(np.isfinite(frame).all().all())
        self.assertEqual(lookup.call_args.args[0].index.tolist(), [2, 0])
        self.assertEqual(frame.shape, (2, 33))


class CollisionTests(unittest.TestCase):
    def test_majority_oracle_and_tie(self):
        frame = pd.DataFrame({"x": [1, 1, 1, 2, 2, 3, 3]})
        labels = pd.Series(["benign", "phishing", "benign", "malware",
                            "defacement", "benign", "benign"])
        ids, counts, mixed, errors = collisions(frame, labels)
        self.assertEqual((len(counts), mixed.sum(), errors), (3, 2, 2))
        self.assertEqual(ids.isin(mixed.index[mixed]).sum(), 5)
        with self.assertRaises(ValueError):
            collisions(frame, labels[::-1])

    def test_exact_precision(self):
        frame = pd.DataFrame({"x": [0.1, 0.1 + 1e-10]})
        labels = pd.Series(["benign", "phishing"])
        self.assertEqual(collisions(frame, labels)[-1], 0)
        self.assertEqual(collisions(frame.round(6), labels)[-1], 1)

    def test_quality_flags(self):
        from src.evaluation import comparison_keys
        raw = pd.DataFrame({"url": ["a..org/%xx", "a.org:65536"], "type": ["benign", "unknown"]})
        base = pd.DataFrame(map(extract_features, raw.url))
        stored = base.copy()
        stored.loc[0, "digit_ratio"] = 2
        keys = comparison_keys(raw.url, stored)
        flags = quality_flags(raw, stored, keys, base)
        self.assertTrue(flags.loc[0, ["empty_label", "escape", "numeric", "mismatch"]].all())
        self.assertTrue(flags.loc[1, ["port_review", "parse", "unsupported"]].all())
