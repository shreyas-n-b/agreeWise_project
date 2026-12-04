"""Baseline (v0) single-call privacy policy auditor."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from src.common.llm import get_llm
from src.common.schema import AuditResult
from src.common.tracing import flush, trace_run

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROMPT_PATH = PROJECT_ROOT / "prompts" / "baseline" / "v0.txt"
RESULTS_DIR = PROJECT_ROOT / "results" / "baseline_v0"


def run_baseline_policy(policy_text: str, stem: str) -> dict[str, Any]:
    """Run the v0 baseline audit on policy text and return the result payload."""
    prompt_text = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = ChatPromptTemplate.from_template(prompt_text)

    with trace_run("agreewise", "v0", stem):
        llm = get_llm()
        chain = prompt | llm.with_structured_output(AuditResult, include_raw=True)

        t0 = time.perf_counter()
        response = chain.invoke({"policy_text": policy_text})
        elapsed = round(time.perf_counter() - t0, 4)

        raw_msg = response.get("raw")
        usage = getattr(raw_msg, "usage_metadata", None) or {}
        input_tokens = int(usage.get("input_tokens", 0))
        output_tokens = int(usage.get("output_tokens", 0))

        parsed = response.get("parsed")
        parsing_error = response.get("parsing_error")

        payload: dict[str, Any] = {
            "version": "baseline_v0",
            "policy": stem,
            "model": llm.model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "elapsed_seconds": elapsed,
        }

        if parsing_error is not None or parsed is None:
            payload["parsing_error"] = (
                str(parsing_error) if parsing_error is not None else "Parsed AuditResult was None"
            )
            payload["raw"] = raw_msg.content if raw_msg is not None else None
        else:
            payload["result"] = parsed.model_dump()

    flush()
    return payload


def main() -> int:
    """Run the v0 baseline audit on a policy file and save JSON results."""
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m src.baseline.run_baseline data/policies/<file>.txt")

    policy_path = Path(sys.argv[1])
    if not policy_path.is_absolute():
        policy_path = PROJECT_ROOT / policy_path
    policy_text = policy_path.read_text(encoding="utf-8")

    payload = run_baseline_policy(policy_text, policy_path.stem)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / f"{policy_path.stem}.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{out_path} | input_tokens={payload['input_tokens']} output_tokens={payload['output_tokens']}")
    return 1 if "parsing_error" in payload else 0


if __name__ == "__main__":
    raise SystemExit(main())
