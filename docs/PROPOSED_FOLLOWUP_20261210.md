# Original follow-up proposal (superseded by the fixed protocol)

The user authorized this experiment on 2026-12-10. The operative, pre-registered protocol is `docs/FOLLOWUP_E_PROTOCOL_20261210.md`; this file is retained as the original proposal record.

This proposal extends, but does not replace, the frozen Project 14 result. The existing EVAL 27 × 4 batch, C2 threshold 24 and its report remain unchanged. The 27 EVAL tasks have already been inspected; any new run on them is exploratory replication, not a fresh held-out test.

## Question

Can we preserve tool-call structure while compressing a return that is already visible in Python output? The current C rule omits the redundant event; D retains the full event. The one C-only loss against D suggests that preserving a short structural cue may be worth testing, but this is a hypothesis, not an established cause.

## Proposed condition E: structure-preserving duplicate marker

Keep the same Python-first renderer and existing eligibility checks (successful, full return visible, normalized match, at least 24 characters; do not remove short/opaque/truncated/error/blocked calls). For a qualifying event, retain the tool name, arguments and call position, replacing only the repeated result body with a fixed marker such as `[return already shown in Python output]`. Do not alter the executed tool call, state, Python output or feedback budget. This condition should be compared directly with D and the already frozen C. The marker itself consumes characters; measure actual token use rather than assuming savings.

Before running, verify whether the current trace renderer already retains an equivalent cue. If so, do not create a cosmetically different condition; focus on analysis instead.

## Phase 0: no-GPU analysis and code review

1. For every existing C/D paired EVAL task, tabulate trigger count, actually visible omitted characters, input-token delta, model-call delta, success pair and first changed action. Distinguish per-feedback shortening from whole-trajectory input cost.
2. Inspect the one D-only travel task and the C/B C-only decoding task, using exact model-visible feedback and subsequent actions. Report observations and competing explanations; do not assert a unique causal mechanism.
3. Check whether code already preserves call structure, and whether E is substantively new. Deliver a per-task CSV, two annotated trajectory excerpts and a one-page methods note. This phase uses the existing logs and no new reference text in the public repo.

Decision gate: stop if E is already equivalent to C or the failure case does not support a coherent, implementable distinction. The Phase 0 analysis alone can improve the report and poster.

## Phase 1: implementation and DEV pilot

- A owns runner compatibility and unchanged budget/deadline behavior; B owns the E renderer and tests; C owns offline audit/scoring definitions. No member changes another's component without review.
- Pre-register E configuration, marker text, code/model revisions and stop criteria. Add CPU tests for successful duplicates, short values, exceptions, blocked attempts, truncation, ordering and the 2,000-character cap.
- Run two DEV tasks chosen before observing new E outputs, one where filtering triggers and one difficult multi-call task, for E and matched D. Preserve each attempt, including failures.
- If protocol and trace checks pass, run all 16 DEV tasks for E and D using one fixed code version (32 episodes). Compare success first, then mean input tokens and paired outcomes. Reusing an older D record is allowed only if code/protocol/config identities match; otherwise rerun D.

DEV go/no-go criterion, chosen before the run: E must not lose a DEV success against D and should save at least 1% mean input tokens versus D. These are practical thresholds, not statistical significance tests. If unmet, stop new GPU work and report a negative result.

## Phase 2: optional exploratory EVAL replication, only after team Go

- Freeze E from DEV. Use new directories, fixed model revision, seed 4051, common task/tool/budget settings, and a matched D rerun under the same new runner commit (27 × 2 = 54 episodes). Do not overwrite the original 108 episodes.
- Score all tasks including failures; independently audit unique slots, manifests, code/model/config hashes, tool attempts, feedback text, token sums and source binding. Preserve raw job logs and full GPU accounting.
- Report absolute success counts, paired win/loss counts, mean input/output tokens, model/tool calls and task wall time. Compare E with its matched D and describe original C separately. Do not call this a new held-out confirmation because EVAL has already been examined.
- Keep the original frozen comparison as the main course result. Label E as a post-hoc exploratory follow-up in any report or presentation.

Budget estimate: the original 108-episode formal batch used about 1.026 reported A40 GPU-hours, excluding preparation. A 32-episode DEV run plus 54-episode EVAL rerun may be roughly one further active GPU-hour at the old mean rate, but startup, compilation, scheduling and failures make this uncertain. Check course quota and queue availability before Go; set a hard resource cap with the team.

## Lower-risk improvement if no new run is feasible

Complete Phase 0, add a paired-outcome figure and an annotated first-difference trace to the report/demo, and rehearse a concise explanation of the C/D trade-off. This strengthens evidence and presentation without changing the frozen method or asking the course EVAL data to select a new rule.

## Approval gate

No Phase 1 or Phase 2 work starts until the team explicitly approves this proposal, confirms available GPU quota and decides how a post-hoc result may be presented under the course rules. Poster submission remains a separate deadline and should not wait for this experiment.
