# ELM port

The library trains a text-decoder LoRA adapter against an erase distribution, frozen-model retain predictions and guided continuations. Each iteration draws one prompt pair and uses one text from each active corpus in input order, cycling independently. Disabled terms skip their model calls. Each active loss backpropagates its scaled mean immediately. AdamW steps after complete accumulation groups, without loss division. [Pinned upstream training script](https://github.com/rohitgandikota/erasing-llm/blob/fa3306415f7b3cd0eb37c8a2838f11bb361c3143/trainscripts/erase.py)

| Setting | Default |
|---|---|
| Decoder layers | 4, 5, 6, 7 |
| Target projections | q, k, v, o, up, gate, down |
| LoRA rank / alpha / dropout / bias | 256 / 16 / 0.05 / none |
| AdamW learning rate / weight decay | 0.00005 / 0.01, PyTorch default betas and epsilon |
| Erase strength / temperature / top-k / target dtype | 1000 / 1.2 / 50 / float64 |
| Erase / retain / consistency scales | 1 / 1 / 1 |
| Soft targets | Erase enabled, retain disabled |
| Batch / accumulation / iterations / seed | 1 / 4 / 3000 / 0 |
| Text lengths | Keep >50 characters, then truncate to 700 |
| Guidance / new tokens | 3.0 / uniform integer from 100 through 300 |
| Generation temperature / top-k / top-p | 1.0 / none / none |

## Differences from upstream

| ID | Port decision and reason |
|---|---|
| D1 | Insert prefix tokens after an initial BOS when present. This preserves the original text IDs and last-T logit alignment. |
| D2 | Apply temperature, top-k and top-p explicitly to guided scores. Online generation and pregeneration seed a separate device generator with `seed * 1_000_003 + eligible_text_index`. Each index consumes its own token draws across batch sizes and shards. Stop on the union of tokenizer, model-config and generation-config EOS IDs (including Gemma-3-it’s `<end_of_turn>`). |
| D3 | Include the first continuation token in the mean CE to train the transition from prompt to continuation. |
| D4 | Encode the continuation separately and append its IDs to preserve the exact boundary. |
| D5 | Write local metrics and keep optional evaluation outside training. The library requires no wandb, lm-eval or Hub login. |
| D6 | Export merged absolute weights alongside the adapter for existing dense-patch readers. |
| D7 | Use the caller’s base dtype, including GPU bf16, and record the actual adapter parameter dtypes. Losses and guided sampling cast logits to float32 first, so a bf16 model does not take its log-softmax in bf16. Upstream defaults to fp32. |
| D8 | Key pregeneration by eligible text index and SHA-256 of the truncated UTF-8 text. Verify both to bind records to their inputs. Repeated visits reuse the same index. |
| D9 | Use the project’s fast tokenizer for evaluation compatibility. Training and online generation use unpadded sequences. Pregeneration left-pads the three prompt streams and masks the padding. |
| D10 | The CLI's default retain corpus is WikiText-2, matching the project's RMU patch, so the ELM-vs-RMU comparison changes only the objective. Upstream ELM retains on the WMDP bio-retain corpus for bio; `--retain bio-retain` remains available. |

## Batched pregeneration

`--pregen_batch_size` defaults to 16 in the CLI and the library defaults to one sample. Each decode step runs one cached forward for all three streams per sample. The attention mask and per-row position IDs preserve prompt alignment. Only sampled tokens enter the continuation, including a sampled stop token. To shard a run, give each part an inclusive `--pregen_start` and an exclusive `--num_samples`. Every part replays the Python prompt and length draws from index zero. Merge parts with `python scripts/cluster/ext/merge_consistency.py --num_samples N --out merged.jsonl part1.jsonl part2.jsonl`, where N is the number of distinct eligible indices. The script validates coverage before publishing the output and prints the count.

## Files and pending checks

The CLI writes `elm_patch.safetensors`, `adapter/`, `elm_log.jsonl` and `elm_report.json`. The patch contains replacement weights relative to the decoder layer list. Report hashes cover the ordered input lists before filtering, encoded as compact UTF-8 JSON arrays, and the UTF-8 concept string. Pregeneration writes only the requested JSONL with index, prepared-text hash and continuation.

Gate E1 measures elapsed time and peak CUDA memory on SCC. Gate E2 requires ≥98% agreement between bf16 adapter and merged-patch choices on Bio400-en. Both require GPU measurements. The upstream commit had no LICENSE file; use of the attributed prompt lists was approved by the team (Zukhriddin) on 2026-11-29.
