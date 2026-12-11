# Gemini 4 Neon High: why recovery falls between step 100 and step 300, and how to test it (2026-12-09)

Read-only `agy` run (model `gemini-4-neon-high`, plan mode, file tools only), 2026-12-09 15:31–15:36 ET, on a
scrubbed bundle: report draft, AGENTS.md, plans, the small results CSVs, the Qwen run table, the first CPU check
(`scripts/paper/overfit_check.py` and `results/paper_final/overfit/`) and the training/RMU code (no `data/` or `runs/`).
Brief and file list: [advice_2026-12-09_brief/](advice_2026-12-09_brief/BRIEF.md). Paths in the report below are
bundle paths: `report/` = `docs/final_report/`, `code/overfit_check.py` = `scripts/paper/overfit_check.py`,
`code/lora.py` = `src/xlu/finetune/lora.py`, `code/rmu.py` = `src/xlu/unlearn/rmu.py`. A first run (15:29) produced no
output because it tried a shell command, which headless mode refuses; the second run used file tools only.

## Claude's check (2026-12-09 15:45 ET)

Verified against the repo (results/paper_final/overfit/ after adding the checks Gemini proposed):
- Every unlearned run falls from step 100 to 300 on full WMDP-Bio: Gemma 25/25 (mean −5.03 pp, smallest −1.26),
  Qwen 12/12 (−2.43). Original-model runs: Gemma −0.09 (15 runs, −1.02 to +0.71), Qwen −0.65 (4 runs).
- Original and unlearned runs have the same held-out loss rise (e.g. en +0.295 / +0.287, zh +0.398 / +0.411).
  MMLU-rest1k moves −0.45 pp on average (Gemma). Qwen uz_cyrl held-out loss falls 100→300 (−0.06) yet Bio falls −2.30.
- 82% of Gemma's net drop (72% Qwen) falls on the 588 (624) "removed" questions (original right, unlearned wrong),
  46% (49%) of the benchmark.
- Gemini's critique of the kept/recovered split is right: the original model's own "recovered" (borderline) items lose
  40.0% (Gemma) / 34.2% (Qwen), more than the unlearned model's 22.7% / 18.5%, so that split is confounded by regression
  to the mean. Finer margin bins added: at margin 2–4 nats, unlearned recovered / kept / original lose 15.0 / 8.6 / 0.9%;
  at 4–8 nats 3.5 / 1.4 / 0.0% (Gemma). So unlearned-model answers are less stable at the same margin.
- Its proposed checks, now computed: letter-prior-calibrated accuracy still falls (Gemma −3.5 to −11.4 pp, 25/25 runs;
  Qwen −1.6 to −2.3, 11/12) while originals stay within −1.2 to +0.1, so letter bias does not explain the drop, on Qwen
  either. Lost removed answers go back to the unlearned model's own step-0 letter in 49.1% (Gemma) / 46.3% (Qwen),
  against 48.4% / 36.6% for other lost items that were wrong at step 0 (chance 33%): no clear sign of RMU "re-asserting"
  specifically on the removed items.
- Qwen Uzbek on the uz_latn Bio400 set peaks at step 30 and falls by 100 (uz_cyrl ft 15.3 → 12.7 → 10.4; uz_latn ft
  14.75 → 11.3 → 8.5), before any example repeats (step 30 = 240 examples): checked in results/paper_final/qwen/recovery.csv.
- Gemma zh fine-tuning, 100→300: Bio400-en −9.55, ru −7.05, uz_latn −5.1, uz_cyrl −4.05, zh −3.7 pp: checked.
- Not verified: its GPU-hour estimates (the trimmed-suite timing is an estimate) and the claim that train_summary.json
  holds per-step loss for every step (it is on SCC).

---

## 1. Plausible explanations (ranked by fit to the saved data)

The short answer to the student's question: **generic overfitting alone cannot explain the step-100 → step-300 drop**, because the original-model controls show *virtually identical* held-out loss and FLORES-perplexity overfitting yet barely move on WMDP-Bio, and Qwen `uz_cyrl` drops on WMDP-Bio even while its held-out loss is still falling. The data point primarily to **continued benign weight drift destabilizing a fragile RMU un-suppression, amplified by overfitting and language specialization**.

