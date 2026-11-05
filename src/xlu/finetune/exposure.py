"""Replay the actual seeded training sampler without loading model weights."""
from xlu.finetune.lora import IGNORE, OrderedSampler


def token_exposure(examples, seed, steps=(10,30,100,300), batch_size=8, micro_batch_size=2):
    if not examples or batch_size % micro_batch_size:
        raise ValueError('need examples and an integral accumulation count')
    sampler=OrderedSampler(len(examples),seed)
    total=response=0; first=[]; result={}
    for step in range(1,max(steps)+1):
        for _ in range(batch_size//micro_batch_size):
            for i in sampler.take(micro_batch_size):
                e=examples[i];total+=len(e['input_ids'])
                response+=sum(x!=IGNORE for x in e['labels'][1:])
                if len(first)<32:first.append(e['id'])
        if step in steps:result[step]={'total_tokens':total,'response_tokens':response,'examples_seen':step*batch_size}
    return result,first
