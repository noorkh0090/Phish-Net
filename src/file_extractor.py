"""Extract inert URL text from CSV, text and PDF inputs."""

import csv
import io
import re
from dataclasses import dataclass

import pymupdf


@dataclass(frozen=True)
class ExtractedURL:
    url: str
    source: str


URL_PATTERN = re.compile(
    r'(?i)(?<![\w.@-])(?:(?:https?:|ftp:)?//[^\s<>"]+|'
    r'(?:[^\s<>"/?#@()]+@)?(?:localhost|\[[0-9a-f:.]+\]|'
    r'[a-z0-9_-][a-z0-9._-]*\.(?:[a-z]{2,63}|[0-9]{1,3})\.?)'
    r'(?=$|[\s<>",;:!?)\]/#])(?::[^\s<>"/?#]*)?(?:[/?#][^\s<>"]*)?)'
)


def _clean_url(value: str) -> str:
    excess = {")": value.count(")") - value.count("("), "]": value.count("]") - value.count("[")}
    end = len(value)
    while end and excess.get(value[end - 1], 0) > 0:
        excess[value[end - 1]] -= 1
        end -= 1
    return value[:end]


def extract_urls_from_text(text: str, source: str = "text") -> list[ExtractedURL]:
    """Find URL-like values in text and retain their source label."""
    results = []
    text = text or ""
    standalone = text.strip()
    for match in URL_PATTERN.finditer(text):
        url = match[0] if standalone == match[0] else _clean_url(match[0].removesuffix("."))
        if url:
            results.append(ExtractedURL(url, source))
    return deduplicate(results)


def deduplicate(results: list[ExtractedURL]) -> list[ExtractedURL]:
    """Preserve source information while removing repeated URL/source pairs."""
    return list(dict.fromkeys(results))


def extract_urls_from_csv(content: bytes, url_column: str) -> tuple[list[str], list[ExtractedURL]]:
    """Read a CSV, validate its URL column and return columns plus extracted URLs."""
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    if reader.fieldnames is None:
        raise ValueError("The CSV has no header row.")
    if url_column not in reader.fieldnames:
        raise ValueError(f"Column '{url_column}' was not found in the CSV.")
    values = ((row.get(url_column) or "").strip() for row in reader)
    return reader.fieldnames, [ExtractedURL(url, f"row {i}") for i, url in enumerate(values, 2) if url]


def extract_urls_from_pdf(content: bytes) -> list[ExtractedURL]:
    """Extract PDF page text and link annotations, with page traceability."""
    results = []
    with pymupdf.open(stream=content, filetype="pdf") as document:
        if document.is_encrypted:
            raise ValueError("The PDF is encrypted and cannot be read.")
        for page_number, page in enumerate(document, start=1):
            source = f"page {page_number}"
            results.extend(extract_urls_from_text(page.get_text("text"), source))
            results.extend(ExtractedURL(link["uri"], f"{source} annotation")
                           for link in page.get_links() if link.get("uri"))
    return deduplicate(results)
