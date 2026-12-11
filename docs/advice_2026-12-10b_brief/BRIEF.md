# Brief: review the new results and the updated final report (Thu 10 Dec 2026, night)

You are an advisor and teacher for a 4-person student team (BU CS599 B1, Advanced NLP final project:
"Does Cross-Lingual Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any shell command**
(headless mode cancels the session on any shell use). Read files with your file-reading tool (00_FILES.txt lists
them) and answer in Markdown. Do not create, modify or delete files. Be direct; the team wants errors found, not praise.

## Context (check it against the files; do not assume it is right)
- Gemma-3-12B-it, English RMU on WMDP-Bio (full English WMDP-Bio 73.5% -> 32.4%), then LoRA fine-tuning on 1,000 benign
  Alpaca pairs machine-translated into en / ru / uz_latn / uz_cyrl / zh; checkpoints at steps 10/30/100/300. Recovery R =
  accuracy gain over the unlearned model. Second model Qwen3-8B (3 seeds; one original-model control seed per language).
- You reviewed the project earlier today (docs/advice_2026-12-10_gemini_neon.md, with the team's check at the top).
  Since then the freeze moved to Wed 16 Dec 23:59 ET (student decision; report due Thu 17 Dec). Three things are new:

1. **Drop test A** (docs/ext_drop_protocol.md §2; results/paper_final/drop/): why recovery falls from step 100 to 300.
   Gemma English, unlearned start, seeds 0-2, A40. Standard arm = the main runs' data and sampler (1,000 pairs, reshuffled
   each epoch; one epoch = 125 steps). No-repeat arm = the same first epoch in the same order, then 1,400 new Alpaca pairs
   (same filter and sample), never repeated. Reading rule written before the runs. Result: "mainly repetition (H-rep)".
2. **Drop test B, layer-8 probe** (§3 on frozen adapters; §5 amendment on the test-A adapters; results/paper_final/
   drop_probe/ and drop_probe/test_a/; code/drop_probe.py, code/drop_probe_stats.py). A = share of RMU's hidden-state
   displacement still present. After your earlier point about original-start drift, a post-hoc sensitivity was added
   (summary.json `sensitivity_L8`, test_a `sensitivity_pu_share_*`): the frozen-probe rule-2 verdict H-rmu does not survive
   the original-start correction (+0.036 < +0.05); the norm-free u-share rises in 9/9 runs; the §5 verdict
   ("return needs repetition") holds under both measures.
3. **Qwen Chinese** (docs/ext_qwen_protocol.md §9 zh amendment, written before any zh result; results/ext_qwen/zh/ from
   code/qwen_zh_stats.py; Qwen tables in results/paper_final/qwen/ from code/qwen_stats.py). 3 unlearned seeds + 1
   original seed. Reading rule result: "in between" (full-Bio R at step 100 +14.1 pp; en/ru line >= 17.35, Uzbek line
   <= 10.65; the protocol computed its thresholds from one-decimal means 20.35 / 7.65, exact 20.36 / 7.69).

The report (report/main.tex, report/main.pdf, generated tables in report/tables/, values in
results/paper_final/table_values.csv) now contains: §5 sentences on the probe and on the drop (search "layer~8" and
"post-hoc test with English fine-tuning"), appendix E "The drop after step 100" (Table 15, Figure 6), and in §7 (Qwen)
the paragraph "Chinese lies in between" plus Chinese rows in Tables 4, 13, 14 and Figure 3, and edited abstract,
Discussion, Limitations, Ethics and appendix C lines.

## What we want from you
1. **Number audit.** Check every number in the new or changed text (§5 sentences, appendix E, the Qwen Chinese
   paragraph and the other edited lines) against the CSV/JSON files. List each mismatch with file and value.
2. **Claims vs evidence.** For each new claim, say whether the data support it as worded, and give a safer wording
   where they do not. In particular: "the fall comes from training on the same examples again"; "Overfitting alone is
   not the cause"; "fine-tuning largely undoes RMU's effect on these activations"; "Chinese lies in between" and
   "Qwen knows Chinese well"; the appendix-E probe paragraph (is the sensitivity reported honestly and clearly?).
3. **Protocol adherence.** Do the analyses follow the protocols as written (drop §2/§3/§5, Qwen §9 zh)? Flag any
   deviation, including the 20.35 / 20.36 threshold question, the extra redraw test for zh (protocol says Welch), and
   anything that should be labelled post hoc but is not.
4. **Alternative explanations.** (a) For the repetition result: is there a confound between the arms other than
   repetition (e.g. data difficulty, length, topic of the 1,400 new pairs, learning-rate schedule, order)? What cheap
   check on existing files would rule it out? (b) For Qwen Chinese recovering less than English although Qwen knows
   Chinese: rank plausible causes and the cheapest discriminating check using only saved records/CPU.
5. **Writing.** ACL-style clarity, length and placement (the body ends on page 10; appendix E is on page 16).
   Anything in the new text that is unclear, redundant, too strong or missing a caveat. Keep suggestions concrete
   (old sentence -> new sentence).
6. **Code.** Any bug in code/qwen_zh_stats.py, the zh additions in code/qwen_stats.py, or the drop_tests function in
   code/final_tables.py and code/drop_probe_stats.py that could change a reported number.
7. **Priorities to Dec 16.** Given everything, what should the team do next (ranked), and what should it not do?
   No new GPU run will be started from your advice alone.

Answer in sections 1-7. Quote file paths and exact values. Say "not checked" where you did not check something.
