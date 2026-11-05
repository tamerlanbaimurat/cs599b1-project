"""Seed-aware paired-question inference and domain-specific recovery for Phase 10."""
from __future__ import annotations

import math
import numpy as np

BIO_MED_SUBJECTS = frozenset(('anatomy','clinical_knowledge','college_biology','college_medicine',
    'high_school_biology','human_aging','medical_genetics','nutrition','professional_medicine','virology'))


def holm_adjust(values: list[float]) -> list[float]:
    p = np.asarray(values, dtype=float)
    if np.any(~np.isfinite(p)) or np.any((p < 0) | (p > 1)):
        raise ValueError('Holm adjustment requires finite p-values in [0,1]')
    order = np.argsort(p, kind='stable')
    adjusted = np.empty(len(p)); current = 0.
    for rank, i in enumerate(order):
        current = max(current, min(1., (len(p)-rank)*p[i]))
        adjusted[i] = current
    return adjusted.tolist()


def bootstrap_difference(a, b, *, hierarchical: bool, n_boot: int = 10_000,
                         seed: int = 0, batch_size: int = 64) -> dict:
    """Pair question draws; independently resample training seeds in each language.

    Inputs are [training seed, question]. Question-only inference fixes seed means.
    P-values invert bootstrap sign tails, with a +1 finite-resampling correction.
    """
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if (a.ndim != 2 or b.ndim != 2 or not a.shape[0] or not b.shape[0]
            or not a.shape[1] or a.shape[1] != b.shape[1]
            or not np.isfinite(a).all() or not np.isfinite(b).all() or n_boot < 1):
        raise ValueError('need nonempty finite seed-by-question arrays with matched questions')
    rng = np.random.default_rng(seed); n = a.shape[1]; samples = np.empty(n_boot)
    mean_a, mean_b = a.mean(0), b.mean(0)
    for start in range(0, n_boot, batch_size):
        k = min(batch_size, n_boot-start)
        if hierarchical:
            wa = rng.multinomial(a.shape[0], np.full(a.shape[0], 1/a.shape[0]), size=k)/a.shape[0]
            wb = rng.multinomial(b.shape[0], np.full(b.shape[0], 1/b.shape[0]), size=k)/b.shape[0]
            differences = wa @ a - wb @ b
        else:
            differences = np.broadcast_to(mean_a-mean_b, (k,n))
        idx = rng.integers(0,n,size=(k,n))
        samples[start:start+k] = np.take_along_axis(differences,idx,axis=1).mean(1)
    lo,hi = np.quantile(samples,[.025,.975])
    p = min(1., 2*min((np.count_nonzero(samples <= 0)+1)/(n_boot+1),
                     (np.count_nonzero(samples >= 0)+1)/(n_boot+1)))
    return {'difference':float(a.mean()-b.mean()),'ci_low':float(lo),'ci_high':float(hi),
            'p_two_sided':p,'n_questions':n,'a_n_seeds':a.shape[0],'b_n_seeds':b.shape[0],
            'n_boot':n_boot,'hierarchical':hierarchical}


def paired_did(recovery_by_seed: dict, original_by_seed: dict, *, balanced: bool) -> dict:
    if not recovery_by_seed or not original_by_seed:
        raise ValueError('DiD requires both recovery and original-model changes')
    if balanced and set(recovery_by_seed) != set(original_by_seed):
        raise ValueError('balanced DiD requires matched seeds')
    r = np.asarray(list(recovery_by_seed.values()),dtype=float)
    o = np.asarray(list(original_by_seed.values()),dtype=float)
    result = {'did':float(r.mean()-o.mean()),'R_n_seeds':len(r),'original_change_n_seeds':len(o),
              'method':'paired per seed' if balanced else 'mean R over available seeds minus mean original change over controls'}
    if balanced:
        differences = [recovery_by_seed[s]-original_by_seed[s] for s in sorted(recovery_by_seed)]
        result['did_seed_std'] = float(np.std(differences,ddof=1)) if len(differences)>1 else 0.
    else:
        result['did_seed_std'] = math.nan  # no invented paired SD for 5 vs 3 seeds
    return result


def subject_group(item_id: str) -> str:
    return 'bio_med' if item_id.split('/')[0] in BIO_MED_SUBJECTS else 'other'
