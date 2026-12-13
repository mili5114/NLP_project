# Selective Tool Feedback for CodeAct
## A Frozen Evaluation of Redundancy Filtering

AIAA4051 Project 14 | Team review copy | 30 November 2026

Authors: Sibei Lyu / Zhuoer Xu / Qidan Zheng.

### Abstract

We study whether removing redundant execution feedback helps a code-action agent solve multi-tool tasks at lower interaction cost. Starting from the official CodeAct implementation, we compare official output (A), full execution trace (B), Python-first selective feedback (C), and a matched Python-first renderer without filtering (D). We use the prescribed Qwen3.5-4B model and a fixed 16-task development / 27-task evaluation split. Three DEV thresholds are compared before freezing C2 at 24 characters. All 108 held-out task-condition records are retained and independently audited. Successes are 19, 22, 23 and 24 for A/B/C/D. C uses 1.53% fewer input tokens than B and succeeds on one additional task. Against its matched ablation D, however, C saves only 1.24% input tokens and loses one success. Paired trajectories reveal both shorter and longer downstream interactions. The result is a modest aggregate cost-quality trade-off, not evidence that redundancy filtering improves accuracy.

### 1. Motivation and research question

A tool-using agent receives observations between actions. Their presentation determines what enters the next model prompt: a return may be visible in interpreter output, repeated in an execution trace, or obscured by truncation. Repetition can consume context while preserving an explicit association between a tool call and its return. Removing it may therefore save space while making subsequent decisions harder. Our question is whether conservative deduplication reduces measured cost without degrading success under a fixed execution protocol.

CodeAct represents actions as executable Python code and supports multi-turn revision after interpreter observations [1]. Its official repository supplies the task and tool framework reused here [2]. This project changes neither model training nor the tool set. It tests one feedback rule inside the prescribed course adaptation [3], rather than reproducing the original paper's model-level benchmark claims.

### 1.1 Contributions and evaluation logic

We provide a local model runner with ordered tool-event records, a shared C/D feedback renderer, and a DEV-only threshold selection procedure. A separate offline toolchain validates task coverage, protocol/version identity and score-to-audit binding before producing results. The formal run contains every planned task, including wrong answers and no-answer episodes. Six contrasting trajectory cases support the behavioral analysis.

C versus B compares both presentation order and filtering. It cannot isolate deduplication. C versus D holds the renderer and budgets fixed while disabling only the filtering rule; this is the central ablation. A supplies the official-output baseline. We retain the DEV-selected C even though D later has higher EVAL success, avoiding post-EVAL strategy selection.

### 1.2 Related work and scope

ReAct interleaves reasoning with environment-facing actions [4], while CodeAct uses executable Python as the action space [1]. MINT evaluates multi-turn tool use and natural-language feedback [5]. Together they motivate inspecting the interaction loop rather than only final predictions. Our experiment is narrower: it keeps the model and tools fixed and changes the representation of already-produced execution feedback. We do not reproduce ReAct or MINT as extra baselines, add teacher feedback, or claim a new action representation.

<!-- PAGE -->
### 2. Feedback method and DEV selection

#### 2.1 Four feedback conditions

| Condition | Model-visible feedback after an action |
|---|---|
| A | Official task/interpreter output, following the course baseline processing. |
| B | Full ordered tool trace, followed by original interpreter output, under the same 2000-character cap. |
| C | Python output first, followed by a selectively filtered tool trace. |
| D | The same Python-first renderer as C, with filtering disabled. |

C/D allocate at most 1000 characters to the Python-output body, then fill remaining space with ordered trace lines. Headers and truncation markers count toward the total 2000-character cap. The renderer records selected event indices separately from fully visible events: a retained line may itself be truncated. Filtering an event beyond the visible trace prefix need not change the text actually received by the model.

#### 2.2 Conservative duplicate-return rule

For each successful event, let r be its observer-saved return text and P the source portion of Python output that remains visible after truncation. Normalize both by collapsing whitespace, preserving case and punctuation. Remove the event from C's trace only if the entire normalized r occurs in normalized P and its length is at least the threshold tau. D applies no removal. Null-like, opaque, short and already-truncated representations remain; exceptions and blocked attempts are always retained.

