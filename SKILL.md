---
name: seo-doctor
description: Diagnose and improve organic search performance across technical SEO, keyword intent, on-page content, structured data, internal linking, and reporting. Use for SEO audits, organic traffic loss, crawl/index issues, dead links, content briefs, snippet optimization, or search-result strategy. Not for paid ads, social media, or generic web performance work that has no search impact.
metadata:
  short-description: Diagnose and improve organic search performance
  version: "1.2.0"
---

# SEO Doctor

Diagnose and improve organic search performance with evidence-led work that improves crawlability, relevance, and click quality without risking the site or violating search-engine guidelines.

## Operating principles

- Start from the search funnel: **crawl → render → index → rank → click → convert**.
- Prefer first-party evidence: crawl data, server logs, Search Console or equivalent, analytics, rendered HTML, and live SERPs. Mark assumptions instead of inventing metrics.
- Separate **blockers** (pages cannot be crawled, indexed, or trusted) from **opportunities** (better intent match, snippets, internal links, speed).
- Prioritize by `traffic potential × confidence × severity ÷ effort`. A small fix on thousands of URLs can outrank a large fix on one page.
- Recommend white-hat, durable tactics only. Never propose cloaking, doorway pages, link schemes, private blog networks, fake reviews, scraped or spun content, or manipulative AI-generated pages.
- Do not promise rankings. Report expected direction, dependencies, and confidence.
- For redirects, canonicals, robots rules, deletions, or migrations, require explicit approval and give a rollback or verification step.
- Redact credentials, personal data, and private analytics exports. Do not paste secrets into reports.
- Respect robots.txt, terms of service, and rate limits. Use an identifiable user agent and conservative crawl rates.
- Treat the helper scripts as diagnostic samplers, not crawlers: fetch only `http`/`https`, keep batches bounded, and use `--allow-private` only for authorized staging systems.

## Intake

Establish only what changes the work:

- Site type, business model, primary conversions, and priority markets/languages.
- Target search engines and devices.
- Scope: whole site, section, template, URL list, or content cluster.
- Available evidence: crawl export, search-engine webmaster data, analytics, server logs, rank data, or repository access.
- Constraints: release process, legal/compliance, brand voice, localization, and deadlines.

If data is missing, use a bounded sample and state the limitation. Do not block on perfect access when a live crawl can answer the question.

## Route to the right workflow

| Request | Read |
|---|---|
| Crawl, index, redirect, canonical, hreflang, JavaScript, mobile, sitemap policy, cache/source-of-truth drift, or Core Web Vitals issues | [references/technical-audit.md](references/technical-audit.md) |
| Content import, migration, replatforming, bulk publishing, or source-to-destination QA | [references/content-migration-qa.md](references/content-migration-qa.md) |
| Keyword research, intent mapping, topic clusters, content briefs, cannibalization, E-E-A-T, or taxonomy lifecycle | [references/content-strategy.md](references/content-strategy.md) |
| Template similarity, thin stubs, publication velocity, AI-assisted content, or quality at scale | [references/content-quality-at-scale.md](references/content-quality-at-scale.md) |
| JSON-LD, rich results, entity markup, validation, and common schema mistakes | [references/structured-data.md](references/structured-data.md) |
| Audit report, scoring, prioritization, stakeholder summary, before/after measurement | [references/reporting.md](references/reporting.md) |
| No Search Console, log-based measurement, deletion/404 registry, cache/service-worker verification, crawl capacity, or change management | [references/operations-and-measurement.md](references/operations-and-measurement.md) |
| AI overviews, answer engines, citation readiness, and AI crawler access | [references/ai-search.md](references/ai-search.md) |

Use the audit script for repeatable URL-level checks:

```bash
python3 scripts/seo_audit.py --help
python3 scripts/seo_audit.py https://example.com/ https://example.com/blog/ --json
python3 scripts/seo_audit.py --urls-file urls.txt --csv --output audit.csv
python3 scripts/seo_audit.py --sitemap https://example.com/sitemap.xml --json
python3 scripts/seo_audit.py https://example.com/ --max-bytes 2000000 --user-agent "MySEOAudit/1.0 (contact: you@example.com)"
python3 scripts/content_parity.py --source source.csv --destination destination.csv
```

The script is a first-pass evidence collector, not a replacement for a rendered crawl or Search Console diagnosis. Private hosts are blocked by default; `--allow-private` is for authorized staging only. `--output` requires `--force` to overwrite.
See [ROADMAP.md](ROADMAP.md) for known limitations and planned checks.

## Core workflow

1. **Define the question.** Is this a visibility loss, a content gap, a crawl/index problem, a snippet problem, or a planning task?
2. **Collect evidence.** Crawl a representative sample; compare templates and high-value URLs; check rendered HTML, status codes, headers, robots rules, sitemaps, canonicals, internal links, and any CMS/edge cache that can make those signals drift.
3. **Diagnose by funnel stage.** Identify the earliest stage that fails. Do not optimize titles for pages that cannot be indexed.
4. **Quantify reach.** Count affected URLs, sessions, impressions, revenue, or conversions. If exact data is unavailable, provide a bounded estimate and label it.
5. **Recommend a fix.** Give the exact change, where it applies, an example, the expected effect, and how to verify it.
6. **Sequence the work.** Put crawl/index blockers and high-value template fixes first; content and authority work next; polish last.
7. **Define measurement.** Baseline, success metric, review window, guardrail metrics (traffic quality, conversions, crawl budget, error rate), and a change log with rollback.

## Deliverable defaults

Unless the user asks for another format, return:

1. **Executive summary** — the few decisions that matter.
2. **Findings table** — issue, evidence, affected scope, severity, impact, confidence, fix, verification.
3. **Prioritized roadmap** — now / next / later with owners and dependencies.
4. **Measurement plan** — baseline, target, review date, and guardrails.
5. **Assumptions and limits** — missing data, sample size, and what was not checked.

Use [assets/audit-report-template.md](assets/audit-report-template.md) for a full report and [assets/content-brief-template.md](assets/content-brief-template.md) for content production.

## Quality bar

- Every finding has a URL, template, or data source behind it.
- Every recommendation names the page type or rule it applies to.
- Distinguish “confirmed”, “likely”, and “needs validation”.
- Distinguish crawl, index, cache, and ranking evidence; do not use one as proof of another.
- Verify derived metadata (canonical, sitemap membership, structured data) after bulk edits, not only the visible page.
- Prefer one strong recommendation over ten generic tips.
- Include a verification method for each material change.
- Leave the user with a decision, not just a checklist.

## Maintained by

Built by the team behind [pingquan.vip](https://www.pingquan.vip/) — search,
data, and AI engineering in production.

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) and
[SECURITY.md](SECURITY.md).
