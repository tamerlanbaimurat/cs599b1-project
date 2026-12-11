# Gemini 4 Neon High: second opinion on item 4, "Does syntactic similarity predict recovery?" (2026-12-09)

Read-only `agy` run (model `gemini-4-neon-high`, plan mode, file tools only, no shell), 2026-12-09 16:05–16:11 ET, on a
scrubbed bundle of 56 files: the item 4 protocol, the similarity and statistics code, all of `results/item4/`, the
recovery CSVs it reads, the Qwen recovery and tests, the report source, PDF, tables, figures and rendered pages 8, 9, 11
and 12. No `data/` or `runs/`, no names, no SCC paths. Student request: "send all the results to agy gemini neon high
please and get its take on all this". Brief and file list: [advice_2026-12-09b_brief/](advice_2026-12-09b_brief/BRIEF.md).
Links in Gemini's report below were rewritten to repo paths.

## Claude's check (2026-12-09 16:13 ET)

Every claim below was rechecked against the repo CSVs. **Update 16:51:** the student approved the fixes; all items under "Confirmed" are applied (protocol §7 amendment, `results/item4/uzbek_cross_gain.csv`, tied ρ in `column_ranks.csv`, report §8, Table 6 caption, appendix D). The "not adopted" items were not acted on.

**Confirmed. These need a fix in the text:**
- **Step 10 slip.** §8 says Russian "recovers most at every step". At step 10 Uzbek Cyrillic is highest (R +0.88) and
  Russian is third (−0.80) (`results/analysis_p10/headline_full_bio.csv`). The claim holds at steps 30, 100 and 300 only.
- **Rank near-tie.** For Gemma, romanised step 300, S(uz_cyrl) = 0.185170 and S(uz_latn) = 0.185154, a difference of
  1.6e−5 that is transliteration noise. Spearman's ρ is 0.60 as computed, 0.72 if the two are tied and 0.80 if they are
  swapped. So with a tie it crosses the protocol's 0.7 "consistent" line, and "at most 0.6 for the other two measures"
  needs this qualifier. On Qwen the romanised ρ is 0.80 as computed, 0.95 tied and 1.00 swapped.
- **The k = −4.88 row is an extrapolation.** On the Uzbek Latin set, raw characters give a denominator of only 0.027,
  because English and Uzbek Latin share an alphabet. The resulting prediction (−35.1 points) would be rejected even if
  the cross-script gain were 0. The other three rejected rows have |k| ≤ 0.21 and predict −1.5 to −0.3 points, so they
  are genuine tests. A monotone check needs no k. It uses only existing CSVs (`results/analysis_p10/language_vs_en_seedaware.csv`
  and `results/paper_final/dec2/welch_language_vs_en.csv`):
  - Cross-script minus English fine-tuning at step 300 is +5.55 points on both Uzbek sets.
  - Uncorrected p is 0.0086 / 0.0054 (redraw) and 0.0039 / 0.0033 (Welch).
  - With Holm over these 2 (post hoc), redraw 0.011 and Welch 0.007, so both tests reject.
  - In the paper's 96-comparison family they do not survive (Holm redraw 0.35–0.50, Welch 0.20–0.22).
- **The romanised row is close to the existing Uzbek-script test.** On the Uzbek Latin set, D(romanised) = −1.65 with
  Welch p 0.290. ft uz_latn − ft uz_cyrl = +1.65 with Welch p 0.291 (`results/paper_final/dec2/uzbek_script.csv`).
  Protocol §4c says "not rejected" is weak evidence, and the report drops that caveat. The interval [−5.3, 1.7] allows
  cross-script fine-tuning to keep as little as 1.9 of the 7.2-point advantage. So "recovery follows the language … not
  its script" is too strong. What the data do support: a script change removes almost all overlap but not the advantage
  over English.
- **Protocol items not in the report:**
  - §4c observed ratio A_cross/A_same at step 300: 0.77 [0.30, 1.43] (Uzbek Latin set) and 1.09 [0.50, 2.76] (Uzbek
    Cyrillic set).
  - §4e Qwen D, descriptive. At step 30, A_same is +5.75 / +6.17 and A_cross +6.33 / +6.75, and the raw and token D
    have uncorrected p 0.008–0.024, as on Gemma. At steps 100 and 300, A_same < 0.
  - §2 mean lengths, in characters: Alpaca en 349, ru 364, uz_latn 386, uz_cyrl 363, zh 102; questions en 376,
    ru 397, uz_latn 422, uz_cyrl 401, zh 113, full Bio 372.
