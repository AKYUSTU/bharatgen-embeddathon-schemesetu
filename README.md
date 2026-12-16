# SchemeSetu

**A source-grounded, multilingual government-scheme navigator for BharatGen Embeddathon 2026.**

> A citizen describes their situation in Hindi or English and finds relevant verified government schemes, with official eligibility passages, document checklists, and application links.

**Status:** Pre-event planning and environment setup. Product implementation begins at 18:00 IST on 16 December 2026, as required by the event rules.

**Repository:** https://github.com/AKYUSTU/bharatgen-embeddathon-schemesetu

---

## The problem

Government scheme information is fragmented across portals and documents. Scheme names and eligibility language often differ from the words citizens use, and information may be available in a language the citizen does not read comfortably.

SchemeSetu is designed to let a user describe a real situation—such as needing crop insurance, a business loan, or social-security support—and retrieve the most relevant official passages without requiring exact keyword matches.

## The user

The initial focus will be one clearly defined audience selected after the Embeddathon briefing. Candidate audiences:

- Small and marginal farmers.
- Women entrepreneurs and micro-business owners.
- Construction or unorganised-sector workers.

We will cover a manageable collection of schemes exceptionally well rather than attempting to index every Indian government scheme.

## What the product will do

1. Accept a situation or need in **Hindi or English**.
2. Accept optional structured details such as state, age, occupation, or income band.
3. Embed the query using **Param 2 Embedding**.
4. Compare it with cached Param 2 embeddings of official scheme passages.
5. Apply deterministic eligibility filters only where reliable structured data exists.
6. Show ranked results with:
   - Scheme name.
   - Exact official passage supporting the match.
   - Eligibility, benefits, and required documents.
   - Official source URL and last-verified date.
   - A clear reminder to verify on the official portal before applying.
7. Return a no-reliable-match state rather than forcing an answer.

The product **finds and displays authoritative content**. It does not generate answers, summaries, translations, or advice.

## Languages

- English.
- Hindi, with queries and relevance judgments validated by a fluent speaker.
- Param 2 Embedding supports 22 Indian languages and English, but we will only claim support for languages we actually evaluate.

## Planned architecture

```text
Hindi/English query
        |
        v
FastAPI backend
        |
        v
Param 2 Embedding API -----> query embedding
        |
        v
Cosine similarity over cached passage embeddings
        |
        v
Deterministic eligibility filters
        |
        v
Ranked official passages + citations + source links
        |
        v
Lightweight mobile-responsive web interface
```

The corpus is indexed once and cached. The application does not re-embed documents on every restart.

## Model-call register

This table will be updated to match the final implementation exactly.

| Call | Model | Purpose | When it runs |
|---|---|---|---|
| Passage embedding | Param 2 Embedding | Embed official source passages | During indexing or when the corpus changes |
| Query embedding | Param 2 Embedding | Retrieve relevant passages | When a user searches |

**No other AI model runs inside the product.** In particular, the product will not use:

- An LLM or chatbot.
- Another embedding model.
- A neural re-ranker or cross-encoder.
- AI translation.
- AI-generated summaries.
- Hidden third-party AI calls.

AI coding tools may be used during development, but they are not runtime dependencies.

## Data principles

- Prefer authoritative government portals and official scheme documents.
- Preserve source URLs, document titles, headings, and verification dates.
- Record dataset/document licences and attribution.
- Do not scrape private or authenticated information.
- Do not collect user personal data for the demonstration.
- Do not present retrieved text as legal or financial advice.

See [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) for candidate sources and verification notes.

## Evaluation plan

We will publish the evaluation dataset, script, saved outputs, and honest failure analysis.

### Test coverage

- Hindi and English queries.
- Hindi queries retrieving English source documents.
- Paraphrases and code-mixed queries where natural.
- Spelling mistakes and informal wording.
- Short and detailed situation descriptions.
- Ambiguous and out-of-scope queries.
- Eligibility edge cases.

### Metrics

- Top-1 accuracy.
- Recall@3 and Recall@5.
- Mean reciprocal rank (MRR).
- Per-language and cross-lingual results.
- Median and p95 latency.
- Appropriate no-match rate.
- End-to-end task success with real users.

### Baseline

Param 2 semantic retrieval will be compared with a deterministic BM25/keyword baseline. BM25 is a lexical retrieval algorithm, not another AI model.

Evaluation results will be populated only after running the actual implementation. No scores or user feedback will be fabricated.

## Technology

- Python 3.12.
- FastAPI.
- Lightweight HTML/CSS/JavaScript interface.
- NumPy for vector operations.
- BM25 for the lexical evaluation baseline only.
- pytest, Ruff, and mypy for verification.

## Setup

### Prerequisites

- Python 3.12.
- [uv](https://docs.astral.sh/uv/).
- Param 2 Embedding event API access.

### Install

```powershell
uv sync --group dev
Copy-Item .env.example .env
```

Fill `.env` locally with the event API details. Never commit or share the API key.

### Verify the environment

```powershell
uv run python -c "import fastapi, numpy, httpx; print('environment ready')"
uv run pytest
uv run ruff check .
uv run mypy src
```

### Run the application

Run instructions will be finalised after API validation and product implementation.

## Project structure

```text
.
├── data/
│   ├── evaluation/       # Queries, relevance labels, and saved results
│   ├── raw/              # Local source documents; not committed
│   ├── cache/            # Cached embeddings; not committed
│   └── index/            # Generated retrieval index; not committed
├── docs/
│   ├── BRIEFING_NOTES.md # Official scoring and event clarifications
│   └── DATA_SOURCES.md   # Source provenance and verification
├── scripts/              # Indexing and evaluation commands
├── src/schemesetu/       # Application modules
├── tests/                # Automated tests
├── EMBEDDATHON_GAME_PLAN.md
├── pyproject.toml
└── README.md
```

## Compliance checklist

- [x] Param 2 Embedding is the only planned runtime AI model.
- [x] No LLM, chatbot, AI translation, or AI summarisation is planned.
- [x] API key is excluded from Git.
- [x] Source provenance and attribution will be documented.
- [ ] Final implementation matches the model-call register.
- [ ] Evaluation and failure analysis are complete.
- [ ] Fresh-machine setup has been verified.
- [ ] Repository access has been checked in a private browser.

## Credits and licence

Built for BharatGen Embeddathon 2026 at Techfest, IIT Bombay. Open-source libraries and public datasets will be credited in the final submission.

Source code is released under the [MIT License](LICENSE). Government documents and datasets remain subject to their respective terms.
