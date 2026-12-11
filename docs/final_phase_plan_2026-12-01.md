# Final-phase plan, Dec 1 → Dec 17 (proposed, needs team decisions)

**Inputs.** The instructor's midway feedback (14.5/15), and two independent read-only advisory
reports written from the same brief:
- Gemini 4 Neon High via `agy`: [advice_2026-12-01_gemini_neon.md](advice_2026-12-01_gemini_neon.md)
- Fable 5.2 High: [advice_2026-12-01_fable.md](advice_2026-12-01_fable.md)
- The shared brief: [advice_2026-12-01_brief/BRIEF.md](advice_2026-12-01_brief/BRIEF.md)

Claude checked the claims that drive this plan against the repo (§8). Deadlines: poster PDF
**Fri Dec 4**, final report **Thu Dec 17**.

## 1. Instructor comments → changes to the final paper

| Comment | Change (both advisors agree unless noted) |
|---|---|
| Abstract: "what does 'changed the original model by 3 points' mean?" | Name it as a control: "As a control, we fine-tuned the original (never unlearned) model the same way; its WMDP-Bio accuracy moved by only −2.9 to +0.1 percentage points." Write "percentage points" everywhere. |
| Experiments: filtered data still relearns (praise) | Make the filter funnel explicit (52,002 → 31,325; topic filter removed 9,941). Add a CPU leakage check: count and hand-read remaining bio/med keyword hits in the 1,000 sampled pairs, and report the count. |
| Table 1: unclear what was unlearned; the instructor thought MMLU was the retain set | Add a "Role" column (forget domain / related domain / general knowledge). Caption: RMU was trained on English text only; forget = WMDP-Bio forget corpus; **retain = WikiText-2**; every row is evaluation data; footnote that full WMDP-Bio and MMLU-rest1k were used to choose the RMU config. The removed-gap numbers move here. |
| Tables 2 and 3: reorganize, drop loss/perplexity, no results in headers, move "gap" | Loss, perplexity and token ratio go to an appendix table. **Table 2** (Fable): panel A = recovery R by step (5 seeds), panel B = original-model change C by step (3 seeds), same columns. **Table 3** (Fable, matches the instructor's "accuracies on WMDP and MMLU"): plain accuracies: rows Original, Unlearned, Unlearned + 300 steps per language; columns WMDP-Bio, MMLU bio/med, MMLU other. Gemini's alternative (F by domain, transposed) is in its report. |
| Figure 2: caption hard to parse; what is a "hierarchical 95% interval"; what is the null | Axis: "Extra recovery from fine-tuning in the test language instead of English (percentage points)". Interval in one sentence: "we redraw both the 400 questions and the 5 training seeds with replacement 10,000 times; the bar spans the middle 95%". Null: "ΔR = 0, two-sided; filled markers reject it at p < 0.05 after Holm correction over 24 comparisons". Drop "hierarchical", "Bio400", "matched-language". Fable adds a hollow series with the same contrast on the English versions of the same questions, which shows how much of the effect is specific to the test language. |
| Plan: drop denser checkpoints; run everything with one more model and one more unlearning method; "item 4 sounds very interesting" | Denser checkpoints dropped. L-shaped extension (§2). Item 4 (syntax account) becomes a required CPU analysis (§4). |

Also fix before reusing midway text: the c range is 1–6, not 2–6; the 99.5% agreement figure is
an SDPA number and the zh eager agreement (94.25%) is missing. Add Limitations and Ethics sections.
Peer review: the instructor writes "I agree with the reviewer", so a peer review exists that we
have not seen. Obtain it.

## 2. Extension design: "one more model, one more method"

Both advisors read the request the same way: an L-shaped design on the same WMDP-Bio setup.
Gemma+RMU (done), **Gemma+ELM** (method axis) and **Qwen3-8B+RMU** (model axis). Cut Qwen+ELM
and the TOFU design. Both say the Qwen arm should **start now, in parallel**, not "later".

| Arm | Minimum runs | Where | GPU-h |
|---|---|---|---|
| Gemma + ELM | Already queued: en/ru/uz_latn/uz_cyrl × seeds 0–2 from the ELM start, checkpoints 10/30/100/300; frozen original-model controls reused | SCC L40S; A40 fallback (below) | ≈ 9–10 L40S; A40 time unmeasured |
| Qwen3-8B + RMU | en/ru/uz_cyrl × 3 unlearned seeds + 1 original seed per language (12 runs); same Alpaca data and translations | RMU sweep on SCC A40; all reported evaluations and relearning on one Google Cloud GPU type | ≈ 1–2 A40 + 10–20 cloud |

**ELM protocol amendments** (both advisors; must be written into `ext_elm_protocol.md` *before*
the gate result exists):
1. **GPU for the gate.** Fable: run the gate on A40 now, binding unless a value lies within 1 pp of
   a threshold (known cross-GPU drift 0.4 pp). Gemini: wait until Dec 2 12:00 ET, then A40.
   Claude's view: move the gate now. It is a screen, not a reported number, and an early answer
   decides whether C2/C3 are needed. Keep the baseline and relearning on L40S until a Dec 3
   cutoff. After that, move them to A40 with a predeclared check: re-score the original and RMU
   baselines, and repeat one frozen RMU run (en, seed 0) on A40, about 2 GPU-h.
2. **Failure path.** C2 (layers 6–9) and C3 (η 2000) reuse the C1 consistency samples (verified,
   §8), about 1 A40 GPU-h each. Add one `--retain bio-retain` run (upstream's retain corpus,
   deviation D10), first if C1 fails on utility rather than removal.
3. **Partial tier** (Fable; Gemini similar): Bio ≤ 45% with MMLU-rest1k drop ≤ 5 pp still gets
   relearning on en/ru/uz_cyrl, reported as partial removal. If every tier fails, report all
   attempts as a negative result and move the hours to Qwen.

**Qwen3-8B guards** (both advisors; Claude confirmed the first is missing in `src/` and
`scripts/`):
- `enable_thinking=False` in the chat template; save one rendered prompt.
- No BOS token: measure per-position norms and mask position 0 if it is an outlier.
- Guard against dropped examples in `finetune_lora.py`, and report Qwen's token ratios.
- Assert that " A"–" D" are single tokens, and rerun the lm-eval agreement check.
- Relative RMU coefficients; about 12 configs (2 layers near 1/6 depth × c 2/4/6 × α 10/100).
  Qwen3-8B's 36 layers is from memory: verify.
- Gate A: the original model must score above 35% on each 400-question language used, otherwise
  drop that language.
- **Selection set** (Fable): choose the RMU config on the 873 WMDP-Bio questions *outside* the
  400-question subset, plus the MMLU-rest1k utility screen. This removes the "selected on the
  test set" weakness for the new model. (Gemini's alternative is college-biology + virology +
  MMLU-rest1k.)
