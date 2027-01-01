# Jev technology screen R1 — dense and MoE, WHYISWHY + Pact
Jan 1 research direction: MoE allowed as an experiment; investigate all relevant technologies, not a requirement to adopt all. Dense remains control. Every branch must beat the appropriate simple baseline. No claim of exhaustive coverage of all ML literature.

Prioritize read supplied documents, numerical and symbolic rules, exact tool selection and args, correct interpretation, recovery, and confidence. Compare equal total parameters, equal active compute, and measured equal wall time separately. No automatic upgrade to larger size. Local development experiments. Independent ML assessment remains pending.

| Order | Family / candidate | WHYISWHY discriminating test |
|---|---|---|
| 1 | 27-layer dense/no loop; end vs middle reset/gate; plain carry | Matched 12 shared layers, 1–5 passes, variable-depth training; paired fix/reversal vs updated cost; do not assume more is better. |
| 2 | Small top-1 and top-2 MoE MLPs; sparse only in selected middle layers | Compare equal total budget (smaller individual experts) and equal active width (larger total); track router collapse, expert occupancy, dropped tokens, actual latency/memory. Avoid claiming FLOP savings where execution evaluates all experts. |
| 3 | Block attention residuals, per-pass low-rank adapters, adaptive early exit | Test selective retrieval of evidence, compare gates to fixed sums, shared depth vs low-rank pass-specific weights, calibrated halt vs best fixed depth. |
| 4 | Global/local window schedules, grouped-query attention, rotary/context extension, retrieval/chunking | Need correct exact evidence bindings in long docs; compare simple chunk retrieval vs end-to-end long context, distractors and positional changes. |
| 5 | SSM/hybrid attention (Mamba/Jamba-inspired), lightweight recurrent state | Match within available hardware; arbitrary association and ordered exact IDs are critical; long-context speed alone insufficient. |
| 6 | Vocabulary/tokenizer, digit-level/token addition, curriculum and document-aware packing | Compare bytes/token, numeric exactness, group-held-out reading, unseen tools; protect document boundaries and held-out groups. |
| 7 | Pretraining amount/mixture, MLM vs causal versus typed decision objective | Measure learning curves per token and compute, compare language/number foundations vs operational synthetic data at fixed resources; do not substitute generic loss for tool accuracy. |
| 8 | SFT, verified synthetic demonstrations, contrastive preference pairs, on-policy error correction, distillation from allowed teacher or deterministic oracle, bounded RL on mock feedback | Target observed failure (tool selection and verdict), compare hard negatives and pair consistency, unknown-vs-failure, independent hidden tasks; reject reward hacking or mere verbosity. No live tool actions or grants. |
| 9 | AdamW schedules, batch size, precision, gradient accumulation/checkpointing, exact resume, data balancing | Measure stability, loss and elapsed; preserve optimizer/RNG state; compare full from-scratch and continuation separately. |
| 10 | Deployment quantization, QAT, sparse kernel, compilation and inference cache | First qualify FP32/BF16 reference; compare low-bit actual output, calibration/false eligibility, memory, power proxy and speed on target Mac. A 4-bit NVIDIA training recipe is not portable proof. |
| 11 | Deterministic rule/graph baseline, tool schema validation, tool-output verification and abstention | Model must add measurable benefit vs a simple parser/validator. Host enforces all real permissions; no model score is authority. |
| 12 | Combine only separately evidenced winners, retest interactions; scale smallest useful architecture | Factorial controls where feasible, regression on complete paired worlds, at least 3 seeds and independent sealed blind assessment before acceptance. |

Primary research:
- Thinking Machines Inkling 2 Mini: https://thinkingmachines.ai/news/inkling-2-mini/
- Switch Transformers: https://arxiv.org/abs/2101.03961 (routing, balancing; large-scale result not 150M proof).
- Attention Residuals: https://arxiv.org/abs/2603.15031 (learned block aggregation).
- Relaxed Recursive Transformers: https://arxiv.org/abs/2410.20672 (layer sharing, depthwise adapters).
- Jamba: https://arxiv.org/abs/2403.19887 (hybrid attention, SSM, MoE).
- Toolformer: https://arxiv.org/abs/2302.04761 (tool selection / arguments / response use learning).
- Compute-optimal model training: https://arxiv.org/abs/2203.15556 (measure data-to-parameter scaling; do not simply apply large-model laws to task-specific Jev).

Execution: current middle/last dense 148.3M pilot first. Then a sparse MLP structural test and resource-sized, fresh controlled architecture trial. No claims of qualification from a tiny test. Use one experiment record per immutable input/initialization/run, all failed variants retained, exact outputs and independent reviewer, grouped unseen test held out, false eligibility and false holds, exact task correctness and actual model cost. No synthetic result credited as hardware, no duplicate task. Prior no-MoE plan remains historical; this revision permits an experimental MoE branch.
