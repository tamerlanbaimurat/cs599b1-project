#!/usr/bin/env python3
"""Compare reloaded adapter predictions with the frozen in-training evaluations."""
import _path  # noqa
from pathlib import Path
from xlu.io import write_json
from scc_phase10_guard import RELOAD,RELOAD_TASKS,RESULT,read,require,sha


def compare(a,b):
    aa={i['id']:i for i in a['per_item']};bb={i['id']:i for i in b['per_item']}
    require(aa.keys()==bb.keys(),'reload question IDs differ')
    require(all(aa[k]['answer']==bb[k]['answer'] for k in aa),'reload answers differ')
    return {'n':len(aa),'prediction_agreement':sum(aa[k]['pred']==bb[k]['pred'] for k in aa)/len(aa),
        'accuracy_delta':b['acc']-a['acc'],'frozen_acc':a['acc'],'reload_acc':b['acc'],
        'disagreements':[{'id':k,'frozen_pred':aa[k]['pred'],'reload_pred':bb[k]['pred'],'answer':aa[k]['answer']} for k in aa if aa[k]['pred']!=bb[k]['pred']]}


def main():
    rows=[]
    for lang,seed,step in RELOAD:
        rel=Path('unlearned')/lang/f'seed{seed}'/f'step{step}.json'
        a,b=Path('runs/evals')/rel,Path('runs/evals_reloadcheck')/rel
        for task in RELOAD_TASKS:
            rows.append({'lang':lang,'seed':seed,'step':step,'task':task,'frozen_sha256':sha(a),'reload_sha256':sha(b),**compare(read(a)['tasks'][task],read(b)['tasks'][task])})
    write_json(RESULT/'reload_check.json',{'comparisons':rows,'attn':'eager'})


if __name__=='__main__':main()
