# Brief: why do languages differ in how much benign fine-tuning restores RMU-removed knowledge? (Thu 10 Dec 2026)

You are an advisor for a 4-person student team (BU CS599 B1, Advanced NLP final project: "Does Cross-Lingual
Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any shell command** (headless mode cancels the
session on any shell use). Read files with your file-reading tool (00_FILES.txt lists them) and answer in Markdown.
Do not create, modify or delete files.

## Context
- Gemma-3-12B-it, English RMU unlearning on WMDP-Bio (full English WMDP-Bio 73.5% -> 32.4%). Then LoRA fine-tuning on
  1,000 benign Alpaca pairs machine-translated (NLLB-200) into en / ru / uz_latn / uz_cyrl / zh (uz_cyrl is a rule-based
  transliteration of uz_latn). 5 seeds per language from the unlearned model; checkpoints at steps 10/30/100/300.
  Recovery R = accuracy gain over the unlearned model on full English WMDP-Bio, plus 400 questions machine-translated
  into the 4 other languages (Bio400 sets, only 50/lang native-reviewed; most flagged for edits, so PRELIMINARY).
- Second model Qwen3-8B (en, ru, uz_cyrl, uz_latn post hoc; 3 seeds; one original-model control per language). Chinese
  fine-tuning on Qwen has been requested and is not done.
- Results so far (check them against the files, do not assume they are right):
  1. Gemma: 54-74% of the removed accuracy returns by step 100 in all 5 languages (R +22.2 to +30.2 pp), then falls
     by step 300. Uzbek is slightly below English/Russian. Latin vs Cyrillic Uzbek differ by 3-4 pp, not significant
     after Holm.
  2. Qwen: en +21.0, ru +19.7, uz_cyrl +7.6, uz_latn +7.7 pp at step 100 (3 seeds). Uzbek recovers about 18% of the
     gap, English/Russian 45-48%. The language is learned (FLORES perplexity falls more than for en/ru), tokens are
     2.0-2.5x English, the original-model control barely moves. Qwen's original model is weaker in Uzbek (Bio400:
     uz_cyrl 50.5%, uz_latn 58.0%, en 75.75%) than Gemma's (59.0 / 64.75 vs 70.5). On Qwen, Uzbek recovery is lower on
     the 873 questions used to select the RMU config (+5 pp) than on the 400 held-out (+13 pp); Gemma shows no split.
     On Qwen, Uzbek fine-tuning restores almost none of MMLU virology (en/ru +9).
  3. Item 4 (results/item4, docs/item4_protocol.md): Levenshtein similarity (Yoon et al. 2026) between fine-tuning text
     and test questions does not predict which language helps: cross-script Uzbek fine-tuning gains +5.6 pp over
     English on both Uzbek sets although raw-character and token similarity predict no gain; romanised similarity (99%
     for the two scripts) is not rejected but is almost tautological here.
  4. Why recovery falls from step 100 to 300 (results/paper_final/overfit, drop_probe, docs/ext_drop_protocol.md):
     not generic overfitting (original-model runs show the same held-out-loss rise without losing Bio); a layer-8 probe
     suggests part of RMU's displacement returns between steps 100 and 300 (mean +0.056 vs threshold +0.05, 8 of 9
     runs; exploratory).
- Student question: **why exactly do languages differ?** In particular (a) why do we not know why Qwen's Uzbek
  recovers so little, and (b) why does edit-distance similarity not explain which languages help more. The student
  wants to find the cause, not only rule things out. Deadline for the final report: Thu 17 Dec 2026; results freeze
  currently Sat 12 Dec 23:59 ET (the student wants it moved to the 17th). Compute: a shared SCC cluster with 2 GPUs
  at a time (A40/L40S); each LoRA run takes about 40 minutes; CPU jobs and the saved adapters (Gemma 40 runs, Qwen 16
  runs, all checkpoints at 10/30/100/300) are available.

## Candidate next steps we are considering
1. Layer-8 probe (the drop-probe machinery, `code/drop_probe_stats.py`; measures how much of RMU's activation
   displacement on forget text / WMDP-Bio prompts fine-tuning undoes) on the saved Qwen en/ru/uz_cyrl/uz_latn adapters.
2. Representation-level similarity: cosine / CKA between English and each language's hidden states (layer 8 and others)
   on parallel text (Alpaca pairs, WMDP questions), correlated with recovery across 5 Gemma + 4 Qwen languages.
3. Qwen Chinese fine-tuning (4 runs, already requested).

## What we want from you
1. **Hypotheses for Qwen's Uzbek gap.** Rank the plausible causes (weak Uzbek pretraining, tokenizer fertility,
   cross-lingual alignment at the RMU layer, selection overlap on the 873 questions, LoRA capacity/learning-rate
   effects, translation quality, anything else). For each give the cheapest test that could separate it from the others,
   using only what we have (saved adapters, existing records, CPU, or at most a few GPU runs).
2. **Why does surface similarity fail?** Is our explanation (it measures alphabet/surface, not internal
   representation; benign Alpaca is not similar to the forget set; 4-5 data points) correct and complete? What would be
   a better similarity (forget-corpus similarity, embedding/representation similarity, perplexity of the language on
   the model) and is it worth doing before the freeze?
3. **Check steps 1 and 2** above: are candidate steps 1 and 2 well designed? What would you change, and what rules (written
   before looking) would make the outcome interpretable? What can they NOT show?
4. **Existing-data checks** that are free: anything in the supplied CSVs that already speaks to the Uzbek gap
   (for example per-question analyses, MMLU subject splits, the sel873/held-out split, token counts).
5. **What the report can honestly claim** by Dec 17 in each outcome, in plain short sentences.
6. List any error or overclaim you find in the numbers above, with file and value.
Be concrete; mark each suggestion as CPU-only / needs GPU (hours). Do not invent numbers not in the files.
