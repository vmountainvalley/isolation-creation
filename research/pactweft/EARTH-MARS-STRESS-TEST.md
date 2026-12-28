# Why Mars? The Pactweft Offline Stress Test (Plain-English Walkthrough)

**RESEARCH / BOUNDED SIMULATION ONLY — NOT DEPLOYED SOFTWARE.**
This walkthrough summarizes a bounded offline Python + Lean `4.37.1` stress-test model of the three-protocol **Pactweft** stack ([**Pactbraid**](PACTBRAID.md), [**Pacttally**](PACTTALLY.md), and [**Pactreason**](PACTREASON.md)). It illustrates what the checked model rules do under extreme disconnection; it is **not** spaceflight software, real Ed25519 cryptography, production networking, or live QA qualification.

## Why use Earth and Mars as the test case?

Mars is simply the hardest communication environment easy to picture: **20-minute light-speed delays**, **two-week solar conjunction blackouts**, rival Earth blocs with no shared central server, and dust storms splitting autonomous Mars habitats from each other.

Any coordination and verification stack that stays honest under a 14-day Mars blackout also fits hard problems **right here on Earth**: disaster-response crews, rural co-ops, remote field engineering, cross-border work exchange without a middleman, and keeping AI tools from looping or faking a pass.

## What the bounded 3-layer simulation actually showed

In the offline simulation (4 multipolar Earth blocs + 4 disjointed Mars domes + orbital relay, running the audited R3/R2 `Pactreason` Python controller and a Lean `4.37.1` 3-layer composition model with zero `sorryAx`):

1. **Nobody could split the group without leaving proof — and honest seats could not be framed (under explicit unforgeability assumptions).**
   Two rogue relays tried to split Mars with contradictory water decrees during a dust storm (`70` vs `70` quorum weight). Once messages reunited, two conflicting signed records per cheater proved who broke the rule without a central server, while forged conflicting records against honest domes framed `0` honest seats and partial slices stayed `UNKNOWN`.

2. **Message arrival order did not matter.**
   Across `500` scrambled laser-relay arrival schedules (with delayed duplicates) × `8` Earth/Mars sites (`4,000` verdict comparisons), every site with the same final evidence converged to the exact same verdict (`0` discrepancies). Sites still missing a slice stayed `UNKNOWN` instead of guessing.

3. **Real work was tracked and exchanged across groups without money or crypto coins.**
   Inside a Mars dome, mutually signed work receipts (`Pacttally`) blocked duplicates and `UInt64` overflow without creating tradable tokens or bought votes. Between an Earth bloc and a Mars dome, a bilateral work-exchange receipt (*verification work* for *regolith telemetry*) rejected duplicates and rejected `5/5` cross-domain token-transplant attacks (reusing a vote as a work receipt, or an internal receipt as a bilateral receipt).

4. **Offline key rotation held `UNKNOWN` across light-speed lag instead of guessing.**
   When a Mars dome rotated its signing key during a blackout, Earth held the new-key receipt as `UNKNOWN_PENDING_LINEAGE` until the signed rotation lineage crossed the 20-minute delay, then verified it cleanly.

5. **An autonomous Mars AI repair loop could not loop, cheat, or patch without crew signoff.**
   Running the audited `Pactreason` controller on a simulated oxygen-scrubber fault:
   - An environment flap (`A -> B -> A`) trying to replay an already-attempted action was blocked pre-execution with `0` extra oracle calls (`PIVOT`).
   - Attempting an unapproved code patch stopped and asked the human crew (`NEEDS_HUMAN`).
   - Only after a one-use human-approved context advance (`scrubber-v2`, staling old badges) and fresh positive + semantic-negative verification did the controller emit `PASS`.
   - Exhausting worker timeouts cleanly transitioned the journal to `BUDGET_EXHAUSTED`.

6. **No layer could hide another layer's blind spot.**
   Exhaustive `64/64` `(Pactbraid, Pacttally, Pactreason)` combinations (plus Lean `4.37.1` theorems `E1`–`E4`) enforced one rule across all three layers: **unknown stays unknown.** If *any* layer is `UNKNOWN`, `STALE`, or holds an adverse `SLASH` witness, the composed verdict stays on `HOLD` and never becomes `READY_VERIFIED`.

## Explicit Limits

- Bounded offline simulation and abstract Lean `4.37.1` composition model only; **not** real cryptography, real networking, power-loss durability, or deployed Isolation Creation application/QA code.
- Original frozen protocol specifications, wire identifiers, and `NOT_PROVED` / `NOT_IMPLEMENTED` boundaries remain unchanged.