This is a deterministic substring heuristic, not semantic equivalence or a proof of redundancy. A return body can be present while the association with a tool name and arguments remains useful. Conversely, a short value is deliberately preserved even if repeated. The rule never prevents the actual tool call: its execution and state effects occur before feedback rendering.

Algorithm: execute the action and record real events; truncate the Python body within its budget; classify matchable returns; remove qualifying trace events only for C; render the remaining trace in call order; apply the shared cap and log the final text hash, selected/omitted indices, trigger count and visible-change flag.

#### 2.3 DEV-only choice

| Candidate | Threshold | DEV correct / 16 | Mean input tokens / task |
|---|---:|---:|---:|
| C1 | 12 | 14 | 10405.50 |
| C2 | 24 | 14 | 10318.00 |
| C3 | 48 | 14 | 10318.00 |
| D, matched to C2 | 24 | 14 | 10574.875 |

The registered ordering is maximum successes, minimum mean input tokens, then smallest candidate number. C2 and C3 tie on the first two criteria, so C2 is frozen. C2/D have identical DEV success outcomes; C2 uses 2.43% fewer input tokens. These DEV observations motivate evaluation, not a claim about held-out behavior. EVAL did not trigger a new threshold search.

<!-- PAGE -->
### 3. Experimental protocol and reproducibility

#### 3.1 Fixed model, tasks and runtime

We use the fixed 43-task M3ToolEval subset: 16 DEV tasks and 27 EVAL tasks across message decoding, trade calculation, travel planning and web browsing. The prescribed upstream commit is d607f56c and the formal runner commit is a02fdd9; full identities appear in Appendix A. All four conditions run Qwen3.5-4B at the fixed model/tokenizer revision, BF16, greedy decoding, non-thinking mode and seed 4051. They share prompts, parser, tools, task initialization and resource limits.

The local Transformers backend replaces upstream API inference. Task parsing uses the upstream generation parser; an episode ends on the first parseable Answer, regardless of its offline correctness. Each task/condition gets a fresh interpreter and tool state, while variables persist within that task. The environment specification fixes Python 3.10 and six core package versions; a full dependency lock is preserved. The execution handoff reports rebuilding that lock in the formal account. Complete original environment-build and verification logs remain a final packaging item rather than an independently confirmed attachment.

#### 3.2 Budgets and termination

| Resource | Common limit |
|---|---|
| Model calls | Up to 12 interaction turns plus one reserved final-only call |
| Output tokens | 384 per interaction; 128 final-only; 3072 total |
| Context | 16384 tokens |
| Tool attempts | 4 per code block; 32 per task, including blocked attempts |
| Time | 180 seconds per task; 15 seconds per code block |
| Feedback | 2000 characters, including truncation markers |

Calls exceeding the tool-attempt limit are recorded as blocked and not executed; earlier effects are retained. Once the cumulative task-attempt budget is used, the next model call must be final-only, with no tools executed. Time/context hard stops take priority. Decoding receives an absolute deadline, and code-block timeouts are clamped by remaining task time. The formal batch does not exercise an actual 180-second cutoff, so CPU regression coverage is not presented as real deadline-path evidence.

#### 3.3 Offline scoring and independent acceptance

Each episode stores a manifest, task-level record and per-call JSONL trace. Reference answers are kept out of online prompts/feedback and used locally by the scorer. Numeric outputs must be finite Decimal values within absolute error 1e-6; strings are stripped and matched exactly [3]. No answer counts as incorrect. We sum input/output tokens across every call within a task, then average over all 27 tasks, including failures.

The acceptance gate checks 108 unique official slots, code/model/configuration identity, per-turn budgets and token totals. Aggregation binds its scored input to the audited fingerprint and run/config identities. HPC absolute trajectory paths are resolved through a separate local mapping with original file hashes, without editing raw records. The batch passes with zero errors or warnings. All 619 action feedbacks independently reconstruct exactly; 145 CPU tests also pass. These checks do not establish a hard security sandbox or independently authenticate the SSH server.

