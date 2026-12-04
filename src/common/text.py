"""Text normalization utilities for AgreeWise."""

from __future__ import annotations

import re
import unicodedata

_CHAR_MAP = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u201f": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u00a0": " ",
    }
)


def normalize_text(text: str) -> str:
    """Normalize unicode, quotes, dashes, and whitespace in text."""
    normalized = unicodedata.normalize("NFKC", text).translate(_CHAR_MAP)
    return re.sub(r"\s+", " ", normalized).strip()


def strip_header(text: str) -> str:
    """Strip a metadata header terminated by 10+ '=' characters in the first 15 lines."""
    lines = text.splitlines()
    for idx, line in enumerate(lines[:15]):
        if re.fullmatch(r"={10,}", line.strip()):
            start = idx + 1
            while start < len(lines) and not lines[start].strip():
                start += 1
            return "\n".join(lines[start:])
    return text
