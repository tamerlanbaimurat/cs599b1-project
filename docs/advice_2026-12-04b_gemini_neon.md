# Gemini 4 Neon High: remove or rebrand the poster's "Peer review" box? (2026-12-04, ~18:00 ET)

Asked because the student wrote: "why are we showing the peer review part in the poster?" and "maybe we should just
remove it or rebrand it? ask gemini neon high as well please." Run with agy (read-only, plan mode, no shell) on the same
bundle as docs/advice_2026-12-04_gemini_neon.md plus the updated poster, a bottom-row crop, the example poster and that
review. Brief and file list: docs/advice_2026-12-04b_brief/. Links were rewritten to repository paths.

## Claude's check (before acting on it)

- The box was Claude's own addition to the Dec 3 draft; nothing in the requirements slide, the instructor's comments or
  the peer reviews asks for it. Four of its five items repeat cards 1, 3, 4, 6 and the translation-check footer: true.
- The 3-column bottom row (9.9 in / 1.15fr / 1fr) did not line up with the 2-column grid of cards 2–5: true.
- The tie number (0.254 pp) was the only item not shown elsewhere. Not moved to the footer: it needs context a visitor
  does not have; it stays in the report (main.tex) for reviewer grhs.

Applied (18:13 ET): Peer review panel and its CSS removed; `.bottom` is `1fr 1fr` like `.row2` (card 6 and "What to do"
are now 1,101 px wide each at 2304 px and line up with cards 2–5); fourth takeaway "Test **more than one model**.
Results can be different." (Gemini's "Results are not the same." made more exact) with a two-box icon. Every takeaway is
one line; page 1 of 1, scrollHeight 3456 at 2304 × 3456 px, fonts embedded.

---

### 1. Decision: **Remove and replace**

Remove the `"Peer review"` box and switch the bottom row to a 2-column grid (`Card 6` + `"What to do"`). From a **poster-session reader's** point of view, `"Peer review"` reads like an internal grading checklist rather than research—and challenging Claude's `"Robustness checks"` rebrand, the box still fails the content test: four of its five lines merely duplicate Cards ①, ③, ④, ⑥, and the `Translation check` footer right underneath it, while the one non-duplicate line (`Ties: R changes ≤ 0.254 pp`) is unexplained jargon without scoring context (and `"Robustness checks"` at 17 chars risks wrapping to 2 lines at `44pt` in a `6 in` panel, while `"robustness"` is not core ASD-STE100). From the **grader's** point of view, [poster_requirements_slide.png](peer_reviews_2026-11/poster_requirements_slide.png) asks for no peer-review box, and every substantive response from [transcription_and_response_plan.md](peer_reviews_2026-11.md) is already front-and-center where it belongs (per-language panels in ①, Welch + English-version control + `PRELIMINARY`/`†` in ③, equal tokens in ④, second model Qwen3-8B in ⑥, native check in the footer). Removing the box also fixes a real layout defect visible in [poster_100dpi.png](poster/poster_100dpi.png): the current 3-column bottom row breaks the clean 2-column vertical center gutter of Cards 2–5 right above it.

---

### 2. Replacement Plan (Grid + Exact Text)

#### Grid change ([poster_template.html](poster/poster_template.html))
- Delete the third `<div class="panel side">` (`Peer review`, [poster_template.html](poster/poster_template.html)).
- Change `.bottom` to match `.row2` (`1fr 1fr`, same `0.16in` gap):
  ```css
  .bottom { display: grid; grid-template-columns: 1fr 1fr; gap: 0.16in; flex: 1; }
  ```
- **Visual effect:** Card 6 ([qwen_panel.html](poster/qwen_panel.html)) widens from `9.9 in` to `11.47 in` (aligning flush with Cards 2 & 4 and giving its tight bullets breathing room, with no text edits needed). `"What to do"` widens from `6.89 in` to `11.47 in` (aligning flush with Cards 3 & 5), so each takeaway fits on **1 line** instead of 2—leaving clean vertical room for a **4th takeaway** capturing the Qwen3-8B finding without increasing `.bottom` height.

#### Exact text for `"What to do"` ([poster_template.html](poster/poster_template.html))
Keep the 3 existing takeaways and add a 4th (with a matching `0.6 in` navy SVG icon, e.g., two stacked boxes/layers):
1. `Test unlearning in <b>user languages</b>, not only English.` *(52 chars)*
2. `Use <b>original-model controls</b>. <b>Compare domains</b>.` *(45 chars)*
3. `Compare languages at <b>equal token counts</b>.` *(40 chars)*
4. `Test <b>more than one model</b>. Results are not the same.` *(51 chars; ASD-STE100 clean; backed by `qwen_r100_uz_cyrl = +7.6` vs `gemma_r100_uzc = +22.2` in [numbers.json](poster/numbers.json))*

#### Optional 1-line preservation of the tie check (footer)
If you want the one non-redundant number from the old box visible for reviewer `grhs`, append this to the end of `footer .lim` ([poster_template.html](poster/poster_template.html), where line 3 currently has ~4 in of open space):
- `Score ties change R ≤ {{tie_max}} pp.` *(33 chars; key `tie_max = 0.254` in [numbers.json](poster/numbers.json))* — or drop it and keep it in the Dec 17 report.

*(Fallback only if you refuse any CSS edit minutes before submission: rebrand heading to **`Key checks`** — 10 chars, STE-clean, fits 1 line — with 4 one-line items ≤ 26 chars each: `Welch + English control ③` ([welch_matched.csv](../results/paper_final/dec2/welch_matched.csv), [english_version_did.csv](../results/paper_final/dec2/english_version_did.csv)), `Equal-token check ④` ([token_matched.csv](../results/paper_final/dec2/token_matched.csv)), `Auto-QA drop: ≤ {{qa_flag_d}} pp ③` (`qa_flag_d = 1.53` in [numbers.json](poster/numbers.json)), `Score ties: R ≤ {{tie_max}} pp` (`tie_max = 0.254` in [numbers.json](poster/numbers.json)). Still clearly inferior to removing the box.)*

---

### 3. Uncertainties

- **Unknown rubric:** Assuming the grader rewards visible methodological rigor in Cards 1–6 and the footer rather than a literal `"Peer review"` checklist box.
- **Exact rendering height:** The current build has `0 px` spare vertical height ([advice_2026-12-04_gemini_neon.md](advice_2026-12-04_gemini_neon.md)). Four single-line takeaways (`~2.61 in`) should be slightly shorter than the current three 2-line takeaways (`~2.69 in`), and the optional footer sentence should stay on line 3—verify **1 page** (`pdfinfo`) and single-line wrapping in `"What to do"` after rebuilding.
- **ASD-STE100 Issue 9 dictionary:** Not verified against the Issue 9 table directly, though every word in `Test more than one model. Results are not the same.` uses basic approved STE vocabulary plus the project technical noun `model`.
