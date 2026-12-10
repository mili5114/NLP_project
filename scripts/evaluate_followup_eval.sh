#!/usr/bin/env bash
# Audit, score and summarize the post-hoc exploratory E/D EVAL without touching the frozen batch.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
if [ "$#" -ne 1 ]; then echo "Usage: bash scripts/evaluate_followup_eval.sh <eval-batch-root>" >&2; exit 2; fi
batch=$(cd "$1" && pwd)
case "$batch" in "$repo"/runs/followup/followup_ed_dev_*/eval_exploratory_*) ;; *)
    echo "Refusing EVAL outside a follow-up batch: $batch" >&2; exit 2;; esac
if [ -e "$batch/decision" ]; then echo "Refusing existing decision directory: $batch/decision" >&2; exit 2; fi
bash scripts/collect_followup_resources.sh "$batch"
mkdir "$batch/decision"
python scripts/make_run_index.py "$batch" --split EVAL --conditions D E --out "$batch/index.jsonl"
python - "$batch" <<'PY'
import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1]);launch=json.loads((p/'launch.json').read_text())
parent=p.parent;gate=parent/'full_dev'/'decision'/'gate.json'
assert launch.get('exploratory_post_hoc') is True and launch.get('original_frozen_108_records_preserved') is True
assert hashlib.sha256(gate.read_bytes()).hexdigest()==launch.get('dev_gate_sha256'), 'DEV gate changed after launch'
shas=json.loads((p/'config_shas.json').read_text())
(p/'decision'/'config_shas.json').write_text(json.dumps(shas,indent=2)+'\n')
(p/'decision'/'expected_commit.txt').write_text(launch['commit']+'\n')
PY
python scripts/audit_results.py \
    --episodes "$batch/index.jsonl" --split EVAL --conditions D E \
    --out "$batch/decision/audit.json" \
    --expected-code-commit "$(cat "$batch/decision/expected_commit.txt")" \
    --expected-model-revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a \
    --condition-config-sha-file "$batch/decision/config_shas.json" \
    --trajectory-root "$repo"
python - "$batch/decision/audit.json" <<'PY'
import json,pathlib,sys
a=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert a.get('status')=='PASS' and a.get('complete') is True
assert not a.get('errors') and not a.get('warnings'),a
PY
refs="${FOLLOWUP_REFERENCES:-$HOME/codeact-work/references/offline_reference_v1.json}"
test -f "$refs" || { echo "Offline reference file missing: $refs" >&2; exit 2; }
python scripts/score.py --episodes "$batch/index.jsonl" --references "$refs" --out "$batch/decision/scored.jsonl"
python scripts/summarize.py \
    --scored "$batch/decision/scored.jsonl" --audit "$batch/decision/audit.json" \
    --split EVAL --conditions D E --out-dir "$batch/decision/summary"
python - "$batch" <<'PY'
import csv,json,pathlib,sys
p=pathlib.Path(sys.argv[1]); summary=p/'decision'/'summary'
paired=list(csv.DictReader((summary/'paired_E_vs_D.csv').open(encoding='utf-8')))
counts={}
for row in paired: counts[row['outcome']]=counts.get(row['outcome'],0)+1
rows=list(csv.DictReader((summary/'condition_summary.csv').open(encoding='utf-8')))
by={r['condition']:r for r in rows}
payload={'label':'EXPLORATORY_POST_HOC_EVAL','denominator_per_condition':27,
         'D_successes':int(by['D']['success_count']),'E_successes':int(by['E']['success_count']),
         'D_mean_input_tokens':float(by['D']['mean_input_tokens']),
         'E_mean_input_tokens':float(by['E']['mean_input_tokens']),
         'paired_outcomes_E_vs_D':counts,
         'interpretation':'Exploratory follow-up on previously inspected tasks; not a fresh held-out test.'}
(p/'decision'/'exploratory_result.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(payload,indent=2))
PY
echo "Original frozen EVAL data were not modified. New exploratory batch: $batch"
