"""Extract features from URL text without contacting the host."""

import argparse
import csv
import re
from ipaddress import ip_address
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import SplitResult, quote, unquote, urlsplit

CLASSES = ("benign", "defacement", "phishing", "malware")
WORKING_SAMPLE_PATH = Path("data/processed/malicious_urls_40k_difficulty_weighted.csv")
COLUMNS = ["url", "type"]
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")
SPACE = re.compile(r"\s")
INVALID_HOST = re.compile(r"[\\\s\x00-\x1f\x7f-\x9f]")
FEATURE_SCHEMA_VERSION = 2
_COUNT_SYMBOLS = (
    ("dot_count", "."), ("hyphen_count", "-"), ("slash_count", "/"),
    ("at_count", "@"), ("question_mark_count", "?"), ("equals_count", "="),
    ("percent_count", "%"),
)
FEATURE_COLUMNS = (
    "url_length", "hostname_length", "path_length", "query_length", "digit_count",
    "digit_ratio", *(name for name, symbol in _COUNT_SYMBOLS), "path_depth",
    "hostname_label_count", "host_is_ip", "host_has_punycode", "has_nonstandard_port",
)


def without_web_prefix(url: str) -> str:
    """Return URL text without a leading HTTP(S) scheme or network-path prefix."""
    return re.sub(r"^(?:https?:)?//", "", url, count=1, flags=re.IGNORECASE)


def _address_text(url: str) -> str:
    """Prepare the same encoded text for lengths, counts and parsing."""
    text = url.strip()
    if CONTROL.search(text):
        return ""
    return without_web_prefix(SPACE.sub(lambda match: quote(match[0], safe=""), text))


def _split_address_text(address: str, original: str) -> SplitResult | None:
    if (re.match(r"(?i)^(?:mailto|tel|data|urn|javascript):", original.strip())
            or re.match(r"(?i)^[a-z][a-z0-9+.-]*://", address)):
        return None
    try:
        # The leading // makes urlsplit read the first component as an authority.
        parts = urlsplit("//" + address)
        hostname = parts.hostname
        # Accessing port validates its syntax and range.
        _ = parts.port
    except ValueError:
        return None
    return parts if hostname and not INVALID_HOST.search(unquote(hostname)) else None


def _feature_address(url: str) -> tuple[str, SplitResult | None]:
    """Count the root slash for an omitted web path without changing the original parts."""
    address = _address_text(url)
    parts = _split_address_text(address, url) if address else None
    if parts and not parts.path:
        end = len(parts.netloc)
        address = address[:end] + "/" + address[end:]
    return address, parts


def extract_hostname(url: str) -> str | None:
    """Return the host of a web URL or bare address, or None for a missing host."""
    return getattr(_split_address_text(_address_text(url), url), "hostname", None)


def _valid_host(host: str | None) -> bool:
    if not host:
        return False
    name = unquote(host).removesuffix(".")
    return len(name) <= 253 and all(
        0 < len(label) <= 63 and not label.startswith("-") and not label.endswith("-")
        for label in name.split(".")
    )


def usable_url(url: str) -> bool:
    return _valid_host(extract_hostname(url))


def hostname_length(url: str) -> int | None:
    return len(host) if (host := extract_hostname(url)) is not None else None


def extract_path(url: str) -> str | None:
    """Return the encoded path, empty for an omitted path, or None for an unusable address."""
    return getattr(_split_address_text(_address_text(url), url), "path", None)


def path_length(url: str) -> int | None:
    return len(path) if (path := extract_path(url)) is not None else None


def extract_query(url: str) -> str | None:
    """Return the encoded query, empty if absent, or None for an unusable address."""
    return getattr(_split_address_text(_address_text(url), url), "query", None)


def query_length(url: str) -> int | None:
    return len(query) if (query := extract_query(url)) is not None else None


def extract_features(url: str, *, validate_host: bool = False) -> dict[str, int | float | None]:
    """Use stricter host validation for incoming scans, preserving historical exports."""
    address, parts = _feature_address(url)
    row = dict.fromkeys(FEATURE_COLUMNS)
    if not address or (validate_host and (not parts or not _valid_host(parts.hostname))):
        return row

    digits = sum("0" <= char <= "9" for char in address)
    row.update(url_length=len(address), digit_count=digits, digit_ratio=digits / len(address))
    for name, symbol in _COUNT_SYMBOLS:
        row[name] = address.count(symbol)

    if parts is None:
        return row
    host = parts.hostname
    try:
        ip_address(host)
        is_ip = True
    except ValueError:
        is_ip = False
    labels = [label for label in host.split(".") if label]
    row.update(
        hostname_length=len(host), path_length=len(parts.path or "/"), query_length=len(parts.query),
        path_depth=sum(bool(segment) for segment in parts.path.split("/")),
        hostname_label_count=0 if is_ip else len(labels), host_is_ip=int(is_ip),
        host_has_punycode=int(any(label.startswith("xn--") for label in labels)),
        has_nonstandard_port=int(parts.port not in (None, 80, 443)),
    )
    return row


def export_features(source: Path, output: Path) -> int:
    """Write unscaled features in source order, replacing the output after a complete run."""
    if source.resolve() == output.resolve():
        raise ValueError("Choose an output path different from the source CSV.")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != COLUMNS:
            raise ValueError("Expected a cleaned CSV with header url,type.")
        output.parent.mkdir(parents=True, exist_ok=True)
        # Stage beside the output so Windows inherits the project directory's access rules.
        target = NamedTemporaryFile(mode="w", dir=output.parent, suffix=".tmp",
                                    encoding="utf-8-sig", newline="", delete=False)
        staged = Path(target.name)
        count = 0
        try:
            with target:
                writer = csv.DictWriter(target, fieldnames=("url", *FEATURE_COLUMNS, "type"), lineterminator="\n")
                writer.writeheader()
                for record in reader:
                    if len(record) != 2 or not record[0].strip() or record[1] not in CLASSES:
                        raise ValueError(f"Expected a URL and known label at line {reader.line_num}.")
                    url, label = record
                    writer.writerow({"url": url, **extract_features(url), "type": label})
                    count += 1
            if count == 0:
                raise ValueError("The source CSV contains no data rows.")
            staged.replace(output)
        finally:
            staged.unlink(missing_ok=True)
    return count


# Keep the existing Python entry point on the same export path as the CLI.
export_feature_csv = export_features


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export URL features from a cleaned, labeled CSV.")
    parser.add_argument("--input", type=Path, default=WORKING_SAMPLE_PATH)
    parser.add_argument("--output", type=Path, help="Defaults to <input_stem>_features.csv beside the input.")
    args = parser.parse_args()
    destination = args.output or args.input.with_name(args.input.stem + "_features.csv")
    print(f"Exported {export_features(args.input, destination)} rows to {destination}")
