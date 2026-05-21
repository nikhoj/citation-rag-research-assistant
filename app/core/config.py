from functools import cached_property
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Citation RAG Assistant"
    environment: str = "development"
    log_level: str = "INFO"
    data_dir: Path = Field(default=Path("data"))
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    chunk_size: int = 900
    chunk_overlap: int = 150

    @cached_property
    def index_path(self) -> Path:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        return self.data_dir / "vector_index.json"


settings = Settings()
