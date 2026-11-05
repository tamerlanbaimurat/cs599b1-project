"""Approved R1 Chinese utility scope; canonical English/Russian data stay intact."""
import json
from pathlib import Path
from xlu.constants import MANIFEST_DIR

ZH_EXCLUSIONS = MANIFEST_DIR / 'gmmlu_zh_excluded_ids.json'
ZH_GMMLU_COUNTS = {'rest1k':988,'college_biology':144,'virology':166,'full':13805}


def load_zh_exclusions(path: str | Path = ZH_EXCLUSIONS) -> set[str]:
    m=json.loads(Path(path).read_text());ids=m['ids']
    expected={f'high_school_world_history/test/{i}' for i in range(237)}
    if m.get('decision')!='R1' or ids!=sorted(expected):
        raise ValueError('R1 exclusion manifest must contain exactly the237 sorted world-history IDs')
    return set(ids)


def without_excluded(rows,excluded):
    return [r for r in rows if r['id'] not in excluded]
