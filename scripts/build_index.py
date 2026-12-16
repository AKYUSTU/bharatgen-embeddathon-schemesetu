from __future__ import annotations

import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from schemesetu.config import Settings  # noqa: E402
from schemesetu.corpus import load_passages  # noqa: E402
from schemesetu.embeddings import Param2Client  # noqa: E402
from schemesetu.retrieval import SearchService  # noqa: E402


async def main() -> None:
    settings = Settings()
    client = Param2Client(settings)
    service = SearchService(settings, load_passages(), client)
    try:
        count = await service.build_index()
    finally:
        await client.close()
    print(f"Cached Param 2 embeddings for {count} official-source passages.")


if __name__ == "__main__":
    asyncio.run(main())
