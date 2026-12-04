"""Final summary and prioritized checklist generation stage for pipeline v1."""

from __future__ import annotations

from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate

from src.common.llm import get_llm
from src.common.schema import ChecklistItem, Contradiction, Flag, SummaryResult

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROMPT_PATH = PROJECT_ROOT / "prompts" / "pipeline" / "summ_v1.txt"
_RISK_ORDER = {"high": 0, "med": 1, "low": 2}


def summarize(
    flags: list[Flag], contradictions: list[Contradiction]
) -> tuple[str, list[ChecklistItem], dict[str, int]]:
    """Produce a plain-language summary and prioritized checklist from verified findings."""
    if not flags and not contradictions:
        empty_summary = "No concerning statements were found in this policy."
        return (
            empty_summary,
            [],
            {
                "calls": 0,
                "tokens_in": 0,
                "tokens_out": 0,
                "findings": 0,
                "summary_words": len(empty_summary.split()),
                "checklist_dropped": 0,
            },
        )

    sorted_flags = sorted(flags, key=lambda f: _RISK_ORDER[f.risk])
    blocks: list[str] = []
    finding_quotes: dict[int, str] = {}

    idx = 0
    for c in contradictions:
        idx += 1
        finding_quotes[idx] = c.quote_a
        blocks.append(
            f"[{idx}] contradiction | risk high\n"
            f"Explanation: {c.explanation}\n"
            f"Statement A: {c.quote_a[:250]}\n"
            f"Statement B: {c.quote_b[:250]}"
        )
    for f in sorted_flags:
        idx += 1
        finding_quotes[idx] = f.clause_quote
        blocks.append(
            f"[{idx}] concern | risk {f.risk} | category {f.category} | law {f.law_ref}\n"
            f"Explanation: {f.explanation}\n"
            f"Statement: {f.clause_quote[:250]}"
        )

    n_findings = idx
    payload = "\n\n".join(blocks)

    system_text = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = ChatPromptTemplate.from_messages([("system", system_text), ("human", "{payload}")])
    chain = prompt | get_llm().with_structured_output(SummaryResult, include_raw=True)

    resp = chain.invoke({"payload": payload})
    raw_msg = resp.get("raw")
    usage = getattr(raw_msg, "usage_metadata", None) or {}
    tokens_in = int(usage.get("input_tokens", 0))
    tokens_out = int(usage.get("output_tokens", 0))

    if resp.get("parsing_error") is not None:
        raise resp["parsing_error"]
    parsed = resp.get("parsed")
    if parsed is None:
        raise ValueError("Parsed SummaryResult was None")

    valid_entries = []
    seen_findings: set[int] = set()
    dropped = 0
    for entry in parsed.checklist:
        if 1 <= entry.finding <= n_findings and entry.finding not in seen_findings:
            seen_findings.add(entry.finding)
            valid_entries.append(entry)
        else:
            dropped += 1

    valid_entries.sort(key=lambda e: e.priority)
    kept_entries = valid_entries[:8]
    dropped += len(valid_entries) - len(kept_entries)

    checklist = [
        ChecklistItem(
            priority=prio,
            item=entry.item,
            clause_quote=finding_quotes[entry.finding],
        )
        for prio, entry in enumerate(kept_entries, start=1)
    ]

    stats = {
        "calls": 1,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "findings": n_findings,
        "summary_words": len(parsed.summary.split()),
        "checklist_dropped": dropped,
    }
    return parsed.summary, checklist, stats
