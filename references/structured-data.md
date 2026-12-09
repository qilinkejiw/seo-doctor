# Structured Data

Use this reference for JSON-LD, rich-result eligibility, entity markup, and validation.

## Principles

- Mark up content that is visible to users.
- Use the most specific type that accurately describes the page.
- Include required properties first; add recommended properties only when they are true and maintained.
- Keep one primary entity per page and connect related entities with `@id` when useful.
- Do not mark up fake reviews, prices, availability, authors, or FAQs.
- Do not add multiple competing entities for the same thing on one page.
- `wordCount`, dates, author, publisher, image, price, and ratings must match what the page actually shows; do not emit stale or hard-coded values after bulk edits.
- Use the same entity name, URL, and identifiers across pages and profiles; keep `sameAs` links real and current.

## Common page types

| Page | Typical types | Notes |
|---|---|---|
| Article or guide | `Article`, `BlogPosting`, `NewsArticle` | Include headline, author, datePublished, dateModified, image, publisher |
| Product | `Product`, `Offer` | Price, currency, availability, condition, and shipping must match the page |
| Local business | `LocalBusiness` or a subtype | Name, address, phone, hours, geo, and service area |
| Organization | `Organization` | Name, url, logo, sameAs, contact point |
| Breadcrumb | `BreadcrumbList` | Match the visible breadcrumb trail |
| FAQ | `FAQPage` | Only for genuine question-and-answer content; do not use for ads or thin content |
| How-to | `HowTo` | Steps, tools, and time must match the visible instructions |
| Event | `Event` | Start/end dates, location, offers, and status must be current |
| Video | `VideoObject` | Thumbnail, duration, upload date, and content URL |
| Recipe | `Recipe` | Ingredients, instructions, yield, time, and nutrition only if visible |
| Course | `Course` | Provider, name, description, and offers when applicable |

Search engines do not guarantee rich results even with valid markup. Eligibility also depends on query, locale, device, and policy.

## Validation workflow

1. Extract JSON-LD from the rendered page.
2. Check JSON syntax and required properties.
3. Compare every property with visible content.
4. Check URLs, dates, prices, currency, and identifiers.
5. Validate with the search engine’s official rich-results tool.
6. Re-check after templates, pricing, or content changes.

`scripts/seo_audit.py` performs a lightweight required-field check for common types; it does not replace the official rich-results validator.

## Common mistakes

- Marking up content that is hidden or absent.
- Using `FAQPage` for marketing copy that is not a real FAQ.
- Multiple `Organization` nodes with conflicting names or URLs.
- `Product` offers that omit price, currency, or availability.
- Review markup on self-serving pages without genuine reviews.
- Dates that update automatically without a real content change.
- `wordCount` or reading-time values that are hard-coded and no longer match the body.
- `@id` values that change on every render.
- Injecting JSON-LD through a tag manager in a way that is not present to crawlers.

## Minimal examples

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Example title",
  "datePublished": "2026-01-15",
  "dateModified": "2026-02-01",
  "author": {"@type": "Person", "name": "Example Author"},
  "publisher": {"@type": "Organization", "name": "Example Publisher"}
}
```

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Example product",
  "offers": {
    "@type": "Offer",
    "price": "49.00",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock"
  }
}
```

Use the official validator for the target search engine before shipping. Keep examples generic; replace placeholders with real, visible values.
