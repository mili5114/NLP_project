# Team update and handoff — 2026-12-11

> Historical status note: superseded by [TEAM_UPDATE_20261212.md](TEAM_UPDATE_20261212.md). The full DEV has since completed, and E/D EVAL jobs were separately queued as exploratory work.

## What changed in this update

- Poster v9 is the current 56 × 86 cm portrait poster. It leads with the matched C/D result, labels chart direction, shows per-category N and the small-sample caveat, uses teal for C and neutral gray for D, and expands the trajectory example panel.
- The report now has **Appendix C: Individual contributions**, pairing each member with their registered name, student ID and work statement:
  - Sibei Lyu (50026860)
  - Zhuoer Xu (50025098)
  - Qidan Zheng (50027125)
- The poster talk track is at `report/poster/poster_talk_track.md`.
- The report PDF was rebuilt locally from `report/overleaf/main.tex`; the cloud Overleaf project has not been synced in this update.
- Poster and report remain based on the frozen A/B/C/D evidence (108 audited EVAL episodes). The exploratory E/D follow-up is not included in those results.

## Experiment status: full DEV follow-up

The current full DEV monitor is watching jobs **14448471 (D)** and **14448472 (E)**. The old `wait_pilot3.sh` notification concerned the separate pilot jobs **14436816/14436817**; both pilot jobs are COMPLETED and their audit passed. That stale pilot notification does not indicate a problem with the full DEV jobs.

The full DEV phase is intended to cover 16 DEV tasks × D/E = **32 unique slots**. Keep all failures, no-answer and timeout records. Do not rerun completed slots to improve scores, and do not mix pilot outputs into the full DEV denominator.

### After both full DEV jobs reach a terminal state

1. Preserve the exact batch directory, `jobs.tsv`, raw Slurm stdout/stderr, `sacct` resource records, launch metadata, and all episode/turn/manifest files.
2. On the exact committed runner used for these jobs, run:
   ```bash
   bash scripts/evaluate_followup_dev.sh <batch-root>/full_dev
   ```
   The script creates the run index, audits D/E against the official DEV manifest and version/config identities, scores offline, summarizes, and writes `decision/gate.json`. Do not hand-edit raw records or copy private references into the public repository or model environment.
3. Review audit completeness before interpreting scores: expect exactly 32 unique slots, audit PASS, zero audit errors/warnings, and matching code/model/config identities. A partial or mismatched batch is INCOMPLETE; do not proceed to EVAL.

### Pre-registered decision gate

Proceed to a separate exploratory E/D EVAL **only if all conditions hold**:

- all 32 DEV slots are present and the audit passes cleanly;
- E has at least as many DEV successes as D; and
- E mean input tokens per task are at most 99% of D's.

If any condition fails, stop GPU work and report the negative or inconclusive result. If all pass, preserve the frozen E code/config and use `scripts/submit_followup_eval.sh <followup-batch-root>` to create a separate 27-task-per-condition exploratory batch. Its results must be labelled post-hoc/exploratory and must not replace or be merged into the original frozen A/B/C/D result.

## Shared interpretation

The current poster and course report present the frozen A/B/C/D outcome only: C uses 1.24% fewer mean input tokens than D, while D solves one more task (24/27 vs 23/27). This is a descriptive cost/quality trade-off; it does not establish an accuracy gain. Keep that result separate from any future E/D follow-up.
