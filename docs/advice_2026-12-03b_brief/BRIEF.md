# Brief: peer reviews, poster and next steps (3 Dec 2026, 19:45 ET)

You are an advisor to a 4-person student team (BU CS599 B1, Advanced NLP final project:
"Does Cross-Lingual Fine-Tuning Undo English Unlearning?"). Read-only task. **Do not run any
shell command** (the session cancels on any shell use). Read the files listed in 00_FILES.txt
with your file-reading tool only, and answer in Markdown.

## The team's latest instructions (verbatim, from the student)

> "at the same time, we need to start working on a poster pdf bro. and we also got peer reviews.
> We need to act on the feedback from peer reviews as well and of course preserve our strengths.
> This is an example poster pdf also uploaded. We don't have to make exactly liike this, but we
> gotta be creative like that u know. And before making the poster, I think we need Qwen's
> results first."

> "also send these peer reviews and my latest insturctions to gemini neon high and get its take please."

Poster requirement (peer_reviews/poster_requirements_slide.png): poster PDF due **this Friday,
4 Dec 2026**; no larger than 36" (H) x 24" (W), portrait. Example poster the team likes:
example_poster/digital_divide.pdf (not to copy; a style reference). Final report due 17 Dec.

## The peer reviews

Three reviews of the midway report (docs/midway_report/main.tex), as screenshots in
peer_reviews/*.webp, with a transcription and our draft response plan in
peer_reviews/transcription_and_response_plan.md. The instructor's earlier comments and the
current final-phase plan are in docs/final_phase_plan_2026-12-01.md.

## Where things stand (details in AGENTS.md §2 status board and §6 results log)

- Main study (Gemma-3-12B-it, RMU, 40 relearning runs, 5 languages/scripts) is complete and
  frozen. Pre-review: the native-speaker translation review of 50 questions per language is
  still underway. The final-report draft is docs/final_report/main.tex (PDF beside it); it already
  includes Welch tests, the English-version difference, the equal-token comparison and the
  direct Uzbek script test (appendix tables/figures; results/paper_final/dec2/).
- ELM (second unlearning method, instructor request): four configurations, none passed the
  utility gate (results/ext_elm/gate_e2_c*.json), so it is reported as a negative result with no
  relearning.
- Second model, Qwen3-8B + RMU (docs/ext_qwen_protocol.md, a draft written before any Qwen
  measurement): the model download and the CPU tokenizer preflight jobs were submitted at
  19:18 ET today and are still queued. Nothing on Qwen has been measured yet. The plan is an
  automated chain on SCC A40 GPUs (2-GPU per-user cap): Stage 1 gates (≈40 min) → 12-config RMU
  sweep (2 tasks in parallel, ≈30 min) → mechanical selection → unlearned baseline + first
  relearning run (≈35 min) → remaining 11 runs (≈6 rounds of ≈30 min). If the queue is empty and
  nothing fails, the core 12-run matrix might finish early Friday morning; any failure or a
  missing Tier-1/2 config (refinement round) pushes it past the poster deadline.
- A poster draft is being built now (HTML → PDF, 24x36 in) with a Qwen panel left as
  "in progress", to be filled with whatever is measured by a freeze time.

## What we want from you

1. **Peer reviews.** Is our response plan complete and correctly prioritised? Which points
   matter most for the grade, and which are cheap wins? Anything we misread or missed? Which
   strengths must the poster and the final report keep visible?
2. **Poster.** Propose the storyline and layout for a 24x36 in portrait poster: section order,
   3–5 headline "key insight" claims (exact wording, consistent with the saved numbers), which
   figures (existing or new) go with each, and how to show uncertainty and the preliminary
   status honestly. Say how to fix reviewer F8M2's "Figure 1 is crowded" point on the poster.
   Use the example poster for style cues, not content.
3. **Qwen vs the deadline.** The student wants Qwen results before making the poster. Given
   the timeline above, what do you recommend: wait, build now and fill a Qwen panel at a
   freeze time, or leave Qwen off the poster? What would be a minimal, honest Qwen panel if
   only Stage 1 + the RMU sweep finish (no relearning yet)?
4. **Before Friday vs before 17 Dec.** Split the remaining work (peer-review fixes, Qwen,
   translation review, report edits) into "poster by Friday" and "final report by 17 Dec".
5. Any risk you see in our numbers or claims (check them against results/ and the report).

Be concrete and brief. Quote file paths. Mark anything you are unsure about.
