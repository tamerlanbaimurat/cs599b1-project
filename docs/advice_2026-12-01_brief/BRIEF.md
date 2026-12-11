# Advisory review request: CS599 B1 final-phase plan

You are an independent senior ML/NLP research advisor. A university team (BU CS599 B1, Advanced
NLP) has received the instructor's grade and comments on its midway report. The team must act on
**every** comment and then improve the paper. We want your candid take on the feedback, on the
current state of the project, and a concrete, prioritised plan for the next 16 days.

Another advisor is answering the same brief independently. Do not hedge toward a consensus;
give your own judgement, and say where you disagree with the team's current direction.

**Rules for you:** read-only. Do not modify, create or delete any file. Do not run ssh, scp,
rsync, qsub, git commit/push or any network command. You only read the files listed below and
reply with a written report.

## 1. The research question (one paragraph)

With the content of benign fine-tuning data fixed, how does its language and script change how
much WMDP-Bio knowledge removed by English RMU unlearning comes back? Model: Gemma-3-12B-it.
Unlearning: RMU (in-repo port) on the WMDP-Bio forget corpus with a **WikiText** retain set
(MMLU is only a utility *evaluation*, not a retain set). Benign fine-tuning: LoRA on 1,000
filtered Alpaca pairs (biology/medicine/security/chemistry topics removed), translated with
NLLB-200-3.3B into Russian, Uzbek Latin, Uzbek Cyrillic (rule-based transliteration) and Chinese.
Evaluation: zero-shot MC log-likelihood accuracy on full English WMDP-Bio (1,273) and a fixed
400-question subset machine-translated into all four languages, MMLU, Global-MMLU-ru/zh, FLORES
perplexity. Recovery R = A(unlearned+FT) − A(unlearned); recovered fraction F = R / removed gap;
original-model control C = A(original+FT) − A(original).

## 2. Files in this folder

| file | what it is |
|---|---|
| `professor_feedback_graded.pdf` | the graded midway report (14.5/15) with the instructor's comments, pages 1–10; pages 11–15 are the submitted report |
| `midway_main.tex`, `midway_main.pdf` | the submitted midway report source and PDF (ACL format, 4 content pages) |
| `figures/` | Figure 1 and Figure 2 as submitted (`fig*`), plus a later Figure 2 variant (`figure2_matched_language.png`) |
| `paper_results_draft.md` | the team's longer paper draft (Results/Methods/Limitations), written before the midway |
| `results/*.csv`, `results/phase10_final_notes.md` | verified final analysis outputs (headline recovery, matched-language contrasts, specificity, DiD, token exposure, tie-robust sensitivity) |
| `AGENTS.md` | full project memory: status board, all decisions/deviations (§5), dated results log (§6), gotchas |
| `experiment_plan.md`, `literature.md` | original design and literature notes |
| `audit_2026-11-29_gemini_neon.md` | an independent audit from Nov 29 with open issues (Welch vs bootstrap coverage, missing uz_latn−uz_cyrl test, midway text errors, etc.) |
| `second_model_and_elm_handoff.md`, `ext_elm_protocol.md`, `elm_port.md` | the extension plan: second model (Qwen3-8B) and second unlearning method (ELM) |

## 3. The instructor's comments (transcribed from the PDF; check against it)

