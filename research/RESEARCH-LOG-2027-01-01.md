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
