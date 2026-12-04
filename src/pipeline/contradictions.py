"""Contradiction detection stage across grouped policy statements."""

from __future__ import annotations

import os
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate

from src.common.llm import get_llm
from src.common.schema import Contradiction, ContradictionList, Statement

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_CATEGORIES = ("collection", "sharing", "storage", "user_rights", "security")


def find_contradictions(statements: list[Statement]) -> tuple[list[Contradiction], dict[str, int]]:
    """Detect internal contradictions among related policy statements."""
    groups: list[list[int]] = []
    for category in _CATEGORIES:
        idxs = [i for i, stmt in enumerate(statements) if stmt.category == category]
        if len(idxs) >= 2:
            groups.append(idxs)

    has_sharing = any(s.category == "sharing" for s in statements)
    has_rights = any(s.category == "user_rights" for s in statements)
    if has_sharing and has_rights:
        cross = [
            i for i, stmt in enumerate(statements) if stmt.category in {"sharing", "user_rights"}
        ]
        if len(cross) >= 2:
            groups.append(cross)

    stats = {
        "groups": len(groups),
        "calls": 0,
        "tokens_in": 0,
        "tokens_out": 0,
        "proposed": 0,
        "confirmed": 0,
    }
    if not groups:
        return [], stats

    ver = (os.getenv("PROMPT_VERSION") or "v1").strip() or "v1"
    prompt_path = PROJECT_ROOT / "prompts" / "pipeline" / f"contra_{ver}.txt"
    system_text = prompt_path.read_text(encoding="utf-8")
    prompt = ChatPromptTemplate.from_messages([("system", system_text), ("human", "{payload}")])
    chain = prompt | get_llm().with_structured_output(ContradictionList, include_raw=True)

    contradictions: list[Contradiction] = []
    seen_pairs: set[tuple[int, int]] = set()

    for group in groups:
        payload = "\n".join(
            f"[{pos}] (risk {statements[orig_idx].risk}) {statements[orig_idx].quote}"
            for pos, orig_idx in enumerate(group, start=1)
        )

        stats["calls"] += 1
        resp = chain.invoke({"payload": payload})
        raw_msg = resp.get("raw")
        usage = getattr(raw_msg, "usage_metadata", None) or {}
        stats["tokens_in"] += int(usage.get("input_tokens", 0))
        stats["tokens_out"] += int(usage.get("output_tokens", 0))

        if resp.get("parsing_error") is not None:
            raise resp["parsing_error"]
        parsed = resp.get("parsed")
        if parsed is None:
            raise ValueError("Parsed ContradictionList was None")

        stats["proposed"] += len(parsed.items)
        m = len(group)
        for item in parsed.items:
            if not item.contradiction:
                continue
            if not (1 <= item.index_a <= m and 1 <= item.index_b <= m):
                continue
            if item.index_a == item.index_b:
                continue
            orig_a = group[item.index_a - 1]
            orig_b = group[item.index_b - 1]
            pair = (orig_a, orig_b) if orig_a < orig_b else (orig_b, orig_a)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            contradictions.append(
                Contradiction(
                    quote_a=statements[pair[0]].quote,
                    quote_b=statements[pair[1]].quote,
                    explanation=item.explanation,
                )
            )
            stats["confirmed"] += 1

    return contradictions, stats
