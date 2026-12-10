#!/usr/bin/env bash
# Submit post-hoc exploratory E/D EVAL only after the registered DEV gate passes.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
if [ "$#" -ne 1 ]; then
    echo "Usage: bash scripts/submit_followup_eval.sh <followup-batch-root>" >&2; exit 2
fi
batch=$(cd "$1" && pwd)
case "$batch" in "$repo"/runs/followup/followup_ed_dev_*) ;; *)
    echo "Refusing follow-up batch outside runs/followup: $batch" >&2; exit 2;; esac
dev="$batch/full_dev"
gate="$dev/decision/gate.json"
test -f "$gate" || { echo "DEV gate report missing: $gate" >&2; exit 2; }
python - "$gate" <<'PY'
import json,pathlib,sys
gate=json.loads(pathlib.Path(sys.argv[1]).read_text())
if gate.get('gate_pass') is not True or gate.get('decision')!='PROCEED_TO_EXPLORATORY_EVAL' or gate.get('issues'):
    raise SystemExit('Refusing EVAL: the preregistered DEV gate did not pass cleanly.')
PY
if [ -n "$(git -C "$repo" status --porcelain)" ]; then
    echo "Checkout is dirty; use the exact committed runner used for DEV." >&2; exit 2
fi
actual_commit=$(git -C "$repo" rev-parse HEAD)
dev_commit=$(sed -n 's/^commit=//p' "$dev/launch.txt" | head -n 1)
if [ "$actual_commit" != "$dev_commit" ]; then
    echo "DEV used $dev_commit but checkout is $actual_commit; refusing mixed-version EVAL." >&2; exit 2
fi
command -v sbatch >/dev/null
# Keep the offline-only reference path out of the Slurm/model environment.
unset FOLLOWUP_REFERENCES
TASK_LIST=$(python - "$repo" <<'PY'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1])/'configs/course/split_manifest.json'
print(' '.join(json.loads(p.read_text())['EVAL']))
PY
)
git -C "$repo" submodule status --recursive > "$batch/submodules_eval.txt"
output="$batch/eval_exploratory_$(date +%Y%m%d_%H%M%S)"
if [ -e "$output" ]; then echo "Refusing existing output directory: $output" >&2; exit 2; fi
mkdir -p "$output/jobs"
cp "$batch/config_shas.json" "$output/config_shas.json"
python - "$output/launch.json" "$actual_commit" "$gate" <<'PY'
import hashlib,json,pathlib,sys
gate=pathlib.Path(sys.argv[3])
payload={'commit':sys.argv[2],'split':'EVAL','conditions':['D','E'],
         'exploratory_post_hoc':True,'dev_gate_sha256':hashlib.sha256(gate.read_bytes()).hexdigest(),
         'original_frozen_108_records_preserved':True}
pathlib.Path(sys.argv[1]).write_text(json.dumps(payload,indent=2)+'\n')
PY
for cond in D E; do
    method_config="configs/conditions/C2.json"
    if [ "$cond" = E ]; then method_config="configs/conditions/E1.json"; fi
    if ! job=$(cd "$repo" && sbatch --parsable --export="ALL,TEAM_COMMIT_OVERRIDE=$actual_commit,COND=$cond,METHOD_CONFIG=$method_config,SPLIT=EVAL,TASKS=$TASK_LIST,LIMIT=0,RUNS_ROOT=$output" \
        --job-name="c-followup-ed-eval-$cond" \
        --partition=i64m1tga800u --gres=gpu:a800:1 --cpus-per-task=8 --mem=64G --time=03:00:00 \
        --output="$output/jobs/run-%j.out" --error="$output/jobs/run-%j.err" \
        scripts/env/gpu_job.sbatch); then
        echo "EVAL submission failed for $cond. Preserve completed jobs and inspect jobs.tsv." >&2; exit 3
    fi
    job_id=${job%%;*}
    printf '%s\t%s\n' "$cond" "$job_id" | tee -a "$output/jobs.tsv"
done
echo "Submitted exploratory matched D/E EVAL. The original frozen result remains unchanged: $output"
