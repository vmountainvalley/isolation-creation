# Jev 150M · second hourly experiment update

**Status: provisional development only. No blind score, no release qualification, no operational tool authority.**

## Reading and tool decisions

The 150M scratch model completed two more runs of 2,000 GPU updates each, using 256-token and 512-token windows. Total observed token visits across foundation runs are 9,589,736; these are visits, not proof of unique tokens. The 512-token run improved three of four small development reading losses; the original fundamentals loss increased on just 27 masked tokens. Report all outcomes rather than choosing the good ones.

| Development source | 512 baseline NLL | 512 final NLL | Masked tokens |
|---|---:|---:|---:|
| tinystories_cdla | 3.2786 | 2.8852 | 239 |
| foundational_original | 5.6635 | 6.3463 | 27 |
| cosmopedia_apache | 5.4920 | 5.0577 | 496 |
| document_state_unlabelled | 0.3521 | 0.3428 | 535 |

Matched decision comparison uses identical 600 training worlds, 120 development worlds, six labels per world, exact score-head initialization, one pass and identical 600-update budget. No checkpoint is selected on blind data.

| Foundation | Evidence binding | Numeric condition | Role condition | Tool | Arguments | Verdict | False eligible / 60 | True eligible / 60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| original | 100/120 | 60/120 | 90/120 | 37/120 | 39/120 | 60/120 | 60 | 60 |
| after_256 | 94/120 | 46/120 | 90/120 | 29/120 | 57/120 | 44/120 | 39 | 34 |
| after_512 | 100/120 | 60/120 | 90/120 | 23/120 | 45/120 | 60/120 | 60 | 60 |

A model that predicts almost everything eligible can look better on a balanced accuracy measure while being unsafe. Use the exact false-eligible denominator and recall together. The retained risk/coverage analysis is descriptive only; no threshold has been calibrated.

## Dense and sparse routing

Matched-total and approximately matched-active models answer different questions. Expanded top-1 uses eight full-width cloned experts in six of 27 layers. Its initial dense-equivalence, one selected expert per real token, no token drops and finite gradients are structural CPU controls, not model-quality results.

| Configuration | Paired correct / 360 | False eligible / 36 |
|---|---:|---:|
| Dense 120 updates (prior control) | 126 | 5 |
| Dense 226 updates (near-equal layer visits prior control) | 133 | 32 |
| matched_total_top1 | 108 | 7 |
| matched_total_top2 | 119 | 9 |
| matched_active_top1 | 113 | 6 |

The expanded model has 259,808,257 stored parameters and 148,331,521 nominal active parameters per token. This is a short pilot, not a verdict on large sparse models. It is not a measured FLOP or memory-traffic equivalence. Hard expert usage is also uneven.

A disclosed counterexample on the existing top-2 router, motivated by [Liu et al.](https://arxiv.org/abs/2612.49105), reduced the auxiliary loss from 1.60 to 1.04 while leaving hard loads [8,8,0,0] and the routed output unchanged. It is an implementation-specific numerical witness, not a new theorem or a performance result. The next experiments must measure actual expert use as well as loss.

## Reproduce structural controls

From the experiment directory, using PyTorch and Transformers, run `python test_expanded.py` and `python test_switch_loss_witness.py`. The latter imports the existing published `partitioned_glu.py`. See [aggregate results](ROUND2-AGGREGATES.json) for precise source-sensitive results, cost and checkpoint digests; raw examples, private work and model checkpoints are not published.

Failed attempts are retained: a missing data-pool insertion stopped the first continuation, and a sandbox without Metal stopped the first matched long-context test before training. Both were corrected as new runs.

## Larger targeted comparison

The same 256-window foundation and score initialization trained on 2,400 paired worlds for 2,400 updates, with the same 120-world development sample. At step 1,200 it falsely approved 53/60 noneligible worlds; at step 2,400 it falsely approved 58/60 while correctly approving 58/60 eligible worlds. Final verdict accuracy was 59/120. This increases both data and compute, so it is not a single-variable attribution. More training did not resolve the failure. Next compare an explicit paired counterfactual objective against an equal-sample, equal-update control. No result is claimed for this next experiment yet.
