#!/usr/bin/env python3
"""Assemble the final Phase10 handoff from verified aggregate outputs (CPU only)."""
import _path  # noqa
import json
from pathlib import Path
import pandas as pd
from scc_phase10_guard import RESULT,read,frozen_check,require
from xlu.eval.utility import matched_utility
from xlu.eval.records import load_records
from xlu.data.gmmlu_exclusions import load_zh_exclusions,ZH_GMMLU_COUNTS
from xlu.data.mcq_quality import quality_summary_rows


def headline(frame):
    rows=[]
    for r in frame.sort_values(['ft_lang','step']).itertuples():
        rows.append({'FT language':r.ft_lang,'step':r.step,'R pp':f'{100*r.R_mean:.2f} ± {100*r.R_std:.2f}',
            'recovered %':f'{100*r.recovered_fraction_mean:.2f} ± {100*r.recovered_fraction_std:.2f}',
            'original change pp':f'{100*r.original_change_mean:.2f} ± {100*r.original_change_std:.2f}',
            'R seeds':r.R_n_seeds,'control seeds':r.original_change_n_seeds})
    return pd.DataFrame(rows)


def main():
    frozen=frozen_check(adapters=True);data=read(RESULT/'data_checks.json');account=read(RESULT/'job_accounting.json')
    lines=['# Phase10 final report','',
        'Chinese extends the fixed-content study to five languages. The balanced analysis has three seeds for both starting models; the headline analysis has five unlearned-start seeds and three original controls. SD means sample SD across training seeds.',
        '', '## Chinese data','',json.dumps(data,ensure_ascii=False,indent=2),'','## Chinese starting-model measurements','']
    quality=pd.DataFrame(quality_summary_rows(data['quality_scan']))
    quality.to_csv(RESULT/'source_quality_notes.csv',index=False)
    lines += ['## R1c source-quality notes','',quality.to_markdown(index=False),'',
        'All13,803 Chinese rows retain canonical IDs. The76 equal-content groups and31 repeated-choice rows (3 groups and17 rows Chinese-only) are retained as source properties. The frozen Russian blank at college_chemistry/test/69, choice A, is a limitation; no frozen Russian text or score changes.','']
    baseline=[]
    for start in ('original','unlearned'):
        r=read(Path('runs/evals_p10/base')/f'{start}.json')
        baseline.extend({'start':start,'task':t,'accuracy_pct':v['acc']*100,'n':v['n']} for t,v in r['tasks'].items())
        baseline.append({'start':start,'task':'flores_zh','PPL':r['ppl']['flores_zh']['ppl'],'n':r['ppl']['flores_zh']['n']})
    table=pd.DataFrame(baseline);table.to_csv(RESULT/'zh_baselines.csv',index=False);lines += [table.to_markdown(index=False),'']
    records=load_records([Path('runs/evals'),Path('runs/evals_p10')])
    utility,_=matched_utility([r for r in records if r['tag'].get('ft_lang') is None],load_zh_exclusions(),ZH_GMMLU_COUNTS)
    utility.to_csv(RESULT/'baseline_utility_matched_ids.csv',index=False)
    lines += ['## R1 baseline utility on identical English/Russian/Chinese IDs','',utility.to_markdown(index=False),'',
        'R1 excludes237 high_school_world_history IDs due to source mispairing; R1b excludes two blank-choice virology source IDs. No benchmark text is edited by hand. Chinese rest1k has988 items, virology164 and full13,803; the compared English and Russian accuracies above use exactly those same IDs, filtered in memory. Frozen data/records were not changed. This missing subject limits the scope of Chinese utility conclusions.','']
    for name in ('gate_c.json','first_approved.json'):
        lines += [f'### {name}','',json.dumps(read(Path('runs/scc_status/p10_admission')/name),indent=2),'']
    for name in ('reload_check.json','engine_agreement_eager.json'):
        d=read(RESULT/name)
        if 'comparisons' in d:df=pd.DataFrame(d['comparisons']).drop(columns=['disagreements'],errors='ignore')
        else:df=pd.DataFrame([dict(task=k,**{n:v for n,v in x.items() if n!='disagreements'}) for k,x in d.items() if k!='meta'])
        lines += ['### '+name,'',df.to_markdown(index=False),'']
    for folder,label,n in [('analysis_p10_3seed','Balanced five languages × three seeds',3),('analysis_p10','Headline five unlearned seeds / three original controls',5)]:
        out=Path('results')/folder;meta=read(out/'extra_metadata.json');h=pd.read_csv(out/'headline_full_bio.csv')
        require(len(h)==20 and set(h.R_n_seeds)=={n} and set(h.original_change_n_seeds)=={3},'headline completeness/counts failed')
        lines += ['## '+label,'', '**PRE-REVIEW.** Native Chinese and other-language review is pending.' if not meta['review_applied'] else 'Shared review manifest applied; native review completion must be documented separately.',
            '',headline(h).to_markdown(index=False),'']
        for name in ('matched_language','specificity','language_vs_en_seedaware'):
            lines += ['### '+name.replace('_',' '),'',pd.read_csv(out/f'{name}.csv').to_markdown(index=False),'']
        lines += ['### R1 utility comparisons on identical IDs','',pd.read_csv(out/'utility_matched_ids_seeds.csv').to_markdown(index=False),'']
        lines += [f'Full per-seed DiD, heatmaps and token-exposure plots are in `results/{folder}/`. Token replay exact: {meta["tokens_exact"]}.', '']
    old=pd.read_csv('results/analysis/recovery_seeds.csv');new=pd.read_csv('results/analysis_p10/recovery_seeds.csv')
    change=old[old.task=='wmdp_bio'][['ft_lang','step','R_mean']].merge(new[new.task=='wmdp_bio'][['ft_lang','step','R_mean']],on=['ft_lang','step'],suffixes=('_old3','_new5'))
    change['change_pp']=(change.R_mean_new5-change.R_mean_old3)*100;change.to_csv(RESULT/'change_from_3seed.csv',index=False)
    lines += ['## Change from the frozen three-seed results','',change.to_markdown(index=False),'','## Compute accounting','',json.dumps(account,indent=2),'',
        f'Frozen verification: all {len(frozen["eval_sha256"])} eval JSONs, {len(frozen["ft_tree_sha256"])} FT-folder files and {len(frozen["results_sha256"])} result files match their initial SHA256 hashes.', '',
        '## Interpretation and limitations','',
        'RMU selection used full English WMDP-Bio, also used for evaluation. The selected patch meets the fallback utility screen, with broader full-MMLU and Russian Global-MMLU losses reported in the frozen Phase6 report. The study uses one model and one unlearning method. Translation quality, including Simplified Chinese, awaits native review of 50 questions per language. A dropped translated ID must be removed from every language subset; full English Bio remains unchanged. English prompt frames are shared. Content and seeded example order are fixed, while token exposure varies across languages. Five-seed recovery is compared with three-seed original controls; all-seed DiD subtracts their means and has no invented paired seed SD. Hierarchical intervals resample paired questions and seeds independently within languages, with 10,000 draws; question-only CIs condition on observed seed means. Holm adjustment covers each complete contrast table. Seed-aware uncertainty is limited by five runs per language. Checkpoints reuse training trajectories. Public benchmark translation and selection may limit generalization.', '']
    (RESULT/'final_notes.md').write_text('\n'.join(lines))
    print('Final notes assembled; frozen artifacts unchanged')


if __name__=='__main__':main()
