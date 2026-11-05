"""The authorized Phase 10 extension; the original constants/design stay unchanged."""
from pathlib import Path
from xlu.constants import LANGS, RUNS_DIR

PHASE10_LANGS = (*LANGS, "zh")


def phase10_runs() -> list[tuple[str, str, int]]:
    return ([(start, "zh", seed) for seed in range(3) for start in ("unlearned", "original")]
            + [("unlearned", lang, seed) for seed in (3, 4) for lang in PHASE10_LANGS])


def frozen_training_path(path: str | Path) -> bool:
    try:
        parts = Path(path).resolve().relative_to((RUNS_DIR / 'ft').resolve()).parts
    except ValueError:
        return False
    return (len(parts) == 3 and parts[0] in ('original', 'unlearned')
            and parts[1] in LANGS and parts[2] in ('seed0', 'seed1', 'seed2'))
