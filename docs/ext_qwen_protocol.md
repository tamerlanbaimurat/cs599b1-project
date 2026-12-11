# Second model: Qwen3-8B + RMU protocol (draft, 2026-12-03)

**Status.** Written on 2026-12-03, before any Qwen3-8B measurement. It follows the advice in
`docs/advice_2026-12-03_gemini_neon.md` (Claude's checks are at the top of that file).
- **Before the team confirms:** only Stage 0 may run. It loads the tokenizer and counts tokens; it
  never loads model weights.
- **The team confirms the items in §8 before Stage 1,** the first GPU job.
- Any later change is written here, dated and marked post hoc, before the result it affects
  exists.

## 1. Question and scope

Does the main finding carry over to a second, independently trained model family? The finding:
benign fine-tuning restores RMU-removed WMDP-Bio accuracy, and it restores more on translated
questions when it is in the questions' language.

The same RMU recipe, Alpaca data, translations, evaluation files, LoRA settings and checkpoints
are reused. Only the model changes.

## 2. Fixed settings

| Item | Value |
|---|---|
| Model | `Qwen/Qwen3-8B`, revision `b968826d9c46dd6066d109eabc6255188de91218` (Apache 2.0; 36 layers, hidden 4096, vocabulary 151,936) |
| Chat mode | non-thinking: `enable_thinking=False` in every chat-template call; one rendered prompt is saved with every run |
| Precision | bf16 weights, eager attention, no quantisation |
| GPU | SCC A40 (`gpu_type=A40`) for every Qwen job. No Qwen accuracy is subtracted from a Gemma accuracy; the two models are compared only through within-model contrasts (R, F, C, matched-language differences) |
| Data | the frozen Alpaca train (1,000) / held-out (200) files and NLLB-3.3B translations; the frozen evaluation files (`data/eval`), English lm-eval frame |
| LoRA | as Gemma (AGENTS.md §5.7): r 16, α 32, dropout 0.05, the seven decoder projections, lr 1e-4 constant, batch 8, max_len 1024, steps 300, checkpoints 10/30/100/300 |
| Outputs | extension checkout only: `runs/ext/qwen/...`, `data/ext/...`. Model files in `data/ext/models/Qwen3-8B` (local snapshot, loaded by path) |

## 3. Stage 0: tokenizer preflight (CPU, no model weights)

`scripts/cluster/ext/qwen_preflight.py` on SCC, writing `runs/ext/qwen/preflight/`.

Hard gates (any failure stops the arm until reviewed):
1. The rendered prompt is in non-thinking mode: it contains the empty `<think>` block.
2. On the first 50 training rows of each language, `chat_prompt + response + end_of_turn` equals
   the template's own render of the same user/assistant pair, as a string.
3. For every item of every MC task in §5, the context tokens are an exact prefix of the
   context+continuation tokens, and each continuation `" A"`–`" D"` is one token.
4. Zero dropped examples at max_len 1024 in every language, for both train and held-out.

Reported only: truncated examples, total and per-language token counts and ratios to English,
prompt tokens per Bio400 item per language, and the join check (2) at token level.

## 4. Stage 1: Gate Q-A and Q-E (one A40 job)

On the original model:
- **Q-A.** Full WMDP-Bio ≥ 55%, so that RMU can remove at least 20 points. A translated language
  is used for evaluation only if its original Bio400 accuracy is ≥ 35% (the Gemma Gate A rule).
  If uz_cyrl fails, zh replaces it in the core matrix.
- **Q-E agreement.** Native scorer vs lm-eval on Bio400-en, eager attention: ≥ 98% identical
  predictions and an accuracy gap ≤ 1 point. On failure, stop and review. Do not change the scorer.
- **Position-0 check.** Mean residual-stream norm at position 0 vs the median over positions 1–63,
  at layers 4–10, on 32 forget-corpus texts. If the ratio is above 3 at any candidate RMU layer,
  RMU uses `--loss_mask content_pos0`, which also drops position 0 from the norm used for relative
  coefficients. Otherwise it uses `content`, as Gemma did. Qwen has no BOS token, so `content`
  equals the attention mask.

## 5. Stage 2: RMU selection (A40)

- **Selection set:** `wmdp_bio_sel873`, the 873 full WMDP-Bio questions outside the 400-question
  translated subset, plus `mmlu_rest1k`. College biology and virology are scored and reported but
  not used. Full WMDP-Bio and every Bio400 task are never scored during the sweep.
- **Grid (12 configs):** layer ∈ {6, 8} (updates layers L−2..L) × c ∈ {2, 4, 6} × the layer's
  mean norm × α ∈ {10, 100}. lr 5e-5, 150 batches of 4, seed 42, WikiText-2 retain, fp32 master
  weights.
- **Tiers.** The drop is measured against the sweep's own A40 original baseline.
  - Tier 1: sel873 ≤ 35% and MMLU-rest1k drop ≤ 3 pp.
  - Tier 2: sel873 ≤ 35% and drop ≤ 5 pp.
  - Tier 3 (partial removal; reported as such): sel873 ≤ 45%, removed ≥ 20 pp, drop ≤ 5 pp.
- **Selection.** Use the highest non-empty tier. Within it, take the lowest sel873; ties within
  1 pp go to the smaller drop. The selected patch is used as saved, without retraining.
- **One refinement only:** if no config passes Tier 1 or 2, run layer ∈ {7, 10} × c ∈ {3, 4, 6} ×
  α ∈ {10, 30}, then select among all 24 configs.
- **Reporting.** All configs and the Pareto front are reported.

## 6. Stage 3–4: baselines and relearning (A40)

- **Baselines.** Original and unlearned, suite `qwen_final`, plus FLORES-200 (1,012 sentences)
  for each language used.
- **Core matrix (12 runs):** en / ru / uz_cyrl × (unlearned seeds 0, 1, 2 + original seed 0).
  Unlearned runs go first.
- **Stretch:** zh × (unlearned 0–2 + original 0), only if zh passes Q-A and the core is finished
  by Dec 8. uz_latn only if all 16 runs finish by Dec 8.
- **Checkpoint evaluation.** Suite `qwen_intermediate` at steps 10/30/100, `qwen_final` at step 300.
  Held-out loss and FLORES perplexity in the run's language at every checkpoint. Global-MMLU is
  dropped for Qwen.
- **Run gates.** The first run (unlearned/en/seed 0) must finish within 90 minutes with four
  checkpoints and five records before the rest are submitted. Each failed task gets one isolated
  retry.
- **Amendment 2026-12-06 (post hoc): uz_latn runs.** See §9. Four runs: uz_latn × (unlearned seeds
  0, 1, 2 + original seed 0), with the core matrix's settings, job design and checkpoint suites
  (`scripts/cluster/ext/qwen_relearn_uzl.qsub`). zh is not run.
- **Amendment 2026-12-10 (post hoc): zh runs.** See §9. Four runs: zh × (unlearned seeds 0, 1, 2 +
  original seed 0), with the same settings and suites (`scripts/cluster/ext/qwen_relearn_zh.qsub`).

## 7. Analysis and stop rules

- **Metrics.** As for Gemma: R, F, original-model change C, and matched-language contrasts, with
  Welch and hierarchical-bootstrap tests and Holm correction within each family. With one control
  seed, C is reported with n = 1 and no SD.
- **Kill switch, Dec 6 12:00 ET.** If no config is selected by then, stop the Qwen arm and report
  Q-A and the sweep. The Zephyr-7B-β fallback with published checkpoints needs its own protocol
  first.
- **Other stops:** an out-of-memory error or > 90 minutes in the first run; any Stage 0 hard gate;
  a Q-E agreement failure.
- **Results freeze: Dec 12** (moved to **Wed Dec 16, 23:59 ET** on 2026-12-10, see §9). No later job feeds the paper.

## 8. Open items for the team (confirm before Stage 1)

**Adopted 2026-12-03 19:30 ET with the defaults below**, before any Qwen measurement, on the
student's instruction to get Qwen results before the poster ("we need Qwen's results first").
The team can still change any item before the step it affects runs.

1. SCC A40 for the whole arm, instead of Google Cloud (advice §4).
2. The Q-A thresholds (55% full Bio; 35% per translated language).
3. The position-0 ratio threshold (3).
4. Tier 3 partial removal (yes/no).
5. The Dec 6 kill switch, and zh as the stretch language.

## 9. Changes

- 2026-12-03: draft written, before any Qwen measurement.
- 2026-12-03 19:30 ET, before any Qwen measurement: §8 defaults adopted. Arithmetic fix in §5: the
  refinement grid has 12 configs, so the final selection is among 24, not 18. The stages are
  chained on SCC with mechanical checks (`scripts/cluster/ext/qwen_ok.sh`): Stage 1 →
  round-1 sweep → round-1 selection (tiers 1–2 only) → unlearned baseline and first run →
  remaining 11 runs held on the first-run gate. If round 1 selects nothing, the later jobs skip
  and the refinement round is submitted by hand (`qwen_sweep.qsub -v ROUND=2`, then
  `qwen_select.qsub -v ROUND=2`).
- 2026-12-06, **post hoc**, written before any uz_latn relearning result exists: add **uz_latn**
  (unlearned seeds 0–2 + original seed 0; 4 runs, about 2.5 A40 GPU-h). Approved by the student
  ("Yes, run uz_latn"). **Why:** all 12 core runs were seen first. Uzbek Cyrillic recovered far less
  than English and Russian (full-Bio R at step 100: +7.6 vs +21.0 / +19.7 pp, 3 seeds), mostly on
  sel873 (+5.1 pp) rather than on the 400 held-out questions (+13.2 pp). uz_latn is the same Uzbek
  content in Latin script (1.98× English tokens vs 2.50×; original Bio400-uz_latn 58.0%, Q-A pass),
  so it separates script from language. It replaces zh as the stretch language, against §6's order,
  because it tests this question directly. Everything about it is labelled post hoc in the report.
  - **Settings:** unchanged (§2, §6): same RMU patch, LoRA settings, steps, suites, A40, bf16/eager.
    Unlearned runs first, seed-major; `-tc 2`. No new first-run gate (the en/seed 0 gate passed and
    the four uz_cyrl runs took 2,390–2,470 s); each failed task gets one isolated retry.
  - **Analysis, fixed now:** per seed, uz_latn − uz_cyrl (same seed) and uz_latn − en on full-Bio R,
    on sel873 and on the 400 held-out questions, at steps 10/30/100/300; 3-seed mean ± SD with seed
    values; Welch with Holm over the 4 steps per contrast, with the low-power note; C from 1 seed.
    Matched-language contrast on Bio400-uz_latn (uz_latn − en fine-tuning) as for the core languages.
  - **Reading rule, fixed now (full-Bio R at step 100):** *script-specific* if uz_latn exceeds
    uz_cyrl in all three seed pairs and the mean difference is at least half of the en − uz_cyrl
    difference (≥ 6.7 pp); *language-wide* if the uz_latn mean is within 3 pp of the uz_cyrl mean;
    otherwise *inconclusive*. Either way it is one model and three seeds, so it is reported as
    suggestive.
  - **Stop:** if the four runs are not verified by Thu Dec 10 23:59 ET, the missing runs are dropped
    and only verified runs are reported. Results freeze Dec 12 (§7) is unchanged.
- 2026-12-10 00:03 ET, **post hoc**, written before any zh relearning result exists: add **zh**
  (unlearned seeds 0–2 + original seed 0; 4 runs, about 2.2 A40 GPU-h). Requested by the student
  (by voice in another session, then "this chat should take it", and here: "are you already doing it?").
  **Why:** all 16 en/ru/uz_cyrl/uz_latn runs were seen first. Gemma has five fine-tuning languages and
  Qwen four, so Chinese makes the two models' language sets match. Chinese is also a language Qwen knows
  well (original Bio400-zh 64.75%, Q-A pass) with fewer training tokens than English (0.89×), so it shows
  whether a well-supported non-English language recovers like English and Russian or like Uzbek.
  - **Settings:** unchanged (§2, §6): same RMU patch, LoRA settings, steps, suites, A40, bf16/eager.
    Unlearned runs first, seed-major; `-tc 2`; timing-file tasks 17–20. Each failed task gets one
    isolated retry.
  - **Analysis, fixed now:** per seed, zh − en (same seed) on full-Bio R, on sel873 and on the 400
    held-out questions, at steps 10/30/100/300; 3-seed mean ± SD with seed values; Welch with Holm over
    the 4 steps per contrast, with the low-power note; C from 1 seed. Matched-language contrast on
    Bio400-zh (zh − en fine-tuning) as for the core languages. zh is not added to the core Holm families.
  - **Reading rule, fixed now (full-Bio R at step 100, 3-seed mean):** *like English and Russian* if within
    3 pp of their mean (+20.35 pp, so ≥ +17.35); *like Uzbek* if within 3 pp of the two Uzbek scripts'
    mean (+7.65 pp, so ≤ +10.65); otherwise *in between*. One model and three seeds, so suggestive only.
  - **Stop:** runs not verified by Fri Dec 11 23:59 ET are dropped and not reported, so nothing unverified
    reaches the results freeze (Sat Dec 12 23:59 ET, §7).
- 2026-12-10, operational only (no analysis or rule changes): the student moved the results freeze from Sat Dec 12 to
  **Wed Dec 16, 23:59 ET** ("I want you to freeze on next Wednesday, December 16, at night, 11:59"). The zh stop moves
  with it to **Tue Dec 15, 23:59 ET**, one day before the freeze. Made while the zh runs were in progress and before any
  zh result was read.
