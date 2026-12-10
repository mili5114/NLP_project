#!/usr/bin/env bash
# Preserve raw Slurm accounting and calculate allocated GPU-hours for one follow-up phase.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
if [ "$#" -ne 1 ]; then echo "Usage: bash scripts/collect_followup_resources.sh <phase-run-root>" >&2; exit 2; fi
run=$(cd "$1" && pwd)
case "$run" in "$repo"/runs/followup/followup_ed_dev_*/pilot|"$repo"/runs/followup/followup_ed_dev_*/full_dev|"$repo"/runs/followup/followup_ed_dev_*/eval_exploratory_*) ;; *)
    echo "Refusing resource collection outside a follow-up phase: $run" >&2; exit 2;; esac
test -f "$run/jobs.tsv" || { echo "Job ID record missing: $run/jobs.tsv" >&2; exit 2; }
command -v sacct >/dev/null
ids=$(awk -F '\t' 'NF==2 && $2 ~ /^[0-9]+$/ {print $2}' "$run/jobs.tsv" | sort -u | paste -sd, -)
test -n "$ids" || { echo "No numeric Slurm job IDs in $run/jobs.tsv" >&2; exit 2; }
mkdir -p "$run/resources"
printf 'captured_at=%s\njob_ids=%s\n' "$(date -Is)" "$ids" > "$run/resources/collection.txt"
sacct -n -P -j "$ids" --format=JobID,JobName,Partition,State,Elapsed,AllocCPUS,ReqMem,AllocTRES,MaxRSS,ExitCode,Start,End \
    > "$run/resources/sacct.psv"
python - "$run/resources/sacct.psv" "$run/resources/accounting_summary.json" "$ids" <<'PY'
import csv,json,re,sys
def seconds(value):
    value=value.strip()
    days=0
    if '-' in value:
        d,value=value.split('-',1);days=int(d)
    parts=[int(x) for x in value.split(':')]
    if len(parts)==3: h,m,s=parts
    elif len(parts)==2: h,m,s=0,parts[0],parts[1]
    else: return None
    return days*86400+h*3600+m*60+s
rows=[]
with open(sys.argv[1],encoding='utf-8') as handle:
    for fields in csv.reader(handle,delimiter='|'):
        if len(fields)<12: continue
        job_id=fields[0].strip()
        if not job_id.isdigit(): continue
        tres=fields[7]
        match=re.search(r'(?:gres/)?gpu(?:[:/][^=,]+)?=(\d+)',tres)
        gpu_count=int(match.group(1)) if match else 0
        elapsed=seconds(fields[4])
        rows.append({'job_id':job_id,'job_name':fields[1].strip(),'partition':fields[2].strip(),
                     'state':fields[3].strip(),'elapsed':fields[4].strip(),'allocated_gpus':gpu_count,
                     'gpu_hours':(elapsed*gpu_count/3600) if elapsed is not None else None,
                     'allocated_cpus':fields[5].strip(),'requested_memory':fields[6].strip(),
                     'max_rss':fields[8].strip(),'exit_code':fields[9].strip(),
                     'start':fields[10].strip(),'end':fields[11].strip()})
payload={'job_records':rows,'job_count':len(rows),
         'allocated_gpu_hours':sum(r['gpu_hours'] or 0 for r in rows),
         'note':'Allocated job GPU-hours from top-level sacct records; queue delay excluded. Failed/cancelled jobs remain listed.'}
active={'PENDING','RUNNING','COMPLETING','CONFIGURING','SUSPENDED','RESIZING','REQUEUED','REQUEUE_FED'}
unfinished=[r['job_id']+':'+r['state'] for r in rows if r['state'].split()[0] in active]
if unfinished: raise SystemExit('Jobs are not finished; wait before evaluating: '+', '.join(unfinished))
expected=set(sys.argv[3].split(',')); found={r['job_id'] for r in rows}
missing=sorted(expected-found)
if missing: raise SystemExit('sacct has no top-level records yet for: '+', '.join(missing))
with open(sys.argv[2],'w',encoding='utf-8') as out: json.dump(payload,out,indent=2);out.write('\n')
print(json.dumps(payload,indent=2))
PY
