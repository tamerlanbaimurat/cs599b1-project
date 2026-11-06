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
| setup | uv project, CUDA/MPS/CPU device layer, unit tests | done 2026-11-03 |
| research | literature notes (code-level facts verified for RMU, OpenUnlearning, lm-eval) | done 2026-11-03; open items in docs/literature.md §"Open items" |
| data | Alpaca filter/sample, NLLB translation, uz Latin→Cyrillic, WMDP subset, MMLU/Global-MMLU subsets, FLORES | full-scale SCC build + NLLB-3.3B translation done 2026-11-04; paired IDs/counts verified; native review pending |
| unlearning | in-repo RMU (+ sweep), OpenUnlearning configs | 45 configs complete; selected refinement L8/c4/alpha10 under tier2: Bio32.44%, MMLU-rest drop4.5pp; saved patch copied/hash recorded 2026-11-04 (§5.9) |
| fine-tuning | LoRA loop with fixed checkpoints + adaptation check | all24 complete/verified2026-11-05;96 adapters retained on SCC; zero truncation/drop; successful task3 retry included |
| evaluation | native lm-eval-compatible scorer, lm-eval engine, perplexity, records | final122 records/26 receipts verified2026-11-05; original Bio73.527%, unlearned32.443%;96 checkpoint MC suites; all400 subset IDs scored; pre-review |
| analysis | recovery / fraction / original change, paired bootstrap, seed stats, plots | final8451657 exit0/failed0,156s;80 three-seed cells and5 plots independently checked2026-11-05; report results/scc_phase6/final_notes.md; pre-review |
| precision | optional QLoRA / 8-bit base (`--quant 4bit`, bitsandbytes, CUDA) with RMU layers kept bf16 | code done 2026-11-03; CPU unit tests only — **first real run on a GPU must pass Gate Q** (docs/experiment_plan.md) |
| pilot | local preliminary run (`scripts/preliminary/run_local_pilot.sh`) | **stopped by request 2026-11-03 20:11** after WMDP translation; see §6. Team decision: experiments run on GPU, not on the Mac |
| review | translation review working copies and manifest importer | ready 2026-11-06; protected overwrite; typed no/partial/all-four status shared by analysis, tie summary and Figure2;157 tests pass; human reviews underway |
| paper | abstract, two-figure Results, Methods, Limitations and Conclusion | ready 2026-11-06 in docs/paper_results_draft.md; reproducible Figure2 PDF/PNG; eight CSV comparisons checked; PRE-REVIEW; reviews underway |
| team | accept Gemma licence on HF; request `cais/wmdp-bio-forget-corpus`; native-speaker review of 50 Qs/language | Gemma + bio corpus access verified 2026-11-04; native-speaker review **todo (humans)** |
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
