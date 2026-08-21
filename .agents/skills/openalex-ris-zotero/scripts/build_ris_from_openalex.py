#!/usr/bin/env python3
"""Build a verified RIS file from DOI-bearing OpenAlex search results."""

from __future__ import annotations

import argparse
import difflib
import html
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


CROSSREF_WORKS_URL = "https://api.crossref.org/works/"
CROSSREF_SEARCH_URL = "https://api.crossref.org/works"
USER_AGENT = (
    "openalex-ris-zotero-skill/1.0 "
    "(+https://github.com/szfj-hub/openalex-ris-zotero-skill)"
)
TYPE_MAP = {
    "book": "BOOK",
    "book-chapter": "CHAP",
    "book-part": "CHAP",
    "dataset": "DATA",
    "dissertation": "THES",
    "edited-book": "EDBOOK",
    "journal-article": "JOUR",
    "monograph": "BOOK",
    "posted-content": "UNPB",
    "proceedings": "CONF",
    "proceedings-article": "CPAPER",
    "reference-book": "BOOK",
    "reference-entry": "CHAP",
    "report": "RPRT",
}


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    text = html.unescape(str(value))
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_doi(value: Any) -> str:
    doi = clean_text(value)
    doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
    doi = re.sub(r"^doi:\s*", "", doi, flags=re.IGNORECASE)
    return doi.strip()


