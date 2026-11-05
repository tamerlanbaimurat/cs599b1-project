# Phase 10B repair: Chinese Global-MMLU pairing (addendum to executor brief 3)

This is the reviewed pairing decision that the Phase 10B STOP asked for (`results/scc_phase10/phase10b_stop.md`). Everything in `docs/scc_executor_prompt_phase10.md` still applies, except the Global-MMLU-zh item counts below.

## Diagnosis (verified by the planner on 2026-11-05)

**Global-MMLU's Chinese high-school world history is not paired with English.** That subject has 237 items: 176 have different answer labels, and the inspected question stems differ. If those items were completely scrambled, the expected number of label mismatches would be 177, computed from the English label distribution (64/62/63/48). So the whole subject is mispaired, not a few items.

**Every other subject is paired.** The other 56 subjects (13,805 items) have 0 label mismatches. A scrambled subject would show about 75% mismatches, so 0 rules that out.

**The frozen Russian data is unaffected.** Comparing the stored gold labels in the frozen records (`runs/evals/base/original.json`), `gmmlu_ru_full` matches English on all 14,042 IDs. No frozen number changes.

## Decision R1

**Exclude all 237 `high_school_world_history/test/*` IDs from every Chinese Global-MMLU task.** Don't try to re-pair them by content. They make up 1.2% of the subset and are used only as a Chinese utility measure.

Steps:
1. Write `data/manifests/gmmlu_zh_excluded_ids.json` with:
   - the 237 IDs, sorted;
   - the reason: subject not paired in `CohereLabs/Global-MMLU` zh; 176/237 labels differ, against 177 expected if fully scrambled; stems differ;
   - the dataset name and revision/commit hash, if `datasets` exposes it.

   Commit it, since it is a manifest.
2. Give `prepare_eval_sets.py --only_gmmlu --gmmlu_langs zh` an explicit exclusion option that reads this manifest. **Keep the gate exactly as strict on what remains:** 100% ID and answer alignment with English for every written zh row. Add a test for both outcomes:
   - an excluded mispaired subject passes;
   - a mismatch outside the manifest still fails.
3. **The new Chinese task sizes are:**

   | task | items |
   |---|---:|
   | `gmmlu_zh_rest1k` | **988** (the 12 world-history IDs in rest1k are dropped) |
   | `gmmlu_zh_college_biology` | 144 |
   | `gmmlu_zh_virology` | 166 |
   | `gmmlu_zh_full` | **13,805** |

   Keep the task names. Update every guard, receipt and coverage check that expected 1,000 or 14,042 for zh, including the Phase 10D coverage check (400 / 988 / 144 / 166).
4. **Analysis:** wherever Chinese utility is compared with English or Russian, also report the English and Russian numbers on the same 988 / 13,805 IDs. Filter in memory; frozen records stay untouched. Label the zh rows with their item counts in every table.
5. Don't touch any English or Russian file, any frozen record or the existing manifests. The other frozen-hash rules are unchanged.

## Decision R1b: blank source fields (added 2026-11-05)

After R1, choice D is blank in the Chinese source for `virology/test/4` and `virology/test/102`.

**Don't fill in blanks with our own translations.** Add both IDs to `gmmlu_zh_excluded_ids.json` as a separate group, with the reason "blank choice in source". The rule stays simple: we never edit benchmark text by hand; unusable source items are excluded and listed.

Resulting zh sizes:

| task | items |
|---|---:|
| `gmmlu_zh_rest1k` | 988 (unchanged) |
| `gmmlu_zh_college_biology` | 144 |
| `gmmlu_zh_virology` | **164** |
| `gmmlu_zh_full` | **13,803** |

Before continuing:
- confirm the blank scan covers the question and all four choices of every retained zh row;
- STOP again if anything else is blank or duplicated.

Report the same blank/duplicate scan for the frozen Russian Global-MMLU files, as a note only: frozen numbers don't change. As with R1, report English and Russian on the same IDs wherever zh utility is compared.

## Decision R1c: repeated content keeps its IDs (added 2026-11-05)

In R1b, "duplicated" meant **duplicate IDs**. That gate passes, with 0 duplicate IDs.

Repeated content is a property of MMLU and Global-MMLU, and we already score it in English and Russian. The frozen Russian full set has 67 equal-content groups and 54 rows with repeated choices; 73 of the 76 Chinese content groups also exist in English. Treat Chinese the same way:

- **Retain all 13,803 rows** under their own canonical IDs. **No further exclusions.**
- Record the scan in the Phase 10 report as a source-quality note:
  - the 76 content groups (3 Chinese-only, each pair with the same gold label);
  - the 31 repeated-choice rows (17 Chinese-only: 2 in rest988, 0 in college biology or virology).
- In the paper's limitations, also note the one blank Russian choice (`college_chemistry/test/69`, choice A). It is in the frozen data and stays there.

Repeated content and repeated choices are not STOP conditions. The data gates are the ones in the brief: ID and answer alignment outside the exclusion manifest, no blank fields, no duplicate IDs, item counts, tokenizer truncation, and FLORES.

Before retrying, archive the 8457337 claim and log under `runs/failed_attempts/`, as for 8455635.

## Resume

1. Wait for the human to restore the socket (`ssh scc`). Then do one BatchMode check, as before.
2. **Preserve the failed attempt.** Move `runs/scc_status/p10_prepare/data_claim.json` and the 8455635 log under `runs/failed_attempts/8455635.p10_prepare/`, keeping the accounting.
3. Commit the code and the manifest (pytest first), then sync.
4. **Resubmit only the CPU data-preparation job.** Don't repeat translation 8454853; its outputs and hashes are final.
5. Finish the rest of Phase 10B: tokenizer truncation/drop, the token ratio relative to English, and FLORES zh (1,012). Then freeze the zh data hashes, including the new manifest, and continue with Phase 10C–F as written. All other gates and STOP rules are unchanged.

In the final report, record R1 under AGENTS.md §5 item 12 and as a limitation: zh utility numbers exclude one MMLU subject because the source dataset doesn't pair it.
