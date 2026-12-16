from __future__ import annotations

import pytest
from pydantic import SecretStr

from schemesetu.config import Settings
from schemesetu.corpus import load_passages
from schemesetu.embeddings import Param2Error
from schemesetu.retrieval import ranked_schemes


def test_ranked_schemes_returns_only_best_passage_per_scheme() -> None:
    passages = load_passages()
    vectors = {
        passage.id: (
            [0.9, 0.1] if passage.scheme_id == "pm-kisan" else
            [0.7, 0.3] if passage.scheme_id == "pmfby" else
            [0.0, 1.0]
        )
        for passage in passages
    }

    results = ranked_schemes(
        query_vector=[1.0, 0.0],
        passages=passages,
        passage_vectors=vectors,
        top_k=5,
        threshold=0.25,
    )

    assert [result.scheme_id for result in results] == ["pm-kisan", "pmfby"]
    assert len({result.scheme_id for result in results}) == len(results)
    assert results[0].passage
    assert str(results[0].source_url).startswith("https://")


def test_ranked_schemes_returns_no_results_below_threshold() -> None:
    passages = load_passages()
    vectors = {passage.id: [0.0, 1.0] for passage in passages}

    results = ranked_schemes(
        query_vector=[1.0, 0.0],
        passages=passages,
        passage_vectors=vectors,
        top_k=5,
        threshold=0.25,
    )

    assert results == []


def test_ranked_schemes_rejects_mismatched_vector_dimensions() -> None:
    passages = load_passages()
    vectors = {passage.id: [1.0, 0.0] for passage in passages}
    vectors[passages[0].id] = [1.0]

    with pytest.raises(Param2Error, match="incompatible vector dimensions"):
        ranked_schemes([1.0, 0.0], passages, vectors, top_k=5, threshold=0.0)


def test_settings_builds_v1_embeddings_url_without_duplicate_version() -> None:
    settings = Settings(
        _env_file=None,
        param2_api_key=SecretStr("secret"),
        param2_base_url="https://api.example.test/v1/",
        param2_embedding_model="bharatgenai/Param2-Embedding-1.4B",
    )

    assert settings.embeddings_url == "https://api.example.test/v1/embeddings"
