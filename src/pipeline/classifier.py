"""Window-based privacy statement extraction stage for pipeline v1."""

from __future__ import annotations

import json
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate

from src.common.llm import get_llm
from src.common.schema import Statement, StatementList, Window
from src.pipeline.chunker import make_windows
from src.pipeline.validators import make_policy_key, match_key, validate_quote

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROMPT_PATH = PROJECT_ROOT / "prompts" / "pipeline" / "extract_v1.txt"
EXAMPLES_PATH = PROJECT_ROOT / "prompts" / "pipeline" / "extract_v1_examples.json"


def extract_window(window: Window, policy_key: str) -> tuple[list[Statement], dict[str, int]]:
    """Extract and quote-validate privacy statements from a single policy window."""
    system_text = PROMPT_PATH.read_text(encoding="utf-8")
    raw_examples = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
    examples = [
        {"input": ex["input"], "output": json.dumps({"statements": ex["statements"]})}
        for ex in raw_examples
    ]
    example_prompt = ChatPromptTemplate.from_messages(
        [("human", "Section:\n{input}"), ("ai", "{output}")]
    )
    few_shot = FewShotChatMessagePromptTemplate(
        example_prompt=example_prompt,
        examples=examples,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_text),
            few_shot,
            ("human", "Section:\n{window_text}{feedback}"),
        ]
    )

    chain = prompt | get_llm().with_structured_output(StatementList, include_raw=True)

    response = chain.invoke({"window_text": window.text, "feedback": ""})
    raw_msg = response.get("raw")
    usage = getattr(raw_msg, "usage_metadata", None) or {}
    tokens_in = int(usage.get("input_tokens", 0))
    tokens_out = int(usage.get("output_tokens", 0))

    parsing_error = response.get("parsing_error")
    if parsing_error is not None:
        raise parsing_error
    parsed = response.get("parsed")
    if parsed is None:
        raise ValueError("Parsed StatementList was None")

    first_statements: list[Statement] = parsed.statements
    kept: list[Statement] = []
    seen_keys: set[str] = set()
    failed_quotes: list[str] = []

    for stmt in first_statements:
        if validate_quote(stmt.quote, policy_key) is None:
            key = match_key(stmt.quote)
            if key not in seen_keys:
                kept.append(stmt)
                seen_keys.add(key)
        else:
            failed_quotes.append(stmt.quote)

    calls = 1
    invalid_first = len(failed_quotes)
    retried = 0
    dropped = 0

    if failed_quotes:
        retried = 1
        calls += 1
        feedback = (
            "\n\nCorrection: these quotes were not found word for word in the section: "
            + " | ".join(failed_quotes)
            + ". Return the full list again and copy every quote exactly."
        )
        retry_resp = chain.invoke({"window_text": window.text, "feedback": feedback})
        retry_raw = retry_resp.get("raw")
        retry_usage = getattr(retry_raw, "usage_metadata", None) or {}
        tokens_in += int(retry_usage.get("input_tokens", 0))
        tokens_out += int(retry_usage.get("output_tokens", 0))

        retry_err = retry_resp.get("parsing_error")
        if retry_err is not None:
            raise retry_err
        retry_parsed = retry_resp.get("parsed")
        if retry_parsed is None:
            raise ValueError("Parsed StatementList on retry was None")

        for stmt in retry_parsed.statements:
            if validate_quote(stmt.quote, policy_key) is None:
                key = match_key(stmt.quote)
                if key not in seen_keys:
                    kept.append(stmt)
                    seen_keys.add(key)
            else:
                dropped += 1

    stats = {
        "calls": calls,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "extracted": len(first_statements),
        "invalid_first": invalid_first,
        "retried": retried,
        "dropped": dropped,
    }
    return kept, stats


def extract_policy(policy_text: str) -> tuple[list[Statement], dict[str, int]]:
    """Extract deduplicated, quote-validated statements across all policy windows."""
    policy_key = make_policy_key(policy_text)
    windows = make_windows(policy_text)

    merged: list[Statement] = []
    seen_keys: set[str] = set()
    totals = {
        "windows": len(windows),
        "calls": 0,
        "tokens_in": 0,
        "tokens_out": 0,
        "extracted": 0,
        "invalid_first": 0,
        "retried": 0,
        "dropped": 0,
    }

    for window in windows:
        stmts, stats = extract_window(window, policy_key)
        for key in ("calls", "tokens_in", "tokens_out", "extracted", "invalid_first", "retried", "dropped"):
            totals[key] += stats[key]
        for stmt in stmts:
            qkey = match_key(stmt.quote)
            if qkey not in seen_keys:
                merged.append(stmt)
                seen_keys.add(qkey)

    return merged, totals
