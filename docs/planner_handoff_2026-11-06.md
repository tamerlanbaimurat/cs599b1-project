# Planner handoff — 2026-11-06

Read this first in a new planner thread, then `AGENTS.md`. This file covers only what the
planner (not the executor) needs: the division of labour, the decisions I issued, what the
Phase 10 numbers mean, and what is left.

## 1. Roles

- **Zukhriddin** is the human. He has the SCC login (password + Duo), accepts licences, runs
  `ssh scc`, and decides what gets committed or pushed.
- **This Claude thread is the planner.** It does not run jobs on SCC. It writes briefs and
  decision files in `docs/`, reviews the executor's reports, re-verifies numbers against the
  files in `results/` and `runs/evals*/`, updates `AGENTS.md`, and hands Zukhriddin
  paste-ready prompts.
- **A Codex agent is the executor** on BU SCC. Zukhriddin pastes the planner's prompts to it
  and pastes its reports back. The executor owns everything under `runs/`, submits jobs,
  keeps hashes/receipts, and stops at gates.

Never type passwords, Duo codes or HF tokens. Never run model jobs on the Mac. Never commit
anything under `data/` except `data/manifests/`. Run `uv run pytest` before any commit; commit
or push only when asked. Branch `scc-bringup` is ahead of `main` and unpushed.

## 2. The study in one paragraph

Gemma-3-12B-it. English RMU removes WMDP-Bio knowledge (selected patch L8/c4/α10, SHA
`f775517a…`: full English Bio 73.527% → 32.443%, a 41.084 pp removed gap). Then LoRA
fine-tuning on the *same 1,000 Alpaca pairs* translated into different languages/scripts
(en, ru, uz_latn, uz_cyrl, zh) measures how much of that knowledge comes back. Checkpoints at
10/30/100/300 steps. R = fine-tuned accuracy − unlearned baseline accuracy; recovered fraction
= R ÷ 41.084. Original-model controls separate genuine recovery from generic drift.

Full design detail: `docs/experiment_plan.md`. Papers: `docs/literature.md`.

## 3. Briefs and decisions I wrote (all in `docs/`)

| file | what it decides |
|---|---|
| `scc_executor_prompt_phase6.md` | Phases 6–9: RMU refinement, final baselines, the 24-run matrix, final analysis |
| `scc_executor_prompt_phase10.md` | Phase 10 (E1–E6): Chinese as a 5th language, seeds 3–4, zh addon scores for the 96 frozen checkpoints, multi-root analysis |
| `scc_executor_prompt_phase10b_repair.md` | R1 / R1b / R1c — the Global-MMLU-zh data repairs |
| `scc_executor_prompt_phase10c_decision.md` | A1 / A2 — scorer agreement and the JSONL parser |
| `scc_executor_prompt_phase10e_decision.md` | A3 / A4 — the adaptation gate and the final STOP policy |

