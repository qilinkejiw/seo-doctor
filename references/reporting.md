# SEO Reporting

Use this reference for audit reports, prioritization, stakeholder summaries, and before/after measurement.

## Report structure

1. **Scope and method** — site, markets, sample, tools, dates, and limits.
2. **Executive summary** — the three to five decisions that matter.
3. **Findings** — grouped by funnel stage or severity.
4. **Prioritized roadmap** — now / next / later.
5. **Measurement plan** — baseline, target, review date, guardrails.
6. **Appendix** — URL lists, evidence, and methodology.

Use [../assets/audit-report-template.md](../assets/audit-report-template.md).

## Finding format

Each finding should answer:

- **What** is wrong or available.
- **Where** it applies: template, section, URL count, market.
- **Evidence**: URL, screenshot, crawl row, log excerpt, or query data.
- **Why it matters**: crawl, index, rank, click, or conversion impact.
- **Fix**: exact change and example.
- **Confidence**: confirmed, likely, or needs validation.
- **Verification**: how to prove the fix worked.

## Prioritization

Use a simple score:

`priority = traffic potential × confidence × severity ÷ effort`

Then apply judgment:

- Fix critical blockers first, even if traffic is uncertain.
- Prefer template fixes that affect many URLs.
- Separate quick wins from strategic projects.
- Do not let low-effort trivia crowd out high-impact work.

## Stakeholder summary

Lead with:

- What changed or what is at risk.
- The expected business effect.
- The decision or approval needed.
- The timeline and owner.

Keep implementation detail in the appendix. Do not present a 100-row issue list as a strategy.

## Measurement

Define before launch:

- Primary metric and guardrails.
- Baseline window and comparison window.
- Segment by page type, market, device, and brand/non-brand where possible.
- Confounders: seasonality, releases, paid campaigns, migrations, tracking changes.

For technical fixes, verify:

- Status codes and redirects.
- Indexation and canonical selection.
- Rendered HTML and internal links.
- Crawl requests and errors.
- Core Web Vitals field data where relevant.

Do not claim causality from a correlation alone. State the evidence and the remaining uncertainty.

## Baseline, change log, and regression

Keep a persistent baseline for templates and high-value URLs: status, indexability, canonical, title/description, sitemap membership, internal links, and key response times.

For every material change, record the date, owner, affected URL set, reason, expected effect, rollback, and verification result. Re-run the same checks after deployment, purge caches, and compare against the baseline.

Keep a small regression suite for template types, redirects, canonical output, sitemap membership, and structured data. Avoid unbounded reindexes or mass rewrites during peak crawl or traffic; if they are required, bound the batch and monitor errors.
