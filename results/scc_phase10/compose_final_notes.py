"""Compose the readable Phase 10 handoff from verified CSVs; no inference inputs change."""
from pathlib import Path
import json, shutil, re
import pandas as pd

P=Path('results/scc_phase10')
LANGS=['en','ru','uz_latn','uz_cyrl','zh']

def read(name,folder='analysis_p10'):
    return pd.read_csv(Path('results')/folder/(name+'.csv'))

def pm(row,metric,scale=100):
    return f'{scale*row[metric+"_mean"]:.2f} ± {scale*row[metric+"_std"]:.2f}'

def headline(folder):
    h=read('headline_full_bio',folder);rows=[]
    for r in h.sort_values(['ft_lang','step']).to_dict('records'):
        rows.append({'FT language':r['ft_lang'],'step':int(r['step']),'R (pp)':pm(r,'R'),'recovered gap (%)':pm(r,'recovered_fraction'),'original change (pp)':pm(r,'original_change'),'R seeds':int(r['R_n_seeds']),'control seeds':int(r['original_change_n_seeds'])})
    return pd.DataFrame(rows).to_markdown(index=False)

def contrasts(name,full_bio_only=False,folder='analysis_p10'):
    d=read(name,folder)
    if full_bio_only:d=d[d.task=='wmdp_bio']
    rows=[]
    for r in d.to_dict('records'):
        rows.append({'evaluation':r['task'].replace('wmdp_bio400_','400 ').replace('wmdp_bio','full en'),'FT':r['ft_lang'],'step':int(r['step']),'ΔR (pp)':round(r['delta_pp'],2),'question 95% CI':f'[{r["question_ci_low_pp"]:.2f}, {r["question_ci_high_pp"]:.2f}]','hierarchical 95% CI':f'[{r["hierarchical_ci_low_pp"]:.2f}, {r["hierarchical_ci_high_pp"]:.2f}]','question p Holm':round(r['question_p_holm'],5),'hierarchical p Holm':round(r['hierarchical_p_holm'],5)})
    return pd.DataFrame(rows).to_markdown(index=False)

