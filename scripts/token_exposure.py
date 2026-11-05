#!/usr/bin/env python
"""CPU-only reconstruction of total and loss-token exposure for completed study runs."""
import _path  # noqa: F401
import argparse,json
from pathlib import Path
import pandas as pd
from xlu.constants import DATA_DIR,LANGS,MAIN_MODEL,RUNS_DIR
from xlu.phase10 import PHASE10_LANGS,phase10_runs
from xlu.finetune.lora import build_sft_examples
from xlu.finetune.exposure import token_exposure
from xlu.modeling import load_tokenizer
from xlu.io import read_jsonl


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',required=True);ap.add_argument('--seeds',nargs='+',type=int)
    args=ap.parse_args();tok=load_tokenizer(MAIN_MODEL)
    examples={};stats={}
    for lang in PHASE10_LANGS:
        examples[lang],stats[lang]=build_sft_examples(tok,read_jsonl(DATA_DIR/'alpaca'/lang/'train.jsonl'),1024)
    plan=[(s,l,k) for k in range(3) for s in ('unlearned','original') for l in LANGS]+phase10_runs()
    rows=[]
    for start,lang,seed in plan:
        if args.seeds is not None and seed not in args.seeds:continue
        summary=json.loads((RUNS_DIR/'ft'/start/lang/f'seed{seed}'/'train_summary.json').read_text())
        cfg=summary['config'];assert cfg['batch_size']==8 and cfg['micro_batch_size']==2 and cfg['max_len']==1024
        assert stats[lang]['n_examples']==stats[lang]['n_rows']==1000 and stats[lang]['n_truncated']==0
        counts,first=token_exposure(examples[lang],seed)
        history={x['step']:x['tokens_seen'] for x in summary['history']}
        exact=first==summary['first_example_ids'] and all(counts[k]['total_tokens']==history[k] for k in counts)
        for step,c in counts.items():
            if not exact:
                c={'total_tokens':step*8*sum(len(e['input_ids']) for e in examples[lang])/len(examples[lang]),
                   'response_tokens':step*8*sum(sum(x!=-100 for x in e['labels'][1:]) for e in examples[lang])/len(examples[lang]),
                   'examples_seen':step*8}
            rows.append(dict(start=start,ft_lang=lang,seed=seed,step=step,**c,
                observed_history_total_tokens=history[step],method='exact OrderedSampler/tokenizer, history+prefix verified' if exact else 'approximation: steps*8*mean example tokens; replay mismatch'))
    out=Path(args.out);out.parent.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(out,index=False)
    print(f'{len(rows)} exposure rows; exact={all(r["method"].startswith("exact") for r in rows)}')


if __name__=='__main__':main()
