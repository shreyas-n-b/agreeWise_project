"""Deterministic policy chunking and section-aware batching."""

from __future__ import annotations

import re

from src.common.schema import Clause, Window
from src.common.text import normalize_text, strip_header

_LIST_ITEM_RE = re.compile(
    r"^(?:[-*\u2022\u25cf\u25e6\u25aa\u25ab]|"
    r"\d{1,3}[.)]|"
    r"\([a-zA-Z0-9]{1,3}\)|"
    r"[a-zA-Z][.)])\s+(.+)$"
)
_MD_HEADING_RE = re.compile(r"^#{1,6}\s+(.+)$")
_NUM_HEADING_RE = re.compile(
    r"^(?:\d+(?:\.\d+)*\.?|section\s+\d+[a-z]?\.?(?:\s*[:\-])?)\s+\S",
    re.IGNORECASE,
)
_TITLE_STOPWORDS = frozenset(
    {"a", "an", "the", "and", "or", "of", "to", "in", "for", "on", "with"}
)
_ABBREVS = frozenset(
    {
        "e.g.", "E.g.", "i.e.", "I.e.", "etc.", "Etc.",
        "Inc.", "Ltd.", "Corp.", "Co.", "No.", "vs.", "Vs.",
        "U.S.", "U.K.", "Mr.", "Mrs.", "Ms.", "Dr.",
    }
)
_SENT_END_RE = re.compile(r'[.!?]["\')\]]*(?=\s|$)')


def _is_list_item(line: str) -> str | None:
    """Return the item body if line starts with a list marker, else None."""
    match = _LIST_ITEM_RE.match(line)
    return match.group(1).strip() if match else None


def _is_title_case_heading(
    line: str, preceded_by_blank_or_first: bool, next_line: str | None
) -> bool:
    """Return True if line satisfies the Title Case heading criteria."""
    if not preceded_by_blank_or_first or next_line is None:
        return False
    if len(line) > 80 or line.endswith((".", "!", "?", ";", ",", ":")):
        return False
    words = line.split()
    if len(words) > 10:
        return False
    sig_words = [
        cleaned
        for raw in words
        for cleaned in (raw.strip(".,:;!?\"'()[]{}-"),)
        if any(ch.isalpha() for ch in cleaned) and cleaned.lower() not in _TITLE_STOPWORDS
    ]
    if not sig_words:
        return False
    cap_count = sum(1 for word in sig_words if word[0].isupper())
    return (cap_count / len(sig_words)) >= 0.6


def _is_heading(
    line: str,
    preceded_by_blank_or_first: bool,
    next_line: str | None,
    in_list: bool,
) -> tuple[bool, str]:
    """Return (is_heading, cleaned_heading) for a normalized single line."""
    if len(line) > 80 or line.endswith((".", ":")):
        return False, line
    if _is_list_item(line) is not None and (in_list or not _NUM_HEADING_RE.match(line)):
        return False, line
    md = _MD_HEADING_RE.match(line)
    if md:
        return True, md.group(1).strip()
    if not in_list and _NUM_HEADING_RE.match(line):
        return True, line
    if (
        _is_list_item(line) is None
        and any(ch.isalpha() for ch in line)
        and line == line.upper()
    ):
        return True, line
    if _is_list_item(line) is None and _is_title_case_heading(
        line, preceded_by_blank_or_first, next_line
    ):
        return True, line
    return False, line