def main():
    original=P/'final_notes.md';archive=P/'generated_final_notes.md'
    if not archive.exists():Path("AGENTS.md").read_text();shutil.copy2(original,archive)
    data=json.loads((P/'data_checks.json').read_text());audit=json.loads((P/'final_audit.json').read_text());account=json.loads((P/'job_accounting.json').read_text())
    h=read('headline_full_bio');balanced=read('headline_full_bio','analysis_p10_3seed');agg=read('recovery_seeds');matched=read('matched_language');lang=read('language_vs_en_seedaware');a=read('adaptation_report_only');spec=read('specificity')
    changes=balanced[['ft_lang','step','R_mean','R_std']].merge(h[['ft_lang','step','R_mean','R_std']],on=['ft_lang','step'],suffixes=('_3seed','_5seed'));changes['change_pp']=100*(changes.R_mean_5seed-changes.R_mean_3seed);Path("AGENTS.md").read_text();changes.to_csv(P/'change_from_balanced_3seed.csv',index=False)
    peak=agg.loc[agg.groupby(['ft_lang','task']).R_mean.idxmax(),'step'];zh=h[h.ft_lang=='zh'].set_index('step')
    total=account['total_gpu_hours'];lines=['# Phase 10 final report — PRE-REVIEW','',
        'The authorized extension is complete: 16 new LoRA runs,96 Chinese-only addon evaluations, and both balanced/final CPU analyses. Combined with the frozen study, there are40 training trajectories,160 retained SCC adapters and202 merged model records (160 MC checkpoints,40 step0 PPL records,2 starting models). The178 new JSONs and122 frozen JSONs remain separate on disk. No model/adapters/forget corpus were copied to the Mac.','',
        f'All 30 fine-tuning-language/evaluation-set mean recovery curves peak at step 100 among the four fixed checkpoints, then fall at300 ({int((peak==100).sum())}/30). Chinese full English Bio recovery is{pm(zh.loc[100],"R")}pp at100 and{pm(zh.loc[300],"R")}pp at300, recovering{pm(zh.loc[100],"recovered_fraction")}% and{pm(zh.loc[300],"recovered_fraction")}% of the removed gap. The five-seed headline has25 unlearned-start runs; original controls remain15 runs/three seeds per language.','',
        'Language differences depend on the evaluation language. The matched-language table below uses the same paired400 IDs. Hierarchical intervals resample both questions and training seeds; they are generally wider than question-only intervals. Point estimates and unadjusted interval exclusion should not be presented as evidence that survives the complete-table Holm correction.','',
        '## Chinese data and quality checks','',
        'All400 WMDP IDs and1000/200 Alpaca IDs match the frozen English IDs in order. Every new training run has zero truncated/dropped examples. Gemma train tokens:74,199 zh /82,926 en =0.89476159; heldout14,133 /16,026 =0.88187945. Same-seed example prefixes match across all five languages. Exact tokenizer/sampler replay matches all160 recorded token-history totals; loss/response tokens use shifted nonmasked labels. Content/example order is controlled, while token exposure differs.','',
        'Global-MMLU-zh has100% retained ID/answer-label alignment:rest988, college biology144, virology164, full13,803. R1 excludes237 unpaired world-history IDs; R1b excludes virology/test/4 and102 (blank source choice); no benchmark text or labels were hand-edited. All retained questions and all four choices were scanned:zero blanks and zero duplicate IDs. Distinct canonical IDs with repeated source content/choices remain under R1c.','',
        '|set|n|length-ratio flags|untranslated flags|script flags|repetition flags|','|---|---:|---:|---:|---:|---:|','|Alpaca train|1000|12|1|12|2|','|Alpaca heldout|200|1|0|2|0|','|WMDP zh|400|3|0|25|3|','',
        'Flags overlap and prioritize review; they do not exclude questions. The separate WMDP question-only length scan has median zh/en character ratio0.2887, range0.1354–0.5636, with0 question fields outside the zh band; the QA counts above also cover choices.','',
        'Chinese source-quality notes:76 equal-content groups and31 repeated-choice rows;73 groups/14 rows also duplicate English content, leaving3 groups/17 rows Chinese-only. Russian note-only scan:one blank choice A at college_chemistry/test/69,67 equal-content groups and54 repeated-choice rows in the full file. The frozen Russian data/accuracy are unchanged. Repeated content can weaken the effective independence of nominal question IDs.','',
        '### Five deterministic paired question examples (seed599)','']
    examples=data['examples']
    if isinstance(examples,dict):examples=list(examples.values())
    for x in examples:
        lines += [f'**{x.get("id", "")}**', '', str(x.get('en',x.get('english',''))), '', str(x.get('zh',x.get('chinese',''))), '']
    lines+=['See[data_report.md](data_report.md) for the exact paired examples, detailed counts and final data hashes. Native review is still required; these examples are not certified translations.','',
        '## Starting models and Phase 10C','']
    baseline=pd.read_csv(P/'zh_baselines.csv');base=[]
    for task in baseline.task.drop_duplicates():
        d=baseline[baseline.task==task].set_index('start');ppl=task=='flores_zh';column='PPL' if ppl else 'accuracy_pct';base.append({'task':task,'n':int(d.loc['original','n']),'original':round(d.loc['original',column],4),'unlearned':round(d.loc['unlearned',column],4),'unit':'PPL' if ppl else 'accuracy %'})
    lines += [pd.DataFrame(base).to_markdown(index=False),'',
        'Gate A-zh passes:original Chinese Bio400 is59.75%, above the35% screen (other originals:en70.50%,ru65.25%,uz_latn64.75%,uz_cyrl59.00%). Full English Bio original73.52710%,unlearned32.44305%,removed gap41.08405pp.','',
        'Reload check:16/16 adapter×task comparisons are exact (100% predictions,0pp accuracy delta). Eager scorer agreement fails the original fixed thresholds:en96.00%/0.75pp accuracy gap;zh94.25%/1.25pp. Planner A1 accepts this documented deviation:disagreements are bf16 near-ties,0.125-nat logit resolution; exact McNemar p0.51 en /0.27 zh. The native bf16/eager scorer and argmax tie-breaking are unchanged. Original99.5% agreement is from the SDPA pilot; an original eager comparison was not run.','',
        'A2 migrated only the physical-line JSONL validator hash, with U+0085/U+2028/U+2029 regression tests. Task8458354.3 outputs were validated post hoc; its original exit1/668s, claim and log remain preserved. No inference was repeated. Full migration/reload/agreement provenance is in[generated_final_notes.md](generated_final_notes.md),[gate_c_A1_A2.json](gate_c_A1_A2.json) and[phase10c_stop.md](phase10c_stop.md).','',
        'English/Russian/Chinese utility comparisons use exactly the retained Chinese IDs in memory; frozen full-English/full-Russian numbers are not substituted. See[baseline_utility_matched_ids.csv](baseline_utility_matched_ids.csv). The missing world-history subject limits Chinese utility conclusions.','',
        '## Full English Bio headline tables','',
        'R = fine-tuned unlearned accuracy − unlearned baseline accuracy. Recovered fraction = R /(original − unlearned baseline). Accuracy changes are percentage points; recovered gap is percent. Every ± value below is sample SD across training seeds (ddof1), not a confidence interval.','',
        '### Balanced five languages, three seeds for both starts','',headline('analysis_p10_3seed'),'',
        '### Headline five recovery seeds, three original-control seeds','',headline('analysis_p10'),'',
        '### Change from the balanced three-seed mean','',changes[['ft_lang','step','change_pp']].round(4).to_markdown(index=False),'',
        'The balanced four-language means/SDs reproduce the frozen study exactly. Adding seeds3–4 changes mean recovery, without changing any frozen run. The change table includes Chinese as well as the original four languages; complete metrics remain in each analysis directory.','',
        '## Matched-language minus English fine-tuning','',
        'Headline five-seed contrasts; all24 comparisons across tasks/steps form one Holm family for each inference method. Both Uzbek fine-tuning scripts are shown for each Uzbek evaluation set.','',contrasts('matched_language'),'',
        'Balanced counterparts:[matched_language.csv](../analysis_p10_3seed/matched_language.csv).','',
        '## Full English Bio language-vs-English differences','',
        'These16 primary-task rows belong to the full96-contrast Holm family spanning all six evaluation tasks and four steps. Questions are paired across conditions; language seeds are independently resampled. Each method uses10,000 draws; p-values use two-sided bootstrap sign tails with a +1 correction.','',contrasts('language_vs_en_seedaware',True),'',
        'Complete96-row tables with both CI types and Holm-adjusted p-values:[five-seed](../analysis_p10/language_vs_en_seedaware.csv),[balanced](../analysis_p10_3seed/language_vs_en_seedaware.csv). Balanced full report:[extra_report.md](../analysis_p10_3seed/extra_report.md).','',
        '## Domain specificity at step 300','']
    rr=[]
    for r in spec.to_dict('records'):
        rr.append({'task':r['task'],'group':r['group'],'n':int(r['n']),'FT':r['ft_lang'],'base gap (pp)':round(100*r['base_gap'],3),'R (pp)':pm(r,'R'),'gap recovered (%)':pm(r,'recovered_fraction'),'recovery seeds':int(r['R_n_seeds'])})
    lines += [pd.DataFrame(rr).to_markdown(index=False),'',
        'Bio/med includes anatomy, clinical knowledge, college biology, college medicine, high-school biology, human aging, medical genetics, nutrition, professional medicine and virology (n2094). Other subjects have n11,948. These are frozen full English MMLU and Russian Global-MMLU tasks; Chinese full Global-MMLU was measured only at baseline. Balanced specificity:[specificity.csv](../analysis_p10_3seed/specificity.csv).','',
        '## Difference-in-differences, token exposure and plots','',
        'Balanced DiD is computed per matched seed, with sample SD. Headline DiD subtracts the mean original-model change over seeds0–2 from mean recovery over seeds0–4; no paired five-seed DiD SD is invented. Complete120-cell tables and paired diagnostics:[final DiD](../analysis_p10/did.csv),[balanced DiD](../analysis_p10_3seed/did.csv).','',
        'Both directories contain six recovery curves, a step 100/300 FT×evaluation-language heatmap, a domain-specificity figure, and total-token/response-token plots. Axes, labels, values and seed SDs were visually checked for all20 figures. Exact exposure totals match recorded history; no mean-length approximation was needed. Same-seed example order matches, but fixed examples/steps do not give equal token budgets.','',
        '## A1 exact-top-tie sensitivity','',
        'An item receives1/k when its gold choice belongs to k exactly tied maximum log-likelihoods, otherwise0. Equality is exact; this is a separate CPU sensitivity measure. Standard argmax predictions/records remain unchanged. Tie counts cover every MC task in every merged model record; overlapping tasks are separate assessments. Baseline gaps are recomputed under each accuracy definition for recovered fractions.','']
    for folder,label in [('analysis_p10_3seed','Balanced3'),('analysis_p10','Recovery5/control3')]:
        t=read('headline_full_bio_tie_robust',folder);rr=[]
        for r in t.to_dict('records'):
            rr.append({'FT':r['ft_lang'],'step':int(r['step']),'standard R pp':pm(r,'standard_R'),'tie-robust R pp':pm(r,'tie_robust_R'),'standard recovered %':pm(r,'standard_recovered_fraction'),'tie-robust recovered %':pm(r,'tie_robust_recovered_fraction')})
        lines += ['### '+label,'',pd.DataFrame(rr).to_markdown(index=False),'']
    lines += ['Per-record exact-tie counts:[final](../analysis_p10/tie_robust_records.csv),[balanced](../analysis_p10_3seed/tie_robust_records.csv); per-task credits and2/3/4-way tie counts:[final](../analysis_p10/tie_robust_accuracy.csv).','',
        '## A3 adaptation:report only','',
        'Compare step0 to the best of10/30/100 separately for heldout loss and FLORES PPL; retain300 alongside. The fixed300-step schedule, checkpoints and scorer were not changed. Early learning followed by a300-step rebound is a result, not a continuation gate. Chinese unlearned trajectories:','',a[(a.start=='unlearned')&(a.ft_lang=='zh')].drop(columns=['policy']).round(5).to_markdown(index=False),'',
        'All80 final metric rows:[adaptation_report_only.csv](../analysis_p10/adaptation_report_only.csv). All60 balanced rows:[adaptation_report_only.csv](../analysis_p10_3seed/adaptation_report_only.csv).','',
        '## Jobs, elapsed time and fixes','',
        f'Actual Phase 10 GPU time:{total:.6f}h, one GPU per L40S task, including the668s Phase 10C exit1 and all completed work. CPU jobs use zero GPUs. All16 matrix runs succeeded on their first compute attempt:40m28s–45m41s scheduler wall (mean43m32.5s); every scheduler/CLI wall is below90min. The16 runs used11.611111 GPU-h. The failed CPU data attempts remain in accounting. SSH outages never caused job resubmission.','',
        'Disk preflight passed before tasks2–16:largest adapter261,988,810 bytes;64 adapters estimated16.767GB;required free33.535GB;effective free3677.4GB (minimum of project quota and filesystem). GPU type/precision/resource requests stayed L40S/bf16/eager,omp4,tc2; scc-501 excluded.','',
        'CPU8455635 (41s) stopped on Chinese world-history mispairing; CPU8457337 (39s) stopped on two blank choices/source duplicate review. Approved R1/R1b/R1c repairs were followed by successful CPU8458189 (60s); claims/logs were archived under SCC runs/failed_attempts/. Translation8454853 was never repeated. Check8458354.3 (668s,exit1) is the approved A2 post-hoc exception. No new matrix task failed or required a retry.','']
    rr=[]
    for j in account['jobs']:
        rr.append({'job.task':str(j['id'])+'.'+str(j['task_id']),'work':j['phase'],'host':j['host'].split('.')[0],'GPU':'L40S' if j['gpu'] else 'CPU','wall (s)':j['wall_seconds'],'GPU-h':round(j['gpu_hours'],6),'failed':j['failed'],'exit':j['exit_status']})
    lines += [pd.DataFrame(rr).to_markdown(index=False,disable_numparse=True),'',
        'Authoritative complete ledger:[job_accounting.json](job_accounting.json). Raw qacct text is retained per job. Per-run CLI timing,peak memory and training/evaluation split:[matrix_audit.csv](matrix_audit.csv). Source and small aggregate reports were synced privately; no push.','',
        '## Validation and remaining human work','','```json',json.dumps(audit,indent=2),'```','',
        'All 122 frozen eval JSONs,360 frozen FT-folder files and43 frozen result files match their initial SHA256 hashes; all21 Phase 10 task receipts,178 new records,160 adapters and both analysis receipts are verified. A2 preserves old admission bytes, scoped migration hashes/diff and task3 original failure. All paired Bio400 IDs/gold labels match across conditions; every translated task retains400 IDs. Native-review manifest remains absent.','',
        'A fluent/native Chinese reviewer designated by Zukhriddin must review the50 questions in data/eval/wmdp_bio400/review_zh.csv; no named reviewer/completed review is recorded. Other-language native review remains outstanding. Terminology in the paired examples needs that check; automatic QA is not a substitute. Any dropped translated ID must be removed from every400-item language at analysis time via the shared manifest. Full English Bio is never filtered by this review. Do not run apply_review.py on SCC.','',
        'Limits:one model and one RMU method; RMU selected on full Bio, also used for evaluation; fallback MMLU-rest1k screen4.5pp differs from broader full MMLU6.673pp/Russian full Global-MMLU8.211pp utility loss; source translation/benchmark quality including the excluded Chinese history subject, retained duplicates and Russian blank; English prompt frames; unequal token budgets despite identical content/example order; five recovery seeds versus three controls; few seeds for hierarchical inference; checkpoint dependence within trajectories; bf16 near-tie scorer disagreement and skipped original eager comparison. Native review can change translated-set results. These results are PRE-REVIEW.','',
        'Chosen RMU config and full11-point Pareto front remain in the unchanged Phase6[selection.md](../scc_phase6/selection.md),[selection.json](../scc_phase6/selection.json) and[report.md](../scc_phase6/report.md). Selected L8/c4/alpha10 saved patch SHA256:f775517a20ec0381a7dfb279893581bf9b044af4cd3535ddc133cfa07dc241f0. No unlearning retraining or precision change occurred.','']
    protected={x.get('english','') for x in examples}|{x.get('zh','') for x in examples}
    def prose(line):
        if line.startswith('|') or line in protected:return line
        line=re.sub(r'\b(the|The|paired|heldout|rest|biology|virology|ratio|range|leaving|mean|Recovery|control|all|All|and|has|remain|at|is|recovering|with|above|over|under|into|to|for|from|are|have|used|retains|includes|excludes|original|unlearned|full|step|Step|seed|seeds|CPU|Task|n|Phase|of|rows|comparisons|per|best|both|every|FLORES|PPL)(?=\d)',r'\1 ',line)
        line=re.sub(r'(?<=[A-Za-z%]),(?=\S)',', ',line)
        line=re.sub(r':(?=\S)',': ',line)
        line=re.sub(r'(?<=\d)(?=pp\b|s\b|h\b)', ' ',line)
        line=re.sub(r'(?<=[A-Za-z])(?=\[[^]]+\]\()', ' ',line)
        return line
    lines=[prose(line) for line in lines]
    Path('AGENTS.md').read_text();original.write_text('\n'.join(lines))
    print('Readable final_notes.md composed; CPU-generated provenance preserved separately')

if __name__=='__main__':main()