def normalized_title(value: Any) -> str:
    text = clean_text(value).casefold()
    text = re.sub(r"[^\w]+", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def titles_match(openalex_title: str, crossref_title: str) -> bool:
    left = normalized_title(openalex_title)
    right = normalized_title(crossref_title)
    if not left or not right:
        return False
    if left == right:
        return True
    return difflib.SequenceMatcher(None, left, right).ratio() >= 0.94


def first_text(message: dict[str, Any], field: str) -> str:
    value = message.get(field)
    if isinstance(value, list):
        return clean_text(value[0]) if value else ""
    return clean_text(value)


def publication_year(message: dict[str, Any]) -> str:
    for field in ("issued", "published-print", "published-online", "created"):
        date = message.get(field)
        if not isinstance(date, dict):
            continue
        parts = date.get("date-parts")
        if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
            year = parts[0][0]
            if isinstance(year, int) or str(year).isdigit():
                return str(year)
    return ""


def fetch_json(url: str, label: str, timeout: float, retries: int) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )

    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError(f"Crossref returned no JSON object for {label}")
            return payload
        except urllib.error.HTTPError as exc:
            retryable = exc.code == 429 or 500 <= exc.code <= 599
            if not retryable or attempt >= retries:
                raise ValueError(f"Crossref HTTP {exc.code} for {label}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt >= retries:
                raise ValueError(f"Crossref request failed for {label}: {exc}") from exc
        time.sleep(min(2**attempt, 4))

    raise AssertionError("unreachable")


def fetch_crossref(doi: str, timeout: float, retries: int) -> dict[str, Any]:
    encoded_doi = urllib.parse.quote(doi, safe="/")
    payload = fetch_json(
        CROSSREF_WORKS_URL + encoded_doi,
        f"DOI {doi}",
        timeout,
        retries,
    )
    message = payload.get("message")
    if not isinstance(message, dict):
        raise ValueError(f"Crossref returned no metadata object for DOI {doi}")
    return message


def search_crossref_by_title(
    openalex_record: dict[str, Any], timeout: float, retries: int
) -> dict[str, Any]:
    expected_title = clean_text(openalex_record.get("display_name") or openalex_record.get("title"))
    expected_year = openalex_record.get("publication_year")
    query = urllib.parse.urlencode({"query.bibliographic": expected_title, "rows": 5})
    payload = fetch_json(
        f"{CROSSREF_SEARCH_URL}?{query}",
        f"title {expected_title!r}",
        timeout,
        retries,
    )
    message = payload.get("message")
    items = message.get("items") if isinstance(message, dict) else None
    if not isinstance(items, list):
        raise ValueError(f"Crossref returned no candidate list for title {expected_title!r}")

    candidates = [
        item
        for item in items
        if isinstance(item, dict)
        and normalize_doi(item.get("DOI"))
        and titles_match(expected_title, first_text(item, "title"))
    ]
    exact = [
        item
        for item in candidates
        if normalized_title(first_text(item, "title")) == normalized_title(expected_title)
    ]
    if exact:
        candidates = exact

    if expected_year:
        same_year = [item for item in candidates if publication_year(item) == str(expected_year)]
        if same_year:
            candidates = same_year

    if len(candidates) != 1:
        raise ValueError(
            f"Crossref title lookup was ambiguous for {expected_title!r}: "
            f"expected exactly one verified match, found {len(candidates)}"
        )
    return candidates[0]


def add_field(lines: list[str], tag: str, value: Any) -> None:
    text = clean_text(value)
    if text:
        lines.append(f"{tag}  - {text}")


def build_ris_record(
    openalex_record: dict[str, Any], crossref: dict[str, Any]
) -> tuple[str, dict[str, str]]:
    expected_title = clean_text(openalex_record.get("display_name") or openalex_record.get("title"))
    expected_doi = normalize_doi(openalex_record.get("doi"))
    actual_title = first_text(crossref, "title")
    actual_doi = normalize_doi(crossref.get("DOI"))

    if actual_doi.casefold() != expected_doi.casefold():
        raise ValueError(
            f"DOI mismatch: OpenAlex has {expected_doi}, Crossref returned {actual_doi or '(none)'}"
        )
    if not titles_match(expected_title, actual_title):
        raise ValueError(
            "title mismatch for DOI "
            f"{expected_doi}: OpenAlex={expected_title!r}, Crossref={actual_title!r}"
        )

    ris_type = TYPE_MAP.get(clean_text(crossref.get("type")), "GEN")
    lines = [f"TY  - {ris_type}"]

    for author in crossref.get("author") or []:
        if not isinstance(author, dict):
            continue
        family = clean_text(author.get("family"))
        given = clean_text(author.get("given"))
        add_field(lines, "AU", ", ".join(part for part in (family, given) if part))

    add_field(lines, "TI", actual_title)
    add_field(lines, "JO", first_text(crossref, "container-title"))
    add_field(lines, "JA", first_text(crossref, "short-container-title"))
    add_field(lines, "PY", publication_year(crossref))
    add_field(lines, "VL", crossref.get("volume"))
    add_field(lines, "IS", crossref.get("issue"))

    page = clean_text(crossref.get("page"))
    if page:
        page_parts = re.split(r"\s*[-–—]\s*", page, maxsplit=1)
        add_field(lines, "SP", page_parts[0])
        if len(page_parts) == 2:
            add_field(lines, "EP", page_parts[1])

    for issn in crossref.get("ISSN") or []:
        add_field(lines, "SN", issn)
    add_field(lines, "PB", crossref.get("publisher"))
    add_field(lines, "DO", actual_doi)
    add_field(lines, "UR", f"https://doi.org/{actual_doi}")
    add_field(lines, "AN", openalex_record.get("id"))
    add_field(lines, "DB", "Crossref")
    lines.append("ER  -")

    report = {
        "title": actual_title,
        "doi": actual_doi,
        "openalex_url": clean_text(openalex_record.get("id")),
        "crossref_url": CROSSREF_WORKS_URL + urllib.parse.quote(actual_doi, safe="/"),
    }
    return "\n".join(lines), report


def load_openalex_results(path: Path, limit: int) -> tuple[list[dict[str, Any]], list[str]]:
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(payload, dict):
        results = payload.get("results")
    else:
        results = payload
    if not isinstance(results, list):
        raise ValueError("OpenAlex JSON must be a result list or an object containing 'results'")

    selected: list[dict[str, Any]] = []
    skipped: list[str] = []
    for raw in results:
        if not isinstance(raw, dict):
            continue
        title = clean_text(raw.get("display_name") or raw.get("title"))
        if not title:
            skipped.append("untitled OpenAlex record")
            continue
        selected.append(raw)
        if len(selected) >= limit:
            break

    if not selected:
        raise ValueError("no titled OpenAlex records were available for RIS generation")
    return selected, skipped


def write_atomic(path: Path, records: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    os.close(fd)
    temporary_path = Path(temporary)
    try:
        with temporary_path.open("w", encoding="utf-8-sig", newline="\r\n") as handle:
            handle.write("\n\n".join(records) + "\n")
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("openalex_json", type=Path, help="JSON emitted by the OpenAlex CLI")
    parser.add_argument("output_ris", type=Path, help="Destination .ris path")
    parser.add_argument("--limit", type=int, default=5, help="Maximum records to include (1-10)")
    parser.add_argument("--timeout", type=float, default=20.0, help="Per-request timeout in seconds")
    parser.add_argument("--retries", type=int, default=2, help="Retries for transient Crossref errors")
    args = parser.parse_args()

    report: dict[str, Any] = {
        "input": str(args.openalex_json.resolve()),
        "output": str(args.output_ris.resolve()),
        "record_count": 0,
        "records": [],
        "skipped": [],
        "errors": [],
        "valid": False,
    }

    try:
        if not 1 <= args.limit <= 10:
            raise ValueError("--limit must be between 1 and 10")
        if args.timeout <= 0:
            raise ValueError("--timeout must be positive")
        if args.retries < 0 or args.retries > 5:
            raise ValueError("--retries must be between 0 and 5")
        if not args.openalex_json.is_file():
            raise ValueError(f"OpenAlex JSON not found: {args.openalex_json}")
        if args.output_ris.suffix.casefold() != ".ris":
            raise ValueError("output path must use the .ris extension")

        selected, skipped = load_openalex_results(args.openalex_json, args.limit)
        ris_records: list[str] = []
        record_reports: list[dict[str, str]] = []
        for selected_record in selected:
            doi = normalize_doi(selected_record.get("doi"))
            resolution = "doi"
            if doi:
                crossref = fetch_crossref(doi, args.timeout, args.retries)
                resolved_record = selected_record
            else:
                crossref = search_crossref_by_title(selected_record, args.timeout, args.retries)
                resolved_record = dict(selected_record)
                resolved_record["doi"] = normalize_doi(crossref.get("DOI"))
                resolution = "crossref-title"
            ris_record, record_report = build_ris_record(resolved_record, crossref)
            record_report["resolution"] = resolution
            ris_records.append(ris_record)
            record_reports.append(record_report)

        write_atomic(args.output_ris, ris_records)
        report.update(
            {
                "record_count": len(ris_records),
                "records": record_reports,
                "skipped": skipped,
                "valid": True,
            }
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        report["errors"] = [str(exc)]

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
