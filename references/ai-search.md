# AI Search Readiness

Use this reference for AI overviews, answer engines, citation readiness, and AI crawler access.

## What changes

AI-generated answers can reduce clicks for simple queries and increase clicks for complex, high-trust, or transactional queries. The goal is not to “optimize for a model”; it is to be easy to retrieve, verify, and cite.

## Practical checks

- Primary content is available in HTML without interaction.
- Key facts are stated plainly and close to the question they answer.
- Pages have clear authorship, dates, sources, and methodology where trust matters.
- Entities are named consistently across the site and external profiles.
- Content includes original data, examples, comparisons, or first-hand experience.
- Important pages are crawlable by the search engine and by AI crawlers the site chooses to allow.
- Structured data matches visible content.
- Internal links connect related questions and canonical resources.
- Snippets and headings answer the query directly, then add nuance.

## Crawler access

Decide deliberately which AI crawlers may access the site. Check `robots.txt`, bot challenges, rate limits, and terms. Do not block a crawler by accident while expecting citation.

`llms.txt` is an emerging convention, not a standard ranking factor. Treat it as an optional experiment, not a substitute for crawlable content and clear information architecture.

Verify crawler access with real IPs or reverse DNS where possible, not only user-agent strings. For log-based bot measurement or environments without Search Console, read [operations-and-measurement.md](operations-and-measurement.md).

## Measurement

Track:

- Branded search and direct traffic alongside organic clicks.
- Queries where AI answers appear; use SERP monitoring where available.
- Citation or referral traffic from answer engines, if measurable.
- Conversion quality, not just sessions.

Do not fabricate “AI visibility scores”. If a third-party tool provides one, treat it as directional and document its method.