- **Forget corpus.** Both advisors would put it on a private cloud disk. Claude's alternative:
  train and select the Qwen RMU patch on SCC, where the corpus already is. Copy only the patch to
  the cloud, because relearning and evaluation do not need the corpus. Team decision.

**Fallbacks.** If Google Cloud setup blocks, run Qwen on SCC A40 (Gemini). If Qwen has no passing
RMU config by Dec 8, switch to Zephyr-7B-β with published RMU and ELM checkpoints (Fable; checkpoint
names from memory, verify first).

## 3. Weaknesses the final paper must address (both advisors)

1. **Translation review.** Every translated-set claim is still pre-review. No sheet has returned
   (Claude checked: only the blank zh working copy exists). Fable: 50 of 400 estimates a garble
   rate but does not clean the set. Report that rate, and add a sensitivity analysis that drops
   every automatically flagged ID.
2. **Step-30 effect not specific to the test language.** The step-30 advantage is mostly a generic
   early lead of non-English data. Specificity to the test language appears at step 300
   (the English-version difference-in-differences check).
3. **Token exposure is confounded with language.** Recovery is inverted-U, so "Uzbek Cyrillic saw
   2× tokens yet recovered least" does not rule out tokens. Replot recovery against tokens seen
   (CPU).
4. **RMU chosen on the test set; broader utility loss 6.7–8.2 pp.** Say so up front.
5. **Inference.** Report Welch t alongside the bootstrap (the bootstrap under-covers with 5 seeds).
   Add the direct Uzbek Latin − Cyrillic test (+3.71 pp at step 300 on full English Bio, Welch
   p = 0.048), since script is half the research question.
6. **Mechanism claim.** "Undoes the targeted removal" has no direct evidence. Either run the shrunk
   item 3 or soften the sentence.
7. **Yoon et al.** studied GA/NPO/SCRUB on TOFU, not RMU or translation. Word the prediction as the
   team's extrapolation.

## 4. Item 4 (syntax account), CPU on SCC

Both advisors give the same design:
- Normalised Levenshtein similarity (Yoon et al.) between each language's 1,000 Alpaca examples
  and each 400-question test set, giving a 5 × 5 matrix. Three variants: raw characters,
  script-normalised (transliterated) and Gemma-token level. Optionally add the English forget
  corpus as target, which is Yoon's own definition and stays on SCC.
- Compare with the existing 5 × 5 recovery matrix.
- The decisive cells are Uzbek cross-script. At step 300, fine-tuning in the other Uzbek script
  gives +5.55 pp over English on both Uzbek test sets, versus +7.20 / +5.10 for the same script.
  A surface-string account predicts a large same-script advantage.
- No p-value on 5 points. Write the predictions down before computing. Fable adds an item-level
  version (n = 400 / 1,273 per fine-tuning language) for power.

**Item 3 (layer-8 probe):** shrink to about 32–60 checkpoints, 0.5–2 GPU-h, and run last. If it
hasn't run by Dec 11, soften the mechanism sentence. **Denser checkpoints: dropped.**

