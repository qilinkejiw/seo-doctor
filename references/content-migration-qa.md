# Content Migration and Bulk Publishing QA

Use this reference when content is imported, migrated, replatformed, or published in bulk. The goal is parity, indexability, and clean discovery.

Use `scripts/content_parity.py` for a first-pass source/destination comparison, then verify the affected templates manually.

For large imports, also read [content-quality-at-scale.md](content-quality-at-scale.md). For deletion/redirect registries, cache/service-worker checks, or measurement without Search Console, read [operations-and-measurement.md](operations-and-measurement.md).

## 1. Build the inventory before publishing

- Source URL, final destination URL, canonical URL, and status.
- Page count by type, language, and section.
- Title, description, primary heading, and intended primary query.
- Assets: images, diagrams, downloadable files, video, and embedded content.
- Internal and external links.
- Taxonomy, labels, author, date, and structured-data type.
- Owner and rollback method.

Reconcile source count against destination count. A mismatch is a blocker until explained.

## 2. URL and redirect map

- Every indexable source URL has a destination or an intentional 410.
- Redirects are one hop where practical; no loops, chains, or 302s used as permanent moves.
- Destination URLs are unique, lowercase, stable, and free of tracking parameters.
- Canonicals, sitemap entries, internal links, and redirects point to the same final URL.
- Old URLs with traffic or backlinks are not silently dropped.

## 3. Content parity

Check representative pages from every template:

- Title and primary heading match the intended topic.
- Body text, headings, lists, tables, code blocks, and callouts survived the migration.
- Paragraph, byte, or word-count comparisons are signals for missing content, not quality scores.
- No boilerplate, source-site navigation, ads, or unrelated promos were imported.
- Language, locale, dates, authors, and attribution are correct.
- Content is not duplicated across pages or languages.

If the source is paginated or split into chapters, verify the destination reading order and internal navigation.

## 4. Asset QA

- Every referenced image and file returns 200.
- Images have meaningful alt text when they convey information.
- Width and height are present where layout stability matters.
- Remote assets are localized or intentionally hotlinked; hotlinks do not break.
- Formats are appropriate for the web; large originals are not served to mobile.
- Filenames and alt text are not keyword-stuffed.

## 5. Link QA

- Internal links resolve to 200 URLs, not redirects or 404s.
- External links are relevant and not broken.
- Anchor text describes the destination.
- Related links and breadcrumbs point to the correct hierarchy.
- No links to private, staging, or authenticated URLs.

## 6. Metadata and structured data

- Titles and descriptions are unique across the migrated set.
- Canonical tags are self-referencing on the preferred URL.
- `noindex` is absent unless intentional and documented.
- Open Graph and social metadata use the final URL and image.
- JSON-LD matches visible content; dates, authors, prices, and identifiers are valid.
- Pagination and archive pages have a deliberate index policy.

## 7. Indexation and discovery

- XML sitemaps include only canonical, indexable 200 URLs.
- `robots.txt` does not block content, CSS, JavaScript, or images needed for rendering.
- Important pages are reachable through internal links, not only sitemaps.
- New URLs are submitted or discovered through normal crawl paths.
- Removed URLs return the intended status and are excluded from sitemaps.

## 8. Post-publish verification

Run within the first day and again after crawl:

- Sample every template: status, title, description, canonical, H1, schema, images, and links.
- Crawl the migrated section and check 4xx/5xx, redirects, duplicate titles, and orphan pages.
- Compare search-engine index coverage and crawl errors.
- Check server logs for bot errors and unexpected redirects.
- Verify analytics and conversion tracking still fire.
- Verify origin, CDN, object cache, and service-worker caches after redirects, deletions, or URL changes.
- Compare Core Web Vitals before and after for key templates.

## 9. Rollback

Keep the source inventory, URL map, and a restorable backup until the new URLs are indexed and stable. Define the rollback trigger, owner, and verification step before launch.

This reference is platform-neutral. Use the migration tooling appropriate to the stack, but keep the evidence and acceptance criteria the same.
