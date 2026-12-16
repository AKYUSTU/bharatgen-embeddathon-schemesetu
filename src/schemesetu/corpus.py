from __future__ import annotations

import json
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from schemesetu.config import PROJECT_ROOT
from schemesetu.models import Passage

PASSAGES_PATH = PROJECT_ROOT / "data" / "schemes.json"
_PASSAGE_LIST = TypeAdapter(list[Passage])


def load_passages(path: Path = PASSAGES_PATH) -> list[Passage]:
    try:
        raw_data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Unable to load scheme passages from {path}: {exc}") from exc

    if isinstance(raw_data, dict):
        raw_data = raw_data.get("passages")

    try:
        passages = _PASSAGE_LIST.validate_python(raw_data)
    except ValidationError as exc:
        raise RuntimeError(f"Scheme passage data in {path} is invalid: {exc}") from exc

    if not passages:
        raise RuntimeError(f"No scheme passages were found in {path}.")

    passage_ids = [passage.id for passage in passages]
    if len(passage_ids) != len(set(passage_ids)):
        raise RuntimeError(f"Scheme passage IDs in {path} must be unique.")

    return passages