def _split_sentences(block: str) -> list[str]:
    """Split a normalized block into sentences while preserving decimals and abbreviations."""
    text = normalize_text(block)
    if not text:
        return []
    sentences: list[str] = []
    start = 0
    for match in _SENT_END_RE.finditer(text):
        end = match.end()
        if end >= len(text):
            continue
        punct_end = match.start() + 1
        tok_start = text.rfind(" ", start, punct_end) + 1
        token = text[tok_start:punct_end].lstrip("\"'([")
        if token in _ABBREVS:
            continue
        rest = text[end:].lstrip()
        if not rest or not (rest[0].isupper() or rest[0].isdigit() or rest[0] in "\"'(["):
            continue
        part = text[start:end].strip()
        if part:
            sentences.append(part)
        start = len(text) - len(rest)
    tail = text[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


def chunk_policy(text: str) -> list[Clause]:
    """Segment policy text into normalized sentence-level Clause objects.

    Used for annotation sheets and quote location; the pipeline reads windows.
    """
    text = strip_header(text)
    raw_lines = [normalize_text(line) for line in text.splitlines()]
    blocks: list[tuple[str | None, str]] = []
    current_section: str | None = None
    buffer: list[str] = []
    in_list = False
    prev_blank = True

    def flush() -> None:
        if buffer:
            blocks.append((current_section, " ".join(buffer)))
            buffer.clear()

    for idx, line in enumerate(raw_lines):
        if not line:
            flush()
            in_list = False
            prev_blank = True
            continue

        next_line = next((ln for ln in raw_lines[idx + 1 :] if ln), None)
        is_head, heading_text = _is_heading(line, prev_blank, next_line, in_list)
        if is_head:
            flush()
            current_section = heading_text
            in_list = False
            prev_blank = False
            continue

        item_body = _is_list_item(line)
        if item_body is not None:
            flush()
            buffer.append(item_body)
            in_list = True
            prev_blank = False
            continue

        if line.endswith(":") and next_line is not None and _is_list_item(next_line) is not None:
            in_list = True
        buffer.append(line)
        prev_blank = False

    flush()

    clauses: list[Clause] = []
    for section, block in blocks:
        for sentence in _split_sentences(block):
            normalized = normalize_text(sentence)
            if not any(ch.isalpha() for ch in normalized):
                continue
            clauses.append(
                Clause(id=f"c{len(clauses) + 1}", text=normalized, section=section)
            )
    return clauses


def batch_clauses(clauses: list[Clause], max_size: int = 12) -> list[list[Clause]]:
    """Group consecutive clauses into section-preserving batches of at most max_size."""
    if max_size <= 0:
        raise ValueError("max_size must be positive")
    if not clauses:
        return []

    section_runs: list[list[Clause]] = []
    for clause in clauses:
        if section_runs and section_runs[-1][0].section == clause.section:
            section_runs[-1].append(clause)
        else:
            section_runs.append([clause])

    chunks: list[list[Clause]] = []
    for run in section_runs:
        for start in range(0, len(run), max_size):
            chunks.append(run[start : start + max_size])

    batches: list[list[Clause]] = []
    current: list[Clause] = []
    for chunk in chunks:
        if current and len(current) + len(chunk) > max_size:
            batches.append(current)
            current = list(chunk)
        else:
            current.extend(chunk)
    if current:
        batches.append(current)
    return batches


def _split_oversized_block(block: str, max_words: int) -> list[str]:
    """Split a block exceeding max_words at sentence boundaries."""
    if len(block.split()) <= max_words:
        return [block]
    pieces: list[str] = []
    current: list[str] = []
    current_words = 0
    for sentence in _split_sentences(block):
        s_words = len(sentence.split())
        if current and current_words + s_words > max_words:
            pieces.append(" ".join(current))
            current = [sentence]
            current_words = s_words
        else:
            current.append(sentence)
            current_words += s_words
    if current:
        pieces.append(" ".join(current))
    return pieces


def make_windows(
    text: str,
    target_words: int = 300,
    max_words: int = 400,
    overlap_words: int = 40,
) -> list[Window]:
    """Split header-stripped policy text into overlapping boundary-aware windows."""
    if target_words <= 0 or max_words < target_words or overlap_words < 0:
        raise ValueError("Invalid window size parameters")

    body = strip_header(text).replace("\r\n", "\n")
    raw_blocks = [normalize_text(b) for b in re.split(r"\n\s*\n", body)]
    blocks: list[str] = []
    for block in raw_blocks:
        if block:
            blocks.extend(_split_oversized_block(block, max_words))
    if not blocks:
        return []

    windows: list[Window] = []
    current: list[str] = []
    current_words = 0
    has_real_block = False

    def close_window(forced: bool) -> None:
        nonlocal current, current_words, has_real_block
        window_text = "\n".join(current)
        windows.append(Window(id=f"w{len(windows) + 1}", text=window_text))
        if forced and overlap_words > 0:
            tail_words = window_text.split()[-overlap_words:]
            overlap = " ".join(tail_words)
            current = [overlap] if overlap else []
            current_words = len(tail_words) if overlap else 0
        else:
            current = []
            current_words = 0
        has_real_block = False

    for block in blocks:
        b_words = len(block.split())
        if has_real_block and current_words + b_words > max_words:
            close_window(forced=True)
        if not has_real_block and current and current_words + b_words > max_words:
            available = max_words - b_words
            if available > 0:
                trimmed = current[0].split()[-available:]
                current = [" ".join(trimmed)]
                current_words = len(trimmed)
            else:
                current = []
                current_words = 0

        current.append(block)
        current_words += b_words
        has_real_block = True

        if current_words >= target_words and block.endswith((".", "!", "?", ":")):
            close_window(forced=False)

    if has_real_block:
        close_window(forced=False)

    return windows
