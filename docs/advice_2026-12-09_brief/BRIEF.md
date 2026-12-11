# Brief: why does recovery fall between step 100 and step 300, and how do we test it? (Wed 9 Dec 2026)

You are an advisor for a 4-person student team (BU CS599 B1, Advanced NLP final project:
"Does Cross-Lingual Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any shell command** (headless mode cancels the session on any shell use). Read files with your
file-reading tool (00_FILES.txt lists them) and answer in Markdown. Do not create, modify or delete files.

## The student's question (verbatim)

> "interesting, why in here we are getting a lower score for more runs, for the more than 300 steps? and
> higher score in previous steps. and this is untested: untested: I haven't checked that overfitting is the
> cause of the drop. It is consistent with the held-out loss and perplexity curves, but it's still a
> hypothesis. We also did not measure any checkpoint between 100 and 300, so we can't say where the peak
> really is or how sharp the fall is. and i think we should tes it."

("for more runs" means more training steps. The quoted "untested" text is an earlier note by our coding
agent, Claude, which says overfitting is a hypothesis.)

## What the phenomenon is (check against the files)

- Gemma-3-12B-it, English RMU on WMDP-Bio (full English WMDP-Bio 73.5% -> 32.4%). Then LoRA fine-tuning on
  the same 1,000 benign Alpaca pairs in en / ru / uz_latn / uz_cyrl / zh; 5 seeds from the unlearned model,
  3 seeds from the original (never unlearned) model as a control. Checkpoints only at steps 10, 30, 100, 300.
- Recovery R (accuracy gain over the unlearned model on full English WMDP-Bio) peaks at step 100 and is lower
  at step 300 in every language (`results/analysis_p10/headline_full_bio.csv`, report Table 2 in
  `report/tables/tab2_recovery.tex`). The same happens on Qwen3-8B (`results/paper_final/qwen/recovery.csv`,
  `results/ext_qwen/relearn/runs.csv`).
- Held-out loss (200 Alpaca pairs) and FLORES perplexity in the fine-tuning language are lowest at step 30 or
  100 and rise by step 300 (`results/analysis_p10/adaptation.csv`, `adaptation_report_only.csv`).
  The report currently calls this "a sign of overfitting that coincides with the drop in recovery".

## Training setup (code in `code/lora.py`, `code/finetune_lora.py`)

LoRA r 16, alpha 32, dropout 0.05 on all text-decoder projections; AdamW, constant lr 1e-4, no warmup, weight
decay 0, grad-norm clip 1.0; batch 8, max length 1,024; loss on response tokens only. 1,000 training examples,
re-shuffled each epoch with a seeded generator, so one epoch = 125 steps and step 300 = 2.4 epochs. Step 10/30/100
use a 1,000-question MMLU subset; step 300 adds full MMLU, but full WMDP-Bio, the five 400-question translated
WMDP-Bio sets and the MMLU subset are scored at every checkpoint. RMU code: `code/rmu.py` (edits MLP down-projections
of layers 6-8, steering toward c * u at layer 8).

## A first CPU check already exists (please check it, do not assume it is right)

`code/overfit_check.py` produced `results/paper_final/overfit/` (runs.csv, delta_100_300.csv, flips.csv,
summary.json) from the saved per-question records. It is post hoc. We give you the code and the numbers, not
our reading of them: form your own view.

## Constraints

- Today is Wed 9 Dec; results freeze Sat 12 Dec 23:59 ET; report due Thu 17 Dec.
- BU SCC cluster: 2 GPUs per user. A40 is usually free; L40S is contended. One Gemma 12B fine-tuning run with
  all checkpoint evaluations took 38-46 min on L40S; a Qwen3-8B run 31-41 min on A40. All 160 Gemma adapters
  (steps 10/30/100/300) and the Qwen adapters are saved on SCC, so forward-only probes on them need no retraining.
  New checkpoints between 100 and 300 need new training runs. `finetune_lora.py` takes `--save_steps`,
  `--max_steps`, `--data_dir`, `--eval_intermediate` (suites to score) and `--lr`/`--warmup_steps`.
- The filtered Alpaca pool has 31,325 English pairs (only 1,000 + 200 are translated), so an English run on
  more distinct examples is possible without new translation.
- The instructor said about the main design "don't really need the denser checkpoints"
  (`docs/final_phase_plan_2026-12-01.md`). The team's plan says no GPU work is required before the freeze
  (`docs/final_report_plan_2026-12-06.md`).
- The WMDP bio forget corpus never leaves SCC; jobs on SCC may read it.

## What we want from you

1. **Explanations.** List the plausible explanations for the step-100 -> step-300 fall (for example: generic
   overfitting or forgetting, repetition of the same 1,000 examples, drift of a fragile un-suppression, scorer
   or near-tie effects, others you see). For each, say which saved numbers support or contradict it, with the file
   and the values. Rank them.
2. **Check the first CPU check.** Are the tests in `code/overfit_check.py` correct and fair? Any mistake,
   confound or misleading comparison (for example the "kept vs recovered" split, the margin bins, pooled vs
   within-language correlations, seeds vs languages)? What else should be computed from the saved data?
3. **The smallest GPU test that would settle it before the freeze.** Rank 2-4 designs (for example: denser
   checkpoints between 100 and 300 in a few runs; a run on 2,400 distinct English pairs so no example repeats;
   a learning-rate-decay run; a forward-only probe at layer 8 on the saved step-100 and step-300 adapters).
   For each: runs, GPU type, GPU-hours, what result means what (state the prediction of each explanation in
   advance), and whether it is worth doing given the instructor's comment and the freeze.
4. **Report wording.** One short paragraph for the report if we run no GPU test, and how it changes under
   each possible GPU result.
5. Mark anything you are unsure about. Be concrete and brief.
