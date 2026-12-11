# Brief: remove or rebrand the "Peer review" box? (Fri 4 Dec 2026, ~17:55 ET; poster due today)

You are a reviewer for a 4-person student team (BU CS599 B1, Advanced NLP final project:
"Does Cross-Lingual Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any
shell command** (the session cancels on any shell use). Read files with your file-reading tool only
(00_FILES.txt lists them) and answer in Markdown.

## The student's question (verbatim)

> "one quesstion: why are we showing the peer review part in the poster?"
> "maybe we should just remove it or rebrand it? ask gemini neon high as well please."

## Background

- The poster is final apart from this question: `poster/poster.pdf` (1 page, 24 in W × 36 in H),
  `poster/poster_100dpi.png`, and a crop of the bottom row `poster/bottom_row_100dpi.png`.
  Source: `poster/poster_template.html` (the box is the last `<div class="panel side">` in
  `<section class="bottom">`), `poster/qwen_panel.html`, built by `scripts/poster/build_poster.py`
  (numbers in `poster/numbers.json`). Your review from 1 hour ago: `docs/advice_2026-12-04_gemini_neon.md`.
- The bottom row is a 3-column grid, `grid-template-columns: 9.9in 1.15fr 1fr`: card 6 (Qwen3-8B),
  "What to do" (3 icon takeaways), and the box in question. The box currently reads:
  "Peer review" — ✓ Welch test, English-version control ③, equal tokens ④ / ✓ Native check, 200 items /
  ✓ Ties: R changes ≤ 0.254 pp / ✓ Per-language panels ① / ✓ Second model ⑥.
  Circled numbers point to the insight cards.
- Why it is there: Claude added it on Dec 3 when building the first draft, because the student said
  "We need to act on the feedback from peer reviews as well". The peer reviews were of the midway
  report (`peer_reviews/transcription_and_response_plan.md`). No reviewer, the instructor, or the
  requirements slide (`peer_reviews/poster_requirements_slide.png`: PDF, ≤ 36 × 24 in, portrait) asked
  for a peer-review section on the poster. We do not know the poster rubric. The audience is a poster
  session (instructor, classmates, visitors) and the PDF is submitted for grading.
- Claude's view (please challenge it): the label "Peer review" means nothing to a visitor; the fixes
  already show inside the cards; but the items are useful as robustness checks. Proposed rebrand:
  "Robustness checks", dropping "Per-language panels ①" (a figure-layout fix, not a check).
- Constraints: ASD-STE100 for text (short sentences, approved words, active voice, no italics);
  1 page; no time for new analyses or new figures that need new data. Numbers must come from
  existing files (`poster/numbers.json`, `results/`).

## What we want from you

1. **Decide:** keep, rebrand, or remove-and-replace. One paragraph of reasons from the reader's and the
   grader's point of view.
2. **If rebrand:** the exact heading (≤ 2 words, fits the same line) and the exact items (≤ 5, each one
   line where possible), each with its circled card number where it applies. Every number must exist in
   `poster/numbers.json` or `results/`; say which key or file.
3. **If remove:** what should use the space instead (for example a wider "What to do", a fourth
   takeaway, a contact/code line, or wider card 6), with exact text. Say how the grid columns should
   change.
4. Mark anything you are unsure about. Be brief.
