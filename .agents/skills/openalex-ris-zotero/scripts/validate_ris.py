#!/usr/bin/env python3
"""Validate RIS structure and emit a safe import preview."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


TAG_RE = re.compile(r"^([A-Z0-9]{2}) {2}- ?(.*)$")
LINK_TAGS = {"L1", "L2", "L3", "L4"}


def read_text(path: Path) -> tuple[str, str]:
    data = path.read_bytes()
    if not data:
        raise ValueError("RIS file is empty")
    for encoding in ("utf-8-sig", "utf-8", "gb18030", "cp1252"):
        try:
            return data.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise ValueError("RIS file encoding could not be decoded safely")


def parse_ris(text: str) -> tuple[list[dict[str, list[str]]], list[str], list[str]]:
    records: list[dict[str, list[str]]] = []
    errors: list[str] = []
    warnings: list[str] = []
    current: dict[str, list[str]] | None = None
    last_tag: str | None = None

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.rstrip("\r\n")
        if not line.strip():
            continue

        match = TAG_RE.match(line)
        if not match:
            if current is not None and last_tag is not None and line[:1].isspace():
                current[last_tag][-1] += " " + line.strip()
            else:
                warnings.append(f"line {line_no}: unrecognized RIS line")
            continue

        tag, value = match.groups()
        if tag == "TY":
            if current is not None:
                errors.append(f"line {line_no}: nested TY before previous ER")
            current = {"TY": [value.strip()]}
            last_tag = "TY"
            continue

        if current is None:
            warnings.append(f"line {line_no}: tag {tag} outside a record")
            continue

        if tag == "ER":
            current.setdefault("ER", [value.strip()])
            records.append(current)
            current = None
            last_tag = None
            continue

        current.setdefault(tag, []).append(value.strip())
        last_tag = tag

    if current is not None:
        errors.append("final record is missing ER")
    if not records:
        errors.append("no complete TY ... ER records found")

    return records, errors, warnings


def first_value(record: dict[str, list[str]], *tags: str) -> str | None:
    for tag in tags:
        values = record.get(tag)
        if values and values[0].strip():
            return values[0].strip()
    return None


def build_report(path: Path) -> dict[str, object]:
    text, encoding = read_text(path)
    records, errors, warnings = parse_ris(text)
    preview: list[dict[str, object]] = []

    for index, record in enumerate(records, start=1):
        title = first_value(record, "TI", "T1", "CT", "BT")
        doi = first_value(record, "DO")
        links = [
            {"tag": tag, "value": value}
            for tag in sorted(LINK_TAGS)
            for value in record.get(tag, [])
            if value.strip()
        ]
        if not title:
            warnings.append(f"record {index}: no title field (TI/T1/CT/BT)")
        if links:
            warnings.append(f"record {index}: contains L1-L4 link/attachment fields")
        preview.append(
            {
                "record": index,
                "type": first_value(record, "TY"),
                "title": title,
                "doi": doi,
                "links_or_attachments": links,
            }
        )

    return {
        "path": str(path.resolve()),
        "encoding": encoding,
        "record_count": len(records),
        "records": preview,
        "errors": errors,
        "warnings": warnings,
        "valid": not errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ris_file", type=Path, help="Path to the downloaded RIS file")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text")
    args = parser.parse_args()

    try:
        if not args.ris_file.is_file():
            raise ValueError(f"RIS file not found: {args.ris_file}")
        report = build_report(args.ris_file)
    except (OSError, ValueError) as exc:
        report = {
            "path": str(args.ris_file),
            "record_count": 0,
            "records": [],
            "errors": [str(exc)],
            "warnings": [],
            "valid": False,
        }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"RIS: {report['path']}")
        print(f"Records: {report['record_count']}")
        for record in report["records"]:
            print(f"[{record['record']}] {record['title'] or '(no title)'}")
            if record["doi"]:
                print(f"    DOI: {record['doi']}")
        for warning in report["warnings"]:
            print(f"WARNING: {warning}")
        for error in report["errors"]:
            print(f"ERROR: {error}")

    if report["errors"]:
        return 1
    if report["warnings"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
