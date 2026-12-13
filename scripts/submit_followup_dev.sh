#!/usr/bin/env bash
# Submit the preregistered, matched E/D DEV follow-up into a new directory.
# Run from a trusted HPC login after checking the available GPU allocation.
set -euo pipefail

repo=$(git rev-parse --show-toplevel)
actual_full_commit=$(git -C "$repo" rev-parse HEAD)
if [ -n "$(git -C "$repo" status --porcelain)" ]; then
    echo "Checkout is dirty; commit and use this exact source tree before submitting." >&2
    exit 2
fi
command -v sbatch >/dev/null
# Keep the offline-only reference path out of the Slurm/model environment.
unset FOLLOWUP_REFERENCES

phase=${FOLLOWUP_PHASE:-pilot}
if [ "$phase" = pilot ]; then
    batch="followup_ed_dev_$(date +%Y%m%d_%H%M%S)"
    output="$repo/runs/followup/$batch"
    if [ -e "$output" ]; then echo "Refusing existing output directory: $output" >&2; exit 2; fi
    mkdir -p "$output/jobs"
    printf 'commit=%s\nbatch=%s\noutput=%s\n' "$actual_full_commit" "$batch" "$output" > "$output/launch.txt"
elif [ "$phase" = full_dev ]; then
    batch=${FOLLOWUP_BATCH:-}
    if [[ ! "$batch" =~ ^followup_ed_dev_[0-9]{8}_[0-9]{6}$ ]]; then
        echo "Set FOLLOWUP_BATCH to the existing pilot batch id." >&2; exit 2
    fi
    output="$repo/runs/followup/$batch"
    test -f "$output/launch.txt" || { echo "Pilot batch launch receipt missing: $output/launch.txt" >&2; exit 2; }
    recorded_commit=$(sed -n 's/^commit=//p' "$output/launch.txt" | head -n 1)
    if [ "$recorded_commit" != "$actual_full_commit" ]; then
        echo "Pilot used $recorded_commit but checkout is $actual_full_commit; do not mix source revisions." >&2; exit 2
    fi
else
    echo "Set FOLLOWUP_PHASE=pilot or full_dev" >&2; exit 2
fi
TASK_LIST=$(python - "$repo" <<'PY'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1])/'configs/course/split_manifest.json'
print(' '.join(json.loads(p.read_text())['DEV']))
PY
)
git -C "$repo" submodule status --recursive > "$output/submodules.txt"
python - "$repo" "$output/config_shas.json" <<'PY'
import json,pathlib,sys
sys.path.insert(0,sys.argv[1])
from src.runtime.config import load_course_config
from src.runtime.runner import _feedback_config
cfg=load_course_config()
hashes={c:_feedback_config(cfg,c,{'min_match_chars':24})[1]['config_sha256'] for c in ('D','E')}
pathlib.Path(sys.argv[2]).write_text(json.dumps(hashes,indent=2)+'\n')
print('condition_config_shas='+json.dumps(hashes,sort_keys=True))
PY

# Verify the fixed source and course task set before spending GPU time.
python - "$repo" <<'PY'
import hashlib, json, pathlib, sys
r=pathlib.Path(sys.argv[1])
assert json.loads((r/'configs/conditions/E1.json').read_text()) == {'min_match_chars': 24}
assert json.loads((r/'configs/conditions/C2.json').read_text()) == {'min_match_chars': 24}
manifest=json.loads((r/'configs/course/split_manifest.json').read_text())
assert len(manifest['DEV']) == 16
for task in ('travel_itinerary_planning/adventure_trip','message_decoder/multi_step_decoding_challenge'):
    assert task in manifest['DEV'], task
for f in ('src/feedback/anchored.py','src/feedback/selective.py','src/runtime/runner.py'):
    assert (r/f).is_file(), f
print('Preflight passed: fixed E/D threshold, DEV manifest and runner source')
PY

