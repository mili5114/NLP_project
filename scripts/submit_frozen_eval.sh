#!/usr/bin/env bash
# Run from a checkout containing C's accepted handoff; creates an isolated runner.
set -euo pipefail
source_repo=$(git rev-parse --show-toplevel)
runner_commit=a02fdd9bd122238ad925e93c03135d3eaf9c26ba
handoff_commit=00f4182
batch="eval_freeze_v1_$(date +%Y%m%d_%H%M%S)"
run_dir="${EVAL_RUN_DIR:-$HOME/codeact-eval-$batch}"
if [ -e "$run_dir" ]; then echo "Refusing existing run directory: $run_dir" >&2; exit 2; fi
command -v sbatch >/dev/null
module load anaconda3
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate codeact
command -v python >/dev/null
export MODEL_DIR="${MODEL_DIR:-$HOME/models/Qwen3.5-4B}"
# No ignored local answer files are copied by git clone.
git clone --no-hardlinks "$source_repo" "$run_dir"
git -C "$run_dir" checkout --detach "$runner_commit"
git -C "$run_dir" submodule update --init --recursive
[ "$(git -C "$run_dir" rev-parse HEAD)" = "$runner_commit" ]
[ "$(git -C "$run_dir/third_party/code-act" rev-parse HEAD)" = d607f56c9cfe9e8632ebaf65dcaf2b4b7fe1c6f8 ]
[ -z "$(git -C "$run_dir" status --porcelain)" ]
# Freeze metadata is read from handoff commit, never substituted for runner HEAD.
freeze_file=$(mktemp)
trap 'rm -f "$freeze_file"' EXIT
git -C "$source_repo" show "$handoff_commit:configs/frozen/freeze_manifest.json" > "$freeze_file"
python - "$run_dir" "$freeze_file" "$MODEL_DIR" <<'PY'
import hashlib,json,pathlib,sys,importlib.metadata as md,platform
root=pathlib.Path(sys.argv[1]); f=json.loads(pathlib.Path(sys.argv[2]).read_text())
for name,expected in f['course_sha256'].items():
    assert hashlib.sha256((root/'configs/course'/name).read_bytes()).hexdigest()==expected, name
assert hashlib.sha256((root/'configs/conditions/C2.json').read_bytes()).hexdigest()==f['method_config_file_sha256']
assert json.loads((root/'configs/course/split_manifest.json').read_text())['EVAL']==f['eval_task_ids']
assert len(f['eval_task_ids'])==27
assert platform.python_version().startswith('3.10.'), 'Python version'
for package,want in {'torch':'2.10.0','transformers':'5.17.0','tokenizers':'0.23.2','accelerate':'1.15.0','ipython':'8.37.0','numpy':'2.2.6'}.items():
    assert md.version(package)==want, package
model=pathlib.Path(sys.argv[3]); provenance=json.loads((root/'configs/model_provenance.json').read_text())
for name,entry in provenance['verification']['files'].items():
    file=model/name
    h=hashlib.sha256()
    with file.open('rb') as stream:
        for block in iter(lambda:stream.read(4*1024*1024),b''): h.update(block)
    assert h.hexdigest()==entry['sha256'], 'model file '+name
print('Preflight passed: fixed source, course, method, package versions and model hashes')
PY
cd "$run_dir"
output="$run_dir/runs/eval/$batch"
mkdir -p "$output/jobs"
cp "$freeze_file" "$output/freeze_manifest.json"
printf 'runner=%s\nrun_dir=%s\noutput=%s\n' "$runner_commit" "$run_dir" "$output" | tee "$output/launch.txt"
git status --porcelain > "$output/prelaunch_status.txt"
# Submit once; a partial submission must be investigated, never rerun wholesale.
for cond in A B C D; do
    method_config=""
    case "$cond" in C|D) method_config=configs/conditions/C2.json ;; esac
    if ! job=$(env COND="$cond" METHOD_CONFIG="$method_config" SPLIT=EVAL TASKS="" LIMIT=0 RUNS_ROOT="$output" \
      sbatch --parsable --export=ALL --job-name="c-codeact-eval-$cond" \
      --partition=i64m1tga40u --gres=gpu:a40:1 --time=02:00:00 \
      --output="$output/jobs/run-%j.out" --error="$output/jobs/run-%j.err" scripts/env/gpu_job.sbatch); then
        echo "Submission failed for $cond. Inspect jobs.tsv before recovering missing conditions only." >&2
        exit 3
    fi
    printf '%s\t%s\n' "$cond" "$job" | tee -a "$output/jobs.tsv"
done
printf 'Submitted; preserve this directory and all failures: %s\n' "$output"
