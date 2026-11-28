from __future__ import annotations

from typing import Any, Dict, Tuple, Optional
from langchain_openai import ChatOpenAI

from config import get_config, Config

_llm_cache: Dict[Tuple[Any, ...], ChatOpenAI] = {}

    
def _cache_key(
    config: Config,
    model: str,
    temperature: float,
    max_tokens: int,
) -> Tuple:
    return (
        model,
        config.BASE_URL,
        temperature,
        max_tokens,
        config.EXEC_TIMEOUT_SEC,
    )


def get_llm(
    config: Optional[Config] = None,
    *,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> ChatOpenAI:
    cfg = config or get_config
    model = model or cfg.DEFAULT_MODEL
    temperature = cfg.TEMPERATURE if temperature is None else temperature
    max_tokens = max_tokens or cfg.MAX_TOKENS

    key = _cache_key(cfg, model, temperature, max_tokens)

    if key not in _llm_cache:
        _llm_cache[key] = ChatOpenAI(
            model=model,
            api_key=cfg.API_KEY.get_secret_value(),
            base_url=cfg.BASE_URL,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=cfg.EXEC_TIMEOUT_SEC,
            max_retries=1,
        )
    return _llm_cache[key]


def clear_llm_caches() -> None:
    _llm_cache.clear()
