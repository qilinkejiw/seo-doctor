# Operations and Measurement Without Perfect Data

Use this reference when Search Console or analytics are unavailable, when verifying deletions, redirects, or cache changes, or when building repeatable SEO operations.

## Evidence hierarchy

1. Rendered page and response headers.
2. Sitemap, robots, canonical, and internal-link consistency.
3. Verified bot logs.
4. Webmaster tools such as Search Console, Bing, Baidu, or Yandex.
5. Analytics and rank-tracking tools.

Logs prove crawl, not index. State that distinction explicitly.

## No Search Console fallback

- Verify bots by IP or reverse DNS, not user agent alone; separate verified search bots from spoofed traffic.
- Track requests by status, URL pattern, bot, and section; watch 404/410/5xx/429 and sitemap/robots fetches.
- Use whichever webmaster tools are reachable; submit sitemaps and use IndexNow or engine-specific submission APIs where supported.
- Use server logs for crawl frequency and response time, and webmaster tools for index and query data where available.
- Do not infer rankings from crawl volume.

## Deletion and 404 registry

Before deleting or merging URLs, export: URL, status, last crawl, internal links, external links, traffic, and intended replacement.

- Keep: no change.
- Replace: 301 to the closest equivalent.
- Retire: 410 or an intentional 404 policy.

After deployment, monitor logs and webmaster reports. A CMS trash bin is not a redirect plan.

## Cache, service worker, and bot challenge verification

- Test origin, CDN, object cache, and browser cache separately; use a clean profile and a cache-busting query.
- After deletion or redirect, verify the old URL from a fresh client, not only from the CMS.
- Check service worker or page caches and purge them when needed.
- Verify bot challenges and WAF rules allow verified search and AI crawlers; do not let a challenge silently return 429/403 to them.
- Exclude analytics and collector endpoints from crawl paths where possible.

## Crawl capacity

- Measure representative templates at moderate concurrency; report p50/p90/max, timeouts, and 429/5xx.
- Test cache-stampede behavior after a purge and on a cold cache.
- Separate lab Core Web Vitals from crawl capacity; a fast cached page can still time out under crawl load.

## Change management

For every material change, record: date, owner, URL set, reason, expected effect, rollback, and verification.

- Snapshot before: status, indexability, canonical, title/description, sitemap membership, internal links.
- After: rerun the same checks and compare; purge caches; confirm with logs or webmaster tools.
- Keep a small regression suite for templates and high-value URLs.
- Bound batch operations; avoid full reindexes or mass rewrites during peak crawl or traffic unless required.
