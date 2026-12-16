# Executor protocol: final-report prose rewrite in ASD-STE100 (2026-12-16)

## 1. Objective
Rewrite the prose of `docs/final_report/main.tex` so that it is clear to a new graduate student
and follows ASD-STE100 Simplified Technical English. The facts, numbers, citations and claims
must not change. The report is a course final report (ACL format, camera-ready). It is due on
Thu Dec 17, 2026. Write the best version of this text that you can.

## 2. Inputs
- Edit: `docs/final_report/main.tex` (this file only).
- Read only: `docs/final_report/custom.bib`, `docs/final_report/tables/*.tex`,
  `docs/final_report/figures/*`, `docs/final_report/acl.sty`.
- Baseline copy (read only): `runs/handoff/astra/main_baseline.tex`. It is identical to
  `main.tex` before your edits.
- Checker: `scripts/paper/check_prose_rewrite.py`.

## 3. Scope
Rewrite every prose part: the abstract, sections 1–7, Limitations, Ethics Statement and all
appendix sections A–H, and the figure captions. Keep the section order, the section titles
(you may simplify a title, but keep its `\label`), the paragraph headings and the structure of
each section. Author Contributions: keep the content of each sentence; you may only simplify
the wording.

## 4. Writing rules (ASD-STE100, descriptive writing)
1. A sentence has 25 words or fewer. A sentence gives one idea.
2. A paragraph has 6 sentences or fewer.
3. Use the active voice. "We" is correct for what the authors did.
4. Use the simple present for facts and general statements, the simple past for what we did
   and measured. Do not use the progressive tenses.
5. Use one word for one meaning, and keep the same term each time. Keep these terms:
   "recovery" (R), "unlearned model", "original model", "fine-tuning", "percentage points",
   "redraw test", "Welch test", "full WMDP-Bio", "Bio400", "step 10/30/100/300".
6. Do not use phrasal verbs ("find out", "carry out", "set up"). Use a single verb.
7. Do not leave out articles ("the", "a") or "that".
8. Do not use vague intensifiers ("very", "quite", "clearly", "strongly"). Use "significant"
   only for a statistical test result.
9. Technical names and technical verbs are allowed (RMU, LoRA, fine-tune, Holm correction,
   Gemma-3-12B-it, Qwen3-8B, ELM, FLORES-200, Global-MMLU).
10. Use a list or a table when it is clearer than a long sentence.
11. Prefer short words and concrete statements. Remove repetition between sections when
    the checks in §6 still pass.

## 5. Content locks (hard rules)
1. Do not change, add, remove, round or move any number to a different claim. Every number in
   the text must occur the same number of times as in the baseline. If you split a sentence,
   use "this", "these" or a noun to refer back. Do not repeat a number.
2. Do not add or remove a citation, a `\label`, a `\ref`, an `\input` or an
   `\includegraphics`. Do not change the order of authors, the title or the `\codeurl` macro.
3. Do not add a claim, a result, an interpretation or a reference that is not in the baseline.
   Do not remove a claim.
4. Keep every hedge with the same strength: "preliminary", "post hoc", "exploratory",
   "suggestive", "descriptive", "about", "only", "not significant", "may". Results on
   translated questions stay "preliminary".
5. A difference is called reliable only if both the redraw test and the Welch test reject it.
   Keep each statement of which test rejects.
6. Do not refer to the midway report, to peer reviews or to an AI assistant.
7. Do not change the preamble, the table files, the figure files, `custom.bib` or any LaTeX
   comment that holds a source note (lines that start with `%`). You may delete a comment
   only if it is a TODO that is already done.
8. Page budget: the main text (abstract to the end of "Discussion and Conclusion") must end on
   page 6 or earlier. It now ends on page 5; keep it on page 5 if you can. Do not add new
   floats. Do not change float sizes.

## 6. Acceptance checks
Run these after each section and at the end. All must pass.
1. `cd docs/final_report && tectonic --keep-logs main.tex` exits 0.
2. `grep -c Overfull docs/final_report/main.log` prints 0. No "undefined" references or
   citations in main.log.
3. `uv run python scripts/paper/check_prose_rewrite.py runs/handoff/astra/main_baseline.tex docs/final_report/main.tex`
   prints PASS. It checks numbers, citations, labels, references, files, hedges, the abstract
   length (under 250 words) and the 25-word sentence limit.
4. `pdftotext docs/final_report/main.pdf -` shows the heading "Author Contributions" on page 6
   or earlier (count form feeds).
5. `cd docs/final_report && shasum -a 256 -c ../../runs/handoff/astra/frozen_hashes.txt`
   reports OK for every file.

## 7. Procedure
1. Read the whole baseline once. Note the argument of each section.
2. Rewrite one section at a time, in order. After each section, run checks 1–3.
3. When the whole file is done, run all checks. Read the PDF text of the main text once from
   start to end, as a new reader, and fix unclear or repeated text.
4. Stop when all checks pass.

## 8. Forbidden actions
- Do not edit any file other than `docs/final_report/main.tex` (tectonic build outputs in
  `docs/final_report/` are allowed).
- Do not read `data/`, `runs/` (except the two files named in §2 and §6) or any folder outside
  this repository. Do not use the network.
- Do not run git commands that change the repository (no add, commit, reset, checkout, stash, push).
- Do not run experiments, analysis scripts or tests other than the checks in §6.

## 9. Output contract
Return:
1. A short list of the main changes per section.
2. The final output of checks 1–5.
3. The page on which "Author Contributions" starts.
4. Every place where you were not sure that a rewrite keeps the exact meaning, with line numbers.
