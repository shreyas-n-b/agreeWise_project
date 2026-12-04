"""Evaluation and comparison script for AgreeWise baseline (v0) and pipelines (v1, v2)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from src.pipeline.validators import NO_PROVISION, make_policy_key, match_key, validate_quote

PROJECT_ROOT = Path(__file__).resolve().parents[2]
POLICIES_DIR = PROJECT_ROOT / "data" / "policies"
RESULTS_DIR = PROJECT_ROOT / "results"
CORPUS_PATH = PROJECT_ROOT / "data" / "law_corpus" / "provisions.json"
DEFAULT_STEMS = ["synthetic_acmefit", "spotify", "whatsapp"]
SYSTEMS = ("v0", "v1", "v2")
_CIT_NUM_RE = re.compile(r"(?:article|art|section|sec|s)\.?\s*(\d+)", re.IGNORECASE)


def match(a: str, b: str) -> bool:
    """Return True if non-empty match keys overlap by containment."""
    ka, kb = match_key(a), match_key(b)
    return bool(ka and kb and (ka in kb or kb in ka))


def _load_json(path: Path) -> dict[str, Any] | list[Any] | None:
    """Load a JSON file if present, otherwise return None."""
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _classify_citation(law_ref: str, system: str, corpus_ids: set[str]) -> str:
    """Classify a flag's law_ref as in_corpus, outside, unparsed, or none."""
    text = (law_ref or "").strip()
    if system in {"v1", "v2"}:
        if not text or text == NO_PROVISION:
            return "none"
        return "in_corpus" if text in corpus_ids else "outside"

    low = text.lower()
    if not low or low in {"none", "n/a"}:
        return "none"

    if "gdpr" in low:
        law = "GDPR"
    elif "dpdp" in low or "digital personal data" in low:
        law = "DPDP"
    else:
        law = ""

    num_match = _CIT_NUM_RE.search(text)
    if not law or not num_match:
        return "unparsed"

    prefix = f"{law}-{num_match.group(1)}"
    if any(cid == prefix or cid.startswith(f"{prefix}(") for cid in corpus_ids):
        return "in_corpus"
    return "outside"


def _extract_outputs(
    data: dict[str, Any] | None, system: str
) -> tuple[str, list[tuple[str, str, str]], list[tuple[str, str]], list[str]]:
    """Return (status, flags, contradictions, checklist_quotes) for a system JSON."""
    if data is None:
        return "missing", [], [], []
    if system == "v0" and ("parsing_error" in data or not isinstance(data.get("result"), dict)):
        return "parse_error", [], [], []
    result = data.get("result")
    if not isinstance(result, dict):
        return "parse_error", [], [], []

    flags = [
        (str(f.get("clause_quote", "")), str(f.get("law_ref", "")), str(f.get("risk", "")))
        for f in result.get("flags", [])
    ]
    contras = [
        (str(c.get("quote_a", "")), str(c.get("quote_b", "")))
        for c in result.get("contradictions", [])
    ]
    checklist_quotes = [str(item.get("clause_quote", "")) for item in result.get("checklist", [])]
    return "ok", flags, contras, checklist_quotes


def _score_truth_issue(
    issue: dict[str, Any],
    flags: list[tuple[str, str, str]],
    contras: list[tuple[str, str]],
) -> str:
    """Score one truth issue against extracted flags and contradictions."""
    flag_quotes = [q for q, _, _ in flags]
    contra_sides = [side for pair in contras for side in pair]
    all_quotes = flag_quotes + contra_sides
    q_a = str(issue.get("quote", ""))

    if issue.get("type") == "flag":
        return "caught" if any(match(q, q_a) for q in all_quotes) else "none"

    q_b = str(issue.get("quote_b", ""))
    for a, b in contras:
        if (match(a, q_a) and match(b, q_b)) or (match(a, q_b) and match(b, q_a)):
            return "full"
    if any(match(q, q_a) or match(q, q_b) for q in all_quotes):
        return "partial"
    return "none"


