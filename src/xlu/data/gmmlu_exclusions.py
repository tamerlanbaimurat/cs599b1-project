"""Approved R1 Chinese utility scope; canonical English/Russian data stay intact."""
import json
from pathlib import Path
from xlu.constants import MANIFEST_DIR

ZH_EXCLUSIONS = MANIFEST_DIR / 'gmmlu_zh_excluded_ids.json'
ZH_GMMLU_COUNTS = {'rest1k':988,'college_biology':144,'virology':164,'full':13803}


def load_zh_exclusions(path: str | Path = ZH_EXCLUSIONS) -> set[str]:
    m=json.loads(Path(path).read_text());ids=m['ids']
    history={f'high_school_world_history/test/{i}' for i in range(237)}
    blanks={'virology/test/4','virology/test/102'};expected=history|blanks
    groups={g['decision']:g for g in m.get('groups',[])}
    if (m.get('decision')!='R1+R1b' or ids!=sorted(expected) or set(groups)!= {'R1','R1b'}
            or set(groups['R1']['ids'])!=history or set(groups['R1b']['ids'])!=blanks
            or groups['R1b']['reason']!='blank choice in source'):
        raise ValueError('R1/R1b manifest must contain exactly237 world-history IDs and two separately grouped blank-choice IDs')
    return set(ids)


def without_excluded(rows,excluded):
    return [r for r in rows if r['id'] not in excluded]
