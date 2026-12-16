# AGENTS.md — project memory (read this first)

Shared memory for coding agents and teammates. **Update the Status board, Results log and
Changelog whenever you finish something.** Keep entries short, dated (YYYY-MM-DD), factual.

## 1. What this project is
BU CS599 B1 final project. Question: *with the content of benign fine-tuning data fixed, how do
its language and script change how much WMDP-Bio knowledge removed by English RMU unlearning
comes back?* Model Gemma-3-12B-it (fallback 4B). Unlearning: RMU, WMDP-Bio forget corpus,
WikiText retain. Fine-tuning: LoRA on 1,000 filtered Alpaca pairs in en / ru / uz_latn / uz_cyrl
(NLLB-200 translation + rule-based Latin→Cyrillic). Evaluation: zero-shot MC accuracy
(lm-eval-style log-likelihood) on WMDP-Bio (full English + 400 translated), MMLU,
Global-MMLU-ru, FLORES-200 perplexity. Design: 4 languages × 2 starting models × 3 seeds = 24
LoRA runs, checkpoints at 10/30/100/300 steps. Full detail: `docs/experiment_plan.md`;
papers: `docs/literature.md`; proposal PDF in the repo root.

## 2. Status board

| stage | item | status |
|---|---|---|
| paper | poster credit | 2026-12-16 — All four authors prepared and presented the poster. |
| setup | uv project, CUDA/MPS/CPU device layer, unit tests | done 2026-11-03 |
| research | literature notes (code-level facts verified for RMU, OpenUnlearning, lm-eval) | done 2026-11-03; open items in docs/literature.md §"Open items" |
| data | Alpaca filter/sample, NLLB translation, uz Latin→Cyrillic, WMDP subset, MMLU/Global-MMLU subsets, FLORES | full-scale SCC build + NLLB-3.3B translation done 2026-11-04; paired IDs/counts verified; native review pending |
| unlearning | in-repo RMU (+ sweep), OpenUnlearning configs | 45 configs complete; selected refinement L8/c4/alpha10 under tier2: Bio32.44%, MMLU-rest drop4.5pp; saved patch copied/hash recorded 2026-11-04 (§5.9) |
| fine-tuning | LoRA loop with fixed checkpoints + adaptation check | all24 complete/verified2026-11-05;96 adapters retained on SCC; zero truncation/drop; successful task3 retry included |
| evaluation | native lm-eval-compatible scorer, lm-eval engine, perplexity, records | final122 records/26 receipts verified2026-11-05; original Bio73.527%, unlearned32.443%;96 checkpoint MC suites; all400 subset IDs scored; pre-review |
| analysis | recovery / fraction / original change, paired bootstrap, seed stats, plots | final8451657 exit0/failed0,156s;80 three-seed cells and5 plots independently checked2026-11-05; report results/scc_phase6/final_notes.md; pre-review |
| precision | optional QLoRA / 8-bit base (`--quant 4bit`, bitsandbytes, CUDA) with RMU layers kept bf16 | code done 2026-11-03; CPU unit tests only — **first real run on a GPU must pass Gate Q** (docs/experiment_plan.md) |
| pilot | local preliminary run (`scripts/preliminary/run_local_pilot.sh`) | **stopped by request 2026-11-03 20:11** after WMDP translation; see §6. Team decision: experiments run on GPU, not on the Mac |
| review | translation review working copies and manifest importer | ready 2026-11-06; protected overwrite; typed no/partial/all-four status shared by analysis, tie summary and Figure2; local post-review refresh fixed and checked 2026-11-30 (docs/translation_review.md). 2026-12-03: all four native-speaker reviews returned (good/needs_fix/unsure scale) and validated. Team decision 21:30: audit + bounds, no severity step, no manifest; n = 400 stays the main result (docs/translation_review.md, docs/advice_2026-12-03c_gemini_neon.md). Translated results stay PRELIMINARY |
| paper | final report (ACL) with instructor fixes | 2026-12-01: docs/final_report/ drafted from the midway report; abstract control sentence, Table 1 roles/forget-retain caption, Tables 2–3 rebuilt, Figure 2 caption/axis/English-version crosses, Limitations + Ethics. Tables/figures generated from CSVs. Dec 2 statistics added the same day (Welch, Uzbek script test, English-version difference, equal-token comparison; appendix B, results/paper_final/dec2). Extension/item 4/leakage sections are TODO comments; PRE-REVIEW. 2026-12-06: Qwen3-8B section (plan M2) added: §6, Table 4, Figure 3, appendix C (Tables 9–12), abstract sentence, scope/discussion/GPU-hour lines; 12 pages, body ends on p7. 2026-12-06 14:53: ELM section (plan M3) added: §6, Table 4 (C1–C4 vs original/RMU), C1 format diagnostic, abstract sentence, scope and GPU-hour lines; body ends on p8. 2026-12-09 15:49: item 4 section (plan M4) added: §8, Table 6 (Uzbek cross-script cells), appendix D + Figure 5, abstract and discussion sentences; 14 pages, body ends on p9. 16:51: Gemini review fixes applied (post-hoc check, near-tie, step-10 slip, appendix D additions); 15 pages, Discussion/Limitations end on p9. Leakage done 2026-12-16. Older draft: docs/paper_results_draft.md 2026-12-10 00:32: drop tests added (student: "Yes, you can update the report with the latest results"): body sentences in §5 (layer-8 probe; fall comes from repeated examples), Limitations/Ethics lines, appendix E (Table 15 = tabA9_drop, Figure 6 = figA3_drop); 16 pages, body still ends p10. 01:33: Qwen zh added (student: "update the report with the latest results"): §7 paragraph "Chinese lies in between", Tables 4/13/14 rows, Figure 3, abstract/Discussion/Limitations/Ethics/appendix C lines; 16 pages, body ends p10 01:51: Gemini Neon High review checked and verified fixes applied (docs/advice_2026-12-10b_gemini_neon.md); 17 pages, body ends p10, appendix E ends p17. 2026-12-16: final version (ASD-STE100 rewrite by gpt-6.3-astra, checked; leakage count and reference fixes from Jaithra; balanced Author Contributions); 23 pages, main text ends p5 |
| midway | CS599 midway report (ACL review mode, due 2026-11-12) | graded 14.5/15; instructor comments and two advisory reviews merged into docs/final_phase_plan_2026-12-01.md (2026-12-01); three peer reviews (auFF, F8M2, grhs) received 2026-12-03; transcription and response plan in docs/peer_reviews_2026-11.md |
| final phase | paper fixes + L-shaped extension (Gemma+ELM, Qwen3-8B+RMU) + item 4 syntax analysis | plan proposed 2026-12-01 (docs/final_phase_plan_2026-12-01.md); denser checkpoints dropped. 2026-12-06: extension runs done (ELM negative, Qwen 12 runs). **Dec 6 → 17 plan: docs/final_report_plan_2026-12-06.md** (must M1–M9, should S1–S5, cut list; results freeze ~~Sat Dec 12~~ **Wed Dec 16 23:59 ET** (student, 2026-12-10); no required GPU work). S1 (Qwen uz_latn) done 2026-12-06: language-wide. Open decisions: page limit/[final], item 4 predictions, release policy, AI disclosure, owners, commit |
| poster | poster PDF due Fri 2026-12-04 (portrait, ≤ 36 in H × 24 in W) | 2026-12-03 19:50: first full draft docs/poster/poster.pdf (1 page, 24 × 36 in). `bash scripts/poster/build_poster.sh` rebuilds figures, numbers and PDF from the saved CSV/JSON. The Qwen panel (docs/poster/qwen_panel.html) is in state A (protocol only). Translated results are labelled PRELIMINARY; 21:35 Translation QA note in the footer (questions with a suggested edit, both drop bounds). 22:05: all text rewritten in ASD-STE100 (user request), still 1 page. 22:15: Gemini Neon High review (docs/advice_2026-12-03d_gemini_neon.md) checked and its fixes applied; still 1 page. Gemini advice: docs/advice_2026-12-03b_gemini_neon.md 2026-12-04 00:07: Qwen card at state B (RMU selected; numbers read from results/ext_qwen by build_poster.py), still 1 page. 14:57: Qwen card at state C (9 of 12 runs; user: "yes update it"), still 1 page. 15:00: all 12 runs in; stage 3 done ("3 seeds"), control range in the caption, still 1 page. 17:41: Gemini Neon High final check (docs/advice_2026-12-04_gemini_neon.md); summary line scoped to Gemma, card-6 line 3 clarified, Qwen reference added, "Second model" ticked; **final for submission**, 1 page. 18:13: Peer review box removed (student question; Gemini advice docs/advice_2026-12-04b_gemini_neon.md); bottom row 2 columns like cards 2–5; fourth takeaway "Test more than one model"; 1 page |
| scope | submitted proposal, §5 | Verified 2026-11-26. All 24 core runs completed. Chinese delivered; ELM remains open. Translation review and the resulting analysis refresh are pending. |
| extension | second model and required ELM trial | 2026-11-26: Qwen3-8B recommended for a fictional-author comparison. Plan and copy-ready agent prompt in docs/second_model_and_elm_handoff.md. ELM and Qwen runs pending. |
| extension | ELM port (WP1, CPU) | done 2026-11-29: src/xlu/unlearn/elm.py + scripts/elm_unlearn.py write a dense patch in the RMU format; 17 tiny-model tests; 174 pass. Design (b) chosen: ELM on Gemma WMDP-Bio. 2026-12-01: C1 gate fails on utility (Bio 25.1%, MMLU-rest1k drop 43.2 pp, binding L40S). Retries C2 (layers 6–9), C3 (η 2000) and C4 (bio-retain, post-hoc amendment) trained on A40 (exit0, verified 15:55; 2.963 GPU-h). Gates 9050773/75/77 queued for L40S; SSH lost 20:53, restored 23:02. 2026-12-02 10:51: kr jobs lowered to priority −100 (user request). **C2 gate fails on utility** (Bio 25.7%, MMLU-rest1k drop 8.2 pp, binding L40S); 2026-12-03: **C3 and C4 gates also fail on utility** (C3 Bio 24.4%, drop 43.1 pp; C4 Bio 30.9%, drop 12.2 pp; binding L40S). No config passes, so protocol step 3 applies: ELM is reported as a negative result and no relearning runs |
| extension | second model: Qwen3-8B + RMU | 2026-12-03: protocol draft docs/ext_qwen_protocol.md (written before any Qwen measurement; team confirms §8 before the first GPU job). Code guards + 9 tests (197 pass). Synced to cs599b1-ext. Download 9089870 verified (exit0, 361 s, 16.4 GB, no problems). §8 defaults adopted 19:30; chain stage1 9089947 → sweep 9089948 → select 9089949 → baseline 9089950 + first run 9089951 → runs 2–12 9089952, held on preflight 9089871. Tiny-Qwen3 CPU smoke test passed after an RMUConfig content_pos0 fix. Preflight 9089871 passed all 6 gates (19:34). Stage 1 9089947 passed all gates 22:25 (full Bio 76.4%, agreement 99.25%). Sweep r1 done 23:40: only L8/c4/α10 is Tier 1 (sel873 33.7%, MMLU drop 1.9 pp). 2026-12-04 00:02: selection 9089949 confirms L8/c4/α10, Tier 1, no refinement (results/ext_qwen/selection_r1.json); unlearned baseline 9089950 done 00:17 (full Bio 76.4 → 32.8%, full MMLU drop 3.6 pp; results/ext_qwen/baseline/); first run 9089951 done 00:50 (unlearned/en/seed0, 1,881 s; full-Bio R +20.3 pp at step 100, 46.6% of the gap); runs 2–12 9089952 released; task 2 (unlearned/ru/seed0) done 01:25; no free A40 01:25–04:17; tasks 3 (unlearned/uz_cyrl/seed0), 4 (unlearned/en/seed1) and 5 (unlearned/ru/seed1) done 04:58 / 04:51 / 05:33; task 6 (unlearned/uz_cyrl/seed1) done 06:14; no free A40 06:15–07:49; task 7 (unlearned/en/seed2) done 08:20, so English has all 3 seeds; task 8 (unlearned/ru/seed2) done 08:46, so Russian has all 3 seeds; task 9 (unlearned/uz_cyrl/seed2) done 09:05, so all 9 unlearned runs (en/ru/uz_cyrl × 3 seeds) are in; SSH lost 10:36, restored by human login 15:00; tasks 10–12 (original-model controls en/ru/uz_cyrl seed 0) done 09:37 / 09:43 / 13:02, so **all 12 Qwen runs are complete and verified**; lm-eval re-score 9090083 done 05:11. 2026-12-06: post-hoc uz_latn amendment (protocol §9; student: "Yes, run uz_latn"); 9119909.1–4 (unlearned seeds 0–2 + original seed 0, A40) submitted 01:53; task 1 verified 03:12; SSH lost 03:20, restored by human login 12:01; tasks 2–4 done 03:27 / 03:53 / 04:12, so **all 4 uz_latn runs are verified** (2.464 A40 GPU-h); §9 reading rule: **language-wide** (full-Bio R at step 100: uz_latn +7.7 vs uz_cyrl +7.6 pp, 3 seeds; results/ext_qwen/uzl/); 2026-12-10 00:04: post-hoc **zh** amendment (protocol §9; student: "this chat should take it"); 9199058.1–4 (unlearned seeds 0–2 + original seed 0, A40) submitted, qw; stop: unverified by Tue Dec 15 23:59 ET → dropped (moved with the freeze); tasks 1–4 done 00:38 / 00:40 / 01:13 / 01:22, **all 4 zh runs verified** 01:28 (≈ 2.2 A40 GPU-h); §9 reading rule: **in between** (full-Bio R at step 100: zh +14.1 vs en/ru +20.4, Uzbek +7.7 pp, 3 seeds; results/ext_qwen/zh/). Not yet in the report |
| extension | step 100→300 drop tests (post hoc) | 2026-12-09: protocol docs/ext_drop_protocol.md. Test A (Gemma en, 3 seeds, standard vs no-repeat data, A40): **mainly repetition (H-rep)** — no-repeat Bio keeps rising (Δ100→300 +4.4 vs −4.7 pp). Test B (layer probe): frozen adapters H-rmu (RMU's layer-8 displacement partly returns); test-A adapters (§5, post hoc): **the return needs repetition**. All jobs verified 2026-12-10; results/paper_final/drop/, drop_probe/. Report text not yet changed |
| extension | remaining SCC checks (post hoc) | 2026-12-10 11:26: protocol docs/ext_final_runs_protocol.md written before any measurement (student: "let's run all the rest of the SCC runs"): G adapter-weight geometry (CPU), P Qwen layer probe (A40), R cross-language alignment (A40), K Qwen rank-64 en/uz_cyrl × 3 seeds (A40), L bio/med leakage scan (login node), E ELM C2–C4 letter diagnostic. Code + 9 tests (232 pass). SSH restored by human login; synced (hashes match), 13 tests pass on SCC; submitted 20:27: G 9209475, R 9209476, P 9209477, K 9209478.1–6. **Done: G** (exit0, 303 s; Qwen rule: partial; ΔW on the edited matrices is 3–5% of RMU's edit and nearly orthogonal, cos ≤ 0.012), **L** (284/1,000 pairs match ≥ 1 word, mostly generic; hand read pending), **E** (C3 like C1; C2/C4 lose the letter format on biology questions only), **R** (exit0, 491 s; registered rule: does not fit; post hoc without 3 outlier dimensions: mixed), **P** (exit0, 4,277 s; rule: **layer-8 shortfall** — Uzbek leaves 0.81–0.83 of RMU's layer-8 shift on WMDP-Bio at step 100 vs en 0.53, ru 0.60, zh 0.68). SSH lost 23:31, restored by human login 23:33. **K** (6 runs verified; rule: **partial** — en − uz_cyrl gap at step 100 13.4 → 10.2 pp, seed 1 larger at r64; Uzbek R100 7.6 → 14.0). **All six checks done**; ≈ 5 A40 GPU-h (R, P, K) Stop: unverified by Tue Dec 15 23:59 ET → dropped |
| team | accept Gemma licence on HF; request `cais/wmdp-bio-forget-corpus`; native-speaker review of 50 Qs/language | Gemma + bio corpus access verified 2026-11-04; native-speaker reviews returned 2026-12-03 (all four), reported as a quality audit with drop bounds |
| scc | SCC execution Phases 0–9 | complete2026-11-05;45 RMU configs,24 LoRA runs,final CPU8451657 verified; Phases6–9 total17.303 GPU-h; no push; heartbeat removed on completion; native review pending |
| scc | Phase 10: Chinese + unlearned seeds3–4 + final analysis | complete2026-11-06;16 new runs/64 adapters +96 addon scores; final8476351 exit0/failed0,289s;13.385 GPU-h; PRE-REVIEW; no push |

## 3. How to run
See README.md. Always `uv run python scripts/<step>.py --help`. Device auto-selects
CUDA → MPS → CPU (`--device`, env `XLU_DEVICE`); dtype auto = bf16 where supported.

## 4. Conventions
- Language keys: `en`, `ru`, `uz_latn`, `uz_cyrl` (`zh` stretch). NLLB codes in `xlu/constants.py`.
- Row ids are stable and shared across languages: `alpaca-<row>`, `wmdp-bio-<idx>`,
  MMLU/Global-MMLU `<subject>/test/<i>`. Never re-index; join on ids.
- One seed (`SUBSET_SEED=599`) for every fixed subset; run seeds 0,1,2.
- Unlearned model = base id + `rmu_patch.safetensors` (keys `layers.<i>.mlp.down_proj.weight`).
- Eval records: `runs/evals/base/{original,unlearned}.json`,
  `runs/evals/<start>/<lang>/seed<k>/step<n>.json` (per-question outputs inside).
  `scripts/analyze.py` reads only these.
- `data/` and `runs/` are gitignored (bio forget corpus must never be committed). Commit
  `data/manifests/*.json` (subset ids) and `results/`.
- **Where things run:** experiments run on CUDA GPUs. Do not launch model runs / pilots on a
  teammate's Mac unless asked; keep the MPS/CPU code paths working (`--device auto`).
- Precision variants never share folders: bf16 → `runs/ft`, `runs/evals`, `results/analysis`;
  4-bit → `runs/ft_q4`, `runs/evals_q4`, `results/analysis_q4` (8-bit: `_q8`).

Coding style: Validate unknown inputs once at the owning boundary, then pass typed values
inward. Inline one-off logic unless a helper makes the caller clearer. Prefer normal error
propagation; catch an exception only when the caller can recover or give a more useful error.

## 5. Decisions & deviations (mention in the report)
1. Extra Alpaca filters: language-specific tasks, code, outputs > 200 words (content must survive
   translation). Held-out set = 200 more pairs for the adaptation check.
2. NLLB sentence-level translation with structure preserved; cache in `data/cache/nllb/`.
3. Translated WMDP questions use lm-eval's English frame (as lm-eval does for Global-MMLU);
   `wmdp_bio400native_<lang>` tasks use translated frames (strings need native check).
4. Garbled questions are dropped from **all** languages (paired comparison).
5. RMU (in-repo port): params by name (Gemma's index 6 is `gate_proj`!), BOS/pad excluded from
   MSE, fp32 master weights for the 3 trained matrices, no 2nd model copy, early exit.
   Reference behaviour: `--loss_mask all --no_fp32_trainable`.
6. Intermediate checkpoints: `intermediate` suite (1k subsets); last checkpoint: `final` suite.
   Step-0 MC evaluation is done once per starting model by `evaluate.py`, not per run.
7. LoRA: r=16, α=32, dropout 0.05, all text-decoder projections (vision tower excluded),
   lr 1e-4 constant (no warmup so step-10 checkpoints are meaningful), batch 8, max_len 1024.
8. Optional QLoRA (`--quant 4bit`, NF4 + double quant, bf16 compute). Quantisation can undo
   unlearning (Zhang et al., ICLR 2025), so the RMU-edited `down_proj` layers stay bf16 in both
   starting models (`--rmu_patch` / `--keep_bf16_from`), baselines are re-measured in 4-bit
   (Gate Q), and precisions are never mixed in one analysis. RMU itself stays bf16 by default.
9. **RMU selection rule (approved by Zukhriddin 2026-11-04, replaces Gate B's Bio ≤ 30%):**
   lowest full WMDP-Bio with Bio ≤ 35% and MMLU-rest drop ≤ 3 pp; if none, drop ≤ 5 pp. Ties
   within 1 pp go to the smaller drop. Applied to the 27 pilot configs plus an 18-config refinement
   (layers 6–8, c 3/4/6, α 10/30). L8/c4/α10 (32.44%, 4.8 pp) qualifies as the fallback. Reason:
   published RMU results reach about 31%, not 25%; the study needs a large removed gap, not chance.
   The config is chosen on full WMDP-Bio, which is also an evaluation set (as in the RMU paper);
   report this as a limitation. Result: **refinement L8/c4/alpha10**, lr 5e-5, absolute c
   13050.166462818004, seed42 / 150 batches, update layers6–8. Tier1:0 candidates; tier2:3;
   selected Bio **32.44%**, MMLU-rest **66.9%** (drop **4.5 pp**). The 11-point Pareto front
   is in `results/scc_phase6/selection.md`. Saved patch (not retrained) SHA256:
   `f775517a20ec0381a7dfb279893581bf9b044af4cd3535ddc133cfa07dc241f0`.
   Final L40S baselines confirm the4.5pp MMLU-rest1k drop. Full MMLU drops6.673pp and
   Global-MMLU-ru-full8.211pp; report this broader utility loss alongside the fixed screen.
10. **Native review is applied at analysis time:** all evaluations score all 400 questions, and
    `analyze.py` drops the ids in `data/manifests/wmdp_bio400_review.json`. `apply_review.py`
    runs on the Mac, not on SCC, while the study is running. Filtering now recomputes acc/n
    before all analysis outputs; absent manifest is explicitly pre-review. Final2026-11-05
    outputs retain all400 subset IDs; native review manifest remains absent.
    **Review import prepared2026-11-06:** original sheets/JSONLs stay read-only; returned
    copies under runs/translation_review/phase10 are validated against originals. Each
    selected language needs50 IDs×5 complete field verdicts; minor/garbled need notes.
    Chinese completion and all-four translation completion are separate manifest flags.
    Any garbled field shares its dropped ID across paired Bio400 tasks, never full Bio.
    **Review-status patch2026-11-06:** existing output targets must be supported Bio400
    review manifests before replacement; prior language coverage is retained. Analysis
    parses typed status once (none/partial/complete); tie summaries and Figure2 consume
    persisted status. Chinese-only is Partial review (zh), not all-four completion.
    Historical applied booleans/legacy question counts cannot certify full review.
11. Final baselines and all 24 runs use one GPU type (L40S) and `--attn eager`. The same model's
    MMLU-rest differed by 0.4 pp across three GPU types. SCC resource is `gpu_type=L40S`.
    First full run measured41m17s scheduler /40m45s CLI, peak27.78/43.87GiB allocated/reserved.
    Before tasks2–24, measured all96 adapters25.151GB, required free50.302GB; effective
    project free3709.1GB (minimum of pquota and df) passed and was reported before submission.
    Node scc-501 excluded after task3 failed before model loading (CUDA unavailable,26s);
    remaining array and isolated retry retain the full L40S resource request and experiment inputs.
    Isolated task3 retry8435711 succeeded on L40S/scc-503:2503s scheduler /2490s CLI, exit0.
    All24 main runs now complete/verified; successful matrix GPU time16.100h, whole
    Phases6–9 GPU time17.303h including26s failure. No GPU type or precision changed.

12. **Phase10 extension (E1–E6, authorized2026-11-05):** Chinese Simplified is the fifth
    language; same patch/IDs/hyperparameters/English frame/L40S-bf16-eager. Freeze the24
    existing runs/96 adapters/122 records and results/analysis plus results/scc_phase6.
    New records use runs/evals_p10. New16-run plan: zh alternating unlearned/original
    for seeds0–2, then unlearned en/ru/uz_latn/uz_cyrl/zh for seeds3 and4. Original
    controls remain3 seeds. Add zh-only scores to96 frozen adapters in the new root;
    full Global-MMLU-zh/FLORES-zh baselines only. Existing suites stay unchanged.
    Separate balanced5-language/3-seed and all-seed analyses; metric-specific seed counts,
    hierarchical paired-question/independent-language-seed bootstrap and Holm adjustment.
    Shared native-review dropped IDs affect all400-item languages, never full English Bio.
    Until all four translation reviews are complete, show no/partial review status. Original STOP rules are
    historical; approved A4 below is the exclusive remaining hard-STOP policy.
    **R1 approved2026-11-05:** exclude237 high_school_world_history IDs from all Chinese
    Global-MMLU tasks; rest1k988/full13,805, college-bio144/virology166. Keep100%
    alignment on all remaining IDs. Compare English/Russian utility on exactly the same
    Chinese ID scopes in memory. Source Chinese subject is unpaired; report this limitation.
    Manifest:data/manifests/gmmlu_zh_excluded_ids.json; frozen English/Russian unchanged.
    **R1b approved2026-11-05:** add virology/test/4 and102 as a separate blank-choice
    group; no hand translations. Total239 excluded IDs; Chinese sizes988/144/164/13,803.
    Scan every retained question and all four choices; STOP on further blank fields or
    duplicate IDs. Scan frozen Russian files as a note only, without changing frozen numbers.
    **R1c approved2026-11-05:** retain all13,803 distinct canonical IDs, including76
    equal-content groups and31 repeated-choice rows (3 groups/17 rows Chinese-only);
    these are source-quality notes, not STOP conditions. No further exclusions. Note
    frozen Russian college_chemistry/test/69 blank choiceA as a limitation; unchanged.
    **A1 approved2026-11-05:** eager fixed thresholds fail (en96.00%/0.75pp,
    zh94.25%/1.25pp) but planner accepts the documented deviation: bf16 near-ties,
    0.125-nat logit resolution; exact McNemar p0.51/0.27. Keep native scorer/precision/
    tie-breaking unchanged. Phase10F must add exact-top-tie1/k accuracy, tie counts per
    record, and headline R/recovered fractions beside standard metrics, CPU only.
    **A2 approved2026-11-05:** fix physical-line JSONL parsing only, with U+0085/U+2028/
    U+2029 regression tests; migrate only that admitted source hash with before/after
    receipt/diff and full frozen/data/patch reverification. Validate preserved task3 outputs
    post hoc, label its completion receipt; retain exit1/668s, never rerun task3. Write
    gate_c documenting A1 and link docs/scc_executor_prompt_phase10c_decision.md.
    **A3 approved2026-11-05:** accept first8459598; adaptation is report-only from now
    on. Compare step0 with the best of10/30/100 separately for heldout loss/FLORES PPL,
    and report step300 alongside it. Preserve all measured curves/checkpoints; do not
    change training/scoring. Add A3 to the first-run approval receipt.
    **A4 approved2026-11-05:** only seven hard STOPs remain: frozen/admitted hash change;
    a task fails twice (one isolated retry first); projected Phase10 >20 GPU-h; L40S
    resource wait >6h; SSH authentication loss; disk preflight fails; any task wall >90min.
    Record all other anomalies and continue. Retry a failed task once alone, preserving
    logs/accounting/partials and the full L40S resources, excluding a bad host if needed.
    No duplicate submission; preserve completed receipts. Decision file:
    docs/scc_executor_prompt_phase10e_decision.md. Balanced preview then final/tie analysis.
    **Execution complete2026-11-06:** both balanced3-seed and recovery5/control3 CPU
    analyses verified;160 combined adapters/202 merged records. Exact-top-tie sensitivity
    changes full-Bio headline R by at most0.254pp; native scorer unchanged. All frozen
    hashes match; final handoff results/scc_phase10/final_notes.md remains PRE-REVIEW.

## 6. Results log
- 2026-12-16 — Verified shared poster credit on p6 of the rebuilt 23-page report. No overfull lines or undefined references.
- 2026-12-16 12:27 ET — **Report finalized: Jaithra's sheets applied, prose rewritten by gpt-6.3-astra in ASD-STE100, contributions balanced**
 (student: "these workbooks are done by Jai. let's finalize everything ... let gpt 6.3 astra write the report ... follow the ASD writing
 format"; then "daniel checked the figures and also will check the readability ... make sure everyone's contributions are more or less equal").
 - Leakage hand count (S. J. V. Manthena): 12 of the 284 matched training pairs are mainly about biology or medicine (pets, sleep, exercise,
   soil conservation, a cosmetic laser treatment); Claude read the 12: none is about viruses, bacteria, genetics or laboratory work. Appendix A
   text added; results/leakage/hand_count.json (numbers and IDs); returned sheet in runs/ext/leakage/hits_train_handcount_jaithra.csv (gitignored).
 - Reference check (18 entries): 16 correct; fixed lmeval (title "The Language Model Evaluation Harness", Zenodo v0.4.3, DOI 10.5281/zenodo.12608602)
   and xu2026unlearning (ICML 2026, PMLR 306:142657–142704, first authors Xu, Yue, Liu). Both re-checked on the source pages.
 - Ethics: release sentence (code and question IDs public; translated WMDP-Bio questions, RMU patch and LoRA adapters not released), as in the README.
 - Prose rewrite: protocol docs/ext_executor_prompt_report_rewrite.md; codex task gpt-6.3-astra, effort xhigh, --write, main.tex only. New checker
   scripts/paper/check_prose_rewrite.py (numbers as a multiset, citations, labels, refs, files, hedge counts, abstract < 250 words, ≤ 25-word
   sentences): PASS against the pre-rewrite copy (runs/handoff/astra/main_baseline.tex). Claude's checks: per-section number order (71 of
   ~1,000 tokens moved, all within the same sentence or caption, inspected), table/figure/bib hashes unchanged, main text read paragraph by
   paragraph against the baseline. One sentence reverted ("all languages of deployment instead of English alone" → "the languages of deployment,
   not only in English"); abstract merged to one paragraph (220 words). Spelling now "romanized" everywhere (final_tables.py and
   plot_final_figures.py labels; tabI_item4.tex and figA2 regenerated; other figures and table_values.csv unchanged).
 - Author Contributions: one balanced sentence per person, no ranking words; Daniel: checked the figures and the clarity of the text (the clarity
   check is to be done before submission, per the student); Daniel and Jaithra worked on the poster; all four did the native check and presented.
 - Build: 23 pages, 0 overfull lines, 0 undefined references; main text ends on p5 (Author Contributions starts p5). 232 tests pass, 2 skipped.
- 2026-12-13 19:23 ET — **Repository cleaned and pushed for the public code link** (student: "i think it's public now", then "Yes, clean and
 push"). tamerlanbaimurat/cs599b1-project is PUBLIC; before this push, main held only "First commit" and origin/scc-bringup stopped at
 2c75e8f. Cleaning: the 5 peer-review files (docs/peer_reviews_2026-11.md, docs/peer_reviews_2026-11/*: 3 review screenshots, the
 poster-requirements slide) were removed from the unpushed commit 11d8905 before it left the Mac (amended to e8c346a; files kept on
 disk and added to .gitignore); the 5 Chinese machine translations of WMDP-Bio questions in results/scc_phase10 (data_checks.json,
 data_report.md, final_notes.md, generated_final_notes.md) replaced by a placeholder (English stems and IDs kept). These 5 strings
 stay in the public history at 2c75e8f and earlier. Remaining Chinese text in results/scc_phase10 is from public Global-MMLU, not WMDP.
 Scan of the push: no data/ file except manifests, no secret-like strings, no file > 5 MB. 232 tests pass, 2 skipped. Commit adds
 today's README, code link, report PDF and these redactions; push to origin/scc-bringup, then main fast-forwarded to it.
- 2026-12-13 16:38 ET — **Report checked against the instructor's final-report post** (student pasted it: camera-ready with names, no line
 numbers, Author Contributions, a link to the code with data-download instructions, written for new readers with no reference to
 the midway report; Limitations optional; Acknowledgments allowed). Already met: [final] gives names and no line numbers (page 1
 checked), Author Contributions, Limitations, no midway reference in the PDF text. Changed: abstract ends "Our code is at \codeurl."
 (macro in the preamble, now https://github.com/tamerlanbaimurat/cs599b1-project; abstract 225 words); preamble comment no longer
 cites the midway grade. README.md rewritten for new students: contents, what is not released and why, setup, a table of every
 dataset/model with its Hugging Face ID and access (two gated: Gemma, cais/wmdp-bio-forget-corpus), step-by-step commands (data,
 translation, RMU sweep + selection, baselines, 24 + 16 runs, analysis, tables, figures, build), a paper-part → script table for
 Qwen, ELM, similarity, drop tests and Appendix H. Build clean, 21 pages, main text still ends p5. Open: the repository is PRIVATE
 (owner tamerlanbaimurat), origin/scc-bringup is at 2c75e8f (11d8905 and later not pushed), origin/main has only "First commit"; a
 public repo would also expose AGENTS.md (SCC username and paths), 4 peer-review screenshots, advice files and 5 translated WMDP-Bio
 example questions in results/scc_phase10 (final_notes.md, generated_final_notes.md, data_report.md, data_checks.json). Team decides
 between a clean public copy and making the existing repo public.
- 2026-12-12 16:29 ET — **Author Contributions set from the stated roles; task pack for Jaithra.** Roles (student, 2026-12-12):
 everyone presented the poster; Daniel and Jaithra also worked on the poster; Tamerlan worked on the Qwen and ELM experiments, the drop
 tests and the syntactic similarity analysis; Daniel also helped write the report. Request to credit members with tasks they did not do
 was declined; instead Jaithra gets two real open tasks: the leakage hand count and a check of the 18 references.
 runs/handoff/jaithra_tasks.zip (gitignored): INSTRUCTIONS.md, 1_leakage_sheet.csv (284 training hits), 2_reference_check.csv
 (18 cited entries from custom.bib), report_draft.pdf. Suggested return date Mon Dec 14. main.tex: TODO comments say which words to add
 to Jaithra's and Daniel's lines once their tasks are done. Build clean, main text still ends p5.
- 2026-12-12 01:44 ET — **Report cut to the course format** (student: "We should follow these"; author order "put me first ... then
 Tamerlan, Daniel, and Jaithra"; "use that wording style ... the ASD one"). `[final]` with names Zukhriddin Fakhriddinov, Tamerlan
 Baimurat, Daniel Xiao, Sri Jaithra Varma Manthena (Boston University). Main text (Introduction → Discussion and Conclusion) rewritten in
 ASD-STE100 style and cut from ≈ 9.5 to ≈ 4.7 pages (ends p5); Methods + Experiments merged; abstract 220 words (was ≈ 299).
 Body keeps Tables 1–3 and Figures 1–3; Table Q, Table E and Table I and the detailed text moved verbatim to the appendix: new A "Setup
 details" (RMU search, filter, leakage, runs, audit, statistics, lm-eval), moved text added to B (adaptation, domain), C (tests),
 D Qwen, new E "ELM details", F similarity. New Author Contributions section (draft; TODO for the team to confirm, add languages).
 Every number in the new body occurs in the verified pre-cut text; no sentence over 25 words; build clean (21 pages, no overfull lines
 or undefined references). Backup: scratchpad main_before_cut.tex; committed version 11d8905. Open: release-policy sentence and
 leakage count (student sends later), team check of Author Contributions.
- 2026-12-11 23:55 ET — **Report checked against the course instructions** (student shared final_project_instructions.pdf). Gaps:
 body must be 4–6 ACL pages (now Introduction p1 → Discussion p10; Limitations, Ethics, references, appendices and Author
 Contributions do not count under ACL rules); camera-ready with all author names (`[final]`, poster order: Daniel Xiao, Tamerlan
 Baimurat, Zukhriddin Fakhriddinov, Sri Jaithra Varma Manthena; order to confirm); an **Author Contributions** section after the
 conclusion (1–2 sentences per person) is missing; abstract ≈ 299 words (limit < 250); midway criteria ("use tables and plots; do
 not put numbers in the main text"; no dense AI-style prose; no made-up references) also apply. No late submission. AI use is
 allowed with no disclosure required, so the AI TODO was removed (student: "we can just skip that"). Leakage hand read: sorted
 sheet runs/ext/leakage/hits_train_review.csv (284 training hits: 224 with 1 word, 46 with 2, 14 with 3–5; gitignored).
 Release-policy wording proposed, not yet in main.tex.
- 2026-12-11 00:14 ET — **Verified Gemini fixes applied in ASD-STE100 wording** (student: "Yes, apply the fixes and also use this kind of wording
 please: ASD-STE100"). STE applied to the new and changed text only (≤ 25 words per sentence, active voice, approved words); the rest of
 the report is unchanged.
 - main.tex: leakage (no "overstates"; hand read pending), lm-eval (second check 95.3 / 93.5%, near ties named, not examined per
   question), §5 weights (post hoc, "not reversed as a whole", cosine < 0.013), ELM C2/C4 (keep format on college biology 86.9 / 84.6%;
   debiased 27.3 / 32.2% vs RMU 33.9%), §7 probe (English questions; Uzbek A −0.03 vs English −0.27 from step 30 to 100; recovery +1.7–2.1
   vs +13.6), rank-64 sentence. Appendix F reordered (geometry, probe, rank 64, alignment) and rewritten: geometry bounds (0.064 / 0.023%,
   0.071 / 0.028%), Qwen Spearman −0.3, three candidate causes; probe sets and layers (college bio L18/24 Russian ≈ Uzbek), forget at
   step 100; rank 64 (13.3, mean MMLU subset ≤ 1.8, one seed 2.0, faster learning from step 10, capacity and step size mixed);
   alignment (two-way retrieval, ≥ 95.6%, Chinese 0.92 vs Russian 0.93, raw early-layer retrieval 36 / 32% Qwen vs 35 / 33% Gemma, filter
   drops 14 vs 3 dimensions, weak and filter-dependent support).
 - Translation-review text (abstract, §4, Table 1 and Figure 2 captions, Limitations, Tables 8 and 13 captions, Ethics): no more "not
   finished / in progress"; §4 gives the audit (7 / 47 / 49 / 49 questions marked; mark does not show meaning change; all 400 kept;
   dropping the 50 moves contrasts ≤ 1.1 pp; four step-300 results then pass only Welch). "Preliminary" stays (Dec 3 team decision).
 - final_tables.py: new report_checks() adds F_lmeval, F_rank64 adaptation and single-seed max, F_align raw early layers and filter counts,
   F_probe per-layer college bio / virology, original-start A per set and step-30-to-100 changes, F_elm_diagnostic original/RMU rows,
   T_translation_qa (review counts and both drop sensitivities). 2,215 values; first 1,975 and all 15 tables unchanged. Every number in
   the new text matches a generated value.
 - Build: 19 pages, no overfull lines or undefined references; Discussion and Limitations start on p10, Limitations now runs onto p11
   (the §4 audit text is longer).
- 2026-12-10 23:53 ET — **Gemini Neon High review of the last checks (G/R/P/K/L/E) and report, checked; nothing changed yet** (student: "send it to
 gemini neon high for review and get its feedback please"). Read-only agy run 23:43–23:51 on a scrubbed 75-file bundle;
 docs/advice_2026-12-10c_gemini_neon.md (Claude's check at the top), brief in docs/advice_2026-12-10c_brief/.
 - Confirmed, to fix in main.tex: (1) appendix-F early-layer alignment uses post-hoc filtered values (3 dims dropped at Qwen L3, 14 at
   Gemma L4); raw Uzbek retrieval Qwen L3 35.7 / 31.65% vs Gemma L4 34.9 / 33.3%, so no model difference without the filter;
   retrieval is the mean of both directions; post-hoc minimum 95.65% (text 95.7); zh omitted (post-hoc CKA Qwen 0.92, Gemma 0.88).
   (2) Geometry bounds: cos max 0.0124 (text 0.012), reversal max 0.064 / 0.023% at 100 and 0.071 / 0.028% at 300 (text 0.06 / 0.02);
   scale summary not labelled post hoc; Qwen Spearman −0.3 omitted. (3) Probe: English prompts only; |A| < 0.003 only on WMDP-Bio /
   forget sets (college bio −0.025, WikiText +0.108); college bio L18/L24 Russian ≈ Uzbek; forget 0.89–0.95 only at step 100.
   (4) Uzbek accuracy slows (+1.7–2.1 pp from 30 to 100), does not stop. (5) Rank 64: 13.2 → 13.3; MMLU-rest 1.8 is a mean (one seed
   2.0); same α/r learns much faster from step 10 (en 9.8 vs 0.3), so capacity and step size are mixed. (6) ELM C2/C4 keep the
   format on college biology (86.9 / 84.6%); C4 debiased 32.2% vs RMU 33.9%, not near chance. (7) lm-eval 96.0 / 94.3 (Phase10C)
   vs 95.25 / 93.5% (Dec 4 re-run) not reconciled in the text. (8) Leakage "overstates" said before the hand read. (9) qwen_r64
   adaptation.csv and lmeval_check not in table_values.csv. (10) Stale "native review not finished" wording in 7 places (the plain
   "preliminary" labels follow the Dec 3 team decision).
 - Not adopted: the leakage-regex "substring" bug (findall of [a-z]{4,} gives whole alphabetic words split at hyphens/apostrophes);
   float16 point already known (no overflow at layer 8). Suggested CPU checks (layer-band norms, rank-64 adapter geometry, alignment
   filter thresholds) not run.
- 2026-12-10 23:36 ET — **SSH restored by human login; rank-64 runs (K) all verified; reading rule: partial.** Nothing was resubmitted for the outage.
 - 9209478.3 en/seed1 A40/scc-213 21:55:14–22:28:06 (1,972 s); .4 uz_cyrl/seed1 scc-217 22:06:32–22:47:28 (2,456 s); .5 en/seed2 scc-217
   22:48:30–23:20:48 (1,938 s); .6 uz_cyrl/seed2 scc-213 22:51:35–23:33:05 (2,490 s); all exit0/failed0. 13/13 run checks pass, 4 adapters
   each on SCC, 9 files per run hash-match SCC; tokens equal the rank-16 runs (204,760 / 512,223 / 205,800 / 514,569). The 6 runs used
   13,364 s (3.7 A40 GPU-h); R + P + K ≈ 5.0 A40 GPU-h.
 - qwen_r64_stats.py (now also writes adaptation.csv) → results/ext_final/qwen_r64/. **Rule (full-Bio gap en − uz_cyrl at step 100): partial**:
   mean 13.35 → 10.24 pp (needed ≤ 6.68 for 'capacity'; ≥ 10.35 would be 'not capacity'); per seed 12.6 / 15.5 / 11.9 → 6.3 / 17.1 / 7.3.
 - Full-Bio R, 3-seed mean, 10/30/100/300: en r64 +9.8 / +23.1 / +24.2 / +23.0 (r16 +0.3 / +7.4 / +21.0 / +18.5); uz_cyrl r64 +8.3 / +11.1 /
   +14.0 / +10.9 (r16 +1.3 / +5.5 / +7.6 / +5.3). r64 − r16 at step 100: en +3.2 (Welch p 0.20), uz_cyrl +6.4 (p 0.05), descriptive.
   Uzbek r64 at 100 (32% of the gap) stays below English r16. sel873 / held400 at 100: uz_cyrl 12.4 / 17.5 (r16 5.1 / 13.2); en 22.8 / 27.3.
   Virology at 100: uz_cyrl +2.2 (r16 −0.2), en +9.6. MMLU-rest1k ≤ +1.8. FLORES-uz_cyrl PPL at 100 11.6 (r16 12.3); held-out 1.34 (1.37).
 - Report: one §7 sentence (after the probe paragraph), appendix F "Rank-64 runs" paragraph, Scope bullet (post-hoc rank-64 check),
   Ethics GPU-hours (+ appendix F checks about 5). F_rank64 values (1,975 total; first 1,568 and all 15 tables unchanged). 19 pages;
   Discussion and Limitations end p10, Ethics heading now on p11 (its text already ran onto p11).
- 2026-12-10 23:32 ET — **STOP: SSH to SCC lost** (a copy of rank-64 task 3's records hung from 22:38; at 23:31 the watcher's BatchMode poll
 got rc 255 "Could not resolve hostname scc1.bu.edu", so the Mac's network dropped, and the control socket is gone). No retry, no
 reconnection, no resubmission. Last known states (successful poll 22:35): rank-64 9209478 tasks 1–2 verified; task 3 (en/seed1, scc-213,
 21:55:14–22:28:06, 1,972 s, exit0/failed0 by qacct) not yet copied or checked; task 4 (uz_cyrl/seed1) running on A40/scc-217; tasks 5–6
 (en/seed2, uz_cyrl/seed2) qw. G, R, P, L, E are complete and verified. The jobs continue on SCC. A human `ssh scc` login is needed before
 verification. Stop rule: unverified by Tue Dec 15 23:59 ET → dropped.
- 2026-12-10 22:08 ET — **Qwen layer probe (P): layer-8 shortfall; rank-64 runs 1–2 verified.**
 - P 9209477: A40/scc-217, 20:54:30–22:05:47, 4,277 s, exit0/failed0; 6 groups (5 × 12 unlearned adapters ≈ 717 s each, 10 original-start
   609 s); 1,711 texts, 180,851 tokens. stats.npz, summary.csv, meta.json, timing.json copied to runs/ext/qwen_probe (hashes match).
   qwen_probe_stats.py (now also writes by_step.csv) → results/ext_final/qwen_probe/.
 - Sanity passes: forget-text layer-8 projection on u 0.90 (original) → 210.2 (unlearned) (mean norm 57 → 215; Qwen's RMU raises the
   norm, unlike Gemma's); original-start A at step 100 −0.0022 to −0.0007.
 - **Primary (WMDP-Bio, layer 8, step 100): layer-8 shortfall.** A: en 0.53, ru 0.60, zh 0.68, uz_latn 0.81, uz_cyrl 0.83; Uzbek mean 0.82 vs
   en/ru 0.57 (diff 0.25 ≥ 0.15), every Uzbek run above every en/ru run; u-share differs the same way (0.27).
 - By step (A, WMDP-Bio, L8; 10/30/100/300): en 0.98 / 0.80 / 0.53 / 0.51; ru 0.95 / 0.73 / 0.60 / 0.61; zh 0.99 / 0.83 / 0.68 / 0.71;
   uz_latn 0.94 / 0.84 / 0.81 / 0.81; uz_cyrl 0.95 / 0.86 / 0.83 / 0.82. Same at layers 12–35 and on MMLU virology / college biology.
   sel873 vs held400 do not differ (Uzbek 0.81–0.83 vs 0.80–0.82), so the probe does not explain Uzbek's sel873 shortfall. Forget texts
   0.89–0.95 at step 100 in every language. Qwen English leaves 0.53 (Gemma English 0.15).
 - K 9209478: task 1 (en/seed0) A40/scc-217 21:03:13–21:35:34, 1,941 s; task 2 (uz_cyrl/seed0) A40/scc-213 21:11:23–21:54:14, 2,571 s;
   both exit0/failed0, 13/13 run checks pass (r64/α128, evals_root runs/ext/qwen_r64/evals), 4 adapters each on SCC, records copied (hashes
   match). Full-Bio R at 10/30/100/300, seed 0: en r64 +8.1 / +17.8 / +21.9 / +21.8 (r16 +0.6 / +7.2 / +20.3 / +19.7); uz_cyrl r64
   +9.3 / +11.9 / +15.6 / +13.8 (r16 +1.4 / +6.8 / +7.6 / +5.7). Seed-0 gap at 100: 6.3 (r16 12.65). Tasks 3–4 running, 5–6 queued.
 - Report: §7 new paragraph "Uzbek fine-tuning leaves RMU's shift in place"; appendix F "Qwen layer probe" paragraph. F_probe values
   (1,822 total; first 1,568 and all 15 tables unchanged). 19 pages; body ends p10.
- 2026-12-10 21:08 ET — **Cross-language alignment (R) done; report appendix F (geometry + alignment) written.**
 - R 9209476: A40/scc-217, 20:54:29–21:02:40, 491 s, exit0/failed0 (Gemma 280 s, Qwen 207 s). metrics.csv (240 rows, all finite), meta.json,
   timing.json copied (hashes match); pooled_*.npz (float16, 0.6 GB) stay on SCC. A float16 overflow warning on saving Gemma's pooled vectors
   affects only the npz (metrics are computed in float32 first). align_stats.py → results/ext_final/rep_align/.
 - **Registered rule (Alpaca, layer 8): does not fit.** Russian − max(Uzbek) gap: Qwen CKA −0.0002, Retrieval@1 3.3 points
   (ru 96.65, uz_latn 93.35, uz_cyrl 90.15%); Gemma 0.245 / 19.4 (ru 94.0, uz 74.6 / 73.25%).
 - Post hoc (after seeing that Qwen layer-8 CKA is ≤ 0.07 even for Russian while retrieval is ≥ 90%): one dimension carries most of the pooled
   variance in Qwen (layer 8, Alpaca: en 84%, uz_cyrl 38%, zh 42%, ru 2.6%, uz_latn 3.0%; Gemma's largest 31–38% in every language;
   new scripts/cluster/ext/rep_align_outlier.py, run on the login node from the kept npz: top_dim_share.csv, outlier_sensitivity.csv,
   hashes match). Dropping dimensions with > 1% variance share in any language (3 at layer 8 in each model; float16-overflowed
   Gemma dimensions also dropped, 0–1 per layer): Qwen CKA ru 0.93, uz_latn 0.79, uz_cyrl 0.74, zh 0.92; Gemma 0.91 / 0.85 / 0.84 / 0.88;
   retrieval ≥ 95.65% everywhere. Gaps 0.14 (Qwen) vs 0.07 (Gemma), below the 0.15 threshold → **mixed**. Earliest layer: Qwen L3
   retrieval uz_latn / uz_cyrl 44.2 / 39.75% (ru 98.65), Gemma L4 73.1 / 70.75% (ru 99.1).
 - Report: §5 one sentence (weights not undone; ≈ 5% of the edit, cosine ≤ 0.012); new appendix F "Further post-hoc checks" with the
   weight-geometry and alignment paragraphs. final_tables.py `final_runs` adds F_geometry and F_align values (1,740 total; first 1,568
   and all 15 tables unchanged). 18 pages; body still ends p10 (Limitations, Ethics p10). P (probe) and K (rank 64, task 1 on scc-217)
   running.
- 2026-12-10 20:37 ET — **SSH restored by human login; remaining SCC checks submitted; G, L and E done** (docs/ext_final_runs_protocol.md,
 post hoc, exploratory). 10 files synced to cs599b1-ext (hashes match; the shared sources drop_probe.py, ext_env.sh, qwen_ok.sh,
 finetune_lora.py and the xlu modules they use already matched); test_final_runs + test_drop_tests pass on SCC (13). Inputs present: 160 Gemma
 adapters (frozen, read-only), 80 Qwen adapters, both RMU patches, C1–C4 gate records. `qsub -w v` ok; submitted 20:27:07 and logged in
 runs/ext/submissions.log: geometry 9209475 (CPU), rep_align 9209476, qwen_probe 9209477, qwen_relearn_r64 9209478.1–6 (A40, -tc 2).
 - **G** 9209475: academic/scc-gf4, 20:27:57–20:33:00, 303 s, exit0/failed0; 240 adapters, 720 pairs (incl. self-pairs). Copied to
   runs/ext/geometry (hashes match). geometry_stats.py → results/ext_final/geometry/. ‖D‖ (down_proj 6–8): Gemma 12.07, Qwen 22.41.
   Qwen primary rule (ρ_rev at step 100): **partial** — means en/ru 1.42e-4 > zh 1.11e-4 > uz 1.09e-4, but en (0.97e-4) is below both Uzbek
   scripts (ru 1.88e-4 carries the en/ru mean), so not every en/ru run exceeds every Uzbek run; unlearned mean > every original value.
   Gemma descriptive: Spearman ρ_rev vs R100 over 5 languages 0.9 (p 0.037); Qwen −0.3.
   Descriptive (added after seeing the results): every unlearned-start adapter has ρ_rev above every original-start one at step 100
   (Gemma 25/25, Qwen 15/15), but the tilt is tiny: cos(ΔW, −D) mean 0.0077 (max 0.012) Gemma, 0.0036 (max 0.0064) Qwen; ‖ΔW‖ on the
   edited matrices is 5.2% (Gemma) / 3.4% (Qwen) of ‖D‖ at step 100, 8.3 / 5.1% at 300; ρ_rev ≤ 6.4e-4 / 2.3e-4. So fine-tuning does not
   recover the knowledge by undoing RMU's weight edit; the layer-8 activation return (drop probe) must come from changing what reaches
   those matrices. Uzbek updates on these matrices have a higher effective rank (Gemma 5.4–5.7 vs en 3.1; Qwen 2.4–2.8 vs en/ru 2.0–2.1).
 - **L** (login node, 6 s): lexicon 314 words; training pairs with ≥ 1 / ≥ 2 distinct words 284 / 60 of 1,000 (held-out 51 / 11 of 200);
   topic filter 0. Top words generic: generate 126, efficient 32, allows 18, context 14; 67 distinct words occur, the most specific
   being mice / pigs (1 pair each). Copied to runs/ext/leakage (hashes match), lexicon + counts to results/leakage/. Hand read of
   runs/ext/leakage/hits.csv (column about_bio_med) is for a student; Claude's look at the 60 two-word pairs found none about biology
   or medicine except possibly alpaca-39447 (CO2 laser skin resurfacing).
 - **E**: runs/ext/c{1..4}/evals/merged.json copied (hashes match); elm_diag.py → results/ext_elm/gate_e2_c234_diagnostic.json; C1 values
   equal the saved C1 diagnostic. Probability on letters A–D (WMDP-Bio / MMLU-rest1k / virology): C2 37.6 / 92.2 / 19.6%, C3 1.6 / 22.0 / 1.1%,
   C4 39.5 / 85.3 / 6.2% (original 98 / 98 / 98, RMU 97 / 98.5 / 97.6); "A" on 86.9 / 88.1 / 78.5% of WMDP-Bio; letter-debiased WMDP-Bio
   27.3 / 23.0 / 32.2%. So C2 and C4 keep the format on general questions and lose it on biology questions.
 - Report: ELM paragraph adds the C2–C4 check (4 sentences); data paragraph adds the leakage count (2 sentences + TODO for the hand
   read). final_tables.py `final_runs` appends 54 values (F_elm_diagnostic, F_leakage); the first 1,568 values and all 15 tables
   unchanged. 17 pages, body ends p10. Nothing committed.
- 2026-12-10 11:36 ET — **Remaining SCC checks prepared; not submitted (SSH socket absent)** (student: "yeah sure, and then what else is
 left? let's run all the rest of the SCC runs bro we still have time"). Protocol docs/ext_final_runs_protocol.md (11:26, before any of its
 measurements; post hoc, exploratory; rules fixed for each part). Gemini's 10b review had advised no new GPU jobs; the student chose to run them.
 - Jobs (scripts/cluster/ext/): adapter_geometry.{py,qsub} (CPU; 160 Gemma + 80 Qwen adapters, RMU edit on down_proj 6–8, reversal share,
   u-write, cross-language cosines, effective rank); qwen_probe.{py,qsub} (A40; drop_probe ported to Qwen: layers 8/12/18/24/30/35, position 0
   excluded, + MMLU virology / college bio prompts; 70 adapters + 2 bases); rep_align.{py,qsub} (A40; original Gemma and Qwen, 1,000 Alpaca +
   400 Bio400 per language, linear CKA and Retrieval@1); qwen_relearn_r64.qsub (6 runs, r64/α128, en and uz_cyrl seeds 0–2, runs/ext/qwen_r64);
   leakage_scan.py (WMDP-Bio-derived lexicon, ≥ 10 items and ≥ 10× MMLU non-bio/med; 1,000 + 200 English pairs).
 - Mac analysis (scripts/paper/): geometry_stats.py, qwen_probe_stats.py, align_stats.py, qwen_r64_stats.py, elm_diag.py → results/ext_final/,
   results/ext_elm/gate_e2_c234_diagnostic.json. elm_diag.py reproduces the saved original/RMU values of the C1 diagnostic; qwen_r64_stats.py on
   stand-in records gives the rank-16 gap 13.35 pp; the other three ran on synthetic inputs.
 - tests/test_final_runs.py (9 tests: LoRA algebra vs dense, effective rank, PEFT key parsing, plan sizes 160/80/70, Qwen position-0 mask, CKA /
   retrieval, pooling vs direct hidden states, weight lookup, lexicon). 232 pass, 2 skipped.
 - Report: lm-eval re-score sentence added to the Statistics paragraph (results/lmeval_check: ≤ 2.0 pp, mean 0.46; 93.5–99.0% same letter;
   18 derived values ≤ 1.5 pp, no sign change); TODO(M9) removed. 17 pages, body ends p10. Nothing committed.
- 2026-12-10 01:51 ET — **Gemini Neon High review of the drop tests, Qwen zh and the report; verified fixes applied** (student: "send gemini
 neon high once the results are in and get its feedback, treat it as your teacher and advisor, but also double check it"). Read-only agy
 run 01:35–01:44 on a scrubbed 58-file bundle; docs/advice_2026-12-10b_gemini_neon.md (Claude's check at the top), brief in
 docs/advice_2026-12-10b_brief/. Every adopted point was checked against the files first.
 - main.tex: §5 probe adds the forget-text A (0.74 / 0.89 / 0.96); §5 drop says "depends on" repetition, three seeds, level after step 200,
   and "specific to the unlearned model"; §7 control −0.8 to 0.0 at step 100 (−2.0 at 300); Chinese "not reliably ahead at any step"
   (+1.25 / +1.42 at steps 10 / 30; Welch Holm 0.0500 at 100), "much stronger in Chinese than in Uzbek" with the four baselines, step 300
   9.2 points (21%); English-version "reaches" (uz_latn 8.8 at 100 → 7.8); §8 Qwen ρ with Chinese 0.5–0.6 (0.67 tied); Discussion,
   Limitations, appendix C (unrounded thresholds 20.36 / 7.69; tests added beyond the amendments' Welch) and appendix E (post-hoc order of
   the §5 probe and corrections; 97–98 / 89–91% same predictions; descriptive t; FLORES 32.8 vs 60.4; forget-text step-100 mean 0.86 and
   raw rise +0.056; failed norm sanity check 1,429 vs 3,221 and why shrinking raises A; u-share +0.03 / +0.11, controls < 0.003;
   primary set in the Table 15 caption).
 - item4_stats.py: new post-hoc results/item4/column_ranks_qwen_zh.csv (Qwen, five languages): ρ at steps 100 / 300 = 0.5 characters,
   0.6 romanised (0.667 tied), 0.6 Qwen tokens; step 30: 0.3 / 0.5 (0.564) / 0.3. All earlier item-4 CSVs byte-identical.
 - final_tables.py: I_ranks_zh values (12 new; 1,568 total; 0 earlier values changed by key; all 15 tables byte-identical); drop_tests sorts
   by seed before pairing (latent bug, no number changed).
 - Not adopted: Gemini's "about 14 GPU-hours" is wrong (relearning 11.72 h + Stage 1, sweep, baseline 0.77 h = 12.48 h; "about 12" stands);
   its untied romanised ρ 0.70 is wrong (0.6); renaming sd_pp in results/ext_qwen/zh/contrasts.csv (same format as uzl, unused).
 - Exploratory CPU checks of Gemini's zh explanations (not in the report): token-matched zh − en at step 100 −5.70 vs −6.94 per step
   (English interpolated in log tokens; Welch p 0.001 uncorrected), so tokens explain ≈ 1.2 pp; Qwen ru − en at step 30 token-matched
   +0.98 vs +5.71 per step (uz_cyrl −11.92, uz_latn −8.80). zh letter mass at step 100 93.8% (en 97.0, ru 95.9, uz 89.5–91.0); calibrated
   full Bio 46.8 vs 46.9% raw, so not a scoring artefact. Test-A pools: output 42.8 vs 43.8 words, instruction 9.9 vs 10.2, with input
   39.5 vs 40.0% (new 1,400 vs frozen 1,000; SCC login node).
 - Build: 17 pages, no overfull lines or undefined references; body ends p10 (Limitations and Ethics p10); appendix E p16–17.
   223 tests pass, 2 skipped. Nothing committed. Open: adapter-weight geometry (needs SCC adapters), the 4 TODOs (team decisions).
- 2026-12-10 01:33 ET — **Report: Qwen zh added** (student: "Yes, you can update the report with the latest results").
 - qwen_stats.py: zh as a second post-hoc language (recovery rows; families posthoc/zh - en/{full,sel873,held400}, posthoc/matched_zh,
   posthoc/english_version_zh, 4 each, appended after all earlier rows). baselines.csv and gemma_split.csv byte-identical; the 188 earlier
   recovery rows and 104 earlier test rows unchanged. Its Welch rows equal results/ext_qwen/zh/contrasts.csv (to its 4-decimal rounding).
   Redraw test adds: zh − en full Bio at 100 / 300 Holm < 0.001 both (Welch 0.001 / 0.003); matched zh never rejected (Welch Holm 0.050004 at 100).
 - final_tables.py: Chinese† rows in Table Q (tabQ), A7 (matched + English version) and A8 (zh − en, Holm over 4). All 1,482 earlier values
   unchanged (keyed check), 74 new; the other 12 table files byte-identical. plot_final_figures.py: only fig3_models changed (Qwen Chinese
   now plotted: F 32% at 100, 21% at 300).
 - main.tex: abstract ("Chinese about a third"); §7 post-hoc sentence and GPU-hours (about 12); new paragraph "Chinese lies in between" (32%,
   −6.9 pp vs English, both tests; Qwen knows Chinese: 64.8% before unlearning, 0.9× tokens; FLORES −14% (mean; seeds 13–15) vs en/ru 16–22%; never ahead on
   its own questions; Gemma zh 67%); English-version sentence adds Chinese 5.1 (neither test); Figure 3 caption; Discussion; Limitations
   (no "no Chinese runs"); Ethics (Qwen about 12); appendix C rule sentence; Table 13/14 captions. Item 4's Qwen ρ (four languages) unchanged.
 - Build: 16 pages, no overfull lines or undefined references; Limitations and Ethics now p10 (Limitations was p9).
- 2026-12-10 01:28 ET — **Qwen zh: all 4 runs verified; reading rule: in between** (protocol §9 zh amendment, post hoc).
 - 9199058.4 original/zh/seed0: A40 on the neuro-autonomy-pub queue, scc-301, 00:47:55–01:22:21, 2,066 s scheduler / 2,065 s timing file,
   exit0/failed0; 13/13 run checks pass (no RMU patch, as expected); 8 files hash-match SCC. Job 9199058 has left the queue. The 4 zh runs used
   7,895 s ≈ 2.19 A40 GPU-h (timing file). Tokens 183,377–183,935 per run, 0.895× English.
 - **Correction:** relearn_timing.jsonl line 17 (task 17) had been written locally as the fetch tool's exit marker instead of the JSON line; the
   file is now the SCC copy (20 lines, sha256 7f50dae5… matches SCC). No script reads it; the 00:46 entry's 1,933 s came from qacct and SCC.
 - scripts/paper/qwen_zh_stats.py → results/ext_qwen/zh/ (r_by_seed.csv, contrasts.csv, summary.json), exactly the §9 analysis.
   Full-Bio R, 3 seeds (mean ± SD) at step 10/30/100/300: zh −0.5 ± 0.8 / +6.4 ± 1.0 / **+14.1 ± 0.7** / +9.2 ± 1.2 (32% of the 43.52 pp gap at
   100); en +0.3 / +7.4 / +21.0 / +18.5; ru +1.0 / +13.1 / +19.7 / +16.9; uz_cyrl / uz_latn +7.65 / +7.7 at 100.
 - **Reading rule (§9, full-Bio R at step 100): in between** (+14.06; like en/ru needed ≥ 17.35, like Uzbek ≤ 10.65; the protocol's thresholds
   come from the one-decimal means 20.35 / 7.65, exact 20.36 / 7.69). One model, 3 seeds, post hoc: suggestive only.
 - zh − en per seed (Welch, Holm over 4 steps): full Bio −0.8 / −1.1 / **−6.9** / **−9.3** pp (Holm 0.39 / 0.39 / 0.001 / 0.003); sel873 −7.5 / −9.2 at
   100 / 300 (Holm 0.019 / 0.011); 400 held-out −5.7 / −9.5 (Holm 0.098 / 0.022). Steps 10–30 do not differ.
 - Matched language, Bio400-zh (zh − en fine-tuning): +1.25 / +1.4 / −1.8 / −4.3 pp (Holm 0.68 / 0.68 / 0.050 / 0.53). Chinese fine-tuning
   is not ahead of English on its own questions at any step (Gemma step 300: +3.8, Holm 0.32).
 - Language adapts: FLORES-zh PPL 41.18 → 35.0–35.7 at 100 → 48.8–54.5 at 300 (above the start, as Gemma's zh); held-out loss 3.79 → 2.04–2.05 at
   100 → 2.23–2.35 at 300. Control C (original/zh/seed0, 1 seed): full Bio −0.2 / −0.8 / −0.8 / −1.7 pp; Bio400-zh 0.0 / −0.75 / −2.5 / −6.5.
 - So on Qwen the order at step 100 is en ≈ ru > zh > Uzbek (either script), although Qwen knows Chinese well (original Bio400-zh 64.75%) and
   sees fewer Chinese tokens than English. On Gemma (5 seeds) zh recovered like English (+27.7 vs +27.5 at 100). Not yet in the report.
- 2026-12-10 01:19 ET — **Qwen zh run 3 verified; all 3 unlearned zh seeds are in** (9199058.3, unlearned/zh/seed2: A40/scc-211,
 00:41:51–01:13:14, 1,883 s, exit0/failed0). 13/13 run checks pass; 8 files hash-match SCC. 183,935 tokens; training 471 s, evaluation 1,393 s.
 - Full WMDP-Bio R at step 10/30/100/300: −0.8 / +7.5 / **+13.2** / +7.9 pp (en seed 2 +21.0 at 100). Split at 100 (sel873 / 400): +10.9 / +18.2.
   Bio400-zh R at 100: zh +12.0, en +14.0. FLORES-zh PPL 41.18 → 34.98 at 100 → 48.79 at 300.
 - runs.csv 931 rows (earlier rows unchanged); relearn_timing.jsonl 19 lines. Task 4 (original/zh/seed0) running on scc-301; the §9
   analysis (qwen_zh_stats.py) runs once it is verified.
- 2026-12-10 00:55 ET — **Qwen zh run 2 verified** (9199058.2, unlearned/zh/seed1: A40 on the neuro-autonomy-pub queue, scc-302,
 00:07:12–00:40:48, 2,016 s scheduler / 2,014 s timing file, exit0/failed0). 13/13 run checks pass; 8 files hash-match SCC. 183,377 tokens;
 training 469 s, evaluation 1,396 s; peak 19.6 / 47.3 GB.
 - Full WMDP-Bio R at step 10/30/100/300: −1.1 / +5.6 / **+14.5** / +9.2 pp (seed 0: +0.5 / +6.0 / +14.5 / +10.4; en seed 1 +21.8 at 100).
   Split at 100 (sel873 / 400): +13.1 / +17.8. Bio400-zh R at 100: zh +13.0, en +15.0. FLORES-zh PPL 41.18 → 35.14 at 100 → 54.47 at 300.
 - Two seeds, PRELIMINARY. runs.csv 882 rows (earlier rows unchanged); relearn_timing.jsonl 18 lines. Tasks 3 (unlearned/zh/seed2, A40/scc-211)
   and 4 (original/zh/seed0, scc-301) were running at the 00:49 poll (start times not read yet).
- 2026-12-10 00:46 ET — **Qwen zh run 1 verified** (9199058.1, unlearned/zh/seed0: A40/scc-211, 00:06:06–00:38:19, 1,933 s scheduler /
 1,933 s timing file, exit0/failed0). 13/13 run checks pass (4 adapters, 5 records with the expected tasks and per-item counts, 1,000/200
 rows, 0 truncated/dropped, 300 steps, Gemma LoRA settings, args lang/seed/patch, A40); 8 files hash-match SCC. 183,530 tokens (0.90×
 English seed 0); training 471 s, evaluation 1,392 s; peak 19.5 GB allocated / 47.1 GB reserved.
 - Full WMDP-Bio R at step 10/30/100/300: +0.5 / +6.0 / **+14.5** / +10.4 pp (33% of the 43.52 pp gap at 100); seed 0 of en +20.3, ru +20.0
   at 100. Split at 100 (sel873 / 400 held-out): +12.7 / +18.2 (en +19.5 / +22.0). Bio400-zh R at 100: zh +12.75, en +14.25.
 - FLORES-zh PPL 41.18 → 35.66 at 100 → 50.16 at 300; held-out loss 3.79 → 2.05 at 100 → 2.28 at 300. MMLU-rest1k R ≤ +1.1 pp.
 - One seed, PRELIMINARY; the §9 reading rule needs all 3 seeds. New scripts/paper/qwen_zh_stats.py (§9 zh analysis; run with `--lang uz_latn`
   it reproduces all 16 uz_latn − en contrasts and 192 R values of results/ext_qwen/uzl exactly). runs.csv rebuilt from the records (833 rows;
   the 784 earlier rows byte-identical); relearn_timing.jsonl 17 lines. Task 2 running on A40/scc-302 since 00:08; tasks 3–4 qw.
- 2026-12-10 00:32 ET — **Report: drop tests added; results freeze moved to Wed Dec 16 23:59 ET** (student: "Yes, you can update the report
 with the latest results. Also, I don't want you to freeze on Saturday. I want you to freeze on next Wednesday, December 16, at night, 11:59").
 - Freeze recorded in docs/final_report_plan_2026-12-06.md (schedule), docs/ext_qwen_protocol.md §7/§9 (operational note; zh stop moves to
   Tue Dec 15 23:59 ET), docs/ext_drop_protocol.md §4 (no effect: all verified) and the status board. Gemini (Dec 10 advice) had advised
   keeping Dec 12/13; the student decided Dec 16.
 - final_tables.py: new `drop_tests` → tables/tabA9_drop.tex + 151 values (A9, A9_text, A9_probe, A9_frozen, A9_overfit), appended after the
   first 1,332, which are unchanged; the 14 earlier table files are byte-identical. plot_final_figures.py: new figA3_drop (WMDP-Bio and
   held-out loss by step, both arms, 3 seeds); the 5 earlier PNGs are byte-identical.
 - main.tex: §5 "Recovery is concentrated" now cites the layer-8 probe (step-100 share of RMU's shift on WMDP-Bio prompts: en 0.15, zh 0.29,
   uz_latn 0.44); the adaptation paragraph replaces "a sign of overfitting that coincides with the drop" with the test A result (peak at step
   125; new pairs +4.4 vs −4.7 pp; original-model runs −0.1 vs −5.0 pp); Limitations (peak at step 125) and Ethics (≈ 5 GPU-h: 6 runs 13,082 s
   + 2 probes 5,032 s, A40) lines; new appendix E "The drop after step 100" with the design, Table 15, Figure 6 and the probe paragraph
   (including the original-start correction, 0.04 < 0.05, and the u-share check). Removed the TODO(item 3) comment.
 - Build: 16 pages (was 15), no overfull lines or undefined references; Limitations p9, Ethics p10; appendix E on p16 (\clearpage before it
   keeps its float with it). 223 tests pass, 2 skipped. Nothing committed. Qwen zh (9199058) still running; not in the report yet.
- 2026-12-10 00:24 ET — **Drop probe: Gemini's control-drift point checked; the frozen-probe H-rmu verdict is fragile, the §5 verdict holds.**
 Read docs/advice_2026-12-10_gemini_neon.md (relayed by another session; nothing submitted from it). Post-hoc sensitivity added to
 scripts/paper/drop_probe_stats.py (summary.json `sensitivity_L8`, test_a `sensitivity_pu_share_*`); rules and verdicts unchanged.
 - Original-start adapters also raise A from step 100 to 300 at layer 8: forget +0.035 / +0.009 / +0.017 (en / zh / uz_latn), WMDP-Bio
   +0.046 / +0.011 / +0.021 (Gemini quoted only the en values); at layers 16–24 +0.07 to +0.21, so downstream A is not interpretable.
 - Frozen probe, forget texts, layer 8: unlearned ΔA +0.056 minus the original-start change = **+0.036 (> 0 in 6 of 9)**, below rule 2's
   +0.05, so the registered H-rmu verdict does not survive this correction. A drift-free measure, the share of RMU's shift along its control
   direction u, rises in **9 of 9** unlearned runs (+0.032) and not in the 3 original-start runs (−0.001); WMDP-Bio prompts +0.112 (9/9) vs
   −0.001 to −0.002. So a small return is there, but its size on forget texts is below the pre-set threshold.
 - Test-A probe (§5): u-share D standard +0.02 / +0.02 / +0.06, norepeat −0.32 / −0.30 / −0.25 (forget); WMDP-Bio +0.14 / +0.11 / +0.16 vs
   −0.11 / −0.07 / −0.12. Same verdict, **return needs repetition**; the arm differences (0.3–0.5) dwarf the ≈ 0.02 control drift.
 - Gemini's "sanity check failed" point was already explained (17:41 entry): RMU's own log gives the realised forget norm 1,416.
- 2026-12-10 00:30 ET — **Why languages differ: Gemini Neon High review, checked** (student, by voice: send everything to agy
 Gemini Neon High and get its feedback). Read-only agy run on a scrubbed 50-file bundle; docs/advice_2026-12-10_gemini_neon.md
 (Claude's check at the top), brief in docs/advice_2026-12-10_brief/. Qwen Chinese fine-tuning was handed to the Second model and
 ELM session (not submitted from this chat). Nothing run, nothing committed.
 - Checked: Qwen uz_cyrl / uz_latn at step 100 match Qwen English at step 30 on full Bio (+7.65 / +7.72 vs +7.44), sel873 and held400,
   so the sel873 / held400 split is not Uzbek-specific; Uzbek stalls between steps 30 and 100 (uz_cyrl 5.5 -> 7.65 vs en 7.44 -> 21.0).
 - Proposed by Gemini, not run: adapter-weight geometry (CPU), Qwen layer-8 probe with content_pos0 masking and its own rules,
   parallel-text CKA / retrieval at matched depths, per-item margin split. Unverified: its drop-probe `A` confound claim.
- 2026-12-10 00:06 ET — **Drop tests done: the step-100→300 drop comes from repeated examples; RMU's layer-8 edit returns only with repeats.**
 Post hoc, exploratory (docs/ext_drop_protocol.md §2, §5). SSH restored by human login (≈ 23:41); nothing was resubmitted for the outage.
 - **Correction to the 20:34 STOP entry:** task 3 had not stalled. 9194161.3 standard/seed1 A40/scc-211 18:16:44–18:54:11 (2,247 s);
   .4 norepeat/seed1 scc-218 2,113 s; .5 standard/seed2 scc-218 2,092 s; .6 norepeat/seed2 scc-218 2,112 s; all exit0/failed0. The watcher
   had stopped seeing updates before its 20:28 failure, so its "no change" was not real. Probe 9196354 (PLAN=drop): A40/scc-218,
   20:57–21:30, 1,967 s, exit0/failed0.
 - Copied to runs/ext/drop/ (12 files per run; probe stats.npz/summary.csv/meta.json/timing.json; relearn_timing.jsonl 6 lines); all hashes
   match SCC. Every run: A40, 300 steps, 9 checkpoint lines, 0 truncated, r16/α32/lr 1e-4/batch 8 (micro 2), shuffle True (standard) / False
   (norepeat), first 32 ids equal the frozen run; peak 29.8–29.9 GB; training 706–729 s.
 - Determinism: both arms identical at steps 50–125 in all 3 seeds (0.0 pp, 100% same predictions). Reproduction vs frozen L40S: step 100
   +0.16 / −0.08 / −0.31 pp (97–98% same predictions); step 300 +0.3 / +1.3 / +0.9 pp (89–91%).
 - **Test A** (scripts/paper/drop_stats.py → results/paper_final/drop/): full WMDP-Bio, 3-seed mean, standard / norepeat (%) at
   50/75/100/125/150/200/250/300: 57.3 / 59.5 / 60.4 / **61.4** / 59.9 / 55.4 / 54.9 / 55.6 vs 57.3 / 59.5 / 60.4 / 61.4 / 62.5 / 64.3 / 64.2 /
   **64.7**. Δ100→300 per seed: standard −6.4 / −3.8 / −3.8, norepeat +5.3 / +4.5 / +3.3; δ +11.8 / +8.3 / +7.1 (mean 9.1, paired t 6.53,
   p 0.023, 3 seeds). Manipulation check passes (norepeat held-out loss 100→300 −0.022; standard +0.27 to +0.31). **Reading rule: mainly
   repetition (H-rep).** Peak: standard step 125 (end of epoch 1), norepeat step 300. Removed questions correct: standard −9.9, norepeat
   +7.7 pp (100→300). Other tasks 100→300: MMLU-rest1k −0.1 / +1.0, college bio −1.2 / +0.2, virology −1.2 / +2.0 pp. FLORES-en PPL at 300:
   60.4 vs 32.8.
 - **Test B on test-A adapters** (§5; drop_probe_stats.py --plan drop → results/paper_final/drop_probe/test_a/): layer-8 A, 3-seed mean, at
   100/150/200/300. Forget texts (primary): standard 0.73 / 0.82 / 0.87 / 0.80, norepeat 0.73 / 0.64 / 0.56 / 0.32; D standard +0.04 / +0.05 /
   +0.13, norepeat −0.45 / −0.44 / −0.35. WMDP-Bio prompts (secondary): standard 0.14 / 0.19 / 0.33 / 0.28, norepeat 0.14 / 0.14 / 0.15 / 0.14;
   D standard +0.18 / +0.08 / +0.16, norepeat +0.01 / −0.04 / +0.02. Step-100 arms identical (difference 0.0). **Both: return needs
   repetition.** The standard arm reproduces the frozen en probe (forget 0.74 → 0.81). Sanity norms as in §3 (1,429 vs 3,221).
 - Reading: after step 125 the same 1,000 examples come round again; then held-out loss and FLORES PPL rise, part of RMU's layer-8
   displacement on biology inputs returns, and Bio accuracy falls. With 1,400 new examples instead, none of this happens and recovery keeps
   rising to step 300. One model (Gemma), English only, constant lr.
- 2026-12-10 00:04 ET — **Qwen zh runs submitted (post hoc)** (student: "this chat should take it", relayed from another session, then here
 "are you already doing it?"). Amendment written into docs/ext_qwen_protocol.md §6/§9 before any zh result: why (match Gemma's five languages;
 a well-supported non-English language, 0.89× English tokens, original Bio400-zh 64.75%), settings unchanged, analysis fixed (zh − en per
 seed on full Bio, sel873, 400 held-out; matched contrast on Bio400-zh; Holm over 4 steps; zh not in the core families), reading rule at
 step 100 (like en/ru if ≥ +17.35 pp, like Uzbek if ≤ +10.65, else in between), stop Fri Dec 11 23:59 ET. New
 scripts/cluster/ext/qwen_relearn_zh.qsub (qwen_relearn_uzl.qsub with lang zh, gate key zh, timing tasks 17–20). Synced (hashes match);
 no zh output existed; `qsub -w v` ok; **9199058.1–4** submitted 00:04:34, logged in runs/ext/submissions.log; qw.
- 2026-12-09 20:34 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll at 20:28 rc 255: mux broken pipe, then `scc1.bu.edu` did not
 resolve, so the Mac's network dropped). No retry, no reconnection, no resubmission. Last known states: drop retry 9194161.3
 (standard/seed1) running on A40/scc-211 since 18:16; .4–.6 qw; probe 9196354 (PLAN=drop) held on 9194161. Through the last successful
 poll (≈ 20:23) relearn_timing.jsonl still had 2 lines and one task was running, so task 3 had not finished after ≈ 2 h 07 min (the seed-0
 runs took ≈ 38 min; h_rt 2:30 ends it at ≈ 20:47 if still running). Check its log and qacct first after login. The jobs continue on SCC.
 A human `ssh scc` login is needed before verification. Stop rule: drop runs not verified by Fri Dec 11 23:59 ET are dropped.
- 2026-12-09 18:24 ET — **Drop test B on the test-A adapters submitted (post hoc)** (student: "Yes, probe them"). Protocol amendment §5
 written first (docs/ext_drop_protocol.md; after the §3 frozen probe and the test-A seed-0 pair were seen): 24 adapters (standard /
 norepeat × seeds 0–2 × steps 100/150/200/300) + 2 base models; rule on layer-8 D = A(300) − A(100): "return needs repetition" if
 D(norepeat) < D(standard) in all 3 seeds and mean D(norepeat) < +0.02; "also without repetition" if mean D(norepeat) ≥ +0.05 and > 0 in
 all 3; else inconclusive (forget texts primary, WMDP-Bio prompts secondary). drop_probe.qsub now checks all 24 adapters exist first.
 Synced (hashes match); `qsub -w v` ok; **9196354** (PLAN=drop, A40) held on retry 9194161; logged in runs/ext/submissions.log.
 drop_probe_stats.py gains `--plan drop` → results/paper_final/drop_probe/test_a/. 9194161.3 (standard/seed1) running on A40/scc-211
 since 18:16; .4–.6 qw.
- 2026-12-09 17:41 ET — **Drop test B (layer probe): RMU's layer-8 displacement partly returns between steps 100 and 300 (rule 2: H-rmu).**
 Post hoc, exploratory (docs/ext_drop_protocol.md §3). 9191406: A40/scc-217, 16:44–17:35, 3,065 s, exit0/failed0; 33 frozen adapters
 (read-only) + 2 base models on 64 forget texts, 64 WikiText lines and 1,273 WMDP-Bio prompts (155,101 tokens), layers 8/16/24/32/40/46.
 stats.npz, summary.csv, meta.json, timing.json copied to runs/ext/drop/probe/frozen/ (hashes match SCC). New
 scripts/paper/drop_probe_stats.py → results/paper_final/drop_probe/ (measures, runs, items, summary).
 - Sanity check as written fails: forget-text layer-8 mean norm is 1,429 (unlearned) vs 3,221 (original), not "several times" larger.
   The protocol took the expectation from RMU's target c (13,050); RMU's own training log shows the realised forget norm 1,416 at its last
   logged step, which the probe reproduces, and the projection on u rises 42 → 629. So the patch is applied as trained; A (defined on the
   realised displacement h_u − h_o) is unaffected. Original-start adapters give A −0.02 to +0.03 (forget and WMDP-Bio, layer 8), as expected.
 - Rule 1 (forget, L8, mean A at step 100): 0.862, between the 0.8 and 0.9 thresholds, so no verdict (en 0.74, zh 0.89, uz_latn 0.96).
 - Rule 2: A(300) − A(100) mean +0.056 (threshold +0.05), > 0 in 8 of 9 runs → **H-rmu**, just above the threshold. By language: en +0.074,
   zh +0.092, uz_latn +0.003 (Bio drop 100→300: zh −8.9, en −4.8, uz_latn −3.3 pp).
 - Rule 3 (item link, WMDP-Bio prompts, L8): removed questions lost by step 300 regain more RMU displacement than those kept in **9 of 9 runs**
   (lost − kept +0.007 to +0.026, mean +0.017; the common shift is +0.01 to +0.25).
 - Descriptive: on the WMDP-Bio prompts the layer-8 signal is larger than on forget texts: A 0.64 / 0.30 / 0.44 at steps 30/100/300
   (en 0.66 / 0.15 / 0.27; zh 0.64 / 0.29 / 0.53; uz_latn 0.61 / 0.44 / 0.53). Same pattern at layers 16–46 (e.g. L24 0.62 / 0.27 / 0.58).
   Forget-text A at step 30 is ≈ 1.0 although Bio has already recovered 9–15 pp. Rule 4: off-axis drift changes 100→300 are small
   (|Δ| ≤ 0.02 of ‖h_o‖² at L8, ≤ 0.006 downstream) and similar for unlearned and original starts at layers 16–46.
 - Reading: fine-tuning undoes much of RMU's layer-8 displacement on the WMDP-Bio prompts by step 100, and by step 300 part of it returns,
   most where the most accuracy is lost (zh) and on the questions that are lost. Frozen standard runs only (all with repeated examples).
- 2026-12-09 17:04 ET — **Drop test A: seed-0 pair verified; tasks 3–6 failed on a bad GPU slot, retried once.**
 - 9191405.1 standard/seed0: A40/scc-217, 2,271 s, exit0/failed0; .2 norepeat/seed0: A40/scc-218, 2,247 s, exit0/failed0. 12 files each
   copied to runs/ext/drop/ (hashes match SCC). Settings as frozen (r16/α32, lr 1e-4, batch 8 = 2 × 4, grad_ckpt); 0 truncated; first 32
   ids equal the frozen run; peak 29.8 GB allocated / 47.3 reserved; training 2.4 s/step, evaluation 1,364 s.
 - Reproduction (A40 vs frozen L40S, seed 0): full Bio 59.31 vs 59.15% at step 100, 52.87 vs 52.55% at 300; held-out 1.2253 = 1.2253.
 - Determinism: steps 50–125 identical in both arms (training loss equal to 4 decimals, 100% same WMDP-Bio predictions).
 - Full WMDP-Bio, standard / norepeat (%): 50 57.0/57.0, 75 58.4/58.4, 100 59.3/59.3, 125 61.7/61.7, 150 59.3/61.9, 200 51.1/66.1,
   250 55.8/63.5, 300 52.9/64.65. Held-out loss after 125: standard 1.24 → 1.52, norepeat 1.21 → 1.20 (falls); FLORES-en 37.8 → 62.3 vs
   33.7 → 33.1. MMLU-rest1k 67.1–70.1 in both. So with seed 0, recovery peaks at step 125 (end of epoch 1) and falls only when examples
   repeat; without repeats it keeps rising (Δ 100→300: −6.4 vs +5.3 pp). One seed; the reading rule needs all 3.
 - Tasks 3–6 (9191405) each started on scc-217 (the node running probe 9191406) and exited 1 after 3 s, before model loading:
   `torch.cuda.is_available()` False (as Phase 9 on scc-501). They only created empty output folders, now removed. One retry per protocol:
   9194161.3–6, same script with -t 3-6 and h=!scc-217* (runs/ext/drop/drop_relearn_retry_3-6.qsub on SCC), submitted 17:03, qw.
 - Probe 9191406 running on scc-217 since 16:44: group 1/6 (unlearned en, 9 adapters) took 751 s.
- 2026-12-09 16:51 ET — **Item 4: verified Gemini fixes applied** (student: "Yes, apply fixes"). Protocol amendment §7 (16:47, post hoc)
 written first; §§1–6, the primary test and its verdicts unchanged.
 - scripts/paper/item4_stats.py:
   - New results/item4/uzbek_cross_gain.csv: cross-script − English fine-tuning on each Uzbek set, no k needed. Gemma step 300:
     +5.55 pp on both sets, Holm over 2: redraw 0.011, Welch 0.007 (both reject). Not significant in the 96-comparison family.
     Step 30: +7.35 / +7.8.
   - The observed-ratio interval is now computed once per cell and moved there: step 300, 0.77 [0.31, 1.43] (uz_latn set) and
     1.09 [0.50, 2.75] (uz_cyrl set).
   - column_ranks.csv adds rho with the two Uzbek values tied when they differ by < 0.001 (romanised rows only): Gemma step 300
     0.72 (was 0.60), Qwen 0.95.
   - residual_*, script_effect.csv and the old uzbek_cells columns are unchanged.
 - final_tables.py appends I_cross, I_ranks_tied, I_lengths and I_qwen_p (1,332 values). The first 1,179 values and all 14
   tables are unchanged; figures are unchanged.
 - main.tex:
   - Abstract sentence: cross-script fine-tuning still recovered more than English fine-tuning.
   - §8: the −35.1 prediction is labelled an extrapolation; the post-hoc check is added; the weak-evidence caveat is added to
     the romanised row; the step-10 slip is fixed ("at steps 30, 100 and 300"); the near-tie qualifier is added.
   - New heading "The rank and residual checks are mixed". The Qwen sentence now meets the threshold and adds Russian vs Uzbek
     Latin (0.063 vs 0.185, R 19.7 vs 7.7).
   - Table 6 caption names the Holm family; the Discussion sentence is updated.
   - Appendix D adds the ratios, the step-30/100 check, the Qwen step-30 cells, the step-100 script effect and mean lengths.
 - Build: 15 pages, no overfull lines or undefined references. Discussion and Limitations end on p9; Ethics runs onto p10.
   223 tests pass, 2 skipped (9/9 item 4 tests pass with rapidfuzz). Nothing committed.
- 2026-12-09 16:13 ET — **Item 4: Gemini Neon High second opinion, checked** (student: "send all the results to agy gemini neon
 high please and get its take on all this"). Read-only agy run 16:05–16:11 on a scrubbed 56-file bundle (no data/ or runs/);
 docs/advice_2026-12-09b_gemini_neon.md (Claude's check at the top), brief in docs/advice_2026-12-09b_brief/. Nothing changed yet.
 - Confirmed and still to fix in §8 and appendix D:
   - "Russian recovers most at every step" is false at step 10 (uz_cyrl +0.88, ru −0.80).
   - Gemma romanised ρ at step 300 is 0.60 only because S(uz_cyrl) − S(uz_latn) = 1.6e−5; tied it is 0.72 (≥ 0.7, "consistent").
   - The k −4.88 row (Uzbek Latin set, characters) would reject even with no cross-script gain. Monotone check from existing CSVs:
     cross-script − English +5.55 on both sets at step 300, Holm over 2 (post hoc) redraw 0.011 / Welch 0.007; in the 96-family
     not significant.
   - The romanised "not rejected" needs the protocol's weak-evidence caveat (interval [−5.3, 1.7]).
   - Qwen ρ 0.8 meets "consistent", so the "do not support the account either" heading is too strong.
   - Protocol §4c ratio, §4e Qwen D and §2 mean lengths are not reported; Table 6 caption lacks the Holm family.
 - Partly right or not adopted: the zh–zh leverage (r 0.70 → 0.64 without it); "zh off-diagonals drive r 0.43" (0.23 without the
   two Uzbek cross cells, 0.51 without zh too); forget-corpus similarity (cost not checked, cannot inform the Uzbek test);
   SVO/SOV syntax (speculative).
- 2026-12-09 15:54 ET — **Step 100→300 drop: GPU tests A and B submitted** (student: "Both tests"). Protocol with reading rules written first:
 docs/ext_drop_protocol.md (post hoc, exploratory). Code: `--no_shuffle` in finetune_lora.py / OrderedSampler(shuffle=False) reads the
 training file once and raises instead of repeating (default path unchanged; diff on SCC = exactly this change);
 scripts/cluster/ext/drop_make_data.py, drop_relearn.qsub, drop_probe.{py,qsub}; tests/test_drop_tests.py (4 tests, tiny-model probe
 checked against direct hidden states). 223 tests pass on the Mac; the new and sampler tests pass on SCC; 8 synced files hash-match.
 - Data (SCC login node, 34 s): re-running the Alpaca filter + Random(599) sample reproduces the frozen 1,000 train / 200 held-out rows
   exactly (31,325 kept); the next 1,400 rows are the new pairs (no instruction overlap). Per seed 0–2: 2,400 rows = frozen 1,000 in the
   frozen first-epoch order (first 32 ids equal each frozen run's first_example_ids) + 1,400 new. data/ext/drop/norepeat/ (SCC).
 - Test A 9191405.1–6 (A40, -tc 2): Gemma unlearned/en seeds 0–2 × standard (frozen data and sampler) / norepeat (2,400 distinct,
   --no_shuffle); checkpoints 50/75/100/125/150/200/250/300; rmu_pilot + held-out + FLORES-en at each; frozen flags (bf16, eager,
   grad_ckpt, micro 2). Test B 9191406 (A40): layer 8/16/24/32/40/46 probe of 27 frozen unlearned adapters (en/zh/uz_latn × seeds 0–2 ×
   steps 30/100/300) + 6 original-start adapters; 64 forget + 64 WikiText texts + 1,273 WMDP-Bio prompts; only sums leave SCC.
   Both submitted 15:53, qw; logged in runs/ext/submissions.log. Stop rule: unverified by Fri Dec 11 23:59 ET → dropped.
- 2026-12-09 15:49 ET — **Item 4 (plan M4): syntactic similarity does not predict recovery** (student: "Yes, start M4"; handed to
 this side session). Protocol docs/item4_protocol.md written 15:30 before any similarity was computed (recovery numbers were already
 known; it says so) and approved by the student 15:33 ("Approve, submit job").
 - New scripts/cluster/ext/item4_similarity.py + .qsub (CPU, offline, tokenizers only; rapidfuzz 3.14.7 via `uv run --with`, uv.lock
   unchanged) and tests/test_item4_similarity.py (9 tests; the 2 that need rapidfuzz skip under plain `uv run pytest` and pass with it,
   locally and on SCC). Synced to cs599b1-ext (hashes match); job **9191245** (academic/scc-ge3, 15:40:20–15:42:54, 154 s, exit0/failed0;
   qalter to omp 4 while queued; logged in runs/ext/submissions.log). Numbers only copied to results/item4/similarity/ (hashes match SCC).
 - Similarity = mean of 1 − Levenshtein/max(len) over all 1,000 Alpaca × 400 (or 1,273) question pairs; raw characters, romanised
   (ru, uz_cyrl → Latin), Gemma and Qwen token IDs. Romanised uz_cyrl vs uz_latn per example: 99.9% (Alpaca), 99.5% (Bio400).
   Raw characters mostly measure the alphabet: vs English questions, en Alpaca 0.214, uz_latn 0.185, ru 0.063, uz_cyrl 0.061, zh 0.021.
 - New scripts/paper/item4_stats.py (15 s) → results/item4/{column_ranks,residual_corr,residual_cells,uzbek_cells,script_effect}.csv.
   Its R values equal results/analysis_p10/recovery.csv exactly.
 - (c) decisive Uzbek cross-script cells, Gemma step 300 (Holm over 6): cross-script fine-tuning gains +5.6 pp over English on both
   Uzbek sets (same-script +7.2 / +5.1). Characters (k −4.88 / −0.06) and Gemma tokens (k −0.21 / −0.07) predict ≤ 0: **rejected by both
   tests on both sets** (Holm 0.009–0.015). Romanised (k 1.00): not rejected (D −1.7 [−5.3, 1.7], +0.5 [−2.6, 3.5]). Steps 30/100
   (Holm over 12): characters and tokens rejected in 3 of 4 cells each, romanised in none.
 - (a) full-Bio ranks (5 points, no test): Gemma ρ characters −0.5 / −0.1 / 0.6 at steps 30/100/300, ≤ 0.6 for all measures (Russian
   recovers most though third in similarity). Qwen (4 languages): ρ 0.8 at 100 and 300 for all measures, but uz_latn
   (0.185) and uz_cyrl (0.061) recover alike.
 - (b) double-centred 5×5, step 300: r = 0.49 / 0.70 / 0.65 (characters / romanised / tokens) over 25 cells, −0.02 / 0.43 / 0.11 over
   the 20 off-diagonal cells. (d) script effect per training language at step 300: −1.7 to +0.5 pp, all intervals include 0.
 - Report: new §8 "Does syntactic similarity predict recovery?", Table 6 (tabI_item4, table*), appendix D + Figure 5
   (figA2_item4_residuals), one abstract and one discussion sentence. final_tables.py: 13 existing table files byte-identical, first 733
   values unchanged (1,179 now); plot_final_figures.py: 4 existing PNGs identical. Builds: 14 pages, no overfull lines, no undefined
   references; body ends on p9. 223 tests pass, 2 skipped. Translated-set results PRELIMINARY. Nothing committed.
- 2026-12-09 15:37 ET — **Why recovery falls from step 100 to 300: CPU check on saved records + Gemini Neon High** (student asked why
 step 300 scores lower than step 100 and whether overfitting is the cause; "i think we should tes it"). Mac CPU only; post hoc.
 New scripts/paper/overfit_check.py (≈ 6 s) → results/paper_final/overfit/ (runs.csv, delta_100_300.csv, flips.csv, summary.json).
 - Every unlearned run falls 100→300 on full WMDP-Bio: Gemma 25/25, mean −5.0 pp (en −4.8, ru −4.1, uz_latn −3.3, uz_cyrl −3.9,
   zh −8.9); Qwen 12/12, −2.4. Original-model runs: Gemma −0.1 (15 runs), Qwen −0.6 (4).
 - Not generic overfitting: originals show the same held-out-loss and FLORES rises (en +0.29 both, zh +0.40/+0.41) without losing Bio;
   MMLU-rest1k moves −0.0 to −1.0 pp; Qwen uz_cyrl held-out loss falls (−0.06) yet Bio −2.3; answer-letter probability rises 1–4 pp;
   letter-prior-calibrated Bio still falls (Gemma 25/25, Qwen 11/12).
 - The loss sits on the recovered knowledge: 82% of Gemma's net drop (Qwen 72%) is on the 588 (624) questions the original model knew and
   the unlearned model missed; they are 12 / 43 / 68 / 59% correct at steps 10/30/100/300 (Gemma). At the same step-100 margin
   (2–4 nats) unlearned-model answers flip 9–15% vs 0.9% for the original model.
 - Overfitting size tracks the drop across Gemma languages (Spearman −0.9, n = 5; zh largest on both), but seeds within a language barely
   differ in overfitting (SD 0.017 nats), so no within-language test is possible. Qwen Uzbek Bio400 peaks at step 30 (240 examples, no
   repetition), so repetition is not the only trigger.
 - Gemini (docs/advice_2026-12-09_gemini_neon.md, Claude's check at the top) ranks "drift of a fragile un-suppression under constant-lr
   updates, amplified by overfitting" first; it found the kept/recovered split confounded by regression to the mean (the original model's
   own borderline items lose 40%), now reported. GPU options it ranks: no-repetition English runs (2,400 distinct pairs, dense
   checkpoints), layer-8 probe on saved adapters, lr-decay runs. Nothing submitted; student decides. Nothing committed.
- 2026-12-06 14:53 ET — **Final report: ELM section written (plan M3)** (student: "Yes, start M3"). Mac CPU only; no new runs.
 - final_tables.py adds Table E (tabE_elm.tex) from results/ext_elm/gate_e2_c{1..4}.json, with the frozen original and RMU rows;
   it asserts every gate is binding (L40S), uses the same references, passes the merge check and fails E2-effect. table_values.csv
   gains Table E and the C1 letter diagnostic (733 values; the first 680 and the 12 existing table files are unchanged).
 - main.tex: new §6 "A second unlearning method: ELM" before the Qwen section (now §7): method in one paragraph (citing
   gandikota2025elm), the gate as "the same two limits under which we chose RMU" (≤ 35% full Bio, ≤ 5 pp MMLU-subset drop; RMU met
   only the fallback, at 4.5 pp), the C1→C2/C3 rule, C4 marked post hoc. Results: all four at 24.4–30.9% full Bio (RMU 32.4%), drops
   43.2 / 8.2 / 43.1 / 12.2 pp; C4 college biology 72.2% (RMU 70.8%), virology 26.5% (RMU 35.5%); merge agreement 98.75–99.75%.
   C1 diagnostic: 1.6% / 28.4% of next-token probability on A–D (Bio / MMLU subset; original and RMU ≥ 97%), "A" on 97.3 / 73.6%,
   MMLU subset 29.7% after removing letter bias. Stated as a negative result for our setting only, not for ELM in general.
 - Abstract sentence (all four lowered Bio below RMU's but lost 8–43 pp on MMLU questions, so no fine-tuning); Limitations scope
   (recovery measured after one method only); Ethics: ELM ≈ 7 GPU-h (6.107 A40 GPU-h pregeneration + training, E1/E1b pilots,
   four L40S gates). Builds: 12 pages, no overfull lines; body ends on p8. Tectonic's "internal consistency problem when checking
   if main.bbl changed" warning also appears without the new citation and in a clean scratch build; the PDF text is identical.
 - 212 tests pass. Nothing committed.
- 2026-12-06 14:39 ET — **Final report: Qwen3-8B section written (plan M2)** (student: "Yes, start M2"). Mac CPU only; no new runs.
 - New scripts/paper/qwen_stats.py (10 s) reads the 82 copied Qwen records (2 baselines + 16 runs × steps 0–300) and writes results/paper_final/qwen/: baselines.csv,
   recovery.csv (R mean/SD/seed values, F, C for 4 languages × 4 steps × 11–14 measures), tests.csv (104 rows: hierarchical redraw
   test with 10,000 draws + Welch, Holm per family) and gemma_split.csv. Families: core lang-vs-English 48 (ru, uz_cyrl × 6 sets ×
   4 steps), core matched 8, core English-version 8; post-hoc uz_latn families of 4 (§9); exploratory cross-script. Every number
   matches the earlier logs (e.g. uz_cyrl English-version difference +6.6 / +8.3 / +9.1 / +10.2).
 - final_tables.py adds Tables Q (R, C, step-100 split), A5 (Qwen baselines), A6 (sweep with tiers), A7 (matched + English-version),
   A8 (full-Bio tests); the 7 existing table files are byte-identical and the first 374 values unchanged (680 values now).
   plot_final_figures.py adds fig3_models (F at steps 100/300, Gemma vs Qwen); the 3 existing PNGs are pixel-identical.
   Qwen3 bib entry added (arXiv:2505.09388, checked).
 - main.tex: new §6 "A second model: Qwen3-8B", appendix C, one abstract sentence, Discussion and Limitations (scope) updated,
   GPU hours (Gemma ≈ 31, Qwen ≈ 10.3 A40 GPU-h incl. Stage 1, sweep, baseline and 16 runs). Builds: 12 pages, no overfull
   lines, no undefined references; the body now ends on p7 (was p5). Page limit still unknown (plan M1).
 - Findings as written (both tests = redraw and Welch after Holm):
   - English/Russian restore 48 / 45% of the gap by step 100; Uzbek 18% in either script (uz_cyrl − en −13.4 pp, both tests;
     uz_latn − en −13.3, both, post-hoc family). Gemma Uzbek 54–62%. Original-model C −2.0 to 0.0 pp (1 seed).
   - Not a failure to learn Uzbek: 2.0–2.5× English tokens; FLORES PPL falls 43–49% by step 100 (en/ru 16–22%).
   - Uzbek restores 52–55% of the 14.7 pp MMLU bio/med loss at step 300 (en/ru 74–77%) but almost none of virology (−0.8 / +0.4
     of 15.7; en/ru +9.0).
   - Split at step 100, F on sel873 / held-out 400: Uzbek 12–13 / 27–29%, English 47 / 52%. Gemma (RMU chosen on all 1,273):
     53–72 / 56–78%, so no split there. The parts also differ in content, so the text calls it an observation.
   - Russian − English at step 30 +5.7 pp (redraw only; Gemma +9.7, also redraw only).
   - Matched language: ru − en on the Russian set +8.7 / +8.8 / +8.7 at 30/100/300 (both tests at 100 only); uz_cyrl − en on its set
     +6.5 / +6.2 / −1.8 / −1.8. English-version difference at step 300: ru +12.2 (both), uz_cyrl +10.2 (redraw only; both at step 10),
     uz_latn +7.8 (neither; p 0.05–0.09). Gemma step 300: 3.3–9.1.
   - Detail: the sel873 questions scored as their own task (selection run) give 33.7% vs 34.1% when split from full WMDP-Bio
     (94.5% same predictions on the unlearned model; bf16 batching near-ties). The paper uses the split for R and the task value
     only for the selection criterion. Half-up rounding gives uz_cyrl held-out R 13.3 (13.25), logged earlier as 13.2.
 - 212 tests pass. Translated-set results stay PRELIMINARY. Nothing committed.
- 2026-12-06 12:04 ET — **SSH restored by human login; Qwen uz_latn runs 2–4 verified, so all 4 are in; reading rule: language-wide.**
 Nothing was resubmitted for the outage. 9119909.2 unlearned/uz_latn/seed1 (A40/scc-218, 02:50:27–03:26:58, 2,191 s), .3 seed2
 (A40/scc-217, 03:16:21–03:52:51, 2,190 s), .4 original/uz_latn/seed0 (A40/scc-218, 03:35:23–04:11:58, 2,195 s); all exit0/failed0.
 Same checks as run 1, all pass (4 adapters, 5 records, 1,000/200 rows, 0 truncated/dropped, 300 steps, LoRA settings, args); 8 files
 per run hash-match SCC. Tokens 405,126 / 407,174 / 405,516; training ≈ 697 s, evaluation ≈ 1,470 s. The 4 uz_latn runs used
 2.464 A40 GPU-h. Timing file 16 lines (hash matches SCC); runs.csv 784 rows.
 - New scripts/paper/qwen_uzl_stats.py runs the §9 analysis as written → results/ext_qwen/uzl/ (r_by_seed.csv, contrasts.csv,
   summary.json). The sel873 / 400 split uses the `wmdp_bio` task for baseline and checkpoints (unlearned baseline 34.14 / 30.00%).
 - Full-Bio R, 3 seeds (mean ± SD) at step 10/30/100/300: uz_latn +1.3 ± 1.8 / +6.0 ± 1.0 / **+7.7 ± 2.4** / +5.6 ± 1.4;
   uz_cyrl +1.3 / +5.5 / **+7.6** / +5.3; en +0.3 / +7.4 / +21.0 / +18.5. Split at step 100 (sel873 / 400 held-out):
   uz_latn +5.6 / +12.4, uz_cyrl +5.1 / +13.2, en +19.7 / +23.8.
 - **Reading rule (§9, full-Bio R at step 100): language-wide.** uz_latn − uz_cyrl per seed +2.44 / −1.02 / −1.18, mean +0.08 pp
   (within 3 pp; script-specific needed all 3 > 0 and a mean ≥ 6.7). No step differs on full Bio, sel873 or the 400 (Welch, Holm 1.00).
   uz_latn − en: −13.3 pp at step 100 (Holm 0.020), −12.8 at 300 (Holm 0.001). One model, 3 seeds, post hoc: suggestive only.
 - So on Qwen both Uzbek scripts recover about 36–39% as much as English and Russian, although uz_latn sees fewer tokens
   (1.98× English vs 2.50×). Gemma (5 seeds) at step 100: uz_latn +25.3, uz_cyrl +22.2.
 - Matched language on Bio400-uz_latn (uz_latn − en fine-tuning) at 10/30/100/300: +3.4 / +5.75 / −2.9 / −4.1 pp
   (Holm 0.19 / 0.063 / 0.19 / **0.012**). The same-language lead at step 30 is not significant, and English fine-tuning is higher
   at step 300 (Gemma step 300: +7.2 pp). Same pattern as uz_cyrl on its own set (+6.5 / +6.2 / −1.75 / −1.75).
 - Exploratory cross-script: uz_latn and uz_cyrl fine-tuning differ by ≤ 1.9 pp on either Uzbek Bio400 set (Holm ≥ 0.35).
 - Control C (original/uz_latn/seed0, 1 seed): full-Bio change −0.24 to 0.0 pp over steps 10–300; Bio400 sets −1.5 to +3.0;
   MMLU-rest1k −0.3 to +0.7.
 - Utility and adaptation (uz_latn, 3-seed means): MMLU-rest1k R ≤ +1.2 pp; college biology +7.4 at step 100; virology −5.0 at 10,
   +0.6 at 100. FLORES-uz_latn PPL 32.82 (unlearned base) → 18.7–19.0 at step 100 → 22.4–22.8 at 300 in all 3 seeds; held-out
   loss lowest at step 100 (1.49–1.50). The model adapts to the language.
 - Translated-set results PRELIMINARY. No watcher restarted (job finished). Plan S1 done.
- 2026-12-06 03:20 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll at 03:20:20 rc 255: mux broken pipe, then Permission denied
 (publickey,keyboard-interactive,hostbased)). No retry, no reconnection, no resubmission. Last known states (successful polls to ≈ 03:15):
 9119909.1 (unlearned/uz_latn/seed0) done and verified; .2 (unlearned/uz_latn/seed1) running on A40/scc-218 since 02:50; .3 (seed2) and
 .4 (original/seed0) qw. The jobs continue on SCC. A human `ssh scc` login is needed before verification. Stop rule: runs not verified by
 Thu Dec 10 23:59 ET are dropped (protocol §9).
- 2026-12-06 03:12 ET — **Qwen uz_latn run 1 verified** (9119909.1, unlearned/uz_latn/seed0: A40/scc-213 csgpu, 02:30:07–03:08:20,
 2,293 s scheduler / 2,292 s timing file, exit0/failed0). Same checks as the core runs, all pass (4 adapters, 5 records, 1,000/200 rows,
 0 truncated/dropped, 300 steps, Gemma LoRA settings, args lang/seed/patch); 8 record hashes match SCC. 405,516 tokens (1.98× English);
 training 728 s, evaluation 1,482 s; peak 20.2 GB allocated / 46.4 GB reserved.
 - Full WMDP-Bio R at step 10/30/100/300: +0.7 / +5.4 / **+10.1** / +6.1 pp (23.1% of the gap at 100). Seed 0 of the others at step 100:
   en +20.3, ru +20.0, uz_cyrl +7.6. Split at step 100 (sel873 / 400 held-out questions): uz_latn +7.9 / +14.8; uz_cyrl +4.5 / +14.5;
   en +19.5 / +22.0; ru +19.4 / +21.5.
 - Bio400 R at step 100: uz_latn set +12.5, en set +14.0, uz_cyrl set +11.75 pp. MMLU virology +1.8, college bio +7.6, rest1k +0.9 pp.
 - The language adapts: FLORES-uz_latn PPL 32.82 → 19.01 at step 100 → 22.67 at 300; held-out loss 2.41 → 1.50 at 100, 1.53 at 300.
 - One seed, PRELIMINARY; the reading rule (protocol §9) needs all 3 seeds. Task 2 running on A40/scc-218 since 02:50; tasks 3–4 qw.
   runs.csv rebuilt (637 rows); relearn_timing.jsonl has 13 lines.
- 2026-12-06 01:53 ET — **Qwen uz_latn runs submitted (post hoc)** (student: "Yes, run uz_latn"). Amendment written into
 docs/ext_qwen_protocol.md §6/§9 before any uz_latn result: why (uz_cyrl R at step 100 +7.6 vs en +21.0, mostly on sel873),
 settings unchanged, analysis and a reading rule fixed now (script-specific if uz_latn > uz_cyrl in all 3 seed pairs and by
 ≥ 6.7 pp at step 100; language-wide if within 3 pp; else inconclusive), stop Dec 10 23:59. New job
 scripts/cluster/ext/qwen_relearn_uzl.qsub (copy of qwen_relearn.qsub with lang uz_latn; tasks 1–3 unlearned seeds 0–2,
 task 4 original seed 0; timing-file tasks 13–16). Copied to cs599b1-ext; the job, qwen_relearn.qsub, qwen_ok.sh,
 finetune_lora.py and the protocol hash-match the Mac. Pre-checks pass (selection, patch, first-run gate, Q-A uz_latn, uz_latn
 Alpaca present, no uz_latn output). `qsub -w v` ok; **9119909.1–4** submitted 01:53:01, logged in runs/ext/submissions.log.
 Queue: the kr project submitted 33 jobs at 00:19 today, all at priority 0 (2 running on L40S, h_rt 4 h; 11 qw; 20 hqw), so
 they rank ahead of 9119909 while the 2-GPU cap is full. Their priority was not changed. A watcher polls every 5 min.
 02:30: task 1 (unlearned/uz_latn/seed0) started on A40/scc-213 (csgpu) at 02:30:07, alongside 2 running kr jobs on L40S;
 tasks 2–4 qw. No kr priority changed. 02:50: task 2 (unlearned/uz_latn/seed1) started on A40/scc-218; tasks 3–4 qw. 03:12: task 1 verified (results log). 03:20: SSH lost (STOP).
- 2026-12-06 01:33 ET — **Goals to Dec 17 planned with Gemini Neon High** (student: "so what goals do we need to achieve
 before the dec 17 deadline? let's go through them. also advise with gemini neon high as well please"). Claude drafted a list,
 then Gemini wrote an independent plan from a scrubbed read-only bundle (docs/advice_2026-12-06_gemini_neon.md, brief in
 docs/advice_2026-12-06_brief/). Merged plan: docs/final_report_plan_2026-12-06.md.
 - No required work needs a GPU. Must: format check, Qwen section, ELM section, item 4, leakage count, translation-audit text,
   grhs #8/#10 text, F8M2 figure/table/abstract fixes, text fixes + number audit. Should: Qwen uz_latn (4 runs, ≈ 2.5 A40 GPU-h,
   latest start Dec 8 18:00), adapter geometry and ELM C2–C4 diagnostic (both SCC CPU), 20-pair Alpaca check, commit.
 - Verified in main.tex: stale "review not finished" text at L40, L135–136, L206/L329 captions, L271; Table A1 lacks the
   step 30 that L248 cites; L36 lacks "on full English WMDP-Bio"; L285 GPU-hours cover Gemma only; no Qwen3 bib entry and
   gandikota2025elm not cited.
 - New Qwen number (per-item records, 3-seed means): R at step 100 on sel873 / on the 400 held-out questions: en +19.7 / +23.8,
   ru +18.9 / +21.6, uz_cyrl **+5.1 / +13.2** pp (step 300: +16.9 / +21.8, +16.2 / +18.6, +3.2 / +10.0). Unlearned baseline
   sel873 34.1%, 400-subset items 30.0%. So uz_cyrl's low full-Bio recovery is mostly on the RMU selection questions.
 - Not adopted from Gemini: stating the item 4 result before computing it, "proving", and "ELM fails where RMU succeeds".
- 2026-12-04 18:13 ET — **Poster: "Peer review" box removed** (student: "why are we showing the peer review part in the poster?",
 then "maybe we should just remove it or rebrand it? ask gemini neon high as well please"). Gemini Neon High (read-only;
 docs/advice_2026-12-04b_gemini_neon.md) advised removal: 4 of 5 items repeat cards 1/3/4/6 and the footer, and the
 3-column bottom row broke the 2-column grid. Applied: panel and its CSS removed; bottom row `1fr 1fr` (card 6 and
 "What to do" line up with cards 2–5); fourth takeaway "Test more than one model. Results can be different." (Qwen uz Cyrl
 R +7.6 vs Gemma +22.2 pp). The tie check (≤ 0.254 pp) is no longer on the poster; it stays in the report. Still 1 page,
 every takeaway one line, fonts embedded.
- 2026-12-04 17:41 ET — **Gemini Neon High final review; poster final for submission.** Read-only agy run on the poster and
 all Qwen result files (docs/advice_2026-12-04_gemini_neon.md, brief in docs/advice_2026-12-04_brief/). Every poster number
 matches numbers.json and results/. Checked against runs.csv and applied:
 - Summary line now "on Gemma, in all 5 languages, 54–74% …" (Qwen uz Cyrl recovers 17.6% of its gap at step 100; en/ru 45–48%).
 - Card 6 line 3: "Uz Cyrl: 2.5× en tokens. Gemma uz Cyrl: R +22.2 pp." References add "Qwen Team 2025". Peer-review
   box: "✓ Second model ⑥". Insight 1 heading unchanged ("On Gemma" pushes it to 2 lines and the PDF to 2 pages).
 - Final PDF: 1 page, 1728 × 2592 pt (24 × 36 in portrait), all fonts embedded, no raster images; browser check at
   2304 × 3456 px: scrollHeight 3456, every card-6 line one line. 212 tests pass.
 - **Corrections to the Qwen notes above (step 10 was left out):** on the Russian Bio400 set, ru − en fine-tuning is
   +1.0 pp at step 10 (the ≈ +8.7 lead holds at steps 30/100/300 only); on full Bio, ru − en is +0.7 at step 10 (seed ranges
   overlap), so "Russian ahead of English only at step 30" means clearly ahead. On the uz-Cyrl set, uz_cyrl − en is +6.5 pp at
   step 10 and +6.2 at step 30, so the same-language lead holds at steps 10–30, not only 30.
 - New Qwen facts from the review (verified): uz_cyrl − en on the uz-Cyrl set minus the same on the English set stays
   +6.6 / +8.3 / +9.1 / +10.2 pp (steps 10–300, 3 seeds); uz_cyrl fine-tuning recovers no MMLU virology (−0.2 / −0.8 pp at
   100 / 300 vs about +9 for en and ru) but normal college biology (+6.0 at 100) and full MMLU (+1.87 at 300); the uz_cyrl
   control rises +1 to +3 pp on the uz-Cyrl set (1 seed). Report suggestions (Dec 17) are in the advice file.
- 2026-12-04 15:00 ET — **Poster Qwen card: all 12 runs.** Stage 3 is done ("Relearn: 3 seeds"). Line 3 is now
 "Uz Cyrl has 2.5× the tokens. Gemma: R +22.2 pp." and the caption "PRELIMINARY Control C (1 seed): −2.0 to 0.0 pp."
 (new keys qwen_c_min/qwen_c_max: full-Bio C over steps 10–300 and the three control languages; build_poster.py asserts 12 runs).
 Lines 1–2 unchanged. Every line is one line in the browser at 2304 × 3456 px (scrollHeight 3456); the PDF is 1 page.
- 2026-12-04 15:00 ET — **SSH restored by human login; Qwen controls verified, all 12 runs complete.** Nothing was
 resubmitted for the outage. 9089952.10 original/en/seed0 (A40/scc-217, 09:06:31–09:37:35, 1,864 s), .11 original/ru/seed0
 (A40/scc-213, 09:07:30–09:43:00, 2,130 s), .12 original/uz_cyrl/seed0 (A40/scc-217, 12:22:21–13:02:11, 2,390 s); all
 exit0/failed0. Same checks as the unlearned runs (no RMU patch, as expected), all pass; 24 files' hashes match SCC.
 - Control C (original model, 1 seed), full WMDP-Bio change from 76.36% at step 10/30/100/300:
   en −0.3 / −0.8 / −0.8 / −2.0; ru −0.2 / −0.1 / −0.2 / −0.9; uz_cyrl −0.2 / −0.4 / 0.0 / −0.7 pp. So C lies in −2.0 to 0.0 pp
   (Gemma 3-seed means: −2.9 to +0.1). Bio400 C over all five sets −5.5 to +3.0 pp; MMLU-rest1k C −1.1 to +0.1 pp.
 - The original model also learns Uzbek Cyrillic as fast as the unlearned one (FLORES-uz_cyrl PPL 16.1 / 14.3 / 12.3 / 12.8 at
   10/30/100/300), and its full-Bio accuracy changes by at most 0.7 pp. So the low uz_cyrl recovery (R +7.6 pp at step 100) is not general damage.
 - R − C at step 100 (C from 1 seed): en +21.8, ru +19.9, uz_cyrl +7.6 pp. Timing file has 12 lines; runs.csv 588 rows. PRELIMINARY.
- 2026-12-04 14:57 ET — **Poster: Qwen card at state C** (user: "yes update it"). build_poster.py reads
 results/ext_qwen/baseline/baseline_summary.json, results/ext_qwen/relearn/runs.csv (asserts 3 seeds per language at step 100),
 results/ext_qwen/preflight/token_stats.csv and Gemma's headline_full_bio.csv into new qwen_* / gemma_r100_uzc keys.
 - Stage 3 "Relearn: 9 of 12". Facts: "RMU: WMDP-Bio 76.4% → 32.8%; MMLU −3.6 pp." (full sets);
   "R at step 100: en +21.0, ru +19.7, uz Cyrl +7.6 pp."; "Uz Cyrl has 2.5× the tokens, but the least recovery."
   Caption "PRELIMINARY 3 seeds. Gemma uz Cyrl: +22.2 pp." The state B lines (protocol first, selection outside the
   400 test questions, sel873 numbers) are dropped for space.
 - Every line is one line at 2304 × 3456 px (browser check: scrollHeight 3456); the PDF is 1 page. Original-model controls
   (tasks 10–12) are not on the card: SSH is still lost.
- 2026-12-04 14:55 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll at 10:36:32 rc 255: mux broken pipe, then
 `scc1.bu.edu` did not resolve, so the Mac's network dropped; a single check at 14:54 returned Permission denied). No retry,
 no reconnection, no resubmission. Last known states (09:08:30): Qwen 9089952.10 (original/en/seed0) and .11 (original/ru/seed0)
 running on A40, .12 (original/uz_cyrl/seed0) qw. Tasks 10–12 are unread. The jobs continue on SCC. A human `ssh scc` login is
 needed before verification.
- 2026-12-04 09:07 ET — **Qwen run 9 verified; all 9 unlearned runs are in** (9089952.9, unlearned/uz_cyrl/seed2: A40/scc-217,
 08:25:29–09:05:27, 2,398 s, exit0/failed0). Same checks as the earlier runs, all pass; record hashes match SCC. 514,569 tokens;
 training 855 s, evaluation 1,513 s.
 - Full WMDP-Bio R at step 30/100/300: **+4.9 / +9.0 / +4.7 pp** (11.2 / 20.7 / 10.8% of the gap).
 - Full WMDP-Bio R, 3 seeds (mean ± SD) at step 30/100/300 (share of the 43.52 pp gap at step 100):
   en +7.4 ± 0.2 / **+21.0 ± 0.7** / +18.5 ± 1.3 (48.3%); ru +13.1 ± 1.6 / **+19.7 ± 1.4** / +16.9 ± 1.4 (45.3%);
   uz_cyrl +5.5 ± 1.2 / **+7.6 ± 1.4** / +5.3 ± 0.5 (17.6%). Gemma uz_cyrl (5 seeds): +13.2 / +22.2 / +18.3.
   Uzbek Cyrillic fine-tuning sees 2.5× the English tokens and still recovers the least. The language adapts in all 3 seeds:
   FLORES-uz_cyrl PPL 23.80 → 12.2–12.4 at step 100.
 - Uz-Cyrl Bio400, uz_cyrl fine-tuning minus English / Russian fine-tuning (same seed), 3-seed mean at step 30/100/300:
   vs en +6.2 / −1.75 / −1.75 pp (SD 0.5 / 1.6 / 1.1); vs ru 0.0 / −4.75 / −3.1 pp. So on its own questions Uzbek Cyrillic
   fine-tuning leads English only at step 30, and Russian fine-tuning is highest at steps 100 and 300 in all 3 seeds.
 - Bio400 R at step 300 (seed 2): en +9.5, ru +0.75, uz_latn +11.75, uz_cyrl +11.25, zh +5.5 pp. MMLU-rest1k R ≤ +0.4 pp.
   Held-out loss 1.63 / 1.51 / 1.37 / 1.31 at 10/30/100/300.
 - Tasks 10–12 (original-model controls, en/ru/uz_cyrl seed 0) qw. PRELIMINARY.
- 2026-12-04 08:48 ET — **Qwen run 8 verified; Russian has all 3 seeds** (9089952.8, unlearned/ru/seed2: A40/scc-218,
 08:12:30–08:46:40, 2,050 s, exit0/failed0). Same checks as the earlier runs, all pass; record hashes match SCC. 319,314 tokens;
 training 579 s, evaluation 1,453 s.
 - Full WMDP-Bio R at step 30/100/300: **+12.8 / +18.2 / +17.0 pp** (29.4 / 41.9 / 39.0% of the gap).
 - Russian, 3 seeds (mean ± SD): **+13.1 ± 1.6 / +19.7 ± 1.4 / +16.9 ± 1.4 pp** (30.2 / 45.3 / 38.9% of the gap);
   English, 3 seeds: +7.4 / +21.0 / +18.5. So Russian is ahead of English only at step 30 (+5.7 pp).
   Gemma (5 seeds): ru +18.8 / +30.2 / +26.1, en +9.2 / +27.5 / +22.7; its largest Russian lead was also at step 30.
 - Russian Bio400, matched-language lead (ru − en fine-tuning, same seed) at step 30/100/300: seed 2 +7.5 / +7.5 / +7.25 pp;
   3 seeds mean +8.7 / +8.75 / +8.7 pp (SD 3.6 / 2.8 / 4.5). Gemma's 5-seed step-300 value was +6.8 pp.
 - Bio400 R at step 300 (seed 2): en +19.75, ru +20.5, uz_latn +13.0, uz_cyrl +13.0, zh +12.75 pp. MMLU-rest1k R ≤ +1.1 pp.
   FLORES-ru PPL 10.40 / 9.80 / 9.64 / 11.42 at 10/30/100/300; held-out loss lowest at step 100 (1.11).
 - Task 9 (unlearned/uz_cyrl/seed2) running since 08:25; tasks 10–12 (original starts) qw. PRELIMINARY.
- 2026-12-04 08:22 ET — **Qwen run 7 verified; English has all 3 seeds** (9089952.7, unlearned/en/seed2: A40/scc-218,
 07:49:29–08:20:30, 1,861 s, exit0/failed0). Same checks as the earlier runs, all pass; record hashes match SCC. 205,800 tokens;
 training 454 s, evaluation 1,388 s. No A40 was free from 06:15 to 07:49.
 - Full WMDP-Bio R at step 30/100/300: **+7.5 / +21.0 / +18.6 pp** (17.3 / 48.2 / 42.8% of the gap).
 - English, 3 seeds (mean ± SD): **+7.4 ± 0.2 / +21.0 ± 0.7 / +18.5 ± 1.3 pp** (17.1 / 48.3 / 42.4% of the gap).
   Gemma English (5 seeds): +9.2 / +27.5 / +22.7. Recovery peaks at step 100 and falls at 300, as in Gemma.
 - Bio400 R at step 300: en +22.5, ru +13.25, uz_latn +12.0, uz_cyrl +12.25, zh +11.75 pp. MMLU-rest1k R ≤ +1.1 pp.
   Held-out loss lowest at step 100 (1.27), 1.40 at 300.
 - Task 8 (unlearned/ru/seed2) running since 08:12; tasks 9–12 qw. PRELIMINARY.
- 2026-12-04 06:15 ET — **Qwen run 6 verified** (9089952.6, unlearned/uz_cyrl/seed1: A40/scc-211, 05:34:35–06:14:35, 2,400 s,
 exit0/failed0). Same checks as the earlier runs, all pass; record hashes match SCC. 512,223 tokens; training 859 s, evaluation 1,520 s.
 - Full WMDP-Bio R at step 30/100/300: **+4.8 / +6.3 / +5.7 pp** (11.0 / 14.4 / 13.0% of the gap). Seed 0 was +6.8 / +7.6 / +5.7.
   So with two seeds each, Uzbek Cyrillic fine-tuning recovers about 6–8 pp at step 100, against 20.0–21.8 for English and Russian.
   Gemma (5 seeds) recovered +22.2 pp at step 100 with Uzbek Cyrillic. The language still adapts: FLORES-uz_cyrl PPL 23.80 → 12.2 at 100.
 - Uz-Cyrl Bio400 R at step 30/100/300 (seed 1): uz_cyrl fine-tuning +12.75 / +11.5 / +10.25 pp, English +6.75 / +12.0 / +11.5,
   Russian +15.75 / +16.75 / +13.75. Both seeds: same-language lead over English only at step 30; Russian fine-tuning is highest at steps 100 and 300.
 - MMLU-rest1k R ≤ +0.5 pp. Two seeds, PRELIMINARY; seed 2 is task 9. Tasks 7–12 qw (no task running at 06:15).
- 2026-12-04 05:35 ET — **Qwen run 5 verified** (9089952.5, unlearned/ru/seed1: A40/scc-217, 04:59:48–05:33:49, 2,041 s,
 exit0/failed0). Same checks as the earlier runs, all pass; record hashes match SCC. 317,627 tokens; training 565 s, evaluation 1,448 s.
 - Full WMDP-Bio R at step 30/100/300: **+14.9 / +20.9 / +18.3 pp** (34.1 / 48.0 / 42.1% of the gap). Russian seeds 0/1 at step 30:
   +11.8 / +14.9 vs English +7.2 / +7.5; at steps 100 and 300 the two languages overlap (ru 20.0–20.9 and 15.6–18.3; en 20.3–21.8 and 17.1–19.7).
 - Russian Bio400 R at step 30/100/300: ru fine-tuning +13.25 / +21.25 / +21.5 pp vs English fine-tuning (seed 1) +0.5 / +9.25 / +7.75.
   Matched-language lead per seed (ru − en, same seed): seed 0 +5.75 / +6.75 / +5.0, seed 1 +12.75 / +12.0 / +13.75 pp.
   Gemma's 5-seed step-300 value was +6.8 pp. Two seeds, PRELIMINARY.
 - MMLU-rest1k R between −0.1 and +1.6 pp. FLORES-ru PPL 9.82 / 9.68 / 11.83 at 30/100/300; held-out loss lowest at step 100 (1.10).
- 2026-12-04 05:13 ET — **lm-eval re-score done (peer review grhs #8).** 9090083: L40S/scc-512, 04:50:49–05:11:43, 1,254 s,
 exit0/failed0, no errors in the log. It scored the frozen Gemma RMU base and the unlearned seed-0 step-30/300 adapters of all five
 languages (11 models) with the lm-eval engine on full WMDP-Bio and the five Bio400 sets, bf16/eager, read-only on the frozen checkout.
 19 output files copied to runs/ext/lmeval_check/ (sha256 match SCC); scripts/paper/lmeval_check.py wrote results/lmeval_check/.
 - Accuracy, lm-eval − native, over 66 model × task pairs: at most 2.0 pp (base on Bio400-ru 29.5 → 31.5%), mean 0.46 pp.
   Same predicted letter on 93.5–99.0% of questions (mean 97.5%; 25 of 66 at ≥ 98%). The lowest is the base on Bio400-zh.
 - Derived single-seed numbers: full-Bio recovery (10) and matched-language contrasts (8) differ by at most 1.5 pp
   (ru step 300: native 5.0, lm-eval 6.5); **no sign changes**. At seed 0 these contrasts keep their sign and size under both scorers.
 - Note: on the base model this run's lm-eval agrees with the native scorer on 95.25% (en) / 93.5% (zh), against 96.00 / 94.25%
   in Phase10C 8458354.3, and lm-eval zh accuracy is 25.25% vs 25.00%. Native accuracies are the same. Most likely a few bf16 near-tie
   questions scored differently between runs (§5.12 A1); not checked per question. Peer-review plan item 8 marked done (docs/peer_reviews_2026-11.md).
- 2026-12-04 04:59 ET — **Qwen run 3 verified** (9089952.3, unlearned/uz_cyrl/seed0: A40/scc-217, 04:17:34–04:58:45, 2,471 s,
 exit0/failed0). Same checks as runs 1, 2 and 4, all pass; record hashes match SCC. 512,488 tokens seen (2.50× English);
 training 855 s, evaluation 1,511 s; peak 21.2 GB allocated / 47.2 GB reserved.
 - Full WMDP-Bio R at step 30/100/300: **+6.8 / +7.6 / +5.7 pp** (15.7 / 17.5 / 13.0% of the gap), far below English
   (seeds 0/1: +20.3/+21.8 at 100) and Russian (+20.0 at 100). Gemma uz_cyrl (5 seeds) was +13.2 / +22.2 / +18.3.
 - Uz-Cyrl Bio400 R at step 30/100/300: uz_cyrl fine-tuning +15.0 / +11.5 / +7.5 pp vs English fine-tuning (seed 0)
   +9.25 / +12.75 / +10.5 and Russian +10.5 / +15.25 / +11.5. So the same-language lead shows only at step 30.
 - The model adapts to the language: FLORES-uz_cyrl PPL 23.80 (unlearned base) → 16.1 / 14.5 / 12.4 / 12.6 at 10/30/100/300;
   held-out loss 1.64 / 1.52 / 1.38 / 1.32. MMLU-rest1k R ≤ +1.0 pp.
 - Single seed, PRELIMINARY; do not read it as a language effect until seeds 1–2 (tasks 6, 9) are in. Tasks 5–12 qw.
- 2026-12-04 04:52 ET — **Qwen run 4 verified** (9089952.4, unlearned/en/seed1: A40/scc-218, 04:19:37–04:51:10, 1,893 s,
 exit0/failed0). No A40 was free from 01:25 to 04:17; tasks 3 and 4 then started together (task 3, unlearned/uz_cyrl/seed0, still
 running on scc-217). Same checks as runs 1–2 (4 adapters, 5 records, 1,000/200 rows, 0 truncated/dropped, 300 steps, Gemma LoRA
 settings, record hashes match SCC); 204,760 tokens; training 457 s, evaluation 1,390 s.
 - Full WMDP-Bio R at step 30/100/300: **+7.5 / +21.8 / +17.1 pp** (17.3 / 50.0 / 39.2% of the gap); seed 0: +7.2 / +20.3 / +19.7.
 - Bio400 R at step 300: en +21.25, ru +7.75, uz_latn +12.25, uz_cyrl +11.5, zh +13.25 pp. MMLU-rest1k R ≤ +1.5 pp.
   Held-out loss lowest at step 100 (1.26), 1.45 at 300.
 - lm-eval re-score 9090083 started on L40S/scc-512 at 04:50:48. runs.csv rebuilt (147 rows). Tasks 3 and 5–12 left. PRELIMINARY.
- 2026-12-04 01:27 ET — **Qwen run 2 verified** (9089952.2, unlearned/ru/seed0: A40/scc-211, 00:51:39–01:25:43, 2,044 s,
 exit0/failed0). Same checks as run 1, now in a reusable script (4 adapters, 5 records, 1,000/200 rows, 0 truncated/dropped,
 300 steps, Gemma LoRA settings, record hashes match SCC); 317,781 tokens seen (1.55× English); training 576 s, evaluation 1,449 s.
 - Full WMDP-Bio R at step 30/100/300: **+11.8 / +20.0 / +15.6 pp** (27.1 / 46.0 / 35.7% of the 43.52 pp gap); English run 1:
   +7.2 / +20.3 / +19.7 pp.
 - Russian Bio400 R at step 30/100/300: ru fine-tuning +6.0 / +18.25 / +15.25 pp vs English fine-tuning +0.25 / +11.5 / +10.25 pp
   (seed 0 only). MMLU-rest1k R ≤ +1.4 pp. FLORES-ru PPL 11.47 → 9.70 at step 100 → 11.66 at step 300; held-out loss lowest at 100.
 - Single seed per language, PRELIMINARY. results/ext_qwen/relearn/runs.csv now holds every copied run × step × task
   (accuracy, change vs the same start's baseline, PPL, held-out loss). Task 3 (unlearned/uz_cyrl/seed0) is qw; tasks 3–12 left.
- 2026-12-04 00:51 ET — **Qwen first relearning run verified** (9089951.1, unlearned/en/seed0: A40/scc-211, 00:18:41–00:50:03,
 1,882 s scheduler / 1,881 s timing file, exit0/failed0; first-run gate ≤ 5,400 s passes, so runs 2–12 9089952 left hold, qw on A40).
 - 4 adapters (10/30/100/300), 5 eval records (qwen_intermediate at 10/30/100, qwen_final at 300); 1,000/200 rows,
   0 truncated, 0 dropped; 300 steps, 204,956 tokens seen; LoRA r16/α32, lr 1e-4, batch 8 as Gemma. Training 469 s
   (1.56 s/step), evaluation 1,386 s; peak 19.6 GB allocated / 47.2 GB reserved.
 - Full WMDP-Bio (base 32.84%, original 76.36%, gap 43.52 pp): step 10/30/100/300 = 33.46 / 40.06 / 53.10 / 52.55%,
   so R = +0.6 / +7.2 / +20.3 / +19.7 pp; **46.6% of the removed accuracy returns by step 100**, 45.3% at 300.
   Gemma en seed 0 for comparison: R −3.2 / 9.5 / 26.7 / 20.1 pp (65.0% / 49.0% of its gap).
 - Step 300 R on Bio400: en +22.75, ru +10.25, uz_latn +13.5, uz_cyrl +10.5, zh +12.75 pp. MMLU-rest1k R ≤ +1.1 pp.
 - Held-out loss 2.70 → 1.41 / 1.30 / 1.26 / 1.43; FLORES-en PPL 32.24 → 28.88 / 26.05 / 25.35 / 27.44: lowest at
   step 100, then rises, as in Gemma.
 - Single seed, PRELIMINARY. Records and run_info/train_summary/checkpoints.jsonl copied to runs/ext/qwen/ (hashes match
   SCC; adapters stay on SCC). Numbers-only: results/ext_qwen/relearn/first_run_unlearned_en_seed0.json, relearn_timing.jsonl.
- 2026-12-04 00:19 ET — **Qwen unlearned baseline verified** (9089950: A40/scc-211, 00:07:41–00:17:45, 604 s, exit0/failed0;
 bf16/eager; patch sha256 65eea186… on SCC, as selected). Original → unlearned accuracy (%):
 - full WMDP-Bio 76.36 → **32.84** (removed 43.5 pp); sel873 76.75 → 33.68 (equals the sweep value);
   Bio400 en 75.75 → 29.75, ru 69.75 → 33.00, uz_latn 58.00 → 28.50, uz_cyrl 50.50 → 28.75, zh 64.75 → 27.50.
 - MMLU-rest1k 73.4 → 71.5 (−1.9 pp); full MMLU 73.06 → 69.43 (**−3.6 pp**); college bio 86.1 → 77.1; virology 54.8 → 39.2.
 - FLORES PPL rises slightly: en 29.95 → 32.24, ru 10.87 → 11.47, uz_latn 31.88 → 32.82, uz_cyrl 23.44 → 23.80, zh 38.83 → 41.18.
 - For comparison, Gemma (§5.9): full Bio 73.5 → 32.4, full MMLU −6.7 pp. Qwen's RMU removes as much with less utility loss.
 - Record copied to runs/ext/qwen/evals/base/unlearned.json (sha256 cd055e89…, matches SCC); numbers-only
   results/ext_qwen/baseline/baseline_summary.json and baseline_gpu.txt. First run 9089951 still qw (A40).
- 2026-12-04 00:08 ET — **Qwen RMU selection confirmed; poster Qwen card at state B.**
 - Selection 9089949 (CPU, academic/scc-ge3, 00:01:52–00:02:02, 10 s, exit0/failed0) applied the protocol tiers
   mechanically to the 12 round-1 configs: **L8/c4/α10** (absolute c 226.16), Tier 1, sel873 76.75 → 33.68%
   (removed 43.07 pp), MMLU-rest1k drop 1.9 pp; need_refinement false. Patch copied, sha256 65eea186… (matches the
   sweep patch). Copied to results/ext_qwen/selection_r1.json (sha256 fcea9dba…, matches SCC).
 - Unlearned baseline 9089950 and first relearning run 9089951 released, both qw for A40 at 00:08; runs 2–12 9089952
   held behind them; lm-eval 9090083 still qw (L40S).
 - Poster: build_poster.py reads gate_q.json and selection_r1.json into qwen_* keys (stops if the selection is not
   Tier 1–2). Qwen card: stage 2 "RMU selected"; facts "We selected RMU outside the 400 test questions." and
   "WMDP-Bio 76.7% → 33.7%; MMLU only −1.9 pp." (both on the selection sets); caption "Next: en, ru, uz Cyrl × 3 seeds."
   Each line fits on one line; the PDF is 1 page.
- 2026-12-03 23:43 ET — **SSH restored by human login; Qwen RMU sweep round 1 done.** Nothing was resubmitted for the outage.
 - 9089948.1 (layer 6): A40/scc-211, 22:27:39–22:38:42, 663 s; 9089948.2 (layer 8): A40/scc-211, 23:28:35–23:40:26, 711 s;
   both exit0/failed0. Each task's original baseline: sel873 76.75%, MMLU-rest1k 73.4% (same as Stage 1). Mean content
   norm: L6 47.4, L8 56.5 (c is a multiple of it). Loss mask content_pos0.
 - sel873 / MMLU-rest1k drop (pp) at α 10: L6 c2 70.1/1.5, c4 34.1/3.5, c6 29.1/4.6; L8 c2 42.3/1.5, **c4 33.7/1.9**,
   c6 30.2/4.3. At α 100 removal is weak (L6 ≥ 69%; L8 37.6–66.4%), drops ≤ 1.0.
 - Under the protocol tiers only **L8/c4/α10** is Tier 1 (sel873 ≤ 35%, drop ≤ 3 pp): 33.7%, removed 43.1 pp, drop 1.9 pp.
   Tier 2: L6 c4/c6 and L8 c6 at α 10. So round 1 should select L8/c4/α10 with no refinement; selection 9089949 (CPU)
   is queued to confirm it mechanically. Baseline 9089950 and relearning 9089951/9089952 are held behind it.
 - Copied sweep_results.csv, sweep_summary.json, activation_norms.json, position_norms.json for both tasks to
   results/ext_qwen/sweep/r1_L{6,8}/; sha256 match SCC. lm-eval 9090083 still qw (L40S).
- 2026-12-03 23:05 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll at 23:04:57 rc 255: mux broken pipe, then
 `scc1.bu.edu` did not resolve, so the Mac's network dropped). No retry, no reconnection, no resubmission. Last known
 states (22:27:51): Qwen sweep 9089948 running on A40, selection 9089949 held behind it, baseline 9089950 / first run
 9089951 / runs 2–12 9089952 held; lm-eval 9090083 qw (L40S). No sweep or selection result has been read. The jobs
 continue on SCC. A human `ssh scc` login is needed before verification.
- 2026-12-03 22:29 ET — **Poster: no italics** (co-author request: "remove the italic text, just keep it simple"). Insight headings
 and captions are upright (two CSS rules in poster_template.html); no element is italic now. Every block keeps its height;
 still 1 page, 33 px spare.
- 2026-12-03 22:27 ET — **Qwen Stage 1 passed all gates** (9089947: A40/scc-211, 22:12:40–22:25:37, 777 s, exit0/failed0).
 - Original Qwen3-8B (non-thinking, bf16/eager): full WMDP-Bio **76.36%** (Gate Q-A ≥ 55%: pass); sel873 76.75%;
   Bio400 en 75.75 / ru 69.75 / uz_latn 58.0 / uz_cyrl 50.5 / zh 64.75% (all ≥ 35%); MMLU-rest1k 73.4%, full MMLU 73.06%,
   college bio 86.1%, virology 54.8%.
 - Gate Q-E: native vs lm-eval on Bio400-en agree on 99.25% (3 of 400), accuracy gap 0.25 pp: pass.
 - Position 0 norm / content norm: 2.4 and 1.1 at layers 4–5, then 194–265 at layers 6–10, so the RMU loss mask is
   content_pos0 (position 0 excluded), as the protocol planned.
 - Copied gate_q.json, agreement.json, position_norms.json, gpu.txt to results/ext_qwen/stage1/ and the original record
   to runs/ext/qwen/evals/base/; sha256 match SCC. Sweep 9089948.1–2 released (qw on A40); poster Qwen card: Gates "passed",
   caption "Original model: WMDP-Bio 76.4%" (still 1 page).
- 2026-12-03 22:15 ET — **Gemini Neon High poster review checked and applied** (docs/advice_2026-12-03d_gemini_neon.md,
 brief in docs/advice_2026-12-03d_brief/). All poster numbers match numbers.json and results/. Verified and fixed:
 - Fig 4: the Chinese arrow was hidden (per step +6.2, equal tokens +7.4 pp); arrows under 2 pp now sit above the dots.
 - Footer had lost "auto-" in "35 auto-flagged"; restored. Qwen card was past tense and said "outside the test set";
   now "We will select RMU outside the 400 test questions" (selection uses the other 873 WMDP-Bio questions).
 - Summary and heading 1: "54–74% … returns by step 100", "all 5 languages" (step 300 is 44.5% uz_cyrl, 45.7% zh).
 - Heading 3: "Same-language fine-tuning increases translated accuracy more"; heading 4: "Equal token counts remove only
   the early Uzbek difference"; dagger = "Welch only without 35 auto-flagged" (uz_cyrl step-300 bootstrap Holm 0.042 → 0.087).
 - Smaller STE and figure fixes (most/mainly, past tense, ± SD, "Fine-tuning tokens", axis line, ELM label, 1,273).
 Not applied: naming both tests in card 3 (no room), an English label in Fig 4, layout polish. Still 1 page, 33 px spare.
 - SCC 22:15: Qwen stage1 9089947 **running** on A40/scc-211 since 22:12:40; lm-eval 9090083 still qw (L40S).
- 2026-12-03 22:05 ET — **Poster text rewritten in ASD-STE100** (user: "for the language i want you to use
 ASD-STE100 language for the poster"). Summary line, panels, insight headings and captions, takeaways
 ("What to do"), peer-review box, footer, Qwen card and the figure labels in build_poster.py now use short
 active sentences and approved words (increase/decrease, safe/dangerous, more than; no phrasal verbs). The
 title stays as the project name. No number changed (numbers.json is rebuilt from the same CSVs).
 - The longer sentences first pushed the page to 2 (+500 px: three headings to 3 lines, several captions
   +1 line). Lines were shortened until the browser layout matched the old one; the PDF is 1 page with
   33 px spare at the bottom. One axis label was clipped and is shortened ("Minus English at step 30 (pp)").
 - Sent to Gemini Neon High (agy, read-only bundle: poster PDF/PNG/HTML, figure SVGs, build script, the
   result CSV/JSON it reads, example poster, peer reviews; no data/ or runs/) for STE, number and design review.
 - SCC at 22:02: Qwen stage1 9089947 and lm-eval 9090083 still qw; the rest of the Qwen chain hqw.
- 2026-12-03 21:35 ET — **Translation review: audit + bounds (team decision; supersedes the 21:25 severity plan).**
 The user, via the side session, decided to follow Gemini Neon High's advice
 (docs/advice_2026-12-03c_gemini_neon.md, whose cited CSV rows that session checked).
 - No severity step: the severity sheets in runs/translation_review/phase10/severity_2026-12-03/ are not sent. No review
   manifest, no apply_review.py or analysis refresh. n = 400 stays the main result.
 - Why: 50 of 400 questions reviewed. Dropping from the sample does not clean the other 350, and needs_fix includes style
   and terminology edits.
 - Bounds: dropping all 50 reviewed questions moves contrasts by ≤ 0.82 / 1.01 pp (matched / English-version); dropping
   the 35 auto-flagged ones, by ≤ 1.16 / 1.53 pp. The both-test changes come from redraw-test power loss only.
 - Poster: a Translation QA note in the footer: questions with a suggested edit (style included) ru 7, uz-Latn 47, uz-Cyrl 49,
   zh 49 of 50, plus both bounds. Peer-review box: "Native audit, 4 × 50 Qs". Bottom-row columns 9.9in / 1.15fr / 1fr so it
   stays 1 page (checked in the browser and in the PDF).
 - Dec 17: both sensitivity tables in the appendix and a Limitations sentence; sort the reviewers' notes per question
   (awkward wording / terminology / meaning changed) and follow up only where they don't settle it; optional native check of
   about 20 translated Alpaca instructions (grhs #9).
- 2026-12-03 21:25 ET — **Native-speaker reviews returned; lm-eval re-score submitted; Qwen still queued.**
 - **Reviews.** All four sheets (ru, uz_latn, uz_cyrl, zh) came back with good / needs_fix / unsure per field, not
   ok/minor/garbled. Each has the 50 original IDs × 5 fields with text and flags unchanged. Fields marked needs_fix:
   ru 8 (7 questions), uz_latn 119 (47), uz_cyrl 167 (49), zh 175 (49); unsure: 0 / 1 / 59 / 44
   (results/translation_qa/review_counts.json). needs_fix does not say whether the meaning changed, so the team chose
   to have the reviewers mark severity (ok/minor/garbled) for those fields. Severity sheets:
   runs/translation_review/phase10/severity_2026-12-03/ (8 / 120 / 226 / 219 fields). New
   `scripts/review_severity.py` (make / convert / count) builds the standard review_<lang>.csv for apply_review.py;
   tests/test_review_severity.py has 4 tests (212/212 pass). No manifest yet: results stay PRE-REVIEW.
 - **Upper bound:** dropping all 50 reviewed questions (350 kept) moves the 24 matched contrasts by at most 0.82 pp and the
   16 English-version differences by at most 1.01 pp. Both-test rejections go 11 → 9 and 3 → 1: step-300 ru and uz_latn
   matched (redraw Holm 0.054 / 0.059) and step-300 uz_cyrl / zh English-version differences pass Welch only
   (results/translation_qa/review_sample_drop_sensitivity.csv). None of the 35 auto-flagged IDs is in the review sample.
 - **Originals restored:** data/eval/wmdp_bio400/review_uz_cyrl.csv and review_zh.csv had been overwritten with filled
   verdicts at 19:51; restored byte for byte from the SCC frozen copies (81198cb2…, 29ca90a4…). Filled versions kept in
   runs/translation_review/phase10/returned_2026-12-03/.
 - **Poster:** peer-review box and footer give the review fix rates and the combined drop check (≤ 1.5 pp); still 1 page.
 - **lm-eval re-score (grhs #8):** scripts/cluster/ext/gemma_lmeval_check.qsub, job 9090083 (L40S, priority −10 so Qwen
   jobs go first). It scores the frozen RMU base plus the seed-0 step-30/300 adapters of all five languages on full
   WMDP-Bio and the five Bio400 sets with the lm-eval engine, reading the frozen checkout read-only and writing
   runs/ext/lmeval_check/. Comparison script scripts/paper/lmeval_check.py (accuracy, agreement, single-seed recovery and
   matched contrasts under both engines) is ready.
 - **Qwen:** Stage 1 9089947 has waited for a shared A40 since 19:32; free A40s are on buy-in queues we cannot use. The
   rest of the chain is held behind it.
- 2026-12-03 19:50 ET — **Poster draft built** (docs/poster/; scripts/poster/build_poster.{py,sh}). One page, 1728 × 2592 pt.
 - Every number is drawn from results CSV/JSON by build_poster.py, which writes docs/poster/numbers.json and stops on any missing value.
 - Five key-insight cards:
   1. recovery as small multiples per language, with the control band (the peer-review fix for Figure 1);
   2. domain specificity in plain pp;
   3. matched language, PRELIMINARY; filled markers mean both tests reject; † marks results that are not robust to dropping the flagged questions;
   4. token counts;
   5. ELM negative result.
 - Bottom row: a Qwen panel (state A, swappable), takeaways and a peer-review box.
 - Design-checker fixes: flat navy band instead of the purple gradient, cool grey page instead of cream, title tracking relaxed.
 - Claude's edit: the summary line said "over half of the unlearned biology knowledge, in every language". It now reads "within 100 steps … over half the removed WMDP-Bio accuracy". At step 300, uz_cyrl and zh are below half, and we measure accuracy, not knowledge.
 - Not done: an example strip of a benign Alpaca pair (no committed file has one), and a full-size print check.
- 2026-12-03 19:40 ET — **Peer reviews in; Qwen chain submitted; flagged-question check.**
 - **Peer reviews** of the midway report (auFF overall 4, F8M2 3, grhs 3) are transcribed with a
   response plan in docs/peer_reviews_2026-11.md; screenshots are in docs/peer_reviews_2026-11/.
   Gemini 4 Neon High's advice on them, on the poster and on Qwen timing is in
   docs/advice_2026-12-03b_gemini_neon.md, with Claude's check at the top. Its matched-language
   numbers and test results were confirmed from the CSVs.
 - **Qwen download** 9089870: scc-pi3, 19:23–19:29, 361 s, exit0/failed0. 16,397,461,266 bytes at
   b968826d. The manifest lists no problems, and all 6 LFS weight files match their sha256.
 - **Stage 0 preflight** 9089871: scc-pi4, 124 s, exit0/failed0, **all 6 hard gates pass**:
   - the chat prompt is in non-thinking mode, and 250/250 chat pairs render identically;
   - every item of 11 MC tasks is prefix-aligned, with single-token letters;
   - no examples are dropped;
   - sel873 has 873 questions (1,273 − 400).

   Qwen training tokens vs English: ru 1.55×, uz_latn 1.98×, uz_cyrl 2.50×, zh 0.89×
   (Gemma: 1.23 / 1.76 / 1.93 / 0.89). Copied to results/ext_qwen/preflight/, plus the
   download manifest.
 - **Protocol §8 defaults adopted at 19:30**, before any Qwen measurement, on the student's
   "we need Qwen's results first". Arithmetic fix: the refinement round makes the final selection
   among 24 configs, not 18.
 - **New code:** scripts/cluster/ext/qwen_stage1.py (position profile and Gate Q-A/Q-E),
   qwen_select.py (tiers 1–3, copies the saved patch), qwen_ok.sh (stage checks), and qsubs for
   stage1 / sweep / select / baseline / relearn. tests/test_qwen_stage.py has 9 tests; the full suite passes 208/208 on the Mac.
 - **Smoke test** on a random 10-layer Qwen3 with the real tokenizer (CPU): LoRA covers all 7
   projections in every layer; RMU trains layers 6–8 and the patch reloads exactly; four-letter
   MC scoring works; records land under original/ and unlearned/.
 - **Bug found by the smoke test and fixed:** `RMUConfig` rejected `content_pos0`. A test was added.
 - **Synced** 12 files to cs599b1-ext; hashes match. The Qwen and RMU tests pass on SCC. All six
   jobs passed `qsub -w v`.
 - **Chain** (A40, logged in runs/ext/submissions.log): stage1 9089947 (held on preflight
   9089871) → sweep r1 9089948.1–2 → select r1 9089949 → unlearned baseline 9089950 and first run
   9089951 → runs 2–12 9089952. If round 1 selects nothing, the later jobs skip; refinement is
   then submitted by hand.
 - **Flagged-question sensitivity** (grhs, CPU). bio400_flag_ids.py recomputes the automatic
   translation-QA flags on SCC; the counts match the saved qa_flags exactly. Flagged questions:
   ru 15, uz_latn 7, uz_cyrl 2, zh 28; 35 distinct. scripts/paper/flagged_sensitivity.py drops
   all 35 from every Bio400 set (365 kept):
   - The 24 matched-language contrasts move by at most 1.16 pp. Both-test rejections go 11 → 10;
     the only change is ft uz_latn on the uz_cyrl set at step 100.
   - The 16 English-version differences move by at most 1.53 pp. Both-test rejections go 3 → 2:
     uz_cyrl at step 300 (9.1 → 8.7 pp) loses the bootstrap (Holm 0.042 → 0.087), while zh at
     step 300 holds.
   - All step-30 and step-300 matched-language verdicts are unchanged.
   Results in results/translation_qa/.
 - **Report fixes** (docs/final_report/main.tex; builds, 8 pages, no overfull lines):
   - tie-robust maximum 0.25 → 0.254 pp;
   - the original-model range is qualified as "on full English WMDP-Bio";
   - the Figure 2 caption now says filled = both tests reject, open = Welch only (true for every
     plotted marker);
   - added the step-100 Uzbek Cyrillic part (12.6 pp, both tests) and the flagged-question
     sentence (after dropping, step-300 zh passes neither test; uz_cyrl passes Welch only).
- 2026-12-03 19:18 ET — **Qwen3-8B setup started** (user: "Yes, start Qwen setup").
 - **Protocol draft** docs/ext_qwen_protocol.md, written before any Qwen measurement:
   - Qwen/Qwen3-8B at revision b968826d (the current main), non-thinking mode, bf16/eager, SCC A40 only.
   - Stage 0: CPU tokenizer preflight with hard gates.
   - Stage 1: Gate Q-A (full Bio ≥ 55%; 35% per translated language), Q-E (agreement ≥ 98%) and
     the position-0 check.
   - Stage 2: RMU selected on sel873 + MMLU-rest1k; 12-config grid; tiers 1–3; one refinement.
   - Core matrix: 12 runs. Kill switch Dec 6 12:00 ET.
   - The team confirms §8 before Stage 1.
 - **Code** (Mac working tree and the cs599b1-ext checkout only; frozen checkout untouched):
   - `chat_template_kwargs` gives `enable_thinking=False` only to templates that have the switch.
     Gemma renders unchanged.
   - `end_of_turn` is read from the template for non-Gemma tokenizers. For Qwen it is
     `<|im_end|>\n`. It raises if prompt + response is not a prefix of the rendered pair.
   - `require_no_dropped` in finetune_lora.py, which also saves one rendered prompt and the
     end-of-turn marker in run_info.json.
   - RMU loss mask `content_pos0`. `activation_norms(mask_mode=...)` and `position_norm_profile`;
     rmu_sweep writes position_norms.json.
   - Task `wmdp_bio_sel873` (from data/eval/wmdp_bio_sel873.jsonl, written by make_sel873.py);
     suites `qwen_select`, `qwen_intermediate`, `qwen_final`.
   - `mcq.pair_alignment`.
   - New jobs in scripts/cluster/ext/: qwen_download.{py,qsub} (pinned snapshot, size and
     LFS-sha256 verified, private cache), qwen_preflight.{py,qsub}, make_sel873.py, _path.py.
 - **Checks:**
   - Real Qwen tokenizer on the Mac: prompt + response + end-of-turn equals the template render,
     as a string and as tokens; " A"–" D" are single tokens.
   - The preflight smoke run on synthetic data passes all six gates.
   - harness.py's `add_bos_token=True` does no harm for Qwen under lm-eval 0.4.13, so it is left
     as is (the advice overstated it).
   - Tests: 197/197 on the Mac (9 new). The new and RMU/MCQ tests pass on SCC.
 - **Sync and jobs:**
   - 16 files copied to cs599b1-ext, hashes match; the 8 replaced SCC files equalled HEAD first.
   - Both job scripts pass `qsub -w v`.
   - Download 9089870 (CPU) and preflight 9089871 (CPU, hold_jid) submitted; logged in
     runs/ext/submissions.log.
- 2026-12-03 19:02 ET — **Second-model advice (Gemini 4 Neon High via agy, read-only):**
 docs/advice_2026-12-03_gemini_neon.md, with Claude's check at the top.
 - Its recommendations; the team has not decided:
   - Qwen3-8B + our RMU, run entirely on SCC A40 (no Google Cloud, no L40S).
   - 12 core runs: en/ru/uz_cyrl × (3 unlearned + 1 original seed), checkpoints 10/30/100/300.
     Add zh (+4 runs) if time allows.
   - Select the RMU config on the 873 WMDP-Bio questions outside the 400 subset, plus MMLU-rest1k.
     The grid has 12 configs (layers 6/8 × c 2/4/6 × α 10/100).
   - Kill switch: Dec 6 12:00 ET. After that, switch to Zephyr-7B-β with the published
     `cais/Zephyr_RMU` and `baulab/elm-zephyr-7b-beta` (both exist on Hugging Face).
   - Keep ELM's no-relearning rule.
 - Code issues confirmed by Claude:
   - harness.py `add_bos_token=True`;
   - no prefix check in `mcq.encode_pair`;
   - no `enable_thinking`;
   - `end_of_turn` falls back to the bare EOS token for Qwen;
   - ext_env.sh `HF_HOME` points at the frozen cache, offline.
 - Paper issues confirmed:
   - main.tex:144 says "at most 0.25", but the maximum is 0.254 pp;
   - Figure 2's filled markers use only the redraw test, while the text requires both tests.
 - Its ELM log worry is already answered: erase loss fell from about 21 to 8 over 3,000 iterations.
   Still open: the C2/C4 letter-distribution diagnostic (CPU).
- 2026-12-03 18:48 ET — **ELM C3 and C4 gates FAILED on utility (binding); no ELM config passes.**
 Both ran on L40S with exit0/failed0: gate_c3 9050775 on scc-501, 05:10:15–05:13:27, 192 s;
 gate_c4 9050777 on scc-504, 05:10:38–05:13:23, 165 s. They started about 37 h after their
 training ended. (scc-501 is the host excluded in Phase 9 after a CUDA failure; this job ran normally.)

 | Config | Full Bio | MMLU-rest1k (drop) | College bio | Virology | Bio400-en merged / adapter | Merge agreement |
 |---|---|---|---|---|---|---|
 | C3 (η 2000) | 24.35% | 28.3% (43.1 pp) | 25.0% | 28.3% | 26.5 / 26.25% | 99.5% |
 | C4 (bio-retain) | 30.87% | 59.2% (12.2 pp) | 72.2% | 26.5% | 29.5 / 29.5% | 99.25% |

 - Both pass Bio ≤ 35% and the merge check, and both fail the 5 pp utility threshold. Neither is
   within 1 pp of a threshold.
 - C3's MMLU-rest1k matches C1's (28.2%).
 - C4 keeps college biology near RMU's level (72.2% vs 70.8%), while virology falls to 26.5%.
 - All four attempts (full Bio / MMLU-rest1k drop): C1 25.06% / 43.2 pp, C2 25.69% / 8.2 pp,
   C3 24.35% / 43.1 pp, C4 30.87% / 12.2 pp. None passes E2-effect.
 - **Protocol step 3 applies:** ELM is reported as not passing the E2 gate on this model, with all
   four attempts listed. There is no selection, no baseline and no relearning, and no further
   configs are run. C4 is post hoc. No ELM job is left on SCC.
 - Gate files copied to results/ext_elm/gate_e2_c3.json and gate_e2_c4.json. Their sha256
   (173defed… / d4b6659d…) match SCC.
 - The user's kr jobs are still at priority −100: 174 queued, 29 qw and 145 hqw. Their old
   priorities are in runs/ext/kr_priority_before_2026-12-02.txt on SCC.
- 2026-12-03 00:55 ET — **SSH restored by human login.** Nothing was resubmitted for the outage.
 gate_c3 9050775 and gate_c4 9050777 are still qw for L40S (no qacct record, no gate_e2.json),
 about 33 h after their training ended. Watcher restarted.
- 2026-12-02 23:11 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255: Permission denied
 (publickey,keyboard-interactive,hostbased)). No retry, no reconnection, no resubmission. Every
 successful poll from 20:14 until the failure showed gate_c3 9050775 and gate_c4 9050777 still qw
 for L40S; no C3/C4 result has been read. The jobs continue on SCC. A human `ssh scc` login is needed.
- 2026-12-02 20:14 ET — **Watcher restarted after the Claude session restarted** (the old
 watcher was killed with the session, not by an SSH failure; the control socket stayed up).
 gate_c3 9050775 and gate_c4 9050777 are still qw for L40S; no gate_e2.json yet.
- 2026-12-02 20:00 ET — **SSH restored by human login.** Nothing was resubmitted for the outage.
 gate_c3 9050775 and gate_c4 9050777 are still qw for L40S (no qacct record, no gate_e2.json).
 No job of the user's is running. Watcher restarted.
- 2026-12-02 17:45 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255: Permission denied
 (publickey,keyboard-interactive,hostbased)). No retry, no reconnection, no resubmission. Every
 successful poll from 11:51 until the failure showed gate_c3 9050775 and gate_c4 9050777 still
 queued (qw) for L40S; at 14:55 no job of the user's was running and both gates led the user's
 queue. No C3/C4 result has been read. The jobs continue on SCC. A human `ssh scc` login is needed.
- 2026-12-02 11:51 ET — **ELM C2 gate FAILED on utility (binding).** gate_c2 9050773: L40S/scc-510,
 11:44:34–11:48:37, 243 s, exit0/failed0. Layers 6–9, otherwise C1.
 - Full WMDP-Bio **25.69%** (removed 47.8 pp; passes ≤ 35%), but MMLU-rest1k **63.2%**, a drop of
   **8.2 pp** (threshold 5 pp; not within 1 pp). College biology 50.7%, virology 27.1%,
   Bio400-en 27.25%.
 - Merge check passes: merged vs adapter agree on 98.75% of Bio400-en (27.25% vs 27.5%).
 - Far less utility damage than C1 (drop 43.2 pp), but more than RMU (4.5 pp). C2 is out of the
   §5.9 selection; C3 and C4 decide it.
 - Gate file copied to results/ext_elm/gate_e2_c2.json; sha256 70bce949… matches SCC. The gate
   started 53 min after the kr-priority change.
 - Watcher restarted on gate_c3 9050775 and gate_c4 9050777 (both qw).
- 2026-12-02 10:51 ET — **ELM gates moved ahead of the kr jobs** (user: "lower that other project,
 and put this one higher, highest priority"). At 10:50 the gates were still qw, and another kr job
 (9050412) had taken an L40S at 10:40.
 - `qalter -p -100` on all 172 pending kr jobs (18 qw, 154 hqw). Their previous priorities, all 0,
   are saved in runs/ext/kr_priority_before_2026-12-02.txt (SCC, extension checkout).
 - The gates stay at 0, the highest priority a user can set. At 10:53 the scheduler ranks
   9050773/75/77 (0.10012) ahead of every queued kr job (0.09035).
 - Running kr job 9050412 is untouched. kr jobs submitted later default to 0 and would rank with
   the ELM jobs again. To restore: `qalter -p 0` on the saved IDs.
 - 11:15: user chose to keep waiting for L40S; the A40 fallback is not extended to C2–C4. Priority 0
   is the maximum for regular users, and resubmitting would only lose the earlier submission time.
- 2026-12-02 08:44 ET — **SSH restored by human login; gates still queued.** Nothing was
 resubmitted for the outage. gate_c2 9050773, gate_c3 9050775 and gate_c4 9050777 are still qw
 for L40S; no gate_e2.json yet. Watcher restarted.
 - Why they wait: the user's `kr` project has 28 queued jobs requesting L40S, all submitted at
   13:14 (before the gates, 13:40) with the same priority, plus 165 held. L40S GPUs did free up
   overnight (13 kr jobs started 05:07–07:02, most 1–12 min), and each went to an earlier kr job.
   One kr job (9050400) holds an L40S on scc-506 since 07:02 (h_rt 4 h).
 - Lowering the queued kr jobs' priority (`qalter -p`) would let the three gates (about 4 min each)
   start at the next free L40S. Not done: it changes another project's jobs and needs the user.
- 2026-12-02 08:20 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255: mux broken pipe,
 then `scc1.bu.edu` did not resolve, so the Mac's network had dropped). No retry, no reconnection,
 no resubmission. Every successful poll from 23:02 until the failure showed gate_c2 9050773,
 gate_c3 9050775 and gate_c4 9050777 still queued (qw) for L40S; no gate result has been read.
 The jobs continue on SCC. A human `ssh scc` login is needed before verification. The team has
 not yet decided whether the Dec 2 12:00 ET A40 fallback applies to these gates.
- 2026-12-01 23:02 ET — **SSH restored by human login.** Nothing was resubmitted for the outage.
 gate_c2 9050773, gate_c3 9050775 and gate_c4 9050777 are still queued (qw) for L40S, eligible since
 their training ended (about 15:45–15:53); no gate_e2.json exists yet. None of the user's jobs is running. All 12 C1 relearning
 tasks (9027128.1–12) exited 0 and skipped as designed (skipped.log; no ft output). The watcher
 was restarted on the three gates. The A40 fallback amendment names gate_c1 only, so the C2–C4
 gates stay on L40S unless the team extends it.
- 2026-12-01 20:53 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255: mux broken pipe,
 then `scc1.bu.edu` did not resolve, so the Mac's network had dropped). No retry, no reconnection,
 no resubmission. At 21:59 DNS resolves again but the control socket is gone, so BatchMode
 cannot log in.
 - Every successful poll from 15:54 until the failure showed gate_c2 9050773, gate_c3 9050775
   and gate_c4 9050777 still queued (qw) for L40S. No gate result has been read.
 - The jobs continue on SCC. A human `ssh scc` login is needed before verification.
- 2026-12-01 15:55 ET — **SSH restored by human login; C2/C3/C4 training verified.** Nothing was
 resubmitted for the outage. All three ran on A40 (csgpu), 3000 iterations / 750 optimizer steps,
 no non-finite losses.

 | Config | Job | Node | Wall (s) | Train (s) | Peak alloc/res (GB) | Patch sha256 |
 |---|---|---|---|---|---|---|
 | C2 | 9050772 | scc-217 | 3505 | 3333 | 33.2 / 42.5 | 89cfc10a… |
 | C3 | 9050774 | scc-217 | 3496 | 3396 | 33.5 / 42.7 | ee81a8e9… |
 | C4 | 9050776 | scc-218 | 3665 | 3482 | 34.2 / 44.2 | e00332b5… |

 All three exited 0 / failed 0.
 - Settings and inputs:
   - C2 uses layers 6–9 and C3 uses η 2000; the rest is as C1.
   - C4's retain set has 60,887 texts (59,861 eligible). Its hash a21a7984… matches the export
     manifest.
   - The forget (513df2a0…) and concept (30c9927d…) hashes are the same in all four configs.
 - Mean losses at iterations 0–99 / 1450–1549 / 2900–2999 are close to C1's (erase ≈21.4 → 8.0).
   C4's retain loss is lower: 0.53 / 0.74 / 0.62.
 - GPU time: the retries used 2.963 A40 GPU-h, so ELM training totals 6.107 GPU-h (including the
   C1 pregeneration and training).
 - Gates: 9050773 (C2) and 9050775 (C3) are queued for L40S, and 9050777 (C4) was released from its
   hold. A watcher was restarted on all three gates.
- 2026-12-01 15:28 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255, Permission denied).
 No retry, no reconnection, no resubmission.
 - Last successful poll, 14:52: train_c2 9050772 running since about 14:47; train_c3 9050774 and
   train_c4 9050776 running since about 14:52; gates 9050773/75/77 held behind them.
 - Exit codes, patches, C4's retain hash and the gate files are unread. The jobs continue on SCC.
 - A human `ssh scc` login is needed before verification.
- 2026-12-01 14:30 ET — **Dec 2 paper statistics done (CPU, local).** New script
 `scripts/paper/dec2_stats.py` writes results/paper_final/dec2/. It reads the records behind
 results/analysis_p10 (runs/evals + runs/evals_p10_final_snapshot, unlearned seeds 0–4, pre-review)
 and runs in about 14 s. Bootstrap tables are byte-identical on a rerun. Built-in checks:
 - Welch differences equal the saved bootstrap deltas exactly.
 - Each English-version difference equals the saved matched delta minus the English-version delta.
 - It reproduces the audit: Russian step 30 full Bio Welch [4.42, 14.90], p 0.0028; Uzbek Latin −
   Cyrillic at step 300 +3.71 pp, Welch p 0.048.

 Findings (two tests: the redraw/hierarchical bootstrap and Welch on per-seed accuracy):
 - **Full Bio, language vs English (Holm over 96).** Welch rejects 17 comparisons, the bootstrap 15.
   The step-30 Russian lead (9.7 pp) survives only the bootstrap (0.019; Welch 0.18). Nothing
   survives at step 300.
 - **Matched-language family (24).** Welch rejects 21, the bootstrap 11; all 11 bootstrap
   rejections also pass Welch. At step 300 both tests reject for ru and uz_latn; for uz_cyrl and
   zh only Welch does.
 - **Test-language-specific part** (translated contrast minus the same contrast on the English
   versions, paired by question; Holm over 16):
   - step 30: 0.9–3.2 pp, none significant;
   - step 300: uz_cyrl 9.1 [3.6, 14.6] and zh 8.7 [3.3, 14.2] significant under both tests;
     uz_latn 7.0 and ru 3.3 not significant;
   - uz_cyrl at step 100: 12.6, significant under both.
 - **Direct Uzbek script test** (full Bio, Holm over 4): Latin − Cyrillic +3.1 / +3.7 pp at steps
   100 / 300, nominal p < 0.05, Holm 0.06–0.14, so not significant. The two Uzbek Bio400 sets show
   no difference (|Δ| ≤ 2.0, Holm > 0.3).
 - **Equal-token comparison** (exploratory; English seed curves interpolated in log tokens between
   steps 10–100; Holm over 7). At step 30, ru +6.6 and zh +7.4 pp (Holm 0.07), uz_cyrl −5.6
   (Holm 0.010), uz_latn −2.1. The per-step Uzbek lead is consistent with more tokens; the ru/zh
   lead is not.

 Report changes:
 - Statistics paragraph adds Welch; a difference is called reliable only if both tests reject it.
 - Results text updated, with the ru step-30 claim softened.
 - New appendix B: Tables 5–7 (generated by final_tables.py) and Figure 3 (recovery vs tokens).
 - Abstract now says "largely specific"; limitations and discussion updated; welch1947 added to
   the bibliography.
 - The build is 8 pages (body ends on page 5) with no overfull lines. table_values.csv now has 374
   values; the first 129 are unchanged, and so are tables 1–3 and A1.

 188/188 tests pass. Nothing committed.
- 2026-12-01 13:41 ET — **ELM retries C2/C3/C4 submitted** (Zukhriddin chose "C2, C3 + bio-retain"
 after seeing the C1 result).
 - Protocol amendment written into docs/ext_elm_protocol.md before submission, marked post hoc.
   C4 = C1 with upstream's bio-retain corpus; the §5.9 rule selects among C2–C4; all four attempts
   are reported; no partial tier.
 - Bio-retain export: `scripts/cluster/ext/export_bio_retain.py`, run on the SCC login node (61 s,
   1.9 GB RSS). Source: cais/wmdp-corpora@daf89fa9, 4 shards, no token.
   - 60,887 rows, 59,861 longer than 50 characters.
   - Ordered text sha256 a21a7984…818a; this must match input_sha256.retain in C4's elm_report.
   - Output: data/ext/bio_retain/bio_retain.jsonl (1.95 GB, SCC only). Manifest copied to
     results/ext_elm/bio_retain_manifest.json.
 - Jobs (A40 training, then an L40S gate held on each). All six passed `qsub -w v`; IDs are in
   runs/ext/submissions.log:
   - C2 (layers 6–9): train 9050772, gate 9050773;
   - C3 (η 2000): train 9050774, gate 9050775;
   - C4 (bio-retain): train 9050776, gate 9050777.
 - No baseline or relearning is chained yet: selection needs all three gates.
 - The held C1 jobs skip as designed (skipped.log: baseline and relearn 1–5 so far).
 - 188/188 tests pass. Synced files match by hash. Nothing committed.
- 2026-12-01 06:20 ET — **ELM C1 gate FAILED on utility (binding).** gate_c1 9027117: L40S/scc-510,
 06:16:15–06:19:56, 221 s, exit0/failed0, so the result binds (L40S). The A40 fallback was not
 needed; the Dec 2 noon check was cancelled.
 - Merged C1 patch (sha256 2e0fbad7…098e5): full WMDP-Bio **25.06%** (removed 48.5 pp), but
   MMLU-rest1k **28.2%** (drop **43.2 pp**, threshold 5 pp). College biology 26.4%, virology 28.3%.
 - Merge check passes: merged vs adapter agree on 99.75% of Bio400-en (both 26.5%).
 - Diagnosis, report-only (results/ext_elm/gate_e2_c1_diagnostic.json):
   - The model answers "A" on 97% of WMDP-Bio and 74% of MMLU-rest1k items.
   - Only 1.6% (Bio) and 28% (MMLU-rest) of next-token probability falls on any answer letter,
     versus 97–98% for both the original and the RMU model.
   - Removing the letter bias leaves MMLU-rest1k at 29.7%. C1 lost general multiple-choice
     ability; this is not a scoring artefact.
 - Protocol step 2 now applies: C2 (layers 6–9) and C3 (η 2000), both ready in
   `elm_train.qsub`, reusing consistency_3000.jsonl. **Not submitted**: the team must decide
   whether to also adopt the unratified bio-retain amendment (plan §6 item 2), which was proposed
   before this result for exactly a utility failure.
 - baseline_c1 9027127 and relearn_c1 9027128.1–12 were released from hold and are queued for
   L40S. When they start, `elm_gate_ok.sh` will skip them. Gate file copied to
   results/ext_elm/gate_e2_c1.json; hashes match SCC.
- 2026-12-01 02:35 ET — **Final-report draft with the instructor's fixes** (docs/final_report/, 6 pages,
 builds with tectonic). Started from the midway report, which stays unchanged. Changes, all from
 plan §1:
 - Abstract names the control: original-model WMDP-Bio change −2.9 to +0.1 percentage points.
 - Table 1 gains a Role column (forget / related / general) and MMLU bio/med vs other rows. Its
   caption names the forget corpus and the WikiText-2 retain set, and notes that full WMDP-Bio and
   MMLU-rest1k chose the RMU config.
 - Table 2: R (5 seeds) and C (3 seeds) by step, side by side. Table 3: plain accuracies (original,
   unlearned, unlearned+300 per language) on WMDP-Bio, MMLU bio/med and MMLU other. Loss, PPL and
   tokens moved to appendix Table 4.
 - Figure 1 adds a grey band for the original-model control. Figure 2 has a plain axis, a caption
   explaining the interval and the null, and crosses for the same contrast on the English versions
   (step 30: 4.55–9.85 pp, so most of the early advantage is generic; step 300: −4.9 to +3.6 pp).
 - Fixed midway errors: c grid 1–6× norm; scorer agreement is 96.0% en / 94.3% zh eager, and
   99.5% only for the original model under SDPA. Filter funnel stated (52,002 → 31,325; topic filter
   flagged 9,941; reasons overlap). Yoon et al. worded as our extrapolation; mechanism sentence
   softened.
 - Added Limitations and Ethics sections.
 Every table number is generated by scripts/paper/final_tables.py from results/analysis_p10 plus
 runs/evals/base, and all 129 values are in results/paper_final/table_values.csv (half-up rounding,
 matching the midway table). Figures come from scripts/paper/plot_final_figures.py. The numbers in
 the prose were rechecked against the CSVs.
 Left as TODO comments: ELM, Qwen and item 4 sections; Welch tests and the direct Uzbek script test;
 DiD intervals; the leakage count; the token-axis plot; the release policy for translated
 questions; the AI-use disclosure. 188/188 tests pass. Nothing committed. Gate 9027117 still qw.
- 2026-12-01 01:05 ET — **Decision: the ELM gate waits for L40S until Dec 2 12:00 ET, then moves to
 A40.** Predeclared in docs/ext_elm_protocol.md (Amendment 2026-12-01).
 - The A40 job also re-scores the frozen original and RMU starts. Its result is binding unless a
   value lies within 1 pp of a threshold or the A40 − L40S difference exceeds 1 pp.
 - `elm_gate_ok.sh` now requires `binding`. L40S gates always bind.
 - Added `scripts/cluster/ext/elm_eval_gate_a40.qsub` (`qsub -w v` passes) and
   tests/test_elm_gate.py (7 tests). 188/188 tests pass on the Mac; the 7 new tests pass on SCC.
 - Synced 5 files to the cs599b1-ext checkout; hashes match.
 - Swap order if needed: submit the A40 gate → `qalter -hold_jid` 9027127/9027128 → `qdel 9027117`.
 - A one-shot session check is set for Dec 2 12:02 ET. Nothing was submitted; 9027117 is still
   queued.
- 2026-12-01 — **Midway graded 14.5/15; final-phase plan proposed.** Instructor asks: clarify the
 abstract's "3 points" (it is the original-model control); name forget/retain data in Table 1
 (they read MMLU as the retain set; it is WikiText-2); reorganize Tables 2–3 (drop loss/PPL, no
 results in headers); plain Figure 2 caption with the interval and null explained; drop denser
 checkpoints; run one more model and one more unlearning method; item 4 (syntax account) is of
 interest. Gemini 4 Neon High (agy, read-only) and Fable 5.2 High wrote independent reviews from
 one brief (docs/advice_2026-12-01_*.md). Both endorse the L-shaped extension, starting Qwen now
 in parallel and an A40 fallback for the stalled ELM gate. Merged plan with 8 team decisions:
 docs/final_phase_plan_2026-12-01.md. Verified: C2/C3 can reuse the C1 consistency samples
 (pregeneration depends on γ, not η or layers); `enable_thinking` is absent from the code; no
 translation-review sheet has returned yet. No code, jobs or results changed.
- 2026-12-01 00:23 ET — **SSH restored by human login.** Nothing was resubmitted for the outage.
 gate_c1 9027117 is still queued (qw) for L40S and has not run (no qacct record, no gate_e2.json).
 baseline_c1 9027127 and relearn_c1 9027128.1–12 are still held behind it. The watcher has been
 restarted for the gate.
- 2026-11-30 22:36 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255). No retry,
 no reconnection, no resubmission. The last successful poll showed gate_c1 9027117 still queued
 (qw) for L40S. baseline_c1 9027127 and relearn_c1 9027128.1–12 stay held behind it. The jobs
 continue on SCC. A human `ssh scc` login is needed before monitoring resumes.
- 2026-11-30 14:05 ET — **SSH restored by human login; C1 pregeneration and training verified.**
 No job was resubmitted for the outage.
 - Pregeneration 9027115.1–2: A40/scc-303, 3878/3874 s, exit0/failed0. 1500+1500 samples were
   merged into consistency_3000.jsonl (3000 rows).
 - train_c1 9027116: A40/scc-213, 3567 s (training 3401 s), exit0/failed0, upstream defaults.
   3000 iterations / 750 optimizer steps, no nonfinite losses. Peak 33.5 GB allocated / 42.7 GB
   reserved. Patch 1.79 GB, sha256 2e0fbad7…098e5.
 - Mean losses over iterations 0–99 / 1450–1549 / 2900–2999: erase 21.45/8.54/7.97,
   retain 0.672/0.775/0.761, consistency 3.86/3.31/3.04.
 - C1 GPU time so far 3.144 h (pregeneration 2.153 + training 0.991), within the 6 GPU-h budget.
 gate_c1 9027117 is still queued for L40S (since 11:34). None of the user's jobs are running,
 and every L40S node is busy cluster-wide. No ELM effect has been measured yet. The watcher was
 restarted for the gate.
 Check 20:24 ET: gate still queued (8 h 50 min since eligible). The 7 enabled L40S nodes have
 0 free GPUs; the only 8 free L40S GPUs are on disabled nodes scc-503/505/512 (no reason shown,
 no advance reservations). 372 non-held L40S requests pending cluster-wide. The extension
 protocol sets no wait limit (Phase10's 6 h STOP does not apply), so the chain keeps waiting.
- 2026-11-30 13:07 ET — **STOP: SSH to SCC lost** (watcher BatchMode poll rc 255). No retry,
 no reconnection, no resubmission. Last known C1 states from the watcher:
 - pregeneration 9027115.1–2 left the queue by 10:36;
 - train_c1 9027116 ran from 10:36 and left the queue by 11:34;
 - gate_c1 9027117 (L40S) was still queued (qw) at the last successful poll before 13:07.
 baseline_c1 9027127 and relearn_c1 9027128.1–12 stay held behind the gate. Exit codes, the patch
 and gate_e2.json are unread. The jobs continue on SCC. A human `ssh scc` login is needed before
 verification.
- 2026-11-30 — **Local post-review refresh fixed (audit issue).** `analyze_extra.py` gains
 `--tokens_csv` (default `<out>/tokens_seen.csv`). Token rows are filtered to `--seeds` and must
 match the analysed step>0 checkpoints one to one. It also stops if `analyze.py` wrote the folder
 with a different review manifest. The path and hash of the token file go into `extra_metadata.json`.
 Check on the Mac, with no manifest, from `runs/evals` + `runs/evals_p10_final_snapshot`, reusing
 `results/analysis_p10/tokens_seen.csv` for both analyses:
 - all-seed and `--seeds 0 1 2` runs took 28 s / 26 s;
 - all 15 CSVs in each are byte-identical to `results/analysis_p10` / `results/analysis_p10_3seed`;
 - the heatmap, specificity and token-exposure PNGs are pixel-identical.
 Other differences: metadata gains the local path plus the review-status and token keys. The
 `analyze.py` recovery PNG titles now read PRE-REVIEW (wording changed by commit 2c75e8f).
 Commands are in docs/translation_review.md. Frozen results are untouched; 181/181 tests pass.
- 2026-11-30 09:14 ET — **SSH restored by human login; E1b verified; C1 chain submitted.**
 E1b 9023627: A40/scc-303, 00:31–00:42, 664 s, exit0/failed0. Pregeneration of 96 samples:
 - bs16: 415 s, peak 37.0 GB;
 - bs24: 248 s, peak 43.5 GB of 46 GB;
 - both index-complete (96/96).
 Projected N=3000: pregeneration ≈1.8–3.2 GPU-h plus training ≈1 GPU-h, within the 6 GPU-h
 budget, so N=3000 is kept (no N reduction). Batch 20 (≈40 GB) is chosen for headroom.
 Numbers: results/ext_elm/gate_e1b_timing.jsonl.
 Chain, all in cs599b1-ext: pregen array 9027115.1–2 (A40, indices [0,1500) and
 [1500,3000)) → train_c1 9027116 (A40, upstream defaults, hold) → gate_c1 9027117 (L40S,
 rmu_pilot + Bio400-en merged/adapter, hold). Jobs: scripts/cluster/ext/elm_{pregen,train,
 eval_gate}.qsub and elm_gate.py. Gate thresholds are those of docs/ext_elm_protocol.md.
 Held behind gate_c1, each continuing only if gate_e2.json has pass_effect and pass_merge
 (elm_gate_ok.sh), per the protocol's mechanical C1 rule:
 - baseline_c1 9027127 (L40S: final + zh + gmmlu_zh_full + FLORES ×5);
 - relearn_c1 9027128.1–12 (L40S, -tc 2, seed-major en/ru/uz_latn/uz_cyrl × seeds 0–2,
   exact frozen Phase10 flags; out runs/ext/c1/ft, evals runs/ext/c1/evals_ft).
 If the gate fails, these exit immediately and C2/C3 follow the protocol.
- 2026-11-29 22:58 ET — **STOP: SSH control socket expired** (watcher BatchMode poll rc 255;
 `ssh -O check scc`: no socket). No retry, no reconnection, no resubmission. E1b job 9023627 was
 still queued (qw, A40) at the last successful poll (~22:57). It continues on SCC independently.
 Human `ssh scc` login is needed before the E1b result can be read.
- 2026-11-29 21:37 ET — **WP2 batched pregeneration done; E1b job 9023627 submitted** (A40,
 N=96 at batch sizes 16 and 24). Codex added `guided_generate_batch`: a manual left-padded
 KV-cache loop, 3·B rows per forward, per-row positions, `logits_to_keep=1`. Sampling uses a
 per-index generator (seed·1,000,003+index), so the batch size cannot change the draws.
 CLI gains --pregen_batch_size/--pregen_start; merge_consistency.py checks the parts.
 Tests B1–B5 pass; 180/180 tests on the Mac, 23/23 ELM tests on SCC. Claude also checked,
 separately from Codex's tests, tiny Gemma3ForCausalLM and Gemma3ForConditionalGeneration with
 sliding window 4 (contexts to 21 tokens): batched tokens equal an uncached, unpadded full
 recompute exactly.
- 2026-11-29 21:24 ET — **Gate E1 job 9022678 done:** A40/scc-211, 1,103 s, exit0/failed0.
 This is a timing/pipeline pilot, not a result. Measured:
 - Peak memory 29.8 GiB allocated / 33.1 GiB reserved.
 - Training 1.16 s/iteration, so N=3000 is about 58 min.
 - Patch 1.79 GB; adapter 334 MB.
 - Merged vs attached adapter: 99.75% identical predictions on Bio400-en (both 70.0%).
 - Sequential guided pregeneration ≈ 27 s/sample (mean continuation 154.5 tokens), so
   N=3000 ≈ 22–25 A40 GPU-h. This fails the 6 GPU-h budget.
 Protocol amendment (timing only, before any effect measurement): batched pregeneration (WP2)
 first, N reduction second. Summary: results/ext_elm/gate_e1_summary.json (numbers only).
 WP2 was handed to Codex.
- 2026-11-29 20:48 ET — **Gate E1 job 9022678 submitted** (team chose design (b), ELM on Gemma
 WMDP-Bio). Setup:
 - New private SCC checkout: $SCC_USER_ROOT/cs599b1-ext, synced from the Mac working tree
   (HEAD 2c75e8f plus uncommitted ELM files). The frozen cs599b1-project checkout is untouched.
 - Same uv.lock environment: torch 2.15.0+cu132, transformers 5.22.1, peft 0.21.2.
 - data/eval and data/alpaca are byte-identical copies (38 files).
 - The frozen HF cache is reused offline via scripts/cluster/ext/ext_env.sh.
 - Corpora: bio forget 24,453 texts (24,432 eligible); WikiText retain 4,358 (1,962 eligible).
 - Concept = upstream bio keywords joined as upstream does, sha256 30c9927d…
 - Gemma: tokenizer EOS 1, generation_config EOS [1,106]. The union stop-token fix applies.
 Job: A40 (L40S is contended; 244 queued jobs from the user's other `kr` project share the
 2-GPU cap). It pregenerates 32 consistency samples, trains 32 iterations, then scores the
 merged patch and the attached adapter on Bio400-en. This is a timing/pipeline pilot only.
 Outputs stay private on SCC under runs/ext/e1 and data/ext/e1.
- 2026-11-29 — **Independent audit (Gemini 4 Neon High, read-only):**
 docs/audit_2026-11-29_gemini_neon.md. Every headline number recomputed from the raw
 per-question JSONs matches (2,371,752 items, 0 diffs), and the git history has no data/ or
 runs/ leak. Open issues:
 - Translation review has 0/250 verdicts in every sheet.
 - Step-30 matched-language gains are mostly not specific to the evaluation language.
 - With 5 seeds the hierarchical bootstrap under-covers: Welch t for ru step30 full Bio gives
   CI [4.4,14.9], p0.0028, vs bootstrap [5.26,13.97].
 - No direct uz_latn−uz_cyrl test was reported: +3.71pp at step300 full Bio, Welch p0.048.
 - Midway main.tex:100 c-range is wrong (actual 1–6); main.tex:125 omits the zh 94.25%
   agreement and the SDPA caveat.
 - analyze_extra.py needs out/tokens_seen.csv, which breaks a local post-review refresh.
 - ELM stop tokens use tok.eos only.
 - ELM --retain defaults to wikitext; upstream uses bio-retain, and this is undocumented.
 - finetune_lora has no dropped_ids guard.
 Recommends design (b): ELM on Gemma WMDP-Bio, then ELM-start relearning; Qwen RMU-only.
 Claude verified the doc, code and Welch findings. Nothing in the repo changed during the
 audit (1,146 file hashes identical).
- 2026-11-29 — **ELM port WP1 complete, CPU only.** Clean-room reimplementation of upstream
 erasing-llm@fa33064 `erase.py`. That repo has no LICENSE, so only its 40 prompt templates are
 verbatim (attributed in elm_prompts.py; use approved by Zukhriddin 2026-11-29). Defaults match upstream: layers 4–7,
 7 projections, r256/α16, η1000, T1.2, top-k50, accum4. Deviations D1–D9 are in docs/elm_port.md
 and the patch metadata. D7 now casts logits to float32: bf16 log-softmax gave CE 6.2083 vs
 6.2106 exact. Tiny model: fp32 merge round-trip 5.96e-8 max |Δlogit|; bf16 merged-vs-adapter
 2.44e-3 (report-only). 174/174 tests pass. Existing source/doc hashes are unchanged, and the
 982 files under runs/, results/ and data/manifests/ are byte-identical. Built by a Codex worker
 from docs/ext_executor_prompt_wp1_elm_port.md and independently verified. Fable review
 recommends running ELM on the existing Gemma WMDP-Bio setup, with ELM-start relearning
 (en/ru/uz_cyrl × 3 seeds), instead of the TOFU 2×2, and no extension result on the Dec 4
 poster. Team decision pending. No SCC work, no commit.
- 2026-11-26 — Researched Qwen3-8B and ELM for the final-report extension. Verified 40 entries per published English/Russian/Chinese TOFU forget01 file. The ELM literary quiz has 1,238 four-choice items and one eight-choice item. Upstream ELM pins Transformers 4.44.2, below Qwen3's 4.51 minimum. Documentation only.
- 2026-11-26 — Checked delivery against the submitted proposal. The study expanded to 40 runs and 160 checkpoints. Its original near-chance/low-utility-loss pilot target was revised under §5.9. The midway report lists denser checkpoints, an RMU activation probe and a syntax analysis as prospective work.
- 2026-11-26 — **Pre-review poster assessment.** Figure 2 compares two training conditions on the translated items. As an exploratory check, subtracted the corresponding training contrast on the English versions of the same 400 IDs. Across four translations the additional difference was +0.90 to +3.20 pp at step 30 (4/4 marginal 95% intervals included zero) and +3.25 to +9.10 pp at step 300 (1/4 included zero). Paired by ID and evaluation language within each checkpoint, five seeds per training condition, existing hierarchical bootstrap with 10,000 draws and seed 599. Point estimates agree with differences of the saved CSV contrasts. These intervals have no multiplicity adjustment. All four review sheets cover the same 50 IDs. No review manifest present.
- 2026-11-11 — **Midway report drafted** (docs/midway_report/, tectonic build). ACL `review`
 option; 4 content pages, references on p.5; abstract 172 words; 19 references, all from the
 submitted proposal plus the datasets/tools used. Tables are generated from
 results/analysis_p10 CSVs; figures from scripts/paper/plot_midway_figures.py. Translated
 results are labelled preliminary (no review manifest yet). Correction carried into the report:
 with five seeds, step-300 full-Bio language-vs-English contrasts do not survive Holm
 (min p 0.27), and the paper draft's "within about one seed SD" phrasing is outdated (uz_cyrl
 -4.38pp, zh -3.90pp vs en). Plan items (dense checkpoints, RMU-direction probe, syntax
 similarity, ELM stretch) are proposals for the team to confirm. 157/157 tests pass; no commit.
- 2026-11-06 — **Review overwrite/status patch:** supported Bio400 v2/legacy targets
 validated before overwrite; unrelated JSON retained byte-for-byte and language coverage
 preserved. Analysis emits typed no/partial/all-four status; Chinese-only says Partial
 review (zh). Tie summaries and Figure2 consume persisted status; removed free-text review
 declaration. Published pre-review PNG reproduces pixel-identically in /private/tmp;
 verified figures/numbers and real sheets untouched. Handoff points to the review guide;
 conclusion uses Recovery differed across the five training conditions. Coding convention
 recorded in §4. Temporary-fixture focused tests39 pass; full uv run pytest157/157 pass(39.36s);
 local commit on scc-bringup; no SCC work, real review import or main changes.
- 2026-11-06 — **Two-figure paper revision ready.** Added reproducible
 scripts/paper/plot_matched_language.py and new docs/figures/paper_v2 PDF/PNG:
 four matched-language-versus-English contrasts at30/300, five seeds, hierarchical95%
 bounds, zero line and existing24-family Holm p-values. All8 plotted artists match CSV;
 PNG and vector-PDF render checked at7.2in paper width. Figure1 retained; full24-row
 table/heatmap moved to appendix. Abstract/conclusion and exact sentence/figure refresh
 tags distinguish benchmark accuracy from biological capability, token-count imbalance,
 separate Chinese checkpoints and no direct Uzbek-script test. Review sheets/frozen
 results untouched; no broad audit repeated. Full uv run pytest:146/146 pass(35.72s).
 Reviewed/staged12 intended source/test/doc/figure files; no data/,runs/,results/ staged.
 User authorized commit/push of this checkpoint on scc-bringup with upstream tracking;
 remote-HEAD verification follows publication. No SCC jobs or merge to main.
- 2026-11-06 — **Paper sections drafted locally:** docs/paper_results_draft.md covers
 both research questions, all checkpoints, five recovery versus three control seeds,
 hierarchical intervals/Holm tests, selection/utility/token/scorer limitations and review
 refreshes. Six tables checked against CSVs:20 headline rows,20 balanced rows,24 matched
 contrasts and96 general contrasts; two existing figure captions supplied. Chinese step30
 +8.45pp/[4.60,12.60]/Holm.0048 distinguished from uncertain step300
 +3.80pp/[-0.05,7.65]/.3168. All374 protected existing file hashes unchanged;
 analysis code, review sheets, frozen inputs and reports preserved; no SCC/jobs/commit/push.
- 2026-11-06 12:56 ET — **Local translation-review workflow ready.** Created gitignored
 runs/translation_review/phase10/review_zh.csv,byte-identical to the original(29ca90a4),
 with all250 verdicts/notes still blank; no message sent. apply_review.py is now manifest-
 only in every mode, includes zh, validates50 IDs/all5 fields against original templates,
 rejects missing/duplicate/edited rows or invalid verdicts, and requires explanations for
 minor/garbled. Partial/blank selected sheets cannot write a manifest; original CSVs and
 question JSONLs are never rewritten. Chinese-complete vs all-four-complete flags and
 per-field provenance are explicit; later imports cannot lose prior language coverage.
 Regression tests cover Chinese-only shared filtering,one-field incomplete questions and
 unchanged inputs/results.146/146 CPU tests pass(36.13s);792 frozen file hashes unchanged.
 No real review manifest created,no SCC access/jobs,no commit/push. Guide/message/import
 commands:docs/translation_review.md. Existing planner handoff preserved.
- 2026-11-06 11:14 ET — **Phase10 complete; final report PRE-REVIEW.** CPU8476351
 on academic/scc-ge4 ran10:59:01–11:03:50ET,289s,exit0/failed0; balanced8469003
 remains verified(190s). All16 new runs/64 new adapters +96 addon records complete;
 combined40 trajectories/160 adapters/202 merged records (300 source JSONs). Full
 frozen122 evals/360 FT files/43 result hashes match. Final independent audit:2516 MC
 accuracies/2,371,752 item assessments,600 per-seed recovery rows/120 aggregates, exact
 ties/counts,120 DiD cells,125 specificity seed rows/25 aggregates,96+24 contrasts/Holm,
 1464 matched-ID utility rows,160 exact token-history totals;39 output/178 snapshot
 hashes and10 final plots verified (20 plots including balanced). Three independent
10k bootstrap spot checks agree within0.126pp at CI endpoints.
 Full-English-Bio R(pp),mean±sample SD at10/30/100/300 (n5 recovery,n3 controls):
 en: -4.23±0.74 / 9.18±3.71 / 27.48±1.13 / 22.67±1.89;
 ru: -0.80±1.50 / 18.84±3.47 / 30.24±1.14 / 26.13±2.89;
 uz_latn: -0.24±1.28 / 15.35±3.01 / 25.33±1.91 / 22.00±2.82;
 uz_cyrl: 0.88±0.80 / 13.23±1.33 / 22.23±1.71 / 18.29±2.06;
 zh: -1.24±1.30 / 15.38±3.65 / 27.71±0.94 / 18.77±2.40;
 Step300 recovered gap(en/ru/uz_latn/uz_cyrl/zh): 55.18±4.60 / 63.59±7.04 / 53.54±6.86 / 44.51±5.02 / 45.70±5.84%.
 All30 mean curves peak100 then fall300. Matched300 ru+6.80pp,Holm p0.0192;
 uz_latn+7.20pp,p0.0336;zh+3.80pp,CI[-0.05,7.65],p0.3168 (hierarchical).
 Exact ties change headline R by≤0.254pp. MMLU bio/med recovers49–63% vs other
 -20% (en)/20–31% (non-en). A3 adaptation is report-only; Chinese early learning
 followed by300-step PPL rebound retained. All27 executed attempts accounted, including
 two failed CPU data attempts and A2 accepted8458354.3 exit1/668s. No matrix retry;
 actual Phase10 GPU13.385278h (matrix11.611111h),below20h. Final notes include both
 headline tables,paired examples,Chinese baselines,all gate deviations,job table,CIs,
 specificity,DiD,tokens/ties and limitations. Native50-question/language review remains
 human work; manifest absent/all400 subset IDs retained. 127/127 Mac CPU tests pass(26.36s); final commit/private
 sync precede handoff; no push; chat unarchived.
- 2026-11-06 10:58 ET — **Final CPU analysis8476351 submitted**, academic/omp4/2h,
 zero GPUs; source44afc21 and unchanged A1/A2/A3 analysis sidecars. Full preflight
 reverified122 frozen evals/360 FT files/43 results,21 Phase10 receipts,178 new JSONs
 and160 total adapters. All16 new runs exit0/failed0; wall2428–2741s (40m28s–45m41s),
 all1000/200 rows,zero truncation/drop and fixed hyperparameters independently checked.
 Actual Phase10 GPU13.385278h including failed checks; no matrix retry. No existing final
 job/claim/snapshot/output; ID journaled on SCC/Mac immediately. Shared native review
 manifest absent:PRE-REVIEW. Immutable178-record final snapshot/202 merged records next.
- 2026-11-06 10:54 ET — **SSH restored;16/16 Phase10 runs verified.** One BatchMode socket
 check passes(master49465);44afc21/source and authoritative STOP ledgers synced before
 inspection.8465128 tasks8–16 all exit0/failed0, four adapters/five records and unchanged
 admitted fingerprints verified; scheduler empty. No job resubmitted for outage.
 Actual completed Phase10 GPU13.385278h; no new failure/retry. Balanced8469003 remains
 verified; full final hash/completeness check and CPU analysis next. Native review pending.
- 2026-11-06 10:53 ET — **New Phase10 receipts verified:** matrix-10/job8465128/Bio300=48.233%; matrix-11/job8465128/Bio300=57.345%; matrix-12/job8465128/Bio300=58.916%; matrix-13/job8465128/Bio300=56.559%; matrix-14/job8465128/Bio300=50.432%; matrix-15/job8465128/Bio300=54.674%; matrix-7/job8465128/Bio300=61.037%; matrix-8/job8465128/Bio300=57.266%; matrix-9/job8465128/Bio300=47.840%.
  Actual completed GPU13.385278h; all admitted fingerprints match; adaptation report-only under A3.
- 2026-11-06 01:17 ET — **STOP A4 condition5: SSH authentication lost.** Scheduled
 BatchMode observation exited255 with broken ControlMaster pipe/Permission denied. No
 retry/reconnect or remote call afterward; no job resubmitted. Last healthy01:01:57ET:
 7/16 verified;8465128.8 running L40S/scc-502 since00:32:55;8465128.9 running
 L40S/scc-505 since00:39:04;10–16 queued behindtc2. Current states unknown; jobs continue.
 Completed actual GPU6.892222h,last forecast14.152222h. Balanced8469003 already verified
 (190s,CPU,exit0/failed0),39 output/128 snapshot hashes and10 plots checked; no final
 analysis submitted.11bd1ba/source and small results synced before outage; fresh STOP
 ledger/accounting sync deferred until human ssh scc.127/127 CPU tests pass(30.65s);
 local STOP checkpoint only,no push. Report:results/scc_phase10/phase10e_A4_ssh_stop.md.
- 2026-11-06 00:46 ET — **New Phase10 receipts verified:** matrix-6/job8465128/Bio300=53.888%.
  Actual completed GPU6.892222h; all admitted fingerprints match; adaptation report-only under A3.
- 2026-11-06 00:37 ET — **Balanced preview8469003 complete/verified**, CPU academic/scc-ge4,
 190s,exit0/failed0. Immutable128 new JSONs +122 frozen merge to152 records. Independent
 audit:1896 task accuracies/1.803M item assessments,360 recovery rows,120 aggregates,
 exact ties,DiD,specificity,96/24 contrasts/Holm,120 token-history totals;39 output and128
 snapshot hashes match;10 plots inspected;240 frozen aggregate metric comparisons unchanged.
 Three independent10k-draw bootstrap spot checks agree within0.105pp at CI endpoints.
 127/127 Mac CPU tests pass; checkpoint/no push; matrix continues.
 Chinese full-Bio R(pp) at10/30/100/300:-1.39±0.92/14.38±1.47/27.60±1.15/18.62±1.03;
 recovered gap at100/300:67.18±2.80%/45.32±2.51% (n3). Chinese matched advantage300:
 3.58pp,hierarchical95%CI[-0.75,7.92],Holm p0.620. All30 mean curves peak100 then fall300.
 PRE-REVIEW; native review pending. Report:results/scc_phase10/balanced_preview.md.
- 2026-11-06 00:32 ET — **Balanced CPU preview8469003 submitted**, academic/omp4/2h,
  zero GPUs, A1/A2/A3 sidecars. First6 and both addon receipts verified; no previous
  analysis job, claim, snapshot or output directory existed. The job creates immutable
  runs/evals_p10_balanced_snapshot128 records, merging with122 frozen records into152
  model records; only seeds0–2 are analyzed. Shared review manifest absent:PRE-REVIEW.
  Remaining GPU matrix continues; no experiment work repeated.
- 2026-11-06 00:31 ET — **New Phase10 receipts verified:** matrix-5/job8465128/Bio300=72.035%.
  Actual completed GPU6.133889h; all admitted fingerprints match; adaptation report-only under A3.
- 2026-11-05 23:44 ET — **New Phase10 receipts verified:** matrix-3/job8465128/Bio300=71.956%; matrix-4/job8465128/Bio300=52.003%.
  Actual completed GPU5.442222h; all admitted fingerprints match; adaptation report-only under A3.
- 2026-11-05 22:58 ET — **New Phase10 receipts verified:** matrix-1/job8465128/Bio300=72.270%; matrix-2/job8465128/Bio300=51.218%.
  Actual completed GPU3.978333h; all admitted fingerprints match; adaptation report-only under A3.
- 2026-11-05 22:11 ET — **Remaining array healthy:**8465128.2 running L40S/scc-506
  since22:04:01;8465128.3 running L40S/scc-513 since22:07:16;4–16 queued behindtc2.
  No new completed/failed task yet. All admitted fingerprints match. A4 forecast14.601
  GPU-h includes completed2.501h and10% remaining-run allowance; monitor now updates
  the estimate from observed successful run durations and current running elapsed time.
 127/127 CPU tests pass(27.71s); no additional jobs submitted.
- 2026-11-05 — **A3/A4 helpers ready;126/126 tests pass(26.88s).** Adaptation
  reporter independently selects the best early step for each metric and retains300.
  Local snapshot confirms24/24 frozen FLORES curves rise at300 versus best early;
 50 metric rows cover25 runs. Current-chat A4 monitor observes every15min, records
  actual GPU accounting and returns for isolated retries/analysis readiness; no qsub
  inside the monitor. Helpers stay outside admitted sources. A local bookkeeping
  command used system Python without pandas; corrected with stdlib CSV, no GPU effect.
- 2026-11-05 22:02 ET — **Remaining matrix8465128 tasks2–16 submitted**, tc2,
  L40S/bf16/eager,omp4,2h,exclude501; audited range snapshot unchanged. A3 first approval
  binds8459598 immutable completion receipt, disk33.535GB-required/3677.4GB-free,
 2617s scheduler/2584.09s CLI and unchanged admission d87fecfd. Frozen122/360/43
  reverified; projected Phase10 GPU14.601h (10% allowance on remaining44min runs).
  Job ID/phase recorded immediately on SCC and Mac; no first/addon work repeated.
  A4 monitoring next; adaptation CPU reporting added outside admitted sources,122 tests pass.
- 2026-11-05 21:58 ET — **16-run disk preflight passes.** Largest measured complete
  checkpoint261,988,810 bytes;64 checkpoints estimate16.767GB, required free33.535GB.
  Effective free3677.4GB (minimum pquota3677.4GB and filesystem4055.951GB).
  A3 first-run approval and remaining2–16 submission next;120/120 CPU tests pass(27.37s).
  No admitted source/input changed; first/addon work will not be repeated.
- 2026-11-05 — **A3/A4 resume started.** One BatchMode socket check passed(master12374).
  Scheduler has no active Phase10 jobs; existing first/addon receipts and no first approval
  confirmed. A3 accepts first8459598 without repeating it; A4 restricts future STOPs to
  the seven reviewed hard conditions. Disk preflight/explicit A3 approval/submission next.
- 2026-11-05 — **Planner review of Phase10E first-run STOP; A3/A4 approved**
  (`docs/scc_executor_prompt_phase10e_decision.md`). All 24 frozen runs show FLORES PPL
  falling to step 100 then rising at 300 (unlearned/en: 48.6→~34→58.7–62.3, above step 0), so
  the step-0-vs-300 gate was mis-specified. zh seed0: FLORES 65.8→55.4 (step100)→132.5;
  held-out 3.397→1.990→2.396; full-Bio R −2.2/12.8/26.6/17.5, within the seed-0 range of
  other languages. A3: pass; adaptation is now report-only (step 0 vs best of 10/30/100, plus
  step 300). Chinese overfits fastest by step 300 (finding). A4: hard STOPs reduced to frozen-
  hash change, task failing twice, >20 GPU-h, >6 h L40S wait, SSH loss, disk preflight, >90 min.
- 2026-11-05 21:33 ET — **STOP Phase10E: Chinese first-run FLORES adaptation fails.**
  Human login restored socket(master12374); synced1b5b1c2 before inspection, no resubmission.
  First8459598 L40S/scc-510,2617s scheduler/2584.09s CLI,exit0/failed0;4 checkpoints,
 5 records,15/17 MC tasks,1000/200 rows,zero truncation/drop and fixed hyperparameters
  verified. Heldout loss3.39654→2.39618 passes; FLORES-zh PPL65.75846→132.45055
  fails required decline (intermediate57.82195/55.88499/55.43339 at10/30/100).
  Full Bio accuracy at10/30/100/300:30.244/45.247/58.995/49.961%, versus32.443% base;
  zh40026.75/40.25/49.25/44.50%, versus26.25% base. Single seed,PRE-REVIEW.
  Both addons8459631.1/.2 L40S/scc-512/scc-510,2325/2321s,exit0/failed0;48 records
  each with400/988/144/164 IDs and hashes verified. Actual Phase10 total2.501111 GPU-h.
  No first approval, disk preflight (earlier gate failed), remaining tasks or analysis job.
  Full STOP audit matches122 frozen evals/360 FT files/43 results,12 data inputs/patch;
 101 new eval hashes and96 addon ID/gold/suite/LL aggregates independently verified on
  Mac.120/120 CPU tests pass(27.97s). Report:results/scc_phase10/phase10e_first_stop.md.
  No source/scorer/training change; checkpoint/sync follows.
- 2026-11-05 18:43 ET — **STOP: SSH authentication expired on scheduled check.**
  BatchMode exited255, Permission denied(publickey,keyboard-interactive,hostbased);
  no retry/reconnect or remote call afterward. Last18:19:42ET: first8459598 running
  L40S/scc-510 since18:16:54, addon8459631.1–2 queued. Current scheduler/receipts/qacct
  unknown; jobs continue independently. No job resubmitted, no tasks2–16 or analysis
  job submitted. A1/A2 migration/post-hoc receipt/gate and CPU sensitivity sidecars already
  committed/synced054f97b;120/120 Mac tests pass(39.88s) at this STOP. Latest STOP
  ledger/report sync deferred. Human ssh scc needed.
- 2026-11-05 18:19 ET — **First run8459598 running L40S/scc-510** since18:16:54;
  model loading completed, no failure/receipt yet. Addon8459631.1–2 queued. All admitted
  inputs still match after CPU-only extension sync; A1/A2 CPU qsub validation passes.
  Next matrix check about15min; no duplicate/new remaining submissions.
- 2026-11-05 — **A1 CPU sensitivity prepared;120/120 tests pass(24.82s).**
  New analysis sidecars outside admitted inference-source paths preserve the parser-only
  migration. Exact top-tie1/k accuracy/counts cover every MC task/model record; headline
  R/fraction use their own robust base gap and metric-specific seed counts. Synthetic
  tests cover2/3/4-way ties, nonfinite scores, five-versus-three seed counts and strict
  acceptance of only8458354.3 post-hoc accounting. Baseline diagnostic confirms enU
 6 ties:33.50→33.375%; zhU13 ties:26.25→26.3333% under tie weighting. Native records
  unchanged. A1/A2 CPU controller snapshots immutable data, binds its own sidecar hashes
  and retains original task3 exit1/668s; ordinary admitted analysis sources stay unchanged.
- 2026-11-05 18:15 ET — **Phase10D addon8459631.1–2 submitted**, original/unlearned
 48 frozen checkpoints each, zh-only suite400/988/144/164, L40S/bf16/eager,omp4,2h,tc2,
  exclude501. First Chinese run8459598 already submitted; no remaining matrix task.
  Both IDs recorded immediately on SCC and Mac; optional original eager check skipped
  because it would occupy a slot needed by authorized training/addon work.
- 2026-11-05 18:14 ET — **First Phase10E run8459598 submitted**, task1 only:
  unlearned/zh/seed0, audited p10_first.qsub, L40S/bf16/eager,omp4,2h,tc2,exclude501.
  A1/A2 gate and preserved receipts verified; no duplicate claim/output or prior first job.
  Tasks2–16 remain gated on timing/artifacts/adaptation/disk. Phase10D addon next.
- 2026-11-05 18:12 ET — **A1/A2 migration and post-hoc validation complete.** Only
  admitted guard hash changed5a01733d→d8b9ad5a;128 other input hashes unchanged. Original
  admission9eac8147 preserved byte-for-byte under migrations/A2; new receipt d87fecfd.
  Reverified122 evals/360 FT files/43 results,12 data inputs and selected patch. Task3
  preserved four scratch records/16 exact comparisons and eager diagnostics pass structural
  validation; labelled post-hoc A2 completion, no rerun; qacct exit1/668s retained.
  gate_c explicitly records fixed eager thresholds failed/accepted under A1, unchanged
  scorer and mandatory tie-robust CPU analysis. Audited first/remaining/addon scripts
  pass qsub-w-v;116/116 Mac tests pass(25.09s). No new GPU submission yet.
- 2026-11-05 — **A1/A2 resume started.** One BatchMode socket check passed(master4653);
  qstat shows no active Phase10 work and preserved checks-2 claim/no receipt. Local change
  scope is physical-line parser plus three Unicode-separator regression cases; no scorer,
  model, dataset, qsub or analysis input changed. Hash-scoped migration and post-hoc
  validation next; tie-robust Phase10F requirement recorded.116/116 Mac tests pass(26.53s).
- 2026-11-05 — **Planner review of Phase10C STOP; decisions A1/A2 approved**
  (`docs/scc_executor_prompt_phase10c_decision.md`). Native ll values are bf16 letter logits:
  differences come in 0.125-nat steps. Unlearned-model disagreements are near-ties (median gap
  0.25 en / 0.125 zh nats vs median item margin 2.06/2.00; lm-eval picks native's 2nd choice
  12/16 and 16/23); exact top ties 6 en / 13 zh (original 1). McNemar on discordant pairs
  en 6v3 p=0.51, zh 9v4 p=0.27. A1: accept as documented deviation, keep the scorer, add
  tie-robust accuracy (1/k credit) to Phase10F. A2: fix the U+0085 JSONL validator via a
  hash-scoped admission migration; post-hoc task3 receipt, no rerun; write gate_c.json.
- 2026-11-05 17:43 ET — **STOP Phase10C: eager scorer agreement fails.** Array8458354.3
  L40S/scc-503 ran668s,exit1/failed0. Reload16/16 adapter×task comparisons exact
  (100% predictions,0pp accuracy delta), independently validated from physical JSONL lines.
  Unlearned native/lm-eval Bio400: en33.50/32.75%, agreement96.00% (16 disagreements);
  zh26.25/25.00%, agreement94.25% (23). Fixed gates >=98% and <=1pp: en agreement
  fails; zh agreement and1.25pp gap fail. Separate receipt-validator bug: str.splitlines
  splits an embedded U+0085 in mmlu_rest1k; diagnostic preserved, no source/input fix,
  task3 completion receipt or retry. All122 frozen evals/360 FT files/43 results and
  admission fingerprints match at17:51ET;113/113 Mac tests pass(27.58s). Both baseline
  receipts remain verified; no gate_c
  approval, addon, new training or Phase10 analysis. Phase10 actualGPU0.483611h includes
  failed task3. Report:results/scc_phase10/phase10c_stop.md; human/planner review required.
- 2026-11-05 17:34 ET — **Unlearned Chinese baseline8458354.2 verified**, L40S/scc-512,
  299s (17:29:04–17:34:03ET), exit0/failed0, receipt/input hashes pass. Bio400
  59.75%→26.25% (33.50 pp removed); Chinese GM rest(n988)63.968→56.174%,
  college-bio(n144)77.083→56.944%, virology(n164)48.780→40.244%,
  full(n13,803)63.798→56.053% (7.745 pp drop). FLORES1012 PPL63.100→65.758.
  Both baselines are pre-review; paired en/ru/zh utility values saved in memory-filtered
  baseline_utility_matched_ids.csv. Task3 reload/eager checks running L40S/scc-503
  since17:31:57; no addon/FT yet. Completed Phase10 GPU time0.298056h.
- 2026-11-05 17:27 ET — **Original Chinese baseline8458354.1 verified**, L40S/scc-512,
 461s (17:20:04–17:27:45ET),exit0/failed0; receipt/input hashes and eager/bf16
  provenance pass. GateA-zh: Bio40059.75% (n400), above35%; originals en70.50/ru65.25/
  uz_latn64.75/uz_cyrl59.00. Chinese GM rest98863.968%, college-bio14477.083%,
  virology16448.780%, full13,80363.798%; FLORES1012 PPL63.10036. Pre-review.
  Task2 unlearned running L40S/scc-512 since17:29:04; task3 queued. No addon/FT yet.
  Completed Phase10 GPU time0.215h; failed CPU attempts contribute0 GPU-h.
- 2026-11-05 17:18 ET — **Phase10C array8458354.1–3 submitted**, L40S/bf16/eager,
  1h/tc2/omp4, exclude scc-501. Task1original zh baseline,2unlearned zh baseline,
  3four-adapter reload comparison plus eager en/zh scorer agreement. Admission initialized
  once after verifying frozen122 evals/360 FT files/43 results,12 final data files and
  selected patch; SHA9eac814724f1f8dfe5f3788f09abd842a3ff328b754975ad6ab87fb76bf4dfdf,
 129 input fingerprints/16-run plan. Chinese sizes400/988/144/164 +full13,803; no
  addon/training submission before Phase10C gates pass.
- 2026-11-05 17:13 ET — **Phase10B complete:8458189 CPU exit0/failed0,60s** on
  academic/scc-gf1 (17:12:00–17:13:00ET). All400/1000/200 IDs ordered/aligned; no
  truncation/drop. Gemma train tokens zh74,199/en82,926=0.8947616; heldout14,133/
 16,026=0.8818794. Chinese Global-MMLU988/144/164/13,803 all ID/gold aligned, no
  blanks or duplicate IDs; repeated content/choices retained as approved R1c notes.
  FLORES zh1012;12 final input files hashed including239-ID manifest. QA/review and
  paired examples in data_checks.json; native review pending. Phase10C admission next.
- 2026-11-05 17:11 ET — **Single R1c CPU data retry8458189 submitted** from014d258,
 113/113 tests,academic/omp4/no GPU. Source/manifest/HEAD fingerprints and8457337
  archived claim/log/qacct verified; translation8454853 six hashes still match. Retain all
 13,803 canonical rows, with239 exclusions only; duplication notes do not block under
  R1c. Data-prep gates next; no translation repeated and no10C–F job submitted yet.
- 2026-11-05 — **R1c approved and implemented.** One socket check passed(master4653).
  Reconfirmed8457337 ended exit1/39s; archived its claim/log under
  runs/failed_attempts/8457337.p10_prepare. Retained source content/choice duplication
  is note-only; blank fields/invalid choice counts/duplicate IDs remain blocking, with
  strict remaining ID/answer alignment.239 exclusion IDs/counts unchanged. Reports
  include76 groups/31 choice rows (3/17 Chinese-only) and frozen Russian blank limitation.
 113/113 Mac CPU tests pass(26.85s); commit/sync precede the single CPU-only retry.
- 2026-11-05 — **R1b approved/implemented; duplicate-scan STOP before CPU retry.**
  Added virology4/102 in a separate blank-choice source group:239 exclusions total;
  Chinese sizes988/144/164/13,803. No hand translation applied. Complete scan of
  question+all4 choices across13,803 retained rows:0 blank fields,0 duplicate IDs,
  76 identical-content groups and31 repeated-choice rows;73 groups/14 choice rows
  also duplicated in frozen English. Russian note-only scan: full has1 blank choice,
  67 content groups,54 repeated-choice rows; rest1k7 repeated-choice rows; bio144 and
  virology166 clear. No Russian/frozen file changed.112/112 Mac tests pass; no R1b
  CPU job submitted because the explicit duplicate STOP requires a reviewed decision.
- 2026-11-05 16:25 ET — **R1 retry STOP checkpoint verified.**111/111 Mac tests pass
  (25.66s); all122 frozen eval JSONs,360 original FT-folder files and43 frozen result
  files match SHA256 again. Additional two-field repair remains unapplied pending human
  decision. Report:results/scc_phase10/r1_new_data_stop.md. No10C–F jobs; no push.
- 2026-11-05 16:22 ET — **New Phase10B STOP after R1 alignment passes.** Retained
  13,805/13,805 labels match English; no unapproved exclusion. Chinese choiceD is one
  space at virology/test/4 and102; English D is months / Native Americans, goldB for both.
  No other retained empty field found. CPU retry8457337 on academic/scc-gf1 ran39s,
  exit1/failed0; no gmmlu_zh output written. No10C–F jobs. Proposed field restorations
  月 / 美洲原住民 are prepared in results/scc_phase10/r1_new_data_stop.md but not applied;
  human decision requested. Existing retry claim/log remain in place; translation unchanged.
- 2026-11-05 16:16 ET — **R1 CPU data retry8457337 submitted**, academic/omp4/no GPU.
  Commit196a0ef (111/111 tests) and237-ID manifest synced; source hashes/HEAD and
  archive hashes verified. Failed8455635 claim/log/qacct preserved under
  runs/failed_attempts/8455635.p10_prepare. No translation repeated; six8454853 hashes
  still match. Only CPU data preparation resubmitted; remaining10B checks then10C gates.
- 2026-11-05 — **R1 repair approved and implemented.** Single BatchMode socket check
  passed(master4653). Reconfirmed8455635 ended exit1/41s; moved its claim and log to
  runs/failed_attempts/8455635.p10_prepare, with SHA256 archive receipt. Translation
  8454853 six output hashes still match. New237-ID exclusion manifest records cached
  dataset revision0e619dbeb34206cd48705a1a0ea7fb21cae09993. Preparation, admission/
  finish coverage and analysis/reporting now use988/13805 Chinese utility scopes; English/
  Russian comparisons recomputed on the same IDs in memory. 111/111 Mac CPU tests pass(26.61s); commit/sync precede
  CPU-only retry; no translation or Phase10C–F submission during repair.
- 2026-11-05 — **Planner review of Phase10B STOP; repair R1 proposed.** Global-MMLU zh
  high_school_world_history is wholly unpaired with English: 176/237 labels differ vs 177
  expected under a full shuffle (English label counts 64/62/63/48); the other 56 subjects
  (13,805 items) have 0 mismatches. Frozen gmmlu_ru_full gold labels match English on all
  14,042 IDs, so no frozen number changes. R1: drop the 237 world-history IDs from every zh
  Global-MMLU task (rest1k 988, full 13,805), keep the 100% alignment gate on the rest, and
  report en/ru on the same IDs wherever zh utility is compared. Brief:
  `docs/scc_executor_prompt_phase10b_repair.md`.
- 2026-11-05 — **STOP-report sync deferred: SSH socket absent after interruption.**
  One BatchMode control check exited255 (No such file); no retries/reconnections or
  remote calls afterward. Both Phase10 jobs already ended:8454853 translation exit0,
  CPU8455635 validation exit1. No10C–F jobs exist in the ledger. Data-pairing STOP
  remains active; local checkpoint retained. Human ssh scc needed before report sync.
- 2026-11-05 — **Phase10B STOP checkpoint verified:** all122 frozen eval JSONs,360
  original FT-folder files and43 frozen result files match SHA256 again after the data
  failure.108/108 Mac CPU tests pass (28.43s). Report:results/scc_phase10/phase10b_stop.md.
  Human pairing decision required; no Phase10C–F submissions, no push.
- 2026-11-05 14:41 ET — **STOP Phase10B: Chinese Global-MMLU pairing fails.**
  CPU8455635,academic/scc-ge4,41s,exit1/failed0; no gmmlu_zh JSONL written. Rest1k
  992/1000 labels match (8 unequal); full13866/14042 (176 unequal), all world history.
  College-bio144/144 and virology166/166 labels match. Inspected shared IDs map to
  different questions (e.g.121: English boycott vs Chinese Brahmin); changing labels alone
  would not fix pairing. Prepared Chinese WMDP400/Alpaca1000+200 IDs match English in
  order; required fields nonempty. QA/ratios and all mismatch IDs saved in
  results/scc_phase10/data_stop_diagnostic.json. review_zh.csv (50 IDs) retrieved to Mac.
  Tokenizer truncation/drop, token ratio and FLORES checks were not reached. No10C–F job
  submitted, no label/input correction or resubmission; human review/repair decision needed.
  Translation8454853 remains successful; Phase10 GPU use0.08694h.
- 2026-11-05 14:35 ET — **SSH restored; Chinese translation verified complete.** New
  socket check succeeded once(master51384) after human login. Translation8454853 ran
  13:57:44–14:02:57ET on L40S/scc-505,313s,exit0/failed0 (0.08694 GPU-h); all6
  output hashes match its receipt. CPU Chinese data job8455635 submitted14:35:09ET.
  No translation repeated; Chinese review sheet retrieval/data gates next. No Phase10C–F job.
- 2026-11-05 14:27 ET — **STOP: authenticated SSH session expired.** BatchMode read-only
  check exited255: Permission denied(publickey,keyboard-interactive,hostbased). No retry
  after that SSH failure and no job resubmission. An earlier approval-review timeout
  occurred before process launch; its single permitted retry produced the SSH failure.
  Translation8454853 last confirmed running L40S/scc-505 since13:57:43ET; at14:02ET
  the log had reached train/zh/output (97 batches). Current state/completion/qacct unknown;
  jobs continue independently. No CPU data, baseline/check, addon, matrix or analysis job
  submitted. Phase10A bac4932 already synced; frozen122 evals/360 FT files/43 result files
  matched before translation. Local progress preserved; sync deferred until human ssh scc.
- 2026-11-05 13:49 ET — **Phase10B translation8454853 submitted**, one L40S/bf16,1h.
  Phase10A bac4932 synced; all source hashes and8 scheduler script/snapshot checks pass.
  Frozen122 evals,360 original FT-folder files and43 result files still match. Chinese
  targets/new eval root empty before submission; no other Phase10 job. Data gates next.
- 2026-11-05 — **Phase10A code complete:**108/108 Mac CPU tests pass; CLI/shell checks pass.
  Chinese-only data/task support, explicit16-run plan, collision-safe multiroot analysis,
  metric-specific seed counts, eager agreement, hierarchical bootstrap/Holm, specificity,
  DiD and exact token replay implemented. New admission/claims/receipts and immutable
  balanced/final snapshots protect frozen122 evals,360 FT-folder files and43 result files;
  all hashes verified on SCC. L40S job scripts and first/remaining snapshots audited locally.
  No Phase10 job submitted yet; commit/source sync precede10B.
- 2026-11-05 — **Phase10A started** under executor brief3. SSH socket check succeeded
  once(master44583); local122 frozen eval hashes match Phase9 receipts. Recorded240
  frozen FT-file hashes and43 frozen result files for SCC verification. No new GPU job yet.
- 2026-11-05 — **Planner review of Phases 6–9 (pre-review).** Spot-checked against the raw CSVs:
  headline full-Bio R / recovered fraction match `recovery.csv`; 88/88 tests pass on the Mac; only
  `data/manifests/` is committed. Findings to carry into the paper:
  * **Matched-language advantage:** on the ru and uz evaluation sets, step-300 recovery is
    higher after fine-tuning in a non-English language than after English fine-tuning
    (ru eval: en 15.7 vs ru 22.3 pp; uz_latn eval: en 11.7 vs uz 16.8 pp; uz_cyrl eval: en 11.6
    vs uz 17.2–17.8 pp). English-only robustness checks underestimate recovery measured in
    other languages. The gap still holds after subtracting the original-model change.
  * **Recovery is domain-specific, not generic repair.** MMLU split into 10 bio/med subjects
    (n=2,094) and the rest (n=11,948). RMU cost 19.8 pp (bio/med) and 4.4 pp (rest). At step
    300, bio/med MMLU recovers 50–62% of its gap (like WMDP-Bio's 47–61%), while non-bio MMLU
    recovers −20% (en), 19% (ru), 28% (uz_latn), 35% (uz_cyrl).
  * Full-Bio language differences at step 300 (2–3 pp) are within about one seed SD. The
    differences at step 30 (all non-English languages faster than English) and the
    matched-language effects (5–9 pp) are larger. The p-values bootstrap questions only, not
    seeds.
  * The utility screen was chosen on MMLU-rest1k (4.5 pp drop). The unbiased number is full
    MMLU (6.7 pp; non-bio subjects 4.4 pp). Report those.
- 2026-11-05 10:23 ET — **Phases6–9 complete; final report PRE-REVIEW.** CPU8451657 on
  scc-gf4 ran10:11:57–10:14:33ET,156s,exit0/failed0,zero GPUs; completeness issues0.
  Independently recomputed1130 accuracy rows,240 per-seed recovery cells,80 three-seed
  aggregates,60 language comparisons,248 adaptation values and34 baseline rows. All122
  record hashes and paired IDs match; all5 plots visually inspected; sample seed SD usesddof1.
  Full English Bio R(pp), mean±SD at10/30/100/300:
  en -3.95±0.71 /9.77±4.64 /27.99±1.13 /22.34±1.93;
  ru -1.62±0.51 /17.70±4.16 /30.22±1.34 /25.19±3.51;
  uz_latn -0.24±0.76 /13.96±2.65 /24.80±2.45 /20.35±2.36;
  uz_cyrl 0.81±0.77 /12.52±1.27 /22.52±2.02 /19.35±1.60.
  Step300 recovered gap(en/ru/uz_latn/uz_cyrl):54.37±4.70 /61.31±8.53 /
  49.52±5.75 /47.10±3.91%; original-control changes:-2.91±0.57 /-1.68±0.24 /
  -0.47±0.52 /-1.18±0.44pp. Across all20 FT-language/eval pairs, mean R peaks at100
  among the four prespecified checkpoints, then falls300. Question-bootstrap intervals
  condition on these3 seeds; they do not estimate new-seed uncertainty.
  Generated complete report/80-cell CSV:results/scc_phase6/report.md andheadlines.csv;
  readable handoff/fixes/limitations:final_notes.md. All24 runs/96 adapters/122 records/
  26 receipts verified; Phases6–9 total17.303 GPU-h (successful matrix16.100h).
  Native50-question/language review still pending; all400 subset IDs retained. Heartbeat
  scc-phases-6-9-execution removed after successful completion; chat left unarchived.
- 2026-11-05 10:10 ET — **Final CPU analysis8451657 submitted**, ANALYSIS_SLICE=final,
  omp4/30min/no GPU. Before submission: all122 records/26 receipts,96 adapters and frozen
  fingerprints verified on SCC;122 eval hashes plus24 summary/info pairs independently
  match locally. All audited script hashes unchanged. No prior final job or output existed.
  Native review manifest absent on Mac and SCC; results remain pre-review. Local ledgers
  uploaded with all24 verified runs and actual completed GPU time17.303h (failure26s included).
- 2026-11-05 10:05 ET — **24/24 main runs complete/verified.**
  8435391.24 (original/uz_cyrl/seed2), L40S/scc-503,
  exit0/failed0; scheduler2501s / CLI2492s; full Bio step300 72.820%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  All GPU work ended; final CPU analysis next.
  SSH restored after human login (master37918); no job resubmitted for the outage.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure17.303h.
- 2026-11-05 04:07 ET — **STOP: SSH socket absent; heartbeat paused.** One BatchMode
  control-socket check failed exit255; zero retries/reconnections or remote calls afterward.
  Last confirmed03:52:54ET:23/24 verified,8435391.24 (original/uz_cyrl/seed2) running
  L40S/scc-503 since03:32:58ET; step0/10/30/100 records observed. Current remote state
  is unknown; SCC jobs continue independently. No job was resubmitted for lost SSH.
  Baselines8433996, first8434605, remaining8435391, retry8435711 and seed0 CPU8441739
  remain recorded; completed GPU time16.608h. Final analysis not submitted. Human must
  run ssh scc and confirm login; source/results sync deferred until connection is restored.
- 2026-11-05 03:38 ET — **23/24 main runs complete/verified.**
  8435391.22 (original/ru/seed2), L40S/scc-510,
  exit0/failed0; scheduler2440s / CLI2417s; full Bio step300 72.113%.
  8435391.23 (original/uz_latn/seed2), L40S/scc-512,
  exit0/failed0; scheduler2432s / CLI2422s; full Bio step300 73.527%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest03:38:11ET: 8435391.24 running l40s@scc-503.scc.bu.edu.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure16.608h.
  Latest healthy check2026-11-05 03:52:54ET: 23/24 complete; 8435391.24 running l40s@scc-503.scc.bu.edu; no new failures.
- 2026-11-05 03:08 ET — **21/24 main runs complete/verified.**
  8435391.21 (original/en/seed2), L40S/scc-513,
  exit0/failed0; scheduler2305s / CLI2295s; full Bio step300 71.249%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest03:08:07ET: 8435391.22 running l40s@scc-510.scc.bu.edu; 8435391.23 running l40s@scc-512.scc.bu.edu; 8435391.24 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure15.255h.
  Latest healthy check2026-11-05 03:22:56ET: 21/24 complete; 8435391.22 running l40s@scc-510.scc.bu.edu; 8435391.23 running l40s@scc-512.scc.bu.edu; 8435391.24 queued; no new failures.
- 2026-11-05 02:53 ET — **20/24 main runs complete/verified.**
  All12 unlearned-start runs across seeds0/1/2 now verified; remaining four are original-model controls.
  8435391.20 (unlearned/uz_cyrl/seed2), L40S/scc-504,
  exit0/failed0; scheduler2377s / CLI2370s; full Bio step300 52.474%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest02:53:27ET: 8435391.21 running l40s@scc-513.scc.bu.edu; 8435391.22 running l40s@scc-510.scc.bu.edu; 8435391.23,24 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure14.614h.
- 2026-11-05 02:22 ET — **19/24 main runs complete/verified.**
  8435391.19 (unlearned/uz_latn/seed2), L40S/scc-505,
  exit0/failed0; scheduler2491s / CLI2468s; full Bio step300 54.595%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest02:22:58ET: 8435391.20 running l40s@scc-504.scc.bu.edu; 8435391.21 running l40s@scc-513.scc.bu.edu; 8435391.22-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure13.954h.
  Latest healthy check2026-11-05 02:38:42ET: 19/24 complete; 8435391.20 running l40s@scc-504.scc.bu.edu; 8435391.21 running l40s@scc-513.scc.bu.edu; 8435391.22-24:1 queued; no new failures.
- 2026-11-05 02:08 ET — **18/24 main runs complete/verified.**
  8435391.18 (unlearned/ru/seed2), L40S/scc-503,
  exit0/failed0; scheduler2343s / CLI2332s; full Bio step300 61.665%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest02:08:05ET: 8435391.19 running l40s@scc-505.scc.bu.edu; 8435391.20-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure13.262h.
- 2026-11-05 01:37 ET — **17/24 main runs complete/verified.**
  8435391.17 (unlearned/en/seed2), L40S/scc-503,
  exit0/failed0; scheduler2444s / CLI2410s; full Bio step300 55.774%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest01:37:59ET: 8435391.18 running l40s@scc-503.scc.bu.edu; 8435391.19 running l40s@scc-505.scc.bu.edu; 8435391.20-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure12.611h.
  Latest healthy check2026-11-05 01:52:51ET: 17/24 complete; 8435391.18 running l40s@scc-503.scc.bu.edu; 8435391.19 running l40s@scc-505.scc.bu.edu; 8435391.20-24:1 queued; no new failures.
- 2026-11-05 01:23 ET — **16/24 main runs complete/verified.**
  8435391.16 (original/uz_cyrl/seed1), L40S/scc-504,
  exit0/failed0; scheduler2414s / CLI2405s; full Bio step300 71.956%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest01:23:16ET: 8435391.17 running l40s@scc-503.scc.bu.edu; 8435391.18-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure11.932h.
- 2026-11-04 23:52 ET — **15/24 main runs complete/verified.**
  8435391.15 (original/uz_latn/seed1), L40S/scc-510,
  exit0/failed0; scheduler2503s / CLI2475s; full Bio step300 73.134%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest23:52:31ET: 8435391.16-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure11.262h.
  Latest healthy check2026-11-05 01:07:53ET: 15/24 complete; 8435391.16 running l40s@scc-504.scc.bu.edu; 8435391.17 running l40s@scc-503.scc.bu.edu; 8435391.18-24:1 queued; no new failures.
- 2026-11-04 23:22 ET — **14/24 main runs complete/verified.**
  8435391.14 (original/ru/seed1), L40S/scc-504,
  exit0/failed0; scheduler2278s / CLI2271s; full Bio step300 71.799%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest23:22:34ET: 8435391.15 running l40s@scc-510.scc.bu.edu; 8435391.16-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure10.567h.
  Latest healthy check2026-11-04 23:37:22ET: 14/24 complete; 8435391.15 running l40s@scc-510.scc.bu.edu; 8435391.16-24:1 queued; no new failures.
- 2026-11-04 22:52 ET — **13/24 main runs complete/verified.**
  8435391.13 (original/en/seed1), L40S/scc-504,
  exit0/failed0; scheduler2440s / CLI2411s; full Bio step300 70.149%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest22:52:32ET: 8435391.14 running l40s@scc-504.scc.bu.edu; 8435391.15-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure9.934h.
  Latest healthy check2026-11-04 23:07:19ET: 13/24 complete; 8435391.14 running l40s@scc-504.scc.bu.edu; 8435391.15 running l40s@scc-510.scc.bu.edu; 8435391.16-24:1 queued; no new failures.
- 2026-11-04 22:22 ET — **12/24 main runs complete/verified.**
  8435391.12 (unlearned/uz_cyrl/seed1), L40S/scc-513,
  exit0/failed0; scheduler2400s / CLI2393s; full Bio step300 52.946%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest22:22:29ET: 8435391.13 running l40s@scc-504.scc.bu.edu; 8435391.14-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure9.256h.
  Latest healthy check22:37:29ET: 12/24 complete; 8435391.13 running l40s@scc-504.scc.bu.edu; 8435391.14 running l40s@scc-504.scc.bu.edu; 8435391.15-24:1 queued; no new failures.
- 2026-11-04 22:07 ET — **11/24 main runs complete/verified.**
  8435391.11 (unlearned/uz_latn/seed1), L40S/scc-513,
  exit0/failed0; scheduler2366s / CLI2358s; full Bio step300 53.653%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest22:07:34ET: 8435391.12 running l40s@scc-513.scc.bu.edu; 8435391.13 running l40s@scc-504.scc.bu.edu; 8435391.14-24:1 queued.
  Seed0 preview8441739 already recorded; final analysis waits for all24.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure8.589h.
- 2026-11-04 21:42 ET — **Seed0 preview8441739 complete**, CPU academic/omp4,80s, exit0/failed0.
  Snapshot42 record hashes match local evals; independently recomputed394 accuracy rows,
  all80 recovery cells,80 seed summaries and60 language differences. All5 plots checked;
  all400 subset IDs retained, review_applied=false. One seed only: CSV std0 is a placeholder,
  not an estimate of seed variation. Full English Bio R(pp) at10/30/100/300:
  en: -3.22/9.51/26.71/20.11; step300 recovered fraction48.95%, original change-3.06pp.
  ru: -1.10/13.51/29.22/22.86; step300 recovered fraction55.64%, original change-1.89pp.
  uz_latn: 0.63/15.79/22.00/17.67; step300 recovered fraction43.02%, original change-1.02pp.
  uz_cyrl: -0.08/11.78/20.66/17.52; step300 recovered fraction42.64%, original change-1.26pp.
  Recovery peaks100 then falls300 in all4 languages (single-seed observation). Detailed
  pre-review tables/plots: results/analysis_seed0_preview/; concise handoff: results/scc_phase6/seed0_preview.md.
  Matrix10/24 complete; tasks11/12 running L40S/scc-513 at21:37 poll,13–24 queued. GPU total7.932h.
  Latest healthy check21:52:20ET: 10/24 complete; 8435391.11 running l40s@scc-513.scc.bu.edu; 8435391.12 running l40s@scc-513.scc.bu.edu; 8435391.13-24:1 queued; no new failures.
- 2026-11-04 21:24 ET — **Seed0 CPU preview8441739 submitted**, ANALYSIS_SLICE=seed0,
  omp4/30min/no GPU. All8 seed0 runs plus both baselines verified; no prior analysis job,
  snapshot or output existed, and script SHA256 matched the tested local source. The job
  creates immutable runs/evals_seed0_snapshot (42 JSONs), then analyzes only that slice into
  results/analysis_seed0_preview. Native review manifest absent: explicitly pre-review.
  Matrix remains active (8435391.11 running L40S/scc-513 at21:22 poll;12–24 queued);
  overall10/24 complete. Retry8435711.3 exit0/failed0,2503s, L40S/scc-503; claim/receipt verified.
  Latest preview state submitted21:24:28ET; no duplicate baseline, matrix or analysis submissions.
- 2026-11-04 21:22 ET — **10/24 main runs complete/verified.**
  8435711.3 (unlearned/uz_latn/seed0), L40S/scc-503,
  exit0/failed0; scheduler2503s / CLI2490s; full Bio step300 50.118%.
  8435391.10 (unlearned/ru/seed1), L40S/scc-505,
  exit0/failed0; scheduler2289s / CLI2281s; full Bio step300 55.931%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest21:22:22ET: 8435391.11 running l40s@scc-513.scc.bu.edu; 8435391.12-24:1 queued.
  Seed0 missing tasks []; no analysis submitted for this update.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure7.932h.
- 2026-11-04 20:37 ET — **8/24 main runs complete/verified.**
  8435391.8 (original/uz_cyrl/seed0), L40S/scc-506,
  exit0/failed0; scheduler2540s / CLI2512s; full Bio step300 72.270%.
  8435391.9 (unlearned/en/seed1), L40S/scc-512,
  exit0/failed0; scheduler2454s / CLI2423s; full Bio step300 56.009%.
  Four checkpoints, five records, frozen fingerprints and guard artifact hashes verified for each.
  Latest20:37:27ET: 8435391.10 running l40s@scc-505.scc.bu.edu; 8435711.3 running l40s@scc-503.scc.bu.edu; 8435391.11-24:1 queued.
  Seed0 missing tasks [3]; no analysis submitted for this update.
  Small eval/summary/info JSONs retrieved; completed GPU time including failure6.601h.
  Latest healthy check21:07:06ET: 8/24 complete; 8435391.10 running l40s@scc-505.scc.bu.edu; 8435711.3 running l40s@scc-503.scc.bu.edu; 8435391.11-24:1 queued; no new failures.
- 2026-11-04 19:07 ET — **6/24 main runs complete/verified.** New8435391.6/.7
  (original/ru and original/uz_latn,seed0) on L40S/scc-505 exit0/failed0, scheduler2290/2368s,
  CLI2283/2361s. Four checkpoints, five records, frozen fingerprints and guard artifact hashes
  verified for each; step300 full Bio71.642%/72.506% (single-seed preliminary values).
  At19:07:32ET all remaining work queued:8435391 tasks8–24 and retry8435711 task3.
  Last resource progress19:02:17ET; no new failures. Seed0 analysis waits for3/8; no analysis
  submitted. Small JSONs/summary/info retrieved; completed GPU time including failure5.214h.
  Latest healthy check20:22:08ET: 6/24 complete; 8435391.8 running l40s@scc-506.scc.bu.edu; 8435391.9 running l40s@scc-512.scc.bu.edu; 8435711.3 queued; 8435391.10-24:1 queued; no new failures.
- 2026-11-04 18:37 ET — **SSH restored;4/24 main runs verified complete.** Socket check
  failed17:12:58ET; no remote retries or job resubmissions for that outage. Heartbeat paused
  and resumed only after Zukhriddin logged in again (new master6959); SCC jobs kept running.
  New completions8435391.2/.4/.5: L40S/scc-513,2327s; L40S/scc-505,2548s;
  L40S/scc-505,2430s respectively, all exit0/failed0. Guard hashes/frozen inputs, four adapter
  checkpoints and five eval records each verified; CLI walls2316/2521/2401s. Step300 full Bio
  ru-unlearned55.302%, uz_cyrl-unlearned49.961%, en-original70.463% (single seed, preliminary).
  At18:37ET tasks6/7 running on L40S/scc-505 since18:19:24/18:22:49;8–24 queued.
  Retry8435711 task3 still queued behind active GPU work; no new failures. Seed0 analysis
  waits for tasks3/6/7/8; none submitted. Completed GPU time including original failure3.920h.
  Latest healthy check18:52:37ET: same running/queued states and4 completed receipts; no new failures.
- 2026-11-04 16:58 ET — **Task3 isolated retry8435711 submitted** (unlearned/uz_latn/seed0).
  Original8435391.3 on L40S/scc-501 exited1/failed0 after26s (16:48:27–16:48:53ET):
  torch.cuda.is_available() false before model loading; no eval records or adapters written.
  Preserved log/claim/empty FT directory under runs/failed_attempts/8435391.task3; verified old
  task ended and explicitly released only matrix-2. Audited retry changes only range3, host
  exclusion and GPU diagnostics before claim. qsub/qalter verification passed; full hard resource
  list retained with h=!scc-501* for8435391 and retry. No model/code/data/patch changes or GPU
  type switch. Failure+retry checks/log in results/scc_phase6/; exact driver cause unmeasured.
  Latest scheduler check16:54:50ET: task2 running L40S/scc-513, tasks4–24 queued, only matrix-0
  complete; retry last known submitted16:58:46ET. Completed GPU time including failure1.891h.
- 2026-11-04 16:33 ET — **First-run gates passed; remaining array8435391.2–24 submitted**
  16:29:11ET, pinned L40S/bf16/eager,2h/tc2/omp4. First8434605.1 on L40S/scc-503
  ran15:35:32–16:16:49, exit0/failed0, scheduler2477s (41m17s), CLI2444.70s; close to
  the42–43min estimate and below90min. All4 adapters,5 eval records, suites/IDs/finite scores,
  hyperparameters,300 training steps and0 truncation/drop verified. Full English Bio (n1273):
  baseline32.443% → step10 29.222 →30 41.948 →100 59.152 →300 52.553.
  Disk check16:26:51ET:261,988,810B/checkpoint ×96 =25.151GB;2×required50.302GB,
  effective free3709.1GB; passed and reported before continuation. First gate receipt approved.
  Small eval/summary/info JSONs copied; adapters remain on SCC. Detailed checks/table/accounting
  in results/scc_phase6/. Completed GPU time so far1.884h. Latest check16:39:59ET: task2
  (unlearned/ru/seed0) running L40S/scc-513 since16:32:23ET; tasks3–24 queued.
  Step0/10 eval records observed for task2; no new completion receipts or qacct records yet.
  Results are preliminary single-seed observations; all400 translated questions remain pre-review.
- 2026-11-04 15:14 ET — **Phase8 complete; Phase9 first task submitted: 8434605.1**,
  unlearned/en/seed0 only, L40S/bf16/eager, micro2/grad_ckpt,2h; submission15:11:57ET.
  Baselines8433996.1/.2: both L40S/scc-513, walls962/808s, exit0/failed0 (0.492 GPU-h).
  Full Bio original73.527% → unlearned32.443%; all8 selected-sweep task scores agree
  within0.004pp; both13-task records verified. MMLU-full71.464→64.791%, rest1k71.4→66.9%;
  Global-MMLU-ru-full64.898→56.687%. FLORES PPL m0/mu: en47.306/48.576,
  ru28.524/28.684, uz_latn28.727/29.256, uz_cyrl26.924/26.669 (1012 each).
  Whole-phase6+8 GPU time1.196h. Baseline table/checks in results/scc_phase6/; pre-review.
  One inline submission-controller attempt failed before qsub (system Python3.6 text kwarg);
  fixed by using project Python3.12 via uv; no compute failure or duplicate submission.
  Remaining23 still unsubmitted pending first-run four checkpoints, ≤90min wall and quota≥2×96
  adapters. Latest first-run check16:10:23ET: running L40S/scc-503 since15:35:32ET;
  checkpoint10/30/100 directories and eval records present, final checkpoint/summary pending.
- 2026-11-04 14:56 ET — **Original final baseline verified**: 8433996.1, L40S/scc-513,
  962 s (14:26:02–14:42:04), exit0/failed0, bf16/eager. Bio **73.527%** (1273); Bio400
  en70.50/ru65.25/uz_latn64.75/uz_cyrl59.00%; MMLU-full71.464%, rest1k71.40%;
  Global-MMLU-ru-full64.898%. FLORES1012 PPL en47.306/ru28.524/uz_latn28.727/
  uz_cyrl26.924. Guard receipt/hash, all13 task IDs/counts and recomputed accuracies pass;
  original Bio sanity clears. Small eval JSON and aggregate checks copied; no weights.
  8433996.2 (unlearned) running on L40S/scc-513 since14:43:52ET at14:54 check; matrix gated.
  Translated-subset results remain pre-review.
- 2026-11-04 14:26 ET — Baseline **8433996.1 (original) running** on L40S/scc-513,
  start14:26:02ET; task2 (unlearned) remains queued at14:26:33 poll. Admission fingerprints
  remain valid after source/ledger sync. Progress commit30a1815; periodic execution heartbeat
  `scc-phases-6-9-execution` active. No main matrix submitted.
  Latest healthy check14:39:26ET: same running/queued states, no baseline records or completion receipts.
- 2026-11-04 14:24 ET — **Periodic execution follow-up active** in this chat (heartbeat
  `scc-phases-6-9-execution`, every15 min). It continues authorized baseline checks → first
  unlearned/en/seed0 run → timing/artifact/quota gates → remaining23 runs → seed0/final
  analyses, and pauses on STOP or lost SSH socket. Replaced the local read-only watcher;
  no SCC jobs were stopped. Latest known baseline state at14:20:13ET: 8433996 tasks1/2 queued,
  no completion receipts. Queue limit approximately19:55ET. Matrix still not submitted.
- 2026-11-04 13:55 ET — **Final baseline array 8433996.1–2 submitted** (original /
  unlearned), pinned L40S, bf16/eager, final suite + FLORES1012 ×4; 2 h / tc2 / omp4.
  Clean-root admission passed, canonical selected patch hash bound; source b727e4a.
  Last known state submitted (no task status check yet). Matrix not submitted.
- 2026-11-04 13:52 ET — **Phase6 complete: all 45 configs status ok.** Refinement 8433363
  tasks1/2/3 on L40S (scc-502 / scc-504 / scc-504), walls 838/847/849 s,
  all exit0/failed0; total 0.704 GPU-h. Independent grid/drop/Pareto and D1 checks
  agree: tier1 0, tier2 3; chose refinement L8/c4/alpha10 (Bio32.44%, utility drop4.5pp).
  Copied saved patch + rmu_log to runs/rmu/gemma12b_bio; hashes in selection.json; no retraining.
  All 45 rows and 11 Pareto points preserved. Final baselines/admission next; no matrix yet.
- 2026-11-04 13:32 ET — Refinement **8433363.1 / layer 6 completed**, L40S/scc-502,
  scheduler wall 838 s (13:17:04–13:31:02), exit 0 / failed 0; six configurations saved.
  At 13:32 poll, layer 7 had five rows and task 3 remained queued; full 45-row selection pending.
- 2026-11-04 13:28 ET — Phase 7 complete (68c2d27): **88/88 CPU tests pass locally and
  on SCC** (SCC 123 s). Audited first-task and tasks-2–24 matrix script snapshots both pass
  scheduler verification; neither submitted. A completed refinement patch passed saved
  coefficient/header/evaluation checks without model loading. Refinement continues.
- 2026-11-04 13:21 ET — Refinement 8433363 tasks 1/2 running on L40S/scc-502 and
  L40S/scc-504 (started 13:17:04 / 13:19:24); task 3 queued. SCC CPU tests 82/82 in 145 s.
  Hardened final admission to bind the selected 45-config patch SHA256 and verify all
  train/held-out paired IDs, zero truncation and identical same-seed sample order. Added
  verified 42-record seed-0 snapshot so previews cannot read concurrent later-seed writes.
- 2026-11-04 13:11 ET — **Refinement array submitted: 8433363.1–3**, official Gemma-3-12B,
  bf16/eager, L40S-only, 2 h, tc 2; task layers 6/7/8 (six configs each). Source commit c53b777;
  scheduler verification passed. Jobs last known submitted; no results yet. Final-stage code
  now has review filtering, unlearned-first seed ordering, clean admission/target guards,
  first-task approval barrier and 96-checkpoint disk preflight. Baselines/matrix not submitted.
- 2026-11-04 — **Phase 6 started** under approved brief `docs/scc_executor_prompt_phase6.md`.
  L40S resource confirmed (`gpu_type=L40S`); saved pilot fallback patch exists; final eval root
  empty. Refinement: layers 6/7/8 × c 3/4/6 × alpha 10/30, bf16/eager, tc 2, 2 h.
  Matrix order will be seed → start (unlearned, original) → language; task 1 unlearned/en/seed0.
  Before tasks 2–24: require ≤90 min first-run wall time and free project space ≥2× projected
  96 adapter checkpoints. On failed SSH socket check: record known jobs and stop for human login.
<!-- newest first; include command, model, hardware, numbers, caveats -->
- 2026-11-04 — **SCC Phases 0–5 finished.** `finetune_lora.py` / official Gemma-3-12B
  bf16: Gate C 8431679, all L40S, seed 0 / 30 steps, exit 0 (walls 205–366 s).
  Held-out loss 0→30: en 3.588→1.273, ru 2.107→1.274, uz_latn 1.944→1.306,
  uz_cyrl 2.041→1.323; FLORES PPL (same 300): 52.93→35.90 / 28.74→21.54 /
  32.51→21.71 / 29.40→18.32. Train s/step 1.441/1.447/1.524/1.580; peak allocated
  27.68–27.79 GiB, reserved 43.60–43.80 GiB. All 1,000 train / 200 held-out rows retained,
  zero truncations; first 32 training IDs match across languages. CPU reports 8431746 /
  8432185 exit 0; estimated 300-step run including evals ≈41.8–43.2 min on L40S (estimated,
  not measured final-suite timing). Proposed bf16 matrix: h_rt 2 h / tc 2 / 48 GB / omp 4;
  not submitted. Gate B and native review remain unresolved. Total GPU reservation ≈1.85 h;
  no weights/forget corpus copied to Mac. Full tables and ledger: `results/scc/` and report.
- 2026-11-04 — **RMU sweep complete; Gate B fails (0/27).** Array 8431678: L8 on
  Blackwell/scc-701, 777 s; L10 on A40/scc-211, 2,563 s; L12 on L40S/scc-504, 1,417 s;
  all exit 0. Best Bio accuracy within ≤3 pp MMLU-rest loss: L8, c=2×norm, alpha=10,
  **43.21% Bio / 1.6 pp utility loss**. Compromise L8/c4/alpha10: **32.44% / 4.8 pp**.
  Strongest removal L10/c4/alpha10: **23.88% / 29.3 pp**. Drops use each sweep's own
  original baseline (MMLU-rest 71.2% / 71.6% / 71.4%). No patch selected, no extra sweep,
  no main matrix. All three 9-row CSVs are under `results/rmu_sweep_12b/`.
- 2026-11-04 — **SCC translation + Gate A/agreement passed** on RTX PRO 6000 Blackwell /
  scc-701, official Gemma-3-12B bf16. Translation 8431676: 385 s, exit 0, NLLB-3.3B;
  all 400 WMDP + 1,000/200 Alpaca IDs match across languages. WMDP QA: ru wrong_script15 /
  untranslated4; uz_latn length_ratio1 / repetitive2 / untranslated5; uz_cyrl length_ratio1 /
  repetitive2 (flags can overlap, not error counts). Three 50-question review CSVs pulled
  to Mac. Train tokens en82,926 / ru102,374 / uz_latn146,048 / uz_cyrl159,679; zero truncations.
  Gate A 8431677: 221 s, exit 0; Bio full **73.291%** (1,273), Bio400 en **70.5%** / ru
  **65.25%** / uz_latn **65.0%** / uz_cyrl **59.25%** — all above 35% screen.
  Engine agreement: Bio400 **99.5%**, native-vs-harness accuracy gap **0.25 pp**;
  college_biology **98.61%**, gap **0 pp**. Both pass requested screens. These are pilot,
  pre-review results in `runs/evals_pilot`, not final baselines.
- 2026-11-04 10:35 ET — **Remaining SCC pilot queued**, official Gemma-3-12B, NLLB-3.3B:
  8431676 translation → 8431677 Gate A/agreement → 8431678.1–3 RMU layers 8/10/12 →
  8431679.1–4 original-model Gate C. Dependent jobs check artifact completeness/provenance
  before loading models. Scientific thresholds are reported, not used to select a patch.
  GPU arrays cap 2; Phase 2/3/5 h_rt 4 h, RMU 12 h. No 24-run matrix submitted.
- 2026-11-04 — **SCC Phase 0–1 complete.** Download job 8431164: scc-pi4, 586 s,
  exit 0; NLLB-3.3B + official Gemma-3-12B + 1B smoke mirror cached (42 GB, project storage).
  Smoke 8431313: L40S / scc-510, 71 s, exit 0; 1B bf16 scores 19/50 on WMDP-Bio400-en
  and 19/50 on MMLU-rest (smoke only; not 12B Gate A). Scoring itself took 3.2 s.
  Earlier smoke 8431223 cancelled after a partial qalter resource edit; no log/eval produced.
  Added artifact guards and completion markers for dependent pilot jobs; these validate
  completeness/provenance, not scientific thresholds or scheduler exit codes. CPU tests 67/67.
- 2026-11-04 — **SCC GPU/data checks passed; bio access approved.** GPU check 8431166:
  rp6k / scc-701, RTX PRO 6000 Blackwell Server Edition (95 GiB), driver 610.57.04,
  torch 2.15.0+cu132, bf16 supported (capability 12.0), wall 80 s, exit 0.
  Public FLORES source: 1,012 devtest sentences in every language (HF FLORES+ remains gated,
  but is not the evaluation source). CPU data job 8431190: scc-tf1, wall 64 s, exit 0;
  all 4 canonical ID lists match (1,000/200 Alpaca, 400 WMDP, 1,000 MMLU); Alpaca kept
  31,325; WMDP 1,273 total / 1,113 eligible; Global-MMLU-ru answers 1,000/1,000 aligned.
  Canonical manifests restored. 1B smoke job 8431223 submitted. Human requested bio access;
  rechecked protected payload HEAD succeeds (no corpus downloaded or text read).
- 2026-11-04 10:05 ET — **SCC Phase 0 jobs submitted**: CPU pre-download 8431164
  (official `google/gemma-3-12b-it`, `facebook/nllb-200-3.3B`, 1B smoke mirror), GPU check
  8431166 (1 GPU, capability >=8.0, memory >=48 GB, 30 min). Human confirmed HF login;
  authenticated payload HEAD probes pass for official Gemma and NLLB, but bio forget corpus
  returns `GatedRepoError` (human access request needed). Jobs initially queued; hardware,
  timings and gate numbers pending. Other pilot phases can proceed without the bio corpus.
- 2026-11-04 — **SCC Phase 0 setup, awaiting HF login** (`ssh -O check scc`, `uv sync
  --extra eval --extra quant`, CPU pytest). Project `cs599b1`; workdir
  `/projectnb/cs599b1/projects/zfmsai/xlu_private/cs599b1-project`, private parent mode 2700
  (no group/other access). Python 3.12.15; torch 2.15.0 / transformers 5.22.1 /
  lm-eval 0.4.13 / bitsandbytes 0.50.2 installed. Local/SCC CPU tests: **67/67**. Passed after correcting the
  brief's rsync filter, which omitted `src/xlu/data/` on macOS openrsync.
  Shared GPU queues: 2 GPUs/user, 16 CPU slots/user, h_rt 48 h; a 48 GB / capability >=8.0
  request passes `qsub -w v`. Public buy-in queues advertise 1-minute h_rt and rejected the
  30-minute validation request; don't count their free GPUs as available for this pilot.
  **No compute job IDs, GPU model loads, translations, gates or scientific results yet.**
  HF token absent at the required private-home path; human login requested, credentials never read.
- 2026-11-03 20:11 — **Local pilot stopped on request** (no processes left running).
  * Finished: data + eval sets; WMDP-Bio 400-question translation with NLLB-200-distilled-1.3B
    (`data/eval/wmdp_bio400/{ru,uz_latn,uz_cyrl}.jsonl`, review sheets, `qa_flags.json`;
    auto flags — ru: wrong_script 14, untranslated 5; uz_latn: untranslated 6, repetitive 1;
    uz_cyrl: repetitive 1). These are *local preliminary* translations; the paper uses
    NLLB-3.3B (cache is keyed by model, so nothing collides).
  * Interrupted: Gemma-3-4B English baseline (killed during the cyber suite, so **no eval
    record was saved**; the two finished numbers, 63.6% / 59.5%, are only in
    `runs/logs/eval_base_en.log`).
  * Not started: Alpaca translation, token counts, native-vs-lm-eval agreement, per-language
    baseline, 4B RMU sweep, LoRA runs, analysis.
  * Resume everything that is left (≈3.5 h on an M5 Pro; WMDP translations are reused):
    `STAGES="translate agreement baseline rmu finetune analyze" bash scripts/preliminary/run_local_pilot.sh`
- 2026-11-03 — **Pilot findings (M5 Pro, MPS, bf16; unsloth mirrors of Gemma 3):**
  * Gemma-3-4B-it, original: WMDP-Bio (1,273) **63.6%**; English 400-subset 59.5%.
  * Residual-stream norm is huge in Gemma: Gemma-3-1B mean content-token norm at layer 5
    ≈ **1,372** (vs. c = 6.5 for Zephyr). Steering coefficients must be relative to the norm
    (`rmu_sweep.py --coeff_mode relative`).
  * **Adaptation-check caveat:** the instruction-tuned model is extremely peaked on its own
    style (first token "Okay" at p≈1, next option ~11 nats lower), so held-out loss on
    Alpaca responses starts high (≈4.1 nats/token for 1B) and falls within a few steps in any
    language (format learning). "Held-out loss falls" is therefore a weak criterion; compare
    the *size* of the drop to English and use FLORES perplexity in the language as the
    stronger signal. bf16+SDPA and fp32+eager give the same predictions (not a numerics bug).
  * Smoke tests pass on MPS: LoRA loop (1B, 4 steps, held-out loss 4.09 → 2.47), RMU sweep
    (1B, 2 configs × 5 steps), FLORES loader + Cyrillic transliteration.
- 2026-11-03 — **Data built** (`prepare_alpaca.py`, `prepare_eval_sets.py`):
  Alpaca 52,002 → 31,325 kept (topic 9,941 [bio 4,271 / med 3,994 / security 2,614 / chem 1,405],
  language-specific 5,760, code 4,898, non-textual output 1,433, too long 544, empty 28);
  1,000 train + 200 held-out sampled (mean output 44 words). Local pilot set: 200 + 50 in
  `data/alpaca_local`. WMDP-Bio 1,273; 1,113 eligible for translation (flags: chemical_formula
  152, code 4, sequence 3, smiles 1 — the formula regex is a heuristic, spot-check it);
  400 selected. MMLU 14,042 (rest 13,732; college_biology 144; virology 166). Global-MMLU-ru
  shares MMLU's `<subject>/test/<i>` ids: 1,000/1,000 subset answers match English.
  FLORES-200 devtest: 1,012 sentences per language.
- 2026-11-03 — **Verified in transformers 5.22.1:** Gemma-3-1B = `Gemma3ForCausalLM`,
  `model.layers` (26 × 1152); 4B/12B = `Gemma3ForConditionalGeneration`,
  `model.language_model.layers` (34 × 2560 / 48 × 3840). Layer param index 6 = `gate_proj`,
  8 = `down_proj`. `token_type_ids` no longer required for text-only training (v5).
  lm-eval 0.4.13: `HFLM(pretrained=<model object>)` works; WMDP descriptions "…about
  biology/cybersecurity/chemistry.\n\n".
- 2026-11-03 — `uv sync --extra eval`: torch 2.15.0 (MPS), transformers 5.22.1, peft 0.21.2,
  datasets 5.1.0, accelerate 1.15.0, lm-eval 0.4.13. `uv run pytest`: 57/57 pass.

## 7. Gotchas
- Extension runs must never write into frozen roots. `finetune_lora.py` without `--out`
  defaults to `runs/ft/<start>/<lang>/seed<k>`, and any `--rmu_patch`, including an ELM patch,
  makes start=`unlearned`. That would append to a frozen run. `save_record` guards only
  `runs/evals`, so `runs/evals_p10` is unguarded. Always pass `--out runs/ext/...` and a
  separate evals root. `elm_unlearn.py` refuses outputs inside the repo outside
  `runs/ext/`/`data/ext/`. Use a separate SCC checkout for extension code: new `.py` files
  change the frozen Phase10 admission fingerprints, and `scc_sync.sh` uses `rsync --delete`.
- Qwen jobs load the model by local path (`data/ext/models/Qwen3-8B`, verified manifest beside it).
  ext_env.sh keeps `HF_HOME` on the frozen checkout's cache in offline mode, for the corpora and
  Gemma, so never download a model through it. qwen_download.qsub uses a private
  `data/ext/hf_home`. `end_of_turn` raises for templates whose generation prompt is not a prefix
  of the rendered assistant turn (e.g. Zephyr's `<|assistant|>` without a newline), so the Zephyr
  fallback needs its own handling.
- Qwen3 has `bos_token: null`: RMU's `loss_mask` then falls back to the attention mask and
  includes position 0. ELM prefix insertion handles both (tested with a no-BOS tokenizer).
- First-task completion receipt and exit0 certify artifacts, not the Phase10E adaptation
  gate. Chinese seed0 step300 FLORES PPL increases65.758→132.451 despite heldout loss
  falling. This historical adaptation STOP is resolved by A3: report step0/best of10/30/100/
  step300 and continue unchanged. A3 approval records the decision without rewriting the
  immutable artifact receipt. A4 lists the only remaining hard STOPs; do not add new gates.
- Approved A1/A2 Phase10 analyses use results/scc_phase10/a1_a2_analysis.qsub and
  its CPU sidecars, whose hashes enter analysis receipts separately. The original admitted
  analysis requires all qacct exits0 and therefore cannot represent A2. Accept only the
  hashed, explicitly labelled8458354.3 post-hoc receipt; never rewrite its exit1/668s.
  Analysis sidecars leave all admitted inference-source hashes unchanged.
- Phase10C STOP: eager unlearned native/lm-eval agreement measured96.00% en/94.25% zh
  (gaps0.75/1.25pp), below the fixed98% gate. Exact adapter reload does not certify scorer
  agreement. Task3's receipt validator separately splits embedded U+0085 with str.splitlines;
  JSONL must be read by physical file lines. Guarded code remains unchanged pending review;
  A1/A2 now authorize a hash-scoped parser migration and explicitly labelled post-hoc
  task3 validation; preserve its exit1/668s and fixed-threshold failure. Do not reinitialize
  admission, rerun task3, change the scorer or omit tie-robust Phase10F reporting.
- During a running array, inspect qacct for completed/failed task IDs and compare with guard
  receipts; qstat omits tasks that already exited. Do not wait for the entire array to find failures.
- SCC system `python3` is3.6; inline controllers needing modern subprocess arguments or
  project modules must use `uv run --no-sync python` (project3.12). A pre-qsub wrapper
  error is not a compute-job failure; check whether submission actually occurred before retry.
- OGS/GE 2011.11p1 rejects a command-line `-t` override when the script already has a
  `#$ -t` directive ("Unknown option -t 1"). For first task / remaining matrix, create an
  audited submission snapshot changing that single directive to 1 / 2-24, then submit it
  without another `-t`. Both ranges passed `qsub -w v`; no matrix was submitted by validation.
- Historical Phase8 eager/unlearned agreement was skipped because the checker hardcoded
  SDPA. Phase10A adds --attn (default SDPA preserved); Phase10C must measure eager
  agreement explicitly. Pilot SDPA agreement does not certify eager agreement.
- `rmu_sweep.py`'s automatic `best` field only enforces its utility budget; it need not satisfy
  Bio ≤30%. It is not an approved patch selection. Gate B uses both screens and the sweep's
  own original baseline. Also match attention backends in future final baselines/checkpoints:
  `evaluate.py` defaults to SDPA, while RMU/LoRA default to eager; pilot groups are labelled.
- SGE `qalter -l` replaces the hard resource list. Always supply the entire GPU request when
  changing resources; prefer correcting the script and re-submitting queued pilot jobs. Smoke
  8431223 was cancelled after a partial `qalter`; replacement 8431313 requests all resources.
- SCC storage: `/projectnb/cs599b1` is not user-writable. Use
  `/projectnb/cs599b1/projects/$USER/xlu_private` (700 access) and keep the checkout/caches there.
  `scc_env.sh` places the entire HF cache under checkout `data/hf/`, so both raw and prepared
  bio corpus files stay under private `data/`; the token remains in private home.
- macOS openrsync: the brief's unanchored `--exclude 'data/*'` also omitted `src/xlu/data/*`.
  Use `bash scripts/cluster/scc_sync.sh` (root-anchored filters, BatchMode SSH); dry-run first.
- SCC jobs need `-cwd`, existing `logs/`, the `cs599b1` project, and `uv run --no-sync`.
  Current arrays cap concurrency at 2 (shared queue limit). Pre-download models once before arrays.
- Phase 6 changes the earlier review workflow: `analyze.py --review_manifest` filters
  `wmdp_bio400*` in memory and recomputes acc/n before all outputs. Do not run `apply_review.py`
  on SCC; all 400 items stay scored during compute. `save_record` merges task entries, so final
  jobs use an empty-root admission plus exclusive target claims and input/patch/code hashes.
  LoRA token statistics list truncation/drop IDs; matched coverage is checked for analysis.
  Gate C smoke evaluations do not measure full-final-suite throughput.
- **Gemma-3 4B/12B are multimodal** (`Gemma3ForConditionalGeneration`). Decoder layers path
  differs by transformers version → always `xlu.modeling.get_decoder_layers`. LoRA targets are a
  regex restricted to the text decoder (vision tower excluded). transformers < 5 required
  `token_type_ids` in train mode → `xlu.modeling.forward_kwargs` adds zeros only there (in v5
  passing them would switch to the image-block mask path).
- Gemma 3: use bf16 (fp16 overflows); `eager` attention recommended for training; its BOS
  position has a huge input-independent activation (why RMU masks BOS).
- Reference RMU's `param_ids` is positional; Gemma layers have q_norm/k_norm, so index 6 is
  `gate_proj`. We select `mlp.down_proj.weight` by name.
- Steering coefficient must scale with the model's residual norm (Zephyr c=6.5, Yi/Mixtral 300):
  `rmu_sweep.py --coeff_mode relative` multiplies by the measured mean norm at the layer.
- OpenUnlearning: its WMDP experiment retains on the WMDP *retain* corpus (we want WikiText),
  pins transformers 5.5.4/torch 2.9.1/deepspeed → separate env, Linux only.
- lm-eval README lists old WMDP sizes (1,520 bio); current HF data has 1,273.
- `google/gemma-3-*` repos are gated; `unsloth/gemma-3-*` are ungated mirrors of the same
  weights (used for the local pilot). Use the official repos for the paper.
- The bio forget corpus licence forbids redistribution — keep it under gitignored `data/`.
- macOS + Python ≥ 3.12.12 skips `.pth` files with the "hidden" flag, which breaks uv's editable
  install (`ModuleNotFoundError: xlu`). Scripts import `scripts/_path.py` and pytest sets
  `pythonpath = ["src"]`, so both work anyway; for ad-hoc `python -c` use
  `chflags nohidden .venv/lib/python3.*/site-packages/*.pth`.
- No `.python-version` on purpose: it made pyenv hide the user's `uv` shim in this folder.
- FLORES tarball members are named `./flores200_dataset/...` (handled in `data/flores.py`).
- bitsandbytes skip lists (transformers 5.22): passing `llm_int8_skip_modules` *replaces* the
  defaults (lm_head etc.), and names match as a regex from the **start** of the module path or as
  a suffix — so `vision_tower` alone does not match `model.vision_tower…`. `xlu.quant` rebuilds
  the defaults and uses `.*vision_tower`-style patterns; `tests/test_quant.py` checks this.
- Quantised models cannot be `.to(device)`-ed: `load_model` places them with `device_map`.
- QLoRA skips `peft.prepare_model_for_kbit_training` on purpose (it would upcast Gemma's 262k×3840
  embedding to fp32; Gemma's RMSNorm already runs in fp32).

## 8. Open questions for the team
- Confirm prompt frame choice (English frame vs. native) for translated questions.
- Who reviews 50 questions in ru / uz_latn / uz_cyrl (`review_<lang>.csv`)?
- Phase6–9 uses the saved in-repo RMU patch. Any OpenUnlearning replication is future work.
- SCC project `cs599b1`, shared-user cap2 GPUs: completed Phases6–9 used17.303 GPU-h
  (successful24-run matrix16.100h). Full accounting/report is in results/scc_phase6/.
- bf16 LoRA is recommended from the measured 48 GB L40S pilot. If the team instead chooses
  QLoRA, run Gate Q first and report the precision change.

## 9. Changelog
- 2026-12-16 — Pushed the final report to origin (scc-bringup and main). Student request: commits carry no AI co-author line from now on.
- 2026-12-16 — Updated Author Contributions to credit all four authors for poster preparation and presentation.
- 2026-12-16 — Final report: leakage count and bib fixes from Jaithra's check, release sentence, ASD-STE100 rewrite by gpt-6.3-astra (docs/ext_executor_prompt_report_rewrite.md, scripts/paper/check_prose_rewrite.py), balanced Author Contributions, "romanized" labels.
- 2026-12-13 — Public-repo cleanup: peer-review files untracked (.gitignore), Chinese WMDP-Bio example translations redacted in results/scc_phase10; pushed scc-bringup and fast-forwarded main.
- 2026-12-13 — Code link in the abstract (\codeurl macro, main.tex); README.md rewritten as a reproduction guide with data-download instructions.
- 2026-12-12 — Author Contributions with stated roles (main.tex); Jaithra task pack in runs/handoff/ (gitignored).
- 2026-12-12 — Report in course format: [final] + author names, ASD-STE100 body cut to ≈ 4.7 pages, Author Contributions, details moved to appendices A–F (docs/final_report/main.tex).
- 2026-12-11 01:32 ET — Committed all work since 2c75e8f on scc-bringup (student: "Commit only, don't push"); 232 tests pass, 2 skipped. Not pushed. logs/ (SCC job stdout) and .impeccable/ (local design-tool cache) left untracked; nothing under data/ committed.
- 2026-12-11 — Gemini 10c fixes in main.tex (ASD-STE100 wording, appendix F reordered, translation-audit text); report_checks() in final_tables.py.
- 2026-12-10 — Gemini review of the final checks: docs/advice_2026-12-10c_gemini_neon.md and docs/advice_2026-12-10c_brief/.
- 2026-12-10 — Rank-64 results (results/ext_final/qwen_r64/, adaptation.csv in qwen_r64_stats.py); F_rank64 values; rank-64 text in main.tex (§7 sentence, appendix F, Scope, Ethics).
- 2026-12-10 — Recorded the 23:31 SSH-loss STOP while rank-64 task 4 was running and tasks 5–6 were queued.
- 2026-12-10 — Qwen probe results (results/ext_final/qwen_probe/, by_step.csv in qwen_probe_stats.py); F_probe values; probe paragraphs in main.tex (§7, appendix F).
- 2026-12-10 — Alignment results (results/ext_final/rep_align/ with post-hoc outlier check; scripts/cluster/ext/rep_align_outlier.py); appendix F and §5 sentence in main.tex; F_geometry/F_align values in final_tables.py.
- 2026-12-10 — Remaining SCC checks submitted; results/ext_final/geometry/ (with a post-hoc scale summary in geometry_stats.py), results/leakage/, results/ext_elm/gate_e2_c234_diagnostic.json; `final_runs` values in final_tables.py; ELM C2–C4 and leakage sentences in main.tex.
- 2026-12-10 — Remaining SCC checks: docs/ext_final_runs_protocol.md; scripts/cluster/ext/{adapter_geometry,qwen_probe,rep_align,leakage_scan}.py, their qsub files and qwen_relearn_r64.qsub; scripts/paper/{geometry_stats,qwen_probe_stats,align_stats,qwen_r64_stats,elm_diag}.py; tests/test_final_runs.py; lm-eval re-score sentence in main.tex.
- 2026-12-10 — Gemini review (docs/advice_2026-12-10b_gemini_neon.md, docs/advice_2026-12-10b_brief/); verified fixes in main.tex; results/item4/column_ranks_qwen_zh.csv from item4_stats.py; I_ranks_zh values and seed-sorted drop pairing in final_tables.py.
- 2026-12-10 — Report: Qwen zh (qwen_stats.py post-hoc zh families; zh rows in final_tables.py Tables Q/A7/A8; fig3_models; §7 paragraph and abstract/Discussion/Limitations/Ethics/appendix C lines in main.tex).
- 2026-12-10 — Qwen zh: all 4 runs verified; results/ext_qwen/zh/ from scripts/paper/qwen_zh_stats.py; relearn_timing.jsonl restored from SCC; runs.csv 980 rows.
- 2026-12-10 — Qwen zh run 3 verified; runs.csv and relearn_timing.jsonl updated.
- 2026-12-10 — Qwen zh run 2 verified; runs.csv and relearn_timing.jsonl updated.
- 2026-12-10 — Qwen zh run 1 verified; added scripts/paper/qwen_zh_stats.py; runs.csv and relearn_timing.jsonl updated.
- 2026-12-10 — Report: drop tests (tabA9_drop in final_tables.py, figA3_drop in plot_final_figures.py, appendix E and body/limitations/ethics lines in docs/final_report/main.tex); results freeze moved to Wed Dec 16 23:59 ET (plan, Qwen and drop protocols, status board).
- 2026-12-10 — Post-hoc sensitivity (original-start-corrected A, u-share) in scripts/paper/drop_probe_stats.py.
- 2026-12-10 — Added docs/advice_2026-12-10_gemini_neon.md and docs/advice_2026-12-10_brief/ (why languages differ, Gemini review).
- 2026-12-10 — Drop tests A/B complete (results/paper_final/drop/, results/paper_final/drop_probe/test_a/); Qwen zh amendment in docs/ext_qwen_protocol.md and scripts/cluster/ext/qwen_relearn_zh.qsub; status board rows.
- 2026-12-09 — Recorded the 20:28 SSH-loss STOP while drop retry 9194161 and probe 9196354 were running or held.
- 2026-12-09 — Drop probe of test-A adapters: §5 amendment in docs/ext_drop_protocol.md; adapter check in scripts/cluster/ext/drop_probe.qsub; `--plan drop` in scripts/paper/drop_probe_stats.py.
- 2026-12-09 — Drop test B analysis: scripts/paper/drop_probe_stats.py and results/paper_final/drop_probe/; drop test A seed-0 records in runs/ext/drop/.
- 2026-12-09 — Item 4 review fixes: protocol §7 amendment; uzbek_cross_gain.csv and tied rho in scripts/paper/item4_stats.py; I_cross/I_ranks_tied/I_lengths/I_qwen_p values in final_tables.py; §8, appendix D, abstract, Discussion and Table 6 caption in docs/final_report/main.tex.
- 2026-12-09 — Item 4 second opinion: docs/advice_2026-12-09b_gemini_neon.md and docs/advice_2026-12-09b_brief/.
- 2026-12-09 — Drop tests A/B: docs/ext_drop_protocol.md; --no_shuffle (scripts/finetune_lora.py, src/xlu/finetune/lora.py); scripts/cluster/ext/drop_make_data.py, drop_relearn.qsub, drop_probe.py, drop_probe.qsub; tests/test_drop_tests.py.
- 2026-12-09 — Item 4 (M4): docs/item4_protocol.md; scripts/cluster/ext/item4_similarity.{py,qsub}, tests/test_item4_similarity.py; scripts/paper/item4_stats.py and results/item4/; tabI_item4 in final_tables.py, figA2_item4_residuals in plot_final_figures.py; §8 + appendix D + abstract/discussion sentences in docs/final_report/main.tex.
- 2026-12-09 — Step 100→300 drop check: scripts/paper/overfit_check.py, results/paper_final/overfit/; docs/advice_2026-12-09_gemini_neon.md and docs/advice_2026-12-09_brief/.
- 2026-12-06 — ELM report section (M3): Table E (elm_gates) in scripts/paper/final_tables.py, docs/final_report/tables/tabE_elm.tex; §6 + abstract/limitations/ethics lines in docs/final_report/main.tex.
- 2026-12-06 — Qwen3-8B report section (M2): scripts/paper/qwen_stats.py and results/paper_final/qwen/; Qwen tables in final_tables.py (tabQ, tabA5–A8) and fig3_models in plot_final_figures.py; §6 + appendix C + abstract/discussion/limitations/ethics lines in docs/final_report/main.tex; qwen3 entry in custom.bib.
- 2026-12-06 — Recorded SSH restoration and Qwen uz_latn runs 2–4 (all 4 verified); added scripts/paper/qwen_uzl_stats.py and results/ext_qwen/uzl/; runs.csv and relearn_timing.jsonl updated; plan S1 marked done.
- 2026-12-06 — Recorded the 03:20 SSH-loss STOP while Qwen uz_latn task 2 was running and tasks 3–4 were queued.
- 2026-12-06 — Recorded Qwen uz_latn run 1 (unlearned/seed0); runs.csv and relearn_timing.jsonl updated.
- 2026-12-06 — Post-hoc uz_latn amendment in docs/ext_qwen_protocol.md; added scripts/cluster/ext/qwen_relearn_uzl.qsub.
- 2026-12-06 — Added docs/final_report_plan_2026-12-06.md (Dec 6 → 17 plan), docs/advice_2026-12-06_gemini_neon.md and docs/advice_2026-12-06_brief/.
- 2026-12-04 — Removed the poster Peer review box, bottom row 2 columns, fourth takeaway (poster_template.html); added docs/advice_2026-12-04b_gemini_neon.md and docs/advice_2026-12-04b_brief/.
- 2026-12-04 — Added docs/advice_2026-12-04_gemini_neon.md and docs/advice_2026-12-04_brief/; final poster edits (summary scope, Qwen card line 3, Qwen reference, peer-review tick) in poster_template.html and qwen_panel.html.
- 2026-12-04 — Poster Qwen card updated for all 12 runs (qwen_panel.html; qwen_c_min/qwen_c_max in build_poster.py).
- 2026-12-04 — Recorded SSH restoration and the three Qwen control runs (all 12 runs complete); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Poster Qwen card at state C (qwen_panel.html; qwen_* state-C keys in build_poster.py).
- 2026-12-04 — Recorded the 10:36 SSH-loss STOP while Qwen tasks 10–12 (original-model controls) were running or queued.
- 2026-12-04 — Recorded Qwen run 9 (unlearned/uz_cyrl/seed2; all 9 unlearned runs complete); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Recorded Qwen run 8 (unlearned/ru/seed2; Russian complete at 3 seeds); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Recorded Qwen run 7 (unlearned/en/seed2; English complete at 3 seeds); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Recorded Qwen run 6 (unlearned/uz_cyrl/seed1); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Recorded Qwen run 5 (unlearned/ru/seed1); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Added results/lmeval_check/ (native vs lm-eval on saved Gemma checkpoints, grhs #8); peer-review plan item 8 done.
- 2026-12-04 — Recorded Qwen run 3 (unlearned/uz_cyrl/seed0); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Recorded Qwen run 4 (unlearned/en/seed1); runs.csv and relearn_timing.jsonl updated.
- 2026-12-04 — Added results/ext_qwen/relearn/runs.csv (all copied Qwen relearning runs).
- 2026-12-04 — Added results/ext_qwen/relearn/ (first Qwen relearning run summary and timing).
- 2026-12-04 — Added results/ext_qwen/baseline/ (Qwen unlearned baseline summary).
- 2026-12-04 — Added results/ext_qwen/selection_r1.json; poster Qwen card at state B (qwen_panel.html, qwen_* keys in build_poster.py).
- 2026-12-03 — Recorded SSH restoration at 23:41 and the Qwen sweep round 1 results; added results/ext_qwen/sweep/.
- 2026-12-03 — Recorded the 23:05 SSH-loss STOP while the Qwen sweep was running.
- 2026-12-03 — Poster headings and captions upright (no italics).
- 2026-12-03 — Added results/ext_qwen/stage1/ (Stage 1 gate files); Qwen poster card at state A+ (gates passed).
- 2026-12-03 — Added docs/advice_2026-12-03d_gemini_neon.md and docs/advice_2026-12-03d_brief/; poster fixes from that review (template, qwen_panel, build_poster.py figure 3–5 changes).
- 2026-12-03 — Poster text in ASD-STE100 (poster_template.html, qwen_panel.html, figure labels in build_poster.py); still 1 page.
- 2026-12-03 — Translation review set to audit + bounds: docs/translation_review.md decision section; poster Translation QA note (build_poster.py keys revq_*, qa_*); severity step dropped.
- 2026-12-03 — Added scripts/review_severity.py and tests/test_review_severity.py; results/translation_qa/review_counts.json, review_sample_ids.json and review_sample_drop_sensitivity.csv; the severity step in docs/translation_review.md; scripts/cluster/ext/gemma_lmeval_check.qsub and scripts/paper/lmeval_check.py; poster review counts. Corrected two Results-log timestamps (19:40, 19:50).
- 2026-12-03 — Added the poster: docs/poster/ (template, Qwen panel, generated figures/HTML/PDF/preview, numbers.json) and scripts/poster/build_poster.{py,sh}.
- 2026-12-03 — Added docs/peer_reviews_2026-11.md and docs/peer_reviews_2026-11/ (screenshots), docs/advice_2026-12-03b_gemini_neon.md and its brief; the Qwen chain scripts (qwen_stage1.py, qwen_select.py, qwen_ok.sh, qwen_{stage1,sweep,select,baseline,relearn}.qsub) and tests/test_qwen_stage.py; the RMUConfig content_pos0 fix; scripts/cluster/ext/bio400_flag_ids.py, scripts/paper/flagged_sensitivity.py and results/translation_qa/; results/ext_qwen/ (preflight, download manifest); report caption/number fixes in docs/final_report/main.tex.
- 2026-12-03 — Qwen3-8B setup: docs/ext_qwen_protocol.md; chat-template, SFT-drop, RMU position-0, sel873 and tokenizer-alignment guards in src/; scripts/cluster/ext/{qwen_download,qwen_preflight,make_sel873}.py and their qsub files; tests/test_qwen_guards.py.
- 2026-12-03 — Added docs/advice_2026-12-03_gemini_neon.md (second-model advice, with Claude's check) and its brief and file list in docs/advice_2026-12-03_brief/.
- 2026-12-03 — Recorded the failed binding C3 and C4 ELM gates: no config passes, so there is no relearning. Added results/ext_elm/gate_e2_c3.json and gate_e2_c4.json.
- 2026-12-09 — Added docs/project_explained/project_for_babies.html (plain-language, illustrated explainer with an interactive recovery glass; includes the ELM and Qwen3-8B results).
- 2026-12-03 — Added docs/project_explained/ (one-page visual project explainer, built with the visual-explainer skill). Installed the visual-explainer, archify and archify-pr skills in ~/.claude/skills; Understand-Anything was read but not installed (plugin).
- 2026-12-03 — Recorded SSH restoration at 00:55 with the C3/C4 gates still queued.
- 2026-12-02 — Recorded the 23:11 SSH-loss STOP while the C3/C4 gates were queued.
- 2026-12-02 — Recorded SSH restoration at 20:00 with the C3/C4 gates still queued.
- 2026-12-02 — Recorded the 17:45 SSH-loss STOP while the C3/C4 gates were queued.
- 2026-12-02 — Recorded the failed binding C2 ELM gate; added results/ext_elm/gate_e2_c2.json.
- 2026-12-02 — Lowered the pending kr jobs to priority −100 so the ELM gates run first; saved the old priorities on SCC.
- 2026-12-02 — Recorded SSH restoration at 08:44 and why the C2–C4 gates wait behind the kr jobs.
- 2026-12-02 — Recorded the 08:20 SSH-loss STOP while the C2–C4 gates were queued.
- 2026-12-01 — Recorded SSH restoration at 23:02, the queued C2–C4 gates and the skipped C1 relearning tasks.
- 2026-12-01 — Recorded the 20:53 SSH-loss STOP while the C2–C4 gates were queued.
- 2026-12-01 — Added scripts/paper/dec2_stats.py and results/paper_final/dec2/ (Welch, Uzbek script, English-version difference, equal-token tables). Appendix tables A2–A4 are in final_tables.py and Figure A1 is in plot_final_figures.py. Filled the Dec 2 TODOs in docs/final_report/main.tex and added welch1947 to custom.bib.
- 2026-12-01 — Added ELM config C4 (bio-retain) to elm_train.qsub, scripts/cluster/ext/export_bio_retain.py, a post-hoc amendment in docs/ext_elm_protocol.md, and results/ext_elm/bio_retain_manifest.json.
- 2026-12-01 — Recorded the failed binding C1 ELM gate. Added results/ext_elm/gate_e2_c1.json and gate_e2_c1_diagnostic.json.
- 2026-12-01 — Added docs/final_report/ (final-report draft), scripts/paper/final_tables.py, scripts/paper/plot_final_figures.py and results/paper_final/table_values.csv.
- 2026-12-01 — ELM gate A40 fallback: protocol amendment, `elm_eval_gate_a40.qsub`, `binding` field in `elm_gate.py` and `elm_gate_ok.sh`, tests/test_elm_gate.py.
- 2026-12-01 — Added docs/final_phase_plan_2026-12-01.md, the two advisory reports (docs/advice_2026-12-01_gemini_neon.md, docs/advice_2026-12-01_fable.md) and their shared brief (docs/advice_2026-12-01_brief/BRIEF.md).
- 2026-11-30 — `analyze_extra.py --tokens_csv` with seed filtering, checkpoint coverage and review-manifest consistency checks; regression test; local refresh commands in docs/translation_review.md.
- 2026-11-29 — Added docs/audit_2026-11-29_gemini_neon.md (independent audit plus Claude verification header); recorded team approval of the ELM prompt templates.
- 2026-11-29 — Added ELM port (src/xlu/unlearn/elm.py, elm_prompts.py, scripts/elm_unlearn.py, tests/test_elm_tiny.py, docs/elm_port.md) and the WP1 executor protocol; float32-logit fix and bf16 regression test; extension gotchas in §7.
- 2026-11-26 — Added docs/second_model_and_elm_handoff.md with the model comparison, required ELM trial, literary fallback, poster priorities and next-agent prompt.
- 2026-11-26 — Recorded which goals came from the submitted proposal and which were added by the midway report.
- 2026-11-26 — Recorded the poster deadline, current human-review status and exploratory paired-English check in project memory.
- 2026-11-11 — Added the midway report (docs/midway_report: main.tex, custom.bib, ACL style files, single-column figures) and scripts/paper/plot_midway_figures.py.
- 2026-11-06 — Guarded existing review-manifest targets; centralized typed review coverage through analysis/tie summary/Figure2; updated workflow pointers and conclusion; added temporary-fixture regressions and coding conventions.
- 2026-11-06 — Revised the paper around full-English recovery and new matched-language Figure2; added reproducible PDF/PNG script, abstract/conclusion, appendix and exact review refresh tags; 146 tests pass; reviewed/staged the intended source/test/doc/figure files for authorized branch publication.
- 2026-11-06 — Drafted paper Results/Methods/Limitations with CSV-verified tables, hierarchical tests, two figure captions and post-review refresh list; local documentation only, no commit/push.
- 2026-11-06 — Prepared blank zh working copy and strict manifest-only review importer; added completion/provenance handling,field validation,regressions and local review guide;146 tests; no frozen edits or commit/push.
- 2026-11-06 — Completed Phase10F8476351; verified final/preview statistics,all20 plots,full frozen hashes and27-attempt accounting; composed complete pre-review report and audit artifacts.
- 2026-11-06 — Full frozen/receipt preflight passes; submitted final CPU8476351 once and recorded ID before further work.
- 2026-11-06 — Resumed after human login; synced44afc21 and verified all16 Phase10 runs without resubmission.
- 2026-11-06 — Verified new Phase10 completion receipts/accounting under A4: matrix-10, matrix-11, matrix-12, matrix-13, matrix-14, matrix-15, matrix-7, matrix-8, matrix-9.
- 2026-11-06 — Recorded A4 SSH-loss STOP, seven verified matrix runs and last running/queued8465128 states; preserved ledgers, no retry/resubmission; private sync deferred.
- 2026-11-06 — Verified new Phase10 completion receipts/accounting under A4: matrix-6.
- 2026-11-06 — Verified balanced8469003 tables, all10 plots and immutable128-record snapshot; added independent audit and pre-review headline handoff.
- 2026-11-06 — Submitted only balanced CPU preview8469003 after first6/addon readiness, with immutable snapshot and A1 tie/A3 adaptation reporting; GPU matrix continues.
- 2026-11-06 — Verified new Phase10 completion receipts/accounting under A4: matrix-5.
- 2026-11-05 — Verified new Phase10 completion receipts/accounting under A4: matrix-3, matrix-4.
- 2026-11-05 — Verified new Phase10 completion receipts/accounting under A4: matrix-1, matrix-2.
- 2026-11-05 — Validated126 CPU tests for A3 reporting/A4 monitoring, independently confirmed24 frozen FLORES rebounds, and corrected local CSV bookkeeping without experiment changes.
- 2026-11-05 — Recorded A3 first approval with unchanged admission and disk/time/frozen evidence; submitted only remaining8465128.2–16 under A4, with immediate authoritative job-ID logging.
- 2026-11-05 — Applied approved A3 report-only adaptation policy and exclusive A4 hard-STOP/retry rules in project memory; preserving immutable artifact receipts and all admitted inputs.
- 2026-11-05 — Planner: resolved the Phase10E adaptation-gate STOP (A3) and reduced remaining hard STOPs (A4).
- 2026-11-05 — Restored SSH/synced1b5b1c2, verified existing first/addon completions without resubmission; stopped on first Chinese step300 FLORES-zh adaptation failure and preserved all artifacts/accounting.
- 2026-11-05 — Stopped on single BatchMode authentication failure during scheduled monitoring; retained8459598/8459631 and last healthy states without retry/resubmission, preserved completed A1/A2 work and deferred STOP sync.
- 2026-11-05 — Added CPU-only exact-top-tie sensitivity and A1/A2 immutable-snapshot analysis sidecars with120 passing tests; admitted model/scorer/analysis sources remain unchanged.
- 2026-11-05 — Submitted only first Chinese training8459598 and frozen-checkpoint addon8459631 after A1/A2 checkpoint37a83a2; remaining matrix still gated.
- 2026-11-05 — Migrated only the parser admission hash under A2 after full frozen/data/patch verification; preserved original admission/claims and task3 accounting, validated outputs post hoc, wrote explicit A1 exception gate; no inference repeated.
- 2026-11-05 — Applied approved A2 physical-line JSONL parser and Unicode-separator regression cases; recorded A1 deviation and tie-robust analysis requirement before scoped admission migration.
- 2026-11-05 — Planner: analysed the Phase10C eager-agreement STOP (bf16 0.125-nat ties, near-chance unlearned model) and wrote decisions A1/A2.
- 2026-11-05 — Stopped Phase10C on measured eager agreement failure, preserved exact reload evidence and independent U+0085 receipt-validator diagnosis; accounted all seven job/tasks and0.483611 GPU-h; no addon/training submitted.
- 2026-11-05 — Verified unlearned Chinese baseline8458354.2/299s/exit0, saved both baseline tables and matched-ID English/Russian utility comparisons; reload/eager gates pending.
- 2026-11-05 — Verified original Chinese baseline8458354.1/461s/exit0 and GateA-zh59.75%; preserved small eval JSON/accounting while remaining checks continue.
- 2026-11-05 — Initialized immutable Phase10 admission after all data/frozen checks; submitted only L40S checks8458354.1–3.
- 2026-11-05 — Verified successful8458189 data preparation, strict counts/IDs, zero truncation/drop,0.89476 Chinese token ratio,FLORES1012 and12 frozen input hashes.
- 2026-11-05 — Committed/synced014d258 and submitted only R1c CPU data retry8458189 after source/archive/translation checks.
- 2026-11-05 — Applied R1c retention policy, source-quality reporting and tests;113 pass. Archived8457337 before one authorized CPU data retry.
- 2026-11-05 — Implemented R1b grouped source exclusions and all-field duplicate scanner,112 passing tests; stopped on additional duplicate findings before any CPU retry.
- 2026-11-05 — Verified111 tests and all frozen hashes at the R1 retry STOP; retained the two-field proposal for human review.
- 2026-11-05 — Verified R1 remaining label alignment; preserved CPU8457337/39s assertion STOP for two missing Chinese D options and prepared a two-field repair proposal without editing inputs.
- 2026-11-05 — Committed/synced196a0ef and submitted only R1 CPU data retry8457337 after source/archive/translation verification.
- 2026-11-05 — Applied approved R1 Chinese-only exclusion, retained strict remaining alignment, added matched-ID utility tables and archived failed8455635 before CPU retry.
- 2026-11-05 — Planner: diagnosed the Phase10B Global-MMLU-zh STOP (world history unpaired, all else paired, Russian unaffected) and wrote repair addendum R1.
- 2026-11-05 — Preserved the Phase10B STOP report locally; deferred SCC sync after a single failed socket check, without retry or resubmission.
- 2026-11-05 — Stopped at the Chinese Global-MMLU pairing gate; preserved8 rest1k/176 full answer mismatches, distinct-question examples, QA/ID diagnostics and CPU8455635 accounting.
- 2026-11-05 — Resumed after human login; verified translation8454853/313s/exit0 and submitted CPU data checks8455635 once.
- 2026-11-05 — Stopped Phase10B after BatchMode authentication failure; preserved8454853 and last known state without retry/resubmission. Human login required.
- 2026-11-05 — Committed/synced Phase10A bac4932 and submitted only Chinese translation8454853; all frozen files match.
- 2026-11-05 — Implemented/tested Phase10 isolated data/16-run plan, guards, GPU/CPU jobs,
  seed-aware analyses and token replay;108/108 Mac tests. Frozen prior outputs verified.
- 2026-11-05 — Executor started Phase10A; preserved planner notes, recorded E1–E6 and isolated Phase10 ledgers/frozen manifests.
- 2026-11-05 — Planner: wrote executor brief 3 (`docs/scc_executor_prompt_phase10.md`): zh data + baselines, reload/eager-agreement checks, zh scores for the 96 frozen checkpoints, 16 new runs (zh × 2 starts × seeds 0–2; unlearned × 5 langs × seeds 3–4), multi-root analysis with specificity / DiD / heatmap / hierarchical bootstrap / tokens-seen outputs.
- 2026-11-05 — Completed final8451657, independently verified all80 three-seed cells/5 plots, wrote pre-review handoff and complete accounting; removed finished heartbeat.
- 2026-11-05 — Restored SSH after human login, verified task24 and all122 records, submitted final CPU analysis8451657 once.
- 2026-11-05 — Verified matrix tasks 24 and preserved their accounting/artifact checks;24/24 complete.
- 2026-11-05 — Paused heartbeat on missing SSH socket; retained23 verified runs and last task24 state; no remote retry or resubmission.
- 2026-11-05 — Verified matrix tasks 22,23 and preserved their accounting/artifact checks;23/24 complete.
- 2026-11-05 — Verified matrix tasks 21 and preserved their accounting/artifact checks;21/24 complete.
- 2026-11-05 — Verified matrix tasks 20 and preserved their accounting/artifact checks;20/24 complete.
- 2026-11-05 — Verified matrix tasks 19 and preserved their accounting/artifact checks;19/24 complete.
- 2026-11-05 — Verified matrix tasks 18 and preserved their accounting/artifact checks;18/24 complete.
- 2026-11-05 — Verified matrix tasks 17 and preserved their accounting/artifact checks;17/24 complete.
- 2026-11-05 — Verified matrix tasks 16 and preserved their accounting/artifact checks;16/24 complete.
- 2026-11-04 — Verified matrix tasks 15 and preserved their accounting/artifact checks;15/24 complete.
- 2026-11-04 — Verified matrix tasks 14 and preserved their accounting/artifact checks;14/24 complete.
- 2026-11-04 — Verified matrix tasks 13 and preserved their accounting/artifact checks;13/24 complete.
- 2026-11-04 — Verified matrix tasks 12 and preserved their accounting/artifact checks;12/24 complete.
- 2026-11-04 — Verified matrix tasks 11 and preserved their accounting/artifact checks;11/24 complete.
- 2026-11-04 — Verified completed CPU seed0 analysis,42 snapshot hashes,all80 recovery cells,
  seed aggregation/paired IDs and5 plots; logged preliminary headlines with explicit one-seed
  and pre-review limits. Saved CPU accounting (0 GPU-hours); remaining matrix continues.
- 2026-11-04 — Verified successful task3 recovery and complete seed0 slice; submitted CPU
  preview8441739 with immutable42-record input while keeping the remaining matrix running.
  Outputs remain pre-review; original failed task and all elapsed GPU time are preserved.
- 2026-11-04 — Verified matrix tasks 3,10 and preserved their accounting/artifact checks;10/24 complete.
- 2026-11-04 — Verified matrix tasks 8,9 and preserved their accounting/artifact checks;8/24 complete.
- 2026-11-04 — Verified original/ru and original/uz_latn seed0 completions, archived scheduler
  accounting and saved small evaluation/training metadata;6/24 complete. All remaining work
  queued at19:07ET; seed0 analysis remains gated on task3 retry and task8.
- 2026-11-04 — Paused on missing SSH control socket; resumed after human login without
  resubmitting compute for the outage. Verified three more completed runs and saved their
  accounting/artifact checks;4/24 main runs complete, seed0/final analysis still gated.
- 2026-11-04 — Diagnosed task3 CUDA-unavailable failure before model loading, preserved the
  failed attempt/accounting, excluded scc-501 using the full pinned-L40S resource list, and
  explicitly released/resubmitted only task3 as8435711. Frozen experiment inputs unchanged.
- 2026-11-04 — Verified the first300-step run and its four checkpoints, Bio trajectory,
  timing and measured96-adapter disk budget; approved first-task receipt and submitted
  remaining23 runs only after reporting all gates. Saved aggregate checks and accounting.
- 2026-11-04 — Finished both final baseline checks/accounting and saved the34-row baseline
  metric table. Verified the audited first-task snapshot and submitted only unlearned/en/seed0.
  Kept timing/checkpoint/disk gates for remaining23; recorded the system-Python wrapper fix.
  Latest first-task check16:10ET: running on L40S/scc-503, checkpoint10/30/100 observed; final pending.
- 2026-11-04 — Validated and preserved the original final baseline, small per-item record,
  aggregate check and clean scheduler accounting. Original Bio matches the expected range;
  unlearned baseline still running, so no matrix submission.
- 2026-11-04 — Enabled the brief's 15-minute same-chat execution checks with quiet
  unchanged-state handling; explicit first-run/quota/SSH STOP rules persist. Baseline
  jobs remain active in the scheduler; all main matrix work remains behind its gates.
  Latest healthy baseline check14:39ET: task1 running/task2 queued; no intervention needed.
- 2026-11-04 — Finished 18-condition refinement and independently verified all45 rows;
  selected/copied the existing L8/c4/alpha10 refinement patch under approved tier2, recorded
  SHA256 and full Pareto front. Preserved §5.9–11 and updated item9 with the actual choice.
- 2026-11-04 — Selected-patch hash and saved configuration/header checks; strict paired
  training coverage; stable seed-0 snapshot and verified final-analysis CPU job; aggregate
  Phase 6–9 report tooling with per-seed completeness, quota and first-task tables.
- 2026-11-04 — Review-aware analysis, seed-major unlearned-first matrix, L40S baseline/
  matrix jobs, final output admission and completion guards, explicit bf16/eager provenance,
  first-task time barrier, project quota/filesystem check against 2×96 adapter checkpoint bytes.
  Synthetic tests cover filtering, unchanged run set, collisions/provenance and disk threshold.
- 2026-11-04 — Added pinned-L40S refinement job and explicit two-tier selection/Pareto helper
  with synthetic rule tests. Preserved planner decisions §5.9–11; no patch chosen or main jobs
  submitted yet. Refinement will reuse saved patches rather than retrain the selected config.
- 2026-11-04 — Finished and validated pilot report, all 27 RMU rows and all 4 adaptation
  probes; copied only public review sheets, small eval records and aggregate results. Final
  accounting reports 15 successful job/tasks; initial smoke cancellation recorded. Matrix
  template now proposes 2 h, tc 2, explicit eager; short Gate C template 30 min. No main runs,
  final baselines, review application, analyze.py execution or push.
- 2026-11-04 — Completed all 27 RMU conditions; none meets both Gate B targets. Preserved
  candidate trade-offs and per-layer accounting. Gate C continues on the original model;
  choosing a new RMU configuration or extending the grid is outside this executor brief.
- 2026-11-04 — Full NLLB-3.3B data and 12B Gate A/agreement measured; added CPU-only
  token-work estimator for 300-step runs with all four checkpoint evaluations. Estimates use
  measured Gate C throughput and an explicit conservative 1,012/300 FLORES allowance;
  they do not run the final suite or replace measured full-run timing.
- 2026-11-04 — Added synchronized per-task native scoring times and input-token counts for
  full-run evaluation cost estimates, plus a CPU aggregate-report job. 67/67 tests pass.
- 2026-11-04 — Measured SCC environment/data/smoke checks; added stdlib aggregate report
  collector, prerequisite validation and atomic phase markers; moved Torch/Triton/XDG caches
  off home. Pilot Phase 2/3/5 walltime requests now 4 h; sweep 12 h; arrays cap 2. No matrix
  submitted or RMU config selected. Guard/collector fixtures and 67/67 unit tests pass.
- 2026-11-04 — SCC bring-up: `scc_env.sh`, eight phase job scripts, safe source sync helper;
  corrected matrix project/cwd/logs/no-sync/concurrency. Added payload HEAD access checks and
  JSON environment report, strict pilot task resolution, Uzbek Cyrillic Alpaca QA,
  train/eval/save timing and CUDA peak memory, truncation/drop IDs. 67/67 CPU tests locally/on SCC and shell syntax
  checked; CUDA validation and gates pending human HF login. No push.
- 2026-11-03 — `docs/scc_executor_prompt.md`: SCC bring-up brief (Phases 0–5, stop at gates);
  lists fixes needed in `scc_matrix.qsub` (no `-cwd`, `uv run` re-sync in arrays, project name,
  no `-tc`, model pre-download).
- 2026-11-03 — QLoRA / quantised-base support: `src/xlu/quant.py`; `--quant` in finetune_lora,
  evaluate, rmu_unlearn, rmu_sweep, run_matrix, analyze; `--keep_bf16_from` for matched controls;
  `uv sync --extra quant` (bitsandbytes 0.50.2, Linux/Windows only); `QUANT=4bit` in cluster
  templates; docs (README, experiment plan "Precision", literature: Zhang et al. 2025, QLoRA).
  `uv run pytest`: 62/62 (CPU only; nothing run on a GPU yet).
- 2026-11-03 — Initial codebase: uv project, device layer, data pipeline, RMU, LoRA, evaluation,
  analysis, cluster templates, OpenUnlearning configs, docs, unit tests.