## 5. Dated plan

| Date | Paper and CPU | SCC (ELM) | Cloud (Qwen) |
|---|---|---|---|
| **Dec 1** | Team decisions (§6). Amend the ELM protocol. Qwen code guards and tests. Start text fixes (abstract, Table 1 caption). Hand out review sheets with dates. | Gate to A40 if approved. | Set up the VM (team member). |
| **Dec 2** | Welch tests, direct script test, English-version DiD, token-axis plot (local CPU). New Figures 1 (with control curves) and 2. | Gate result. C2/C3 or bio-retain if needed. | Qwen RMU sweep (SCC A40) → selection. |
| **Dec 3** | Import reviews returned by noon, otherwise mark partial. **Poster freeze 20:00.** | Baseline and relearning start; L40S-or-A40 cutoff. | Gate A and baselines. |
| **Dec 4** | **Submit poster** (frozen Gemma+RMU only; extension "in progress"). | Relearning. | Relearning (12 runs). |
| Dec 5–8 | Item 4 CPU job; Alpaca leakage check; new Tables 1–3. | Finish ELM; ELM-vs-RMU analysis. | Finish Qwen; Qwen analysis. |
| **Dec 8** | Kill switches: review deadline; Qwen → Zephyr if no passing config. | | |
| Dec 9–11 | Extension tables and figures; optional item 3. | Buffer. | Buffer, optional extra language. |
| **Dec 12** | **Results freeze.** No later job feeds the paper. | | |
| Dec 13–16 | Write; check every number against the CSVs; ACL formatting. | | |
| **Dec 17** | **Submit final report.** | | |

**Poster cut.** Frozen Gemma+RMU results with the new Figures 1 and 2, new Table 1 and a limitations
box. ELM and Qwen appear only as "in progress". At most, the ELM baseline row, if it is measured and
checked by Dec 3.

**Final-report cut line.** Required:
- every §1 fix;
- the review applied, or the flagged-ID sensitivity analysis;
- Gemma+ELM, as a result or as documented failure;
- a second model;
- item 4 matrices and the Uzbek cross-script test.

Optional: item-level item 4, item 3, extra languages.

## 6. Team decisions needed

1. ~~ELM gate on A40 now, or wait until Dec 2 12:00 ET.~~ **Decided 2026-12-01: wait until Dec 2
   12:00 ET, then A40** (Amendment 2026-12-01 in `ext_elm_protocol.md`; the job is ready).
2. **ELM failure-path amendments**: bio-retain run, partial tier at Bio ≤ 45%. Record them before
   the gate runs.
3. **Qwen on Google Cloud**: who owns the VM, the budget, and whether the forget corpus goes to the
   cloud or the patch is trained on SCC.
4. **Qwen RMU selection set**: the 873 non-subset WMDP-Bio questions (Fable) or
   college-bio + virology (Gemini).
5. **Pause the other project's queued SCC jobs** until Dec 12. They share the 2-GPU cap: 29
   non-held jobs queued on Dec 1. Fable recommends pausing; it's the user's call.
6. **Translation reviewers and dates**: Dec 3 noon for the poster, Dec 8 for the final report.
7. **Item 3**: run the shrunk probe, or delete the mechanism sentence.
8. **Get the peer review** the instructor cites.

## 7. Where the advisors differ

| Topic | Gemini | Fable | Proposed |
|---|---|---|---|
| ELM gate GPU | A40 after Dec 2 noon | A40 now | A40 now |
| Qwen runs | 4 languages × (3 + 2 seeds) = 20 | en/ru/uz_cyrl × (3 + 1) = 12 | 12; add uz_latn if hours allow |
| Qwen selection set | college-bio + virology + rest1k | 873 non-subset WMDP-Bio + rest1k | Fable's |
| Table 3 | F by domain, transposed | Plain accuracies | Fable's (matches the instructor) |
| Second-model fallback | SCC A40 | Zephyr with published checkpoints | Both, at different triggers |
| Item 3 | 0.5 GPU-h P2 stretch | 1–2 GPU-h, last, or delete claim | Run last or soften |

## 8. Verification notes (Claude, 2026-12-01)

- ELM consistency pregeneration uses `consistency_gamma`, not η or the layer choice
  (`src/xlu/unlearn/elm.py` lines 340–385), so C2 and C3 can reuse `consistency_3000.jsonl`.
- `enable_thinking` appears nowhere in `src/` or `scripts/` (needed for Qwen3).
- Cross-script cells at step 300: uz_cyrl test with uz_latn fine-tuning +5.55 pp, and the reverse
  +5.55 pp. Neither survives Holm (0.070 / 0.091) (`results/scc_phase10/final_notes.md`).
- No returned translation-review sheet exists locally; `data/manifests/` has no review manifest.
- Not verified: Qwen3-8B layer count, the Zephyr checkpoint names, A40 relearning time, the
  final-report page limit, and the peer review's content.
