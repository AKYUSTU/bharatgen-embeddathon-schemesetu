from __future__ import annotations

import json
from pathlib import Path

import httpx
import respx
from fastapi.testclient import TestClient
from pydantic import SecretStr

from schemesetu.config import Settings
from schemesetu.embeddings import Param2Client
from schemesetu.main import create_app


def test_app_serves_home_and_reports_health_without_model_calls() -> None:
    settings = Settings(_env_file=None)
    with TestClient(create_app(settings=settings)) as client:
        home = client.get("/")
        health = client.get("/health")

    assert home.status_code == 200
    assert "SchemeSetu" in home.text
    assert 'aria-describedby="search-hint voice-hint"' in home.text
    assert "does not record audio" in home.text
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["passages"] > 0
    assert health.json()["param2_configured"] is False


def test_search_uses_param2_for_index_and_query_and_returns_sources(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        param2_api_key=SecretStr("test-secret"),
        param2_base_url="https://api.example.test",
        param2_embedding_model="bharatgenai/Param2-Embedding-1.4B",
        min_similarity_threshold=0.25,
        embedding_cache_dir=tmp_path,
    )

    def embedding_response(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "data": [
                    {"index": index, "embedding": [1.0, 0.0]}
                    for index, _ in enumerate(payload["input"])
                ],
                "model": "bharatgenai/Param2-Embedding-1.4B",
            },
        )

    with respx.mock(assert_all_called=True) as router:
        route = router.post("https://api.example.test/v1/embeddings").mock(
            side_effect=embedding_response
        )
        embedding_client = Param2Client(settings)
        with TestClient(create_app(settings=settings, embedding_client=embedding_client)) as client:
            response = client.post(
                "/api/search",
                json={"query": "मेरी फसल बारिश से खराब हो गई", "top_k": 5},
            )

    assert response.status_code == 200
    body = response.json()
    assert body["no_reliable_match"] is False
    assert {result["scheme_id"] for result in body["results"]} == {
        "pm-kisan",
        "pmfby",
        "kcc",
    }
    assert all(result["source_url"].startswith("https://") for result in body["results"])
    assert len(route.calls) == 2
    assert "test-secret" not in response.text


def test_search_returns_actionable_error_without_api_credentials() -> None:
    settings = Settings(_env_file=None)
    with TestClient(create_app(settings=settings)) as client:
        response = client.post("/api/search", json={"query": "farmer crop help"})

    assert response.status_code == 503
    assert "local .env" in response.json()["detail"]
