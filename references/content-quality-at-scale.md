# Content Quality at Scale

Use this reference when many URLs are imported, generated, rewritten, or published in a short window, or when thin pages, template similarity, or AI-assisted content are suspected.

## Why scale changes the diagnosis

A page can pass word-count and metadata checks and still be low-value if it repeats a template, adds no information, or exists only to cover a keyword. Assess the set, not only individual pages.

## Checks

- **Template similarity**: strip navigation, promos, author boxes, and repeated intros; compare body shingles or embeddings. Flag clusters with near-identical body text even when titles differ.
- **Information gain**: original tests, measurements, screenshots, failure modes, version differences, comparisons, or primary-source synthesis. Word count alone is not evidence.
- **Stub detection**: roughly 200–500 CJK characters or 50–150 English words with no unique example, data, or next step. Distinguish an intentional short answer from a placeholder.
- **Series naming**: “Part 1”, “Basics 1”, or “Tool 2” titles need a unique entity or topic. Otherwise series pages compete with each other and produce weak snippets.
- **Publication velocity**: a large backfill or same-day burst is a risk signal, not proof of low quality. Check whether dates are real; do not fabricate chronology to look established.
- **Source overlap**: compare against source documentation or repositories. Rewriting without added value is not original content.
- **AI-assisted content**: require human verification, real examples, and accountable authorship. Avoid scaled pages that only restate common documentation.
- **Lifecycle**: for each cluster, decide keep / refresh / merge / noindex / retire. Do not leave thin pages indexable only because they are old or linked.

## Metrics

- Share of pages with first-hand evidence or original data.
- Near-duplicate cluster count and largest cluster size.
- Stub count and stub-to-published ratio.
- Publish-burst ratio, such as the share of URLs published in the largest 30-day window.
- Author, reviewer, and last-verified coverage.
- Thin or orphan pages still indexable.

## Triage

- Thin but satisfies a distinct intent: keep, add evidence, and link it.
- Thin and replaceable: merge into a stronger page and redirect.
- Thin and no real intent: `noindex` or remove from the sitemap; retire with 301/410 as appropriate.
- Large near-duplicate cluster: keep the best canonical page or pages; differentiate or consolidate the rest.

Do not use word count, keyword density, or an “AI score” as a verdict. Report the evidence and the decision.
