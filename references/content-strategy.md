# Content and Keyword Strategy

Use this reference for keyword research, intent mapping, topic clusters, content briefs, refreshes, and cannibalization.

## Start with demand and intent

Build a keyword set from:

- First-party search queries and conversion data.
- Competitor and SERP analysis for the target market.
- Product, support, sales, and community questions.
- Modifier patterns: problem, solution, comparison, alternative, pricing, template, how-to, troubleshooting, local, and brand.

Classify intent before volume:

- **Informational**: learn, diagnose, understand.
- **Commercial investigation**: compare, shortlist, evaluate.
- **Transactional**: buy, book, download, sign up.
- **Navigational**: find a specific brand or destination.
- **Local**: nearby, service area, opening hours.

Do not force a buying page onto an informational query or a tutorial onto a transactional query. Match the page type to the dominant intent and the current SERP.

## Build clusters, not isolated pages

A cluster needs:

- One primary page with a clear job.
- Supporting pages that answer adjacent questions.
- Internal links from hubs to supporting pages and back.
- Distinct intent per page; no near-duplicate pages competing for the same query.
- A measurement plan per cluster, not only per page.

Before creating a page, check whether an existing page should be improved, merged, or split. Prefer strengthening the canonical resource over adding another thin variant.

## Controlled vocabulary and taxonomy

Use a small, maintained vocabulary for topics, entities, and labels:

- Assign 3–8 specific topics or entities per page when the site uses topic labels.
- Reuse existing labels before inventing synonyms; keep one canonical spelling.
- Prefer short, searchable terms over sentences or one-off variants.
- Separate the primary category from supporting topics; labels should aid discovery, not replace information architecture.
- Audit for synonym sprawl, misapplied labels, and labels that appear on unrelated pages.
- Keep the visible label, URL slug, metadata, and structured-data names consistent.

This is the platform-neutral version of a tag or taxonomy policy. The exact field names and storage mechanism are implementation details.

Also manage the taxonomy lifecycle: empty terms, single-item terms, duplicates, and abandoned author or product archives. An archive that stays indexable should have unique content, internal links, and a reason to exist; otherwise merge it, `noindex` it, or remove it from the sitemap.

## Content brief

Include:

- Primary query and secondary queries with intent.
- Target audience and decision stage.
- Search-result expectations: page type, depth, freshness, and common subtopics.
- Unique value: data, experience, examples, tools, comparison, or original analysis.
- Required sections, questions to answer, and entities to mention naturally.
- Internal links in and out, with anchor-text guidance.
- Metadata: title, description, canonical, and social preview.
- Evidence and sourcing requirements.
- Measurement: impressions, clicks, engaged sessions, conversions, or assisted conversions.

Use [../assets/content-brief-template.md](../assets/content-brief-template.md).

## On-page checks

- Title is specific, useful, and consistent with the page; avoid clickbait that the page cannot satisfy.
- Meta description earns the click without keyword stuffing.
- One clear primary heading; subsequent headings follow the reader’s questions.
- The opening answers the query directly, then adds depth.
- Important entities, products, places, and comparisons are named clearly.
- Images have descriptive alt text when they convey information; decorative images do not.
- Internal links use descriptive anchors and point to relevant next steps.
- The page has a visible author, date, methodology, or source notes when trust matters.
- Structured data matches visible content.

## E-E-A-T and trust

Experience, expertise, authoritativeness, and trustworthiness are not a single score. Strengthen the signals that fit the topic:

- Named authors with relevant credentials or experience.
- First-hand testing, original data, examples, and transparent methods.
- Citations to primary sources.
- Clear ownership, contact, corrections, and editorial policy.
- Reviews and testimonials that are genuine and verifiable.
- Content that is updated when facts, products, or regulations change.

Do not invent credentials, reviews, or expertise. Do not add author boxes or schema as a substitute for real trust signals.

## Quality at scale

When content is imported, generated, rewritten, or published in bulk, audit the set as well as the page:

- Measure template similarity after stripping navigation, promos, and repeated intros.
- Require information gain: tests, measurements, original examples, failure modes, or primary-source synthesis.
- Detect stubs and placeholder pages that pass a word count but have no distinct answer.
- Check publication velocity and date integrity; do not fabricate chronology to look established.
- Compare against source documentation or repositories; a rewrite without added value is not original.
- For AI-assisted content, require human verification and accountable authorship; avoid scaled pages that only restate common material.
- Decide keep / refresh / merge / `noindex` / retire for each cluster instead of letting thin pages accumulate.

See [content-quality-at-scale.md](content-quality-at-scale.md) for checks and metrics.

## Cannibalization and refreshes

Check for cannibalization when:

- Multiple URLs rank for the same query with unstable positions.
- Internal anchors use the same phrase for different intents.
- A new page overlaps an existing page’s title, headings, and questions.

Resolve by merging, differentiating intent, consolidating internal links, or redirecting the weaker URL. Measure before and after; do not assume a drop is cannibalization without query-level evidence.

Refresh content when:

- Facts, prices, products, or regulations changed.
- The SERP now expects a different format or depth.
- The page has declining impressions but stable demand.
- The page answers the query but loses clicks to better snippets.

## Measurement

Track:

- Query-level impressions and clicks.
- Average position where available, with the caveat that it is not revenue.
- Engaged sessions, scroll or interaction proxies, and conversions.
- Assisted conversions and branded search lift for broader content.
- Indexation and crawl status for new or changed pages.

Use a review window that matches the content type and the site’s crawl cadence. Do not declare success from a single day of data.
