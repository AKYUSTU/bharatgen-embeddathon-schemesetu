from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import math
from pathlib import Path
from typing import Any

import numpy as np

from schemesetu.config import Settings
from schemesetu.embeddings import Param2Client, Param2Error
from schemesetu.models import Passage, SearchResult

logger = logging.getLogger(__name__)


def corpus_fingerprint(passages: list[Passage], model: str) -> str:
    canonical = json.dumps(
        {
            "model": model,
            "passages": [
                {"id": passage.id, "text": passage.text} for passage in passages
            ],
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def ranked_schemes(
    query_vector: list[float],
    passages: list[Passage],
    passage_vectors: dict[str, list[float]],
    top_k: int,
    threshold: float,
) -> list[SearchResult]:
    query = np.asarray(query_vector, dtype=np.float64)
    query_norm = float(np.linalg.norm(query))
    if query.ndim != 1 or query.size == 0 or not math.isfinite(query_norm) or query_norm == 0:
        raise Param2Error("Param 2 Embedding returned an unusable query vector.")

    best_by_scheme: dict[str, tuple[float, Passage]] = {}
    for passage in passages:
        vector_values = passage_vectors.get(passage.id)
        if vector_values is None:
            raise Param2Error(f"Embedding cache is missing passage {passage.id}.")
        vector = np.asarray(vector_values, dtype=np.float64)
        if vector.ndim != 1 or vector.shape != query.shape:
            raise Param2Error("Param 2 Embedding returned incompatible vector dimensions.")
        vector_norm = float(np.linalg.norm(vector))
        if not math.isfinite(vector_norm) or vector_norm == 0:
            raise Param2Error("Embedding cache contains an unusable passage vector.")
        similarity = float(np.dot(query, vector) / (query_norm * vector_norm))
        previous = best_by_scheme.get(passage.scheme_id)
        if previous is None or similarity > previous[0]:
            best_by_scheme[passage.scheme_id] = (similarity, passage)

    ranked = sorted(best_by_scheme.values(), key=lambda item: item[0], reverse=True)
    return [
        SearchResult(
            scheme_id=passage.scheme_id,
            scheme_name=passage.scheme_name,
            section=passage.section,
            passage=passage.text,
            source_url=passage.source_url,
            publisher=passage.publisher,
            language=passage.language,
            accessed_at=passage.accessed_at,
            similarity=round(similarity, 4),
        )
        for similarity, passage in ranked[:top_k]
        if similarity >= threshold
    ]


class SearchService:
    def __init__(
        self,
        settings: Settings,
        passages: list[Passage],
        embedding_client: Param2Client,
        cache_path: Path | None = None,
    ) -> None:
        self.settings = settings
        self.passages = passages
        self.embedding_client = embedding_client
        self.cache_path = cache_path or (
            settings.embedding_cache_dir / "passage_embeddings.json"
        )
        self._fingerprint = corpus_fingerprint(passages, settings.param2_embedding_model)
        self._passage_vectors: dict[str, list[float]] | None = None
        self._index_lock = asyncio.Lock()

    async def search(self, query: str, top_k: int) -> list[SearchResult]:
        vectors = await self._ensure_passage_vectors()
        query_vectors = await self.embedding_client.embed_texts([query], is_query=True)
        return ranked_schemes(
            query_vectors[0],
            self.passages,
            vectors,
            top_k,
            self.settings.min_similarity_threshold,
        )

    async def build_index(self) -> int:
        return len(await self._ensure_passage_vectors())

    async def get_passage_vectors(self) -> dict[str, list[float]]:
        return await self._ensure_passage_vectors()

    async def _ensure_passage_vectors(self) -> dict[str, list[float]]:
        if self._passage_vectors is not None:
            return self._passage_vectors
        async with self._index_lock:
            if self._passage_vectors is not None:
                return self._passage_vectors
            cached = self._read_cache()
            if cached is not None:
                self._passage_vectors = cached
                return cached

            generated = await self.embedding_client.embed_texts(
                [passage.text for passage in self.passages]
            )
            vectors = {
                passage.id: vector for passage, vector in zip(self.passages, generated, strict=True)
            }
            self._write_cache(vectors)
            self._passage_vectors = vectors
            return vectors

    def _read_cache(self) -> dict[str, list[float]] | None:
        try:
            cache: Any = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except json.JSONDecodeError:
            logger.warning("Ignoring invalid embedding cache at %s.", self.cache_path)
            return None
        except OSError as exc:
            logger.warning("Could not read embedding cache: %s", type(exc).__name__)
            return None

        if (
            not isinstance(cache, dict)
            or cache.get("fingerprint") != self._fingerprint
            or cache.get("model") != self.settings.param2_embedding_model
            or not isinstance(cache.get("vectors"), dict)
        ):
            return None

        vectors = cache["vectors"]
        if set(vectors) != {passage.id for passage in self.passages}:
            return None
        if not all(
            isinstance(vector, list)
            and vector
            and all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in vector
            )
            for vector in vectors.values()
        ):
            logger.warning("Ignoring malformed embedding cache at %s.", self.cache_path)
            return None
        dimensions = {len(vector) for vector in vectors.values()}
        if len(dimensions) != 1:
            logger.warning("Ignoring inconsistent embedding cache at %s.", self.cache_path)
            return None
        return vectors

    def _write_cache(self, vectors: dict[str, list[float]]) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "model": self.settings.param2_embedding_model,
            "fingerprint": self._fingerprint,
            "vectors": vectors,
        }
        temporary_path = self.cache_path.with_suffix(".tmp")
        try:
            temporary_path.write_text(
                json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )
            temporary_path.replace(self.cache_path)
        except OSError as exc:
            logger.error("Could not persist passage embeddings: %s", type(exc).__name__)
            raise RuntimeError("Unable to save the local passage embedding cache.") from exc