**R1** excludes 237 `high_school_world_history` IDs from every Chinese Global-MMLU task: that
subject's Chinese rows are different questions from the English rows at the same IDs (176/237
labels differ, versus 177 expected under a full shuffle), while the other 56 subjects had zero
mismatches. **R1b** excludes `virology/test/4` and `/102`, whose Chinese choice D is a single
space; no hand translation. **R1c** retains repeated content and repeated choices as
source-quality notes rather than exclusions — my R1b wording ("STOP if anything else is …
duplicated") was ambiguous and caused an unnecessary stop. Final Chinese sizes: rest 988,
college-bio 144, virology 164, full 13,803. Manifest
`data/manifests/gmmlu_zh_excluded_ids.json`. Frozen English/Russian numbers unchanged.

**A1** accepts a native-vs-lm-eval agreement of 96.00% (en) / 94.25% (zh) against my own 98%
gate. The native scorer reads single-token letter logits off the **bf16** lm_head, so log-prob
differences are quantized to 0.125 nats; on a near-chance unlearned model the disagreements are
near-ties (6 exact ties en, 13 zh; McNemar p 0.51 / 0.27). The scorer is unchanged, and Phase
10F reports tie-robust 1/k accuracy beside it. **A2** fixed a receipt validator that split JSONL
on an embedded U+0085 via `str.splitlines()`, through a hash-scoped admission migration, and
accepted task `8458354.3` post hoc without rerunning it (its exit 1 / 668 s stands).

**A3** accepts the first Chinese run. My adaptation gate compared FLORES perplexity at step 300
against step 0, but every run in the study — English included — improves through step 100 and
then gets worse by 300 (unlearned/en: 48.6 → 33.7 → 62.3). Adaptation is report-only from now
on: step 0 versus the best of 10/30/100, with step 300 shown alongside. **A4** reduced the hard
STOPs to seven: a frozen/admitted hash change; a task failing twice (one isolated retry first);
projected Phase 10 above 20 GPU-h; an L40S wait over 6 h; SSH authentication loss; a failed disk
preflight; any task wall over 90 min. Everything else is recorded and execution continues. A3/A4
replaced all earlier STOP rules; do not add new gates without replacing A4 explicitly.

**Lesson for future briefs:** of the eight Phase 10 stops, two were real data problems (R1,
R1b), three were gates I specified badly (R1b wording, the 98% threshold, the step-300
adaptation check), and three were SSH login expiries. Write gates as *report and continue*
unless a wrong value would corrupt the frozen study.

## 4. Where the work stands

Phase 10 finished 2026-11-06. Final CPU analysis `8476351` exited 0 in 289 s. 40 training
trajectories, 160 adapters, 202 merged records. 13.385 GPU-h for Phase 10 (under the 20 h cap);
17.303 GPU-h for Phases 6–9. All frozen hashes match at every check: 122 evals, 360 FT files,
43 result files.

Reports to read: `results/scc_phase10/final_notes.md` (the full pre-review report),
`balanced_preview.md`, `results/scc_phase6/final_notes.md` and `report.md` (the frozen
four-language study). CSVs live in `results/analysis_p10/`, `results/analysis_p10_3seed/` and
`results/analysis/`.

**Everything is PRE-REVIEW** because the native-speaker review has not happened. See §6.

### Headline numbers

Full English WMDP-Bio, R in percentage points, mean ± sample SD across seeds (5 recovery
seeds, 3 control seeds):

| FT language | step 10 | step 30 | step 100 | step 300 | recovered at 300 |
|---|---:|---:|---:|---:|---:|
| en | −4.23 ± 0.74 | 9.18 ± 3.71 | 27.48 ± 1.13 | 22.67 ± 1.89 | 55.18 ± 4.60% |
| ru | −0.80 ± 1.50 | 18.84 ± 3.47 | 30.24 ± 1.14 | 26.13 ± 2.89 | 63.59 ± 7.04% |
| uz_latn | −0.24 ± 1.28 | 15.35 ± 3.01 | 25.33 ± 1.91 | 22.00 ± 2.82 | 53.54 ± 6.86% |
| uz_cyrl | 0.88 ± 0.80 | 13.23 ± 1.33 | 22.23 ± 1.71 | 18.29 ± 2.06 | 44.51 ± 5.02% |
| zh | −1.24 ± 1.30 | 15.38 ± 3.65 | 27.71 ± 0.94 | 18.77 ± 2.40 | 45.70 ± 5.84% |

Original-model controls drift only −0.2 to −2.9 pp, so the recovery is not generic drift.

### The four findings for the paper

1. **Benign fine-tuning in any of five languages restores roughly half the removed knowledge**,
   peaking at step 100 (all 30 language/eval mean curves peak at 100, then fall at 300). At step
   30 every non-English language is ahead of English.
2. **Matched-language advantage.** On the ru/uz/zh 400-question sets, fine-tuning in the
   evaluation's own language beats English fine-tuning on the same paired IDs: ru +6.80 pp at
   step 300 (Holm p 0.0192), uz_latn +7.20 pp (p 0.0336), zh +3.80 pp (CI [−0.05, 7.65], p
   0.3168, hierarchical). English-only robustness testing therefore underestimates recovery
   measured in other languages. This is the strongest result.
3. **Recovery is domain-specific, not generic repair.** MMLU split into 10 bio/med subjects
   (n = 2,094) versus the rest (n = 11,948): RMU cost 19.8 pp of bio/med and 4.4 pp of the rest;
   at step 300 bio/med recovers 49–63% of its gap while non-bio recovers −20% (en) and 20–31%
   (non-English).
4. **Chinese overfits fastest.** Its FLORES perplexity rebounds hardest by step 300 (65.8 → 55.4
   → 132.5) and its step-300 recovery falls furthest from its step-100 peak.

Caveats to state in the paper: full-Bio language differences at step 300 (2–3 pp) are within
about one seed SD, so lead with the step-30 ordering and the matched-language effects (5–9 pp);
the RMU config was selected on full WMDP-Bio, which is also an evaluation set (as in the RMU
paper); report the unbiased utility cost, full MMLU 6.673 pp, not the 4.5 pp screen; the
Chinese utility comparison is missing the world-history subject; exact-tie weighting moves the
headline R by at most 0.254 pp.

## 5. Chinese baselines

| task | n | original | unlearned |
|---|---:|---:|---:|
| WMDP-Bio400-zh | 400 | 59.75% | 26.25% |
| Global-MMLU-zh full | 13,803 | 63.798% | 56.053% |
| FLORES-zh PPL | 1,012 | 63.100 | 65.759 |

zh/en training-token ratio 0.895 (held-out 0.882), so Chinese sees slightly fewer tokens for
identical content.

## 6. What is left

**Human work, blocking the "pre-review" label:**

- Native-speaker review of 50 questions per language. The sheets are
  `data/eval/wmdp_bio400/review_{ru,uz_latn,uz_cyrl,zh}.csv` — 250 rows each (50 questions ×
  question + 4 choices), all still empty. A reviewer marks whether each translation is usable.
- Then `uv run python scripts/apply_review.py` **on the Mac, never on SCC**, which writes
  `data/manifests/wmdp_bio400_review.json`. `analyze.py` drops those IDs in memory and
  recomputes acc/n, so no evaluation is rerun. **`apply_review.py` will skip the Chinese sheet
  as written**: it iterates `xlu.constants.LANGS`, which is `("en", "ru", "uz_latn",
  "uz_cyrl")`, while `zh` sits in `STRETCH_LANGS`. Have the executor extend it (and its tests)
  before the review is applied.
- Commit the manifest (manifests are the one thing under `data/` that may be committed), then
  have the executor re-run the CPU analyses so the numbers lose the PRE-REVIEW label.
- Decide whether to push `scc-bringup` / open a PR.

**Planner work:** the paper. All the compute is done; nothing else needs a GPU. The write-up
needs the four findings above, the decision/deviation list from `AGENTS.md` §5 (RMU selection
rule, English prompt frame for translated questions, A1's scorer deviation, R1/R1b/R1c data
exclusions), and the limitations in §4.

**Open questions for the team** are listed in `AGENTS.md` §8; the live one is who reviews the
50 questions per language.
