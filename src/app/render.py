"""Pure HTML rendering helpers for AgreeWise Streamlit views."""

from __future__ import annotations

import html

_RISK_COLORS = {
    "high": "#c0392b",
    "med": "#b9770e",
    "low": "#1e8449",
}


def risk_badge(risk: str) -> str:
    """Return an HTML badge span colored by risk level with escaped uppercase text."""
    clean = (risk or "").strip()
    color = _RISK_COLORS.get(clean.lower(), "#566573")
    label = html.escape(clean.upper())
    return (
        f'<span style="display:inline-block;padding:2px 8px;border-radius:4px;'
        f'background:{color};color:#fff;font-weight:700;font-size:12px;">{label}</span>'
    )


def quote_block(text: str) -> str:
    """Return a theme-friendly HTML blockquote containing escaped text."""
    escaped = html.escape(text)
    return (
        '<blockquote style="margin:6px 0;padding:8px 12px;'
        'border-left:4px solid rgba(128,128,128,0.6);'
        'background:rgba(128,128,128,0.12);border-radius:0 4px 4px 0;'
        f'color:inherit;">{escaped}</blockquote>'
    )


def render_policy_html(text: str, spans: list[tuple[int, int]]) -> str:
    """Return a standalone HTML document highlighting non-overlapping spans in text."""
    length = len(text)
    valid = sorted(
        (start, end)
        for start, end in spans
        if isinstance(start, int) and isinstance(end, int) and 0 <= start < end <= length
    )
    kept: list[tuple[int, int]] = []
    for start, end in valid:
        if not kept or start >= kept[-1][1]:
            kept.append((start, end))

    parts: list[str] = []
    cursor = 0
    for idx, (start, end) in enumerate(kept):
        if cursor < start:
            parts.append(html.escape(text[cursor:start]))
        snippet = html.escape(text[start:end])
        parts.append(f'<mark id="m{idx}" class="c{idx % 2}">{snippet}</mark>')
        cursor = end
    if cursor < length:
        parts.append(html.escape(text[cursor:]))

    body = "".join(parts)
    return (
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\"><style>"
        "html,body{margin:0;padding:0;background:#fafafa;color:#222;}"
        ".policy{white-space:pre-wrap;font:14px sans-serif;line-height:1.5;background:#fafafa;color:#222;padding:12px;}"
        "mark{color:#000;padding:1px 2px;border-radius:2px;}"
        "mark.c0{background:#ffe066;}"
        "mark.c1{background:#9be7ff;}"
        "</style></head><body>"
        f'<div class="policy">{body}</div>'
        '<script>window.addEventListener("load",function(){'
        'var el=document.getElementById("m0");'
        'if(el){el.scrollIntoView({block:"center"});}'
        "});</script></body></html>"
    )
