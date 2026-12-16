# Candidate data sources and provenance

No source is approved until its content, terms, and relevance have been checked. This file records research only; it does not mean that a source has been scraped or included in the product.

## Primary candidate: myScheme

- **Portal:** https://www.myscheme.gov.in/
- **Operator:** Digital India Corporation, Ministry of Electronics & IT, Government of India.
- **Relevant content:** Scheme eligibility, benefits, application procedure, required documents, FAQs, and links to official application portals.
- **Why useful:** One-stop discovery of central and state/UT schemes with structured information and source links.
- **Access findings:** The public website loaded on 16 December 2026. A transient “Something went wrong” message appeared in the fetched page alongside usable public content.
- **Before use:** Review terms, robots directives, API/access conditions, and whether content may be redistributed. Do not bypass rate limits, authentication, or technical restrictions.
- **Fallback:** If bulk access is not permitted, manually curate a small number of official scheme pages and link to them rather than republishing their full content.

## Authoritative scheme/department sources to investigate

| Area | Official source | Candidate use |
|---|---|---|
| Agriculture and farmer welfare | https://agriwelfare.gov.in/ | Scheme guidelines and official documents |
| PM-KISAN | https://pmkisan.gov.in/ | Official scheme information and source links |
| Crop insurance | https://pmfby.gov.in/ | Eligibility, coverage, documents, and application information |
| Open Government Data | https://data.gov.in/ | Public datasets with explicit metadata and licences |
| National Portal of India | https://www.india.gov.in/ | Discovery of official government services and departments |
| myScheme | https://www.myscheme.gov.in/ | Structured scheme discovery and official application links |

## Selection rules

1. Prefer the department or scheme’s own website for final verification.
2. Use a secondary portal only to discover schemes; verify important claims against the primary source.
3. Record the exact URL, title, publisher, publication/update date, access date, and licence/terms.
4. Do not include content from blogs, coaching sites, or unsourced summaries as authority.
5. Do not treat a search snippet as evidence.
6. Preserve contradictory or outdated information as a data-quality issue; do not silently merge it.
7. Keep the corpus small enough for manual verification.

## Proposed metadata

```json
{
  "scheme_id": "stable-slug",
  "title": "Official scheme title",
  "publisher": "Department or ministry",
  "jurisdiction": "central or state/UT",
  "source_url": "https://official.example/...",
  "document_url": "https://official.example/...pdf",
  "source_type": "html or pdf",
  "language": "en or hi",
  "published_or_updated": "YYYY-MM-DD or unknown",
  "accessed_at": "YYYY-MM-DD",
  "licence_or_terms": "URL or notes",
  "verification_status": "candidate, verified, or excluded"
}
```

## Corpus candidates

| Scheme ID | Official title | Audience | Primary URL | Status | Notes |
|---|---|---|---|---|---|
| TBC | TBC | TBC | TBC | Candidate | Select after briefing and terms review |

## Exclusion log

Record excluded sources and the reason, so judges can see that the corpus was curated rather than scraped indiscriminately.

| URL | Reason excluded | Date |
|---|---|---|
| — | — | — |
