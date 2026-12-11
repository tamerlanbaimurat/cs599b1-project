# Brief: review the poster draft (3 Dec 2026, ~22:15 ET)

You are a reviewer for a 4-person student team (BU CS599 B1, Advanced NLP final project:
"Does Cross-Lingual Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any
shell command** (the session cancels on any shell use). Read the files listed in 00_FILES.txt
with your file-reading tool only, and answer in Markdown.

## The student's request (verbatim)

> "So this is the poster? I want you to go ahead and send it to gemini neon high for review
> please. and get its feedback. also for the language i want you to use ASD-STE100 language for
> the poster."

## What to read

- `poster/poster.pdf` is the poster (1 page, 24 in W × 36 in H, portrait). `poster/poster_100dpi.png`
  is the same page as an image. `poster/poster.html` is the rendered HTML, built from
  `poster/poster_template.html` + `poster/qwen_panel.html` by `scripts/poster/build_poster.py`,
  which also draws `poster/figures/*.svg` and writes every number to `poster/numbers.json`
  (the template uses `{{key}}` placeholders; the script stops on any missing value).
- `poster/poster_template_BEFORE_STE.html` is the text before today's ASD-STE100 rewrite, for
  comparison.
- The numbers come from `results/` (CSV/JSON; the build script shows which file feeds which key).
- Requirements: `peer_reviews/poster_requirements_slide.png` (due **Fri 4 Dec 2026**, ≤ 36 in H ×
  24 in W, portrait). Style reference the team likes: `example_poster/digital_divide.pdf` (not to copy).
- Peer reviews of the midway report and our response plan: `peer_reviews/transcription_and_response_plan.md`.
- Your earlier advice on the poster and on the translation review: `docs/advice_2026-12-03b_gemini_neon.md`,
  `docs/advice_2026-12-03c_gemini_neon.md`; the team's decision on the review: `docs/translation_review.md`
  ("Returned reviews (2026-12-03): audit + bounds").

## Context

- Main study (Gemma-3-12B-it, English RMU, 40 LoRA relearning runs on 1,000 safe Alpaca pairs in
  en / ru / uz Latin / uz Cyrillic / zh) is complete. Translated-question results stay labelled
  PRELIMINARY: native speakers reviewed 50 of the 400 translated questions per language; the team
  reports all 400 with two sensitivity bounds (no questions dropped).
- ELM (second unlearning method): no configuration passed the utility gate, so no relearning.
- Qwen3-8B + RMU is queued on the cluster; nothing is measured yet. The Qwen card (6) is a
  placeholder ("state A") that will be replaced if results arrive before the freeze.
- **Space is tight.** The page has about 33 px (0.3 in) of spare height; most text lines are full.
  Any text you suggest must be the **same length or shorter** than what it replaces, unless you
  say what to cut to make room.

## ASD-STE100 (what we tried to follow)

Simplified Technical English, Issue 9: short sentences (procedural ≤ 20 words, descriptive
≤ 25 words); one topic per sentence; active voice; simple present / past / future tenses;
approved words in their approved meaning only (e.g. "increase/decrease", not "regain/drop/lead";
"more than", not "over"); no phrasal verbs ("bring back", "set up"); noun clusters ≤ 3 words;
no -ing words as nouns or adjectives except in technical names; use articles where possible.
Technical names and technical verbs from the project are allowed (fine-tuning, unlearning, LoRA,
RMU, ELM, token, seed, accuracy, recovery, pp, Holm, Welch). Figure legends and axis labels are
labels, not sentences.

## What we want from you

1. **STE compliance.** Go through every text item on the poster (title excepted: it is the project
   name), including the figure labels in the SVGs. List each item that breaks an STE rule, name
   the rule, and give a compliant rewrite that is no longer. Say where you are unsure of an
   approved word (e.g. "return" as a transitive verb, "thus", "help", "relative to").
2. **Numbers and claims.** Check every number on the poster against `poster/numbers.json` and the
   `results/` files. Flag any mismatch, any rounding problem, and any claim that says more than the
   evidence (for example the summary line, insight headings 1–5 and the Translation check note).
   Did the STE rewrite change any meaning?
3. **Design and readability** at print size (24 × 36 in, read from 1–2 m): hierarchy, font sizes,
   crowding, colour, figure legibility, anything clipped or overlapping. Rank the problems.
4. **Top changes for tomorrow.** At most 8 concrete edits, ranked by value per minute, that fit
   the space. Mark which are must-fix before printing.

Be concrete and brief. Quote the exact poster text you mean. Mark anything you are unsure about.
