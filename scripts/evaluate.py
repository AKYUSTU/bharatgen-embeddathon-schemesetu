from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from rank_bm25 import BM25Okapi

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from schemesetu.config import Settings  # noqa: E402
from schemesetu.corpus import load_passages  # noqa: E402
from schemesetu.embeddings import Param2Client  # noqa: E402
from schemesetu.models import Passage  # noqa: E402
from schemesetu.retrieval import SearchService, ranked_schemes  # noqa: E402

QUERIES_PATH = PROJECT_ROOT / "data" / "evaluation" / "queries.json"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "data" / "evaluation" / "results.json"
DEFAULT_BATCH_SIZE = 8
TOP_K = 5


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.casefold(), flags=re.UNICODE)


def passage_search_text(passage: Passage) -> str:
    return f"{passage.scheme_name} {passage.section} {passage.text}"


def grouped_bm25_ranking(
    query: str,
    passages: list[Passage],
    bm25: BM25Okapi,
) -> list[str]:
    scores = bm25.get_scores(tokenize(query))
    best_by_scheme: dict[str, float] = {}
    for passage, score in zip(passages, scores, strict=True):
        best_by_scheme[passage.scheme_id] = max(
            best_by_scheme.get(passage.scheme_id, float("-inf")),
            float(score),
        )
    return [
        scheme_id
        for scheme_id, score in sorted(
            best_by_scheme.items(), key=lambda item: item[1], reverse=True
        )
        if score > 0
    ]


def retrieval_metrics(
    queries: list[dict[str, Any]],
    rankings: dict[str, list[str]],
    cutoffs: tuple[int, ...] = (1, 3, 5),
) -> dict[str, float | int]:
    relevant_queries = [
        query for query in queries if query["relevant_scheme_ids"]
    ]
    metrics: dict[str, float | int] = {"queries": len(relevant_queries)}
    if not relevant_queries:
        for cutoff in cutoffs:
            metrics[f"recall_at_{cutoff}"] = 0.0
        metrics["mrr"] = 0.0
        metrics["top_1_accuracy"] = 0.0
        return metrics

    reciprocal_ranks: list[float] = []
    for cutoff in cutoffs:
        hits = 0
        for query in relevant_queries:
            ranked = rankings[query["id"]][:cutoff]
            if any(scheme_id in query["relevant_scheme_ids"] for scheme_id in ranked):
                hits += 1
        metrics[f"recall_at_{cutoff}"] = round(hits / len(relevant_queries), 4)

    top_one_hits = 0
    for query in relevant_queries:
        ranked = rankings[query["id"]]
        first_relevant = next(
            (
                index
                for index, scheme_id in enumerate(ranked, start=1)
                if scheme_id in query["relevant_scheme_ids"]
            ),
            None,
        )
        reciprocal_ranks.append(1 / first_relevant if first_relevant else 0.0)
        if ranked and ranked[0] in query["relevant_scheme_ids"]:
            top_one_hits += 1

    metrics["top_1_accuracy"] = round(top_one_hits / len(relevant_queries), 4)
    metrics["mrr"] = round(sum(reciprocal_ranks) / len(reciprocal_ranks), 4)
    return metrics


def threshold_calibration(
    queries: list[dict[str, Any]],
    score_rankings: dict[str, list[tuple[str, float]]],
) -> dict[str, Any]:
    relevant_scores: list[float] = []
    out_of_scope_scores: list[float] = []
    in_scope_queries = [
        query for query in queries if query["relevant_scheme_ids"]
    ]
    out_of_scope_queries = [
        query for query in queries if not query["relevant_scheme_ids"]
    ]

    for query in queries:
        ranking = score_rankings[query["id"]]
        relevant_scheme_ids = query["relevant_scheme_ids"]
        if relevant_scheme_ids:
            best_relevant = next(
                (
                    score
                    for scheme_id, score in ranking
                    if scheme_id in relevant_scheme_ids
                ),
                None,
            )
            if best_relevant is not None:
                relevant_scores.append(best_relevant)
        elif ranking:
            out_of_scope_scores.append(ranking[0][1])

    calibration: dict[str, Any] = {
        "in_scope_queries": len(in_scope_queries),
        "in_scope_queries_with_relevant_result": len(relevant_scores),
        "out_of_scope_queries_with_results": len(out_of_scope_scores),
        "minimum_relevant_similarity": (
            round(min(relevant_scores), 4) if relevant_scores else None
        ),
        "maximum_out_of_scope_similarity": (
            round(max(out_of_scope_scores), 4) if out_of_scope_scores else None
        ),
        "perfect_separation_possible": None,
        "candidate_threshold": None,
    }
    if (
        len(relevant_scores) != len(in_scope_queries)
        or len(out_of_scope_scores) != len(out_of_scope_queries)
    ):
        return calibration

    minimum_relevant = min(relevant_scores)
    maximum_out_of_scope = max(out_of_scope_scores)
    separated = maximum_out_of_scope < minimum_relevant
    calibration["perfect_separation_possible"] = separated
    if not separated:
        return calibration

    candidate_threshold = (maximum_out_of_scope + minimum_relevant) / 2
    candidate_rankings = {
        query["id"]: [
            scheme_id
            for scheme_id, score in score_rankings[query["id"]]
            if score >= candidate_threshold
        ]
        for query in queries
    }
    candidate_metrics = retrieval_metrics(queries, candidate_rankings)
    false_positives = sum(
        bool(candidate_rankings[query["id"]]) for query in out_of_scope_queries
    )
    calibration.update(
        {
            "candidate_threshold": round(candidate_threshold, 6),
            "candidate_top_1_accuracy": candidate_metrics["top_1_accuracy"],
            "candidate_recall_at_3": candidate_metrics["recall_at_3"],
            "candidate_out_of_scope_false_positives": false_positives,
            "candidate_out_of_scope_false_positive_rate": round(
                false_positives / len(out_of_scope_queries), 4
            ),
        }
    )
    return calibration