- **Qwen sentence.** For Qwen, ρ = 0.8 meets the protocol's "consistent" rule, so the heading "do not support the
  account either" is too strong. Gemini's added point is correct:
  - Russian is less similar to the English questions than Uzbek Latin (characters 0.063 vs 0.185; Qwen tokens 0.0078
    vs 0.0098).
  - Yet Russian recovers 2.6 times as much at step 100 (19.7 vs 7.7).
- **Table 6 caption** does not state the Holm family. The section text does ("six cells at step 300").
- **`ratio_ci` quirk.** The observed-ratio interval is recomputed for each measure with a different RNG seed. As a result,
  one cell gets [0.50, 2.76], [0.52, 2.78] and [0.49, 2.67]. This is cosmetic: none of these values is in the report yet.
- **Step-100 script effect.** It is +2.95 to +5.0; only Uzbek Cyrillic training has an interval that excludes zero
  ([0.7, 9.2], uncorrected). The appendix sentence already says "at step 300", so this would be an optional clause.
- **No other number mismatch.** Gemini rechecked the six primary Holm values by hand, and they match.

**Partly right, or not adopted:**
- **zh–zh leverage.** The zh–zh residual is 0.128, against 0.020–0.029 for the other diagonal cells. That is real, but it
  does not drive the result: without it, r over the other 24 cells is 0.64 (0.70 with it).
- **Romanised off-diagonal r = 0.43.** Without the two Uzbek cross-script cells it falls to 0.23, so Gemini is right
  there. But without the zh row and column as well, it rises to 0.51 over 10 cells, so "driven by the zh off-diagonals"
  is not supported.
- **Forget-corpus similarity ("~2–3 min").** Not checked. The corpus has 24,453 long documents, so all-pairs Levenshtein
  would need chunking or sampling and a dated protocol amendment. This similarity also does not depend on the test set,
  so it cannot inform the decisive Uzbek test. It would add one more rank analysis and would predict uz_latn >
  uz_cyrl fine-tuning everywhere. The existing script test already covers that prediction:
  - Gemma full Bio, Latin − Cyrillic at step 300: +3.7, Holm 0.14 (Welch) / 0.07 (redraw).
  - Qwen: +0.1.
- **POS/dependency syntax and SVO vs SOV.** Speculation, not checked. Not adopted.
- **Character n-grams.** Plausible but untested; would need a rerun of the similarity job.

## Gemini's report (verbatim except link paths)

Overall, the Item 4 analysis is unusually disciplined for a course project: the protocol ([item4_protocol.md](../docs/item4_protocol.md)) was frozen before computing similarities, the code is clean and tested, and the generated numbers in the tables and figures match the CSVs. That said, there are **two substantive methodological vulnerabilities** (the $k = -4.88$ linear extrapolation on Latin Uzbek raw characters, and the near-tautological romanised row), **one surprising rank-correlation artifact** ($\rho = 0.6 \to 0.72/0.80$ from a $1.6\times 10^{-5}$ tie-break), **one minor factual slip** (step 10), and a few **protocol-to-report omissions**.

---

## 1. Validity of the decisive test ([item4_protocol.md](../docs/item4_protocol.md#L93-L113), [uzbek_cells.csv](../results/item4/uzbek_cells.csv))