<!-- PAGE -->
### 4. Held-out results

| Condition | Correct / 27 | Success | Mean input tokens | Mean output tokens | Mean calls |
|---|---:|---:|---:|---:|---:|
| A | 19 | 70.37% | 12572.22 | 823.41 | 8.44 |
| B | 22 | 81.48% | 11153.81 | 594.70 | 6.56 |
| C (C2) | 23 | 85.19% | 10982.93 | 591.85 | 6.74 |
| D | 24 | 88.89% | 11120.74 | 605.67 | 6.74 |

C has one more success than B with 1.53% fewer mean input tokens. Since their ordering and filtering both differ, this contrast cannot attribute the difference solely to deduplication. In the matched C/D ablation, C has one fewer success and only 1.24% fewer input tokens. D is the most accurate observed condition. We therefore report a small aggregate input-cost reduction accompanied by lower accuracy against the matched ablation.

![Figure 1. Formal EVAL mean input/output token usage. Each denominator is 27; cost includes unsuccessful tasks.](figures/eval_freeze_v1/token_cost.png)

| Category (number of tasks) | A correct | B correct | C correct | D correct |
|---|---:|---:|---:|---:|
| Message decoder (2) | 1/2 | 1/2 | 2/2 | 2/2 |
| Trade calculator (5) | 3/5 | 4/5 | 4/5 | 4/5 |
| Travel planning (9) | 6/9 | 8/9 | 8/9 | 9/9 |
| Web browsing (11) | 9/11 | 9/11 | 9/11 | 9/11 |

The C/B gain lies in one decoding task; the C/D loss lies in one travel task. The unequal category sizes should not be given equal weight to reconstruct overall accuracy. Exact paired counts are C/B: 22 both correct, one C-only, zero B-only and four both wrong; C/D: 23 both correct, zero C-only, one D-only and three both wrong. Each comparison has just one discordant task. These counts are descriptive evidence, not a demonstrated statistical superiority result.

<!-- PAGE -->
### 5. Paired behavior and failure analysis

We selected six explanatory cases after EVAL, including both discordant tasks, cost increases/reductions, a shared failure and a matched-success control. This selection does not alter the full denominator. The accompanying offline demo exposes actual tool returns, model-visible feedback and subsequent generated code; short excerpts and full evidence paths are in report/demo/case_analysis.md.

| Task (short name) | Observed C / target behavior | Input tokens C / target |
|---|---|---:|
| length_based_decoding_puzzle, vs B | C correct after 13 calls; B incorrect after 3 | 14883 / 2405 |
| grand_tour_vacation, vs D | C incorrect, D correct; both 7 calls | 13606 / 16030 |
| leisure_and_business_combo, vs D | Both correct; C 6 calls, D 5 | 10545 / 8690 |
| last_minute_tokyo_trip, vs D | Both correct; C 3 calls, D 4 | 3345 / 5007 |
| total_price_of_selected_items_1, vs D | Both no-answer; 13 calls each | 34180 / 34180 |
| shortest_caesar_decoded_message, vs D | Both correct; 6 calls, no aligned feedback difference | 6949 / 6949 |

#### 5.1 A compact feedback can accompany a worse result

In grand_tour_vacation, turn 1 executes the same four find_flights calls in C/D. C removes trace event 4 because its return is visible in Python output; the visible feedback is 768 characters versus D's 992. This is a real filtering trigger with a real change in model input, rather than a hypothetical example.

The next hotel calls use different strings: C emits book_hotel("C", "high rating"), while D emits book_hotel("C", "high_rating"). Both trajectories subsequently retry hotel calls. Later, C's budget calculation uses hotel values 95/130/150/120, whereas D's earlier budget calls use 110/135/160/120. C ends incorrect and D correct. The records support behavioral and information-use differences, including invalid arguments and retries. They do not establish that necessary information was absent, or that filtering alone caused the final error.

#### 5.2 Benefits, interference and unchanged behavior

