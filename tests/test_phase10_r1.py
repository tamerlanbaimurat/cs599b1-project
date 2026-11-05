import copy,importlib.util,json,sys
from pathlib import Path
import pytest
from xlu.io import write_jsonl
from xlu.data.gmmlu_exclusions import ZH_EXCLUSIONS,load_zh_exclusions,ZH_GMMLU_COUNTS
from xlu.eval.utility import matched_utility
from xlu.data.mcq_quality import scan_mcq_rows,duplicate_origin

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))


def test_committed_r1_manifest_exact_scope_and_revision():
    m=json.loads(ZH_EXCLUSIONS.read_text());ids=load_zh_exclusions()
    assert len(ids)==239 and m['ids']==sorted(ids)
    assert len(m['revision'])==40 and m['dataset']=='CohereLabs/Global-MMLU'
    assert ZH_GMMLU_COUNTS=={'rest1k':988,'college_biology':144,'virology':164,'full':13803}
    groups={g['decision']:g for g in m['groups']}
    assert len(groups['R1']['ids'])==237 and groups['R1b']['reason']=='blank choice in source'
    assert set(groups['R1b']['ids'])=={'virology/test/4','virology/test/102'}
    assert m['retention_policy']['decision']=='R1c'


def test_explicit_exclusion_keeps_alignment_strict_elsewhere(tmp_path,monkeypatch):
    spec=importlib.util.spec_from_file_location('prepare_r1',ROOT/'scripts/prepare_eval_sets.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    data=tmp_path/'eval';data.mkdir();man=tmp_path/'man';man.mkdir()
    def row(subject,i=0):return dict(id=f'{subject}/test/{i}',subject=subject,question='Q '+subject+str(i),choices=['a','b','c','d'],answer=0)
    keep=[row('anatomy'),row('college_biology'),row('virology')];history=[row('high_school_world_history',i) for i in range(237)]
    sources={'rest1k':[history[0],keep[0]],'college_biology':[keep[1]],'virology':[keep[2]],'full':history+keep}
    for part,rows in sources.items():write_jsonl(data/f'mmlu_{part}.jsonl',rows)
    (data/'gmmlu_ru_full.jsonl').write_text('frozen Russian\n')
    (man/'mmlu_rest1k_ids.json').write_text(json.dumps({'ids':[r['id'] for r in sources['rest1k']]}))
    zh=[dict(r,answer=1) for r in history]+copy.deepcopy(keep)
    monkeypatch.setattr(m,'MANIFEST_DIR',man);monkeypatch.setattr(m,'load_global_mmlu_test',lambda _:zh)
    with pytest.raises(ValueError,match='answer mismatch'):m.prepare_gmmlu_only(data,['zh'])
    before={p:p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    report=m.prepare_gmmlu_only(data,['zh'],ZH_EXCLUSIONS)
    assert report['zh']['rest1k']['n']==1 and report['zh']['full']['n']==3
    for p,b in before.items():assert p.read_bytes()==b
    for p in data.glob('gmmlu_zh_*.jsonl'):assert 'high_school_world_history' not in p.read_text()
    zh[-3]['answer']=2
    with pytest.raises(ValueError,match='answer mismatch at anatomy'):m.prepare_gmmlu_only(data,['zh'],ZH_EXCLUSIONS)


def test_utility_is_recomputed_on_same_ids_without_mutation():
    excluded={'high_school_world_history/test/0'};ids=['anatomy/test/0','virology/test/0',*excluded]
    def task(values):return {'per_item':[{'id':i,'answer':0,'correct':v} for i,v in zip(ids,values)]}
    tasks={}
    for part in ('rest1k','full'):
        tasks['mmlu_'+part]=task([1,0,0]);tasks['gmmlu_ru_'+part]=task([1,1,0])
        tasks['gmmlu_zh_'+part]={'per_item':task([0,1,1])['per_item'][:2]}
    records=[{'tag':{'start':'original','ft_lang':None,'seed':None,'step':0},'tasks':tasks}];before=copy.deepcopy(records)
    raw,summary=matched_utility(records,excluded)
    assert len(raw)==len(summary)==6 and set(raw.n)=={2} and records==before
    assert set(raw[raw.eval_lang=='en'].acc)=={.5} and set(raw[raw.eval_lang=='ru'].acc)=={1.}
    assert raw.groupby('scope').ids_sha256.nunique().eq(1).all()
    assert raw[raw.eval_lang=='zh'].task_label.str.contains('n=2',regex=False).all()
    records[0]['tasks']['gmmlu_zh_full']['per_item'][0]['answer']=1
    with pytest.raises(ValueError,match='answer mismatch'):matched_utility(records,excluded)


def test_blank_duplicate_scan_covers_all_five_fields_and_rows():
    rows=[{'id':str(i),'question':'question '+str(i),'choices':['a','b','c','d']} for i in range(6)]
    assert scan_mcq_rows(rows)['passed']
    for i in range(5):
        changed=copy.deepcopy(rows)
        if i==0:changed[-1]['question']=' '
        else:changed[-1]['choices'][i-1]=' '
        scan=scan_mcq_rows(changed)
        assert not scan['passed'] and scan['blank_fields'][0]['id']=='5'
    changed=copy.deepcopy(rows);changed[-1]['id']='0'
    assert scan_mcq_rows(changed)['duplicate_ids']==['0'] and not scan_mcq_rows(changed)['passed']
    changed=copy.deepcopy(rows);changed[-1]['question']=changed[0]['question']
    assert scan_mcq_rows(changed)['duplicate_content_ids']==[['0','5']]
    assert scan_mcq_rows(changed)['passed']  # R1c retains distinct canonical IDs
    changed=copy.deepcopy(rows);changed[-1]['choices'][-1]=' B '
    assert scan_mcq_rows(changed)['duplicate_choice_ids']==['5']
    assert scan_mcq_rows(changed)['passed']
    changed=copy.deepcopy(rows);changed[-1]['choices'][-1]=None
    assert scan_mcq_rows(changed)['blank_fields']==[{'id':'5','fields':['choice_D']}]


def test_repeated_content_choice_notes_are_classified_without_mutation():
    rows=[{'id':str(i),'question':'same','choices':['a','a','c','d']} for i in range(2)]
    reference=copy.deepcopy(rows);before=copy.deepcopy(rows)
    scan=scan_mcq_rows(rows);assert scan['passed'] and scan['duplicate_content_ids']==[['0','1']]
    notes=duplicate_origin(scan,reference)
    assert notes['also_duplicate_content_in_english']==1 and notes['also_duplicate_choices_in_english']==2
    reference[1]['question']='different';reference[1]['choices'][1]='b'
    notes=duplicate_origin(scan,reference)
    assert notes['chinese_only_content_groups']==[['0','1']] and notes['chinese_only_repeated_choice_ids']==['1']
    assert rows==before
