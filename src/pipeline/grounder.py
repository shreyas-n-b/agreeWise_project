"""Legal grounding stage comparing extracted statements against retrieved provisions."""

from __future__ import annotations

import os
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate

from src.common.llm import get_llm
from src.common.schema import Flag, GroundedItem, GroundedList, Provision, Statement
from src.pipeline.retriever import retrieve
from src.pipeline.validators import NO_PROVISION, validate_provision_id

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def ground_statements(
    statements: list[Statement], batch_size: int = 6
) -> tuple[list[Flag], dict[str, int], list[dict[str, object]]]:
    """Ground extracted statements against retrieved law provisions and return flags, stats, and verdicts."""
    stats = {
        "statements": len(statements),
        "calls": 0,
        "tokens_in": 0,
        "tokens_out": 0,
        "flagged": 0,
        "ungrounded": 0,
        "cite_invalid_first": 0,
        "cite_dropped": 0,
        "missing": 0,
    }
    if not statements:
        return [], stats, []

    retrieved_all: list[list[Provision]] = retrieve([s.quote for s in statements], k=4)
    ver = (os.getenv("PROMPT_VERSION") or "v1").strip() or "v1"
    prompt_path = PROJECT_ROOT / "prompts" / "pipeline" / f"ground_{ver}.txt"
    system_text = prompt_path.read_text(encoding="utf-8")
    prompt = ChatPromptTemplate.from_messages([("system", system_text), ("human", "{payload}")])
    chain = prompt | get_llm().with_structured_output(GroundedList, include_raw=True)

    flags: list[Flag] = []
    verdicts: list[dict[str, object]] = []

    for start in range(0, len(statements), batch_size):
        batch_stmts = statements[start : start + batch_size]
        batch_cands = retrieved_all[start : start + batch_size]

        blocks: list[str] = []
        for idx, (stmt, cands) in enumerate(zip(batch_stmts, batch_cands), start=1):
            cand_lines = [
                f"- {p.id} | {p.law} | {p.heading} | {' '.join(p.text.split())}"
                for p in cands
            ]
            blocks.append(
                f"[{idx}] category: {stmt.category}, extracted risk: {stmt.risk}\n"
                f"Statement: {stmt.quote}\n"
                "Candidate provisions:\n" + "\n".join(cand_lines)
            )
        payload = "\n\n".join(blocks)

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
            raise ValueError("Parsed GroundedList was None")

        mapped: dict[int, GroundedItem] = {}
        for item in parsed.items:
            if 1 <= item.index <= len(batch_stmts) and item.index not in mapped:
                mapped[item.index] = item

        invalid_positions: list[int] = []
        for pos in range(1, len(batch_stmts) + 1):
            item = mapped.get(pos)
            if item is None:
                continue
            cand_ids = [p.id for p in batch_cands[pos - 1]]
            if validate_provision_id(item.law_ref, cand_ids) is not None:
                invalid_positions.append(pos)

        stats["cite_invalid_first"] += len(invalid_positions)

        if invalid_positions:
            retry_blocks: list[str] = []
            for r_idx, pos in enumerate(invalid_positions, start=1):
                stmt = batch_stmts[pos - 1]
                cands = batch_cands[pos - 1]
                cand_lines = [
                    f"- {p.id} | {p.law} | {p.heading} | {' '.join(p.text.split())}"
                    for p in cands
                ]
                retry_blocks.append(
                    f"[{r_idx}] category: {stmt.category}, extracted risk: {stmt.risk}\n"
                    f"Statement: {stmt.quote}\n"
                    "Candidate provisions:\n" + "\n".join(cand_lines)
                )
            retry_payload = (
                "\n\n".join(retry_blocks)
                + "\n\nCorrection: the law_ref you gave was not in that statement's candidate list. "
                "Choose an ID from its list or write no_provision_found."
            )

            stats["calls"] += 1
            retry_resp = chain.invoke({"payload": retry_payload})
            retry_raw = retry_resp.get("raw")
            retry_usage = getattr(retry_raw, "usage_metadata", None) or {}
            stats["tokens_in"] += int(retry_usage.get("input_tokens", 0))
            stats["tokens_out"] += int(retry_usage.get("output_tokens", 0))

            if retry_resp.get("parsing_error") is not None:
                raise retry_resp["parsing_error"]
            retry_parsed = retry_resp.get("parsed")
            if retry_parsed is None:
                raise ValueError("Parsed GroundedList on retry was None")

            retry_mapped: dict[int, GroundedItem] = {}
            for item in retry_parsed.items:
                if 1 <= item.index <= len(invalid_positions) and item.index not in retry_mapped:
                    retry_mapped[item.index] = item

            for r_idx, pos in enumerate(invalid_positions, start=1):
                r_item = retry_mapped.get(r_idx)
                if r_item is None:
                    del mapped[pos]
                    continue
                cand_ids = [p.id for p in batch_cands[pos - 1]]
                if validate_provision_id(r_item.law_ref, cand_ids) is not None:
                    stats["cite_dropped"] += 1
                    r_item = r_item.model_copy(update={"law_ref": NO_PROVISION})
                mapped[pos] = r_item

        for pos, stmt in enumerate(batch_stmts, start=1):
            stmt_idx = start + pos - 1
            retrieved_ids = [p.id for p in batch_cands[pos - 1]]
            item = mapped.get(pos)
            if item is None:
                stats["missing"] += 1
                verdicts.append(
                    {
                        "statement": stmt_idx,
                        "flag": None,
                        "risk": None,
                        "law_ref": None,
                        "explanation": None,
                        "retrieved": retrieved_ids,
                    }
                )
                continue
            verdicts.append(
                {
                    "statement": stmt_idx,
                    "flag": item.flag,
                    "risk": item.risk,
                    "law_ref": item.law_ref,
                    "explanation": item.explanation,
                    "retrieved": retrieved_ids,
                }
            )
            if item.flag:
                stats["flagged"] += 1
                if item.law_ref == NO_PROVISION:
                    stats["ungrounded"] += 1
                flags.append(
                    Flag(
                        clause_id=None,
                        clause_quote=stmt.quote,
                        category=stmt.category,
                        risk=item.risk,
                        explanation=item.explanation,
                        law_ref=item.law_ref,
                    )
                )

    return flags, stats, verdicts
