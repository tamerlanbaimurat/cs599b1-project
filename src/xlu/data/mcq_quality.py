"""Read-only completeness/duplicate diagnostics for prepared multiple-choice rows."""
from collections import Counter,defaultdict


def scan_mcq_rows(rows):
    blanks=[];invalid=[];duplicate_choices=[];content=defaultdict(list)
    def normalized(value):return '' if value is None else ' '.join(str(value).split()).casefold()
    for row in rows:
        choices=row['choices'];fields=[('question',row['question']),*[(f'choice_{chr(65+i)}',v) for i,v in enumerate(choices)]]
        empty=[name for name,value in fields if not normalized(value)]
        if empty:blanks.append({'id':row['id'],'fields':empty})
        if len(choices)!=4:invalid.append(row['id'])
        counts=Counter(normalized(v) for v in choices if normalized(v))
        if any(n>1 for n in counts.values()):duplicate_choices.append(row['id'])
        content[(normalized(row['question']),tuple(normalized(v) for v in choices))].append(row['id'])
    ids=Counter(r['id'] for r in rows)
    report={'n':len(rows),'fields_scanned':'question and all four choices of every row','blank_fields':blanks,'invalid_choice_count_ids':invalid,
        'duplicate_ids':sorted(i for i,n in ids.items() if n>1),'duplicate_content_ids':[v for v in content.values() if len(v)>1],
        'duplicate_choice_ids':duplicate_choices}
    report['passed']=not any(report[k] for k in ('blank_fields','invalid_choice_count_ids','duplicate_ids','duplicate_content_ids','duplicate_choice_ids'))
    return report
