# Team update — 2026-12-12

## E/D full DEV is complete

The follow-up batch is `runs/followup/followup_ed_dev_20261210_222709/full_dev` (reported server path). D job `14450540`; E job `14450541`.

- The executor reports audit `PASS`: all 32 slots are present (16 per condition), `synthetic=false`, with zero errors or warnings. It reports matching runner commit `ba9058d6edc5a9fca470c41b6ca57214a6390e14` and formal version checks.
- D: 14/16 successful; mean input 8887.75 tokens/task; mean output 640.1.
- E: 14/16 successful; mean input 8798.9375 tokens/task; mean output 639.9.
- Paired success outcomes: 14 both correct, 2 both incorrect, no discordant tasks. The shared failures are `message_decoder/multi_step_decoding_challenge` and `trade_calculator/optimizing_bulk_purchase_discounts`.
- E used fewer input tokens on four travel tasks (831, 299, 163 and 128 saved) and tied on the other 12. Total saved: 1421 tokens across 16 tasks.

## Gate interpretation

E's mean input reduction is 0.99927%. The registered requirement is at least 1%, or E mean input tokens <= 0.99 × D = 8798.8725. E measured 8798.9375, exceeding that ceiling by 0.065 token/task. Therefore `gate_pass=false` and `STOP_OR_INCONCLUSIVE` are correct. The `thresholds` booleans in `gate.json` are fixed display fields; use `gate_pass` for the decision. Do not round this into a pass or change the threshold after observing results.

The public paired table and chart are in `docs/evidence/followup_dev_20261210/`. They are transcribed from WorkBuddy's report that recomputed results from `scored.jsonl`; they are not a substitute for the raw server batch.

## E/D EVAL queue

The team separately chose to keep a post-hoc exploratory E/D EVAL pair queued despite the DEV gate not passing. Jobs `14470627` (D) and `14470628` (E) were reported `PENDING/Priority` at the latest check. Do not cancel or duplicate them. When both finish, audit and score them as `EXPLORATORY_POST_HOC_EVAL` in a separate directory. Never merge them with or use them to replace the original frozen A/B/C/D EVAL (108 episodes).

## Archive items still needed from the server

Please sync the canonical full DEV batch byte-for-byte, including `index.jsonl`, `decision/audit.json`, `decision/scored.jsonl`, `decision/gate.json`, every episode/turn/manifest, `jobs.tsv`, both raw Slurm `.out/.err` logs, full `config_shas.json`, `sacct`, and resource summaries. Keep private reference answers out of the public repository. The summary files currently in this checkout are explicitly marked as reported/transcribed until verified against those canonical files.

## Existing course result remains frozen

The report and poster's main result remains the original A/B/C/D EVAL: 27 distinct tasks per condition. The 16-task E/D DEV follow-up is supplemental and exploratory; it does not change the frozen course result or establish a broad improvement.
