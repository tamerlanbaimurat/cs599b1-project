# Brief: Qwen3-8B results and final poster check (Fri 4 Dec 2026, ~17:40 ET; the poster is due today)

You are a reviewer for a 4-person student team (BU CS599 B1, Advanced NLP final project:
"Does Cross-Lingual Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any
shell command** (the session cancels on any shell use). Read the files listed in 00_FILES.txt
with your file-reading tool only, and answer in Markdown.

## The student's request (verbatim)

> "send the results to gemini neon high for review, get its feedback. and then let's finalize the
> poster and get ready to submit."

## What is new since your last review (docs/advice_2026-12-03d_gemini_neon.md)

The second-model extension is complete: **Qwen3-8B + our English RMU**, then LoRA relearning on the
same 1,000 machine-translated Alpaca pairs as the Gemma study, checkpoints at steps 10/30/100/300.
12 runs: unlearned start × en / ru / uz Cyrillic × seeds 0–2 (9 runs), plus original-model controls
× en / ru / uz Cyrillic × seed 0 (3 runs). The protocol was written before any Qwen measurement
(`docs/ext_qwen_protocol.md`). RMU was selected on the 873 WMDP-Bio questions outside the 400
translated ones, plus MMLU-rest1k.

Files:
- `results/ext_qwen/relearn/runs.csv`: every run × step × task (accuracy, change vs the same start's
  baseline, perplexity, held-out loss). `start` = unlearned / original.
- `results/ext_qwen/baseline/baseline_summary.json` (original and unlearned accuracy),
  `results/ext_qwen/stage1/` (gates), `results/ext_qwen/selection_r1.json` and `sweep/` (RMU choice),
  `results/ext_qwen/preflight/token_stats.csv` (training tokens per language vs English).
- `docs/qwen_results_log.md`: the team's running notes, with the numbers we read from these files.
- Gemma comparison: `results/analysis_p10/headline_full_bio.csv` (R per language and step, 5 seeds),
  `matched_language.csv`, `recovery.csv`, `tokens_seen.csv`, `results/paper_final/dec2/*.csv`.

Our reading (please check it, do not assume it):
1. Qwen RMU: full WMDP-Bio 76.36% → 32.84% (gap 43.52 pp); full MMLU −3.6 pp (Gemma: −6.7 pp).
2. Full WMDP-Bio R at step 100, mean of 3 seeds: en +21.0, ru +19.7, uz Cyrillic **+7.6 pp**
   (Gemma uz Cyrillic, 5 seeds: +22.2). Uz Cyrillic fine-tuning sees 2.5× the English tokens on Qwen.
3. Controls (original model, 1 seed): full WMDP-Bio C between −2.0 and 0.0 pp over steps 10–300 and the
   three languages. The original model also adapts to Uzbek Cyrillic (FLORES-uz_cyrl perplexity falls
   about as much as in the unlearned runs), so low uz Cyrillic recovery is not general damage.
4. Russian leads English on full Bio only at step 30 (+13.1 vs +7.4). On the Russian-translated questions
   Russian fine-tuning leads English fine-tuning by about +8.7 pp at every step (3 seeds).
   On the uz-Cyrillic questions, uz-Cyrillic fine-tuning leads English only at step 30.

## The poster

- `poster/poster.pdf` (1 page, 24 in W × 36 in H, portrait), `poster/poster_100dpi.png` (same page as an
  image), `poster/poster.html` (rendered), built from `poster/poster_template.html` + `poster/qwen_panel.html`
  by `scripts/poster/build_poster.py`, which writes every number to `poster/numbers.json` (the Qwen keys
  are `qwen_*` and `gemma_r100_uzc`; see the "state C" block in the script).
- Card 6 (Qwen) is the only card that changed since your last review. Its text:
  "RMU: WMDP-Bio 76.4% → 32.8%; MMLU −3.6 pp." / "R at step 100: en +21.0, ru +19.7, uz Cyrl +7.6 pp." /
  "Uz Cyrl has 2.5× the tokens. Gemma: R +22.2 pp." / caption "PRELIMINARY Control C (1 seed): −2.0 to 0.0 pp."
- Text follows ASD-STE100 (see your last review); no italics; it must stay 1 page.
- **Space is tight.** Every line in card 6 is full (one line each at print size). Any text you suggest
  must be the **same length or shorter** than what it replaces, unless you say what to cut. Card 6 has no
  room for a figure.
- Requirements: `peer_reviews/poster_requirements_slide.png`. Peer reviews and our response plan:
  `peer_reviews/transcription_and_response_plan.md` (one reviewer asked for a second model).

## What we want from you

1. **Qwen results.** Check our reading (1–4) against `runs.csv` and the other files. Flag any wrong
   number or any claim that says more than 3 seeds (and 1 control seed) can support. Give the most
   likely alternative explanations for the low uz-Cyrillic recovery on Qwen (and what would test them
   cheaply for the final report, due 17 Dec), and say which statistics the report should use.
2. **Card 6.** Is it correct, clear to a reader who walks by, and STE-compliant? In particular: is
   "Gemma: R +22.2 pp" clear (it is Gemma's uz-Cyrillic R at step 100)? Give rewrites no longer than
   the original.
3. **Whole poster after Qwen.** Does any other text (summary line, insight headings, "What to do",
   "Peer review" box, footer) now say too much or too little given the Qwen result? Should a takeaway
   change? Same-length rewrites only.
4. **Print readiness.** Anything to fix before printing or submitting the PDF (page size, fonts,
   clipped text, contrast, figure legibility at 1–2 m)?
5. **Final list.** At most 6 concrete edits, ranked by value per minute, each marked must-fix or optional.

Be concrete and brief. Quote the exact poster text you mean. Mark anything you are unsure about.