# Phase 1a: preselected two-task protocol pilot, isolated from full DEV.
pilot_tasks=("travel_itinerary_planning/adventure_trip" "message_decoder/multi_step_decoding_challenge")
if [ "${FOLLOWUP_PHASE:-pilot}" = "pilot" ]; then
    pilot_output="$output/pilot"
    mkdir -p "$pilot_output/jobs"
    printf 'commit=%s\nparent_batch=%s\noutput=%s\n' "$actual_full_commit" "$batch" "$pilot_output" > "$pilot_output/launch.txt"
    printf '["%s","%s"]\n' "${pilot_tasks[0]}" "${pilot_tasks[1]}" > "$pilot_output/pilot_tasks.json"
    python - "$pilot_output/pilot_tasks.json" "$pilot_output/pilot_manifest.json" <<'PY'
import json,pathlib,sys
tasks=json.loads(pathlib.Path(sys.argv[1]).read_text())
pathlib.Path(sys.argv[2]).write_text(json.dumps({'DEV':tasks,'EVAL':[]},indent=2)+'\n')
PY
    for cond in D E; do
        method_config="configs/conditions/C2.json"
        if [ "$cond" = E ]; then method_config="configs/conditions/E1.json"; fi
        task_csv="${pilot_tasks[*]}"
        if ! job=$(cd "$repo" && sbatch --parsable --export="ALL,TEAM_COMMIT_OVERRIDE=$actual_full_commit,COND=$cond,METHOD_CONFIG=$method_config,SPLIT=DEV,TASKS=$task_csv,LIMIT=0,RUNS_ROOT=$pilot_output" \
            --job-name="c-followup-ed-pilot-$cond" \
            --partition=i64m1tga800u --gres=gpu:a800:1 --cpus-per-task=8 --mem=64G --time=00:30:00 \
            --output="$pilot_output/jobs/run-%j.out" --error="$pilot_output/jobs/run-%j.err" \
            scripts/env/gpu_job.sbatch); then
            echo "Pilot submission failed for $cond. Preserve previous job records; inspect jobs.tsv." >&2
            exit 3
        fi
        job_id=${job%%;*}
        printf 'pilot-%s\t%s\n' "$cond" "$job_id" | tee -a "$pilot_output/jobs.tsv"
    done
    echo "Pilot jobs submitted. Inspect output, then evaluate the four pilot slots before full DEV: $pilot_output"
    exit 0
fi
pilot_output="$output/pilot"
test -f "$pilot_output/decision/pilot_pass.json" || { echo "Pilot acceptance receipt missing: $pilot_output/decision/pilot_pass.json" >&2; exit 2; }

# The full 16-task matched batch always gets its own child path.
full_output="$output/full_dev"
if [ -e "$full_output" ]; then echo "Refusing existing full DEV path: $full_output" >&2; exit 2; fi
mkdir -p "$full_output/jobs"
printf 'commit=%s\nparent_batch=%s\noutput=%s\n' "$actual_full_commit" "$batch" "$full_output" > "$full_output/launch.txt"
for cond in D E; do
    method_config="configs/conditions/C2.json"
    if [ "$cond" = E ]; then method_config="configs/conditions/E1.json"; fi
    if ! job=$(cd "$repo" && sbatch --parsable --export="ALL,TEAM_COMMIT_OVERRIDE=$actual_full_commit,COND=$cond,METHOD_CONFIG=$method_config,SPLIT=DEV,TASKS=$TASK_LIST,LIMIT=0,RUNS_ROOT=$full_output" \
        --job-name="c-followup-ed-dev-$cond" \
        --partition=i64m1tga800u --gres=gpu:a800:1 --cpus-per-task=8 --mem=64G --time=02:00:00 \
        --output="$full_output/jobs/run-%j.out" --error="$full_output/jobs/run-%j.err" \
        scripts/env/gpu_job.sbatch); then
        echo "Submission failed for $cond. Keep prior jobs and inspect jobs.tsv; do not rerun wholesale." >&2
        exit 3
    fi
    job_id=${job%%;*}
    printf '%s\t%s\n' "$cond" "$job_id" | tee -a "$full_output/jobs.tsv"
done
echo "Submitted matched full DEV jobs. Preserve output directory: $full_output"
