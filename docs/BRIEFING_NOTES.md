# Event decisions and open questions

## Confirmed participant context

- Participant: Aniket Yadav.
- Mode: **Solo, online**.
- Briefing: **Not available to the participant; no dependency on briefing clarifications**.
- Build window: 16 December 2026, 18:00 IST to 17 December 2026, 18:00 IST.
- API access: expected by email at 18:00 IST on 16 December.
- Submission: one link, submitted once by the team leader before 18:00 IST on 17 December.
- Product languages: Hindi and English.

## Published judging criteria

The full scoring weights are not available. Do not invent weights. Optimise for:

| Criterion | Planned evidence |
|---|---|
| How useful it is and how well it serves India | A specific user group, genuine Hindi/English need, official Indian sources, mobile usability |
| Whether it works end to end | Fresh setup, reproducible indexing, live flow, API-error and no-match handling |
| Quality of results | Top-1, Recall@3, Recall@5, MRR, per-language results, BM25 baseline, failure analysis |
| How clearly it is explained | README, architecture, model-call register, two-minute demo, reproducible evaluation |

## Confirmed rules

- Param 2 Embedding is the only runtime AI model.
- No LLMs, other embedding models, or re-rankers may run inside the product.
- AI coding tools are allowed during development.
- The README must list every model call; a hidden call leads to disqualification.
- API access is for the registered team only and must not be shared.
- Work must be original; open-source libraries and public datasets may be used with credit.
- A live demo is optional; code, README, and a short evaluation are required.

## Questions for the API documentation or official help desk

These do not block planning, but must be resolved before or during implementation:

1. What are the authentication method, base URL, and embedding model/deployment name?
2. What are the embedding dimensions, maximum input length, batch limit, and rate limits?
3. Does the API return embeddings in the same order as the input batch?
4. What error format and retry behaviour should the client expect?
5. Can cached embeddings be submitted, or must judges reproduce indexing?
6. Is a public deployment required, or is a local demonstration sufficient?
7. Are manually prepared evaluation queries and a deterministic BM25 baseline acceptable?
8. Are there any restrictions on hosting a demo outside India?

## Product decisions

| Decision | Status | Reason |
|---|---|---|
| Solo online entry | Confirmed | Participant context |
| Hindi + English | Confirmed | Fluent-speaker validation available; genuine cross-lingual retrieval |
| Source-grounded scheme navigator | Selected | High user value, measurable retrieval, no LLM required |
| Small and marginal farmers | Selected focus | Clear audience, strong official sources, Hindi-English relevance |
| Param 2 Embedding only | Confirmed | Event rule and product design |
| BM25 baseline | Planned | Demonstrates lexical versus semantic retrieval without another AI model |
| Exact scoring weights | Unknown | Not available; optimise for published criteria rather than inventing weights |

## Submission checklist

- Repository URL: https://github.com/AKYUSTU/bharatgen-embeddathon-schemesetu
- Repository is public: yes.
- Internal submission target: 17 December 2026, 16:30 IST.
- Final deadline: 17 December 2026, 18:00 IST.
- API key is excluded from Git: yes.
- Final implementation matches the model-call register: pending.
- Evaluation and failure analysis complete: pending.
- Fresh-machine setup verified: pending.
- Repository checked in a private browser: pending.
