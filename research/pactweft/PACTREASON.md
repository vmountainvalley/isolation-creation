# Pactreason — Bounded Fail-Closed Inquiry & Verification Controller

> **DRAFT / RESEARCH ONLY.** Pactreason is an offline research controller and verification model. It has **no live wiring** to Factory, QA runners, or Isolation Creation application code, and is not production software or a release qualification system.

---

## In Plain English

When humans or AI agents investigate a hard bug, test a hypothesis, or check a proof, three classic failure modes ruin the work:

1. **Spinning in circles:** retrying the exact same dead idea over and over while burning budget.
2. **Trusting stale or spoofed green checks:** accepting an old `PASS` after files, tools, or flags silently changed mid-run.
3. **Fake certainty:** pretending an unresolved blocker is solved (or disproved) just because the clock ran out.

**Pactreason** is a proposed fail-closed controller that enforces strict discipline on bounded inquiry:

- **Pin everything that matters.** Every result is bound to the exact raw source revision (no whitespace-normalizing shortcuts) and pinned trusted verifier, harness, flags, and negative controls.
- **Guard custody before crediting a result.** Either run against an immutable snapshot or enforce single-writer fencing — a mid-run `A -> B -> A` edit flap cannot sneak past before/after hashes. If custody is lost or context drifts, fail closed (`HOLD` / `CUSTODY_LOST`).
- **Block duplicate loops without wasting oracle calls.** Already-attempted actions under the same context are rejected pre-execution, backed by a durable finite proposal budget so duplicate-only spam cannot loop forever.
- **Separate evidence from authorization.** A verified finding or proposed fix never grants permission to mutate a protected branch, production environment, or live system; protected actions require explicit human sign-off (`NEEDS_HUMAN`).
- **Regressions dominate.** If a previously satisfied obligation regresses, it reopens immediately and dominates mixed results — no partial green hides a regression.
- **Stop honestly.** When stagnation caps or budgets are reached without verified progress, Pactreason stops cleanly (`STOPPED_BLOCKED` / `BUDGET_EXHAUSTED`). **Stopping is never `DISPROVED` and never `PASS`.**

---

## Core Controller Rules

| Rule | Fail-Closed Behavior |
| --- | --- |
| **Raw source identity** | Exact raw source digest required; even cosmetic edits stale prior `PASS` badges |
| **Trusted context pinning** | Verifier binary/script digest, flags, and positive + semantic-negative controls pinned in trusted context; mismatch triggers `HOLD` |
| **Custody & fencing** | Immutable snapshot or enforced single-writer lock/lease required; `CUSTODY_LOST` stays distinct from context mismatch `HOLD` |
| **Duplicate guard & finite budget** | Duplicate proposals blocked before oracle execution with durable finite proposal charging and bounded worker execution |
| **Stagnation caps** | Bounded stagnant attempts per strategy (`2`) and globally (`4`), never reset by pivoting, renaming an episode, or changing context |
| **Preregistered hypothesis falsification** | At most `1` controller-preregistered falsification credit per blocker episode across targets (`2` per lane); later valid falsifications are recorded without resetting stagnation |
| **Damaged ledger** | Corrupted or unreadable state/journal fails closed immediately |
| **Regression precedence** | Any reopened regression blocks `PASS` until freshly verified under the current pinned context |

---

## Offline Integration Gates (Isolated Research Only)

- **Gate 1 (offline merged controller + runtime candidate):** Combined the frozen controller policy and runtime adapter in an isolated offline harness (normal, `-O`, and repeat modes, semantic mutations, restart/rollback, bounded pipes, and timeout handling).
- **Gate 2 (isolated real local-readback adapter — [`PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip`](PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip)):** Reads actual local file hashes, Git revision hashes, verifier binary identity, OS lock/lease, exit status, and bounded output against a disposable fixture repo (`149/149` checks, `12/12` semantic negatives; **no live Factory/QA/app wiring**).
- **Internal Agent Runtime Pilot ([`research/pactweft-runtime/`](../pactweft-runtime/README.md), `INTERNAL_AGENT_RUNTIME_PILOT_R2`):** Pure standard-library Python CLI (`pactweft_agent.py`) independently replayed on Linux (`Python 3.12.16`) and macOS (`Python 3.9.6`) with `15/15` normal/`-O`/repeat checks, `0` AST `assert`s, and `4/4` semantic mutants killed under `-O`, now activated for internal private research-agent admission (separate from Isolation Creation app/QA/Factory).

---

## Open Inquiry Research Tracks

Pactreason also anchors three bounded inquiry studies plus an observation-contract study:

1. **Distributed vs. individual inquiry & complementary certainty:** `DistributedCertainty.lean` (R2, strict Lean `4.37.1` PASS, `0` `sorryAx`, `3/3` internal `Prop` refutations + `3/3` Boolean fixture controls) proves nonempty common surviving hypotheses are required for certainty and missing/empty evidence never certifies affirmation.
2. **Minimum sufficient evidence & domain resilience:** `DomainResilience.lean` (inside [`PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip)) compiled axiom-free in Lean `4.37.1` (`8` declarations, `1/1` semantic FC).
3. **Bounded durable budgets, honest stopping & cross-stack non-laundering:** `BoundedDurableInquiry.lean` (R2, strict Lean `4.37.1` PASS, `4/4` FC) proves finite proposal-charge bounds under a trusted non-rollback anchor, indistinguishable-prefix honesty (`STOPPED_BLOCKED` does not imply no solution), and balanced positive/negative finite adaptive cost witnesses; `CrossStackNonLaundering.lean` (`3/3` FC) proves missing or stale evidence cannot launder into `researchPass` or `rawPair`. No OS wall-clock claim.
4. **Minimal QA observation contract (Wave 2C):** `40/40` producer synthetic checks distinguishing runner-init failure, missing/stale/conflicting evidence, crash, incomplete cleanup, and custody loss — enforcing that a complete observation never implies QA `PASS`. Real runner integration remains **`NOT_RUN`**.

---

## Sealed Archives & Related Reading

- **Staged archives:** [`PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip`](PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip) ([`.sha256`](PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip.sha256)) · [`PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip) ([`.sha256`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip.sha256))
- **Operating playbooks:** [Adversarial Verification Playbook](../workflows/ADVERSARIAL-VERIFICATION-PLAYBOOK.md) · [Gate & Staging Workflow](../workflows/GATE-AND-STAGING-WORKFLOW.md) · [Team Operating Model](../workflows/TEAM-OPERATING-MODEL.md)
- **Part of the Pactweft stack:** [Pactweft Overview](PACTWEFT.md) · [Pactbraid (Agreements)](PACTBRAID.md) · [Pacttally (Work Receipts)](PACTTALLY.md) · [Earth–Mars Stress Test](EARTH-MARS-STRESS-TEST.md) · [Dated Research Status](RESEARCH-STATUS.md)

---

## Explicit Limits

Pactreason does **not** establish live CI/QA enforcement, real-world provenance or cryptographic authenticity, general wall-clock optimality, worker quality guarantees, or Isolation Creation release authorization.

[← Pacttally](PACTTALLY.md) · [Back to Research Index](README.md) · [Operating Workflows →](../workflows/README.md)