def _loss_stage(issue: dict[str, Any], sys_result: str, sys_data: dict[str, Any] | None, sys_status: str) -> str:
    """Determine where pipeline v1/v2 lost an un-caught or partial truth issue."""
    if sys_status != "ok" or sys_data is None:
        return sys_status
    if sys_result in {"caught", "full"}:
        return "-"

    statements = sys_data.get("statements") or []
    q_a = str(issue.get("quote", ""))
    idx_a = next((i for i, s in enumerate(statements) if match(str(s.get("quote", "")), q_a)), None)

    if issue.get("type") == "contradiction":
        q_b = str(issue.get("quote_b", ""))
        has_b = any(match(str(s.get("quote", "")), q_b) for s in statements)
        if idx_a is None or not has_b:
            return "extraction"
        return "contradiction stage"

    if idx_a is None:
        return "extraction"

    grounding = sys_data.get("grounding")
    if grounding is None:
        return "n/a"
    verdict = next((g for g in grounding if g.get("statement") == idx_a), None)
    if verdict is None:
        return "grounding (missing verdict)"
    return (
        f"grounding (flag={verdict.get('flag')}, risk={verdict.get('risk')}, "
        f"law_ref={verdict.get('law_ref')}, retrieved={verdict.get('retrieved')})"
    )


def _evaluate_system(
    stem: str,
    system: str,
    data: dict[str, Any] | None,
    issues: list[dict[str, Any]],
    policy_key: str,
    corpus_ids: set[str],
) -> dict[str, Any]:
    """Evaluate one system (v0, v1, or v2) on a single policy stem."""
    status, flags, contras, checklist_quotes = _extract_outputs(data, system)
    issue_results = [
        _score_truth_issue(issue, flags, contras) if status == "ok" else status for issue in issues
    ]

    caught_full = sum(1 for r in issue_results if r in {"caught", "full"})
    partial = sum(1 for r in issue_results if r == "partial")

    truth_quotes = [str(it.get("quote", "")) for it in issues] + [
        str(it.get("quote_b", "")) for it in issues if it.get("quote_b")
    ]
    extras = [
        q.replace("\n", " ")[:100]
        for q, _, _ in flags
        if not any(match(q, tq) for tq in truth_quotes)
    ]
    n_flags = len(flags)
    precision: float | None = ((n_flags - len(extras)) / n_flags) if n_flags > 0 else None

    all_system_quotes = (
        [q for q, _, _ in flags]
        + [s for pair in contras for s in pair]
        + checklist_quotes
    )
    fabricated = sum(
        1 for q in all_system_quotes if validate_quote(q, policy_key, min_words=1) == "quote not found in policy"
    )

    citations = {"in_corpus": 0, "outside": 0, "unparsed": 0, "none": 0}
    for _, law_ref, _ in flags:
        citations[_classify_citation(law_ref, system, corpus_ids)] += 1

    calls = (1 if status != "missing" else 0) if system == "v0" else int((data or {}).get("calls", 0))
    tokens_in = int((data or {}).get("input_tokens", 0))
    tokens_out = int((data or {}).get("output_tokens", 0))
    elapsed = float((data or {}).get("elapsed_seconds", 0.0))

    summary: dict[str, Any] = {
        "policy": stem,
        "system": system,
        "status": status,
        "caught_full": caught_full,
        "partial": partial,
        "total_issues": len(issues),
        "flags_count": n_flags,
        "contradictions_count": len(contras),
        "extras_count": len(extras),
        "extras": extras,
        "flag_precision": precision,
        "fabricated_quotes": fabricated,
        "total_quotes": len(all_system_quotes),
        "citations": citations,
        "calls": calls,
        "input_tokens": tokens_in,
        "output_tokens": tokens_out,
        "elapsed_seconds": elapsed,
        "issue_results": issue_results,
    }

    if system in {"v1", "v2"}:
        stats = (data or {}).get("stats") or {}
        ext = stats.get("extract") or {}
        gr = stats.get("ground") or {}
        co = stats.get("contradictions") or {}
        summary["pipeline_stats"] = {
            "statements": len((data or {}).get("statements") or []),
            "windows": int(ext.get("windows", 0)),
            "extract_invalid_first": int(ext.get("invalid_first", 0)),
            "extract_retried": int(ext.get("retried", 0)),
            "extract_dropped": int(ext.get("dropped", 0)),
            "ground_cite_invalid_first": int(gr.get("cite_invalid_first", 0)),
            "ground_cite_dropped": int(gr.get("cite_dropped", 0)),
            "ground_ungrounded": int(gr.get("ungrounded", 0)),
            "ground_missing": int(gr.get("missing", 0)),
            "contradictions_groups": int(co.get("groups", 0)),
            "contradictions_proposed": int(co.get("proposed", 0)),
            "contradictions_confirmed": int(co.get("confirmed", 0)),
        }

    return summary


