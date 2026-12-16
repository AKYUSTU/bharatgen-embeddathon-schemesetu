# SchemeSetu

**A source-grounded Hindi-English farmer-scheme navigator for BharatGen Embeddathon 2026.**

> A citizen describes their situation in Hindi or English and finds relevant farmer-scheme information with cited passages and direct links to official sources.

**Status:** Working prototype tested with the event Param 2 API. Evaluation is preliminary; source reuse terms and Hindi relevance labels still need review.

**Repository:** https://github.com/AKYUSTU/bharatgen-embeddathon-schemesetu

---

## The problem

Government scheme information is fragmented across portals and documents. Scheme names and eligibility language often differ from the words citizens use, and information may be available in a language the citizen does not read comfortably.

SchemeSetu is designed to let a user describe a real situation—such as needing crop insurance, a business loan, or social-security support—and retrieve the most relevant official passages without requiring exact keyword matches.

## The user

The initial audience is small and marginal farmers. The prototype covers a deliberately small set of central schemes rather than claiming to index every Indian government programme.

## What the product will do

1. Accept a situation or need in **Hindi or English**.
2. Embed the query using **Param 2 Embedding**.
3. Compare it with cached Param 2 embeddings of official scheme passages.
4. Show ranked results with:
   - Scheme name and the closest matching source passage.
   - Official source URL, publisher, and access date.
   - A clear reminder to verify current eligibility and rules on the official portal.
5. Return a no-reliable-match state rather than forcing an answer.

The product **finds and displays short, source-attributed passages**. It does not generate answers, summaries, translations, eligibility decisions, or advice. Results are starting points, not confirmation of eligibility.

## Languages

- English.
- Hindi-to-English retrieval queries; the current query labels and phrasing have not yet been independently reviewed.
- Param 2 Embedding supports 22 Indian languages and English, but we will only claim support for languages we actually evaluate.

## Voice input and privacy

Users can dictate into the search box with their device's voice typing (for example, Windows voice typing or a phone keyboard microphone). SchemeSetu does not request microphone access or process audio; the device's dictation feature supplies text, which is sent to Param 2 only when the user submits a search. Dictation processing is handled by the user's device or operating-system provider and is outside SchemeSetu.

## Architecture

```text
Browser → FastAPI → Param 2 Embedding API (query vector)
                         ↓
              cosine similarity against
          locally cached Param 2 passage vectors
                         ↓
        one best cited passage per scheme → browser
```

The corpus is indexed once and cached. The application does not re-embed documents on every restart.

## Model-call register

This table lists the complete runtime model-call surface.

| Call | Model | Purpose | When it runs |
|---|---|---|---|
| Passage embedding | Param 2 Embedding | Embed the curated official-source passages | First search or `scripts/build_index.py`; reused from local cache |
| Query embedding | Param 2 Embedding | Retrieve relevant passages | Once per search request |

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

See [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) for sources, provenance, and outstanding terms review.

## Evaluation plan

We will publish the evaluation dataset, script, saved outputs, and honest failure analysis.

### Test coverage

- Hindi and English queries.
- Hindi queries retrieving English source documents.
- Direct and paraphrased requests.
- Out-of-scope requests that should return no reliable match.

Spelling mistakes, code-mixed language, eligibility edge cases, and human task-success studies remain future evaluation work.

### Metrics

- Top-1 accuracy.
- Recall@3 and Recall@5.
- Mean reciprocal rank (MRR).
- Per-language and cross-lingual results.
- Out-of-scope false-positive rate after the configured no-match threshold.
- Per-query similarity scores and a diagnostic threshold candidate when in-scope and out-of-scope score ranges are separated.

Latency and end-to-end success with real users are not measured yet.

### Baseline

Param 2 semantic retrieval will be compared with a deterministic BM25/keyword baseline. BM25 is a lexical retrieval algorithm, not another AI model.

`data/evaluation/queries.json` is an initial author-curated development set. Its labels and Hindi phrasing have not yet been independently reviewed. The example configuration uses a 0.635 no-match threshold. Evaluation before the latest corpus paraphrasing pass reported 16/16 in-scope top-1 results and 0/3 out-of-scope false positives on query dataset version 0.2.0. Because the source passages have since changed, those measurements are stale; rebuild the index and rerun evaluation before reporting results. The threshold is provisional and the dataset is small.

The evaluator's threshold candidate is a diagnostic derived from this small labeled set, not an automatic production setting. Review the scored queries, add and independently label out-of-scope and in-scope cases, then validate any threshold change before submission. No scores or user feedback are fabricated.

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

Fill `.env` locally with the official event API base URL, the Param 2 model identifier, and your API key. Never commit or share the API key. Do not guess the model identifier or use another model.

### Verify the environment

```powershell
uv run python -c "import fastapi, numpy, httpx; print('environment ready')"
uv run pytest
uv run ruff check .
uv run mypy src
```

### Run the application

Set the API key, base URL and exact Param 2 model identifier in `.env`, using the values in the official event API instructions. Do not copy the key into `.env.example` or share it.

Start the app in PowerShell:

```powershell
uv run python scripts/run_app.py
```

Open `http://127.0.0.1:8000`. The key stays on the backend; it is never sent to the browser. The service does not silently fall back to another model or to keyword search if Param 2 is unavailable.

Build the passage cache or run the evaluation:

```powershell
uv run python scripts/build_index.py
uv run python scripts/evaluate.py
```

The evaluation writes measured output to `data/evaluation/results.json`. The test suite uses mocked Param 2 responses and does not make model calls.

## Project structure

```text
.
├── data/
│   ├── schemes.json      # Short cited passages from official scheme sources
│   ├── evaluation/       # Queries, relevance labels, and saved results
│   ├── raw/              # Local source documents; not committed
│   ├── cache/            # Cached embeddings; not committed
│   └── index/            # Generated retrieval index; not committed
├── docs/
│   ├── BRIEFING_NOTES.md # Published rules and known unknowns
│   └── DATA_SOURCES.md   # Source provenance and verification
├── scripts/              # App startup, indexing, and evaluation commands
├── src/schemesetu/       # Application modules
├── tests/                # Automated tests
├── EMBEDDATHON_GAME_PLAN.md
├── LICENSE
├── pyproject.toml
└── README.md
```

## Compliance checklist

- [x] Param 2 Embedding is the only planned runtime AI model.
- [x] No LLM, chatbot, AI translation, or AI summarisation is planned.
- [x] API key is excluded from Git.
- [x] Source provenance and attribution will be documented.
- [x] Implementation has only the documented Param 2 embedding call paths.
- [x] Official endpoint and model identity have been verified against event instructions.
- [ ] Evaluation and failure analysis are complete.
- [ ] Fresh-machine setup has been verified with event API access.
- [ ] Repository access has been checked in a private browser.

## Credits and licence

Built for BharatGen Embeddathon 2026 at Techfest, IIT Bombay. Open-source libraries and public datasets will be credited in the final submission.

Source code is released under the [MIT License](LICENSE). Government documents and datasets remain subject to their respective terms.
