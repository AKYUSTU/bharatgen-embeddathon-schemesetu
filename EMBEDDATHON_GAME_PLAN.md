# BharatGen Embeddathon 2026 — Winning Execution Plan

## The objective

Build a small, reliable product for a clearly defined Indian user group. It must:

1. Solve a painful, frequent problem.
2. Use Param 2 Embedding as the **only** AI model.
3. Work end to end in at least two languages.
4. Return source-grounded content rather than generated answers.
5. Include a real evaluation with measured results and honest failure cases.
6. Be understandable to a judge within two minutes.

No plan can guarantee a prize. The best strategy is to maximise usefulness, result quality, reliability, and clarity while keeping the scope achievable in 24 hours.

---

## Immediate priorities — 16 December

Current planning window: approximately 2:15 pm to 6:00 pm IST.

### Before the 4:00 pm briefing

- [ ] Confirm whether you are participating alone or with your registered teammate.
- [ ] Confirm the team leader and the email address used for API access.
- [ ] Complete the additional participant-details form mentioned in the event description.
- [ ] Join the WhatsApp group and save the agenda/live-session links.
- [ ] Keep your Techfest registration details and Team ID accessible.
- [ ] Test Google Meet, internet access, power backup, and your development machine.
- [ ] If attending on campus, keep photo ID and Techfest pass ready.
- [ ] Shortlist two ideas, but do not lock the final scope before hearing the scoring.
- [ ] Identify public, authoritative data sources and record their URLs and licences.
- [ ] Write 15–20 realistic test queries in the languages you can personally verify.
- [ ] Prepare a simple wireframe: search input → ranked results → source detail.
- [ ] Eat properly and plan sleep; do not begin the 24 hours already exhausted.

### At the compulsory 4:00 pm briefing

Record the answers to these questions:

- What is the exact scoring rubric and weight of each criterion?
- Are there additional constraints on data, languages, deployment, or API usage?
- What are the API rate limits, batch limits, embedding dimensions, and input limits?
- Is document indexing expected to happen during the event only?
- Are pre-existing public datasets and manually prepared translations acceptable?
- What repository visibility and submission format are required?
- Is a deployed demo expected, or is a local demonstration sufficient?
- How will judges access private repositories or live demos?

Change the plan if the revealed rubric rewards something different. Do not invent scoring weights before the briefing.

### From 5:00 to 6:00 pm

- [ ] Finalise one idea and one primary user group.
- [ ] Freeze the must-have feature list.
- [ ] Create the repository and README/evaluation templates.
- [ ] Install only familiar, general-purpose development tools.
- [ ] Prepare a `.env.example`, but never commit the real API key.
- [ ] Set alarms for the 6:00 pm start and for submission checkpoints.
- [ ] Keep the official API documentation open.
- [ ] Do not begin product implementation before the permitted 6:00 pm start.

---

## Recommended product: a focused, source-grounded scheme navigator

Working title: **SchemeSetu**.

### One-sentence promise

“A citizen describes their situation in their own language and instantly finds the most relevant verified government schemes, with eligibility details and official source links.”

### Differentiate it from a generic scheme chatbot

Do not build “search every government scheme using AI.” That is likely to be common and difficult to perfect.

Instead:

- Serve one specific audience, such as small farmers, women entrepreneurs, students with disabilities, construction workers, or senior citizens.
- Cover a manageable, verified collection of schemes exceptionally well.
- Support at least two languages you can evaluate properly.
- Combine semantic retrieval with deterministic eligibility filters.
- Show the exact official passage supporting each result.
- Explain matches using metadata and retrieved text, not generated prose.
- Provide official application links and document checklists.
- Handle “no reliable match” instead of forcing an answer.
- Make the interface usable on a low-cost phone and slow connection.

### Core user flow

