from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel, ConfigDict, SecretStr, field_validator

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

class Config(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    API_KEY: SecretStr
    BASE_URL: str = "https://api.groq.com/openai/v1"
    DEFAULT_MODEL: str = "gpt-oss-120b"
    CHAT_HISTORY_WINDOW: int = 5

    TEMPERATURE: float = 0.3
    MAX_TOKENS: int = 1024
    MAX_ITERATIONS: int = 5
    EXEC_TIMEOUT_SEC: int = 60

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    REQUEST_TIMEOUT_SEC: int = 45
    RATE_LIMIT: str = "10/minute"

    @field_validator("API_KEY")
    @classmethod
    def _key_not_empty(cls, v: SecretStr) -> SecretStr:
        if not v.get_secret_value().strip():
            raise ValueError("API_KEY is empty.")
        return v

    @field_validator("CORS_ORIGINS")
    @classmethod
    def _origins_not_empty(cls, v: list[str]) -> list[str]:
        cleaned = [origin.strip().rstrip("/") for origin in v if origin.strip()]
        if not cleaned:
            raise ValueError("CORS_ORIGINS is empty.")
        return cleaned

    @classmethod
    def from_env(cls) -> "Config":
        key = os.getenv("API_KEY")
        if not key:
            raise RuntimeError("API_KEY is not set. Add it to your .env file.")
        return cls(
            API_KEY=SecretStr(key),
            BASE_URL=os.getenv("BASE_URL", "https://api.sambanova.ai/v1"),
            DEFAULT_MODEL=os.getenv("DEFAULT_MODEL", "gpt-oss-120b"),
            EXEC_TIMEOUT_SEC=int(os.getenv("EXEC_TIMEOUT_SEC", "60")),
            
            CHAT_HISTORY_WINDOW=int(os.getenv("CHAT_HISTORY_WINDOW", "5")),
            TEMPERATURE=float(os.getenv("TEMPERATURE", "0.3")),
            
            MAX_TOKENS=int(os.getenv("MAX_TOKENS", "1024")),
            MAX_ITERATIONS=int(os.getenv("MAX_ITERATIONS", "5")),
            
            CORS_ORIGINS=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
            REQUEST_TIMEOUT_SEC=int(os.getenv("REQUEST_TIMEOUT_SEC", "45")),
            RATE_LIMIT=os.getenv("RATE_LIMIT", "10/minute"),
        )


@lru_cache(maxsize=1)
def get_config() -> Config:
    return Config.from_env()
