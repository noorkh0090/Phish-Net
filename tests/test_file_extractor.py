import unittest

import pymupdf

from src.feature_extractor import usable_url
from src.model_runtime import predict_ensemble_urls, predict_urls, url_feature_frame
from src.file_extractor import (
    extract_urls_from_csv,
    extract_urls_from_pdf,
    extract_urls_from_text,
)


class FileExtractorTests(unittest.TestCase):
    def test_text_extraction(self):
        results = extract_urls_from_text(
            "Visit https://example.test/a?x=1 and example.org/login.",
            "page 1",
        )
        self.assertEqual([item.url for item in results], [
            "https://example.test/a?x=1",
            "example.org/login",
        ])
        self.assertTrue(all(item.source == "page 1" for item in results))

    def test_text_extraction_preserves_query_without_path(self):
        results = extract_urls_from_text(
            "https://example.org?id=42 and example.net/search?q=phish#results",
        )
        self.assertEqual(
            [item.url for item in results],
            [
                "https://example.org?id=42",
                "example.net/search?q=phish#results",
            ],
        )

    def test_csv_column_selection_and_rows(self):
        content = b"url,notes\nhttps://example.test/login,ok\nexample.org/a,bad\n"
        columns, results = extract_urls_from_csv(content, "url")
        self.assertEqual(columns, ["url", "notes"])
        self.assertEqual([item.source for item in results], ["row 2", "row 3"])
        with self.assertRaises(ValueError):
            extract_urls_from_csv(content, "missing")

    def test_pdf_text_and_annotation_sources(self):
        document = pymupdf.open()
        page = document.new_page()
        page.insert_text((72, 72), "Open https://example.test/report")
        page.insert_link({
            "from": pymupdf.Rect(72, 100, 180, 112),
            "kind": pymupdf.LINK_URI,
            "uri": "https://linked.test/path",
        })
        pdf = document.tobytes()
        document.close()

        results = extract_urls_from_pdf(pdf)
        self.assertEqual(
            [(item.url, item.source) for item in results],
            [
                ("https://example.test/report", "page 1"),
                ("https://linked.test/path", "page 1 annotation"),
            ],
        )

    def test_empty_and_encrypted_pdf(self):
        document = pymupdf.open()
        document.new_page()
        pdf = document.tobytes()
        document.close()
        self.assertEqual(extract_urls_from_pdf(pdf), [])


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
