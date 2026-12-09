# Technical SEO Audit

Use this reference when the question is whether search engines can crawl, render, index, and trust the site.

## Evidence to collect

- A crawl of representative templates and high-value URLs, not just the homepage.
- Raw HTML and rendered HTML for the same URLs.
- Status codes, redirect chains, response headers, canonicals, robots directives, and hreflang.
- `robots.txt`, XML sitemaps, and sitemap indexes.
- Search Console or equivalent index coverage, enhancement, and crawl-stat reports.
- Server logs for bot hits, status codes, and crawl frequency by section.
- Core Web Vitals field data if available; otherwise lab data with the method stated.

Record the crawl date, user agent, sample size, and exclusions. A finding without scope is not actionable.

For a quick start, seed `scripts/seo_audit.py` with `--sitemap` and audit a bounded sample before running a full crawler.

## Consistency and integrity checks

Check the signals that commonly drift apart after bulk edits, imports, or cache changes:

- Canonical, sitemap, robots, internal links, and hreflang all resolve to the same final URL.
- A CMS or SEO layer's stored permalink/canonical index matches the current URL; after bulk date, slug, or permalink changes, rebuild or invalidate derived metadata and caches.
- Sitemap membership follows one policy for indexable, `noindex`, redirect, paywall, utility, taxonomy, and author pages. Do not let the generator include pages the page-level directives exclude.
- Empty, single-item, and orphaned taxonomy archives have an explicit index policy; global and per-term directives do not contradict each other.
- Parameterized internal links (session, context, filter, or tracking parameters) do not multiply crawlable URLs when a clean canonical URL exists.
- Text extraction is clean: no zero-width or invisible padding outside intentional code examples, no unescaped markup swallowing headings or body text, and no placeholder pages that return 200 with only “coming soon” copy.
- Social preview fields and structured-data images point to real, crawlable assets.

## Crawl access

Check:

- `robots.txt` does not block CSS, JavaScript, images, or important content URLs.
- Meta robots and `X-Robots-Tag` do not accidentally apply `noindex` or `nofollow` to templates, pagination, or canonical pages.
- Login walls, geo-blocks, rate limits, and bot challenges do not block legitimate crawlers.
- Verify challenges and WAF rules with real crawler IPs or reverse DNS, not only user-agent strings.
- Service workers, CDN caches, and page caches do not keep serving deleted or redirected URLs to users or crawlers.
- Important URLs are reachable through internal links, not only through search or sitemaps.
- Sitemaps contain canonical, indexable, 200-status URLs and stay within size limits.

Distinguish an intentional exclusion from an accidental block. Confirm with the site owner before changing robots rules.

## Status codes and redirects

Check:

- Internal links point to final 200 URLs, not redirects.
- Redirect chains are at most one hop where practical; loops and 302/307 permanent-use mistakes are removed.
- HTTP redirects to HTTPS, and alternate hosts redirect to one canonical host.
- Trailing-slash, case, index-file, and parameter variants resolve consistently.
- Removed pages return 404 or 410 intentionally; they do not soft-404 with a 200 response.
- Server errors and rate-limit responses are not served to crawlers at scale.

For migrations, compare old and new URL maps before launch and verify redirects, canonicals, sitemaps, internal links, and analytics after launch.

For bulk deletions or URL-pattern changes, export the URL inventory before the change, decide keep / 301 / 410 per URL, and keep a 404 registry. Do not rely on a CMS trash state as the redirect plan.

## Indexation and duplication

Check:

- Canonical tags are self-referencing on canonical pages and point to the preferred URL on variants.
- Canonical, hreflang, sitemap, and internal links agree on the same URL.
- Duplicate and near-duplicate templates are consolidated or differentiated.
- Faceted navigation, filters, sort orders, tracking parameters, and search pages have a deliberate crawl/index policy.
- Pagination exposes the next page and does not canonicalize every page to page one.
- `noindex` pages are not linked as primary navigation targets or included in sitemaps.
- Soft 404s, empty category pages, and thin archive pages are fixed, merged, or excluded.
- Product tags, author archives, and other secondary taxonomies have the same deliberate policy as categories and tags.
- Pagination and archive templates do not reuse the same title, description, and H1 across every page.

Canonical tags are hints, not directives. If the signal is ambiguous, fix internal links and redirects first.

## Rendering and JavaScript

Check:

- Primary content, links, titles, and metadata appear in the initial HTML or are reliably rendered.
- Rendering does not depend on user interaction, geolocation, cookies, or a slow API.
- Important resources are not blocked by robots rules.
- Mobile and desktop render the same primary content and links.
- Infinite scroll has paginated or crawlable equivalents.
- Lazy-loaded content is present in the DOM when it matters for indexing.

Compare raw HTML with rendered HTML. If they differ materially, treat client-side rendering as a risk and recommend server-rendered or pre-rendered output for indexable content.

## Site architecture and internal links

Check:

- Important pages are within a reasonable click depth from the homepage or a strong hub.
- Navigation, breadcrumbs, related links, and contextual links use descriptive anchor text.
- Orphan pages are linked or intentionally removed.
- Internal links do not point to redirects, 404s, `noindex` pages, or blocked URLs.
- Hub pages connect related clusters and pass users to the next useful page.
- Crawl budget is not wasted on low-value parameters, internal search, or duplicate archives.
- Contextual body links exist at a useful rate; template navigation alone is not enough for discovery or cluster strength.

## International SEO

Check:

- `hreflang` is reciprocal and uses valid language or language-region codes.
- Every hreflang cluster has a self-reference and a sensible `x-default`.
- Canonicals point to the same language version, not across languages.
- Language and country targeting match content, currency, and intent.
- Machine-translated pages are reviewed for quality and are not thin duplicates.

## Performance and page experience

Check the SEO-relevant parts:

- TTFB and server response stability.
- LCP, INP, and CLS in field data; use lab data only as a diagnostic.
- Render-blocking CSS/JavaScript, oversized images, font loading, and third-party scripts.
- Mobile usability, tap targets, viewport configuration, and intrusive interstitials.
- HTTPS, mixed content, and certificate issues.
- Crawl capacity: measure representative templates at moderate concurrency and report p50/p90/max, timeouts, and 429/5xx, not only cached single-request TTFB.

Do not prescribe a performance tactic without checking whether it changes crawlability, rendering, or layout stability.

## Triage

| Severity | Meaning | Examples |
|---|---|---|
| Critical | Pages cannot be crawled or indexed, or the site is untrustworthy | Accidental `noindex`, robots block, malware, broken canonical host, server-wide 5xx |
| High | Large traffic or revenue at risk | Redirect chains on main templates, duplicate canonicals, mobile content parity, broken pagination |
| Medium | Material but bounded opportunity | Orphan pages, weak internal links, thin archives, slow TTFB on key templates |
| Low | Polish or hygiene | Minor metadata inconsistencies, non-critical 404s, cosmetic link text |

For each finding, record: affected template/URLs, evidence, first-seen date, severity, traffic or revenue exposure, fix, owner, and verification method.
