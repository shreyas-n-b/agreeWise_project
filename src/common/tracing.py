"""Langfuse tracing helpers with graceful no-op fallback when disabled."""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

try:
    from langfuse import get_client, propagate_attributes
    from langfuse.langchain import CallbackHandler

    _LANGFUSE_AVAILABLE = True
except Exception:
    get_client = None  # type: ignore[assignment]
    propagate_attributes = None  # type: ignore[assignment]
    CallbackHandler = None  # type: ignore[assignment,misc]
    _LANGFUSE_AVAILABLE = False

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_last_trace_url: str | None = None


def _load_env() -> None:
    """Load environment variables from the project root .env file."""
    load_dotenv(PROJECT_ROOT / ".env", override=False)


def enabled() -> bool:
    """Return True if Langfuse SDK is available, both keys are set, and tracing is not off."""
    _load_env()
    if not _LANGFUSE_AVAILABLE:
        return False
    if (os.getenv("LANGFUSE_TRACING") or "").strip().lower() == "off":
        return False
    pub = (os.getenv("LANGFUSE_PUBLIC_KEY") or "").strip()
    sec = (os.getenv("LANGFUSE_SECRET_KEY") or "").strip()
    return bool(pub and sec)


def get_handler() -> Any | None:
    """Return a Langfuse LangChain CallbackHandler when tracing is enabled, else None."""
    if not enabled() or CallbackHandler is None:
        return None
    try:
        return CallbackHandler()
    except Exception:
        return None


@contextmanager
def trace_run(name: str, version: str, policy: str) -> Iterator[None]:
    """Open a root Langfuse trace span with tags and metadata, flushing on exit."""
    global _last_trace_url
    if not enabled() or get_client is None or propagate_attributes is None:
        yield
        return

    model = (os.getenv("LLM_MODEL") or "").strip()
    metadata = {"version": version, "policy": policy, "model": model}
    stack = ExitStack()
    entered = False
    try:
        client = get_client()
        stack.enter_context(
            client.start_as_current_observation(
                name=name,
                as_type="span",
                version=version,
                metadata=metadata,
            )
        )
        stack.enter_context(
            propagate_attributes(
                trace_name=name,
                version=version,
                tags=[version, policy],
                metadata=metadata,
            )
        )
        entered = True
        tid = client.get_current_trace_id()
        if tid:
            _last_trace_url = client.get_trace_url(trace_id=tid)
    except Exception:
        try:
            stack.close()
        except Exception:
            pass
        entered = False

    try:
        yield
    finally:
        if entered:
            try:
                stack.close()
            except Exception:
                pass
        flush()


@contextmanager
def stage(name: str) -> Iterator[None]:
    """Open a child Langfuse span for a pipeline stage, or no-op when disabled."""
    if not enabled() or get_client is None:
        yield
        return

    stack = ExitStack()
    entered = False
    try:
        client = get_client()
        stack.enter_context(client.start_as_current_observation(name=name, as_type="span"))
        entered = True
    except Exception:
        try:
            stack.close()
        except Exception:
            pass
        entered = False

    try:
        yield
    finally:
        if entered:
            try:
                stack.close()
            except Exception:
                pass


def trace_url() -> str | None:
    """Return the URL of the current or last Langfuse trace, or None if unavailable."""
    if not enabled() or get_client is None:
        return None
    return _last_trace_url


def flush() -> None:
    """Flush pending Langfuse telemetry if tracing is enabled."""
    if not enabled() or get_client is None:
        return
    try:
        get_client().flush()
    except Exception:
        pass
