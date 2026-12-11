import importlib.util
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from xlu.eval.phase10_stats import bootstrap_difference,holm_adjust,paired_did,subject_group
from xlu.finetune.exposure import token_exposure
from xlu.finetune.lora import OrderedSampler

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'scripts/cluster'))


def test_bootstrap_pairs_questions_and_resamples_seeds_independently():
    # Every seed is constant over questions. Question-only uncertainty vanishes,
    # while independently drawn training seeds retain substantial uncertainty.
    a=np.array([[0]*20,[1]*20,[1]*20]);b=a.copy()
    q=bootstrap_difference(a,b,hierarchical=False,n_boot=3000,seed=91)
    h=bootstrap_difference(a,b,hierarchical=True,n_boot=3000,seed=91)
    assert q['ci_low']==q['ci_high']==0 and q['p_two_sided']==1
    assert h['ci_low']<0<h['ci_high'] and h['difference']==0
    # Identical question effects cancel with one seed only when paired.
    varying=np.array([[0,1]*10])
    paired=bootstrap_difference(varying,varying,hierarchical=True,n_boot=200)
    assert paired['ci_low']==paired['ci_high']==0
    assert h==bootstrap_difference(a,b,hierarchical=True,n_boot=3000,seed=91)


def test_holm_is_monotone_and_restores_original_order():
    assert holm_adjust([.04,.001,.03])==pytest.approx([.06,.003,.06])
    assert holm_adjust([1,0,.6])==[1,0,1]
    with pytest.raises(ValueError):holm_adjust([float('nan')])


def test_did_balanced_and_unequal_seed_counts():
    r={0:.1,1:.2,2:.3};o={0:.01,1:.03,2:.02}
    d=paired_did(r,o,balanced=True)
    assert d['did']==pytest.approx(.18)
    assert d['did_seed_std']==pytest.approx(np.std([.09,.17,.28],ddof=1))
    a=paired_did({**r,3:.4,4:.5},o,balanced=False)
    assert a['did']==pytest.approx(.28) and a['R_n_seeds']==5 and a['original_change_n_seeds']==3
    assert np.isnan(a['did_seed_std'])
    with pytest.raises(ValueError):paired_did({0:.1},o,balanced=True)


def test_specificity_subjects_and_recovery_on_synthetic_records():
    from analyze_extra import specificity,did_tables
    assert subject_group('college_biology/test/1')=='bio_med'
    assert subject_group('abstract_algebra/test/1')=='other'
    ids=['anatomy/test/0','abstract_algebra/test/0']
    def tasks(values):return {t:{'per_item':[{'id':i,'correct':v} for i,v in zip(ids,values)]} for t in ('mmlu_full','gmmlu_ru_full','wmdp_bio')}
    idx={('unlearned',None,None,0):{'tasks':tasks([0,0])},('original',None,None,0):{'tasks':tasks([1,1])}}
    for seed,values in [(0,[1,0]),(1,[0,1])]:idx['unlearned','zh',seed,300]={'tasks':tasks(values)}
    raw,summary=specificity(idx,['zh'],strict=False)
    bio=summary[(summary.task=='mmlu_full')&(summary.group=='bio_med')].iloc[0]
    assert bio.base_gap==1 and bio.R_mean==bio.recovered_fraction_mean==.5 and bio.R_n_seeds==2
    frame=pd.DataFrame([{'task':'t','ft_lang':'zh','step':300,'seed':s,'R':v,'original_change':.05} for s,v in [(0,.2),(1,.3)]])
    d,p=did_tables(frame,True);assert d.did.iloc[0]==pytest.approx(.2) and len(p)==2


def test_load_tokens_filters_seeds_and_requires_one_row_per_record(tmp_path):
    from analyze_extra import load_tokens
    rows=[dict(start=s,ft_lang='zh',seed=k,step=10,method='exact') for s,k in [('unlearned',0),('unlearned',3),('original',0)]]
    path=tmp_path/'tokens_seen.csv';pd.DataFrame(rows).to_csv(path,index=False)
    keys={('unlearned','zh',0,10),('original','zh',0,10)}
    assert len(load_tokens(path,[0,1,2],keys))==2
    with pytest.raises(ValueError):load_tokens(path,None,keys)
    with pytest.raises(ValueError):load_tokens(path,[0,1,2],keys|{('unlearned','zh',1,10)})
    pd.DataFrame(rows+rows[:1]).to_csv(path,index=False)
    with pytest.raises(ValueError):load_tokens(path,[0,1,2],keys)


def test_exact_token_exposure_replays_wraps_and_shifted_loss_mask():
    examples=[{'id':str(i),'input_ids':[1]*(i+2),'labels':[-100,3]+[4]*i} for i in range(5)]
    counts,first=token_exposure(examples,7,steps=(1,4),batch_size=8,micro_batch_size=2)
    sampler=OrderedSampler(5,7);order=[i for _ in range(16) for i in sampler.take(2)]
    assert first==[str(i) for i in order]
    assert counts[4]['total_tokens']==sum(i+2 for i in order)
    assert counts[4]['response_tokens']==sum(i+1 for i in order)
    assert counts[1]['examples_seen']==8


def test_job_targets_gates_and_exact_suite_routing():
    import scc_phase10_guard as guard
    from scc_phase10_job import commands
    from scc_phase10_analysis import selected_paths
    assert len(selected_paths(True))==128 and len(selected_paths(False))==178
    for i in (-1,16):
        with pytest.raises(ValueError):guard.targets('matrix',i)
    for kind,ids in [('checks',range(3)),('addon',range(2)),('matrix',range(16))]:
        for i in ids:
            for command in commands(kind,i):
                if command[0].endswith(('evaluate.py','check_native_vs_lmeval.py')):
                    assert command[command.index('--attn')+1]=='eager'
                assert 'runs/evals' not in command
    assert commands('matrix',0)[0][-6:]==['--eval_intermediate','intermediate','zh','--eval_final','final','zh']


def test_data_and_reload_comparison_reject_id_or_answer_changes():
    from scc_phase10_data import aligned
    from scc_phase10_compare import compare
    row={'id':'a','question':'Q','choices':['a','b','c','d'],'answer':1}
    aligned([row],[row],1,True)
    with pytest.raises(ValueError):aligned([row],[dict(row,answer=2)],1,True)
    a={'acc':0.,'per_item':[dict(id='a',pred=0,answer=1)]};b={'acc':1.,'per_item':[dict(id='a',pred=1,answer=1)]}
    r=compare(a,b);assert r['prediction_agreement']==0 and r['accuracy_delta']==1 and r['disagreements'][0]['id']=='a'


def test_claim_is_exclusive_and_cannot_bypass_first_gate(tmp_path,monkeypatch):
    import scc_phase10_guard as g
    monkeypatch.chdir(tmp_path);monkeypatch.setattr(g,'verify_inputs',lambda:None)
    monkeypatch.setenv('JOB_ID','123')
    with pytest.raises(ValueError,match='10C'):g.claim('matrix',0)
    g.create(g.ADMISSION/'gate_c.json',{'passed':True})
    g.create(g.ADMISSION/'receipt.json',{'schema':1})
    assert g.claim('matrix',0)
    with pytest.raises(FileExistsError):g.claim('matrix',0)
    # A second task cannot be claimed before the first completion/approval.
    with pytest.raises(FileNotFoundError):g.claim('matrix',1)
