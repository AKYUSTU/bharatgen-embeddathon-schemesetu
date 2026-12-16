"""Validate the local development environment without making any model calls."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

REQUIRED_MODULES = (
    "bs4",
    "fastapi",
    "httpx",
    "jinja2",
    "numpy",
    "pydantic",
    "pydantic_settings",
    "pypdf",
    "rank_bm25",
    "tenacity",
    "uvicorn",
)

REQUIRED_PATHS = (
    Path(".env.example"),
    Path(".gitignore"),
    Path("README.md"),
    Path("docs/BRIEFING_NOTES.md"),
    Path("docs/DATA_SOURCES.md"),
    Path("data/evaluation/queries.example.json"),
)


def validate_environment() -> list[str]:
    """Return a list of environment problems; an empty list means success."""
    problems: list[str] = []

    if sys.version_info[:2] != (3, 12):
        problems.append(f"Python 3.12 required, found {sys.version.split()[0]}")

    for module_name in REQUIRED_MODULES:
        try:
            importlib.import_module(module_name)
        except ImportError as exc:
            problems.append(f"Missing module {module_name}: {exc}")

    for path in REQUIRED_PATHS:
        if not path.is_file():
            problems.append(f"Missing required file: {path}")

    return problems


def main() -> int:
    problems = validate_environment()
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1

    print(f"Python {sys.version.split()[0]}")
    print("All required modules and project files are present.")
    print("No model calls were made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