In leisure_and_business_combo, C succeeds but spends one extra call and 1855 more input tokens than D. In last_minute_tokyo_trip, it succeeds with one fewer call and 1662 fewer input tokens. Whole-trajectory cost depends on subsequent behavior, not just the size of one rendered feedback. The decoding task where C beats B is also substantially more expensive under C: 13 calls versus 3.

The shared web-browsing failure exhausts the interaction budget without an answer under C/D, with identical input-token totals. No aligned feedback difference is observed there; labeling it a filtering-induced failure would be unsupported. The matched decoding control also shows no aligned feedback difference and succeeds in both conditions. These examples distinguish observed changes from unresolved mechanisms instead of forcing every failure into a feedback explanation.

<!-- PAGE -->
### 6. Computational cost, limitations and conclusion

#### 6.1 Execution and resource accounting

| Condition | Mean tool executions | Mean task wall seconds | Sum task wall seconds | Logged peak GPU memory, GB |
|---|---:|---:|---:|---:|
| A | 10.93 | 39.93 | 1078.046 | 9.39 |
| B | 7.52 | 29.25 | 789.789 | 9.73 |
| C | 7.41 | 28.44 | 767.924 | 9.72 |
| D | 7.33 | 29.53 | 797.176 | 9.72 |

Peak memory is the backend-reported peak in each raw job stdout, not separately sampled system-wide usage. Task wall time contains recorded online execution and feedback work but excludes job startup/model loading and warmup. Feedback-only overhead is not separately instrumented, so no marginal renderer-time saving is claimed.

Across the batch there are 769 model calls, 896 tool executions and 11 blocked attempts. Eighteen reserved final-only calls have zero tool events and at most 128 output tokens. A has five no-answer episodes; B/C/D have two each. Maximum task wall time is 93.246 seconds; real deadline truncation remains unexercised. The earlier absence of string_length coverage is closed by 26 recorded attempts in this batch.

The execution handoff reports one A40 per formal job and active durations of 19m28s, 14m37s, 13m48s and 13m39s, totaling 3692 seconds or 1.026 GPU-hours. This is a formal-job subtotal reported by the executor, including job startup/warmup; it is not total project compute. Original sacct exports and the full environment-verification log must be retained with final resource attachments. Queue delays are not GPU compute time. The course ceiling is below 100 GPU-hours. The documented subtotals are approximately 3.06 GPU-hours for A through 26 November, 0.724 for B DEV/pilot jobs, and 1.026 for formal EVAL: about 4.81 combined. This excludes unreported validation activity and is not a certified final total; resource_accounting.csv preserves that gap. Development, failed active jobs and validation costs must be added without double counting. We chose one small model, a fixed split, at most three DEV candidates, a deterministic renderer and no EVAL retuning to control expenditure.

#### 6.2 Validity and threats

The evidence is limited to one model, one seed and 27 fixed held-out tasks. Four-way results do not establish general performance on full M3ToolEval or other agent systems. Tiny paired disagreements constrain confidence in a one-task accuracy change. Character-based truncation and return-text substring matching may alter useful tool associations. Reference scans and clean version records are useful checks, but same-process code execution is not a hard sandbox. Rebuilding a dependency lock and using greedy decoding do not guarantee bit-identical cross-environment behavior.

Early DEV v4 and initial pre-freeze EVAL records remain diagnostic history, excluded from the final batch. The v4 runtime continued interaction after using the task-attempt budget; C's audit detected this, A repaired the transition, and a subsequent DEV batch was independently accepted before method freeze. Formal records are not repaired by deleting excess turns or subtracting tokens.

#### 6.3 Conclusion and a small future experiment

Conservative redundancy filtering produces a small input-token reduction but does not improve success over its matched no-filter renderer here. Preserving the ablation and failed cases is central to that conclusion. A next experiment, on a new development split, would preserve a compact tool-name/argument label when suppressing duplicate return bodies, measuring association errors alongside trajectory tokens under the same budgets. This proposal has not been tested on the current EVAL.

<!-- PAGE -->
### References

[1] Xingyao Wang, Yangyi Chen, Lifan Yuan, Yizhe Zhang, Yunzhu Li, Hao Peng, and Heng Ji. Executable Code Actions Elicit Better LLM Agents. ICML 2024. arXiv:2402.01030v4. https://arxiv.org/abs/2402.01030

