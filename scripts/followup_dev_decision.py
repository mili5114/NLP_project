#!/usr/bin/env python
"""Apply the preregistered DEV gate to scored D/E records and audit status."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.evaluation.io import read_json, read_jsonl, write_json  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scored")
    ap.add_argument("audit")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    scored = read_jsonl(args.scored)
    audit = read_json(args.audit)
    by_condition = {c: [r for r in scored if r.get("condition") == c] for c in ("D", "E")}
    issues = []
    for c in ("D", "E"):
        slots = [r.get("task_id") for r in by_condition[c]]
        if len(slots) != 16 or len(set(slots)) != 16:
            issues.append(f"{c}_slots_not_16_unique")
        if any(type(r.get("success")) is not bool for r in by_condition[c]):
            issues.append(f"{c}_success_not_boolean")
        if any(type(r.get("input_tokens")) is not int or r["input_tokens"] < 0 for r in by_condition[c]):
            issues.append(f"{c}_input_usage_missing_or_invalid")
    if {r.get("task_id") for r in by_condition["D"]} != {r.get("task_id") for r in by_condition["E"]}:
        issues.append("D_E_task_sets_not_matched")
    if audit.get("status") != "PASS" or audit.get("errors") or audit.get("warnings"):
        issues.append("audit_not_pass")
    d, e = by_condition["D"], by_condition["E"]
    ds = sum(r.get("success") is True for r in d)
    es = sum(r.get("success") is True for r in e)
    dmean = sum(r["input_tokens"] for r in d) / len(d) if len(d) == 16 else None
    emean = sum(r["input_tokens"] for r in e) / len(e) if len(e) == 16 else None
    gate = not issues and es >= ds and emean <= 0.99 * dmean
    payload = {
        "protocol": "docs/FOLLOWUP_E_PROTOCOL_20261210.md",
        "audit_status": audit.get("status"),
        "issues": issues,
        "D_successes": ds,
        "E_successes": es,
        "D_mean_input_tokens": dmean,
        "E_mean_input_tokens": emean,
        "E_input_reduction_fraction": (1 - emean / dmean) if dmean else None,
        "gate_pass": gate,
        "decision": "PROCEED_TO_EXPLORATORY_EVAL" if gate else "STOP_OR_INCONCLUSIVE",
        "thresholds": {"E_successes_gte_D": True, "E_mean_input_tokens_lte_99pct_D": True},
        "note": "Practical preregistered gate, not a significance test. EVAL is post-hoc exploratory because the original EVAL was inspected.",
    }
    write_json(args.out, payload)
    return 0 if not issues else 2


if __name__ == "__main__":
    raise SystemExit(main())
