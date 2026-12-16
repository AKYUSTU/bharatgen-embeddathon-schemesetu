# Data sources and provenance

The prototype uses a small hand-curated set of short passages from official Government of India scheme pages and guidelines. It does not crawl or mirror government websites. Every result links to its primary source, and users are told to confirm current rules there.

The passages were checked against the public sources on 16 December 2026. **Reuse terms have not yet been reviewed.** This is a prototype corpus, not a legal conclusion that the excerpts may be redistributed. Check each source's terms and obtain permission or replace the passage with a permitted public dataset before broad deployment.

## Not included: myScheme

- **Portal:** https://www.myscheme.gov.in/
- **Operator:** Digital India Corporation, Ministry of Electronics & IT, Government of India.
- **Relevant content:** Scheme eligibility, benefits, application procedure, required documents, FAQs, and links to official application portals.
- **Why useful:** One-stop discovery of central and state/UT schemes with structured information and source links.
- **Access findings:** The public website loaded on 16 December 2026. A transient “Something went wrong” message appeared in the fetched page alongside usable public content.
- **Decision:** Not used. Review terms, robots directives, API/access conditions, and redistribution rights before any future use. Do not bypass rate limits, authentication, or technical restrictions.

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

## Included passages

| Passage IDs | Scheme | Primary source | Publisher | Content checked | Terms |
|---|---|---|---|---|---|
| `pm-kisan-annual-support`, `pm-kisan-installments` | PM-KISAN | [Revised PM-KISAN Operational Guidelines](https://pmkisan.gov.in/Documents/RevisedPM-KISANOperationalGuidelines(English).pdf) | Department of Agriculture & Farmers Welfare, Government of India | Public operational-guideline excerpts; confirm current eligibility and payment rules on the portal | Not reviewed |
| `pm-kisan-ekyc` | PM-KISAN | [Official PM-KISAN portal](https://pmkisan.gov.in/) | Department of Agriculture & Farmers Welfare, Government of India | Portal notice said eKYC is mandatory for registered farmers | Not reviewed; notice may change |
| `pmfby-overview`, `pmfby-self-application`, `pmfby-claim-status` | PMFBY | [Official PMFBY portal](https://www.pmfby.gov.in/) | Pradhan Mantri Fasal Bima Yojana, Government of India | Public scheme description and Farmer Corner labels; no policy terms or premium rates are asserted | Not reviewed |
| `kcc-low-interest-credit` | KCC / MISS | [Department KCC/MISS page](https://agriwelfare.gov.in/offerings/schemes-services/kcc) | Department of Agriculture & Farmers Welfare, Government of India | Public description of concessional short-term crop credit and timely repayment incentive | Not reviewed |

The short, original paraphrases embedded and displayed by the product are stored in [`data/schemes.json`](../data/schemes.json), alongside source links and access dates. They summarize factual scheme details and are not presented as quotations. No full government document is bundled. The English-source corpus is used to test Hindi-to-English retrieval; the interface's Hindi labels are not machine-translated.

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
| `pm-kisan` | Pradhan Mantri Kisan Samman Nidhi | Land-holding farmer families under scheme rules | https://pmkisan.gov.in/ | Curated prototype | Read current conditions at the official portal |
| `pmfby` | Pradhan Mantri Fasal Bima Yojana | Farmers seeking crop insurance information | https://www.pmfby.gov.in/ | Curated prototype | Availability and reporting rules vary by season/state |
| `kcc` | Kisan Credit Card / Modified Interest Subvention Scheme | Farmers seeking short-term crop credit | https://agriwelfare.gov.in/offerings/schemes-services/kcc | Curated prototype | Verify rates, eligibility, and lender conditions |

## Exclusion log

Record excluded sources and the reason, so judges can see that the corpus was curated rather than scraped indiscriminately.

| URL | Reason excluded | Date |
|---|---|---|
| — | — | — |
