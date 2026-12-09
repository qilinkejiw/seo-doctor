#!/usr/bin/env python3
"""Dependency-free smoke tests for the SEO helper scripts."""

from __future__ import annotations

import json
import importlib.util
import functools
import gzip
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"


def run(script: str, *args: str) -> tuple[dict | list, str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(proc.stdout), proc.stderr


def run_raw(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        text=True,
        capture_output=True,
    )


class SeoAuditTests(unittest.TestCase):
    def test_audits_local_html(self) -> None:
        data, _ = run(
            "seo_audit.py",
            "--html-file",
            str(FIXTURES / "sample.html"),
            "--base-url",
            "https://example.com/sample/",
            "--json",
        )
        self.assertIsInstance(data, list)
        page = data[0]
        self.assertEqual(page["missing_alt_count"], 1)
        self.assertEqual(page["empty_alt_count"], 1)
        self.assertEqual(page["image_with_dimensions_count"], 1)
        self.assertGreater(page["invisible_char_count"], 0)
        self.assertEqual(page["social_image"], "https://example.com/og.png")
        self.assertGreater(page["cjk_chars"], 0)
        self.assertGreater(page["content_units"], 0)
        codes = {finding["code"] for finding in page["findings"]}
        self.assertIn("schema_missing", codes)
        self.assertIn("multiple_h1", codes)
        self.assertIn("empty_h1", codes)
        self.assertIn("invisible_characters", codes)

    def test_reads_sitemap(self) -> None:
        spec = importlib.util.spec_from_file_location("seo_audit", SCRIPTS / "seo_audit.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        handler = functools.partial(SimpleHTTPRequestHandler, directory=str(FIXTURES))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_address[1]
            urls = module.sitemap_urls(
                f"http://127.0.0.1:{port}/sitemap.xml",
                timeout=5,
                ua="test",
                insecure=False,
                allow_private=True,
            )
            self.assertEqual(urls, ["https://example.com/", "https://example.com/blog/"])
        finally:
            server.shutdown()
            server.server_close()

    def test_rejects_non_http_scheme(self) -> None:
        data, _ = run("seo_audit.py", "file:///etc/hostname", "--json")
        codes = {finding["code"] for finding in data[0]["findings"]}
        self.assertIn("blocked_url", codes)

    def test_blocks_private_host_by_default(self) -> None:
        data, _ = run("seo_audit.py", "http://127.0.0.1:9/", "--json")
        codes = {finding["code"] for finding in data[0]["findings"]}
        self.assertIn("blocked_url", codes)

    def test_bounded_decompression(self) -> None:
        spec = importlib.util.spec_from_file_location("seo_audit", SCRIPTS / "seo_audit.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        body = gzip.compress(b"x" * 200_000)
        out, truncated = module.decompress_body(body, "gzip", max_bytes=1000)
        self.assertEqual(len(out), 1000)
        self.assertTrue(truncated)

    def test_csv_escapes_formula(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as handle:
            handle.write("<html><head><title>=1+1</title></head><body><h1>=1+1</h1></body></html>")
            path = handle.name
        try:
            proc = run_raw("seo_audit.py", "--html-file", path, "--csv")
            self.assertEqual(proc.returncode, 0)
            self.assertIn("'=1+1", proc.stdout)
        finally:
            Path(path).unlink(missing_ok=True)

    def test_refuses_to_overwrite_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "audit.json"
            output.write_text("existing", encoding="utf-8")
            proc = run_raw(
                "seo_audit.py",
                "--html-file",
                str(FIXTURES / "sample.html"),
                "--json",
                "--output",
                str(output),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("use --force", proc.stderr)


class ContentParityTests(unittest.TestCase):
    def test_compares_inventories(self) -> None:
        data, _ = run(
            "content_parity.py",
            "--source",
            str(FIXTURES / "source.csv"),
            "--destination",
            str(FIXTURES / "destination.csv"),
            "--json",
        )
        self.assertIsInstance(data, list)
        codes = {finding["code"] for row in data for finding in row["findings"]}
        self.assertIn("count_mismatch", codes)
        self.assertIn("destination_status", codes)
        self.assertIn("duplicate_destination", codes)


if __name__ == "__main__":
    unittest.main()
