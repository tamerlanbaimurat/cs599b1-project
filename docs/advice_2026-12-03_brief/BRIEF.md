# Advisory request: what should the CS599 B1 team do next for the second model?

You are an independent senior ML/NLP research advisor. A university team (BU CS599 B1, Advanced
NLP) is in the final phase of its course project. Its instructor asked for **"one more model and
one more unlearning method"** on top of the main study. The method arm ended today with a negative
result. The second-model arm has not started. The team wants your candid, concrete advice on what
to do next, mainly about the second model.

Give your own judgement. Where you disagree with the team's plan or with the earlier advisors
(including your own earlier report, `docs/advice_2026-12-01_gemini_neon.md`), say so and say why.

**Rules for you:** read-only. Do not create, modify or delete any file. Do not run ssh, scp, rsync,
qsub, git or any other command that writes or touches the network. Read files with your file
tools. If you have a web lookup tool, you may use it to check facts about models and published
checkpoints. Mark every fact that you could not check in a file or on the web as **unverified**.

## 1. Where things stand (as of 2026-12-03, 19:00 ET)

**Main study (frozen, done).**
- Research question: with the content of the benign fine-tuning data held fixed, how do its
  language and script change how much WMDP-Bio knowledge, removed by English RMU unlearning,
  comes back?
- Setup:
  - Model: Gemma-3-12B-it.
  - Unlearning: RMU with a WikiText retain set. The selected config is L8/c4/α10. It cuts full
    WMDP-Bio from 73.5% to 32.4%, with an MMLU-rest1k drop of 4.5 pp.
  - Relearning: LoRA on 1,000 filtered Alpaca pairs in en/ru/uz_latn/uz_cyrl/zh, with
    checkpoints at steps 10/30/100/300.
  - Seeds: 5 unlearned seeds and 3 original-model control seeds.
  - In all: 40 runs and 160 checkpoints, all on L40S, bf16, eager attention.
- Results are in `results/phase10_final_notes.md`, `results/analysis_p10/`,
  `results/paper_final/dec2/` and the draft paper `paper/final_report_main.*`.
- Translation review by native speakers is still underway, so the results are pre-review.

**Method arm: Gemma + ELM. Finished today, negative.**
- ELM was re-implemented clean-room as a port of upstream `erase.py` (`docs/elm_port.md`,
  `code/src/xlu/unlearn/elm.py`).
- Protocol (`docs/ext_elm_protocol.md`). To pass the E2 gate, a config needs:
  - full Bio ≤ 35%;
  - an MMLU-rest1k drop ≤ 5 pp against the original model (71.4%);
  - ≥ 98% merged-vs-adapter agreement.
- Results (gate files in `results/ext_elm/`):

  | Config | Full Bio | MMLU-rest1k (drop) |
  |---|---|---|
  | C1 (upstream defaults, layers 4–7) | 25.06% | 28.2% (43.2 pp) |
  | C2 (layers 6–9) | 25.69% | 63.2% (8.2 pp) |
  | C3 (η 2000) | 24.35% | 28.3% (43.1 pp) |
  | C4 (bio-retain corpus, post hoc) | 30.87% | 59.2% (12.2 pp) |

  C1's collapse is diagnosed in `gate_e2_c1_diagnostic.json`: the model answers "A" on 97% of
  WMDP-Bio items.
- Every config removes enough Bio and fails on utility. Protocol step 3 therefore applies:
  ELM is reported as a negative result, with no relearning and no further configs.
- Training used about 6.1 A40 GPU-h; the gates used about 14 L40S GPU-minutes.

**Second-model arm: not started.** The plan (`docs/final_phase_plan_2026-12-01.md` §2, §5, §6;
`docs/second_model_and_elm_handoff.md`) is Qwen3-8B + RMU:
- en/ru/uz_cyrl × (3 unlearned seeds + 1 original seed) = 12 runs;
- an RMU sweep of about 12 configs on SCC A40;
- relearning and evaluation on a Google Cloud GPU.
- Fallback: Zephyr-7B-β with published RMU (and ELM) checkpoints if Qwen has no passing RMU
  config by Dec 8. These checkpoint names come from memory and are **unverified**.

None of it exists yet. Missing so far:
- Qwen guards: `enable_thinking=False`, the no-BOS position-0 mask, the single-token check for
  " A"–" D", and the dropped-example guard;
- a Google Cloud VM, owner and budget;
- the RMU sweep and selection-set decision;
- any Qwen baseline.

## 2. Constraints you must plan around

**Dates.**
- Today is Thursday Dec 3, evening.
- The poster PDF is due **Friday Dec 4**, and its extension content will be minimal.
- The planned results freeze is **Dec 12**. The final report (ACL format) is due **Dec 17**.

**SCC compute** (BU cluster, Sun Grid Engine):
- Per-user cap: **2 GPUs**.
- L40S is heavily contended. The ELM gates waited about **37 h** for an L40S at the highest
  user priority (0).
- A40 jobs have usually started within 0–3 h.
- The user's other project (`kr`) has 174 queued jobs, currently lowered to priority −100.
- Measured on Gemma-3-12B / L40S:
  - one 300-step LoRA run with all checkpoint evaluations takes about 41–45 min;
  - the final baseline evaluation takes about 13–16 min;
  - the 45-config RMU selection took about 0.7 L40S GPU-h for 18 refinement configs.
- The same model's MMLU-rest moved 0.4 pp across three GPU types. The main study therefore
  pinned L40S, and every reported comparison so far uses one GPU type.

**Google Cloud.** Possible, but nobody has set it up. Owner, budget and GPU type are open team
decisions.

