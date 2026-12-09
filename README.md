# SEO Doctor

> Maintained by the team behind [pingquan.vip](https://www.pingquan.vip/) —
> search, data, and AI engineering in production.

A platform-agnostic Codex skill for SEO diagnosis and optimization: audits, keyword and intent strategy, on-page optimization, structured data, internal linking, AI-search readiness, and reporting.

Renamed from `seo-optimizer`; the workflow and resources are unchanged.

It contains no site-specific operational data or credentials; the maintainer attribution is not used by the scripts. Recommendations must be adapted to the user's stack, market, and release process.

Requires Python 3.10+ for the helper scripts; they use only the standard library.

## Install

Copy this folder into your Codex skills directory:

```bash
cp -r seo-doctor "${CODEX_HOME:-$HOME/.codex}/skills/"
```

Then invoke it as `$seo-doctor`, or let Codex select it for an SEO task.

## Use

```text
$seo-doctor Audit https://example.com and prioritize the fixes.
$seo-doctor Build a content brief for a comparison page in this market.
$seo-doctor Review this page for crawl, index, snippet, and schema issues.
```

The helper script is dependency-free:

```bash
python3 scripts/seo_audit.py --help
python3 scripts/seo_audit.py https://example.com/ --json
python3 scripts/seo_audit.py --sitemap https://example.com/sitemap.xml --json
python3 scripts/content_parity.py --source source.csv --destination destination.csv
```

## Safety and scope

The helper is a diagnostic sampler, not a crawler. It fetches only `http`/`https`, blocks private, loopback, link-local, and reserved hosts by default, and bounds URLs, sitemap files, and response bodies (`--max-urls`, `--max-sitemaps`, `--max-bytes`). Use `--allow-private` only for staging systems you are authorized to test.

It has no authentication, cookie, or proxy support, so it cannot audit logged-in or private pages. It does not store credentials. `--insecure` disables TLS verification and prints a warning; use it only in a controlled environment. `--output` refuses to overwrite an existing file unless you pass `--force`. CSV exports escape formula-like cells.

`--html-file` intentionally reads a local file; do not point it at files containing secrets.

No telemetry is collected. Fetched content is processed locally, but generated reports may contain page titles, descriptions, URLs, and audit evidence; redact before sharing. See [SECURITY.md](SECURITY.md) for safe operation and vulnerability reporting.

## Expectations

- The helper is a bounded sampler, not a full crawler, rank tracker, or Search Console replacement.
- It does not authenticate, use cookies, or audit private/logged-in pages.
- Title/description thresholds are configurable for different languages and SERPs.
- `content_parity.py` matches rows by order and keeps query strings when normalizing URLs; review false positives before acting.

## Scope

- Technical SEO: crawl, render, index, canonicalization, redirects, hreflang, architecture.
- Migration QA: source-to-destination parity, URL maps, redirects, assets, links, metadata, and indexation.
- Content: keyword intent, clusters, briefs, cannibalization, refreshes, E-E-A-T.
- Quality at scale: template similarity, thin stubs, publication velocity, AI-assisted content, and lifecycle decisions.
- On-page: titles, descriptions, headings, internal links, images, snippets.
- Structured data: JSON-LD and rich-result eligibility.
- AI search: crawl access, citation readiness, and answer-friendly content.
- Reporting and operations: evidence, prioritization, baseline/change log, log-based measurement, deletion/404 registry, and crawl capacity.

Not for paid advertising, social media, or generic performance work without a search impact.

Recurring SEO patterns from real audits are abstracted into generic rules. Platform-specific implementation is intentionally excluded.

See [ROADMAP.md](ROADMAP.md) for implemented checks, known limitations, and planned work.

## Maintained by

SEO Doctor is built and maintained by the team behind
[pingquan.vip](https://www.pingquan.vip/), where we publish search, data,
AI engineering, and production troubleshooting notes.

- Website: <https://www.pingquan.vip/>
- Security contact: <w3pingquanvip@163.com>

The maintainer link is attribution only. The scripts do not depend on
pingquan.vip and do not send telemetry to it.

## License

Licensed under the **Apache License, Version 2.0**. See [LICENSE](LICENSE)
for the full terms and [NOTICE](NOTICE) for attribution.

Copyright (c) 2026 pingquan.vip.
