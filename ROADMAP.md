# Roadmap and Known Limitations

This file records what is implemented and what is intentionally left for later. It is a maintenance aid, not a promise of ranking outcomes.

## Done

- P0: distinguish missing `alt` from intentional `alt=""`.
- P0: report Latin words, CJK characters, and combined content units separately.
- P0: measure approximate TTFB separately from full fetch time.
- P0: check required fields for common JSON-LD types and Product offers.
- P1: `scripts/content_parity.py` for source vs destination inventory checks.
- P1: `--sitemap` seeding, including sitemap indexes and gzip files.
- P1: checks for zero-width/invisible text, social preview images, image dimensions, and empty headings.
- P1: references for quality at scale and operations without Search Console.
- P1: URL scheme allowlist, private-host blocking, response-size cap, TLS warning, CSV formula escaping, terminal control sanitization, and `--force` output guard.
- P1: bounded decompression, sitemap fan-out cap, DTD/entity rejection, configurable title/description thresholds, and mutually exclusive output flags.
- P1: custom personal/commercial license, attribution notice, security policy, changelog, and CI.
- Test fixtures and dependency-free smoke tests for both scripts.

## Next

- Same-site crawl mode with depth and page limits.
- Internal-link graph and orphan-page detection.
- GSC or analytics CSV import for high-impression/low-CTR and cannibalization opportunities.
- Image content-type, file-size, and rendered-size checks.
- hreflang reciprocity across a URL set.
- SERP snippet width preview.
- Full sitemap-to-page indexability matrix and redirect/404 registry import.
- Log parser for verified bot crawl frequency, status codes, and 404 patterns.
- Optional schema validator integration or a fuller local schema linter.

## Later

- Dedicated local SEO, ecommerce SEO, and programmatic SEO references.
- SERP/competitor analysis workflow with content-gap scoring.
- Decision trees for merge/split/noindex/redirect choices.
- A redacted sample report for the README.

## Known limitations

- The audit script does not render JavaScript. Compare with a browser-based crawler for client-rendered sites.
- It is not a full crawler; use `--sitemap` for URL discovery or import a crawl export.
- Duplicate title/description checks only cover the audited sample.
- Schema checks cover a small set of common required fields, not every rich-result rule.
- Invisible-character checks can flag intentional examples inside code blocks; review before acting.
- It does not call Search Console, analytics, or ranking APIs.
- It does not inspect CMS-derived indexes, object caches, CDN caches, or service workers; verify those separately.
- It does not authenticate, use cookies, or support proxies; private and logged-in pages are out of scope.
- Private-host checks resolve DNS first but cannot fully prevent DNS rebinding; use network-level controls for hostile environments.
- It does not fetch or enforce `robots.txt`; respect the target site's rules and rate limits.
- It cannot prove rankings, traffic, or revenue impact.
- It contains no platform-specific implementation.