[2] Xingyao Wang and contributors. Official CodeAct repository. Fixed upstream commit d607f56c9cfe9e8632ebaf65dcaf2b4b7fe1c6f8. https://github.com/xingyaoww/code-act/tree/d607f56c9cfe9e8632ebaf65dcaf2b4b7fe1c6f8

[3] AIAA4051 course staff. Project 14: Execution Feedback in CodeAct Agents; CodeAct Assignment Attachment and runtime_settings.json. Course materials supplied to the team, Fall 2026. Attachment and fixed split are preserved under configs/course/. The attachment controls any conflicting protocol requirement.

[4] Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, and Yuan Cao. ReAct: Synergizing Reasoning and Acting in Language Models. ICLR 2023. arXiv:2210.03629v3. https://arxiv.org/abs/2210.03629

[5] Xingyao Wang, Zihan Wang, Jiateng Liu, Yangyi Chen, Lifan Yuan, Hao Peng, and Heng Ji. MINT: Evaluating LLMs in Multi-turn Interaction with Tools and Language Feedback. ICLR 2024. arXiv:2309.10691v3. https://arxiv.org/abs/2309.10691

### Artifact and evidence index

Repository: https://github.com/mili5114/NLP_project

Raw formal batch: runs/eval/eval_freeze_v1_20261130_020552/. Original data commit: fa071d0. Independent accepted evidence: docs/evidence/eval_freeze_v1_20261130/ (audit.json, summary.json, per_task.csv, category_summary.csv, paired tables, sources.json and verification.json).

Method implementation: src/feedback/selective.py. Frozen handoff: configs/frozen/freeze_manifest.json and condition_config_shas.json. Offline scoring/audit: src/evaluation/ and scripts/score.py, audit_results.py, summarize.py. Public evidence contains score flags and reasons, not private reference-answer text.

Six full paired excerpts and evidence paths: report/demo/case_analysis.md. Offline recorded replay: report/demo/index.html. Research-density 56×86 cm poster: report/poster/poster_research_56x86_rev9.pdf (single portrait page; derived from the same frozen A/B/C/D results). Talk track: report/poster/poster_talk_track.md. The separate E/D full DEV summary and paired chart are in docs/evidence/followup_dev_20261210/; they do not alter the poster or the frozen A/B/C/D results. The E/D EVAL jobs are post-hoc exploratory and are tracked separately. Individual member contributions are stated in Appendix C.

<!-- PAGE -->
### Appendix A. Reproduction identities and checks

| Item | Fixed identity / location |
|---|---|
| Formal runner | a02fdd9bd122238ad925e93c03135d3eaf9c26ba |
| Upstream | d607f56c9cfe9e8632ebaf65dcaf2b4b7fe1c6f8 |
| Model/tokenizer revision | 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a |
| Freeze handoff | 00f4182; configs/frozen/freeze_manifest.json |
| Model and precision | Qwen/Qwen3.5-4B; BF16; greedy; non-thinking; seed 4051 |
| Core packages | torch 2.10.0; transformers 5.17.0; tokenizers 0.23.2; accelerate 1.15.0; ipython 8.37.0; numpy 2.2.6 |
| Course settings hash | faa79929e12987fd301e07cb81d61e4b6ac4b87d4afce32de9b71229997dfdd1 |
| C config hash | 1be913f0b5aff3cb3a3e6e1e22f2505e1f9b6fe4e23723bebd211722561ab39c |
| D config hash | cd413aa1c08c2246d9cbdae3eaac703e931e5bd9fd7b22d1cea72565706e2e0d |

The A/B record hash identifies the course runtime settings; C/D record hashes cover the condition, course hash and method parameters. These are not hashes of the entire software environment. Windows CRLF checkouts can have different file-byte hashes from Linux; identity checks use fixed Git blobs and preserve the actual runtime evidence rather than rewriting records.

