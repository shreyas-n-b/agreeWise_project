"""Streamlit frontend for AgreeWise privacy policy auditing."""

from __future__ import annotations

import hashlib
import html
import json
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

from src.app.render import quote_block, render_policy_html, risk_badge
from src.app.service import (
    MAX_WORDS,
    VERSIONS,
    estimate,
    find_quote_span,
    list_samples,
    load_provisions,
    load_sample,
    load_saved,
    report_markdown,
    run_audit,
    validate_input,
)
from src.common.tracing import trace_url
from src.pipeline.validators import NO_PROVISION

st.set_page_config(page_title="AgreeWise", layout="wide")

_RISK_ORDER = {"high": 0, "med": 1, "low": 2}
_VERSION_LABELS = {
    "v0": "v0 - Baseline (one prompt)",
    "v2": "v2 - Pipeline (RAG + validators)",
}
_VERSION_CAPTIONS = {
    "v0": "One prompt over the whole policy, citations written from memory.",
    "v2": "Windows, extraction, quote validator, FAISS retrieval over DPDP/GDPR text, grounded citations, contradiction check.",
}


@st.cache_data
def _cached_span(display_text: str, quote: str) -> tuple[int, int] | None:
    """Cache quote span lookups across Streamlit reruns."""
    return find_quote_span(display_text, quote)


def _short_label(text: str, limit: int = 70) -> str:
    """Collapse whitespace and truncate at the last space before limit with an ellipsis."""
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    cut = clean[:limit].rfind(" ")
    prefix = clean[:cut] if cut > 0 else clean[:limit]
    return f"{prefix}…"


def _finding_label(idx: int, item: dict[str, Any]) -> str:
    """Build a numbered Evidence selectbox label for a contradiction or concern."""
    num = idx + 1
    if item["kind"] == "contradiction":
        return f"#{num} · CONTRADICTION · {_short_label(item['quote_a'])}"
    return f"#{num} · {item['risk'].upper()} · {item['category']} · {_short_label(item['quote'])}"


def _format_done(name: str, stats: dict[str, Any] | None) -> str:
    """Format a stage completion status line from stage statistics."""
    stats = stats or {}
    if name == "extract":
        return f"Done: extract ({stats.get('extracted', 0)} statements from {stats.get('windows', 0)} windows)"
    if name == "ground":
        return f"Done: ground ({stats.get('flagged', 0)} concerns flagged)"
    if name == "contradictions":
        return f"Done: contradictions ({stats.get('confirmed', 0)} found)"
    if name == "summary":
        return "Done: summary (report written)"
    return f"Done: {name}"


def _render_law_info(law_ref: str, version: str, provisions: dict[str, dict[str, Any]]) -> None:
    """Render citation line and optional corpus expander for a concern."""
    if version == "v0":
        st.caption(f"Law: {law_ref} — Citation written by the model; not checked against any source")
        return
    if law_ref == NO_PROVISION:
        st.caption("Law: no_provision_found — No provision found")
        return
    prov = provisions.get(law_ref)
    if prov:
        st.caption(f"Law: {law_ref} — Provision found in the law corpus")
        with st.expander("Law text"):
            st.write(f"**{prov['law']}** — {prov['heading']}")
            st.write(prov["text"])
            if prov.get("source_url"):
                st.markdown(f"[Official source]({prov['source_url']})")
    else:
        st.caption(f"Law: {law_ref}")


def _get_other_version_entry(
    src_mode: str, stem: str, text_key: str, other_ver: str
) -> dict[str, Any] | None:
    """Look up a saved or live session payload for the alternate version."""
    live = st.session_state["results"].get((text_key, other_ver))
    if live is not None:
        return live["payload"]
    if src_mode == "Sample policy":
        return load_saved(stem, other_ver)
    return None


