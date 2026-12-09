#!/usr/bin/env python3
"""First-pass SEO evidence collector for a small URL set.

No third-party dependencies. It checks status, redirects, title, description,
robots directives, canonical, headings, images, links, hreflang, JSON-LD,
language, viewport, basic content depth, image dimensions, social images,
invisible characters, and common schema required fields.
URLs can be supplied directly, from a file, or seeded from a sitemap.

This is a diagnostic helper, not a full crawler. It fetches only http/https,
blocks private/non-public hosts unless `allow_private` is set, and caps response
size. For JavaScript-heavy sites, compare these results with rendered HTML from
a browser-based crawler.
"""

from __future__ import annotations

import argparse
import csv
import ipaddress
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from typing import Any


DEFAULT_UA = "SEOAuditBot/1.0"
VERSION = "1.1.0"
HTML_TYPES = ("text/html", "application/xhtml+xml")
MAX_BYTES = 5_000_000


def safe_text(value: Any) -> str:
    """Remove terminal control characters from untrusted text."""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(value))


def csv_safe(value: Any) -> str:
    """Prevent spreadsheet formula injection in CSV exports."""
    text = safe_text("" if value is None else value)
    if text.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def validate_target(url: str, allow_private: bool = False) -> str:
    """Return a reason when a URL is unsafe to fetch, otherwise an empty string."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme.lower() not in {"http", "https"}:
        return "Only http/https URLs are supported"
    if parts.username or parts.password:
        return "Credentials in URLs are not supported"
    host = parts.hostname
    if not host:
        return "URL has no host"
    if allow_private:
        return ""
    try:
        port = parts.port or (443 if parts.scheme == "https" else 80)
    except ValueError:
        return "Invalid port"
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError) as exc:
        return f"Could not resolve host {host}: {exc}"
    for info in infos:
        addr = info[4][0].split("%", 1)[0]
        ip = ipaddress.ip_address(addr)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            return f"Private or non-public host blocked: {host} -> {ip}"
    return ""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.in_title = False
        self.meta: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.headings: list[dict[str, str]] = []
        self.images: list[dict[str, str]] = []
        self.anchors: list[dict[str, str]] = []
        self.jsonld_raw: list[str] = []
        self.in_jsonld = False
        self.html_lang = ""
        self.text_parts: list[str] = []
        self._anchor_stack: list[dict[str, Any]] = []
        self._heading_stack: list[dict[str, Any]] = []
        self._script_depth = 0
        self._style_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.html_lang = a.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            self.meta.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading_stack.append({"tag": tag, "text": []})
        elif tag == "img":
            a["has_alt"] = "1" if "alt" in a else ""
            self.images.append(a)
        elif tag == "a":
            self._anchor_stack.append({"href": a.get("href", ""), "rel": a.get("rel", ""), "text": []})
        elif tag == "script":
            self._script_depth += 1
            if "ld+json" in a.get("type", "").lower():
                self.in_jsonld = True
                self.jsonld_raw.append("")
        elif tag == "style":
            self._style_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"} and self._heading_stack:
            item = self._heading_stack.pop()
            self.headings.append({"tag": tag, "text": " ".join("".join(item["text"]).split())})
        elif tag == "a" and self._anchor_stack:
            item = self._anchor_stack.pop()
            self.anchors.append(
                {
                    "href": item["href"],
                    "rel": item["rel"],
                    "text": " ".join("".join(item["text"]).split()),
                }
            )
        elif tag == "script":
            self._script_depth = max(0, self._script_depth - 1)
            if self.in_jsonld:
                self.in_jsonld = False
        elif tag == "style":
            self._style_depth = max(0, self._style_depth - 1)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_jsonld:
            if self.jsonld_raw:
                self.jsonld_raw[-1] += data
            return
        if self._script_depth or self._style_depth:
            return
        cleaned = " ".join(data.split())
        if not cleaned:
            return
        self.text_parts.append(cleaned)
        if self._anchor_stack:
            self._anchor_stack[-1]["text"].append(cleaned)
        if self._heading_stack:
            self._heading_stack[-1]["text"].append(cleaned)

    def result(self) -> dict[str, Any]:
        return {
            "title": " ".join("".join(self.title_parts).split()),
            "meta": self.meta,
            "links": self.links,
            "headings": self.headings,
            "images": self.images,
            "anchors": self.anchors,
            "jsonld_raw": self.jsonld_raw,
            "html_lang": self.html_lang,
            "text": " ".join(self.text_parts),
        }


def _bounded_decompress(body: bytes, wbits: int, max_bytes: int) -> tuple[bytes, bool]:
    decoder = zlib.decompressobj(wbits)
    out = decoder.decompress(body, max_bytes + 1)
    if len(out) > max_bytes:
        return out[:max_bytes], True
    remaining = max_bytes + 1 - len(out)
    if remaining > 0:
        out += decoder.flush(remaining)
    if len(out) > max_bytes:
        return out[:max_bytes], True
    return out, False


def decompress_body(body: bytes, content_encoding: str, max_bytes: int) -> tuple[bytes, bool]:
    encoding = content_encoding.lower()
    if "gzip" in encoding:
        try:
            return _bounded_decompress(body, 16 + zlib.MAX_WBITS, max_bytes)
        except zlib.error:
            return body, False
    if "deflate" in encoding:
        for wbits in (zlib.MAX_WBITS, -zlib.MAX_WBITS):
            try:
                return _bounded_decompress(body, wbits, max_bytes)
            except zlib.error:
                continue
    return body, False


def decode_body(
    body: bytes, content_type: str, content_encoding: str, max_bytes: int
) -> tuple[str, bool]:
    body, truncated = decompress_body(body, content_encoding, max_bytes)

    charset = "utf-8"
    match = re.search(r"charset=([\w.-]+)", content_type, re.I)
    if match:
        charset = match.group(1)
    try:
        return body.decode(charset, errors="replace"), truncated
    except LookupError:
        return body.decode("utf-8", errors="replace"), truncated


def fetch(
    url: str,
    timeout: float,
    ua: str,
    follow: bool,
    insecure: bool,
    max_bytes: int = MAX_BYTES,
    allow_private: bool = False,
) -> dict[str, Any]:
    started = time.perf_counter()
    current = url
    redirects: list[str] = []
    headers: dict[str, str] = {}
    status = 0
    body = b""
    error = ""
    blocked = ""
    ttfb_ms = 0

    ctx = ssl._create_unverified_context() if insecure else ssl.create_default_context()
    https_handler = urllib.request.HTTPSHandler(context=ctx)
    opener = urllib.request.build_opener(NoRedirect(), https_handler)

    for _ in range(6):
        problem = validate_target(current, allow_private=allow_private)
        if problem:
            blocked = problem
            break
        req = urllib.request.Request(
            current,
            headers={
                "User-Agent": ua,
                "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
                "Accept-Encoding": "gzip, deflate",
            },
        )
        try:
            resp = opener.open(req, timeout=timeout)
            status = getattr(resp, "status", None) or 200
            headers = {k.lower(): v for k, v in resp.headers.items()}
            ttfb_ms = round((time.perf_counter() - started) * 1000)
            body = resp.read(max_bytes + 1)
            if len(body) > max_bytes:
                body = body[:max_bytes]
                headers["x-seo-audit-truncated"] = "1"
            break
        except urllib.error.HTTPError as exc:
            status = exc.code
            headers = {k.lower(): v for k, v in exc.headers.items()}
            ttfb_ms = round((time.perf_counter() - started) * 1000)
            body = exc.read(max_bytes + 1)
            if len(body) > max_bytes:
                body = body[:max_bytes]
                headers["x-seo-audit-truncated"] = "1"
            if follow and 300 <= status < 400 and headers.get("location"):
                nxt = urllib.parse.urljoin(current, headers["location"])
                redirects.append(nxt)
                current = nxt
                continue
            break
        except Exception as exc:  # network, TLS, timeout
            error = f"{type(exc).__name__}: {exc}"
            break

    elapsed_ms = round((time.perf_counter() - started) * 1000)
    return {
        "url": url,
        "final_url": current,
        "status": status,
        "redirects": redirects,
        "headers": headers,
        "body": body,
        "ttfb_ms": ttfb_ms,
        "elapsed_ms": elapsed_ms,
        "error": error,
        "blocked": blocked,
    }


def get_meta(meta: list[dict[str, str]], key: str) -> list[str]:
    values = []
    for item in meta:
        if item.get("name", "").lower() == key or item.get("property", "").lower() == key:
            values.append(item.get("content", ""))
    return values


def parse_jsonld(raw_items: list[str]) -> tuple[list[str], list[str], list[dict[str, Any]]]:
    types: list[str] = []
    errors: list[str] = []
    nodes: list[dict[str, Any]] = []

    def walk(node: Any) -> None:
        if isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            t = node.get("@type")
            if t:
                nodes.append(node)
            if isinstance(t, str):
                types.append(t)
            elif isinstance(t, list):
                types.extend(str(x) for x in t)
            for value in node.values():
                walk(value)

    for raw in raw_items:
        raw = raw.strip()
        if not raw:
            continue
        try:
            walk(json.loads(raw))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON-LD: {exc.msg} at line {exc.lineno}")
        except RecursionError:
            errors.append("Invalid JSON-LD: nesting is too deep")
    return sorted(set(types)), errors, nodes


SCHEMA_REQUIRED = {
    "Article": ("headline", "datePublished", "author"),
    "BlogPosting": ("headline", "datePublished", "author"),
    "NewsArticle": ("headline", "datePublished", "author"),
    "Product": ("name", "offers"),
    "BreadcrumbList": ("itemListElement",),
    "FAQPage": ("mainEntity",),
    "Organization": ("name", "url"),
    "LocalBusiness": ("name", "address"),
    "Event": ("name", "startDate", "location"),
    "Recipe": ("name", "image", "recipeInstructions"),
    "VideoObject": ("name", "thumbnailUrl", "uploadDate"),
    "Course": ("name", "description", "provider"),
}


def schema_findings(nodes: list[dict[str, Any]]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for node in nodes:
        raw_type = node.get("@type")
        types = [raw_type] if isinstance(raw_type, str) else raw_type if isinstance(raw_type, list) else []
        for schema_type in types:
            required = SCHEMA_REQUIRED.get(str(schema_type))
            if not required:
                continue
            missing = [field for field in required if field not in node or node[field] in ("", None, [], {})]
            if missing:
                key = (str(schema_type), ",".join(missing))
                if key not in seen:
                    seen.add(key)
                    findings.append(
                        {
                            "severity": "medium",
                            "code": "schema_missing",
                            "message": f"{schema_type} is missing required field(s): {', '.join(missing)}",
                            "evidence": "",
                        }
                    )
            offers = node.get("offers")
            if str(schema_type) == "Product" and isinstance(offers, dict):
                missing_offer = [
                    field for field in ("price", "priceCurrency", "availability") if field not in offers
                ]
                if missing_offer:
                    key = ("Product.offers", ",".join(missing_offer))
                    if key not in seen:
                        seen.add(key)
                        findings.append(
                            {
                                "severity": "medium",
                                "code": "schema_missing",
                                "message": "Product offers is missing: " + ", ".join(missing_offer),
                                "evidence": "",
                            }
                        )
    return findings


def audit_html(
    url: str,
    final_url: str,
    html: str,
    status: int,
    headers: dict[str, str],
    elapsed_ms: int,
    ttfb_ms: int,
    redirects: list[str],
    min_content_units: int,
    title_min: int = 15,
    title_max: int = 65,
    description_min: int = 50,
    description_max: int = 165,
) -> dict[str, Any]:
    parser = PageParser()
    parser.feed(html)
    parsed = parser.result()

    title = parsed["title"]
    descriptions = [x for x in get_meta(parsed["meta"], "description") if x]
    robots = " ".join(
        get_meta(parsed["meta"], "robots")
        + get_meta(parsed["meta"], "googlebot")
        + [headers.get("x-robots-tag", "")]
    ).lower()
    canonicals = [x for x in parsed["links"] if "canonical" in x.get("rel", "").lower() and x.get("href")]
    canonical = urllib.parse.urljoin(final_url, canonicals[0]["href"]) if canonicals else ""
    h1s = [h for h in parsed["headings"] if h["tag"] == "h1"]
    hreflang = [
        {"lang": x.get("hreflang", ""), "href": urllib.parse.urljoin(final_url, x.get("href", ""))}
        for x in parsed["links"]
        if "alternate" in x.get("rel", "").lower() and x.get("hreflang")
    ]
    jsonld_types, jsonld_errors, jsonld_nodes = parse_jsonld(parsed["jsonld_raw"])
    latin_words = re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", parsed["text"])
    cjk_chars = re.findall(r"[\u4e00-\u9fff]", parsed["text"])
    content_units = len(latin_words) + len(cjk_chars)
    invisible_chars = re.findall(
        r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]",
        "\n".join([title, *descriptions, parsed["text"]]),
    )
    images_missing_alt = [img.get("src", "") for img in parsed["images"] if not img.get("has_alt")]
    images_empty_alt = [
        img.get("src", "")
        for img in parsed["images"]
        if img.get("has_alt") and not img.get("alt", "").strip()
    ]
    images_with_dimensions = [
        img for img in parsed["images"] if img.get("width", "").strip() and img.get("height", "").strip()
    ]
    images_without_dimensions = [
        img.get("src", "")
        for img in parsed["images"]
        if not (img.get("width", "").strip() and img.get("height", "").strip())
    ]
    social_images = [
        value
        for value in get_meta(parsed["meta"], "og:image") + get_meta(parsed["meta"], "twitter:image")
        if value
    ]
    empty_h1s = [h for h in h1s if not h["text"].strip()]

    findings: list[dict[str, str]] = []

    def add(severity: str, code: str, message: str, evidence: str = "") -> None:
        findings.append({"severity": severity, "code": code, "message": message, "evidence": evidence})

    if status == 0:
        add("critical", "fetch_error", "URL could not be fetched")
    elif status >= 500:
        add("critical", "server_error", f"Server returned HTTP {status}")
    elif status >= 400:
        add("high", "client_error", f"URL returned HTTP {status}")
    elif 300 <= status < 400:
        add("medium", "redirect_not_followed", f"URL returned HTTP {status}")

    if len(redirects) > 1:
        add("medium", "redirect_chain", f"{len(redirects)} redirect hops before the final URL", " -> ".join([url] + redirects))

    if not title:
        add("high", "missing_title", "Missing title element")
    else:
        if len(title) < title_min:
            add("medium", "short_title", f"Title is only {len(title)} characters", title)
        elif len(title) > title_max:
            add("medium", "long_title", f"Title is {len(title)} characters; check truncation in results", title)

    if not descriptions:
        add("medium", "missing_description", "Missing meta description")
    elif len(descriptions[0]) < description_min:
        add("low", "short_description", f"Meta description is only {len(descriptions[0])} characters")
    elif len(descriptions[0]) > description_max:
        add("low", "long_description", f"Meta description is {len(descriptions[0])} characters; check truncation")

    if "noindex" in robots:
        add("high", "noindex", "Page is marked noindex", robots)
    if "nofollow" in robots:
        add("medium", "nofollow", "Page is marked nofollow", robots)

    if len(canonicals) > 1:
        add("high", "multiple_canonicals", f"Found {len(canonicals)} canonical tags")
    elif canonical and canonical.rstrip("/") != final_url.rstrip("/"):
        add("medium", "canonical_mismatch", "Canonical points to a different URL", canonical)

    if not h1s:
        add("medium", "missing_h1", "No h1 found")
    elif len(h1s) > 1:
        add("low", "multiple_h1", f"Found {len(h1s)} h1 elements")

    if images_missing_alt:
        add("low", "missing_alt", f"{len(images_missing_alt)} image(s) have no alt text", ", ".join(images_missing_alt[:5]))
    if images_without_dimensions:
        add(
            "low",
            "missing_image_dimensions",
            f"{len(images_without_dimensions)} image(s) lack width/height attributes",
            ", ".join(images_without_dimensions[:5]),
        )
    if not social_images and status == 200:
        add("low", "missing_social_image", "No og:image or twitter:image found")
    if invisible_chars:
        add(
            "medium",
            "invisible_characters",
            f"Found {len(invisible_chars)} zero-width or invisible formatting characters; check whether any are intentional code examples",
        )
    if empty_h1s:
        add("medium", "empty_h1", f"{len(empty_h1s)} h1 element(s) have no text")

    if not parsed["html_lang"]:
        add("low", "missing_lang", "html element has no lang attribute")

    viewport = [x for x in get_meta(parsed["meta"], "viewport") if x]
    if not viewport:
        add("medium", "missing_viewport", "Missing viewport meta tag")

    if hreflang and not any(x["href"].rstrip("/") == final_url.rstrip("/") for x in hreflang):
        add("medium", "hreflang_self", "hreflang cluster has no self-reference", str(len(hreflang)))

    if jsonld_errors:
        for error in jsonld_errors:
            add("medium", "jsonld_error", error)

    for finding in schema_findings(jsonld_nodes):
        add(finding["severity"], finding["code"], finding["message"], finding["evidence"])

    if content_units and content_units < min_content_units and status == 200:
        add(
            "low",
            "thin_content",
            f"Roughly {content_units} content units (words + CJK characters)",
        )

    if ttfb_ms > 800 and status:
        add("medium", "slow_ttfb", f"Time to first byte was {ttfb_ms} ms")
    if elapsed_ms > 3000 and status:
        add("low", "slow_response", f"Full fetch took {elapsed_ms} ms")
    if headers.get("x-seo-audit-truncated"):
        add("medium", "response_truncated", "Response body exceeded the size limit and was truncated")

    return {
        "url": url,
        "final_url": final_url,
        "status": status,
        "redirects": redirects,
        "ttfb_ms": ttfb_ms,
        "elapsed_ms": elapsed_ms,
        "title": title,
        "description": descriptions[0] if descriptions else "",
        "robots": robots.strip(),
        "canonical": canonical,
        "h1_count": len(h1s),
        "word_count": len(latin_words),
        "cjk_chars": len(cjk_chars),
        "content_units": content_units,
        "image_count": len(parsed["images"]),
        "missing_alt_count": len(images_missing_alt),
        "empty_alt_count": len(images_empty_alt),
        "image_with_dimensions_count": len(images_with_dimensions),
        "invisible_char_count": len(invisible_chars),
        "social_image": social_images[0] if social_images else "",
        "jsonld_types": jsonld_types,
        "hreflang": hreflang,
        "findings": findings,
    }


def audit_url(url: str, args: argparse.Namespace) -> dict[str, Any]:
    res = fetch(
        url,
        args.timeout,
        args.user_agent,
        not args.no_follow,
        args.insecure,
        max_bytes=args.max_bytes,
        allow_private=args.allow_private,
    )
    content_type = res["headers"].get("content-type", "")
    if res["blocked"]:
        return {
            "url": url,
            "final_url": url,
            "status": 0,
            "redirects": [],
            "ttfb_ms": 0,
            "elapsed_ms": res["elapsed_ms"],
            "title": "",
            "description": "",
            "robots": "",
            "canonical": "",
            "h1_count": 0,
            "word_count": 0,
            "cjk_chars": 0,
            "content_units": 0,
            "image_count": 0,
            "missing_alt_count": 0,
            "empty_alt_count": 0,
            "image_with_dimensions_count": 0,
            "invisible_char_count": 0,
            "social_image": "",
            "jsonld_types": [],
            "hreflang": [],
            "findings": [
                {
                    "severity": "critical",
                    "code": "blocked_url",
                    "message": res["blocked"],
                    "evidence": url,
                }
            ],
        }
    if res["error"]:
        return {
            "url": url,
            "final_url": url,
            "status": 0,
            "redirects": [],
            "ttfb_ms": 0,
            "elapsed_ms": res["elapsed_ms"],
            "title": "",
            "description": "",
            "robots": "",
            "canonical": "",
            "h1_count": 0,
            "word_count": 0,
            "cjk_chars": 0,
            "content_units": 0,
            "image_count": 0,
            "missing_alt_count": 0,
            "empty_alt_count": 0,
            "image_with_dimensions_count": 0,
            "invisible_char_count": 0,
            "social_image": "",
            "jsonld_types": [],
            "hreflang": [],
            "findings": [
                {
                    "severity": "critical",
                    "code": "fetch_error",
                    "message": res["error"],
                    "evidence": "",
                }
            ],
        }
    if not any(t in content_type.lower() for t in HTML_TYPES):
        return {
            "url": url,
            "final_url": res["final_url"],
            "status": res["status"],
            "redirects": res["redirects"],
            "ttfb_ms": res["ttfb_ms"],
            "elapsed_ms": res["elapsed_ms"],
            "title": "",
            "description": "",
            "robots": "",
            "canonical": "",
            "h1_count": 0,
            "word_count": 0,
            "cjk_chars": 0,
            "content_units": 0,
            "image_count": 0,
            "missing_alt_count": 0,
            "empty_alt_count": 0,
            "image_with_dimensions_count": 0,
            "invisible_char_count": 0,
            "social_image": "",
            "jsonld_types": [],
            "hreflang": [],
            "findings": [
                {
                    "severity": "low",
                    "code": "not_html",
                    "message": f"Skipped non-HTML content type: {content_type or 'unknown'}",
                    "evidence": "",
                }
            ],
        }
    html, decompressed_truncated = decode_body(
        res["body"],
        content_type,
        res["headers"].get("content-encoding", ""),
        args.max_bytes,
    )
    if decompressed_truncated:
        res["headers"]["x-seo-audit-truncated"] = "1"
    return audit_html(
        url,
        res["final_url"],
        html,
        res["status"],
        res["headers"],
        res["elapsed_ms"],
        res["ttfb_ms"],
        res["redirects"],
        args.min_content_units,
        args.title_min,
        args.title_max,
        args.description_min,
        args.description_max,
    )


def audit_file(
    path: str,
    base_url: str,
    min_content_units: int,
    title_min: int = 15,
    title_max: int = 65,
    description_min: int = 50,
    description_max: int = 165,
) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        html = handle.read()
    return audit_html(
        base_url,
        base_url,
        html,
        200,
        {"content-type": "text/html; charset=utf-8"},
        0,
        0,
        [],
        min_content_units,
        title_min,
        title_max,
        description_min,
        description_max,
    )


def sitemap_urls(
    sitemap_url: str,
    timeout: float,
    ua: str,
    insecure: bool,
    max_bytes: int = MAX_BYTES,
    max_sitemaps: int = 50,
    allow_private: bool = False,
    depth: int = 0,
    seen: set[str] | None = None,
) -> list[str]:
    seen = seen or set()
    if sitemap_url in seen or depth > 3 or len(seen) >= max_sitemaps:
        return []
    seen.add(sitemap_url)

    res = fetch(
        sitemap_url,
        timeout,
        ua,
        True,
        insecure,
        max_bytes=max_bytes,
        allow_private=allow_private,
    )
    if res["error"] or res["blocked"] or res["status"] != 200:
        reason = res["error"] or res["blocked"]
        print(f"sitemap warning: {sitemap_url} status={res['status']} {reason}", file=sys.stderr)
        return []

    body = res["body"]
    if body[:2] == b"\x1f\x8b":
        body, _ = decompress_body(body, "gzip", max_bytes)
    upper = body.upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        print(f"sitemap warning: {sitemap_url} contains a DTD/entity declaration", file=sys.stderr)
        return []
    try:
        root = ET.fromstring(body)
    except ET.ParseError as exc:
        print(f"sitemap warning: {sitemap_url} XML parse error: {exc}", file=sys.stderr)
        return []

    kind = root.tag.split("}")[-1]
    locations = [
        elem.text.strip()
        for elem in root.iter()
        if elem.tag.split("}")[-1] == "loc" and elem.text and elem.text.strip()
    ]
    if kind == "sitemapindex":
        urls: list[str] = []
        for location in locations:
            if len(seen) >= max_sitemaps:
                print(f"sitemap warning: stopped after {max_sitemaps} sitemap files", file=sys.stderr)
                break
            urls.extend(
                sitemap_urls(
                    location,
                    timeout,
                    ua,
                    insecure,
                    max_bytes=max_bytes,
                    max_sitemaps=max_sitemaps,
                    allow_private=allow_private,
                    depth=depth + 1,
                    seen=seen,
                )
            )
        return urls
    return locations


def print_summary(results: list[dict[str, Any]]) -> None:
    critical = sum(1 for r in results for f in r["findings"] if f["severity"] == "critical")
    high = sum(1 for r in results for f in r["findings"] if f["severity"] == "high")
    medium = sum(1 for r in results for f in r["findings"] if f["severity"] == "medium")
    low = sum(1 for r in results for f in r["findings"] if f["severity"] == "low")
    print(
        f"audited={len(results)} critical={critical} high={high} medium={medium} low={low}",
        file=sys.stderr,
    )


def write_json(results: list[dict[str, Any]], output: str | None) -> None:
    text = json.dumps(results, ensure_ascii=False, indent=2)
    if output:
        with open(output, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    else:
        print(text)


def write_csv(results: list[dict[str, Any]], output: str | None) -> None:
    fields = [
        "url",
        "final_url",
        "status",
        "ttfb_ms",
        "elapsed_ms",
        "title",
        "description",
        "canonical",
        "robots",
        "h1_count",
        "word_count",
        "cjk_chars",
        "content_units",
        "image_count",
        "missing_alt_count",
        "empty_alt_count",
        "image_with_dimensions_count",
        "invisible_char_count",
        "social_image",
        "jsonld_types",
        "findings",
    ]
    stream = open(output, "w", encoding="utf-8", newline="") if output else sys.stdout
    try:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for result in results:
            row = dict(result)
            row["jsonld_types"] = "; ".join(result["jsonld_types"])
            row["findings"] = "; ".join(
                f"{f['severity']}:{f['code']}:{f['message']}" for f in result["findings"]
            )
            for key, value in row.items():
                if isinstance(value, str):
                    row[key] = csv_safe(value)
            writer.writerow(row)
    finally:
        if output:
            stream.close()


def write_markdown(results: list[dict[str, Any]], output: str | None) -> None:
    lines = ["# SEO Audit", "", "| URL | Status | Title | Findings |", "|---|---:|---|---|"]
    for result in results:
        findings = safe_text(
            "<br>".join(
                f"**{f['severity']}** `{f['code']}` {f['message']}" for f in result["findings"]
            )
        )
        title = safe_text(result["title"]).replace("|", "\\|")
        lines.append(
            f"| {safe_text(result['final_url'])} | {result['status']} | {title} | {findings or '—'} |"
        )
    text = "\n".join(lines) + "\n"
    if output:
        with open(output, "w", encoding="utf-8") as handle:
            handle.write(text)
    else:
        print(text)


def main() -> int:
    parser = argparse.ArgumentParser(description="First-pass SEO audit for a small URL set.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("urls", nargs="*", help="URLs to audit")
    parser.add_argument("--urls-file", help="File with one URL per line")
    parser.add_argument("--sitemap", action="append", help="Seed URLs from a sitemap or sitemap index")
    parser.add_argument("--html-file", help="Audit a local HTML file instead of a URL")
    parser.add_argument("--base-url", default="https://example.com/", help="Base URL for --html-file")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds between requests")
    parser.add_argument("--max-urls", type=int, default=200)
    parser.add_argument("--max-sitemaps", type=int, default=50, help="Maximum sitemap files to fetch")
    parser.add_argument("--max-bytes", type=int, default=MAX_BYTES, help="Maximum response body size per URL")
    parser.add_argument("--min-content-units", type=int, default=250)
    parser.add_argument("--title-min", type=int, default=15)
    parser.add_argument("--title-max", type=int, default=65)
    parser.add_argument("--description-min", type=int, default=50)
    parser.add_argument("--description-max", type=int, default=165)
    parser.add_argument("--user-agent", default=DEFAULT_UA)
    parser.add_argument("--no-follow", action="store_true", help="Do not follow redirects")
    parser.add_argument("--insecure", action="store_true", help="Skip TLS certificate verification")
    parser.add_argument("--allow-private", action="store_true", help="Allow private/loopback hosts for authorized staging audits")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing --output file")
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument("--json", action="store_true")
    output_group.add_argument("--csv", action="store_true")
    output_group.add_argument("--markdown", action="store_true")
    parser.add_argument("--output", help="Write output to this file")
    args = parser.parse_args()

    if args.max_bytes <= 0:
        parser.error("--max-bytes must be positive")
    if args.max_sitemaps <= 0:
        parser.error("--max-sitemaps must be positive")
    if args.insecure:
        print("warning: TLS certificate verification is disabled", file=sys.stderr)
    if args.output and os.path.exists(args.output) and not args.force:
        parser.error("output file exists; use --force to overwrite")

    if args.html_file:
        results = [
            audit_file(
                args.html_file,
                args.base_url,
                args.min_content_units,
                args.title_min,
                args.title_max,
                args.description_min,
                args.description_max,
            )
        ]
    else:
        urls = list(args.urls)
        if args.urls_file:
            with open(args.urls_file, "r", encoding="utf-8") as handle:
                urls.extend(line.strip() for line in handle if line.strip())
        for sitemap in args.sitemap or []:
            urls.extend(
                sitemap_urls(
                    sitemap,
                    args.timeout,
                    args.user_agent,
                    args.insecure,
                    max_bytes=args.max_bytes,
                    max_sitemaps=args.max_sitemaps,
                    allow_private=args.allow_private,
                )
            )
        urls = list(dict.fromkeys(urls))[: args.max_urls]
        if not urls:
            parser.error("provide URLs, --urls-file, --sitemap, or --html-file")
        results = []
        for index, url in enumerate(urls):
            if index and args.delay:
                time.sleep(args.delay)
            results.append(audit_url(url, args))

    # Cross-page checks.
    titles: dict[str, list[str]] = {}
    descriptions: dict[str, list[str]] = {}
    for result in results:
        if result["title"]:
            titles.setdefault(result["title"].lower(), []).append(result["final_url"])
        if result["description"]:
            descriptions.setdefault(result["description"].lower(), []).append(result["final_url"])
    for result in results:
        key = result["title"].lower()
        if key and len(titles.get(key, [])) > 1:
            result["findings"].append(
                {
                    "severity": "medium",
                    "code": "duplicate_title",
                    "message": f"Title repeats on {len(titles[key])} audited pages",
                    "evidence": ", ".join(titles[key][:5]),
                }
            )
        dkey = result["description"].lower()
        if dkey and len(descriptions.get(dkey, [])) > 1:
            result["findings"].append(
                {
                    "severity": "low",
                    "code": "duplicate_description",
                    "message": f"Meta description repeats on {len(descriptions[dkey])} audited pages",
                    "evidence": ", ".join(descriptions[dkey][:5]),
                }
            )

    print_summary(results)
    if args.json:
        write_json(results, args.output)
    elif args.csv:
        write_csv(results, args.output)
    elif args.markdown:
        write_markdown(results, args.output)
    else:
        for result in results:
            print(f"{result['status']} {safe_text(result['final_url'])} | {safe_text(result['title'])[:80]}")
            for finding in result["findings"]:
                print(f"  {finding['severity']}: {finding['code']} - {safe_text(finding['message'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