1. User enters a need in Hindi, English, Tamil, Marathi, or another supported language.
2. User optionally supplies structured facts such as state, age, occupation, or income band.
3. Param 2 Embedding embeds the query.
4. The product compares it with cached Param 2 embeddings of official scheme passages.
5. Deterministic filters remove clearly ineligible schemes where reliable structured data exists.
6. The product displays the top results with:
   - scheme name;
   - relevant official passage;
   - eligibility, benefit, and required documents;
   - source URL and last-verified date;
   - a clear “check official source before applying” notice.
7. If confidence is weak or sources conflict, the product says so and asks the user to refine the query.

### Why this is a strong option

- It has obvious value for users in India.
- Cross-lingual retrieval is central, not a decorative feature.
- Official documents provide authoritative, citable content.
- Retrieval quality can be measured objectively.
- It does not require an LLM to generate answers.
- A polished search-and-detail interface is achievable within 24 hours.

### Backup idea

A multilingual citizen-complaint router and duplicate detector is a strong backup if you already have a good labelled dataset. It can demonstrate department routing, semantic duplicate detection, and cross-lingual clustering. Do not choose it merely because it sounds novel; poor or synthetic data will weaken the entry.

---

## Technical architecture

Use the stack you already know. A sensible default is Python, FastAPI, a lightweight HTML/JavaScript interface, SQLite or JSON metadata, and NumPy for vector operations. A separate vector database is unnecessary for a small corpus.

### Data pipeline

1. Collect a modest set of authoritative documents.
2. Extract clean text while preserving headings and source URLs.
3. Split documents by meaningful sections rather than arbitrary giant blocks.
4. Store each passage with metadata:
   - scheme/document ID;
   - title;
   - section heading;
   - passage text;
   - source URL;
   - state/central scope;
   - eligibility metadata;
   - verification date.
5. Generate passage embeddings with Param 2 Embedding.
6. Cache embeddings and metadata locally.
7. Embed each new query with Param 2 Embedding.
8. Rank with cosine similarity or normalised dot product.
9. Apply deterministic filters and return source-grounded results.

### Must-have features

- Text search in at least two languages.
- Ranked results with citations.
- Scheme/source detail view.
- Basic structured filters where data supports them.
- Empty, loading, error, and no-match states.
- Cached index so the application does not re-embed the corpus on every restart.
- Mobile-responsive interface.
- Reproducible setup and evaluation commands.

### Features to avoid unless everything else is finished

- User accounts.
- Payments.
- Live government API integrations.
- Maps without a genuine need.
- Chat interfaces.
- Automatic translation.
- AI-generated summaries.
- Recommendation feeds.
- Admin dashboards.
- Support for ten languages you cannot evaluate.
- A large crawler that sacrifices data quality for document count.

---

## Model-call compliance

The README must contain a complete model-call register.

| Call | Model | Purpose | When it runs |
|---|---|---|---|
| Passage embedding | Param 2 Embedding | Index official source passages | During indexing or when the corpus changes |
| Query embedding | Param 2 Embedding | Retrieve relevant passages | When a user searches |

If the final product makes any additional model call, document it. If it makes no additional call, state that explicitly.

### Prohibited inside the product

- LLMs or chatbots.
- Other embedding models.
- Cross-encoder or neural re-rankers.
- Hidden calls to hosted AI services.
- AI translation services.
- AI-generated summaries.
- “Smart” third-party features that secretly invoke models.

AI coding assistants may be used during development, but they must not become runtime dependencies.

### Sensible precautions

- Keep the API key in an environment variable.
- Add `.env` to `.gitignore`.
- Do not expose the key in browser JavaScript.
- Route API requests through your backend.
- Cache repeated query embeddings where appropriate.
- Record API failures and provide a useful error state.
- Never fabricate an embedding or evaluation result.

---

## Evaluation: the biggest differentiator

A beautiful demo without evaluation is weak. A modest product with rigorous evidence is competitive.

### Build a test set

Prepare 60–100 queries if feasible, with gold-standard relevant documents or passages.

Include:

- Direct English queries.
- Queries in each supported Indian language.
- Cross-lingual cases where the query and source language differ.
- Paraphrases of the same need.
- Code-mixed queries such as Hinglish, if relevant to your users.
- Spelling mistakes and informal wording.
- Short queries and detailed situation descriptions.
- Ambiguous queries.
- Out-of-scope queries that should produce no confident match.
- Eligibility edge cases.

Have fluent speakers verify test queries and relevance labels where possible. Do not claim human validation if it did not happen.

### Metrics

Report at least:

- **Top-1 accuracy:** correct result ranked first.
- **Recall@3:** correct result appears in the top three.
- **Recall@5:** correct result appears in the top five.
- **MRR:** rewards placing the correct result earlier.
- **Per-language results:** expose weak languages instead of hiding them in an average.
- **Cross-lingual versus same-language results.**
- **Median and p95 query latency.**
- **No-match behaviour:** how often the system appropriately declines.
- **End-to-end task success:** whether a test user can find the correct official information.

### Baselines and comparisons

Compare Param 2 retrieval with a simple deterministic keyword-overlap or BM25 baseline. BM25 is a lexical retrieval algorithm, not another AI model. This demonstrates where semantic retrieval helps and where it does not.

Also test:

- With and without structured eligibility filters.
- Different passage sizes, if time permits.
- Cached versus uncached latency, if useful.

### Failure analysis

Include 5–10 genuine failures:

- What was the query?
- What was expected?
- What was returned?
- Why might retrieval have failed?
- What would you improve with more time?

Never remove difficult examples merely to inflate metrics. Judges are more likely to trust an honest evaluation than a suspicious 100% score.

---

## 24-hour build schedule

Adjust this after the briefing. Submit early; the final hour is for emergencies, not development.

### 16 December

**6:00–7:00 pm — API and risk validation**

- Read the official API documentation.
- Make the smallest possible Param 2 request.
- Confirm authentication, response shape, dimensions, limits, and error behaviour.
- Test English plus your chosen Indian languages.
- Save no secrets in source control.
- If the API differs from expectations, adapt immediately.

**7:00–10:00 pm — Data and indexing**

- Finalise the small, verified corpus.
- Clean and section the documents.
- Preserve citations and metadata.
- Generate and cache embeddings.
- Inspect retrieval manually on at least 15 varied queries.

**10:00 pm–1:00 am — Core product**

- Implement query embedding and ranking.
- Add deterministic filters.
- Build the results and source-detail views.
- Complete the primary user journey before adding visual polish.

**1:00–2:00 am — End-to-end checkpoint**

- Test from a fresh process using only documented setup steps.
- Confirm that all displayed claims come from retrieved sources.
- Test API failure, empty query, long query, and no-match behaviour.
- Commit a working version and tag it as a checkpoint.

**2:00–6:00 am — Sleep**

Protect approximately four hours. A working submission is more valuable than an ambitious broken one.

### 17 December

**6:00–9:00 am — Evaluation**

- Run the labelled test set.
- Calculate metrics and per-language results.
- Compare against the lexical baseline.
- Save machine-readable results and charts/tables.
- Select improvements based on observed errors.

**9:00 am–12:00 pm — Quality improvements**

- Fix the highest-impact retrieval and data problems.
- Improve weak citations and metadata.
- Re-run evaluation after every meaningful change.
- Do not add a feature unless the core metrics and flow are stable.

**12:00–2:00 pm — Real-user testing and polish**

- Ask several target-like users to complete realistic tasks.
- Observe where they hesitate or misunderstand.
- Fix mobile layout, readability, loading states, and error messages.
- Record only genuine feedback and outcomes.

**2:00–4:00 pm — Documentation and demo**

- Finish the README.
- Document every model call.
- Include setup, architecture, data sources, licences, evaluation, and limitations.
- Record a short, reliable demonstration.
- Add screenshots in case deployment or networking fails.
- Test setup from a clean environment.