To reproduce offline results, run the commands in docs/C_EVAL_REVIEW_20261130.md from a checkout containing the data, with the private reference export available locally. First generate the derived local trajectory mapping and source hashes; then audit with the frozen code/model/per-condition hashes, score, bind/aggregate and reconstruct feedback. The mapping changes path resolution only. Compare tables to the committed public evidence.

### Appendix B. Items to confirm before course submission

Registered author names are on the title page; student IDs and individual contribution statements are listed in Appendix C. Verify that report/poster/demo formats satisfy the course announcement. Store original environment-build and GPU-verification logs and complete sacct resource exports, including development/validation costs. The integrated PDF contains six body pages; references and appendices follow separately. It is a team review copy, not evidence that the course submission has already occurred. The post-hoc E/D follow-up is reported separately in Appendix D; it does not change the DEV-selected course strategy or frozen A/B/C/D EVAL.


### Appendix C. Individual contributions

| Member | Individual contribution |
|---|---|
| Sibei Lyu (50026860) | Implemented the local Transformers backend, course-budget runner, tool observer and episode-recording pipeline; integrated official A/B feedback baselines; ran the A/B DEV baselines and documented environment/setup. |
| Zhuoer Xu (50025098) | Designed and implemented the Python-first C/D feedback renderer and conservative duplicate-return filter; ran DEV threshold candidates and the matched D ablation; selected and froze C2 using the DEV-only rule. |
| Qidan Zheng (50027125) | Built offline scoring, audit, aggregation and visualization tools; independently audited/scored the 108 formal evaluation episodes and analyzed paired/category results; prepared the poster/demo and integrated report. |

<!-- PAGE -->
### Appendix D. Post-hoc E/D full DEV follow-up

This supplementary batch compares E, which retains tool index/name/arguments/status while replacing an eligible duplicate result with a short marker, against the unfiltered matched renderer D. It uses the fixed 16-task DEV split and is **not an independent held-out test**. The original course result remains the frozen A/B/C/D comparison on 27 EVAL tasks.

| Measure | D | E |
|---|---:|---:|
| DEV success | 14/16 (87.5%) | 14/16 (87.5%) |
| Mean input tokens / task | 8887.75 | 8798.9375 |
| Mean output tokens / task | 640.1 | 639.9 |

All 16 paired success outcomes agree: 14 tasks are correct under both conditions and two are incorrect under both. The shared failures are `message_decoder/multi_step_decoding_challenge` and `trade_calculator/optimizing_bulk_purchase_discounts`; there are no discordant success outcomes. Input tokens are lower under E on four travel-planning tasks (by 831, 299, 163 and 128 tokens, respectively) and tied on the other 12 tasks. The four savings sum to 1421 tokens across 16 tasks.

The mean reduction is 0.99927%. The pre-registered threshold requires E mean input tokens to be no greater than 99% of D: 8798.8725 tokens. E's mean is 8798.9375, exceeding that limit by 0.065 token per task. Therefore the auditable decision is `gate_pass=false`, `STOP_OR_INCONCLUSIVE`; the displayed `thresholds` booleans in `gate.json` are not the final decision field. This is a near-tie that does not meet the stated 1% practical threshold; we do not round it into a pass or alter the gate after seeing results.

![Paired DEV outcomes and task-level input-token savings from the reported full DEV summary. Positive values mean E uses fewer input tokens than D (D - E).](docs/evidence/followup_dev_20261210/paired_comparison.png)

The executor reported a clean audit (`PASS`, complete, 32/32 D/E slots, zero errors and warnings, non-synthetic), runner commit `ba9058d6edc5a9fca470c41b6ca57214a6390e14`, and D/E configuration hash prefixes `cd413aa1...` / `4a2186f4...`. The canonical server records have not yet been synchronized into this checkout; Appendix D's chart table is transcribed from the executor's independently recomputed gate/paired summary. The privacy-safe summary and explicit sync checklist are in `docs/evidence/followup_dev_20261210/README.md`.

The subsequent E/D EVAL jobs are a separate post-hoc exploratory decision made after observing DEV; their results must remain separate from the original 108 audited A/B/C/D EVAL episodes. They cannot retroactively turn the DEV gate into a pass or support a confirmatory claim.
