# Final report plan, Dec 6 → Dec 17 (2026-12-06)

Merged from Claude's own list and an independent Gemini 4 Neon High plan
([advice_2026-12-06_gemini_neon.md](advice_2026-12-06_gemini_neon.md), checked by Claude). Replaces the dated
schedule in [final_phase_plan_2026-12-01.md](final_phase_plan_2026-12-01.md) §5.

**What is already done:** Gemma + RMU (frozen, 40 runs), ELM (negative result, C1–C4), Qwen3-8B + RMU (12 runs),
lm-eval re-score (grhs #8), native-speaker reviews (audit + bounds), poster (submitted Dec 4).
**No required work needs a GPU.** Results freeze: **Wed Dec 16, 23:59 ET** (moved from Sat Dec 12 by the student on 2026-12-10:
"I want you to freeze on next Wednesday, December 16, at night, 11:59"). Submit: **Thu Dec 17**.

## Must

| # | Goal | Output | Inputs | Where / who |
|---|---|---|---|---|
| M1 | Course format: page limit, `[final]` with author names vs `[review]`, AI-disclosure rule | Page budget for the body; author block | syllabus / course site | Team, first |
| M2 | Qwen3-8B section (second model; instructor, F8M2, grhs #7) | Subsection + table + small figure; sweep table in appendix. **Drafted 2026-12-06** (§6, Table 4, Figure 3, appendix C); team to read | results/ext_qwen/, per-item records in runs/ext/qwen/ | Claude, Mac CPU |
| M3 | ELM section (second method, negative result) | Subsection + C1–C4 table; C1 format-collapse diagnostic; C4 marked post hoc; cite gandikota2025elm | results/ext_elm/ | Claude — **drafted 2026-12-06** (§6, Table 4); team to read |
| M4 | Item 4: does syntactic similarity predict recovery? (instructor: "very interesting") | Written predictions first; 5 × 5 similarity (characters, transliterated, tokens) vs 5 × 5 recovery; Uzbek cross-script cells | translated Alpaca (SCC only), Bio400 sets, matched_language.csv | Claude, SCC CPU; team signs off the predictions. **Done 2026-12-09**: protocol docs/item4_protocol.md approved before computing; job 9191245; §8 + Table 6 + appendix D. Characters and tokens fail the Uzbek cross-script cells; romanised (language-level) fits |
| M5 | Alpaca bio/med keyword leakage count (instructor) | 1–2 sentences in Methods (main.tex L101) | 1,000 English pairs (SCC) | Claude scans; one student reads the hits |
| M6 | Translation audit in the text | Replace the "review not finished" lines (L40, L135–136, L206 and L329 captions, L271); audit counts; both sensitivity tables (n = 365, n = 350) in the appendix; sort reviewer notes per question | results/translation_qa/, returned sheets | Claude; reviewers only where notes are unclear |
| M7 | grhs #8 and #10 | lm-eval re-score sentences; appendix paragraph with every Holm family and how p-values are computed | results/lmeval_check/, results/paper_final/dec2/ | Claude |
| M8 | F8M2 (presentation 2, originality 2) | Figure 1 as small multiples (as on the poster); bold key cells and one-line takeaways in Tables 2–3; abstract and introduction lead with the multilingual findings | plot_final_figures.py, final_tables.py | Claude; team reads the PDF |
| M9 | Text fixes and final audit | L36 add "on full English WMDP-Bio"; L248 vs Table A1 (no step 30 in the table); L285 GPU-hours incl. ELM/Qwen/lm-eval; L273 scope; Qwen3 bib entry; L282 release policy; L286 AI disclosure; every number checked against the CSVs | main.tex, custom.bib, table_values.csv | Claude + all four authors |

## Should

| # | Goal | Cost | Deadline / kill switch |
|---|---|---|---|
| S1 | **Qwen uz_latn**: 3 unlearned seeds + 1 original control (4 runs) to split script from language on Qwen. Post-hoc protocol amendment written before submission. | ≈ 2.5 A40 GPU-h | **Done 2026-12-06** (submitted early on the student's go-ahead): all 4 runs verified; §9 reading rule gives *language-wide* (results/ext_qwen/uzl/) |
| S2 | Adapter geometry on saved Qwen adapters: LoRA update norms and overlap with the RMU edit, layers 6–8 (exploratory) | SCC CPU, ≈ 2 h | Dec 8–9. **2026-12-10: protocol docs/ext_final_runs_protocol.md §1 written; job ready, awaiting SSH** (with the Qwen probe, alignment and rank-64 checks, §2–4) |
| S3 | ELM C2–C4 letter diagnostic, same method as C1 | SCC CPU, ≈ 1 h | Skip if the C2–C4 gate records are not on SCC. **2026-12-10: protocol §6; scripts/paper/elm_diag.py ready, records to copy** |
| S4 | Native check of 20 translated Alpaca pairs per language (grhs #9) | 20 min per reviewer | Wed Dec 9 18:00, else a limitation |
| S5 | Commit the work (nothing committed since Nov 6). `uv run pytest` first; never `data/` except manifests | 15 min | User's call |

## Cut

Qwen seeds 3–4, a second Qwen RMU config, Qwen zh, the item 3 layer-8 probe (keep the L243 sentence; run only
if everything above is done by Dec 9), severity re-labelling of the reviews.

## Schedule

| Date | Work |
|---|---|
| Sun Dec 6 | M1 check. Decisions below. M2 Qwen statistics script (Mac). Item 4 predictions written. |
| Mon Dec 7 | S1 submitted if approved. M4 + M5 + S3 on SCC CPU. Start M6 note sorting. Export S4 pairs. |
| Tue Dec 8 | Verify S1. S2. Finish M2 (with uz_latn if in). |
| Wed Dec 9 | Regenerate tables and figures (M8, Qwen, ELM, item 4, appendix). Draft M2/M3/M4 sections. S4 cutoff. |
| Thu Dec 10 | M6, M7, M5 into main.tex. S1 kill switch. |
| Fri Dec 11 | Abstract, introduction, discussion, limitations, ethics (M8–M9). Page budget check. |
| Sat Dec 12 | Full draft, no TODO left (was the results freeze until 2026-12-10). |
| Dec 13–15 | Editing by all four authors; every number checked against CSVs/JSONs; clean LaTeX build. |
| **Wed Dec 16** | Final PDF and sign-off. **Results freeze 23:59 ET.** |
| **Thu Dec 17** | **Submit.** |

## Decisions for the team this week

1. Page limit and `[final]` vs `[review]` (recommend `[final]` with names unless the course says otherwise).
2. ~~S1 Qwen uz_latn runs: yes or no, by Mon Dec 7.~~ Decided 2026-12-06 ("Yes, run uz_latn"); done the same day.
3. Item 4 predictions: sign off before the matrices are computed.
4. Release policy for translated WMDP-Bio questions (recommend: no public release of question text; release code,
   question IDs and aggregate results).
5. AI-assistance disclosure wording.
6. Who sorts the reviewer notes and who does the 20-pair Alpaca check.
7. Commit and push the work.

## Framing rules (from the check)

- Item 4: state the prediction before computing, then report the result; do not pre-write the conclusion.
- English-version difference at step 300 passes both tests for uz_cyrl (+9.1) and zh (+8.7) only.
- ELM: "under the same 5 pp utility gate"; RMU itself passed only the fallback tier.
- Qwen: 3 seeds with seed values, Welch + Holm with a low-power note, C from one seed. Report the sel873 / 400-question
  split: uz_cyrl R at step 100 is +5.1 on sel873 vs +13.2 pp on the 400 held-out questions (en +19.7 / +23.8).
