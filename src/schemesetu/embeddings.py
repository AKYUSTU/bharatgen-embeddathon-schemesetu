from __future__ import annotations

import logging
import math
from typing import Any

import httpx

from schemesetu.config import Settings

logger = logging.getLogger(__name__)
QUERY_INSTRUCTION = "Retrieve text based on user query."


class Param2Error(RuntimeError):
    """A safe, user-facing error from Param 2 Embedding configuration or API."""


class Param2Client:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        self._settings = settings
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            timeout=httpx.Timeout(settings.request_timeout_seconds)
        )

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def embed_texts(self, texts: list[str], *, is_query: bool = False) -> list[list[float]]:
        if not (
            self._settings.param2_api_key.get_secret_value().strip()
            and self._settings.param2_base_url.strip()
            and self._settings.param2_embedding_model.strip()
        ):
            raise Param2Error(
                "Param 2 API settings are incomplete. Set the key, base URL, and model "
                "from the official event instructions in your local .env file."
            )
        if "param2" not in self._settings.param2_embedding_model.casefold():
            raise Param2Error(
                "The configured model identifier must identify Param 2 Embedding. "
                "No other model is permitted."
            )
        if not texts:
            raise ValueError("At least one text is required for embedding.")

        payload: dict[str, Any] = {
            "model": self._settings.param2_embedding_model.strip(),
            "input": texts,
        }
        if is_query:
            payload["instruction"] = QUERY_INSTRUCTION

        headers = {
            "Authorization": (
                f"Bearer {self._settings.param2_api_key.get_secret_value().strip()}"
            )
        }
        try:
            response = await self._client.post(
                self._settings.embeddings_url,
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            logger.warning("Param 2 API returned HTTP %s.", status_code)
            raise Param2Error(
                f"Param 2 Embedding request failed (HTTP {status_code}). "
                "Check the event API instructions and try again."
            ) from exc
        except httpx.TimeoutException as exc:
            logger.warning("Param 2 API request timed out.")
            raise Param2Error("Param 2 Embedding timed out. Please try again.") from exc
        except httpx.RequestError as exc:
            logger.warning("Param 2 API could not be reached: %s", type(exc).__name__)
            raise Param2Error(
                "Param 2 Embedding could not be reached. Check the API URL and connection."
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise Param2Error("Param 2 Embedding returned an invalid response.") from exc

        if not isinstance(data, dict) or not isinstance(data.get("data"), list):
            raise Param2Error("Param 2 Embedding returned an unexpected response shape.")
        response_model = data.get("model")
        if response_model is not None and (
            not isinstance(response_model, str) or "param2" not in response_model.casefold()
        ):
            raise Param2Error(
                "The API response did not confirm a Param 2 model. "
                "Check the official event instructions."
            )
        items = data["data"]
        if len(items) != len(texts):
            raise Param2Error("Param 2 Embedding returned an unexpected number of vectors.")

        if all(isinstance(item, dict) and isinstance(item.get("index"), int) for item in items):
            items = sorted(items, key=lambda item: item["index"])
            if [item["index"] for item in items] != list(range(len(texts))):
                raise Param2Error("Param 2 Embedding returned invalid vector indexes.")

        vectors: list[list[float]] = []
        expected_dimensions: int | None = None
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("embedding"), list):
                raise Param2Error("Param 2 Embedding returned an invalid vector.")
            vector: list[float] = []
            for value in item["embedding"]:
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise Param2Error("Param 2 Embedding returned a non-numeric vector value.")
                numeric_value = float(value)
                if not math.isfinite(numeric_value):
                    raise Param2Error("Param 2 Embedding returned a non-finite vector value.")
                vector.append(numeric_value)
            if not vector or (
                expected_dimensions is not None and len(vector) != expected_dimensions
            ):
                raise Param2Error("Param 2 Embedding returned inconsistent vector dimensions.")
            expected_dimensions = len(vector)
            vectors.append(vector)
        return vectors
