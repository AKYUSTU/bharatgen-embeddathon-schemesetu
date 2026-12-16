from __future__ import annotations

import sys
from pathlib import Path

from rank_bm25 import BM25Okapi

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from evaluate import (  # noqa: E402
    grouped_bm25_ranking,
    passage_search_text,
    retrieval_metrics,
    threshold_calibration,
    tokenize,
)

from schemesetu.corpus import load_passages


def test_retrieval_metrics_compute_recall_mrr_and_top_one() -> None:
    queries = [
        {"id": "q1", "relevant_scheme_ids": ["pm-kisan"]},
        {"id": "q2", "relevant_scheme_ids": ["pmfby"]},
        {"id": "q3", "relevant_scheme_ids": []},
    ]
    rankings = {
        "q1": ["pm-kisan", "pmfby"],
        "q2": ["kcc", "pmfby"],
        "q3": [],
    }

    metrics = retrieval_metrics(queries, rankings)

    assert metrics["queries"] == 2
    assert metrics["top_1_accuracy"] == 0.5
    assert metrics["recall_at_3"] == 1.0
    assert metrics["mrr"] == 0.75


def test_bm25_groups_passages_and_returns_only_lexical_matches() -> None:
    passages = load_passages()
    bm25 = BM25Okapi([tokenize(passage_search_text(passage)) for passage in passages])

    ranking = grouped_bm25_ranking("PM-KISAN annual farmer support", passages, bm25)

    assert ranking[0] == "pm-kisan"
    assert grouped_bm25_ranking("xyzzyunmatchedterm", passages, bm25) == []


def test_threshold_calibration_reports_safe_candidate_when_scores_are_separated() -> None:
    queries = [
        {"id": "q1", "relevant_scheme_ids": ["pm-kisan"]},
        {"id": "q2", "relevant_scheme_ids": ["pmfby"]},
        {"id": "q3", "relevant_scheme_ids": []},
    ]
    score_rankings = {
        "q1": [("pm-kisan", 0.8), ("kcc", 0.3)],
        "q2": [("pmfby", 0.7), ("kcc", 0.4)],
        "q3": [("kcc", 0.5), ("pmfby", 0.2)],
    }

    calibration = threshold_calibration(queries, score_rankings)

    assert calibration["perfect_separation_possible"] is True
    assert calibration["candidate_threshold"] == 0.6
    assert calibration["candidate_top_1_accuracy"] == 1.0
    assert calibration["candidate_out_of_scope_false_positive_rate"] == 0.0


def test_threshold_calibration_declines_candidate_when_score_ranges_overlap() -> None:
    queries = [
        {"id": "q1", "relevant_scheme_ids": ["pm-kisan"]},
        {"id": "q2", "relevant_scheme_ids": []},
    ]
    score_rankings = {
        "q1": [("pm-kisan", 0.6)],
        "q2": [("kcc", 0.6)],
    }

    calibration = threshold_calibration(queries, score_rankings)

    assert calibration["perfect_separation_possible"] is False
    assert calibration["candidate_threshold"] is None
