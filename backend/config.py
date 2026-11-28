from __future__ import annotations

import os

from pathlib import Path
from pydantic import BaseModel, ConfigDict, SecretStr, field_validator

from functools import lru_cache

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

class Config(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    API_KEY: SecretStr
    BASE_URL: str = "https://api.sambanova.ai/v1"
    DEFAULT_MODEL: str = "gpt-oss-120b"
    CHAT_HISTORY_WINDOW: int = 5
    
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 4096
    MAX_ITERATIONS: int = 5
    EXEC_TIMEOUT_SEC: int = 60
    
    
    @field_validator(
        "API_KEY"
    )
    @classmethod
    def _key_not_empty(cls, v: SecretStr) -> SecretStr:
        if not v.get_secret_value().strip():
            raise ValueError("API_KEY is empty.")
        return v
    
    
    @classmethod
    def from_env(cls) -> "Config":
        key = os.getenv("API_KEY")
        if not key:
            raise RuntimeError("API_KEY is not set. Add it to your .env file.")
        return cls(
            API_KEY=SecretStr(key),
            BASE_URL=os.getenv("BASE_URL", "https://api.sambanova.ai/v1"),
            DEFAULT_MODEL=os.getenv("DEFAULT_MODEL", "gpt-oss-120b"),
            TEMPERATURE=float(os.getenv("TEMPERATURE", "0.3")),
            MAX_TOKENS=int(os.getenv("MAX_TOKENS", "1024")),
            EXEC_TIMEOUT_SEC=int(os.getenv("EXEC_TIMEOUT_SEC", "60")),
        )


@lru_cache(maxsize=1)
def get_config() -> Config:
    return Config.from_env()
