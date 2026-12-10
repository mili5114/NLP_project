"""Exploratory E feedback: retain call structure while shortening duplicate returns.

This is a post-hoc follow-up condition, separate from frozen A/B/C/D.
"""
from __future__ import annotations

from hashlib import sha256
from typing import Any

from .baselines import DEFAULT_TRACE_FORMAT, _event_line
from .selective import (
    DEFAULT_PYTHON_BODY_BUDGET,
    OBSERVER_TRUNCATION_MARKER,
    PYTHON_HEADER,
    _matchable_return,
    _normalize,
    _render_trace,
    _truncate,
)

DUPLICATE_MARKER = "[see Python output]"


def build_feedback_for_condition(
    *, python_output: str, events: list[dict[str, Any]], condition: str,
    settings: dict[str, Any],
) -> dict[str, Any]:
    if condition != "E":
        raise ValueError(f"Anchored feedback supports E only, got {condition!r}")
    limit = settings["feedback_characters"]
    body_budget = settings.get("python_body_budget", DEFAULT_PYTHON_BODY_BUDGET)
    min_chars = settings.get("min_match_chars", 24)
    if limit < len(PYTHON_HEADER) or body_budget < 1 or min_chars < 1:
        raise ValueError("Invalid E feedback budget or matching threshold")

    truncation_marker = settings.get("truncation_marker", OBSERVER_TRUNCATION_MARKER)
    body_limit = min(body_budget, limit - len(PYTHON_HEADER))
    visible_python, python_suffix = _truncate(python_output, body_limit, truncation_marker)
    python_block = PYTHON_HEADER + visible_python + python_suffix
    normalized_python = _normalize(visible_python)
    fmt = {**DEFAULT_TRACE_FORMAT, **settings.get("full_trace_format", {})}
    original_lines = []
    anchored_lines = []
    replaced = []
    matchable_count = 0
    for event in events:
        index = event["index"]
        original_lines.append((index, _event_line(event, fmt)))
        value = _matchable_return(event, min_chars)
        matchable_count += bool(value)
        if value and value in normalized_python:
            replaced.append(index)
            anchored_lines.append((index, _event_line({**event, "result_repr": DUPLICATE_MARKER}, fmt)))
        else:
            anchored_lines.append((index, _event_line(event, fmt)))

    trace_settings = {"header": "\n\n" + fmt["prefix"],
                      "limit": limit - len(python_block), "marker": truncation_marker}
    trace, fully_visible, anchored_chars = _render_trace(anchored_lines, **trace_settings)
    original_trace, _, original_chars = _render_trace(original_lines, **trace_settings)
    text = python_block + trace
    python_truncated = len(visible_python) < len(python_output)
    trace_truncated = anchored_chars > trace_settings["limit"]
    return {
        "text": text,
        "metadata": {
            "event_count": len(events),
            "matchable_event_count": matchable_count,
            "rule_trigger_count": len(replaced),
            "replaced_return_indices": replaced,
            "selected_event_indices": [index for index, _ in anchored_lines],
            "omitted_event_indices": [],
            "fully_visible_event_indices": fully_visible,
            "python_truncated": python_truncated,
            "trace_truncated": trace_truncated,
            "truncated": python_truncated or trace_truncated,
            "chars_before_filtering": len(python_block) + original_chars,
            "chars_after_filtering": len(python_block) + anchored_chars,
            "feedback_chars": len(text),
            "feedback_sha256": sha256(text.encode("utf-8")).hexdigest(),
            "visible_feedback_changed": trace != original_trace,
        },
    }
