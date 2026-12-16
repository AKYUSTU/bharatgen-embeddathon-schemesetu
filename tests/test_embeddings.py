from __future__ import annotations

import json

import httpx
import pytest
import respx
from pydantic import SecretStr

from schemesetu.config import Settings
from schemesetu.embeddings import QUERY_INSTRUCTION, Param2Client, Param2Error


def configured_settings(**overrides: object) -> Settings:
    values: dict[str, object] = {
        "param2_api_key": SecretStr("test-secret"),
        "param2_base_url": "https://api.example.test/v1/",
        "param2_embedding_model": "bharatgenai/Param2-Embedding-1.4B",
        "_env_file": None,
    }
    values.update(overrides)
    return Settings(**values)  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_query_embedding_uses_param2_instruction_and_orders_vectors() -> None:
    url = "https://api.example.test/v1/embeddings"
    response_body = {
        "data": [
            {"index": 1, "embedding": [0.0, 1.0]},
            {"index": 0, "embedding": [1.0, 0.0]},
        ]
    }
    with respx.mock(assert_all_called=True) as router:
        route = router.post(url).mock(return_value=httpx.Response(200, json=response_body))
        async with httpx.AsyncClient() as http_client:
            client = Param2Client(configured_settings(), http_client)
            vectors = await client.embed_texts(["question one", "question two"], is_query=True)

    assert vectors == [[1.0, 0.0], [0.0, 1.0]]
    request = route.calls[0].request
    assert request.headers["Authorization"] == "Bearer test-secret"
    payload = json.loads(request.content)
    assert payload["model"] == "bharatgenai/Param2-Embedding-1.4B"
    assert payload["instruction"] == QUERY_INSTRUCTION
    assert "test-secret" not in str(request.url)


@pytest.mark.asyncio
async def test_missing_api_settings_fail_before_network_call() -> None:
    settings = configured_settings(param2_api_key=SecretStr(""))
    client = Param2Client(settings)
    try:
        with pytest.raises(Param2Error, match="settings are incomplete"):
            await client.embed_texts(["question"], is_query=True)
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_non_param2_model_identifier_is_rejected_before_network_call() -> None:
    settings = configured_settings(param2_embedding_model="text-embedding-3-small")
    client = Param2Client(settings)
    try:
        with pytest.raises(Param2Error, match="must identify Param 2 Embedding"):
            await client.embed_texts(["question"])
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_api_error_does_not_expose_response_body_or_credentials() -> None:
    url = "https://api.example.test/v1/embeddings"
    with respx.mock(assert_all_called=True) as router:
        router.post(url).mock(
            return_value=httpx.Response(401, text="invalid key: test-secret")
        )
        async with httpx.AsyncClient() as http_client:
            client = Param2Client(configured_settings(), http_client)
            with pytest.raises(Param2Error) as error:
                await client.embed_texts(["question"])

    assert "test-secret" not in str(error.value)
    assert "invalid key" not in str(error.value)


@pytest.mark.asyncio
async def test_invalid_embedding_dimensions_are_rejected() -> None:
    url = "https://api.example.test/v1/embeddings"
    with respx.mock(assert_all_called=True) as router:
        router.post(url).mock(
            return_value=httpx.Response(
                200,
                json={
                    "data": [
                        {"index": 0, "embedding": [1.0, 0.0]},
                        {"index": 1, "embedding": [1.0]},
                    ]
                },
            )
        )
        async with httpx.AsyncClient() as http_client:
            client = Param2Client(configured_settings(), http_client)
            with pytest.raises(Param2Error, match="inconsistent vector dimensions"):
                await client.embed_texts(["first", "second"])


@pytest.mark.asyncio
async def test_response_from_non_param2_model_is_rejected() -> None:
    url = "https://api.example.test/v1/embeddings"
    with respx.mock(assert_all_called=True) as router:
        router.post(url).mock(
            return_value=httpx.Response(
                200,
                json={
                    "model": "text-embedding-3-small",
                    "data": [{"index": 0, "embedding": [1.0, 0.0]}],
                },
            )
        )
        async with httpx.AsyncClient() as http_client:
            client = Param2Client(configured_settings(), http_client)
            with pytest.raises(Param2Error, match="did not confirm a Param 2 model"):
                await client.embed_texts(["question"])
