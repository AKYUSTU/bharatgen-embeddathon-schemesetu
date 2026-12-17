# Evaluation files

- `queries.json` contains the 19-query, author-curated development set. The Hindi phrasing and relevance labels have not been independently reviewed.
- `results.pre-paraphrase.json` preserves the real Param 2/BM25 evaluation from 16 December, when corpus version 0.1.0 still contained verbatim excerpts. It is explicitly historical and does not measure the current paraphrased corpus version 0.2.0.
- Run `uv run python scripts/evaluate.py` after configuring the event API to create a fresh `results.json` for the current corpus. Do not report the historical figures as current-corpus results.

The historical run scored 16 in-scope queries: Param 2 top-1 accuracy and Recall@3 were 1.00; BM25 top-1 accuracy was 0.50. All 3 out-of-scope queries were rejected at the 0.635 cutoff. This small, unreviewed dataset is not user validation.