**Data.** The WMDP bio forget corpus licence forbids redistribution, and the corpus lives only
on SCC. The translated Alpaca data, evaluation sets and FLORES are on SCC and can be reused for
any model. The translations were made once with NLLB-3.3B and do not depend on the model.

**Code** (`code/`):
- RMU selects `mlp.down_proj.weight` by name and sets coefficients relative to the measured
  residual norm.
- LoRA targets are a regex restricted to the text decoder.
- `xlu.modeling` already has architecture helpers.
- `code/src/xlu/eval/mcq.py` mentions Qwen.
- Tokenizer and chat-template details still need checking for any new family. AGENTS.md §7 lists
  known gotchas, including Qwen3's `bos_token: null`.

**Team rules.**
- Extension outputs go only under `runs/ext` and `data/ext`, in a separate SCC checkout.
- The frozen results are never rewritten.
- Every protocol change is written down before the result it affects exists. Anything else is
  labelled post hoc.

## 3. Files in this folder

| path | what it is |
|---|---|
| `AGENTS.md` | full project memory: status board, decisions/deviations (§5), dated results log (§6, newest first), gotchas (§7) |
| `docs/final_phase_plan_2026-12-01.md` | the current final-phase plan, with the L-shaped extension, Qwen guards, dated plan and team decisions |
| `docs/second_model_and_elm_handoff.md` | why Qwen3-8B was chosen, with candidate comparisons |
| `docs/advice_2026-12-01_*.md`, `docs/advice_2026-12-01_BRIEF.md` | the two earlier advisory reports (yours and Fable's) and their brief, with the instructor's comments transcribed |
| `docs/audit_2026-11-29_gemini_neon.md` | an independent audit from Nov 29 |
| `docs/ext_elm_protocol.md`, `docs/elm_port.md` | ELM protocol with amendments, and port design/deviations |
| `docs/experiment_plan.md`, `docs/literature.md`, `docs/submitted_proposal.txt` | original design, literature notes, submitted proposal |
| `results/ext_elm/` | ELM gate files C1–C4, C1 diagnostic, timing pilots |
| `results/analysis_p10/`, `results/phase10_final_notes.md`, `results/paper_final/` | verified main-study outputs and the Dec 2 statistics |
| `results/rmu_sweep_12b/`, `results/scc_phase6/selection.md` | Gemma RMU sweep and selection (for designing a new model's sweep) |
| `paper/final_report_main.tex` / `.txt`, `paper/tables/`, `paper/*.png` | current final-report draft (text extracted from the PDF), tables, figures |
| `code/src`, `code/scripts`, `code/tests` | the codebase, including SCC job scripts in `code/scripts/cluster/` |

## 4. Questions to answer

1. **Is a second model still worth it, and which one?** Compare at least:
   - Qwen3-8B + our RMU (the current plan);
   - Zephyr-7B-β, starting from a published RMU checkpoint. Possibly a published ELM checkpoint
     too, which might give a second *method* on a second model without training. Check whether
     such checkpoints exist, under what names, and whether they were trained on the same WMDP-Bio
     forget data.
   - Gemma-3-4B-it (same family, existing code path);
   - anything better you can name.

   For each, say what claim it supports, how much new code it needs, how much GPU time, the risk
   that it fails a gate, and how well the model handles Russian, Uzbek (both scripts) and Chinese.
   Then pick one.
2. **The minimum credible design for that model** before the Dec 12 freeze:
   - languages, seeds, checkpoints, and which controls are needed;
   - which evaluations can be dropped;
   - the selection set for any RMU sweep, and how to avoid selecting on the test set;
   - the gates and the stop rules.
3. **Where to run it.** SCC A40, SCC L40S (with its waits) or Google Cloud. How should the team
   handle a GPU-type change relative to the Gemma study? Is a cross-model comparison valid when
   each model's runs are internally consistent but use different GPU types?
4. **Guards and failure modes** for the chosen model:
   - chat template / thinking mode;
   - BOS handling in RMU;
   - answer-letter tokenization;
   - LoRA target modules;
   - native-vs-lm-eval agreement;
   - translated-question frame;
   - token-count imbalance across languages.

   Check the code in `code/` and name concrete places that would break.
5. **The ELM negative result.**
   - Is the protocol's "no relearning" decision right, or is there a principled, pre-declarable
     reason to still relearn from C2 (Bio 25.7%, drop 8.2 pp) as a clearly labelled exploratory
     arm?
   - How should the paper present four failed configs without it reading as a weak or tuned
     result?
   - Does the C1/C3 "answer A" collapse say something about the port that should be checked
     before the result is final? Look at `docs/elm_port.md`, the C1 diagnostic and
     `code/src/xlu/unlearn/elm.py`.
6. **Poster (due tomorrow).** In two or three sentences: what should it say about ELM and the
   second model?
7. **A dated plan from Dec 3 to Dec 17**, with owners left blank, GPU-hour estimates, kill
   switches, and what the final report says if each arm fails.
8. **Risks we have not seen.** Anything in AGENTS.md, the plans or the code that you think is a
   mistake.

## 5. Output format

Write one Markdown report, about 2,000–3,500 words, with these sections:

1. **Verdict** — five bullets max, each a decision.
2. **Second-model choice** — a comparison table, then your pick and why.
3. **Design for the pick**.
4. **Compute and GPU type**.
5. **Guards and code issues** — each with file and line where possible.
6. **ELM negative result**.
7. **Poster text**.
8. **Dated plan**.
9. **Risks and disagreements**.
10. **Unverified claims** — a list of every fact you used that you could not check.

Your final answer must be that report and nothing else.
