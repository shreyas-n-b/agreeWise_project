"""Validation helpers for policy quotes and retrieved provision identifiers."""

from __future__ import annotations

import re

from src.common.text import normalize_text, strip_header

NO_PROVISION = "no_provision_found"


def match_key(text: str) -> str:
    """Return normalized text with all whitespace and asterisks removed."""
    return re.sub(r"[\s*]+", "", normalize_text(text))


def make_policy_key(policy_text: str) -> str:
    """Build a match key from policy text after stripping any metadata header."""
    return match_key(strip_header(policy_text))


def validate_quote(quote: str, policy_key: str, min_words: int = 4) -> str | None:
    """Validate that a quote is non-empty, long enough, and present in policy_key."""
    if not quote or not quote.strip():
        return "empty quote"
    if len(quote.split()) < min_words:
        return "quote too short"
    if match_key(quote) not in policy_key:
        return "quote not found in policy"
    return None


def validate_provision_id(pid: str, retrieved_ids: list[str]) -> str | None:
    """Validate that a provision id is NO_PROVISION or present in retrieved_ids."""
    if pid == NO_PROVISION or pid in retrieved_ids:
        return None
    return f"provision id not in retrieved set: {pid}"
