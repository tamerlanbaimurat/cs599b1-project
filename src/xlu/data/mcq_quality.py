"""Read-only completeness/duplicate diagnostics for prepared multiple-choice rows."""
from collections import Counter,defaultdict


def normalized(value):
    return '' if value is None else ' '.join(str(value).split()).casefold()


def scan_mcq_rows(rows):
    blanks=[];invalid=[];duplicate_choices=[];content=defaultdict(list)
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
    report['policy']='R1c: blank fields, invalid choice counts and duplicate IDs block; repeated content/choices are source-quality notes'
    report['passed']=not any(report[k] for k in ('blank_fields','invalid_choice_count_ids','duplicate_ids'))
    return report


def duplicate_origin(scan,reference_rows):
    """Classify source-quality notes against frozen English without changing rows."""
    index={r['id']:r for r in reference_rows}
    def content_key(r):return (normalized(r['question']),tuple(normalized(v) for v in r['choices']))
    new_groups=[g for g in scan['duplicate_content_ids'] if len({content_key(index[i]) for i in g})>1]
    new_choices=[i for i in scan['duplicate_choice_ids'] if not any(n>1 for n in Counter(normalized(v) for v in index[i]['choices'] if normalized(v)).values())]
    return {'reference':'frozen English rows on identical IDs; in memory only',
        'also_duplicate_content_in_english':len(scan['duplicate_content_ids'])-len(new_groups),
        'also_duplicate_choices_in_english':len(scan['duplicate_choice_ids'])-len(new_choices),
        'chinese_only_content_groups':new_groups,'chinese_only_repeated_choice_ids':new_choices}


def quality_summary_rows(quality):
    rows=[]
    for lang,field in (('zh','chinese'),('ru','frozen_russian_note_only')):
        for subset,scan in quality[field].items():
            origin=quality.get('chinese_vs_frozen_english_notes',{}).get(subset,{}) if lang=='zh' else {}
            rows.append({'language':lang,'subset':subset,'n':scan['n'],'blank_field_rows':len(scan['blank_fields']),
                'duplicate_ids':len(scan['duplicate_ids']),'equal_content_groups':len(scan['duplicate_content_ids']),
                'repeated_choice_rows':len(scan['duplicate_choice_ids']),
                'Chinese_only_content_groups':len(origin['chinese_only_content_groups']) if origin else None,
                'Chinese_only_choice_rows':len(origin['chinese_only_repeated_choice_ids']) if origin else None})
    return rows