def _render_sidebar() -> tuple[str, str, str, str, dict[str, Any] | None]:
    """Render sidebar controls and return (src_mode, text, stem, version, entry)."""
    if "results" not in st.session_state:
        st.session_state["results"] = {}

    with st.sidebar:
        st.title("AgreeWise")
        st.write("Check Privacy Policies and Terms against DPDP Act 2023 and EU GDPR.")
        st.caption(
            "Not legal advice. Text you run live is sent to the Google Gemini API; "
            "do not paste confidential documents."
        )

        src_mode = st.radio(
            "Policy source",
            ["Sample policy", "Paste text", "Upload .txt"],
            key="src_mode",
        )

        text = ""
        stem = ""
        rerun = False
        if src_mode == "Sample policy":
            samples = list_samples()
            sample = st.selectbox("Choose a sample policy", samples, key="sample")
            rerun = st.checkbox("Re-run live instead of showing the saved result", value=False, key="rerun")
            if sample:
                text = load_sample(sample)
                stem = sample
        elif src_mode == "Paste text":
            text = st.text_area(f"Paste policy text (up to {MAX_WORDS} words)", height=220, key="paste")
        else:
            uploaded = st.file_uploader("Upload a .txt policy file", type=["txt"], key="upload")
            if uploaded is not None:
                text = uploaded.getvalue().decode("utf-8", errors="replace")

        if src_mode != "Sample policy":
            digest = hashlib.sha1(text.encode("utf-8")).hexdigest()
            stem = f"custom_{digest[:8]}"

        text_key = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
        version = st.radio(
            "Version",
            list(VERSIONS),
            horizontal=True,
            format_func=lambda v: _VERSION_LABELS[v],
            key="version",
        )
        st.caption(_VERSION_CAPTIONS[version])

        entry: dict[str, Any] | None = None
        if src_mode == "Sample policy" and not rerun:
            saved = load_saved(stem, version)
            if saved is not None:
                entry = {"payload": saved, "source": "saved"}
            else:
                st.info("No saved result for this sample and version; tick the re-run box.")
        else:
            entry = st.session_state["results"].get((text_key, version))
            if entry is None:
                err = validate_input(text)
                if err is not None:
                    if text.strip():
                        st.error(err)
                    disabled = True
                else:
                    disabled = False
                    est = estimate(text)
                    if version == "v2":
                        minutes = max(1, round(est["seconds"] / 60))
                        st.caption(
                            f"about {est['calls']} LLM calls, roughly {minutes} min at the current rate limit"
                        )
                    else:
                        st.caption("1 LLM call, about 15 seconds")

                if st.button("Run audit", key="run_btn", type="primary", disabled=disabled):
                    try:
                        if version == "v2":
                            with st.status("Running audit...", expanded=True) as status_box:
                                def on_stage(name: str, status: str, stats: dict[str, Any] | None) -> None:
                                    if status == "start":
                                        st.write(f"Running {name}...")
                                    elif status == "done":
                                        st.write(_format_done(name, stats))

                                payload = run_audit(text, stem, version, on_stage=on_stage)
                                status_box.update(label="Audit complete", state="complete")
                        else:
                            with st.status("Running baseline (1 call)...", expanded=True) as status_box:
                                st.write("Running baseline (1 call)...")
                                payload = run_audit(text, stem, version)
                                status_box.update(label="Audit complete", state="complete")
                    except Exception as exc:
                        st.error(f"Audit failed: {str(exc)[:300]}")
                        st.stop()

                    entry = {"payload": payload, "source": "live", "trace_url": trace_url()}
                    st.session_state["results"][(text_key, version)] = entry

    return src_mode, text, stem, version, entry


src_mode, policy_text, stem, version, entry = _render_sidebar()

if entry is None:
    st.title("AgreeWise Privacy Audit")
    st.write(
        "AgreeWise compares privacy policies and terms against India's DPDP Act 2023 and the EU GDPR, "
        "checking quotes verbatim and flagging internal contradictions."
    )
    st.write(
        "- **v0 - Baseline**: sends the full policy in a single prompt with free-text citations.\n"
        "- **v2 - Pipeline**: splits text into windows, validates quotes, retrieves DPDP/GDPR rules via FAISS, "
        "grounds each concern, checks contradictions, and builds a plain summary."
    )
    st.write("Choose a sample policy or paste/upload your own text in the sidebar to begin.")
    st.stop()

payload: dict[str, Any] = entry["payload"]
source: str = entry["source"]
result: dict[str, Any] = payload["result"]
provisions = load_provisions()

raw_flags: list[dict[str, Any]] = result.get("flags", [])
sorted_flags = sorted(raw_flags, key=lambda f: _RISK_ORDER.get(f.get("risk", ""), 9))
contradictions: list[dict[str, Any]] = result.get("contradictions", [])
checklist: list[dict[str, Any]] = result.get("checklist", [])

