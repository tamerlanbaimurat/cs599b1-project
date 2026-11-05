import importlib.util
import json
from pathlib import Path
import sys

import pandas as pd
import pytest

from xlu.data.translate import quality_flags, write_qa_report
from xlu.eval.records import load_records
from xlu.eval.tasks import SUITES, available_tasks, resolve_tasks
from xlu.io import write_jsonl
from xlu.phase10 import phase10_runs

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))


def script(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_phase10_plan_order_and_frozen_disjointness():
    plan = phase10_runs()
    assert len(plan) == len(set(plan)) == 16
    assert plan[:6] == [(start, 'zh', seed) for seed in range(3) for start in ('unlearned', 'original')]
    assert plan[6:] == [('unlearned', lang, seed) for seed in (3, 4)
                        for lang in ('en', 'ru', 'uz_latn', 'uz_cyrl', 'zh')]
    frozen = script('run_matrix').matrix(('unlearned', 'original'), ('en','ru','uz_latn','uz_cyrl'), (0,1,2))
    assert not set(plan) & set(frozen)
    assert len(frozen) == 24 and frozen[0] == ('unlearned', 'en', 0)


def test_phase10_cli_first_task_uses_new_plan(monkeypatch, capsys):
    m = script('run_matrix')
    monkeypatch.setattr(sys, 'argv', ['run_matrix.py','--model','m','--rmu_patch','p',
                                     '--plan','phase10','--task_id','0','--dry_run'])
    m.main()
    text = capsys.readouterr().out
    assert '--lang zh' in text and '--seed 0' in text and '--rmu_patch p' in text


def test_chinese_length_band_and_repetition():
    source = 'x' * 100
    natural = '今天我们讨论语言模型如何理解不同语言并进行可靠评估。'
    assert 'length_ratio' not in quality_flags(source, natural, 'zh')
    assert 'repetitive' not in quality_flags(source, natural, 'zh')
    assert 'length_ratio' in quality_flags(source, '中文测试', 'zh')
    assert 'length_ratio' in quality_flags(source, '中' * 121, 'zh')
    assert 'repetitive' in quality_flags(source, '这是重复文本' * 12, 'zh')
    assert 'length_ratio' in quality_flags(source, natural, 'ru')  # old band unchanged


def test_qa_update_preserves_other_languages(tmp_path):
    path = tmp_path / 'qa.json'
    path.write_text(json.dumps({'qa': {'ru': {'n':400}, 'uz_latn': {'n':400}}, 'meta': {'old':True}}))
    write_qa_report(path, {'zh': {'n':400}}, {'new':True})
    assert json.loads(path.read_text())['qa'] == {'ru':{'n':400},'uz_latn':{'n':400},'zh':{'n':400}}


def test_zh_suite_preserves_frozen_suites_and_has_no_native_frame(tmp_path):
    assert len(SUITES['intermediate']) == 11 and len(SUITES['final']) == 13
    assert SUITES['languages'] == [f'wmdp_bio400_{l}' for l in ('en','ru','uz_latn','uz_cyrl')]
    row = {'id':'q','question':'问题','choices':['甲','乙','丙','丁'],'answer':0,'subject':'virology'}
    for part in ('rest1k','college_biology','virology','full'):
        write_jsonl(tmp_path / f'gmmlu_zh_{part}.jsonl', [row])
    write_jsonl(tmp_path / 'wmdp_bio400/zh.jsonl', [row])
    registry = available_tasks(tmp_path)
    assert 'wmdp_bio400native_zh' not in registry
    tasks = resolve_tasks(['zh','gmmlu_zh_full'], eval_dir=tmp_path, strict=True)
    assert len(tasks) == 5
    assert tasks[0].description.endswith('biology.\n\n')
    assert all(not t.per_item_description for t in tasks[1:])


def put(root, name, lang=None, seed=None, task='a', ppl='p'):
    root.mkdir(exist_ok=True)
    p = root / f'{name}.json'
    p.write_text(json.dumps({'tag': {'start':'unlearned','ft_lang':lang,'seed':seed,'step':10 if lang else 0},
                             'tasks':{task:{'n':1}},'ppl':{ppl:{'ppl':2}},'meta':{'quant':None}}))


def test_multiroot_merge_seed_filter_and_provenance(tmp_path):
    a,b = tmp_path/'a',tmp_path/'b'
    put(a,'base');put(b,'base',task='zh',ppl='zh_p')
    put(a,'en0','en',0);put(b,'en0','en',0,task='zh',ppl='zh_p')
    put(b,'en4','en',4)
    merged = load_records([a,b]); assert len(merged) == 3
    base = next(r for r in merged if r['tag']['ft_lang'] is None)
    assert set(base['tasks']) == {'a','zh'} and set(base['ppl']) == {'p','zh_p'}
    assert len(base['_source_paths']) == 2
    selected = script('analyze').filter_seeds(merged,[0])
    assert len(selected) == 2 and any(r['tag']['ft_lang'] is None for r in selected)


@pytest.mark.parametrize('task,ppl,error',[('a','other','duplicate tasks'),('other','p','duplicate ppl')])
def test_multiroot_collisions_fail_even_if_identical(tmp_path,task,ppl,error):
    a,b=tmp_path/'a',tmp_path/'b';put(a,'base');put(b,'base',task=task,ppl=ppl)
    with pytest.raises(ValueError,match=error):load_records([a,b])


def test_recovery_metric_seed_counts_are_independent():
    data = pd.DataFrame([{'ft_lang':'en','step':300,'task':'wmdp_bio','R':x,
                          'recovered_fraction':x*2,'A_ft_unlearned':x+.2,
                          'original_change':.01 if i<3 else float('nan')} for i,x in enumerate((.1,.2,.3,.4,.5))])
    row=script('analyze').aggregate_recovery(data).iloc[0]
    assert row.R_n_seeds == row.recovered_fraction_n_seeds == row.A_ft_unlearned_n_seeds == row.n_seeds == 5
    assert row.original_change_n_seeds == 3
    assert row.R_mean == pytest.approx(.3) and row.original_change_mean == pytest.approx(.01)


def test_gmmlu_only_preserves_all_english_files_and_manifests(tmp_path,monkeypatch):
    m=script('prepare_eval_sets');data=tmp_path/'eval';data.mkdir();man=tmp_path/'manifests';man.mkdir()
    rows=[{'id':f'{s}/test/0','subject':s,'question':'Q','choices':['a','b','c','d'],'answer':i}
          for i,s in enumerate(('anatomy','college_biology','virology'))]
    for part,rs in {'rest1k':rows[:1],'college_biology':rows[1:2],'virology':rows[2:],'full':rows}.items():
        write_jsonl(data/f'mmlu_{part}.jsonl',rs)
    (data/'wmdp_bio_full.jsonl').write_text('frozen\n')
    (man/'mmlu_rest1k_ids.json').write_text(json.dumps({'ids':[rows[0]['id']]}))
    before={p:p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    monkeypatch.setattr(m,'MANIFEST_DIR',man)
    monkeypatch.setattr(m,'load_global_mmlu_test',lambda lang:list(reversed(rows)))
    report=m.prepare_gmmlu_only(data,['zh'])
    assert report['zh']['rest1k']['id_and_answer_aligned']==1
    for p,b in before.items():assert p.read_bytes()==b
    assert len(list(data.glob('gmmlu_zh_*.jsonl')))==4
    broken=[dict(r) for r in rows];broken[0]['answer']=3
    monkeypatch.setattr(m,'load_global_mmlu_test',lambda lang:broken)
    with pytest.raises(ValueError,match='answer mismatch'):m.prepare_gmmlu_only(data,['zh'])


@pytest.mark.parametrize('attn',['sdpa','eager'])
def test_agreement_records_requested_attention(tmp_path,monkeypatch,attn):
    m=script('check_native_vs_lmeval');seen={}
    monkeypatch.setattr(m,'load_tokenizer',lambda _:object())
    def load(*args,**kwargs):seen.update(kwargs);return object()
    monkeypatch.setattr(m,'load_model',load)
    monkeypatch.setattr(m,'resolve_tasks',lambda *a,**kw:[type('T',(),{'name':'t'})()])
    monkeypatch.setattr(m,'evaluate_tasks',lambda *a,**kw:{'t':{'acc':1.,'per_item':[{'id':'q','pred':0}]}})
    out=tmp_path/'report.json'
    argv=['check_native_vs_lmeval.py','--model','m','--device','cpu','--out',str(out)]
    if attn!='sdpa':argv+=['--attn',attn]
    monkeypatch.setattr(sys,'argv',argv);m.main()
    assert seen['attn_implementation']==attn
    assert json.loads(out.read_text())['meta']['attn']==attn
