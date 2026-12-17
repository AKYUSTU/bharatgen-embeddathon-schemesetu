# Evaluation files

- `queries.json` contains the 19-query, author-curated development set. The Hindi phrasing and relevance labels have not been independently reviewed.
- `results.json` is the current-corpus Param 2/BM25 evaluation from 17 December 2026: 16/16 in-scope top-1 results, Recall@3 1.00, BM25 top-1 0.4375, and 0/3 out-of-scope false positives at threshold 0.635.
- `results.pre-paraphrase.json` preserves the earlier evaluation against the verbatim-excerpt corpus and is historical only; it does not measure the current paraphrased corpus.

The evaluation set is small and author-curated. Hindi phrasing and relevance labels have not been independently reviewed, and these metrics are not user validation. Re-run `uv run python scripts/evaluate.py` after changing the corpus or query set.
