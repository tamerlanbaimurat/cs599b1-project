#!/usr/bin/env python
"""Phase 10 CPU-only specificity, DiD, seed-aware contrasts, heatmaps and exposure plots."""
from __future__ import annotations
import _path  # noqa: F401
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from analyze import apply_review,filter_seeds,key,validate_paired_ids
from xlu.constants import MANIFEST_DIR
from xlu.data.review import ReviewStatus
from xlu.eval.records import load_records
from xlu.eval.metrics import correctness_vector,seed_summary
from xlu.eval.phase10_stats import bootstrap_difference,holm_adjust,paired_did,subject_group
from xlu.phase10 import PHASE10_LANGS
from xlu.data.mcq_quality import quality_summary_rows

BIO=('wmdp_bio',*(f'wmdp_bio400_{l}' for l in PHASE10_LANGS))
STEPS=(10,30,100,300)


def did_tables(recovery,balanced):
    rows=[];paired=[]
    for (task,lang,step),g in recovery.groupby(['task','ft_lang','step']):
        r=dict(zip(g.seed.astype(int),g.R));o=dict(zip(g[g.original_change.notna()].seed.astype(int),g[g.original_change.notna()].original_change))
        result=paired_did(r,o,balanced=balanced)
        rows.append(dict(task=task,ft_lang=lang,step=step,**result))
        for seed in sorted(r.keys() & o.keys()):
            paired.append(dict(task=task,ft_lang=lang,step=step,seed=seed,did=r[seed]-o[seed],
                interpretation='paired seed DiD' if balanced else 'control-seed diagnostic; headline uses5-minus3 means'))
    return pd.DataFrame(rows),pd.DataFrame(paired)


def specificity(index,langs,strict=True):
    per_seed=[]
    for task in ('mmlu_full','gmmlu_ru_full','wmdp_bio'):
        bu=index['unlearned',None,None,0]['tasks'][task]
        bo=index['original',None,None,0]['tasks'][task]
        u,ids=correctness_vector(bu['per_item']);o,_=correctness_vector(bo['per_item'],ids)
        groups={'full':np.ones(len(ids),dtype=bool)} if task=='wmdp_bio' else {
            group:np.array([subject_group(i)==group for i in ids]) for group in ('bio_med','other')}
        for group,mask in groups.items():
            if strict:assert mask.sum()==({'full':1273,'bio_med':2094,'other':11948}[group])
            gap=float((o-u)[mask].mean())
            for lang in langs:
                for (start,l,seed,step),record in index.items():
                    if start!='unlearned' or l!=lang or step!=300:continue
                    ft,_=correctness_vector(record['tasks'][task]['per_item'],ids)
                    r=float((ft-u)[mask].mean())
                    per_seed.append(dict(task=task,group=group,ft_lang=lang,seed=seed,n=int(mask.sum()),
                        base_gap=gap,R=r,recovered_fraction=r/gap if gap>0 else np.nan))
    raw=pd.DataFrame(per_seed);summary=[]
    for (task,group,lang),g in raw.groupby(['task','group','ft_lang']):
        row=dict(task=task,group=group,ft_lang=lang,n=int(g.n.iloc[0]),base_gap=float(g.base_gap.iloc[0]))
        for metric in ('R','recovered_fraction'):
            s=seed_summary(g[metric].tolist());row.update({metric+'_mean':s['mean'],metric+'_std':s['std'],metric+'_n_seeds':s['n_seeds']})
        summary.append(row)
    return raw,pd.DataFrame(summary)