### Is the $k / D$ construction sound?
- **What $D_m = 0$ assumes:** Writing $D_m = A_{\text{cross}} - k_m A_{\text{same}}$ assumes recovery is an **exact affine function** of similarity, $R(x, t) = \alpha_t + \beta_t S_m(x, t)$, across $x \in \{\text{en}, \text{same}, \text{cross}\}$ with no unmodelled confounders between English and Uzbek (token count differs by $1.76\times$–$1.93\times$, and general recovery differs by up to 4 pp on English questions).
- **Major vulnerability on `uz_latn` raw characters ($k = -4.88$):** On `bio400_uz_latn` ([similarity.csv](../results/item4/similarity/similarity.csv#L4-L22)), $S_{\text{same}} = 0.2129$, $S_{\text{en}} = 0.1858$, and $S_{\text{cross}} = 0.0532$. Because English and Uzbek Latin share the Latin alphabet, the denominator $S_{\text{same}} - S_{\text{en}} = 0.0272$ is tiny while the numerator is $-0.1326$, yielding $k = -4.88$ and a physically implausible prediction of **$k \cdot A_{\text{same}} = -35.1\text{ pp}$** below English.
  - Because $D = A_{\text{cross}} + 4.88 A_{\text{same}} = 5.55 + 35.15 = 40.70\text{ pp}$, **this row would still strongly reject $D = 0$ even if $A_{\text{cross}}$ had been literally $0\text{ pp}$** (cross-script gaining nothing over English)! So rejecting $D = 0$ on `uz_latn` raw characters mainly rejects an extreme linear extrapolation.
  - By contrast, the other three rejected rows at step 300 (`uz_latn` tokens: $k = -0.21$, pred $-1.5$; `uz_cyrl` raw: $k = -0.06$, pred $-0.3$; `uz_cyrl` tokens: $k = -0.07$, pred $-0.4$) do **not** suffer from this blow-up and genuinely test whether cross-script recovery stays near or below English.
  - **Fix:** A much cleaner companion test is the weaker **monotone** null $H_0: A_{\text{cross}} \le 0$ (no linearity assumption, no $k$ blow-up). Whenever $S_{\text{cross}} \le S_{\text{en}}$, any monotone similarity model predicts $A_{\text{cross}} \le 0$, yet observed $A_{\text{cross}} = +5.55\text{ pp}$ on both sets (see §6, Rank 2).

### Is treating $k$ as fixed acceptable?
- **For Welch's test:** Exact—Welch conditions on the fixed 400 questions and 1,000 training examples, so $S_m$ and $k_m$ are deterministic constants of the design.
- **For the redraw bootstrap:** Strictly a simplification, since resampling the 400 questions changes the question set $t$ and therefore $k_m$. Practically, each $S_m$ averages $1{,}000 \times 400$ paired comparisons (`pair_sd` $\le 0.045$), so the question-level SE of $S_m$ is small ($\lesssim 0.002$, smaller still for paired differences). For the three rows with $k \in [-0.21, -0.06]$, $k$-uncertainty is negligible. For `uz_latn` raw ($k = -4.88$, denominator $0.027$), $k$-uncertainty would modestly widen the CI of $D$, though $k$ could never approach $+0.77$ to flip the verdict.

### Is the romanised "fit" informative or nearly tautological?
- **Nearly tautological as a "syntactic similarity" model, informative only as a restatement of script invariance.**
- From [roundtrip.json](../results/item4/similarity/roundtrip.json), romanising `uz_cyrl` nearly inverts [uz_translit.py](../src/xlu/data/uz_translit.py) (99.9% mean item similarity on Alpaca, 88.9% exact match), forcing $k_{\text{norm}} = 1.0007$ and $0.9991$ by construction.
- Testing $D_{\text{norm}} = 0$ is therefore **algebraically identical** to testing $R(\text{uz\_latn}, t) = R(\text{uz\_cyrl}, t)$—the exact null result already in [uzbek_script.csv](../results/paper_final/dec2/uzbek_script.csv#L9-L13) (`uz_latn` step 300: $+1.65$ pp, Welch $p = 0.291$; `uzbek_cells.csv` norm: $-1.65$ pp, Welch $p = 0.290$).
- Moreover, the protocol itself notes that `"not rejected"` with 5 seeds and 400 questions is **weak evidence** (the 95% CI on `uz_latn` is $[-5.3, +1.7]$ pp, consistent with cross-script losing most of the $+7.2$ pp advantage). The report drops that caveat and over-reads non-rejection as *"recovery follows the language of the benign data, not its script or surface form"*.

### Is it fair to Yoon et al. (2026)?
- Mostly fair as an explicitly labelled **extrapolation**, with two caveats:
  1. **Test questions vs. forget corpus:** Yoon et al. ([literature_yoon_entry.md](../docs/literature.md)) measured similarity to the **forget corpus** (here: English biology prose), not to translated MCQ test questions. Comparing to translated test questions actually gives the similarity account a *more* charitable shot at explaining the matched-language advantage (English forget-corpus similarity predicts zero matched-language advantage on translated sets, and predicts English $>$ Uzbek Latin $>$ Russian $>$ Uzbek Cyrillic $>$ Chinese on every set). Still, measuring similarity to the actual English forget corpus on SCC is cheap and directly tests Yoon's original quantity (see §6, Rank 1).
  2. **Whole-example Levenshtein = alphabet similarity, not syntax:** Over two unrelated ~380-character Latin strings, normalized Levenshtein hits a high random-LCS floor (~0.185–0.214), which is why `en` vs `uz_latn` scores `0.186` against `uz_latn` vs `uz_latn`'s `0.213`. Across scripts, character/token Levenshtein measures **orthography**, not syntax. True syntactic similarity (e.g., universal POS or dependency structure) is script-invariant ($k = 1$ between Uzbek scripts).

### Would alternative similarity definitions plausibly change the conclusion?
| Alternative | Likely effect on Uzbek decisive test (c) | Likely effect on full-Bio ranks (a) & residuals (b) |
|---|---|---|
| **Sentence-level mean** (closer to Yoon et al.) | **No change to conclusion.** Cyrillic vs. Latin sentences still share almost no characters or BPE tokens ($k \le 0$). | Small shifts possible (especially `zh`), but Russian (Cyrillic) still ranks below English & Uzbek Latin in raw chars while recovering most on Gemma. |
| **Max or top-$k$ over pairs** | **No change.** [uz_translit.py](../src/xlu/data/uz_translit.py) converts *all* ASCII Latin letters (including loanwords/acronyms) to Cyrillic in `uz_cyrl`, so cross-script max similarity stays far below same-script ($k \ll 1$). | Could shift `ru`/`zh` ranks if a few untranslated English tokens/formulas appear in NLLB outputs, though `en` remains #1. |
| **Length-matched pairs** | **No change.** `en`, `ru`, `uz_latn`, `uz_cyrl` already have similar character lengths (349–422); in Gemma tokens, `en` (73) still beats `uz_latn` (136) against `uz_cyrl` (161) despite worse length mismatch. | **Would noticeably move `zh`** (102 chars vs. 376 in English caps `raw`/`norm` similarity) and reduce the `zh -> zh` residual outlier in Fig. 5. |
| **Character 3-/4-grams** | **Strengthens the conclusion.** Eliminates the 0.185 single-character LCS floor, dropping `en` vs `uz_latn` near 0 and moving `uz_latn` $k$ from the absurd $-4.88$ to a clean $\approx 0$. | Cleaner diagonal contrast in (b); Russian still trails `en` and `uz_latn` on full Bio. |
| **POS-tag / dependency syntax** | **Would change the prediction** to $k = 1$ (same syntax across scripts), matching Uzbek script invariance—and on Qwen3-8B, SVO (`en`, `ru`) $>$ SOV (`uz`) aligns with recovery! (Not on Gemma, where `uz_latn` $\approx$ `en`.) | Would separate genuine syntax from script. |

---

## 2. Statistics ([item4_stats.py](../scripts/paper/item4_stats.py), [phase10_stats.py](../src/xlu/eval/phase10_stats.py))

- **`contrast_bootstrap` ([item4_stats.py](../scripts/paper/item4_stats.py#L56-L83)):**
  - Contrast weights `[1.0, -k, k - 1.0]` for `[cross, same, en]` are algebraically exact (unlearned baseline cancels).
  - Resampling seeds independently across languages ignores the shared per-seed example order ([main.tex](final_report/main.tex#L103)); this matches the rest of the paper and is conservative if seed effects correlate positively across languages.
  - Resampling $m = 5$ (or $3$) seeds with replacement understates seed variance by $(m-1)/m$, which is appropriately backstopped by Welch's test.
- **`welch_contrast` ([item4_stats.py](../scripts/paper/item4_stats.py#L86-L96)):**
  - The Welch–Satterthwaite SE and degrees-of-freedom formula $\text{df} = (\sum v_i)^2 / \sum (v_i^2 / (n_i - 1))$ with $v_i = c_i^2 s_i^2 / n_i$ is exact for independent per-seed samples. Note `welch_df` drops to `4.16` on `uz_cyrl` step 300 (near the minimum of 4), where normality of 5 seed means is a strong assumption—though bootstrap and Welch agree closely there (`p = 0.0030` vs. `0.0033`).
- **Holm families ([item4_stats.py](../scripts/paper/item4_stats.py#L193-L201)):**
  - Verified all 6 primary Holm $p$-values by hand against [uzbek_cells.csv](../results/item4/uzbek_cells.csv#L14-L19)—every digit matches.
  - Conditioning Holm on `k.notna()` is statistically valid because $k$ depends only on the similarity matrix (independent of recovery $R$). In practice, $k$ is defined in all 6/6 primary and 12/12 secondary rows anyway.
- **"Both tests must reject" rule:** Valid intersection-union control of FWER ($\le 0.05$). Note that it makes `"not rejected"` slightly easier to obtain (reinforcing that non-rejection of `norm` is not proof of $D = 0$), and at step 100 `uz_latn`, Welch strongly rejects raw/tokens ($p_H = 0.005$–$0.013$) while bootstrap does not ($p_H = 0.290$) due to question variance.
- **Observed-ratio intervals (`ratio_ci_low` / `ratio_ci_high`):**
  - **Bug/statistical issue:** When $A_{\text{same}}$ is near or below zero (Gemma step 100 `uz_latn`; Qwen steps 100 & 300), the bootstrap ratio $A_{\text{cross}}^{(b)} / A_{\text{same}}^{(b)}$ crosses a zero denominator and explodes (e.g., `[-6.0, +8.3]` on Qwen step 300), making percentile intervals invalid (Fieller's problem).
  - **Minor code quirk:** The ratio does not depend on measure $m$, yet is recomputed inside the measure loop with a different RNG seed, producing slightly different intervals per measure for the same cell (e.g., `[0.50, 2.76]` vs. `[0.49, 2.67]` on Gemma step 300 `uz_cyrl`).
- **Silent departures from [item4_protocol.md](../docs/item4_protocol.md):**
  1. **§4(c)** promised to show the observed ratio $A_{\text{cross}}/A_{\text{same}}$ with its bootstrap interval—computed in [uzbek_cells.csv](../results/item4/uzbek_cells.csv), omitted from the report.
  2. **§4(e)** promised to report Qwen's descriptive Uzbek $D$ values (and write `qwen.csv`)—folded into `uzbek_cells.csv` (with meaningless ratio CIs at steps 100–300) and omitted from the report. Notably, Qwen **step 30** (where $A_{\text{same}} = +5.8, +6.2 > 0$) mirrors Gemma (`A_cross = +6.3, +6.8`, uncorrected $p = 0.008$–$0.024$ for raw/tokens), whereas at step 300 ($A_{\text{same}} < 0$), $k = -4.88$ times $A_{\text{same}} = -4.08$ flips sign to predict $+19.9\text{ pp}$!
  3. **§2** promised *"mean lengths are reported with every matrix"*—saved in [similarity.csv](../results/item4/similarity/similarity.csv), omitted from the report.
  4. **§4(a)** defined three-tier labels (`consistent` / `unclear` / `contradicted`)—computed in [column_ranks.csv](../results/item4/column_ranks.csv), not explicitly named in the text (notably hiding that Qwen steps 100–300 hit `"consistent"`).

---

## 3. Descriptive analyses (a), (b), (d)

- **(a) Column ranks ([column_ranks.csv](../results/item4/column_ranks.csv)):**
  - **Hidden tie-breaking artifact in Gemma `norm` step 300:** `S_uz_cyrl = 0.185170` beats `S_uz_latn = 0.185154` by **$0.000016$** (pure round-trip transliteration noise). That tiny flip drops Gemma `norm` step-300 Spearman $\rho$ from **$0.80$** (`consistent`)—or **$0.72$** if tied—down to **$0.60$** (`unclear`)! (Similarly, on Qwen steps 100–300, `norm` $\rho = 0.80$ becomes $0.95$ tied or $1.00$ flipped.) Reporting `"at most 0.6 for the other two measures"` without flagging this tie-break is misleading.
  - **Qwen sentence ([main.tex](final_report/main.tex#L404)):** The substantive critique is fair and actually **understated** for raw/tokens: not only does `uz_latn` score $3\times$ higher than `uz_cyrl` while recovering alike, but `ru` scores *below* `uz_latn` (`0.063` vs `0.185` chars; `0.0078` vs `0.0098` Qwen tokens) while recovering nearly $3\times$ as much (`19.7` vs `7.7` at step 100). However, placing Qwen's $\rho = 0.8$ (which met the protocol's `"consistent"` rule) under the heading *"The other comparisons do not support the account either"* without acknowledging the threshold or step 30 ($\rho = 0.4$–$0.6$) feels slightly defensive.
- **(b) Double-centred 5×5 residuals ([residual_corr.csv](../results/item4/residual_corr.csv), [residual_cells.csv](../results/item4/residual_cells.csv), [figA2_item4_residuals.png](final_report/figures/figA2_item4_residuals.png)):**
  - The report's reading is fair: `r_all25` mostly repeats the diagonal, and `r_offdiag20` collapses for `raw` ($-0.02$) and `tok_gemma` ($0.11$).
  - Two nuances worth noting: (1) in `norm`, the `r_all25 = 0.70` has a massive leverage outlier at `(zh, zh)` (`S_resid = +0.128`, $4$–$6\times$ larger than every other diagonal because `zh` is left unromanised); and (2) `norm`'s `r_offdiag20 = 0.43` is itself driven mainly by the two Uzbek cross-script cells (same finding as Table 6) plus the unromanised `zh` off-diagonals.
- **(d) Script effect ([script_effect.csv](../results/item4/script_effect.csv), Appendix D):**
  - Step 300 reading is fair. Two small omissions:
    1. At **step 100**, all four non-English languages score $+3.0$ to $+5.0\text{ pp}$ higher on Cyrillic than Latin relative to English—including `uz_cyrl` at $+5.0$ `[0.7, 9.2]` (uncorrected $p = 0.021$) and `uz_latn` at $+3.0$—which reflects a step-100 dip in English recovery on Cyrillic rather than a Cyrillic script match. Anchor the sentence in Appendix D explicitly to step 300 (or briefly note step 100).
    2. It looks puzzling that raw characters predict a *positive* Cyrillic effect for Chinese (`+0.123`) unless you explain why: it comes from subtracting English, which shares the Latin script with `uz_latn`.

---

## 4. Numbers audit

Checked every number in the abstract, §8 ([main.tex](final_report/main.tex#L362-L408)), Table 6 ([tabI_item4.tex](final_report/tables/tabI_item4.tex)), Discussion ([main.tex](final_report/main.tex#L411-L412)), Appendix D ([main.tex](final_report/main.tex#L593-L607)), and Figure 5 ([figA2_item4_residuals.png](final_report/figures/figA2_item4_residuals.png)) against the CSV/JSON outputs.

**All Table 6 cells, Figure 5 annotations, and CSV-derived values match their source files exactly.** Only three issues turned up:

| Location | Text | Source file & actual value | Issue |
|---|---|---|---|
| [main.tex](final_report/main.tex#L402) | `"Russian, the third, recovers most at every step"` | [headline_full_bio.csv](../results/analysis_p10/headline_full_bio.csv#L2-L6): at **step 10**, `uz_cyrl = +0.88 pp` is highest; `ru = -0.80 pp` is 3rd | **Mismatch** if "every step" includes step 10 (Table 2's first checkpoint). True only for steps 30, 100, 300. |
| [main.tex](final_report/main.tex#L402) | `"at most 0.6 for the other two measures"` | [column_ranks.csv](../results/item4/column_ranks.csv#L7): `norm` step 300 `S_uz_cyrl = 0.185170` vs `S_uz_latn = 0.185154` $\Rightarrow \rho = 0.6$ | Matches CSV, but fragile: tying those near-identical scores gives $\rho = 0.72$ (swapping gives $0.80$). |
| [main.tex](final_report/main.tex#L391) (Table 6 caption) | Omits Holm family size | [uzbek_cells.csv](../results/item4/uzbek_cells.csv#L14-L19): `holm_family_size = 6.0` | Omission (all other statistical table captions in the report state family size). |

*(Note: in Table 6, `5.6 - 7.2` displays as `$-$1.7` and `5.6 - (-0.4)` as `5.9`; both are exact pre-rounding: `5.55 - 7.2049 = -1.6549` and `5.55 - (-0.3614) = 5.9114`.)*

---

## 5. Wording: overclaims and exact replacement sentences

1. **Line 396 ([main.tex](final_report/main.tex#L396)) — "gains nothing over English" obscures the $-35.1$ extrapolation:**
   > Across scripts, characters and Gemma tokens score the other-script Uzbek training data lower than the English data against the Uzbek questions ($k$ from $-$4.88 to $-$0.06; Table~\ref{tab:item4}), so they predict zero or negative gain over English. On Uzbek Latin questions, raw characters predict an extreme loss ($-$35.1 points) because English and Uzbek Latin share the Latin alphabet, making the denominator small (0.213 vs.\ 0.186); the other three predictions lie near zero ($-$1.5 to $-$0.3 points).

2. **Line 399 ([main.tex](final_report/main.tex#L399)) — overclaims from a non-rejection & tautological romanisation:**
   > Because romanised Uzbek Cyrillic is in effect Uzbek Latin, this row only tests whether the two scripts differ; not rejecting equality with five seeds is weak evidence (the 95\% interval on Uzbek Latin runs from $-$5.3 to 1.7 points). Taken together, the Uzbek cells show that a script change removes almost all character and token overlap without removing the Uzbek recovery advantage.

3. **Line 402 ([main.tex](final_report/main.tex#L402)) — fixes step 10 and flags the `norm` tie-break:**
   > On full English WMDP-Bio at steps 30, 100 and 300, character similarity orders the training languages English (0.214), Uzbek Latin, Russian, Uzbek Cyrillic, Chinese (0.021), yet Russian (third) recovers most at all three steps. Spearman's $\rho$ over the five languages is $-$0.5, $-$0.1 and 0.6 for characters, and $-$0.1, 0.6 and 0.5 for Gemma tokens (five points, no test); for romanised text it is $-$0.4, 0.1 and 0.6 (0.72 at step 300 if the near-identical Uzbek scores are tied).

4. **Lines 401 & 404 ([main.tex](final_report/main.tex#L401-L404)) — fairer heading and Qwen sentence:**
   - Heading: `\paragraph{Other comparisons point the same way.}` (or `\paragraph{Rank and residual checks.}`)
   - Line 404:
   > On Qwen3-8B (four languages), $\rho$ is 0.4--0.6 at step 30 and 0.8 at steps 100 and 300 for all three measures (meeting our $\ge 0.7$ threshold) because both Uzbek versions recover least. Yet characters and Qwen tokens still clash with the magnitudes: Russian scores below Uzbek Latin (0.063 vs.\ 0.185 in characters) while recovering nearly three times as much, and Uzbek Latin scores three times higher than Uzbek Cyrillic (0.185 vs.\ 0.061) while the two recover alike (Section~\ref{sec:qwen}).

5. **Line 406 ([main.tex](final_report/main.tex#L406)) — soften "almost unchanged":**
   > So in our setting, character- and token-level similarity to the questions does not explain which benign data restore RMU-removed accuracy: a script change removes almost all surface overlap without removing the Uzbek recovery advantage.

6. **Abstract line 41 ([main.tex](final_report/main.tex#L41)) — optional tightening:**
   > Character and token similarity between the fine-tuning data and the questions did not predict recovery: Uzbek fine-tuning in one script still restored more than English fine-tuning on questions in the other script.

7. **Table 6 caption ([main.tex](final_report/main.tex#L391)):** Append `Holm correction is over these six rows, separately for each test.`

8. **Appendix D line 599 ([main.tex](final_report/main.tex#L599)) — anchor to step 300 and clarify Chinese:**
   > At step 300, the script of the Uzbek test questions makes no detectable difference for any training language: each language's advantage over English on Cyrillic minus its advantage on Latin questions lies between $-$1.7 and 0.5 points, and every 95\% interval includes zero, although raw characters predict a positive difference for Russian, Uzbek Cyrillic and Chinese (the last because English shares the Latin script with Uzbek Latin). At step 100 all four languages score 3.0--5.0 points higher on Cyrillic than on Latin relative to English, including Latin Uzbek (3.0 points), reflecting lower English recovery on Cyrillic at that checkpoint.

*(Discussion lines 411–412 are already well-scoped; optionally change "almost all overlap" to "almost all character and token overlap".)*

---

## 6. Small additions worth doing before Sat 12 Dec freeze (ranked by value)

1. **Direct similarity to the English WMDP-Bio forget corpus (SCC CPU job, ~2–3 min; outputs numbers only).**
   - *How:* Compute raw, romanised, Gemma-token, and Qwen-token normalized Levenshtein between the 1,000 Alpaca pairs per language and the RMU forget-corpus chunks inside an SCC CPU job (never writing text out).
   - *What it changes:* Directly tests Yoon et al.'s *actual* relearn-to-forget quantity on full WMDP-Bio (both Gemma and Qwen) instead of only test-question similarity, closing the biggest methodological gap to Yoon et al.
2. **Direct monotonicity test $H_0: A_{\text{cross}} \le 0$ for the two Uzbek cells (local CPU, ~10 s; mark as post-protocol robustness check).**
   - *How:* Run both redraw bootstrap and Welch on $A_{\text{cross}} = R(\text{cross}, t) - R(\text{en}, t)$ alone (Holm over the 2 Uzbek sets at step 300). We already know redraw two-sided $p = 0.0086$ (`uz_latn`) and $0.0054$ (`uz_cyrl`) from [matched_language.csv](../results/analysis_p10/matched_language.csv#L13-L20).
   - *What it changes:* Completely neutralizes the $k = -4.88$ linear-extrapolation critique on `uz_latn` raw characters—even dropping linearity altogether, both Uzbek cross-script advantages are strictly above English.
3. **Character 3- or 4-gram Jaccard/cosine similarity (and optionally sentence-level Levenshtein) on the Uzbek cells (SCC CPU, ~2 min).**
   - *How:* Add one `char_4gram` variant in [item4_similarity.py](../scripts/cluster/ext/item4_similarity.py).
   - *What it changes:* Eliminates the 0.185 Latin-alphabet LCS floor so `uz_latn` $k$ moves from $-4.88$ to $\approx 0$, confirming in one appendix sentence that rejection is not an artifact of whole-example Levenshtein.
4. **Add the promised protocol outputs to Appendix D (zero compute).**
   - *How:* Include a compact table of the `raw` (or all three) similarity matrices with mean lengths (promised in protocol §2), one sentence summarizing Qwen's descriptive Uzbek cells (promised in §4e: step 30 mirrors Gemma; steps 100–300 have $A_{\text{same}} < 0$), and the two step-300 observed ratios ($0.77$ `[0.30, 1.43]` and $1.09$ `[0.50, 2.76]`, promised in §4c).
   - *What it changes:* Full compliance with the signed-off protocol.
5. **Low priority: propagate question-level uncertainty in $k$ (needs per-question mean similarities saved from SCC).**
   - *What it changes:* Confirms treating $k$ as fixed does not change any verdict; skip if time is tight.

---

## 7. Uncertainties

- **Welch $p$-value for $A_{\text{cross}} = 0$ on `uz_latn` step 300:** `welch_matched.csv` is not in the bundle, so I cannot verify whether Welch rejects $A_{\text{cross}} = 0$ on `uz_latn` alone (on `uz_cyrl`, $k = -0.06$ gives Welch $p = 0.0033$, so it almost certainly rejects there).
- **Exact question-level SE of $k$:** [similarity.csv](../results/item4/similarity/similarity.csv) stores only cell means and overall `pair_sd`, not per-question marginals, so my SE estimate for $k$ ($\lesssim 0.002$ on $S_m$) is an upper bound rather than an exact calculation.
- **LoRA initialization across seeds:** [main.tex](final_report/main.tex#L103) notes shared example order per seed across languages, but the training script is not in the bundle, so I cannot verify whether LoRA weight initialization/dropout is also shared per seed.
- **Untranslated English tokens in NLLB outputs:** The translated JSONL texts are not in the bundle, so I cannot quantify how many Latin acronyms/formulas survive in `ru` or `zh` (which affects top-$k$/max similarity on those languages, though not `uz_cyrl` since [uz_translit.py](../src/xlu/data/uz_translit.py) transliterates all Latin letters).
- **Yoon et al. (2026) details:** Assessed solely from [literature_yoon_entry.md](../docs/literature.md), not the full paper.
