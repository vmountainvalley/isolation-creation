# Isolation Creation / Pactweft — fleet workflow RFC
**Date:** 2027-01-01 · **Author:** V · **Status:** proposed corrective operating model; reference drills reproduced, live fleet qualification in progress.

The goal is reliable useful work with minimal human intervention. This is a proposal for the successor operating workflow, not a change to the frozen R5.11 release, and not a production qualification or a claim of decentralized consensus.

## One queue, real outcomes

1. **Owner:** selects priorities, approves product design, and decides public releases, external spending and changes to live authority. Routine private tasks proceed under existing authorization.
2. **Coordinator:** owns one durable queue, automatically assigns genuinely independent eligible work to available workers, receives returns directly and refills capacity on events. The Director allocates research specialists within this queue. Scrum removes real blockers and observes execution, not conversation activity. The designated integrator merges shared changes.
3. **Workers:** execute one scoped task; return actual artifact, test evidence, or a precise blocker. Machine checks enforce task identity, actual admission, internal budget, resource isolation, custody and access. Avoid duplicated manual approvals. A durable acknowledged return route with a supported fallback keeps the owner out of routine messaging.
4. **Recovery:** preserve prior artifacts, determine actual prior effects and safely transfer ownership before a successor starts. Uncertainty holds only the affected work. Provider exhaustion reroutes eligible work; unrelated lanes keep moving. No duplicate charges, effects or completion credit.
5. **Verification:** correct compilation, independent assessment, native functional QA and release are different states. The appropriate independent reviewer assesses the exact candidate using available authorized resources. The native host runs actual builds and applicable user-facing tests, not redundant substantive review. Match the approved design, icon, primary workflows and supported native environments on the exact package before a usable product claim.
6. **Finish:** pass the predefined acceptance criteria, independently address material defects and stop unnecessary iteration. Keep honest limitations and historical failures. Don't grade success by thread counts or reports.

## Corrective tests

| Scenario | Required observable outcome |
|---|---|
| Duplicate or conflicting task claim | Atomic eligibility and resource ownership; one valid start. |
| Lost acknowledgment or primary return outage | Durable pending return, supported fallback, exactly one recognized result. |
| Worker or provider failure | Reconcile uncertain effects; eligible replacement; unaffected work continues. |
| Available independent work | Free qualified capacity filled automatically. |
| Stale artifact or instructions | Reject mismatched evidence; workers use current canonical guidance. |
| Wrong reviewer/authorization | Exact independent scope and actual authority enforced. |
| Green compilation but unusable app | Actual applicable native workflows, icon and approved design fail the gate until corrected. |
| Owner-only boundary | New spending/public release/authority changes remain distinct from ordinary private development. |

## Evidence and limitations

An independent workflow-only review proposed a one-page lifecycle and a small synthetic reference queue. The reference test suite reproduced locally: 12/12 cases and 13/13 deliberate guard removals detected. Additional isolated probes found gaps in the reference model's direct claims, uncertain-effect blocking and volatile outbox. These are prototype findings, not verification of the live queue. Corrective changes and tests against the actual implementation are required before qualification. No new authority, release or spending is implied by this RFC.

Success is fewer avoidable owner interventions, verified task completion, genuine parallel throughput, recoverability, and a usable artifact. Retain adverse outcomes. A long checklist is not an implementation.
