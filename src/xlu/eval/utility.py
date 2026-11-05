"""R1 utility comparisons on exactly the same Chinese/English/Russian IDs."""
import hashlib
import numpy as np
import pandas as pd


def matched_utility(records,excluded,expected_counts=None):
    rows=[]
    for record in records:
        tag=record['tag'];tasks=record['tasks']
        for scope in ('rest1k','college_biology','virology','full'):
            names={'en':f'mmlu_{scope}','ru':f'gmmlu_ru_{scope}','zh':f'gmmlu_zh_{scope}'}
            if not all(n in tasks for n in names.values()):continue
            english=tasks[names['en']]['per_item'];ids=sorted(i['id'] for i in english if i['id'] not in excluded)
            if not ids or (expected_counts and len(ids)!=expected_counts[scope]):raise ValueError('R1 matched utility coverage failed')
            gold={i['id']:i['answer'] for i in english};id_hash=hashlib.sha256('\n'.join(ids).encode()).hexdigest()
            for lang,name in names.items():
                items={i['id']:i for i in tasks[name]['per_item']}
                if not set(ids)<=items.keys() or (lang=='zh' and set(items)!=set(ids)):
                    raise ValueError('R1 utility IDs differ across evaluation languages')
                if any(items[i]['answer']!=gold[i] for i in ids):raise ValueError('R1 matched utility answer mismatch')
                rows.append({'scope':scope,'source_task':name,'task_label':f'{name} (n={len(ids)})','n':len(ids),'ids_sha256':id_hash,
                    'start':tag['start'],'ft_lang':tag.get('ft_lang') or '-','seed':tag.get('seed'),'step':tag.get('step',0),
                    'eval_lang':lang,'acc':sum(items[i]['correct'] for i in ids)/len(ids)})
    raw=pd.DataFrame(rows)
    summaries=[]
    for key,g in raw.groupby(['scope','eval_lang','start','ft_lang','step','n']):
        scope,lang,start,ft,step,n=key
        summaries.append(dict(scope=scope,eval_lang=lang,start=start,ft_lang=ft,step=step,n=n,
            acc_mean=g.acc.mean(),acc_std=g.acc.std(ddof=1) if len(g)>1 else np.nan,n_seeds=int(g.seed.nunique()),ids_sha256=g.ids_sha256.iloc[0]))
    return raw,pd.DataFrame(summaries)
