"""End-to-end runner for AgreeWise pipeline."""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from src.common.schema import AuditResult
from src.common.tracing import flush, stage, trace_run, trace_url
from src.pipeline.classifier import extract_policy
from src.pipeline.contradictions import find_contradictions
from src.pipeline.grounder import ground_statements
from src.pipeline.summarizer import summarize

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_RISK_ORDER = {"high": 0, "med": 1, "low": 2}
_VALID_VERSIONS = frozenset({"v1", "v2"})


def build_markdown(
    stem: str,
    result: AuditResult,
    n_statements: int,
    calls: int,
    input_tokens: int,
    output_tokens: int,
    elapsed: float,
) -> str:
    """Format the audit result and pipeline statistics as a Markdown report."""
    lines: list[str] = [f"# Privacy Audit: {stem}", "", "## Summary", result.summary, "", "## Checklist"]
    if result.checklist:
        for item in result.checklist:
            lines.append(f"{item.priority}. {item.item}")
            lines.append(f"> {item.clause_quote}")
    else:
        lines.append("None.")

    lines.extend(["", "## Concerns"])
    sorted_flags = sorted(result.flags, key=lambda f: _RISK_ORDER[f.risk])
    if sorted_flags:
        for flag in sorted_flags:
            lines.append(f"**[{flag.risk.upper()}] {flag.category}**: {flag.explanation}")
            lines.append(f"> {flag.clause_quote}")
            lines.append(f"Law: {flag.law_ref}")
            lines.append("")
    else:
        lines.extend(["None found.", ""])

    lines.append("## Contradictions")
    if result.contradictions:
        for contra in result.contradictions:
            lines.append(f"Statement A:\n> {contra.quote_a}")
            lines.append(f"Statement B:\n> {contra.quote_b}")
            lines.append(contra.explanation)
            lines.append("")
    else:
        lines.extend(["None found.", ""])

    lines.extend(
        [
            "## Pipeline stats",
            f"- Statements: {n_statements}",
            f"- Flags: {len(result.flags)}",
            f"- Contradictions: {len(result.contradictions)}",
            f"- Calls: {calls}",
            f"- Tokens: {input_tokens} in / {output_tokens} out",
            f"- Elapsed: {elapsed}s",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def run_policy(
    policy_text: str,
    stem: str,
    version: str = "v2",
    on_stage: Callable[[str, str, dict[str, Any] | None], None] | None = None,
) -> dict[str, Any]:
    """Run the multi-stage pipeline on policy text and return the result payload.

    Mutates os.environ['PROMPT_VERSION'] temporarily, so this function is not thread-safe.
    """
    if version not in _VALID_VERSIONS:
        raise ValueError(f"Unsupported pipeline version: {version!r}")
    prompts_dir = PROJECT_ROOT / "prompts" / "pipeline"
    if not (prompts_dir / f"ground_{version}.txt").exists() or not (prompts_dir / f"contra_{version}.txt").exists():
        raise ValueError(f"Missing prompt files for version: {version!r}")

    def _notify(name: str, status: str, stats_dict: dict[str, Any] | None) -> None:
        if on_stage is None:
            return
        try:
            on_stage(name, status, stats_dict)
        except Exception:
            pass

    prev_version = os.environ.get("PROMPT_VERSION")
    os.environ["PROMPT_VERSION"] = version
    try:
        with trace_run("agreewise", version, stem):
            t0 = time.perf_counter()

            _notify("extract", "start", None)
            with stage("extract"):
                statements, s_ext = extract_policy(policy_text)
            _notify("extract", "done", s_ext)

            _notify("ground", "start", None)
            with stage("ground"):
                flags, s_gr, verdicts = ground_statements(statements)
            _notify("ground", "done", s_gr)

            _notify("contradictions", "start", None)
            with stage("contradictions"):
                contras, s_co = find_contradictions(statements)
            _notify("contradictions", "done", s_co)

            _notify("summary", "start", None)
            with stage("summary"):
                summary, checklist, s_su = summarize(flags, contras)
            _notify("summary", "done", s_su)

            elapsed = round(time.perf_counter() - t0, 4)

            result = AuditResult(
                summary=summary,
                flags=flags,
                contradictions=contras,
                checklist=checklist,
            )

            total_calls = s_ext["calls"] + s_gr["calls"] + s_co["calls"] + s_su["calls"]
            total_in = s_ext["tokens_in"] + s_gr["tokens_in"] + s_co["tokens_in"] + s_su["tokens_in"]
            total_out = s_ext["tokens_out"] + s_gr["tokens_out"] + s_co["tokens_out"] + s_su["tokens_out"]

            payload: dict[str, Any] = {
                "policy": stem,
                "version": version,
                "calls": total_calls,
                "input_tokens": total_in,
                "output_tokens": total_out,
                "elapsed_seconds": elapsed,
                "result": result.model_dump(mode="json"),
                "statements": [s.model_dump(mode="json") for s in statements],
                "grounding": verdicts,
                "stats": {
                    "extract": s_ext,
                    "ground": s_gr,
                    "contradictions": s_co,
                    "summary": s_su,
                },
            }

        flush()
        return payload
    finally:
        if prev_version is None:
            os.environ.pop("PROMPT_VERSION", None)
        else:
            os.environ["PROMPT_VERSION"] = prev_version


def main() -> int:
    """Run the pipeline on a policy file and save JSON and Markdown reports."""
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m src.pipeline.run_pipeline data/policies/<file>.txt")

    policy_path = Path(sys.argv[1])
    if not policy_path.is_absolute():
        policy_path = PROJECT_ROOT / policy_path
    stem = policy_path.stem
    policy_text = policy_path.read_text(encoding="utf-8")
    ver = (os.getenv("PROMPT_VERSION") or "v1").strip() or "v1"

    payload = run_policy(policy_text, stem, ver)
    result = AuditResult(**payload["result"])

    results_dir = PROJECT_ROOT / "results" / f"pipeline_{ver}"
    results_dir.mkdir(parents=True, exist_ok=True)
    json_path = results_dir / f"{stem}.json"
    md_path = results_dir / f"{stem}.md"

    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(
        build_markdown(
            stem,
            result,
            len(payload["statements"]),
            payload["calls"],
            payload["input_tokens"],
            payload["output_tokens"],
            payload["elapsed_seconds"],
        ),
        encoding="utf-8",
    )
    print(
        f"{json_path} | calls={payload['calls']} "
        f"input_tokens={payload['input_tokens']} output_tokens={payload['output_tokens']} "
        f"elapsed={payload['elapsed_seconds']}s"
    )

    url = trace_url()
    if url:
        print(url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