def contrasts(index,recovery,n_boot):
    out=[]
    for (task,step),g in recovery.groupby(['task','step']):
        ids=sorted(x['id'] for x in index['unlearned',None,None,0]['tasks'][task]['per_item'])
        def vectors(lang):
            seeds=sorted(g[g.ft_lang==lang].seed.astype(int).unique())
            return np.stack([correctness_vector(index['unlearned',lang,int(s),int(step)]['tasks'][task]['per_item'],ids)[0] for s in seeds])
        en=vectors('en')
        for lang in sorted(set(g.ft_lang)-{'en'}):
            a=vectors(lang);seed=int.from_bytes(hashlib.sha256(f'{task}/{step}/{lang}'.encode()).digest()[:4],'big')
            q=bootstrap_difference(a,en,hierarchical=False,n_boot=n_boot,seed=seed)
            h=bootstrap_difference(a,en,hierarchical=True,n_boot=n_boot,seed=seed)
            out.append(dict(task=task,step=int(step),ft_lang=lang,delta_pp=q['difference']*100,
                question_ci_low_pp=q['ci_low']*100,question_ci_high_pp=q['ci_high']*100,question_p=q['p_two_sided'],
                hierarchical_ci_low_pp=h['ci_low']*100,hierarchical_ci_high_pp=h['ci_high']*100,hierarchical_p=h['p_two_sided'],
                language_n_seeds=a.shape[0],english_n_seeds=en.shape[0],n_questions=len(ids),n_boot=n_boot))
    frame=pd.DataFrame(out)
    def adjust(df):
        df=df.copy()
        for name in ('question','hierarchical'):df[name+'_p_holm']=holm_adjust(df[name+'_p'].tolist())
        df['holm_family_size']=len(df)
        return df
    mapping={'wmdp_bio400_ru':{'ru'},'wmdp_bio400_zh':{'zh'},
             'wmdp_bio400_uz_latn':{'uz_latn','uz_cyrl'},'wmdp_bio400_uz_cyrl':{'uz_latn','uz_cyrl'}}
    matched=frame[[r.ft_lang in mapping.get(r.task,set()) for r in frame.itertuples()]]
    return adjust(frame),adjust(matched)


def plot_outputs(out,agg,specific,tokens,review_status: ReviewStatus):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    label=review_status.label
    fig,axes=plt.subplots(1,2,figsize=(13,4.7),constrained_layout=True)
    arrays=[np.array([[float(agg[(agg.task==t)&(agg.ft_lang==l)&(agg.step==s)].R_mean.iloc[0])*100 for t in BIO] for l in PHASE10_LANGS]) for s in (100,300)]
    vmax=max(a.max() for a in arrays)
    for ax,s,a in zip(axes,(100,300),arrays):
        im=ax.imshow(a,vmin=0,vmax=vmax,cmap='viridis',aspect='auto')
        ax.set_xticks(range(6),['full en','en400','ru400','uz-L400','uz-C400','zh400'],rotation=30,ha='right')
        ax.set_yticks(range(5),PHASE10_LANGS);ax.set_title(f'Step {s} — {label}')
        ax.set_xlabel('Evaluation language');ax.set_ylabel('Fine-tuning language')
        for i in range(5):
            for j in range(6):ax.text(j,i,f'{a[i,j]:.1f}',ha='center',va='center',color='white' if a[i,j]<vmax*.55 else 'black')
    fig.colorbar(im,ax=axes,label='Mean recovery R (pp)',shrink=.8)
    fig.savefig(out/'recovery_heatmap.png',dpi=160);plt.close(fig)
    categories=list(dict.fromkeys(zip(specific.task,specific.group)))
    fig,axes=plt.subplots(1,2,figsize=(14,5),constrained_layout=True)
    x=np.arange(len(categories));base=[specific[(specific.task==t)&(specific.group==g)].base_gap.iloc[0]*100 for t,g in categories]
    axes[0].bar(x,base,color='#526e8a');axes[0].set_ylabel('Original − unlearned accuracy (pp)')
    for k,lang in enumerate(PHASE10_LANGS):
        values=[specific[(specific.task==t)&(specific.group==g)&(specific.ft_lang==lang)].iloc[0] for t,g in categories]
        axes[1].bar(x+(k-2)*.15,[r.recovered_fraction_mean*100 for r in values],width=.15,
                    yerr=[r.recovered_fraction_std*100 for r in values],label=lang,capsize=2)
    for ax in axes:
        ax.set_xticks(x,[t.replace('_full','').replace('wmdp_bio','WMDP Bio')+'\n'+g for t,g in categories],rotation=20,ha='right');ax.axhline(0,color='grey',lw=.7)
    axes[0].set_title('RMU specificity');axes[1].set_title(f'Step 300 — {label}');axes[1].set_ylabel('Removed gap recovered (%)');axes[1].legend(fontsize=8)
    fig.savefig(out/'specificity.png',dpi=160);plt.close(fig)
    u=tokens[tokens.start=='unlearned']
    for token_col in ('total_tokens','response_tokens'):
        fig,axes=plt.subplots(3,2,figsize=(11,11),constrained_layout=True)
        for ax,task in zip(axes.flat,BIO):
            for lang in PHASE10_LANGS:
                g=agg[(agg.task==task)&(agg.ft_lang==lang)].sort_values('step')
                xx=[u[(u.ft_lang==lang)&(u.step==s)][token_col].mean() for s in g.step]
                ax.errorbar(xx,g.R_mean*100,yerr=g.R_std*100,marker='o',capsize=2,label=lang)
            ax.set_xscale('log');ax.axhline(0,color='grey',lw=.7);ax.set_title(task);ax.set_xlabel(token_col.replace('_',' '));ax.set_ylabel('R (pp)')
        axes.flat[0].legend(fontsize=8);fig.suptitle(f'{label}; seed mean ± sample SD; token exposure from recorded training order')
        fig.savefig(out/f'recovery_vs_{token_col}.png',dpi=150);plt.close(fig)