all_quotes = (
    [f["clause_quote"] for f in sorted_flags]
    + [c["quote_a"] for c in contradictions]
    + [c["quote_b"] for c in contradictions]
    + [item["clause_quote"] for item in checklist]
)
spans_map = {q: _cached_span(policy_text, q) for q in dict.fromkeys(all_quotes)}

st.header(f"{payload.get('policy', stem)} — {_VERSION_LABELS[version]}")
st.caption("Saved result (not re-run)" if source == "saved" else "Live run in this session")

calls_val = 1 if version == "v0" else payload["calls"]
tokens_val = payload["input_tokens"] + payload["output_tokens"]
elapsed_val = float(payload["elapsed_seconds"])

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Flags", len(sorted_flags))
m2.metric("Contradictions", len(contradictions))
m3.metric("LLM calls", calls_val)
m4.metric("Tokens", f"{tokens_val:,}")
m5.metric("Time", f"{elapsed_val:.1f}s")

tab_report, tab_evidence, tab_how = st.tabs(["Report", "Evidence", "How it was produced"])

with tab_report:
    st.info(result.get("summary", ""))

    st.subheader("Checklist")
    if checklist:
        for item in checklist:
            st.write(f"{item['priority']}. {item['item']}")
            with st.expander("Policy text"):
                st.markdown(quote_block(item["clause_quote"]), unsafe_allow_html=True)
    else:
        st.write("None.")

    st.subheader("Concerns")
    if sorted_flags:
        for flag in sorted_flags:
            with st.container(border=True):
                st.markdown(
                    f"{risk_badge(flag['risk'])} &nbsp; **{html.escape(flag['category'])}**",
                    unsafe_allow_html=True,
                )
                st.write(flag["explanation"])
                st.markdown(quote_block(flag["clause_quote"]), unsafe_allow_html=True)
                found = spans_map.get(flag["clause_quote"]) is not None
                st.caption(f"Quote found in the policy text: {'yes' if found else 'no'}")
                _render_law_info(flag["law_ref"], version, provisions)
    else:
        st.write("None found.")

    st.subheader("Contradictions")
    if contradictions:
        for contra in contradictions:
            c1, c2 = st.columns(2)
            with c1:
                st.write("**Statement A**")
                st.markdown(quote_block(contra["quote_a"]), unsafe_allow_html=True)
                fa = spans_map.get(contra["quote_a"]) is not None
                st.caption(f"Quote found in the policy text: {'yes' if fa else 'no'}")
            with c2:
                st.write("**Statement B**")
                st.markdown(quote_block(contra["quote_b"]), unsafe_allow_html=True)
                fb = spans_map.get(contra["quote_b"]) is not None
                st.caption(f"Quote found in the policy text: {'yes' if fb else 'no'}")
            st.write(contra["explanation"])
    else:
        st.write("None found.")

with tab_evidence:
    findings: list[dict[str, Any]] = []
    for contra in contradictions:
        findings.append(
            {
                "kind": "contradiction",
                "quote_a": contra["quote_a"],
                "spans": [spans_map.get(contra["quote_a"]), spans_map.get(contra["quote_b"])],
                "explanation": contra["explanation"],
            }
        )
    for flag in sorted_flags:
        findings.append(
            {
                "kind": "concern",
                "quote": flag["clause_quote"],
                "spans": [spans_map.get(flag["clause_quote"])],
                "risk": flag["risk"],
                "category": flag["category"],
                "explanation": flag["explanation"],
                "law_ref": flag["law_ref"],
            }
        )

    if not findings:
        st.write("No findings to highlight.")
    else:
        text_key = hashlib.sha1(policy_text.encode("utf-8")).hexdigest()[:10]
        sel_idx = st.selectbox(
            "Select a finding",
            options=list(range(len(findings))),
            format_func=lambda i: _finding_label(i, findings[i]),
            key=f"finding_{stem}_{version}_{text_key}",
        )
        sel = findings[sel_idx]
        left_col, right_col = st.columns([3, 2])
        with left_col:
            valid_spans = [sp for sp in sel["spans"] if sp is not None]
            if len(valid_spans) < len(sel["spans"]):
                st.caption("Note: one or more quotes could not be located verbatim in the policy text.")
            components.html(render_policy_html(policy_text, valid_spans), height=480, scrolling=True)
        with right_col:
            if sel["kind"] == "contradiction":
                st.markdown(risk_badge("contradiction"), unsafe_allow_html=True)
                st.write(sel["explanation"])
            else:
                st.markdown(
                    f"{risk_badge(sel['risk'])} &nbsp; **{html.escape(sel['category'])}**",
                    unsafe_allow_html=True,
                )
                st.write(sel["explanation"])
                _render_law_info(sel["law_ref"], version, provisions)

