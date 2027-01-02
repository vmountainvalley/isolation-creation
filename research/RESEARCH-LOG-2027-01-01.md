# Isolation Creation research log · 1 January 2027

This log records changes in evidence. A passing offline check applies only to the tested version and conditions. Earlier failures stay in the record.

## R9 · Pending evidence survived an orderly restart

A standalone component stored a contradiction while a claim was on hold. A new process reopened the store without needing the sender to deliver the contradiction again. Once the hold cleared, the component requested one review and recorded one simulated debit. It retained the earlier supporting observation.

| Deliveries of the same record | Without restart | With restart |
|---:|---|---|
| 1 | One review, one debit | One review, one debit |
| 3 | One review, one debit | One review, one debit |
| 15 | One review, one debit | One review, one debit |

The wider experiment covered 31 schedules, 54 processes and 22 reopen events. All 12 paired comparisons agreed. The checker detected all 12 deliberately altered traces. An independent evidence reader confirmed these observations. The assessment remains unsigned.

**Open questions.** The existing runtime was not exercised. Normal exit gives no crash or power-loss guarantee. The debit recorder was local and synthetic. The next test needs the actual intake and review entry points, an interruption at the commit boundary and an independently observed effect.

## R8 · The replay rule changed after a failed check

**Recovery R2 failed.** One case required replay equality to be both true and unknown. The normal run passed 143 of 144 checks and stopped. The optimized run never began.

**Replay R3 passed a narrower consistency check.** After correcting the conflicting expectation, normal and optimized execution agreed on all 48 paired structured answers. Within each mode, all 24 baseline replays matched. Under simulated evidence changes, 10 historical decisions matched, one planted difference was detected and 13 comparisons remained undecidable because evidence was unavailable or changed.

Agreement between modes cannot show that the reconstructed state is correct. An independent expected state and a witnessed interruption and restoration are still needed. No hardware result is claimed here.

## Workflow · Local recovery checks

The [workflow proposal](FLEET-WORKFLOW-RFC-2027-01-01.md) describes the operating model. The local Coordinator tool subsequently passed 32 checks on disposable records. Tests included two simultaneous claims, a worker stopped after saving output, and a dropped response after a local write. The latter kept the affected work reserved while unrelated work proceeded. The real cloud-to-Mac round trip and native product workflows remain unverified.

## 150M decision model · A shortcut changed the dataset

The [research plan](COORDINATOR-ML-RESEARCH-PLAN-2027-01-01.md) reports 72 correct answers out of 144 validation questions on 36 synthetic worlds. The pilot used version 6. For medium and hard dispatch questions, six choices identified a case with no eligible pair and seven indicated at least one. A model could exploit this without learning the eligibility rules. We have no measurement of how often the pilot did so.

Version 7 now offers up to seven candidate pairs plus the no-assignment option. For a given number of possible pairs the option count stays the same whether an eligible assignment exists or not. We verified the six-file inventory and checked the generator rule. This addresses the specific count shortcut. It does not establish that the labels are correct or that all shortcuts are gone.

**Next evidence.** Compare against shortcut baselines on development data. Freeze one checkpoint and the scoring rules before independent blind evaluation. No blind score or deployed model is claimed.

## R8 · Which outputs reveal a missing gate?

In an ideal simulation of the compact 24-qubit circuit with both branches joined, we omitted one controlled-Z gate at a time. For each input we counted an omission as detected if any monitored bit differed from the intact circuit on that same input.

| Outputs monitored | 00 | 01 | 10 | 11 | Detected on at least one input |
|---|---:|---:|---:|---:|---:|
| Two primary outputs | 13 | 17 | 16 | 18 | 23 of 44 |
| All 24 outputs | 26 | 33 | 30 | 35 | 44 of 44 |

Reading all outputs exposed 21 additional omissions across the four inputs. Even the best single input missed nine. We checked these counts against the recorded changes for all 44 gate positions. The test measures detection only. Different faults can produce the same signal. Independent replay remains open, and this compact simulation establishes no hardware result.

## 150M decision model · Two incomplete training runs

Two version 7 runs on a panel of 2,100 synthetic training worlds ran out of memory during backpropagation on the MPS backend. The first completed the easy stage. Reducing the batch size from four to two and the number of trainable final layers from four to two let the second run complete the medium stage at step 700 before it stopped. Both settings changed together, so we cannot isolate their individual effects. Neither run produced a final evaluation or a blind score.

## Jev 150M · scratch training, looping and sparse routing

The [Jev research log](../ml/jev/experiments/2027-01-01/README.md) records the new random-initialized encoder, document/tool learning, a corrected synthetic-data shortcut, matched middle and last layer loops, a near-equal-compute non-loop control and the initial sparse routing pilot. The paired loop experiment did not improve with extra passes. The non-loop control's overall accuracy hid a major false-eligibility regression. These findings motivate better targeted training rather than adoption. The first MoE result is provisional. No private examples or checkpoints are included; no independent blind result or production qualification. Future meaningful updates will be grouped hourly.

## Jev 150M · longer reading and matched decision checks

The [second hourly experiment update](../ml/jev/experiments/2027-01-01/ROUND2-RESULTS.md) records two completed document-foundation training runs, matched decision checks, matched-active sparse routing and a disclosed structural counterexample. Negative outcomes and failed starts are retained. These are provisional development results, not a blind score or model release.

The larger targeted 2,400-world training run still falsely approved 58/60 noneligible development cases. Increasing data and updates together did not resolve the decision failure; a new matched paired-objective comparison is underway.
