from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT / "src"))

import uvicorn  # noqa: E402

from schemesetu.config import Settings  # noqa: E402

if __name__ == "__main__":
    settings = Settings()
    uvicorn.run(
        "schemesetu.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False,
        log_level=settings.log_level.lower(),
    )
