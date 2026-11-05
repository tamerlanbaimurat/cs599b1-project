#!/usr/bin/env python3
"""Exclusive preparation targets; never overwrite completed Chinese inputs."""
import _path  # noqa
import argparse,os,subprocess,sys
from pathlib import Path
from xlu.data.gmmlu_exclusions import ZH_EXCLUSIONS
from scc_phase10_guard import create,locked,read,require,sha,frozen_check,RESULT


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=('translate','data'));a=ap.parse_args()
    root=Path('runs/scc_status/p10_prepare');done=root/f'{a.stage}_done.json'
    with locked():
        if done.exists():
            for p,h in read(done)['hashes'].items():require(sha(p)==h,'completed Chinese preparation changed')
            print('Verified previous completion');return
        claim=root/f'{a.stage}_claim.json';require(not claim.exists(),'preparation claim exists; inspect old job before retry')
        if a.stage=='translate':
            require(not Path('data/eval/wmdp_bio400/zh.jsonl').exists() and not Path('data/alpaca/zh').exists(),'Chinese input paths already exist')
        else:require((root/'translate_done.json').exists(),'translation receipt missing')
        create(claim,{'job_id':os.environ['JOB_ID']})
    old={str(p):sha(p) for folder in ('data/alpaca','data/eval','data/manifests') for p in Path(folder).rglob('*') if p.is_file()}
    def run(*cmd):subprocess.run([sys.executable,*cmd],check=True)
    if a.stage=='translate':
        import torch
        require(torch.cuda.is_available() and 'L40S' in torch.cuda.get_device_name(0),'L40S unavailable')
        for script in ('translate_wmdp.py','translate_alpaca.py'):
            run('scripts/'+script,'--langs','zh','--nllb','facebook/nllb-200-3.3B','--device','cuda','--dtype','bf16')
        paths=[Path('data/eval/wmdp_bio400')/n for n in ('zh.jsonl','review_zh.csv','qa_flags_zh.json')]+[Path('data/alpaca/zh')/n for n in ('train.jsonl','heldout.jsonl')]+[Path('data/alpaca/qa_flags_zh.json')]
    else:
        run('scripts/prepare_eval_sets.py','--only_gmmlu','--gmmlu_langs','zh','--gmmlu_zh_exclusions',str(ZH_EXCLUSIONS))
        from xlu.data.flores import load_flores
        require(len(load_flores('zh'))==1012,'FLORES count failed')
        for split in ('train','heldout'):
            run('scripts/token_stats.py','--langs','en','zh','--split',split,'--out',str(RESULT/f'token_stats_{split}.csv'))
        run('scripts/cluster/scc_phase10_data.py');paths=[RESULT/'data_checks.json']
    for p,h in old.items():require(sha(p)==h,'existing data modified: '+p)
    frozen_check()
    with locked():create(done,{'job_id':os.environ['JOB_ID'],'hashes':{str(p):sha(p) for p in paths}})


if __name__=='__main__':main()
