# Results and analysis — formal frozen EVAL

The frozen C2 method (minimum match length 24) was selected on DEV before EVAL. All four conditions use runner a02fdd9 and Qwen3.5-4B at the fixed revision, with 27 held-out tasks each. All 108 records pass the independent completeness/protocol audit (zero errors/warnings), source/version/config checks and score-to-audit binding. Incorrect and missing answers remain in the denominator. Tokens are summed across every call in each task, then averaged across all 27 tasks.

## Main comparison

| Condition | Recorded / expected | Success | Success rate | Mean input tokens/task | Mean output tokens/task | Mean calls/task |
|---|---:|---:|---:|---:|---:|---:|
| A: official output | 27/27 | 19 | 70.37% | 12572.22 | 823.41 | 8.44 |
| B: Full Trace | 27/27 | 22 | 81.48% | 11153.81 | 594.70 | 6.56 |
| C: selected Python-first filtering (C2) | 27/27 | 23 | 85.19% | 10982.93 | 591.85 | 6.74 |
| D: matched Python-first, no filtering | 27/27 | 24 | 88.89% | 11120.74 | 605.67 | 6.74 |

C has one more success than B and 1.53% lower mean input tokens. However, D has one more success than C, while C reduces input tokens by only 1.24% relative to D. Thus this batch supports a modest aggregate token reduction, but does not establish that filtering improves success. C versus B changes both feedback ordering and filtering; C versus D isolates the filtering switch. D was not substituted for the DEV-selected C after observing EVAL.

Figures: [success rate](../figures/eval_freeze_v1/success_rate.png), [tokens](../figures/eval_freeze_v1/token_cost.png), [paired outcomes](../figures/eval_freeze_v1/paired_outcomes.png); each also has a PDF. Source tables and exact values: docs/evidence/eval_freeze_v1_20261130/.

## Paired outcomes and cases

C versus B: 22 both correct, one C-only correct, zero B-only correct, four both wrong. C versus D: 23 both correct, zero C-only correct, one D-only correct, three both wrong. Each comparison has only one discordant task; no statistical superiority claim is warranted from these counts. Task-level input savings are not uniform.

| Task | Comparison and observed outcome | Input tokens (C / target) | Calls (C / target) |
|---|---|---:|---:|
| message_decoder/length_based_decoding_puzzle | C succeeds, B fails; C uses its reserved final-only call | 14883 / 2405 | 13 / 3 |
| travel_itinerary_planning/grand_tour_vacation | C fails, D succeeds; first feedback difference at turn 1 | 13606 / 16030 | 7 / 7 |
| travel_itinerary_planning/leisure_and_business_combo | Both succeed; C spends more input tokens and one extra call | 10545 / 8690 | 6 / 5 |
| travel_itinerary_planning/last_minute_tokyo_trip | Both succeed; C uses fewer tokens and calls | 3345 / 5007 | 3 / 4 |
| web_browsing/total_price_of_selected_items_1 | Both C/D have no answer after turn exhaustion | 34180 / 34180 | 13 / 13 |
| message_decoder/shortest_caesar_decoded_message | Both succeed with matching token/call totals; no feedback difference | 6949 / 6949 | 6 / 6 |

These are descriptive examples, not causal proofs of why a particular answer changed. Evidence paths, terminations and first differing feedback turns are recorded in cases.json. In particular, lower per-feedback size does not guarantee fewer total trajectory tokens: downstream actions and call counts can change.

## Validity, coverage and resources

A has five no-answer episodes; B/C/D each have two. The other unsuccessful episodes contain answers that fail the offline scorer. No failures were removed or rerun to improve scores. Across the batch there are 769 model calls, 896 tool executions and 11 blocked attempts. Eighteen reserved final-only calls execute no tools and use at most 128 output tokens. Maximum task wall time is 93.246 seconds: the real 180-second cutoff is not exercised. string_length now has 26 recorded attempts, closing the earlier absence of that real tool path. All 619 action feedbacks were independently reconstructed and matched against text and metadata.

Online records use HPC absolute paths. C retained the originals and made a local-only trajectory mapping with SHA256 hashes for episode/manifest/turns files; no answers, usage or terminations were changed. Initial unmapped audit failures were path-resolution errors, not missing trajectories. Public evidence excludes reference-answer text. The online-record reference scan passed, but does not prove hard environment isolation.

The four formal jobs are 14210032–14210035, one A40 each. WorkBuddy reports active durations 19m28s, 14m37s, 13m48s and 13m39s: 1.026 GPU-hours total, including job startup/warmup. This is a reported formal-job subtotal, not independently retrieved sacct evidence or total project cost; add preparation/verification/failed active jobs without double counting. Queue time is reported separately and is not GPU compute time. Host fingerprint comparison inside the same SSH session is not independent server authentication.

Limitations include one model, one seed, 27 fixed tasks, feedback truncation, same-process execution and limited discordant pairs. DEV results and legacy EVAL/DEV v4 remain separate from this formal batch. Do not retune after EVAL. The final report must still be assembled with the setup/method sections and references within the course page limit.
