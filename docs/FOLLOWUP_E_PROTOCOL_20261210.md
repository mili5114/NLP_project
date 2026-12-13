# Project 14 exploratory E follow-up: fixed protocol

This is a post-hoc extension to the frozen A/B/C/D result. The original 108 EVAL episodes remain the course result. The EVAL tasks have already been inspected, so any later E/D EVAL run is exploratory and cannot be described as a fresh held-out test.

## Phase 0 evidence

The read-only analysis script `scripts/analyze_followup_phase0.py` reconstructed each recorded C feedback exactly from its events, then rendered D on the **same C turn**. Across 27 matched EVAL tasks, C triggered its rule 12 times on 12 visible turns, removing 3,146 visible characters in that local contrast. All triggers were in travel tasks. Whole-trajectory input tokens were lower for C on 8 tasks, higher on 1, and equal on 18. The per-task data are in `docs/evidence/followup_phase0_20261210/paired_diagnostics.csv`.

Two annotated observations illustrate why per-turn compression and total task cost differ:

1. `travel_itinerary_planning/grand_tour_vacation`: C omitted flight call 4 on turn 1, hotel call 4 on turn 3, and a hotel call on turn 4. C used 13,606 input tokens and answered 3230 (wrong); D used 16,030 and answered 3295 (correct). The traces diverge after the first feedback: both next call `book_hotel`, but their later actions and hotel choices differ. The missing call cue is a plausible contributor, not a proven cause; model stochastic or path effects cannot be ruled out from one paired run.
2. `travel_itinerary_planning/leisure_and_business_combo`: C omitted flight call 3 on turn 1 and hotel call 4 on turn 2. C and D both answered 1851 correctly, but C made 6 model calls and used 10,545 input tokens, versus D's 5 calls and 8,690 tokens. Saving 280 visible characters on C's affected feedback did not imply lower total tokens because the subsequent path added a call.

The current C renderer drops the whole event line. E is substantively different: it keeps index, tool, arguments and status and replaces only an eligible duplicate `result_repr` with `[see Python output]`. D keeps the full line. Error, blocked, short, opaque and truncated returns remain intact. No standard answers enter model-visible content.

## Pre-registered run and decision

- Condition E uses `configs/conditions/E1.json`: `min_match_chars=24`; code fixes the exact marker. D uses the same threshold in `configs/conditions/C2.json`, with filtering disabled. Keep the course limits, Qwen3.5-4B revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`, seed 4051, and task order unchanged.
- First run one travel DEV task where the C rule has a chance to trigger and `message_decoder/multi_step_decoding_challenge`, each under E and D. Preselected travel task: `travel_itinerary_planning/adventure_trip`. Preserve all outcomes. Check raw event order, feedback reconstruction, budgets, and config identities before scaling.
- Then run all 16 DEV tasks under E and matched D, 32 unique slots, in a new directory. Do not reuse frozen data unless actual code, protocol, model and config identities match. Count failures and timeouts. Score offline and audit against the DEV manifest.
- From a clean checkout of the committed implementation, submit the two-task pilot with `bash scripts/submit_followup_dev.sh`. It creates a fresh `runs/followup/followup_ed_dev_<timestamp>` directory, stores raw Slurm logs and job IDs, and records the exact source commit. Preserve all records, including failures. The later full DEV phase reuses this batch only when `FOLLOWUP_BATCH` names it and the source commit still matches.
- **Go to supplementary E/D EVAL only if** E has at least as many DEV successes as D and E's mean input tokens per task are at least 1% lower than D, with all 32 slots and audit PASS. This is a practical gate, not a significance test. If either outcome fails or the audit is incomplete, stop GPU work and report the negative or inconclusive result.
- If the gate passes, freeze this E code/config and run `bash scripts/submit_followup_eval.sh <followup-batch-root>` for a new matched E/D EVAL batch, 27 tasks each, in a separate directory. After jobs finish, `bash scripts/evaluate_followup_eval.sh <new-eval-batch>` audits and scores the exploratory data without touching the original 108 records. Both evaluators capture raw `sacct` records and allocated GPU-hour summaries in each phase directory.

The DEV go/no-go calculation uses `E_success_count >= D_success_count` and `E_mean_input_tokens <= 0.99 * D_mean_input_tokens`; no threshold or marker changes are allowed after seeing DEV outputs. Before submission, record the exact code commit, model hashes, environment lock, and remaining course GPU allocation in the run directory. No episode or private reference value belongs in the public repo's model-visible path.
