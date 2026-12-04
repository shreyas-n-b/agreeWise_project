"""Service layer wrapping AgreeWise runners, samples, estimates, and quote spans for the UI."""

from __future__ import annotations

import functools
import json
import math
import os
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from src.baseline.run_baseline import run_baseline_policy
from src.common.schema import AuditResult
from src.common.text import strip_header
from src.pipeline import run_pipeline
from src.pipeline.chunker import make_windows
from src.pipeline.validators import match_key

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)

MAX_WORDS = 3000
MIN_WORDS = 60
VERSIONS = ("v0", "v2")
SAMPLE_EXCLUDE = {"ANNOTATION_NOTES"}

_RUN_LOCK = threading.Lock()


def list_samples() -> list[str]:
    """Return sorted policy sample stems excluding annotation notes and clause sheets."""
    policies_dir = PROJECT_ROOT / "data" / "policies"
    return sorted(
        p.stem
        for p in policies_dir.glob("*.txt")
        if p.stem not in SAMPLE_EXCLUDE and ".clauses" not in p.name
    )


def load_sample(stem: str) -> str:
    """Load a sample policy text file as UTF-8 with any metadata header stripped."""
    path = PROJECT_ROOT / "data" / "policies" / f"{stem}.txt"
    return strip_header(path.read_text(encoding="utf-8"))


def load_saved(stem: str, version: str) -> dict[str, Any] | None:
    """Load a saved audit JSON for stem and version, or return None if unavailable or errored."""
    if version == "v0":
        path = PROJECT_ROOT / "results" / "baseline_v0" / f"{stem}.json"
    elif version == "v2":
        path = PROJECT_ROOT / "results" / "pipeline_v2" / f"{stem}.json"
    else:
        return None
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or "parsing_error" in data:
        return None
    return data


def validate_input(text: str) -> str | None:
    """Validate policy word count against MIN_WORDS and MAX_WORDS."""
    n_words = len(text.split())
    if n_words < MIN_WORDS:
        return f"Policy text is too short ({n_words} words); minimum is {MIN_WORDS} words."
    if n_words > MAX_WORDS:
        return f"Policy text is too long ({n_words} words); maximum is {MAX_WORDS} words."
    return None


def estimate(text: str) -> dict[str, int]:
    """Estimate pipeline windows, LLM calls, and runtime seconds for input text."""
    windows = len(make_windows(text))
    calls = windows + math.ceil(10 * windows / 6) + 7
    rpm = int((os.getenv("LLM_RPM") or "8").strip() or "8")
    seconds = round(calls * 60 / rpm)
    return {"windows": windows, "calls": calls, "seconds": seconds}


def find_quote_span(text: str, quote: str) -> tuple[int, int] | None:
    """Locate quote in text using match_key tolerance and return (start, end) indices."""
    quote_key = match_key(quote)
    if not quote_key:
        return None

    norm_chars: list[str] = []
    orig_indices: list[int] = []
    for idx, ch in enumerate(text):
        mapped = match_key(ch)
        for nch in mapped:
            norm_chars.append(nch)
            orig_indices.append(idx)

    joined = "".join(norm_chars)
    pos = joined.find(quote_key)
    if pos == -1:
        return None
    return orig_indices[pos], orig_indices[pos + len(quote_key) - 1] + 1


@functools.lru_cache(maxsize=1)
def load_provisions() -> dict[str, dict[str, Any]]:
    """Load and cache legal provision records keyed by provision id."""
    path = PROJECT_ROOT / "data" / "law_corpus" / "provisions.json"
    records = json.loads(path.read_text(encoding="utf-8"))
    return {str(rec["id"]): rec for rec in records}


def report_markdown(payload: dict[str, Any]) -> str:
    """Render a saved or newly run audit payload as a Markdown report."""
    result = AuditResult(**payload["result"])
    return run_pipeline.build_markdown(
        payload["policy"],
        result,
        len(payload.get("statements", [])),
        payload.get("calls", 1),
        payload["input_tokens"],
        payload["output_tokens"],
        payload["elapsed_seconds"],
    )


def run_audit(
    text: str,
    stem: str,
    version: str,
    on_stage: Callable[[str, str, dict[str, Any] | None], None] | None = None,
) -> dict[str, Any]:
    """Run either the v0 baseline or v2 pipeline serialized under a module-level lock."""
    if version not in VERSIONS:
        raise ValueError(f"Unsupported version: {version!r}")

    with _RUN_LOCK:
        if version == "v0":
            if on_stage is not None:
                try:
                    on_stage("baseline", "start", None)
                except Exception:
                    pass
            payload = run_baseline_policy(text, stem)
            if on_stage is not None:
                try:
                    on_stage("baseline", "done", None)
                except Exception:
                    pass
            return payload

        return run_pipeline.run_policy(text, stem, "v2", on_stage)