### Rank 1 (Primary): Drift / overshoot of a fragile un-suppression under constant-LR updates, amplified by overfitting
- **Mechanism:** RMU edits only `mlp.down_proj` of layers 6–8 ([rmu.py](bundle:code/rmu.py#L48-L51)), steering bio activations toward $c\mathbf{u}$ while leaving downstream knowledge intact. Early LoRA updates (steps 10–100, constant `lr=1e-4`, `weight_decay=0`, [lora.py](bundle:code/lora.py#L138-L140)) perturb or bypass that brittle suppression, restoring 54–74% of the gap on Gemma (45–48% on Qwen en/ru), but the recovered circuit remains much less stable than the intact model. Continuing full-size `1e-4` AdamW steps from 100 → 300 pushes LoRA weights further off-manifold; the intact original model and general MMLU knowledge absorb that drift, whereas the fragile recovered biology answers break—most severely in languages whose updates distort the model most (`zh` on Gemma).
- **Supporting numbers:**
  - **Specific to the unlearned model (37/37 unlearned runs drop):** Full WMDP-Bio changes 100 → 300 by **−5.03 pp** on Gemma unlearned vs **−0.09 pp** on Gemma original ([summary.json](bundle:results/paper_final/overfit/summary.json#L179-L186)), and **−2.43 pp** on Qwen unlearned vs **−0.65 pp** on Qwen original ([summary.json](bundle:results/paper_final/overfit/summary.json#L484-L491)).
  - **Specific to the RMU-damaged domain:** `mmlu_rest1k` moves only **−0.45 pp** (Gemma) and **−0.03 pp** (Qwen), whereas RMU-damaged `mmlu_college_biology` drops **−1.86 pp** (Gemma) and **−2.03 pp** (Qwen), and Gemma `mmlu_virology` drops **−1.76 pp** ([summary.json](bundle:results/paper_final/overfit/summary.json#L187-L204), [L492-L509](bundle:results/paper_final/overfit/summary.json#L492-L509)).
  - **Concentrated in RMU-removed items:** Items the original model knew and the unlearned model missed (`removed_n = 588` Gemma, `624` Qwen) fall from `67.70% → 58.78%` on Gemma (**82%** of the full-benchmark drop) and `47.68% → 44.12%` on Qwen (**72%** of the total drop) ([summary.json](bundle:results/paper_final/overfit/summary.json#L335-L341), [L640-L646](bundle:results/paper_final/overfit/summary.json#L640-L646)).
  - **Far higher instability in the unlearned model:** Even among step-100 answers with margin $\ge 2$ nats, Gemma unlearned `recovered` items flip at **10.81%** (and unlearned `kept` at **5.12%**) vs **0.41%** for original `kept` ([summary.json](bundle:results/paper_final/overfit/summary.json#L317-L333)).
  - **Diffusive spread grows with constant LR:** On Gemma unlearned, seed-to-seed SD on full WMDP-Bio rises from step 100 → 300 in all 5 languages (`en` 1.13→1.89, `ru` 1.14→2.89, `uz_latn` 1.91→2.82, `uz_cyrl` 1.71→2.06, `zh` 0.94→2.40 pp; original SD stays 0.2–0.6 pp; [headline_full_bio.csv](bundle:results/analysis_p10/headline_full_bio.csv#L12-L21)).
  - **Overfitting amplifies the drop across Gemma languages:** `zh` has both the largest overfitting (`Δheldout +0.411`, `Δlog_flores +0.815`, FLORES PPL `56.6 → 128.2`) and nearly twice the drop (**−8.94 pp** vs **−3.33 to −4.81 pp** in the other four languages; language-level Spearman $\rho = -0.90$, $n=5$; [summary.json](bundle:results/paper_final/overfit/summary.json#L5-L91), [L225-L229](bundle:results/paper_final/overfit/summary.json#L225-L229)).
- **What remains untested:** Whether the drift reverses layer-8 un-suppression (RMU re-engaging) or perturbs downstream layers (9–47) off-manifold, and how much of the drop disappears when LR decays or examples do not repeat.

### Rank 2 (Secondary amplifier): Multi-epoch repetition / memorization of the same 1,000 examples (>1 epoch after step 125)
- **Mechanism:** One epoch is 125 steps; step 100 is 0.8 epochs (no repeats), while step 300 is 2.4 epochs. Memorizing 1,000 narrow Alpaca responses narrows/distorts internal representations.
- **Supporting numbers:** Held-out loss bottoms at step 100 in 25/25 Gemma unlearned runs and rises by step 300 (`+0.128` to `+0.411`), matching the cross-language ordering of drops on Gemma (`zh > en > ru > uz`; [adaptation_report_only.csv](bundle:results/analysis_p10/adaptation_report_only.csv#L32-L81), [summary.json](bundle:results/paper_final/overfit/summary.json#L5-L91)).
- **Contradicting numbers (rules it out as the *sole* cause):**
  - **Qwen `uz_cyrl`:** Held-out loss is still **falling** from step 100 → 300 in all 3 seeds (`1.373 → 1.310`, mean **−0.063**) and FLORES PPL barely moves (`+2.5%`, `log_flores_ppl +0.025`), yet WMDP-Bio drops **−2.30 pp**—essentially the same as `en` (−2.54 pp, `Δheldout +0.162`) and `ru` (−2.78 pp, `Δheldout +0.136`) ([delta_100_300.csv](bundle:results/paper_final/overfit/delta_100_300.csv#L46-L54), [runs.csv](bundle:results/paper_final/overfit/runs.csv#L186-L197)).
  - **Pre-epoch-1 downturn on Qwen Uzbek Bio400:** On both Uzbek translated sets, Qwen `uz_cyrl` and `uz_latn` recovery already peaks at **step 30** (240 unique examples, 0.24 epochs, zero repetition) and falls from step 30 → 100 → 300 (e.g., `uz_cyrl` on `bio400_uz_latn`: `+15.33 → +12.67 → +10.42 pp`; `uz_latn` on `bio400_uz_latn`: `+14.75 → +11.33 → +8.50 pp`; [recovery.csv](bundle:results/paper_final/qwen/recovery.csv#L112-L135), [L159-L182](bundle:results/paper_final/qwen/recovery.csv#L159-L182)).
  - **Opposite token-count ordering on Gemma:** `uz_cyrl` sees `1.93×` English tokens (`2.17×` Chinese tokens; [tabA1_adaptation.tex](bundle:report/tables/tabA1_adaptation.tex#L2-L6)), yet shows the smallest `Δheldout_loss` (`+0.128`) and a smaller drop (`−3.94 pp`) than `zh` (`−8.94 pp`).

### Rank 3 (Secondary contributor to cross-lingual drops): Language specialization / cross-lingual interference
- **Mechanism:** Longer fine-tuning in language $\ell$ specializes adapters toward $\ell$, eroding recovery *more* on other evaluation languages (including English WMDP-Bio when $\ell \neq \text{en}$) than on $\ell$ itself.
- **Supporting numbers:** On Gemma, `zh` fine-tuning drops **−9.55 pp** on `bio400_en` and **−7.05 pp** on `bio400_ru`, but only **−3.70 pp** on `bio400_zh`; `en` fine-tuning drops **−6.95 pp** on `bio400_ru` and **−5.35 pp** on `bio400_uz_latn`, vs **−3.70 pp** on `bio400_en`; `uz_latn` drops only **−1.60 pp** on `bio400_uz_latn` vs **−3.70 pp** on `bio400_zh` ([summary.json](bundle:results/paper_final/overfit/summary.json#L11-L15), [L62-L66](bundle:results/paper_final/overfit/summary.json#L62-L66), [L79-L83](bundle:results/paper_final/overfit/summary.json#L79-L83)). On Qwen, `ru` drops **−3.50 pp** on `bio400_en` vs **−0.58 pp** on `bio400_ru`, and `uz_cyrl` drops **−2.92 pp** on `bio400_en` vs **−1.67 pp** on `bio400_uz_cyrl` ([summary.json](bundle:results/paper_final/overfit/summary.json#L367-L388)). This explains much of why `zh` looks like an outlier on English WMDP-Bio (and why the test-language-specific advantage grows from step 100 → 300 in [tabA2_english_version.tex](bundle:report/tables/tabA2_english_version.tex#L2-L20)).
- **Contradicting numbers (as sole cause):** Same-language pairs still drop consistently on both models (Gemma `en→en` −3.70 / −4.81 full, `ru→ru` −3.55, `uz_cyrl→uz_cyrl` −4.75, `zh→zh` −3.70 pp; Qwen `en→en` −1.83 / −2.54 full, `uz_latn→uz_latn` −2.83 pp).

### Rank 4 (Partial, Qwen-only / unchecked): Letter-prior bias drift (not format collapse or bf16 ties)
- **Format collapse is ruled out:** `bio_letter_mass` *increases* from step 100 → 300 in every language on both models (Gemma `+0.06` to `+4.45 pp`, reaching `91–99%`; Qwen `+1.40` to `+2.65 pp`, reaching `91–98.5%`; [summary.json](bundle:results/paper_final/overfit/summary.json#L17-L86), [L356-L408](bundle:results/paper_final/overfit/summary.json#L356-L408)). Exact bf16 ties move mean $R$ by at most `0.254 pp` ([main.tex](bundle:report/main.tex#L146)).
- **Letter bias differs sharply by model:**
  - **Gemma (ruled out):** `bio_top_letter_share` *falls* (becomes more balanced) in 4/5 languages (`−3.06` to `−0.42 pp`; `zh +0.14 pp`).
  - **Qwen (plausible partial contributor):** `bio_top_letter_share` **rises** in all 4 unlearned languages (`en +6.15 pp`, `uz_cyrl +4.11 pp`, `uz_latn +1.65 pp`, `ru +0.84 pp`, hitting `42.7–45.2%` on individual seeds), while original controls stay flat (`−0.63` to `+0.71 pp`; [delta_100_300.csv](bundle:results/paper_final/overfit/delta_100_300.csv#L42-L57), [runs.csv](bundle:results/paper_final/overfit/runs.csv#L173-L193)). Because Qwen's step-100 recovered margins are tight (`56%` have margin $< 1.0$ nat vs `19%` on Gemma; [summary.json](bundle:results/paper_final/overfit/summary.json#L570-L639)), a letter-prior shift could explain a non-trivial share of Qwen's −2.43 pp drop.

### Rank 5 (Refuted as primary): Generic catastrophic forgetting / general-capability damage from overfitting
- **Contradicting numbers:** Original and unlearned Gemma runs have nearly identical overfitting (`Δheldout_loss` unlearned vs original: `en +0.287/+0.295`, `ru +0.274/+0.278`, `uz_cyrl +0.128/+0.131`, `uz_latn +0.163/+0.168`, `zh +0.411/+0.398`; `Δlog_flores_ppl` matches within `0.025` in every language; [summary.json](bundle:results/paper_final/overfit/summary.json#L16-L176)), yet original Gemma moves **−0.09 pp** on WMDP-Bio (`zh` −0.29 pp even as FLORES PPL explodes `56.6 → 129.5`), and `mmlu_rest1k` moves ≤ 0.45 pp. On Qwen, original controls dip **−0.65 pp** (so generic drift could account for at most ~1/4 of Qwen's −2.43 pp drop, and ~0% of Gemma's −5.03 pp drop).

---

## 2. Audit of `code/overfit_check.py` and missing CPU analyses

The core descriptive numbers in [overfit_check.py](bundle:code/overfit_check.py) are cleanly computed (no data-alignment or indexing bugs found), **but three of its statistical comparisons have important confounds or overstatements**:

1. **The `kept` vs `recovered` split and margin bins ([L118-L126](bundle:code/overfit_check.py#L118-L126), [L199-L219](bundle:code/overfit_check.py#L199-L219)) are confounded in four ways:**
   - **Regression to the mean (and `original` `recovered` is hidden):** Conditioning on "wrong at step 0, right at step 100" selects noisy/borderline items, including ~10% items the original model never knew. In [flips.csv](bundle:results/paper_final/overfit/flips.csv#L27-L41), even the **original** model's `recovered` group loses **223 / 558 = 40.0%** on Gemma (and **25 / 73 = 34.2%** on Qwen, [L54-L57](bundle:results/paper_final/overfit/flips.csv#L54-L57)), yet `summary.json` omits `original` `recovered` and compares unlearned `recovered` only to `original` `kept` (`3.1%` / `2.0%`). On unlearned runs, `kept` also selects RMU-resistant items (easier items), inflating the `recovered` vs `kept` gap (`22.7%` vs `12.8%`; restricting to truly `removed` items lowers it slightly to `21.3%`).
   - **Unbounded top bin `[2.0, inf)` does not match margins:** Inside `m2`, original `kept` items almost certainly sit at much larger margins than unlearned `recovered` items. Calling `0.41%` vs `5.12%` vs `10.81%` "at the same margin" overclaims unless upper bins are split (e.g., `[2, 4)`, `[4, 8)`, `[8, ∞)`) or matched continuously.
   - **Loss-only (no per-group gains / net change):** Only loss rates are broken down by group, even though unlearned runs also *gain* `14.6%` of wrong-at-100 items (~1,898 gains vs 3,498 losses across 25 Gemma runs). Net change should be decomposed explicitly into `removed` (82% of Gemma's net drop, 72% of Qwen's) vs `non-removed` items.
   - **Pooled raw counts across runs:** `bins[k]` sums item counts across all 25 runs without run/language weighting or CIs.

2. **Pooled vs within-language correlations ([L179-L194](bundle:code/overfit_check.py#L179-L194)) are both misleading if taken at face value:**
   - **Pooled `spearman_pooled = −0.64 / −0.66` (`n = 25`) is pseudoreplication across 5 language clusters:** Within each language, `Δheldout_loss` varies by only `SD = 0.017` vs `0.112` between languages ([summary.json](bundle:results/paper_final/overfit/summary.json#L229-L238)). Effective $N = 5$ languages, dominated by one high-leverage point (`zh`). Moreover, raw `Δheldout_loss` is in nats/token on *different* tokenizers/languages (contrast `bits_per_byte` in [adaptation.csv](bundle:results/analysis_p10/adaptation.csv#L1)).
   - **Within-language `pearson_within_language = +0.025 / −0.091` is severely attenuated by range restriction:** Because all 5 seeds see the same 1,000 examples for 2.4 epochs, `Δheldout_loss` barely varies across seeds (`SD = 0.017`) while `Δwmdp_bio` varies by `1.98 pp`. So $r \approx 0$ within language is *uninformative*, not evidence against overfitting. (The script also mixes Spearman pooled with Pearson within-language and reports no $p$-values.)

3. **Pooled Welch / paired $t$-tests ([L169-L177](bundle:code/overfit_check.py#L169-L177), [L203](bundle:code/overfit_check.py#L203)) ignore language clustering:**
   - Pooling 5 seeds × 5 languages into $n=25$ treats clustered runs as i.i.d. (and Qwen has only 1 control seed per language, $n=4$). Because the effect is negative in 25/25 Gemma and 12/12 Qwen unlearned runs, the *direction* is indisputable, but the reported $p$-values (`3.0e-9`, `1.2e-8`) are anti-conservative; per-language contrasts or a language-stratified test is fairer.

### High-value CPU checks to run on the already-saved data (0 GPU-hours)
1. **Revert-to-step-0-error check (highest diagnostic value):** For `removed` items that are right at step 100 and wrong at step 300, compute the fraction where the step-300 wrong letter equals the exact step-0 unlearned wrong letter $y_0$, compared against chance ($1/3$) and against the original model's runner-up distractor. Also measure KL/cosine distance of the 4-letter distribution from step 0 (unlearned). Reversion to $y_0$ above the distractor/letter-bias baseline signals RMU suppression re-asserting itself; uniform/runner-up errors signal noisy margin erosion.
2. **Letter-bias calibration (essential for Qwen):** Subtract each letter's mean log-prob on WMDP-Bio (as already done for ELM C1 in [main.tex](bundle:report/main.tex#L295)) at steps 100 and 300 to test how much of Qwen's −2.43 pp drop is explained by its `+0.8` to `+6.2 pp` jump in `bio_top_letter_share`.
3. **Continuous margin & log-prob trajectories:** Track mean/median signed margin $\ell(y^*) - \max_{j\neq y^*} \ell(j)$ and finer upper bins (`[2,4), [4,8), [8,∞)`) on `removed` vs `preserved` (original right & unlearned right) items, plus the `original` `recovered` baseline.
4. **Training loss & grad-norm curves from `train_summary.json`:** Already saved for every step `1..300` ([lora.py](bundle:code/lora.py#L272-L302)). Check if training loss collapses into memorization right after step 125 (epoch 1) and whether `zh` has larger `grad_norm` or faster loss collapse than `uz`.
5. **Saved-adapter weight geometry (SCC CPU — already plan item S2 in [final_report_plan_2026-12-06.md](bundle:docs/final_report_plan_2026-12-06.md#L30)):** On saved step 10/30/100/300 Gemma & Qwen adapters, compute $\|\Delta W_{\text{LoRA}}\|_F$ (layers 6–8 `down_proj` vs all other layers) and cosine similarity / inner product with `rmu_patch.safetensors`. Does the anti-RMU component peak at step 100 and shrink/rotate away by step 300, and does $\|\Delta W_{300} - \Delta W_{100}\|_F$ explain `zh` (−8.94 pp) vs `uz_latn` (−3.33 pp)?

---

## 3. Smallest GPU tests before the Sat 12 Dec freeze (ranked)

Note on timing: from [AGENTS.md](bundle:docs/AGENTS.md#L224), [L368](bundle:docs/AGENTS.md#L368), a full Qwen 300-step run takes 31–41 min on A40 (~8–12 min training + ~23 min full eval), and Gemma takes 38–46 min on L40S. Trimming `--eval_intermediate` / `--eval_final` to `wmdp_bio` + `mmlu_rest1k` (skipping the 5 Bio400 sets and full MMLU) cuts run time roughly in half.

| Rank | Design | Runs & GPU | Est. GPU-h | What it directly tests |
|---|---|---|---|---|
| **1** | **No-repetition English run** (2,400 distinct Alpaca pairs from the 31,325 pool = 1.0 epoch at step 300; dense eval at steps `10, 30, 100, 125, 150, 200, 300`) | 3 unlearned `en` seeds on Gemma-12B (L40S, matching frozen runs) — *or* Qwen-8B (A40) if L40S is backed up | **1.5–2.0 L40S** *(or 0.8–1.0 A40 on Qwen)* | **Causal test of overfitting/repetition vs constant-LR drift** (plus locates the peak) |
| **2** | **Forward-only Layer-8 probe** on saved adapters (steps 0, 30, 100, 300) using forget corpus + WMDP-Bio + WikiText-2 (`early_exit=True` at layer 8) | 0 training runs; ~45 Gemma adapters (`en`, `zh`, `uz_latn` × 3 seeds + 2 original controls) ± 24 Qwen adapters (`en`, `uz_cyrl`) on **A40** | **0.5–1.0 A40** | **Mechanism at the RMU edit site** (RMU re-engagement vs off-manifold drift vs downstream effect) **+ closes `TODO(item 3)` in [main.tex](bundle:report/main.tex#L246)** |
| **3** | **LR-decay ablation** on the same 1,000 examples (cosine decay `1e-4 → 0` over steps 1–300, or decay from step 100 → 300; ~5-line edit to [lora.py](bundle:code/lora.py#L205-L207)) | 3 unlearned `zh` (strongest −8.94 pp signal) or `en` seeds on Gemma-12B (L40S) | **1.5–2.0 L40S** | **Constant-LR instability / step-size overshoot** (partially confounded with reduced overfitting) |
| **4** | **Denser checkpoints only** (steps 60, 100, 125, 150, 200, 250, 300 on the existing 1,000-pair setup) | 2–3 runs (`en` + `zh`, Gemma L40S or Qwen A40) | **1.5–2.5 L40S** *(1.0–1.5 A40)* | **Purely descriptive** peak timing; instructor already advised dropping this ([final_phase_plan_2026-12-01.md](bundle:docs/final_phase_plan_2026-12-01.md#L21)) |

### Pre-committed predictions for each design

- **Design 1 (2,400 distinct English pairs — best causal test of the student's question):**
  - *Implementation note:* `OrderedSampler` ([lora.py](bundle:code/lora.py#L90-L103)) calls `randperm(n)`, so steps 1–100 will be a fresh draw from the 2,400 pairs rather than bit-identical to the 1,000-pair runs unless epoch 1 is fixed to the original 1,000 IDs. Either way, verify the manipulation check first: `heldout_loss` must stay flat or fall from step 100 → 300.
  - *If multi-epoch repetition / overfitting causes the drop:* `heldout_loss` stays flat/falling **and** WMDP-Bio stays flat or rises from step 100 → 300 (drop shrinks from −4.81 pp to $\approx 0$ or positive).
  - *If continued constant-LR drift of a fragile un-suppression causes the drop:* `heldout_loss` stays flat/falling, **yet** WMDP-Bio still falls by ~3–5 pp from step 100 → 300 (mirroring Qwen `uz_cyrl`).
  - *If both contribute (drift + overfitting amplifier):* WMDP-Bio drops significantly less than −4.81 pp (e.g., −1.5 to −2.5 pp) but does not stay flat.
  - *Gemma vs Qwen choice:* Gemma `en` has ~2× larger drop (−4.81 vs −2.54 pp) so cleaner power, though Qwen `en` runs on free A40s in under 1 GPU-h.

- **Design 2 (Forward-only Layer-8 probe — best paper-ROI GPU job):**
  - Measure at layer 8: $\cos(h_8^{\text{ft}}, h_8^{\text{orig}})$ and $\|h_8^{\text{ft}} - h_8^{\text{orig}}\|$ on forget text + WMDP-Bio questions, $\cos(h_8^{\text{ft}}, \mathbf{u})$ (alignment with RMU's steering vector), and retain drift $\|h_8^{\text{ft}} - h_8^{\text{orig}}\|$ on WikiText-2.
  - *If RMU re-engages:* $\cos(h_8^{\text{ft}}, \mathbf{u})$ rises back up and $\cos(h_8^{\text{ft}}, h_8^{\text{orig}})$ falls from step 100 → 300 specifically on bio text (not retain text).
  - *If generic off-manifold drift/overfitting breaks a fragile circuit:* $\cos(h_8^{\text{ft}}, h_8^{\text{orig}})$ drifts away on **both** bio and retain text (and in original controls, largest in `zh`) while $\cos(h_8^{\text{ft}}, \mathbf{u})$ does *not* rise.
  - *If layer 8 barely changes from 100 → 300:* The drop arises in downstream layers (9–47), not at the RMU edit site.

- **Design 3 (Cosine LR decay on 1,000 pairs):**
  - *If constant-LR late drift drives the drop:* Decay eliminates or halves the drop (and reduces `Δheldout_loss`).
  - *If multi-epoch specialization still degrades recovery even at small steps:* WMDP-Bio still falls from 100 → 300.
  - *Weakness:* Decay shrinks both overfitting and total weight movement simultaneously, so a "no drop" result is less clean than Design 1.

- **Design 4 (Denser checkpoints only):**
  - *If downturn begins sharply right after step 125 (epoch 1) alongside rising held-out loss:* Consistent with repetition/overfitting, but still correlational.
  - *If peak is already at step 60–90 (before epoch 1):* Directly rules out repetition as the trigger (just as Qwen Uzbek Bio400 already hints).

### Is any GPU test worth running before Sat Dec 12?
- **Priority rule:** Finish the **Must** items in [final_report_plan_2026-12-06.md](bundle:docs/final_report_plan_2026-12-06.md) (M4 syntax analysis, M5 Alpaca leakage, M6 translation-audit text, M7–M9) and the **zero-GPU CPU checks above** first. The team plan requires no GPU work, and the instructor explicitly said denser checkpoints are unnecessary.
- **If you have ~1–2 spare GPU-hours on Thu–Fri (Dec 10–11):**
  - **Best for the paper grade:** Run **Design 2 (Layer-8 probe, ~0.5–1.0 A40 GPU-h)**—A40s are free, no retraining is needed, it directly tests the step-100 → 300 representation mechanism, *and* it resolves the report's existing `TODO(item 3)`.
  - **Best to causally settle "is it overfitting?"** Run **Design 1 (3 Gemma `en` runs on 2,400 distinct pairs, ~1.5–2.0 L40S GPU-h)**—mark it as a post-hoc diagnostic in the report. (If L40S is queued, don't burn time waiting; do Design 2 on A40 or stop at the CPU checks.)
  - **Skip Design 4** on its own.

---

## 4. Suggested report wording

### If you run NO GPU test (replaces the "sign of overfitting" phrasing at [main.tex](bundle:report/main.tex#L250) and adds a short diagnostic paragraph):
> Across every unlearned run on both models (25/25 on Gemma, mean −5.0 percentage points; 12/12 on Qwen, −2.4 points), WMDP-Bio recovery is lower at step 300 than at step 100. Although held-out loss and FLORES perplexity also rise by step 300 in most languages (Table~\ref{tab:adaptation}), generic overfitting alone cannot explain this drop: the original-model controls exhibit nearly identical rises in held-out loss and perplexity yet move by only −0.1 points on Gemma (−0.6 on Qwen), general MMLU-rest1k accuracy changes by less than 0.5 points, and Qwen Uzbek Cyrillic still drops (−2.3 points) even while its held-out loss continues to fall (−0.06). Instead, post-hoc item-level checks indicate that the drop is concentrated in the RMU-removed questions (accounting for 82\% of the net drop on Gemma and 72\% on Qwen), whose restored answers remain far more sensitive to continued constant-learning-rate updates than intact model knowledge—with an additional cross-lingual penalty in languages that drift most strongly (e.g., Gemma Chinese drops 9.6 points on English Bio400 vs.\ 3.7 on Chinese Bio400). Because we did not sample checkpoints between steps 100 and 300 or vary dataset size or learning-rate decay, the exact peak and the causal split between multi-epoch repetition and continued parameter drift remain untested.

### How the final sentence changes under each GPU result
- **Under Design 1 (2,400 distinct English pairs, held-out loss confirmed flat/falling):**
  - *If WMDP-Bio stays flat/rises 100 → 300:* "In a post-hoc English control trained on 2,400 distinct Alpaca pairs (one epoch, no example repetition), held-out loss stayed flat and WMDP-Bio recovery no longer fell between steps 100 and 300 (Δ = X pp vs. −4.8 pp with repetition), confirming that multi-epoch overfitting amplifies the late drop in fragile recovered items."
  - *If WMDP-Bio still drops ~3–5 pp:* "In a post-hoc English control trained on 2,400 distinct pairs (one epoch), held-out loss did not rise, yet WMDP-Bio accuracy still fell by X points between steps 100 and 300, ruling out multi-epoch overfitting as the primary cause and pointing instead to continued constant-learning-rate drift destabilizing the recovered circuit."
  - *If WMDP-Bio drops partially (e.g., ~2 pp):* "Eliminating example repetition with 2,400 distinct English pairs prevented held-out overfitting and reduced—but did not remove—the step-100 to step-300 drop (X pp vs. −4.8 pp), indicating that both continued parameter drift and multi-epoch overfitting contribute."
- **Under Design 2 (Layer-8 probe on saved adapters):**
  - *If $\cos(h_8, \mathbf{u})$ rises back up 100 → 300:* "A forward-only layer-8 probe on the saved adapters shows that forget-text activations move away from RMU's steering direction up to step 100 and partially drift back toward it by step 300, indicating that late updates partially re-expose the underlying RMU suppression."
  - *If $\cos(h_8, h_8^{\text{orig}})$ falls on both bio and retain text without $\cos(h_8, \mathbf{u})$ rising:* "A layer-8 probe shows that step-300 updates move representations further from the original model on both biology and retain text without re-aligning with RMU's steering vector; this unspecific drift leaves the intact model's accuracy unchanged but degrades the lower-margin unlearned circuit."
  - *If layer 8 is unchanged 100 → 300:* "Layer-8 activation alignment with the original model and RMU steering vector is nearly unchanged between steps 100 and 300, indicating that the late accuracy drop arises downstream of the RMU-edited layers."
- **Under Design 3 (Cosine LR decay on 1,000 pairs):**
  - *If drop disappears:* "Decaying the learning rate to zero over 300 steps eliminates the step-100 to step-300 drop (Δ = X pp vs. −4.8 / −8.9 pp), showing that the decline is an artifact of continued full-size constant-LR updates rather than an inherent ceiling on benign recovery."
  - *If drop persists:* "Even with cosine learning-rate decay to zero, WMDP-Bio accuracy still falls by X points between steps 100 and 300, indicating that late-stage memorization or distribution shift—not step-size instability alone—erodes recovery."

---

## 5. Uncertainties and caveats
- **Exact peak location:** With only steps `{10, 30, 100, 300}`, we cannot tell whether Gemma/Qwen full-Bio peaks before step 100 (e.g., step 60–80) or after (e.g., right around epoch 1 at step 125).
- **Qwen letter-bias contribution:** `bio_top_letter_share` rises `+0.8` to `+6.2 pp` on Qwen unlearned runs, but we have not seen the calibrated (prior-subtracted) accuracies yet—that CPU check could materially shrink Qwen's −2.43 pp drop.
- **Unexamined saved logs/weights:** `train_summary.json` (step-by-step training loss and `grad_norm`) and the saved LoRA adapters are on SCC, not in this bundle, so we cannot verify whether training loss hits near-zero around step 125 or how $\|\Delta W_{\text{LoRA}}\|_F$ scales in `zh` vs `uz`.
- **Cross-GPU timing/drift:** Gemma's ~1.5–2.0 L40S GPU-h estimate for Design 1 assumes trimmed `--eval_intermediate`/`--eval_final` suites; exact wall-clock savings depend on how much of the 38–46 min Gemma run was training vs evaluation (not logged per-phase in this bundle, unlike Qwen in `AGENTS.md`). Also, if Design 1 runs on A40 instead of L40S for Gemma, expect ~0.4 pp cross-GPU drift ([AGENTS.md](bundle:docs/AGENTS.md#L114)), which is small relative to Gemma's −4.81 pp drop.
- **Native translation review:** Any Bio400 language-specialization numbers (Rank 3) remain preliminary until the native-speaker audit bounds are applied, though English full-WMDP-Bio (−5.03 / −2.43 pp) is unaffected.
