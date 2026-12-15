EXPLORATORY_POST_HOC_EVAL -- follow-up E feedback evidence package

This directory contains a post-hoc exploratory evaluation of method E
(shorter duplicate return bodies) versus baseline D, run after the DEV
results had already been inspected. It is NOT a preregistered test and
its results MUST NOT be treated as confirmation of the DEV gate.

DEV result (unchanged): gate_pass=false, decision=STOP_OR_INCONCLUSIVE.
Reason: E input-token reduction was 0.9993%, below the 1% threshold.

The formal frozen 108 EVAL records are kept untouched in:
  runs/eval/eval_freeze_v1_20261130_020552/
Nothing here overwrites or modifies those records.

Batch: eval_exploratory_ue_20261213_133121 (partition i64m1tga800ue)
Commit: ba9058d6edc5a9fca470c41b6ca57214a6390e14
Conditions: D, E (27 tasks each)
Marked: EXPLORATORY_POST_HOC_EVAL