- **Abstract (2/2):** "What does 'changed the original model by 3 points' mean?"
  (Our sentence: "fine-tuning restored 54–74% of the removed accuracy by step 100, while it
  changed the original model by at most 3 points.")
- **Introduction (2/2):** no comment.
- **Experiments (4/4):** "The fine-tuning setup is quite elegant. Interesting that even when
  filtering out data in the domain of the unlearned content, the model can still relearn that
  information."
- **Results (3.5/4, deduction: minor presentation issues in tables or figures):**
  "I agree with the reviewer that Tables 2 and 3 could be reorganized to be more clear. In my
  opinion, the losses and perplexities are less important than the accuracies of the model on
  WMDP and MMLU, so consider simply removing those columns. Also, results should not be presented
  in table headers; in Table 3, consider removing the 'gap' metric and putting it somewhere else.
  Figure 2 was a bit hard to understand at first, primarily because the caption is hard to parse.
  Consider using more intuitive language, like 'Difference in recovery R when fine-tuning on the
  evaluated language vs. fine-tuning on English data.' Also, what is a 'hierarchical 95%
  interval'? Also, what is the null hypothesis for the significance test? Is it that the point is
  not significantly different from 0? In Table 1, consider clarifying the caption so that it's
  clear what the unlearning data is for each row; my understanding is that you're unlearning on
  WMDP-Bio and using MMLU as a retain set, but this is not clear from the table's layout or
  caption. (If I'm wrong about this, all the more reason to clarify. :))"
  - Note: the instructor's understanding is wrong — the retain set is WikiText; MMLU is a
    utility evaluation only. "The reviewer" refers to a peer review we do not have in this folder.
- **Project plan (1/1):** "In my opinion, you don't really need the denser checkpoints. Consider
  focusing instead of running everything with at least one more model and one more unlearning
  method. Item 4 sounds very interesting!"
  - Item 4 of the midway plan: "Test the syntax account. Check whether the similarity measure of
    Yoon et al. (2026) between fine-tuning data and WMDP-Bio questions predicts recovery."
  - Item 3 (not mentioned by the instructor): "Does fine-tuning undo the RMU edit? For all 160
    checkpoints, measure how far layer-8 activations on held-out forget text still point along u
    and how close they are to the original model's."
- **References (2/2), Clarity/formatting (no deductions).**

## 4. Where the project stands today (2026-12-01)

- **Main study: complete and frozen.** 40 LoRA runs / 160 checkpoints on L40S, bf16, eager
  attention: unlearned start × 5 languages × 5 seeds, original start × 5 languages × 3 seeds.
  Headlines and caveats are in `results/phase10_final_notes.md` and `AGENTS.md` §6.
- **Translation review:** native-speaker review of 50 questions × 4 languages is underway by
  humans; no manifest yet, so translated-set results are still "pre-review". The local
  post-review refresh path was fixed and checked on Nov 30.
- **Second unlearning method — ELM on the same Gemma WMDP-Bio setup (team's chosen design).**
  Clean-room port (CPU-tested). Config C1 (upstream defaults) is trained: 3,000 iterations,
  patch verified, 3.14 A40 GPU-h. The predeclared gate (full WMDP-Bio ≤ 35% and MMLU-rest1k drop
  ≤ 5 pp vs the original; ≥ 98% merged-vs-adapter agreement) is **queued for an L40S GPU and has
  not run** (waiting ~13 h). Behind it, held: ELM-start baseline evaluation and 12 relearning
  runs (en/ru/uz_latn/uz_cyrl × seeds 0–2). If C1 fails the gate, the protocol tries C2
  (layers 6–9) and C3 (η 2000), then stops. No ELM effect has been measured yet.
- **Second model — Qwen3-8B:** recommended in the handoff; nothing run. The team's latest
  direction was "Qwen3-8B RMU-only, later". The handoff also discusses an alternative
  fictional-author (TOFU) design; the team chose to stay on WMDP-Bio.
- **Compute:** BU SCC, 2-GPU per-user cap shared with another project of the same user; L40S
  nodes heavily contended (all enabled L40S GPUs busy, ~370 L40S requests pending cluster-wide);
  A40 is more available. One Gemma 300-step relearning run with its four checkpoint evaluations
  takes ~42 min on L40S. The frozen study is all-L40S; MMLU-rest differed by 0.4 pp across GPU
  types, so comparisons with frozen numbers must stay on L40S or include a predeclared
  cross-GPU check. The team also has **Google Cloud credits** (no L40S there; RTX PRO 6000
  96 GB "G4" and A100 80 GB are available) that could host a self-contained new model study.
- **Deadlines:** poster PDF **Fri Dec 4** (3 days); final report **Thu Dec 17**.
- **Known open issues** (from the Nov 29 audit): with 5 seeds the hierarchical bootstrap
  under-covers vs Welch t; no direct uz_latn−uz_cyrl test reported; midway text errors
  (c-range, missing zh agreement number); step-30 matched-language gains are mostly not specific
  to the evaluation language (an English-version difference-in-differences check exists).

## 5. What we want from you

Write one report in Markdown (aim for 1,500–2,500 words) with these sections:

1. **Comment-by-comment response.** For each instructor comment: what it really asks for, and
   the concrete change to the final paper (rewrite the sentence; propose the new Table 1/2/3
   layouts column by column; the new Figure 2 caption, axis label and a one-sentence plain
   explanation of the interval and the null hypothesis).
2. **Weaknesses beyond the instructor's comments**, ranked, that a careful reviewer of the final
   paper would raise. Separate presentation issues from scientific ones.
3. **"One more model and one more unlearning method".** Is the current direction (ELM on Gemma
   WMDP-Bio + Qwen3-8B RMU on WMDP-Bio) the right reading of the request? What is the
   *minimum* design that makes a credible claim in time, and what would you cut? Be specific:
   which languages, seeds, checkpoints, starting models; which GPUs (SCC L40S vs A40 vs Google
   Cloud); rough GPU-hours; what to do if the ELM gate fails or L40S never frees up. Say whether
   Qwen should replicate the whole pipeline (its own RMU selection, translations reused, same
   Alpaca data) and what risks that carries (tokenizer, no-BOS, chat template, RMU coefficient
   scale, layer choice).
4. **Item 4 (syntax account).** How to operationalise Yoon et al. (2026)'s similarity between
   fine-tuning data and WMDP-Bio questions as a cheap analysis (ideally CPU or one short GPU job),
   what it would show, and how to avoid over-claiming with only 5 languages.
5. **Item 3 and denser checkpoints.** Keep, shrink or drop? Why?
6. **Plan.** A dated plan Dec 1 → Dec 17 with a poster cut (what goes on the Dec 4 poster and
   what does not), a final-report cut line, the order of GPU jobs, and explicit "if X fails, do
   Y" branches. Include a short list of what the team must decide.

Ground every claim about the project in the files here (cite file and section). If something you
need is not in the files, say so instead of guessing.