with tab_how:
    if version == "v2":
        stats = payload.get("stats", {})
        st.subheader("Stage statistics")
        rows = [
            {
                "Stage": "extract",
                "Details": (
                    f"windows={stats['extract']['windows']}, calls={stats['extract']['calls']}, "
                    f"extracted={stats['extract']['extracted']}, invalid_first={stats['extract']['invalid_first']}, "
                    f"retried={stats['extract']['retried']}, dropped={stats['extract']['dropped']}"
                ),
            },
            {
                "Stage": "ground",
                "Details": (
                    f"statements={stats['ground']['statements']}, calls={stats['ground']['calls']}, "
                    f"flagged={stats['ground']['flagged']}, ungrounded={stats['ground']['ungrounded']}, "
                    f"cite_invalid_first={stats['ground']['cite_invalid_first']}, "
                    f"cite_dropped={stats['ground']['cite_dropped']}, missing={stats['ground']['missing']}"
                ),
            },
            {
                "Stage": "contradictions",
                "Details": (
                    f"groups={stats['contradictions']['groups']}, calls={stats['contradictions']['calls']}, "
                    f"proposed={stats['contradictions']['proposed']}, confirmed={stats['contradictions']['confirmed']}"
                ),
            },
            {
                "Stage": "summary",
                "Details": (
                    f"findings={stats['summary']['findings']}, "
                    f"summary_words={stats['summary']['summary_words']}, "
                    f"checklist_dropped={stats['summary']['checklist_dropped']}"
                ),
            },
        ]
        st.table(rows)
        st.caption(
            "invalid_first = quotes that failed the verbatim check, retried, dropped; "
            "cite_invalid_first = citations outside the retrieved provisions."
        )
    else:
        st.write(
            f"Model: `{payload.get('model', '')}` | Input tokens: {payload['input_tokens']:,} | "
            f"Output tokens: {payload['output_tokens']:,} | Elapsed: {elapsed_val:.1f}s"
        )
        st.write("One prompt over the whole policy: no validators, no retrieval.")

    text_key = hashlib.sha1(policy_text.encode("utf-8")).hexdigest()[:10]
    other_ver = "v0" if version == "v2" else "v2"
    other_payload = _get_other_version_entry(src_mode, stem, text_key, other_ver)
    if other_payload is not None:
        st.subheader("Comparison: v0 vs v2")
        pair_map = {version: payload, other_ver: other_payload}
        comp_rows = []
        for ver_name in VERSIONS:
            p = pair_map[ver_name]
            r = p["result"]
            comp_rows.append(
                {
                    "Version": ver_name,
                    "Flags": len(r.get("flags", [])),
                    "Contradictions": len(r.get("contradictions", [])),
                    "LLM calls": 1 if ver_name == "v0" else p["calls"],
                    "Input tokens": p["input_tokens"],
                    "Output tokens": p["output_tokens"],
                    "Seconds": round(float(p["elapsed_seconds"]), 1),
                }
            )
        st.table(comp_rows)
        st.caption("Seconds include API rate-limit waits and cache hits.")

    d1, d2 = st.columns(2)
    with d1:
        st.download_button(
            "Download JSON",
            data=json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            file_name=f"{stem}_{version}.json",
            mime="application/json",
            key="dl_json",
        )
    if version == "v2":
        with d2:
            st.download_button(
                "Download Markdown",
                data=report_markdown(payload),
                file_name=f"{stem}_v2.md",
                mime="text/markdown",
                key="dl_md",
            )

    if source == "live":
        url = entry.get("trace_url") or trace_url()
        if url:
            st.markdown(f"[Open the trace in LangFuse]({url})")
