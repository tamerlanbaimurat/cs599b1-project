#!/usr/bin/env python3
"""Run a single claimed Phase10 GPU target and issue its artifact receipt."""
import _path  # noqa
import argparse,os,subprocess,sys
from scc_phase10_guard import MODEL,PATCH,RELOAD,RELOAD_TASKS,RESULT,claim,finish,locked,addon_adapters


def commands(kind,i):
    common=['--model',MODEL,'--device','cuda','--dtype','bf16','--attn','eager']
    evaluate=['scripts/evaluate.py',*common,'--evals_root','runs/evals_p10']
    if kind=='checks' and i<2:
        return [[*evaluate,*(['--rmu_patch',str(PATCH)] if i else []),'--suite','zh','gmmlu_zh_full','--ppl_langs','zh']]
    if kind=='checks':
        return [ ['scripts/evaluate.py',*common,'--rmu_patch',str(PATCH),'--skip_base','--adapters',*[f'runs/ft/unlearned/{l}/seed{s}/checkpoint-{k}' for l,s,k in RELOAD],
                    '--suite',*RELOAD_TASKS,'--evals_root','runs/evals_reloadcheck'],
            ['scripts/cluster/scc_phase10_compare.py'],
            ['scripts/check_native_vs_lmeval.py',*common,'--rmu_patch',str(PATCH),'--tasks','wmdp_bio400_en','wmdp_bio400_zh',
             '--work_dir','runs/lm_eval_check_p10','--out',str(RESULT/'engine_agreement_eager.json')]]
    if kind=='addon':
        return [[*evaluate,*(['--rmu_patch',str(PATCH)] if i else []),'--skip_base','--adapters',*[str(p) for p in addon_adapters(('original','unlearned')[i])],'--suite','zh']]
    return [['scripts/run_matrix.py','--plan','phase10','--model',MODEL,'--rmu_patch',str(PATCH),'--task_id',str(i),'--skip_done','--',
             '--device','cuda','--dtype','bf16','--attn','eager','--grad_ckpt','--micro_batch_size','2','--evals_root','runs/evals_p10',
             '--eval_intermediate','intermediate','zh','--eval_final','final','zh']]


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('kind',choices=('checks','addon','matrix'));ap.add_argument('--id',type=int)
    a=ap.parse_args();i=a.id if a.id is not None else int(os.environ['SGE_TASK_ID'])-1
    import torch
    if not torch.cuda.is_available():raise SystemExit('CUDA unavailable before claim/model loading')
    if 'L40S' not in torch.cuda.get_device_name(0):raise SystemExit('L40S required')
    with locked():go=claim(a.kind,i)
    if not go:print('Previously complete; verified and skipped');return
    for cmd in commands(a.kind,i):subprocess.run([sys.executable,*cmd],check=True)
    with locked():finish(a.kind,i)


if __name__=='__main__':main()
