# E/D full DEV follow-up — reported summary

## Scope and status

- Batch reported by WorkBuddy: `runs/followup/followup_ed_dev_20261210_222709/full_dev`.
- D/E: 16 DEV tasks per condition, 32 unique slots total.
- Reported audit: `PASS`, complete, 32 slots, zero errors/warnings, non-synthetic.
- Reported runner commit: `ba9058d6edc5a9fca470c41b6ca57214a6390e14`.
- Reported D/E config hash prefixes: `cd413aa1…` / `4a2186f4…`.
- Reported Slurm jobs: `14450540` (D) and `14450541` (E), on the `ue` partition; active run window was reported as 00:44-00:53.
- Reported GPU accounting: full DEV about 0.30 GPU-hours; valid pilots about 0.24 GPU-hours; combined follow-up subtotal about 0.54 GPU-hours.
- Reported gate: `gate_pass=false`, `STOP_OR_INCONCLUSIVE`; E's saving is 0.99927%, below the pre-registered 1% threshold by 0.065 mean input token.

## Public, privacy-safe summary files

- `paired_summary.csv`: task outcomes and D-minus-E input-token savings transcribed from WorkBuddy's report.
- `paired_comparison.png`: descriptive paired outcome/token chart built from that CSV.

The CSV is a human-readable summary, **not a substitute for raw experiment records**. The source report states that it independently recomputed the gate from `scored.jsonl`; however, the server batch has not yet been synchronized into this local checkout. Replace or verify this summary against the canonical server artifacts before treating the CSV as a reproducible derived artifact.

## Canonical artifacts still to sync from the server

Keep the original files byte-for-byte and preserve the batch directory, including:

- `index.jsonl`, `decision/audit.json`, `decision/scored.jsonl`, `decision/gate.json`;
- every episode record, `turns.jsonl`, and `manifest.json`;
- `jobs.tsv`, raw `jobs/run-14450540.{out,err}` and `jobs/run-14450541.{out,err}`;
- launch/config identity files, `sacct` export, and resource summary.

Do not include private reference answers in this public evidence directory. The separate exploratory EVAL jobs `14470627` (D) and `14470628` (E) were reported pending at the latest queue check; their outputs must stay separate from the original frozen A/B/C/D EVAL. Do not submit a duplicate pair while these jobs are queued.
