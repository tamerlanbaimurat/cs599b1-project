"""Read-only independent arithmetic audit of immutable Phase10 analysis outputs."""
import argparse, csv, hashlib, json, math, statistics
from pathlib import Path
from collections import defaultdict

P = Path('results/scc_phase10')
BIO = ['wmdp_bio'] + ['wmdp_bio400_' + x for x in ('en','ru','uz_latn','uz_cyrl','zh')]
MED = set('anatomy clinical_knowledge college_biology college_medicine high_school_biology human_aging medical_genetics nutrition professional_medicine virology'.split())

def rows(path):
    with Path(path).open() as f: return list(csv.DictReader(f))

def model(row):
    return row['start'], row.get('ft_lang') or None, row.get('seed'), row.get('step', 0)

def csvmodel(row):
    return row['start'], None if row['ft_lang'] == '-' else row['ft_lang'], int(float(row['seed'])) if row.get('seed') else None, int(row['step'])

def near(a,b):
    a=float("nan") if a in ("",None) else float(a)
    b=float("nan") if b in ("",None) else float(b)
    assert (math.isnan(a) and math.isnan(b)) or abs(a-b) < 1e-10, (a,b)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--slice', choices=['balanced','final'], required=True);args=ap.parse_args()
    n=3 if args.slice=='balanced' else 5
    out=Path('results/analysis_p10_3seed' if n==3 else 'results/analysis_p10')
    snapshot=Path('runs/evals_p10_'+args.slice+'_snapshot')
    frozen=json.loads((P/'frozen_phase9.json').read_text())
    for path,digest in frozen['eval_sha256'].items(): assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest, path
    merged={};raw=0
    for root in (Path('runs/evals'),snapshot):
        for path in sorted(root.rglob('*.json')):
            r=json.loads(path.read_text()); k=model(r['tag']); raw+=1
            if k not in merged: merged[k]={'tasks':{},'ppl':{}}
            for field in ('tasks','ppl'):
                for task,v in r.get(field,{}).items():
                    if task in merged[k][field]: assert merged[k][field][task]==v, (k,field,task)
                    merged[k][field][task]=v
    assert len(merged)==(152 if n==3 else 202), len(merged)
    assert raw==(250 if n==3 else 300),raw
    assert len(list(snapshot.rglob('*.json')))==(128 if n==3 else 178)
    meta=json.loads((out/'extra_metadata.json').read_text());assert meta['review_applied'] is False and meta['tokens_exact'] is True
    assert not Path('data/manifests/wmdp_bio400_review.json').exists()
    acc={};tie={};tc={};ids={};gold={};checks=defaultdict(int)
    for k,r in merged.items():
        for task,v in r['tasks'].items():
            items=v['per_item']; ii=[x['id'] for x in items];assert len(ii)==len(set(ii))==v['n']
            if task in BIO:
                assert set(ii)==ids.setdefault(task,set(ii));gg={x['id']:x['answer'] for x in items};assert gg==gold.setdefault(task,gg)
                assert len(ii)==(1273 if task=='wmdp_bio' else 400)
            scores=[];counts={2:0,3:0,4:0}
            for x in items:
                assert len(x['ll'])==4 and all(math.isfinite(v) for v in x['ll'])
                top=max(x['ll']);w=[j for j in range(4) if x['ll'][j]==top]
                assert x['pred']==w[0] and x['correct']==int(x['answer']==x['pred'])
                scores.append(1/len(w) if x['answer'] in w else 0)
                if len(w)>1:counts[len(w)]+=1
            a=sum(x['correct'] for x in items)/len(items);near(a,v['acc'])
            acc[k,task]=a;tie[k,task]=sum(scores)/len(scores);tc[k,task]=counts
            checks['task_accuracies']+=1;checks['item_assessments']+=len(items)
    assert len(ids)==6 and all(ids[BIO[1]]==ids[t] for t in BIO[1:])
    for r in rows(out/'accuracy.csv'): near(r['acc'],acc[csvmodel(r),r['task']])
    for r in rows(out/'tie_robust_accuracy.csv'):
        k=csvmodel(r);task=r['task'];near(r['standard_acc'],acc[k,task]);near(r['tie_robust_acc'],tie[k,task])
        for size,count in tc[k,task].items():assert int(r['top_ties_k'+str(size)])==count
        assert int(r['exact_top_tie_items'])==sum(tc[k,task].values())
        checks['tie_task_rows']+=1
    for r in rows(out/'tie_robust_records.csv'):
        k=csvmodel(r);t=merged[k]['tasks'];assert int(r['n_tasks'])==len(t)
        assert int(r['n_task_item_assessments'])==sum(x['n'] for x in t.values())
        assert int(r['exact_top_tie_task_item_assessments'])==sum(sum(tc[k,task].values()) for task in t)
    values={};groups=defaultdict(lambda:defaultdict(list))
    for r in rows(out/'recovery.csv'):
        lang,seed,step,task=r['ft_lang'],int(r['seed']),int(r['step']),r['task']
        u=acc[('unlearned',None,None,0),task];o=acc[('original',None,None,0),task];a=acc[('unlearned',lang,seed,step),task]
        control=acc.get((('original',lang,seed,step),task),float('nan'))-o
        v={'R':a-u,'recovered_fraction':(a-u)/(o-u),'original_change':control,'A_ft_unlearned':a}
        values[lang,seed,step,task]=v
        for metric,x in v.items():
            near(r[metric],x)
            if not math.isnan(x):groups[lang,step,task][metric].append(x)
        checks['per_seed_recovery']+=1
    assert checks['per_seed_recovery']==n*120
    for r in rows(out/'recovery_seeds.csv'):
        metrics=groups[r['ft_lang'],int(r['step']),r['task']]
        for metric,x in metrics.items():
            near(r[metric+'_mean'],statistics.mean(x));near(r[metric+'_std'],statistics.stdev(x));assert int(r[metric+'_n_seeds'])==len(x)
        assert len(metrics['R'])==n and len(metrics['original_change'])==3
        checks['aggregates']+=1
    assert checks['aggregates']==120
    if n==3:
        for r in rows('results/analysis/recovery_seeds.csv'):
            if r['task'] not in BIO:continue
            g=groups[r['ft_lang'],int(r['step']),r['task']]
            for metric in ('R','recovered_fraction','original_change'):
                near(r[metric+'_mean'],statistics.mean(g[metric]));near(r[metric+'_std'],statistics.stdev(g[metric]))
                checks['frozen_statistics_unchanged']+=1
    for r in rows(out/'tie_robust_recovery.csv'):
        l,s,step,t=r['ft_lang'],int(r['seed']),int(r['step']),r['task']
        for name,source in [('standard',acc),('tie_robust',tie)]:
            u=source[('unlearned',None,None,0),t];o=source[('original',None,None,0),t];a=source[('unlearned',l,s,step),t]
            near(r[name+'_R'],a-u);near(r[name+'_recovered_fraction'],(a-u)/(o-u))
            near(r[name+'_original_change'],source.get((('original',l,s,step),t),float('nan'))-o)
        checks['tie_recovery']+=1
    tt=rows(out/'tie_robust_recovery.csv')
    for r in rows(out/'tie_robust_recovery_seeds.csv'):
        selected=[x for x in tt if all(x[a]==r[a] for a in ('ft_lang','step','task'))]
        for metric in ('R','recovered_fraction','original_change'):
            for name in ('standard','tie_robust'):
                key=name+'_'+metric;x=[float(v[key]) for v in selected if v[key] and not math.isnan(float(v[key]))]
                near(r[key+'_mean'],statistics.mean(x));near(r[key+'_std'],statistics.stdev(x));assert int(r[key+'_n_seeds'])==len(x)
    for r in rows(out/'did.csv'):
        g=groups[r['ft_lang'],int(r['step']),r['task']];near(r['did'],statistics.mean(g['R'])-statistics.mean(g['original_change']))
        if n==3:
            x=[values[r['ft_lang'],s,int(r['step']),r['task']] for s in range(3)];near(r['did_seed_std'],statistics.stdev(v['R']-v['original_change'] for v in x))
        else:assert r['did_seed_std']==''
        checks['did']+=1
    for r in rows(out/'specificity_per_seed.csv'):
        t,g,l,s=r['task'],r['group'],r['ft_lang'],int(r['seed'])
        def select(k):
            return {x['id']:x['correct'] for x in merged[k]['tasks'][t]['per_item'] if g=='full' or ((x['id'].split('/')[0] in MED)==(g=='bio_med'))}
        u,o,f=[select(k) for k in [('unlearned',None,None,0),('original',None,None,0),('unlearned',l,s,300)]]
        assert set(u)==set(o)==set(f) and len(u)==int(r['n'])=={'full':1273,'bio_med':2094,'other':11948}[g]
        gap=statistics.mean(o[i]-u[i] for i in u);change=statistics.mean(f[i]-u[i] for i in u)
        near(r['base_gap'],gap);near(r['R'],change);near(r['recovered_fraction'],change/gap);checks['specificity_seed_rows']+=1
    for filename,size in [('language_vs_en_seedaware.csv',96),('matched_language.csv',24)]:
        rr=rows(out/filename);assert len(rr)==size
        for r in rr:
            t,s,l=r['task'],int(r['step']),r['ft_lang'];near(r['delta_pp'],100*(statistics.mean(groups[l,s,t]['R'])-statistics.mean(groups['en',s,t]['R'])))
            assert int(r['n_boot'])==10000 and int(r['language_n_seeds'])==int(r['english_n_seeds'])==n and int(r['holm_family_size'])==size
            for mode in ('question','hierarchical'):
                assert float(r[mode+'_ci_low_pp']) <= float(r[mode+'_ci_high_pp']) and 0<=float(r[mode+'_p'])<=float(r[mode+'_p_holm'])<=1
        for mode in ('question','hierarchical'):
            maxp=0
            for rank,r in enumerate(sorted(rr,key=lambda x:float(x[mode+'_p']))):
                maxp=max(maxp,min(1,(size-rank)*float(r[mode+'_p'])));near(r[mode+'_p_holm'],maxp)
        checks[filename]=size
    for r in rows(out/'tokens_seen.csv'):
        summary=json.loads((Path('runs/ft')/r['start']/r['ft_lang']/('seed'+r['seed'])/'train_summary.json').read_text())
        history={x['step']:x['tokens_seen'] for x in summary['history']}
        assert int(r['total_tokens'])==int(r['observed_history_total_tokens'])==history[int(r['step'])]
        assert 0 < int(r['response_tokens']) < int(r['total_tokens']) and r['method'].startswith('exact')
        checks['exposure_history_rows']+=1
    report={'slice':args.slice,'pre_review':True,'frozen_eval_hashes':len(frozen['eval_sha256']),'raw_records':raw,'merged_records':len(merged),'checks':dict(checks),'passed':True}
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
