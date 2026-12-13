#!/usr/bin/env bash
# Score, audit and decide the preregistered E-vs-D DEV batch without mutating it.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
if [ "$#" -ne 1 ]; then
    echo "Usage: bash scripts/evaluate_followup_dev.sh <batch-root>" >&2
    exit 2
fi
batch=$(cd "$1" && pwd)
case "$batch" in "$repo"/runs/followup/*/full_dev|"$repo"/runs/followup/*/pilot) ;; *)
    echo "Refusing batch outside runs/followup/*/full_dev or /pilot: $batch" >&2; exit 2;; esac
if [ -e "$batch/decision" ]; then echo "Refusing existing decision directory: $batch/decision" >&2; exit 2; fi
bash scripts/collect_followup_resources.sh "$batch"
mkdir "$batch/decision"
phase=$(basename "$batch")

# The pilot uses an explicit pre-registered two-task manifest; full DEV uses the official 16-task manifest.
if [ "$phase" = pilot ]; then
    python scripts/make_run_index.py "$batch" --split DEV --conditions D E \
        --expected-tasks-file "$batch/pilot_tasks.json" --out "$batch/index.jsonl"
elif [ "$phase" = full_dev ]; then
    python scripts/make_run_index.py "$batch" --split DEV --conditions D E --out "$batch/index.jsonl"
else
    echo "Expected a pilot or full_dev batch directory: $batch" >&2; exit 2
fi
python - "$batch" <<'PY'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1]); launch=json.loads('{}')
commit=next(x.split('=',1)[1].strip() for x in (p/'launch.txt').read_text().splitlines() if x.startswith('commit='))
shas=json.loads((p.parent/'config_shas.json').read_text())
(p/'decision'/'config_shas.json').write_text(json.dumps(shas,indent=2)+'\n')
(p/'decision'/'expected_commit.txt').write_text(commit+'\n')
PY
manifest_args=()
if [ "$phase" = pilot ]; then manifest_args+=(--manifest "$batch/pilot_manifest.json"); fi
python scripts/audit_results.py \
    --episodes "$batch/index.jsonl" --split DEV --conditions D E \
    --out "$batch/decision/audit.json" \
    --expected-code-commit "$(cat "$batch/decision/expected_commit.txt")" \
    --expected-model-revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a \
    --condition-config-sha-file "$batch/decision/config_shas.json" \
    --trajectory-root "$repo" "${manifest_args[@]}"

if [ "$phase" = pilot ]; then
    python - "$batch" <<'PY'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1]); idx=[json.loads(x) for x in (p/'index.jsonl').read_text().splitlines()]
tasks=json.loads((p/'pilot_tasks.json').read_text())
slots={(r['task_id'],r['condition']) for r in idx}
expected={(t,c) for t in tasks for c in ('D','E')}
assert slots==expected and len(idx)==4, (slots,expected)
audit=json.loads((p/'decision'/'audit.json').read_text())
assert audit.get('status')=='PASS' and audit.get('complete') is True
assert not audit.get('errors') and not audit.get('warnings'), audit
receipt={'commit':next(x.split('=',1)[1] for x in (p/'launch.txt').read_text().splitlines() if x.startswith('commit=')),
         'pilot_slots':sorted([list(x) for x in slots]),'audit_status':audit['status'],
         'protocol_smoke_only':True,'valid_for_scaleup':True,
         'note':'Two-task pilot verifies execution and logging; its score is not the 16-task DEV gate.'}
(p/'decision'/'pilot_pass.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
PY
    exit 0
fi

# Generate the offline references outside public source and score every slot.
refs="${FOLLOWUP_REFERENCES:-$HOME/codeact-work/references/offline_reference_v1.json}"
test -f "$refs" || { echo "Offline reference file missing: $refs" >&2; exit 2; }
python scripts/score.py --episodes "$batch/index.jsonl" --references "$refs" --out "$batch/decision/scored.jsonl"
python scripts/summarize.py \
    --scored "$batch/decision/scored.jsonl" --audit "$batch/decision/audit.json" \
    --split DEV --conditions D E --out-dir "$batch/decision/summary"

python scripts/followup_dev_decision.py "$batch/decision/scored.jsonl" "$batch/decision/audit.json" \
    --out "$batch/decision/gate.json"
cat "$batch/decision/gate.json"
