from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MemoryCode AI"
    environment: str = "development"
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-120b"
    hindsight_api_key: str | None = None
    hindsight_base_url: str = "https://api.hindsight.ai"
    hindsight_bank_id: str = "memorycode-team"
    hindsight_recall_max_tokens: int = Field(default=4096, ge=256, le=32768)
    hindsight_recall_budget: str = "mid"
    enable_hindsight_reflect: bool = True
    database_path: str = "./memorycode.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_code_length: int = Field(default=50000, ge=100, le=200000)
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=(Path(__file__).parent / ".env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("groq_api_key", "hindsight_api_key", mode="before")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("cors_origins", mode="after")
    @classmethod
    def validate_origins(cls, value: str) -> str:
        return ",".join(origin.strip() for origin in value.split(",") if origin.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin for origin in self.cors_origins.split(",") if origin]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
