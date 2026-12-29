# Why Mars? The Pactweft Offline Stress Test (Plain-English Walkthrough)

**RESEARCH / REPORTED BOUNDED MODEL OBSERVATIONS ONLY — NOT DEPLOYED SOFTWARE.**
This walkthrough summarizes a reported bounded offline Python + Lean `4.37.1` stress-test scenario exercising the three-protocol **Pactweft** research stack ([**Pactbraid**](PACTBRAID.md), [**Pacttally**](PACTTALLY.md), and [**Pactreason**](PACTREASON.md)). It illustrates what the checked model rules do under extreme disconnection; it is **not** spaceflight software, real Ed25519 cryptography, actual networking, deployed interoperability, a superiority claim over existing systems, or live QA qualification.

For exact native proof scopes and sealed archive hashes, see [`RESEARCH-STATUS.md`](RESEARCH-STATUS.md) and [`PACTWEFT-FINAL-PASS-LEDGER.md`](PACTWEFT-FINAL-PASS-LEDGER.md).

## Why use Earth and Mars as the test case?

Mars is simply the hardest communication environment easy to picture: **20-minute light-speed delays**, **two-week solar conjunction blackouts**, rival Earth blocs with no shared central server, and dust storms splitting autonomous Mars habitats from each other.

Any coordination and verification rulebook that stays honest under a 14-day blackout is also relevant to disconnected Earth scenarios: disaster-response crews, rural co-ops, remote field engineering, and keeping AI tools from looping or faking a pass.

## What the reported bounded 3-layer model observations showed

In the reported bounded offline scenario (4 multipolar Earth blocs + 4 disjointed Mars domes + orbital relay, combining bounded Python controller runs with abstract Lean `4.37.1` composition checks):

1. **Conflicting decrees left self-contained witness pairs — conditional on explicit unforgeability assumptions.**
   Two simulated rogue relays attempted to split Mars with contradictory water decrees during a dust storm (`70` vs `70` quorum weight). Once messages reunited in the model, two conflicting records per cheater formed an adverse witness without a central server, forged records against honest domes framed `0` honest seats, and partial slices stayed `UNKNOWN`.
   *Checked theorem scope:* `ConditionalNoFraming.lean` (R3, Lean `4.37.1`, `4/4` FC) and `ComposedAccountableIdentity.lean` (`5/5` FC) / `agda-accountable-identity-002` (`4/4` Agda) derive non-framing only from explicit legal-history and `AuthenticFor` attribution premises — **not** real cryptographic unforgeability or exclusive key custody.

2. **Verdict determinism under identical final evidence (NOT eventual evidence delivery).**
   Across `500` scrambled simulated arrival schedules (with delayed duplicates) × `8` Earth/Mars sites (**`4,000` reported bounded verdict comparisons**), every site holding the exact same final evidence set and policy converged to the exact same verdict (`0` discrepancies), while sites still missing a slice stayed `UNKNOWN`.
   *Critical distinction:* Checked modules (`EvidenceLatticeAndClosure.lean` R2, `5/5` Lean FC; `agda-evidence-mirror-001`, `6/6` Agda) prove **equal `(evidence, policy, seal)` implies equal verdicts**. They do **not** prove that disconnected participants will eventually receive identical evidence or that any network transport delivers all messages.

3. **Non-monetary work receipts and domain separation in the bounded model.**
   Inside a simulated dome, mutual work receipts (`Pacttally`) rejected duplicates and `UInt64` overflow without creating tradable tokens or bought votes. Between simulated groups, a bilateral receipt rejected duplicates and `5/5` cross-domain token-transplant controls.
   *Checked theorem scope:* `BilateralReceiptResearch.lean` R2 (`4/4` Lean FC), `OwnReceiptPersistence.lean` (`4/4` Lean FC), and Agda mirrors `009` (`5/5`) / `013` (`5/5`). Bilateral work exchange remains **`NOT_IMPLEMENTED`** in deployed software.

4. **Offline key rotation held `UNKNOWN` until lineage arrived.**
   When a simulated Mars dome rotated its key during a blackout, Earth held the new-key receipt as `UNKNOWN_PENDING_LINEAGE` until the rotation lineage arrived.
   *Checked theorem scope:* `EpochRebindCandidate.lean` R2 (`3/3` Lean FC) and `r3-provenance-role-lineage-018` (`7/7` Agda) under an abstract authenticated-lineage premise — **not** real PKI or key revocation.

5. **Bounded inquiry loop blocked replays, gated protected actions, and stopped on budget exhaustion.**
   In the simulated oxygen-scrubber fault scenario:
   - A simulated `A -> B -> A` flap attempting to replay a prior action was blocked pre-execution (`PIVOT`).
   - An unapproved code patch stopped for human sign-off (`NEEDS_HUMAN`).
   - Only after an explicit context advance (`scrubber-v2`, staling old badges) and fresh verification did the controller emit `PASS`.
   - Exhausting simulated worker timeouts transitioned cleanly to `BUDGET_EXHAUSTED`.
   *Checked theorem scope:* `BoundedDurableInquiry.lean` R2 (`4/4` Lean FC) and Agda mirrors `003-r2` (`4/4`), `006` (`7/7`), `007` (`4/4`), `020` (`7/7`), `021` (`7/7`), conditional on a trusted non-rollback anchor.

6. **Cross-layer non-laundering across bounded combinations.**
   Across **`64/64` reported bounded `(Pactbraid, Pacttally, Pactreason)` combinations** (alongside strict Lean `4.37.1` `CrossStackNonLaundering.lean`, `3/3` FC, and Agda mirrors `005`, `4/4`, and `023`, `6/6`), **unknown stayed unknown**: any `UNKNOWN`, `STALE`, or adverse witness in a required layer kept the composite verdict at `HOLD`.

## Explicit Limits

- The `4,000` verdict comparisons and `64/64` combinations are **reported bounded model observations**, not actual networking, signed cryptographic attribution, eventual message delivery, deployed multi-site software, or evidence of superiority over signed Git, CRDTs, or Byzantine accountability systems.
- Original frozen protocol specifications, wire identifiers, and `NOT_PROVED` / `NOT_IMPLEMENTED` boundaries remain unchanged. Independent human expert peer review and comparative novelty remain **unestablished**.