async def run_evaluation(batch_size: int, output_path: Path) -> dict[str, Any]:
    data = json.loads(QUERIES_PATH.read_text(encoding="utf-8"))
    queries: list[dict[str, Any]] = data["queries"]
    if not queries or any(
        "relevant_scheme_ids" not in query
        or not isinstance(query["relevant_scheme_ids"], list)
        for query in queries
    ):
        raise ValueError("Evaluation queries must include a relevance label.")

    settings = Settings()
    passages = load_passages()
    embedding_client = Param2Client(settings)
    service = SearchService(settings, passages, embedding_client)
    try:
        await service.build_index()
        passage_vectors = await service.get_passage_vectors()
        all_rankings: dict[str, list[str]] = {}
        filtered_rankings: dict[str, list[str]] = {}
        score_rankings: dict[str, list[tuple[str, float]]] = {}
        query_batches = [
            queries[index : index + batch_size]
            for index in range(0, len(queries), batch_size)
        ]
        for batch in query_batches:
            vectors = await embedding_client.embed_texts(
                [query["query"] for query in batch],
                is_query=True,
            )
            for query, vector in zip(batch, vectors, strict=True):
                all_results = ranked_schemes(
                    vector, passages, passage_vectors, TOP_K, -1.0
                )
                filtered_results = ranked_schemes(
                    vector,
                    passages,
                    passage_vectors,
                    TOP_K,
                    settings.min_similarity_threshold,
                )
                all_rankings[query["id"]] = [result.scheme_id for result in all_results]
                score_rankings[query["id"]] = [
                    (result.scheme_id, result.similarity) for result in all_results
                ]
                filtered_rankings[query["id"]] = [
                    result.scheme_id for result in filtered_results
                ]

        bm25 = BM25Okapi([tokenize(passage_search_text(passage)) for passage in passages])
        bm25_rankings = {
            query["id"]: grouped_bm25_ranking(query["query"], passages, bm25)
            for query in queries
        }

        language_metrics: dict[str, Any] = {}
        for language in sorted({query["language"] for query in queries}):
            language_queries = [query for query in queries if query["language"] == language]
            language_metrics[language] = {
                "param2": retrieval_metrics(language_queries, all_rankings),
                "bm25": retrieval_metrics(language_queries, bm25_rankings),
            }

        out_of_scope = [query for query in queries if not query["relevant_scheme_ids"]]
        false_positives = sum(bool(filtered_rankings[query["id"]]) for query in out_of_scope)
        report: dict[str, Any] = {
            "evaluated_at": datetime.now(UTC).isoformat(),
            "dataset_version": data["version"],
            "dataset_labeling_note": data["labeling_note"],
            "model_configured": settings.param2_embedding_model,
            "threshold": settings.min_similarity_threshold,
            "query_count": len(queries),
            "passage_count": len(passages),
            "query_embedding_batches": len(query_batches),
            "param2": retrieval_metrics(queries, all_rankings),
            "param2_after_no_match_threshold": retrieval_metrics(queries, filtered_rankings),
            "threshold_calibration": threshold_calibration(queries, score_rankings),
            "bm25": retrieval_metrics(queries, bm25_rankings),
            "per_language": language_metrics,
            "out_of_scope_queries": len(out_of_scope),
            "out_of_scope_false_positives": false_positives,
            "out_of_scope_false_positive_rate": (
                round(false_positives / len(out_of_scope), 4) if out_of_scope else None
            ),
            "per_query": [
                {
                    "id": query["id"],
                    "language": query["language"],
                    "expected": query["relevant_scheme_ids"],
                    "param2_ranked": all_rankings[query["id"]],
                    "param2_scored_ranked": [
                        {"scheme_id": scheme_id, "similarity": similarity}
                        for scheme_id, similarity in score_rankings[query["id"]]
                    ],
                    "param2_after_threshold": filtered_rankings[query["id"]],
                    "bm25_ranked": bm25_rankings[query["id"]],
                }
                for query in queries
            ],
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return report
    finally:
        await embedding_client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate SchemeSetu retrieval against BM25.")
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    arguments = parser.parse_args()
    if arguments.batch_size < 1:
        parser.error("--batch-size must be at least 1")
    report = asyncio.run(run_evaluation(arguments.batch_size, arguments.output))
    print(
        "Evaluation saved: "
        f"{arguments.output}; queries={report['query_count']}; "
        f"Param2 Recall@3={report['param2']['recall_at_3']}; "
        f"BM25 Recall@3={report['bm25']['recall_at_3']}"
    )


if __name__ == "__main__":
    main()