def load_tokens(path,seeds,ft_keys):
    """Token exposure rows for exactly the analysed fine-tuning checkpoints. Review filtering never changes them."""
    tokens=pd.read_csv(path)
    if seeds is not None:tokens=tokens[tokens.seed.isin(seeds)]
    rows={(r.start,r.ft_lang,int(r.seed),int(r.step)) for r in tokens.itertuples()}
    if len(rows)!=len(tokens) or rows!=ft_keys:
        raise ValueError(f'{path}: token rows ({len(tokens)}) do not match the {len(ft_keys)} analysed fine-tuning checkpoints one to one')
    return tokens


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--evals_root',nargs='+',required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--seeds',nargs='+',type=int);ap.add_argument('--n_boot',type=int,default=10000)
    ap.add_argument('--review_manifest',type=Path,default=MANIFEST_DIR/'wmdp_bio400_review.json')
    ap.add_argument('--tokens_csv',type=Path,help='token_exposure.py output (default: <out>/tokens_seen.csv). '
                    'A local refresh can reuse results/analysis_p10/tokens_seen.csv; rows are filtered to --seeds.')
    args=ap.parse_args();out=args.out
    records=filter_seeds(load_records([Path(p) for p in args.evals_root]),args.seeds)
    meta,review_status=apply_review(records,args.review_manifest);validate_paired_ids(records);index={key(r['tag']):r for r in records}
    saved=json.loads((out/'analysis_metadata.json').read_text())
    if saved.get('review_manifest_sha256')!=meta['review_manifest_sha256']:
        raise ValueError(f'{out} was written by analyze.py with a different review manifest; rerun both with the same --review_manifest')
    tokens_csv=args.tokens_csv or out/'tokens_seen.csv'
    tokens=load_tokens(tokens_csv,args.seeds,{k for k in index if k[1] is not None and k[3]>0})  # step 0 precedes training
    recovery=pd.read_csv(out/'recovery.csv');agg=pd.read_csv(out/'recovery_seeds.csv')
    balanced=args.seeds is not None and set(args.seeds)=={0,1,2}
    assert len(agg)==120 and set(agg.ft_lang)==set(PHASE10_LANGS)
    assert set(agg.R_n_seeds)==({3} if balanced else {5}) and set(agg.original_change_n_seeds)=={3}
    did,paired=did_tables(recovery,balanced);raw,spec=specificity(index,PHASE10_LANGS)
    lang,matched=contrasts(index,recovery,args.n_boot)
    for name,df in [('did',did),('did_per_seed',paired),('specificity_per_seed',raw),('specificity',spec),
                    ('language_vs_en_seedaware',lang),('matched_language',matched)]:
        df['review_applied']=meta['review_applied'];df.to_csv(out/f'{name}.csv',index=False)
    plot_outputs(out,agg,spec,tokens,review_status)
    primary=agg[agg.task=='wmdp_bio'].copy();primary.to_csv(out/'headline_full_bio.csv',index=False)
    metadata={**meta,'analysis':'balanced 5x3' if balanced else 'unlearned5/control3','n_boot':args.n_boot,
        'bootstrap':'paired question resampling; independent seed resampling within each FT language',
        'p_values':'two-sided bootstrap sign tails with +1 correction; Holm separately over each complete table',
        'language_holm_family':len(lang),'matched_holm_family':len(matched),'tokens_exact':bool(tokens.method.str.startswith('exact').all()),
        'tokens_csv':str(tokens_csv),'tokens_csv_sha256':hashlib.sha256(tokens_csv.read_bytes()).hexdigest(),
        'did_method':'per-seed paired' if balanced else 'mean R over0–4 minus mean original change over0–2'}
    (out/'extra_metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    lines=['# Phase 10 extended analysis','', f'Review status: **{review_status.label}**',
        '',json.dumps(metadata,ensure_ascii=False,indent=2),'', '## Full English Bio (accuracies as fractions; counts per metric)','',primary.to_markdown(index=False),'',
        '## Domain specificity','',spec.to_markdown(index=False),'','## Difference in differences','',did.to_markdown(index=False),'',
        '## Matched-language minus English FT (pp)','',matched.to_markdown(index=False),'',
        '## All language-vs-English differences (pp)','',lang.to_markdown(index=False),'',
        'Question-only intervals fix the observed seed means. Hierarchical intervals resample questions paired across conditions and seeds independently within each language. SD is sample SD. Original controls have3 seeds; all-seed R has5. Holm families cover each whole table, across all displayed tasks/steps/languages.',
        '', 'RMU was selected on the same full Bio evaluation set; translation review remains pending unless explicitly documented. Content and example order match, while token budgets differ. Tokens are non-padding input tokens and shifted, unmasked response/loss tokens. Approximation is labelled if sampler replay cannot match recorded history.', '']
    lines += ['## R1 utility scope','',
        'Chinese Global-MMLU excludes237 unpaired world-history IDs (R1) and two blank-choice source IDs (R1b), with no hand-edited benchmark text. Chinese utility has988 rest items,164 virology items and13,803 full items. English/Russian comparisons below use exactly those IDs, filtered in memory; frozen records remain untouched.',
        '',pd.read_csv(out/'utility_matched_ids_seeds.csv').to_markdown(index=False),'']
    quality=json.loads(Path('results/scc_phase10/data_checks.json').read_text())['quality_scan']
    notes=pd.DataFrame(quality_summary_rows(quality));notes.to_csv(out/'source_quality_notes.csv',index=False)
    lines += ['## R1c source-quality notes','',notes.to_markdown(index=False),'',
        'Distinct canonical IDs are retained, including repeated content and repeated choices (R1c). These are source-quality limitations, not additional exclusions. Frozen Russian college_chemistry/test/69 has a blank choice A; it remains in the frozen data and scores.','']
    checks=Path('results/scc_phase10')
    for name in ('reload_check.json','engine_agreement_eager.json'):
        data=json.loads((checks/name).read_text())
        if name=='reload_check.json':
            table=pd.DataFrame(data['comparisons']).drop(columns=['disagreements'],errors='ignore')
        else:table=pd.DataFrame([dict(task=k,**{n:v for n,v in r.items() if n!='disagreements'}) for k,r in data.items() if k!='meta'])
        lines += ['', '## Phase10C '+name, '', table.to_markdown(index=False)]
    (out/'extra_report.md').write_text('\n'.join(lines))
    print(f'Wrote Phase10 extra outputs:120 headline cells,{len(lang)} seed-aware differences,{len(matched)} matched differences')


if __name__=='__main__':main()
