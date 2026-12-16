from __future__ import annotations

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    param2_api_key: SecretStr = SecretStr("")
    param2_base_url: str = ""
    param2_embedding_model: str = ""
    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    log_level: str = "INFO"
    embedding_cache_dir: Path = PROJECT_ROOT / "data" / "cache"
    default_top_k: int = 5
    min_similarity_threshold: float = 0.25
    request_timeout_seconds: float = 30
    max_query_characters: int = 2000

    @property
    def embeddings_url(self) -> str:
        base_url = self.param2_base_url.strip().rstrip("/")
        if base_url.endswith("/v1"):
            return f"{base_url}/embeddings"
        return f"{base_url}/v1/embeddings"

    @property
    def has_param2_credentials(self) -> bool:
        return bool(
            self.param2_api_key.get_secret_value().strip()
            and self.param2_base_url.strip()
            and "param2" in self.param2_embedding_model.casefold()
        )