def _render_markdown(
    rows: list[dict[str, Any]],
    issue_rows: list[dict[str, Any]],
) -> str:
    """Format the evaluation summary tables, extra flags, and notes as Markdown."""
    lines: list[str] = [
        "# AgreeWise Comparison (v0 vs v1 vs v2)",
        "",
        "## Table 1: System Summary per Policy",
        "",
        "| Policy | System | Issues (Full/Partial/Total) | Flags | Flag Precision (Extras) | Fabricated Quotes | Citations (in_corpus/outside/unparsed/none) | Calls | Input Tokens | Output Tokens | Elapsed (s) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        issues_cell = f"{r['caught_full']}/{r['partial']}/{r['total_issues']}" if r["status"] == "ok" else r["status"]
        flags_cell = str(r["flags_count"]) if r["status"] != "missing" else "-"
        prec_cell = f"{r['flag_precision']:.2f} ({r['extras_count']})" if r["flag_precision"] is not None else f"n/a ({r['extras_count']})"
        fab_cell = f"{r['fabricated_quotes']}/{r['total_quotes']}"
        c = r["citations"]
        cit_cell = f"{c['in_corpus']}/{c['outside']}/{c['unparsed']}/{c['none']}"
        lines.append(
            f"| {r['policy']} | {r['system']} | {issues_cell} | {flags_cell} | {prec_cell} | {fab_cell} | {cit_cell} | "
            f"{r['calls']} | {r['input_tokens']} | {r['output_tokens']} | {r['elapsed_seconds']:.4f} |"
        )

    lines.extend(
        [
            "",
            "## Table 2: Per-Issue Comparison",
            "",
            "| Policy | ID | Type | v0 Result | v1 Result | v1 Loss Stage | v2 Result | v2 Loss Stage |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for ir in issue_rows:
        lines.append(
            f"| {ir['policy']} | {ir['id']} | {ir['type']} | {ir['v0_result']} | "
            f"{ir['v1_result']} | {ir['v1_loss_stage']} | {ir['v2_result']} | {ir['v2_loss_stage']} |"
        )

    lines.extend(
        [
            "",
            "## Table 3: Pipeline Validator and Stage Counts per Policy",
            "",
            "| Policy | System | Windows | Statements | Extract (inv/ret/drop) | Ground (cite_inv/cite_drop/ungr/miss) | Contradictions (grp/prop/conf) |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for r in rows:
        if r["system"] not in {"v1", "v2"}:
            continue
        if r["status"] != "ok":
            lines.append(f"| {r['policy']} | {r['system']} | {r['status']} | - | - | - | - |")
            continue
        s = r["pipeline_stats"]
        lines.append(
            f"| {r['policy']} | {r['system']} | {s['windows']} | {s['statements']} | "
            f"{s['extract_invalid_first']}/{s['extract_retried']}/{s['extract_dropped']} | "
            f"{s['ground_cite_invalid_first']}/{s['ground_cite_dropped']}/{s['ground_ungrounded']}/{s['ground_missing']} | "
            f"{s['contradictions_groups']}/{s['contradictions_proposed']}/{s['contradictions_confirmed']} |"
        )

    lines.extend(["", "## Extra flags for manual review", ""])
    for r in rows:
        lines.append(f"### {r['policy']} ({r['system']})")
        if r["status"] != "ok":
            lines.append(f"- Status: {r['status']}")
        elif not r["extras"]:
            lines.append("- None.")
        else:
            for ex in r["extras"]:
                lines.append(f"- {ex}")
        lines.append("")

    lines.extend(
        [
            "## Notes",
            "",
            "- Citations: `in_corpus` means the cited ID or section is verifiable in `provisions.json`, not that the legal interpretation is necessarily correct.",
            "- Cost metrics: `elapsed_seconds` includes API rate-limit waits and cache hits, so `calls`, `input_tokens`, and `output_tokens` are the primary cost metrics.",
            "- Provenance: v2 reused the v1 extraction from cache, so v1 to v2 differs only in the grounding prompt, the contradiction prompt and the corpus additions; v2 was designed after seeing the v1 failures on the real policies, so it is not a clean held-out result.",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    """Compare v0, v1, and v2 outputs across policies and write JSON and Markdown reports."""
    stems = sys.argv[1:] or list(DEFAULT_STEMS)
    corpus = _load_json(CORPUS_PATH) or []
    corpus_ids = {str(p["id"]) for p in corpus if isinstance(p, dict) and "id" in p}

    system_rows: list[dict[str, Any]] = []
    issue_rows: list[dict[str, Any]] = []

    for stem in stems:
        policy_text = (POLICIES_DIR / f"{stem}.txt").read_text(encoding="utf-8")
        policy_key = make_policy_key(policy_text)
        truth = _load_json(POLICIES_DIR / f"{stem}.truth.json") or {}
        issues: list[dict[str, Any]] = list(truth.get("issues", [])) if isinstance(truth, dict) else []

        raw_map: dict[str, dict[str, Any] | None] = {}
        eval_map: dict[str, dict[str, Any]] = {}
        dir_map = {"v0": "baseline_v0", "v1": "pipeline_v1", "v2": "pipeline_v2"}

        for sys_name in SYSTEMS:
            loaded = _load_json(RESULTS_DIR / dir_map[sys_name] / f"{stem}.json")
            raw_obj = loaded if isinstance(loaded, dict) else None
            raw_map[sys_name] = raw_obj
            ev = _evaluate_system(stem, sys_name, raw_obj, issues, policy_key, corpus_ids)
            eval_map[sys_name] = ev
            system_rows.append(ev)

        for idx, issue in enumerate(issues):
            v0_res = eval_map["v0"]["issue_results"][idx]
            v1_res = eval_map["v1"]["issue_results"][idx]
            v2_res = eval_map["v2"]["issue_results"][idx]
            issue_rows.append(
                {
                    "policy": stem,
                    "id": issue.get("id"),
                    "type": issue.get("type"),
                    "v0_result": v0_res,
                    "v1_result": v1_res,
                    "v1_loss_stage": _loss_stage(issue, v1_res, raw_map["v1"], eval_map["v1"]["status"]),
                    "v2_result": v2_res,
                    "v2_loss_stage": _loss_stage(issue, v2_res, raw_map["v2"], eval_map["v2"]["status"]),
                }
            )

    md_text = _render_markdown(system_rows, issue_rows)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "comparison.json").write_text(
        json.dumps({"systems": system_rows, "issues": issue_rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (RESULTS_DIR / "comparison.md").write_text(md_text, encoding="utf-8")
    print(md_text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
