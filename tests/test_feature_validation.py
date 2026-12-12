import unittest
from unittest.mock import patch

import pandas as pd
import pymupdf

from src.evaluation import verify_psl
from src.feature_extractor import usable_url
from src.feature_validation import BASE, COMPACT, COMPOSITION, composition, feature_frame
from src.file_extractor import extract_urls_from_csv, extract_urls_from_pdf, extract_urls_from_text
from src.model_runtime import predict_ensemble_urls, predict_urls, url_feature_frame


class InputTests(unittest.TestCase):
    def test_credential_and_query_parity(self):
        for url in ("https://user@example.org/a(b)",
                    "https://u:p%40ss@example.org:8443/A%2fb?q=(a)&x=1#part",
                    "https://[2001:db8::1]/a[2]", "example.org/Path!?"):
            csv = extract_urls_from_csv(f"url\n{url}\n".encode(), "url")[1]
            text = extract_urls_from_text(url)
            self.assertEqual([csv[0].url, text[0].url], [url, url])
            frame = url_feature_frame([url, text[0].url, csv[0].url])
            self.assertEqual(len(frame.drop_duplicates()), 1)

    def test_surrounding_prose(self):
        items = extract_urls_from_text("See (https://example.org/a(b)). Also example.org.")
        self.assertEqual([item.url for item in items], ["https://example.org/a(b)", "example.org"])

    def test_invalid_host_stays_invalid(self):
        for url in ("bad..example.org/x", "https://.bad.org", "bad%2e.example.org",
                    "-bad.org", "example-.org", "https://" + "a" * 64 + ".org"):
            self.assertFalse(usable_url(url))
        url = "https://a..example.org/?x=1"
        self.assertEqual(extract_urls_from_text(url)[0].url, url)
        self.assertEqual(predict_ensemble_urls(None, [url]), [None])
        self.assertTrue(all(result == [None] for result in predict_urls(None, [url]).values()))
        self.assertTrue(usable_url("example.org./a%zz"))
        self.assertTrue(usable_url("a_b.example.org/"))

    def test_pdf_keeps_annotation(self):
        url = "https://user@example.org/a(b)?a=%2F&b=2!"
        with pymupdf.open() as doc:
            page = doc.new_page()
            page.insert_link({"from": pymupdf.Rect(72, 100, 180, 112),
                              "kind": pymupdf.LINK_URI, "uri": url})
            self.assertEqual(extract_urls_from_pdf(doc.tobytes())[0].url, url)


class ExperimentalTests(unittest.TestCase):
    def test_composition(self):
        self.assertEqual(composition(None), (0, 0, 0, 0, 0))
        self.assertEqual(composition("abb-22.co.uk"), (1/3, 2, 2, 4/6, 2))

    @patch("src.evaluation.subprocess.check_output", return_value=b"unrecognized list")
    def test_snapshot_mismatch(self, _):
        with self.assertRaises(ValueError):
            verify_psl("test-mismatch")

    @patch("src.feature_validation.registrable_domains",
           return_value={"shop.example.co.uk": "example.co.uk"})
    def test_single_batch_parity(self, _):
        urls = pd.Series(["https://shop.example.co.uk/a", "192.0.2.1"], index=[4, 7])
        columns = BASE + COMPACT + COMPOSITION
        batch = feature_frame(urls, columns)
        for i in urls.index:
            pd.testing.assert_frame_equal(feature_frame(urls.loc[[i]], columns), batch.loc[[i]])
        self.assertEqual(batch.loc[4, "suffix_length"], 5)
        self.assertEqual(batch.loc[7, "domain_length"], 0)
