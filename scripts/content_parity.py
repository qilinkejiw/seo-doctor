#!/usr/bin/env python3
"""Compare a source content inventory with a destination inventory.

Supports CSV, JSON, or plain URL lists. The source and destination rows are
matched by row order, which is the common shape of a migration manifest.

Examples:
    python3 content_parity.py --source source.csv --destination dest.csv
    python3 content_parity.py --source audit.json --destination live.json --json
    python3 content_parity.py --source urls.txt --destination urls.txt
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import urllib.parse
from typing import Any


VERSION = "1.1.0"
SOURCE_KEYS = ("source_url", "url", "source", "old_url", "from_url", "original_url")
DEST_KEYS = ("destination_url", "new_url", "target_url", "final_url", "to_url", "url")
TITLE_KEYS = ("title", "page_title", "destination_title", "source_title")
STATUS_KEYS = ("status", "status_code", "http_status")
CANONICAL_KEYS = ("canonical", "canonical_url")


def safe_text(value: Any) -> str:
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(value))


def csv_safe(value: Any) -> str:
    text = safe_text("" if value is None else value)
    if text.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def norm_key(value: str) -> str:
    return value.strip().lower().replace(" ", "_").replace("-", "_")


def read_rows(path: str) -> list[dict[str, Any]]:
    if path.lower().endswith(".json"):
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, dict):
            data = data.get("rows") or data.get("items") or data.get("results") or []
        rows = []
        for item in data:
            if isinstance(item, str):
                rows.append({"url": item})
            elif isinstance(item, dict):
                rows.append({norm_key(str(k)): v for k, v in item.items()})
        return rows

    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        lines = [line.rstrip("\n") for line in handle if line.strip()]
    if not lines:
        return []
    first = lines[0]
    header = [norm_key(x) for x in next(csv.reader([first]))]
    known = set(SOURCE_KEYS + DEST_KEYS + TITLE_KEYS + STATUS_KEYS + CANONICAL_KEYS)
    if any(cell in known for cell in header) and ("," in first or len(header) == 1):
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = csv.DictReader(handle)
            return [{norm_key(k): v for k, v in row.items() if k is not None} for row in reader]
    return [{"url": line.strip()} for line in lines]


def pick(row: dict[str, Any], keys: tuple[str, ...], override: str | None = None) -> str:
    if override:
        return str(row.get(norm_key(override), "") or "").strip()
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            return str(value).strip()
    return ""


def url_key(value: str) -> str:
    if not value:
        return ""
    parts = urllib.parse.urlsplit(value.strip())
    path = parts.path or "/"
    if path != "/":
        path = path.rstrip("/")
    return urllib.parse.urlunsplit(
        (
            parts.scheme.lower(),
            parts.netloc.lower(),
            path,
            parts.query,
            "",
        )
    )


def add(finding: list[dict[str, str]], severity: str, code: str, message: str, evidence: str = "") -> None:
    finding.append(
        {"severity": severity, "code": code, "message": message, "evidence": evidence}
    )


def compare(
    source_rows: list[dict[str, Any]],
    dest_rows: list[dict[str, Any]],
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    findings: list[dict[str, str]] = []

    if args.expect_same_count and len(source_rows) != len(dest_rows):
        add(
            findings,
            "high",
            "count_mismatch",
            f"Source has {len(source_rows)} rows; destination has {len(dest_rows)}",
        )

    dest_urls: dict[str, list[int]] = {}
    dest_titles: dict[str, list[int]] = {}
    for index, dest in enumerate(dest_rows):
        dest_url = pick(dest, DEST_KEYS, args.destination_col)
        key = url_key(dest_url)
        if key:
            dest_urls.setdefault(key, []).append(index + 1)
        title = pick(dest, TITLE_KEYS, args.title_col)
        if title:
            dest_titles.setdefault(title.casefold(), []).append(index + 1)

    for position, source in enumerate(source_rows, start=1):
        source_url = pick(source, SOURCE_KEYS, args.source_col)
        dest = dest_rows[position - 1] if position <= len(dest_rows) else {}
        dest_url = pick(dest, DEST_KEYS, args.destination_col)
        title = pick(dest, TITLE_KEYS, args.title_col)
        status = pick(dest, STATUS_KEYS, args.status_col)
        canonical = pick(dest, CANONICAL_KEYS, args.canonical_col)
        row_findings: list[dict[str, str]] = []

        if not source_url:
            add(row_findings, "high", "missing_source_url", "Source row has no URL")
        if not dest_url:
            add(row_findings, "high", "missing_destination", "Destination row has no URL")
        if status and status != "200":
            add(row_findings, "high", "destination_status", f"Destination status is {status}")
        if not title:
            add(row_findings, "medium", "missing_title", "Destination title is empty")
        canonical_abs = urllib.parse.urljoin(dest_url, canonical) if canonical and dest_url else canonical
        if canonical_abs and dest_url and url_key(canonical_abs) != url_key(dest_url):
            add(
                row_findings,
                "medium",
                "canonical_mismatch",
                "Canonical does not match the destination URL",
                canonical_abs,
            )

        results.append(
            {
                "source_url": source_url,
                "destination_url": dest_url,
                "status": status,
                "title": title,
                "canonical": canonical,
                "findings": row_findings,
            }
        )

    for key, positions in dest_urls.items():
        if len(positions) > 1:
            add(
                findings,
                "high",
                "duplicate_destination",
                f"Destination URL appears {len(positions)} times",
                key,
            )
    for title, positions in dest_titles.items():
        if len(positions) > 1:
            add(
                findings,
                "medium",
                "duplicate_title",
                f"Destination title appears {len(positions)} times",
                title,
            )

    if findings:
        results.insert(
            0,
            {
                "source_url": "",
                "destination_url": "",
                "status": "",
                "title": "",
                "canonical": "",
                "findings": findings,
            },
        )
    return results


def write_output(results: list[dict[str, Any]], args: argparse.Namespace) -> None:
    if args.json:
        text = json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    elif args.csv:
        import io

        buffer = io.StringIO()
        fields = ["source_url", "destination_url", "status", "title", "canonical", "findings"]
        writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for result in results:
            row = dict(result)
            row["findings"] = "; ".join(
                f"{f['severity']}:{f['code']}:{f['message']}" for f in result["findings"]
            )
            for key, value in row.items():
                if isinstance(value, str):
                    row[key] = csv_safe(value)
            writer.writerow(row)
        text = buffer.getvalue()
    elif args.markdown:
        lines = ["# Content Parity", "", "| Source | Destination | Status | Findings |", "|---|---|---|---|"]
        for result in results:
            findings = safe_text(
                "<br>".join(
                    f"**{f['severity']}** `{f['code']}` {f['message']}" for f in result["findings"]
                )
            )
            lines.append(
                f"| {safe_text(result['source_url'])} | {safe_text(result['destination_url'])} | {result['status']} | {findings or '—'} |"
            )
        text = "\n".join(lines) + "\n"
    else:
        lines = []
        for result in results:
            if result["findings"]:
                lines.append(
                    f"{safe_text(result['source_url'])} -> {safe_text(result['destination_url'])}"
                )
                for finding in result["findings"]:
                    lines.append(
                        f"  {finding['severity']}: {finding['code']} - {safe_text(finding['message'])}"
                    )
        text = "\n".join(lines) + ("\n" if lines else "")

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(text)
    else:
        print(text, end="")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare source and destination content inventories.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("--source", required=True, help="Source CSV, JSON, or URL list")
    parser.add_argument("--destination", help="Destination CSV, JSON, or URL list; defaults to --source")
    parser.add_argument("--source-col", help="Override source URL column name")
    parser.add_argument("--destination-col", help="Override destination URL column name")
    parser.add_argument("--title-col", help="Override title column name")
    parser.add_argument("--status-col", help="Override status column name")
    parser.add_argument("--canonical-col", help="Override canonical column name")
    parser.add_argument("--allow-count-mismatch", action="store_true")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument("--json", action="store_true")
    output_group.add_argument("--csv", action="store_true")
    output_group.add_argument("--markdown", action="store_true")
    parser.add_argument("--output", help="Write output to this file")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing --output file")
    args = parser.parse_args()
    args.expect_same_count = not args.allow_count_mismatch

    if args.output and os.path.exists(args.output) and not args.force:
        parser.error("output file exists; use --force to overwrite")

    source_rows = read_rows(args.source)
    dest_rows = read_rows(args.destination or args.source)
    results = compare(source_rows, dest_rows, args)
    finding_count = sum(len(result["findings"]) for result in results)
    print(
        f"source={len(source_rows)} destination={len(dest_rows)} findings={finding_count}",
        file=sys.stderr,
    )
    write_output(results, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