**4:00–5:00 pm — Submission**

- Submit through the official portal.
- Verify the submitted link while logged out or in a private browser.
- Confirm repository permissions and that no API key is exposed.
- Keep the final commit hash and submission confirmation.

**5:00–6:00 pm — Emergency buffer only**

No new features. Fix only submission-blocking problems and resubmit through the permitted process if necessary.

---

## README structure

Use this order:

1. **Product name and one-sentence value proposition.**
2. **Target user and painful problem.**
3. **Two-minute demonstration.**
4. **Supported languages and realistic examples.**
5. **How it works, with a simple architecture diagram.**
6. **Complete model-call register.**
7. **Explicit statement that no other AI model or re-ranker runs in the product.**
8. **Data sources, licences, preprocessing, and verification dates.**
9. **Setup and one-command run instructions.**
10. **Evaluation dataset, methodology, metrics, and results.**
11. **Baseline comparison and per-language breakdown.**
12. **Failure cases and limitations.**
13. **Privacy, safety, and source-verification notes.**
14. **What would be built next with mentorship/resources.**
15. **Team members and credits for open-source libraries/datasets.**

### Submission repository checklist

- [ ] Source code.
- [ ] README.
- [ ] Requirements or package lock file.
- [ ] `.env.example` without secrets.
- [ ] Data or a lawful, reproducible download/preparation script.
- [ ] Cached embeddings only if their size and licence permit inclusion.
- [ ] Evaluation queries and gold labels.
- [ ] Evaluation script and saved results.
- [ ] Tests for ranking, filtering, and API error handling.
- [ ] Screenshots and/or short demo video.
- [ ] Official source links and attribution.
- [ ] No API keys, personal data, or unnecessary large files.

---

## How to present the product to judges

Use a two-minute narrative:

1. **User:** “A small farmer who speaks Marathi needs support but cannot navigate English scheme documents.”
2. **Problem:** “Keyword search misses relevant schemes when the words differ.”
3. **Live query:** Enter a genuine query in the user’s language.
4. **Result:** Show the correct scheme, official passage, eligibility, and application source.
5. **Cross-lingual proof:** Run a second query in another language against the same corpus.
6. **Trust:** Show a no-match or ambiguous case rather than forcing an answer.
7. **Evidence:** Show Recall@3/Recall@5, per-language performance, latency, and baseline comparison.
8. **Compliance:** State clearly that Param 2 Embedding is the only runtime model.
9. **Vision:** Explain how verified data and partnerships could take it to real users.

Do not spend the demonstration discussing your framework, vector mathematics, or the number of hours worked.

---

## Common reasons entries lose

- Building a generic chatbot despite the no-LLM rule.
- Using a hidden translation, summarisation, or re-ranking model.
- Claiming 22-language support after testing only one English example.
- Choosing a broad problem with shallow, unreliable data.
- Adding many features but leaving the main flow broken.
- Showing generated or unsupported answers without citations.
- Reporting only hand-picked successful examples.
- Inventing user feedback or evaluation numbers.
- Depending on live external services that fail during judging.
- Committing the event API key.
- Leaving setup instructions incomplete.
- Submitting at 5:59 pm and encountering a repository or portal problem.

---

## Final quality gate

Before submission, answer **yes** to every question:

- Can a new user understand the product’s purpose within ten seconds?
- Does the complete primary flow work from a fresh setup?
- Are at least two languages genuinely tested?
- Does every important result link to an authoritative source?
- Is Param 2 Embedding demonstrably the only runtime AI model?
- Are all model calls listed in the README?
- Are the evaluation data, script, and results included?
- Are failure cases and limitations reported honestly?
- Does the app handle API errors and no-match cases?
- Is the interface usable on a phone?
- Can judges access the repository and demo without requesting permission?
- Has the submission been made before the deadline with a buffer?

The winning principle is simple: **one valuable user journey, excellent data, measurable retrieval quality, visible trust, and flawless execution.**
