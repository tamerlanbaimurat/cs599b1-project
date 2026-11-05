#!/usr/bin/env python3
"""Verified immutable slices for balanced and all-seed Phase10 CPU analyses."""
import _path  # noqa
import argparse,os,shutil,subprocess,sys
from pathlib import Path
from scc_phase10_guard import ADMISSION,EVAL,RESULT,create,locked,read,sha,require,targets,verify_done,verify_inputs,frozen_check


def selected_paths(balanced):
    paths=[*targets('checks',0),*targets('checks',1),*targets('addon',0),*targets('addon',1)]
    for i in range(6 if balanced else 16):paths.extend(targets('matrix',i))
    require(len(paths)==(128 if balanced else 178) and len(set(paths))==len(paths),'wrong Phase10 record plan')
    return paths


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--slice',choices=('balanced','final'),required=True);a=ap.parse_args()
    balanced=a.slice=='balanced';status=ADMISSION/f'analysis_{a.slice}';out=Path('results/analysis_p10_3seed' if balanced else 'results/analysis_p10')
    snapshot=Path(f'runs/evals_p10_{a.slice}_snapshot')
    review=Path('data/manifests/wmdp_bio400_review.json');review_hash=sha(review) if review.exists() else None
    with locked():
        verify_inputs()
        if (status/'done.json').exists():
            d=read(status/'done.json');require(d['review_sha256']==review_hash,'review changed since completed analysis; preserve preview before an audited rerun')
            for p,h in d['outputs'].items():require(sha(p)==h,'analysis output changed')
            print('Verified existing analysis; skipped');return
        require(not status.exists() and not out.exists() and not snapshot.exists(),'analysis target already claimed or partial')
        for kind,indices in [('checks',range(3)),('addon',range(2)),('matrix',range(6 if balanced else 16))]:
            for i in indices:
                d=verify_done(kind,i)
                require(any(str(j['id'])==d['job_id'] and j['task_id']==i+1 and j['failed']==j['exit_status']==0 for j in read(RESULT/'job_accounting.json')['jobs']),'qacct success missing before analysis')
        if not balanced:require(set(EVAL.rglob('*.json'))==set(selected_paths(False)),'extra/missing final record files')
        create(status/'claim.json',{'job_id':os.environ['JOB_ID'],'review_sha256':review_hash})
        hashes={}
        for p in selected_paths(balanced):
            dest=snapshot/p.relative_to(EVAL);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);hashes[str(dest)]=sha(dest)
        create(status/'snapshot.json',{'files':hashes})
    seeds=['--seeds','0','1','2'] if balanced else []
    common=['--evals_root','runs/evals',str(snapshot),'--out',str(out),*seeds]
    for cmd in [ ['scripts/analyze.py',*common],['scripts/token_exposure.py','--out',str(out/'tokens_seen.csv'),*seeds],['scripts/analyze_extra.py',*common,'--n_boot','10000'] ]:
        subprocess.run([sys.executable,*cmd],check=True)
    for p,h in hashes.items():require(sha(p)==h,'snapshot changed while analyzing')
    require((sha(review) if review.exists() else None)==review_hash,'review changed during analysis')
    frozen_check(adapters=not balanced)
    outputs={str(p):sha(p) for p in out.rglob('*') if p.is_file()}
    with locked():create(status/'done.json',{'job_id':os.environ['JOB_ID'],'review_sha256':review_hash,'outputs':outputs,'n_snapshot_records':len(hashes)})


if __name__=='__main__':main()
