"""LLM and embeddings factory with rate limiting and file-based caching.

This model uses fixed sampling, so reproducibility comes from the file cache.
"""

from __future__ import annotations

import hashlib
import json
import os
import warnings
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_core._api import LangChainBetaWarning
from langchain_core.caches import RETURN_VAL_TYPE, BaseCache
from langchain_core.globals import set_llm_cache
from langchain_core.load import dumpd, load
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_rate_limiter: InMemoryRateLimiter | None = None
_cache_registered: bool = False


def _load_env() -> None:
    """Load environment variables from the project root .env file."""
    load_dotenv(PROJECT_ROOT / ".env", override=False)


def _require_env(name: str) -> str:
    """Return a non-empty environment variable or raise a clear ValueError."""
    value = (os.getenv(name) or "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


class FileCache(BaseCache):
    """File-backed LangChain cache storing JSON responses under .cache/llm/."""

    def __init__(self, cache_dir: Path | None = None) -> None:
        self.cache_dir = cache_dir or (PROJECT_ROOT / ".cache" / "llm")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key_path(self, prompt: str, llm_string: str) -> Path:
        digest = hashlib.sha256(f"{llm_string}\n{prompt}".encode("utf-8")).hexdigest()
        return self.cache_dir / f"{digest}.json"

    def lookup(self, prompt: str, llm_string: str) -> RETURN_VAL_TYPE | None:
        path = self._key_path(prompt, llm_string)
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", LangChainBetaWarning)
            return load(data, allowed_objects="core")

    def update(self, prompt: str, llm_string: str, return_val: RETURN_VAL_TYPE) -> None:
        path = self._key_path(prompt, llm_string)
        payload = dumpd(return_val)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def clear(self, **kwargs: Any) -> None:
        if not self.cache_dir.exists():
            return
        for file_path in self.cache_dir.glob("*.json"):
            file_path.unlink(missing_ok=True)


def _get_rate_limiter() -> InMemoryRateLimiter:
    """Return the process-wide shared rate limiter configured from LLM_RPM."""
    global _rate_limiter
    if _rate_limiter is None:
        rpm_raw = (os.getenv("LLM_RPM") or "8").strip()
        rpm = float(rpm_raw)
        if rpm <= 0:
            raise ValueError("LLM_RPM must be greater than 0")
        _rate_limiter = InMemoryRateLimiter(
            requests_per_second=rpm / 60.0,
            check_every_n_seconds=0.1,
            max_bucket_size=1,
        )
    return _rate_limiter


def get_llm() -> ChatGoogleGenerativeAI:
    """Return a configured ChatGoogleGenerativeAI model with rate limiting and caching."""
    global _cache_registered
    _load_env()
    api_key = _require_env("LLM_API_KEY")
    model = _require_env("LLM_MODEL")

    cache_mode = (os.getenv("LLM_CACHE") or "on").strip().lower()
    if cache_mode not in {"on", "off"}:
        raise ValueError("LLM_CACHE must be 'on' or 'off'")

    if cache_mode == "on":
        if not _cache_registered:
            set_llm_cache(FileCache(PROJECT_ROOT / ".cache" / "llm"))
            _cache_registered = True
    else:
        set_llm_cache(None)
        _cache_registered = False

    from src.common.tracing import get_handler

    handler = get_handler()
    callbacks = [handler] if handler is not None else None

    return ChatGoogleGenerativeAI(
        model=model,
        api_key=api_key,
        request_timeout=60.0,
        retries=5,
        rate_limiter=_get_rate_limiter(),
        callbacks=callbacks,
    )


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Return a configured GoogleGenerativeAIEmbeddings client."""
    _load_env()
    api_key = _require_env("LLM_API_KEY")
    embed_model = _require_env("LLM_EMBED_MODEL")
    return GoogleGenerativeAIEmbeddings(
        model=embed_model,
        api_key=api_key,
    )
