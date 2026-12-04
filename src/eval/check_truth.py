"""Truth-key validator and clause-sheet generator for AgreeWise policies."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from src.common.schema import Clause
from src.common.text import normalize_text
from src.pipeline.chunker import chunk_policy

PROJECT_ROOT = Path(__file__).resolve().parents[2]
POLICIES_DIR = PROJECT_ROOT / "data" / "policies"
VALID_CATEGORIES = frozenset({"collection", "sharing", "storage", "user_rights", "security"})
VALID_TYPES = frozenset({"flag", "contradiction"})


def _locate_quote(norm_quote: str, clauses: list[Clause]) -> tuple[list[str], str]:
    """Return matching clause id(s) and match status (EXACT, PARTIAL, SPANS, or NONE)."""
    exact = [c.id for c in clauses if c.text == norm_quote]
    if exact:
        return exact, "EXACT"
    partial = [c.id for c in clauses if norm_quote in c.text]
    if partial:
        return partial, "PARTIAL"
    for start in range(len(clauses)):
        joined = ""
        for end in range(start, len(clauses)):
            joined = clauses[end].text if end == start else f"{joined} {clauses[end].text}"
            if norm_quote in joined:
                return [c.id for c in clauses[start : end + 1]], "SPANS"
            if len(joined) > len(norm_quote) + 500:
                break
    return [], "NONE"


def _write_sheet(stem: str) -> int:
    """Write data/policies/<stem>.clauses.txt and print its path."""
    policy_path = POLICIES_DIR / f"{stem}.txt"
    clauses = chunk_policy(policy_path.read_text(encoding="utf-8"))
    out_path = POLICIES_DIR / f"{stem}.clauses.txt"
    lines = [f"{c.id} | {c.section} | {c.text}" for c in clauses]
    out_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    print(out_path)
    return 0


def _validate_truth(stem: str) -> int:
    """Validate data/policies/<stem>.truth.json against data/policies/<stem>.txt."""
    policy_path = POLICIES_DIR / f"{stem}.txt"
    truth_path = POLICIES_DIR / f"{stem}.truth.json"

    norm_policy = normalize_text(policy_path.read_text(encoding="utf-8"))
    clauses = chunk_policy(policy_path.read_text(encoding="utf-8"))

    try:
        truth = json.loads(truth_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: failed to load {truth_path}: {exc}")
        return 1

    issues = truth.get("issues")
    if not isinstance(issues, list):
        print("ERROR: 'issues' must be a list")
        return 1

    seen_ids: set[str] = set()
    counts: Counter[str] = Counter()
    errors = 0

    for idx, issue in enumerate(issues, start=1):
        issue_errs: list[str] = []
        warnings: list[str] = []

        issue_id = issue.get("id")
        if not isinstance(issue_id, str) or not issue_id.strip():
            issue_errs.append("missing id")
            issue_id = f"#{idx}"
        elif issue_id in seen_ids:
            issue_errs.append(f"duplicate id {issue_id}")
        else:
            seen_ids.add(issue_id)

        issue_type = issue.get("type")
        if issue_type not in VALID_TYPES:
            issue_errs.append(f"invalid type {issue_type!r}")
        else:
            counts[issue_type] += 1

        if issue_type == "flag" and issue.get("category") not in VALID_CATEGORIES:
            issue_errs.append(f"invalid category {issue.get('category')!r}")

        quote_fields = ["quote"]
        if issue_type == "contradiction":
            if not isinstance(issue.get("quote_b"), str) or not issue["quote_b"].strip():
                issue_errs.append("missing quote_b")
            else:
                quote_fields.append("quote_b")

        matched_parts: list[str] = []
        for field in quote_fields:
            raw_q = issue.get(field)
            if not isinstance(raw_q, str) or not raw_q.strip():
                issue_errs.append(f"missing {field}")
                continue
            nq = normalize_text(raw_q)
            if nq not in norm_policy:
                issue_errs.append(f"{field} not found in normalized policy")
                matched_parts.append(f"{field}=MISSING")
                continue
            cids, status = _locate_quote(nq, clauses)
            matched_parts.append(f"{field}->[{','.join(cids) or 'NONE'}]")
            if status in {"PARTIAL", "SPANS"}:
                warnings.append(f"{field}:{status}")

        errors += len(issue_errs)
        detail = " ".join(matched_parts)
        notes = []
        if warnings:
            notes.append("WARN(" + ", ".join(warnings) + ")")
        if issue_errs:
            notes.append("ERR(" + "; ".join(issue_errs) + ")")
        status_str = " ".join(notes) if notes else "OK"
        print(f"{issue_id} | {issue_type} | {detail} | {status_str}")

    summary = ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "none"
    print(f"Summary: {summary} (total={len(issues)}, errors={errors})")
    return 1 if errors else 0


def main() -> int:
    """CLI entry point for validating truth files or generating clause sheets."""
    parser = argparse.ArgumentParser(description="Validate truth JSON or emit clause sheets.")
    parser.add_argument("policy_stem", help="Policy filename stem under data/policies/")
    parser.add_argument("--sheet", action="store_true", help="Write <stem>.clauses.txt")
    args = parser.parse_args()
    if args.sheet:
        return _write_sheet(args.policy_stem)
    return _validate_truth(args.policy_stem)


if __name__ == "__main__":
    raise SystemExit(main())
