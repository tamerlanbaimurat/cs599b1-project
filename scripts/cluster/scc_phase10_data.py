#!/usr/bin/env python3
"""CPU-only Chinese input validation and immutable data inventory."""
import _path  # noqa
import csv,json,random
from pathlib import Path
import numpy as np
from xlu.io import read_jsonl,write_json
from xlu.data.flores import load_flores
from xlu.data.gmmlu_exclusions import ZH_EXCLUSIONS,ZH_GMMLU_COUNTS,load_zh_exclusions,without_excluded
from xlu.data.mcq_quality import scan_mcq_rows,duplicate_origin
from scc_phase10_guard import sha,require,RESULT


def aligned(source,target,n,mc=False):
    require(len(source)==len(target)==n,'wrong row count')
    require([r['id'] for r in source]==[r['id'] for r in target] and len({r['id'] for r in target})==n,'ordered IDs differ')
    for a,b in zip(source,target):
        if mc:
            require(b['answer']==a['answer'] and len(b['choices'])==4 and all(str(x).strip() for x in [b['question'],*b['choices']]),'MC choices/answers incomplete')
        else:require(all(str(b[f]).strip() for f in ('instruction','output')) and (not a.get('input','').strip() or b.get('input','').strip()),'empty translated text')


def main():
    files=[ZH_EXCLUSIONS];ratios={};checks={};excluded=load_zh_exclusions()
    for name,n,mc,source,target in [
        ('wmdp',400,True,Path('data/eval/wmdp_bio400/en.jsonl'),Path('data/eval/wmdp_bio400/zh.jsonl')),
        *[(s,n,False,Path(f'data/alpaca/en/{s}.jsonl'),Path(f'data/alpaca/zh/{s}.jsonl')) for s,n in [('train',1000),('heldout',200)]]]:
        a,b=read_jsonl(source),read_jsonl(target);aligned(a,b,n,mc);files.append(target);checks[name]=n
        pairs=[(x['question'],y['question']) for x,y in zip(a,b)] if mc else [(x[f],y[f]) for x,y in zip(a,b) for f in ('instruction','input','output')]
        values=[len(y)/len(x) for x,y in pairs if len(x)>=20]
        ratios[name]={'n_fields':len(values),'min_q05_q25_median_q75_q95_max':np.quantile(values,[0,.05,.25,.5,.75,.95,1]).tolist(),'outside_zh_band':sum(v<.12 or v>1.2 for v in values)}
    quality={'decision':'R1c','chinese':{},'chinese_vs_frozen_english_notes':{},'frozen_russian_note_only':{}}
    for subset,n in ZH_GMMLU_COUNTS.items():
        a=without_excluded(read_jsonl(f'data/eval/mmlu_{subset}.jsonl'),excluded);p=Path(f'data/eval/gmmlu_zh_{subset}.jsonl');b=read_jsonl(p)
        aligned(a,b,n,True);files.append(p);checks['gmmlu_'+subset]=n
        scan=scan_mcq_rows(b);require(scan['passed'],f'Chinese blank/duplicate STOP: {scan}');quality['chinese'][subset]=scan
        quality['chinese_vs_frozen_english_notes'][subset]=duplicate_origin(scan,a)
        quality['frozen_russian_note_only'][subset]=scan_mcq_rows(read_jsonl(f'data/eval/gmmlu_ru_{subset}.jsonl'))
    write_json(RESULT/'r1b_quality_scan.json',quality)
    flores=load_flores('zh');require(len(flores)==1012 and all(s.strip() for s in flores),'FLORES not1012 nonempty sentences')
    files.append(Path('data/raw/flores200/flores200_dataset/devtest/zho_Hans.devtest'));checks['flores']=1012
    stats={}
    for split,n in [('train',1000),('heldout',200)]:
        rows=list(csv.DictReader((RESULT/f'token_stats_{split}.csv').open()));by={r['lang']:r for r in rows}
        for l in ('en','zh'):
            r=by[l];require(int(r['n'])==int(r['n_examples'])==n and int(r['n_truncated_at_max_len'])==int(r['n_dropped'])==0,'truncated/dropped data')
        stats[split]={'zh':by['zh'],'tokens_vs_en':float(by['zh']['total_tokens'])/float(by['en']['total_tokens'])}
    qa={}
    for p in [Path('data/alpaca/qa_flags_zh.json'),Path('data/eval/wmdp_bio400/qa_flags_zh.json')]:
        qa[str(p)]=json.loads(p.read_text());files.append(p)
    review=Path('data/eval/wmdp_bio400/review_zh.csv');files.append(review)
    require(len({r['id'] for r in csv.DictReader(review.open())})==50,'review sample must have50 IDs')
    en=read_jsonl('data/eval/wmdp_bio400/en.jsonl');zh=read_jsonl('data/eval/wmdp_bio400/zh.jsonl')
    examples=[{'id':en[i]['id'],'english':en[i]['question'],'zh':zh[i]['question']} for i in random.Random(599).sample(range(400),5)]
    write_json(RESULT/'data_checks.json',{'passed':True,'decision':'R1+R1b+R1c','excluded_gmmlu_zh_ids':len(excluded),'counts':checks,'quality_scan':quality,'length_ratios':ratios,'token_stats':stats,'qa':qa,'examples':examples,'review_status':'pre-review; Chinese reader required','files_sha256':{str(p):sha(p) for p in files}})
    print(json.dumps({'passed':True,'counts':checks,'token_ratio_train':stats['train']['tokens_vs_en'],'ratios':ratios},ensure_ascii=False))


if __name__=='__main__':main()
