from __future__ import annotations

from scripts.validate_environment import validate_environment


def test_development_environment_is_complete() -> None:
    assert validate_environment() == []
