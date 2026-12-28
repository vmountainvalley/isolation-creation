# Pacttally — Optional Non-Monetary Mutual Work Receipts

> **DRAFT / RESEARCH ONLY.** Pacttally is a bounded mathematical and design specification for mutual work acknowledgment. It is **not** money, cryptocurrency, a payment system, a deployed receipt engine, or qualified governance software.

---

## In Plain English

In a co-op, repair crew, disaster team, or isolated community, people want a fair, honest way to remember who pitched in — **without inventing a currency, creating tradable tokens, or letting wealth buy votes**.

Think of **Pacttally** like a shared book of **signed punch cards** inside a single group:

- **Optional and off by default.** A community never has to turn Pacttally on.
- **Mutually acknowledged.** A receipt records that the relevant parties acknowledged a work item within a specific period and scope — it is **not** physical proof that the work actually happened, and it is **not** consent to a group decision.
- **Not money, ever.** Pacttally receipts cannot be bought, sold, traded, transferred between people, pooled across groups, or cashed out.
- **Cannot buy votes.** Holding more receipts never purchases governance control. In the proposed design, recorded work can only inform narrowly specified internal group rules (`VOT-9/10/11`) alongside broad agreement.
- **Fail-closed on gaps.** If receipts are missing, duplicated, stale, out of bounds, or inconsistent, Pacttally outputs `UNKNOWN / HOLD` rather than guessing a total.

---

## Hard Non-Negotiable Rules

1. **Strictly non-monetary (`CTR-1`):** Receipts are accounting records of acknowledged contribution, never a medium of exchange, payment claim, or wage substitute.
2. **Non-transferable and local (`CTR-3`):** Receipts belong to their designated owner within one group and cannot be assigned, traded, or moved to another person or group.
3. **No vote buying (`CTR-4`):** Receipts cannot purchase seats, quorums, or governance overrides.
4. **Scoped and bounded:** Every receipt is bound to an explicit period, scope, category/rate map, and admitted context.
5. **Duplicate rejection & overflow safety:** Replayed or duplicate receipts are rejected, and totals use overflow-safe bounded arithmetic (`UInt64` in Lean / bounded `Nat` in Agda).
6. **Fail-closed unknown handling:** Missing context, unpinned rates, or incomplete evidence stay `UNKNOWN / HOLD` — never coerced to a positive count or approval.

---

## How the Checked Models Work

### R3 — Conditional Arithmetic Bounds
- Modeled exact per-designated-owner bookkeeping bounds under supplied flags (`11,073` bounded checks, `0` failures; Lean `UInt64` equality vs. Agda `Nat`-only counterparts, plus semantic false controls in both languages).

### R4 — Strict Typed Context & Rate Hygiene
- Tightened the model to enforce explicit typed, authority-free context and category/rate maps so malformed or mismatched contexts fail closed.
- Checked in **both** Lean 4.37.1 (`38` declarations, `0` `sorryAx`, `42` examples, `16` semantic false controls) and `--safe` Agda 2.9.0 (`35` counterpart scopes, `42` examples, `16` semantic false controls), alongside `14,375` finite Python cases.

### R5 — Checker-Integrity Successor
- When independent review caught optimization-sensitive `assert` statements and a caller-echoed source hash in the historical R4 Python harness, R4 was preserved unchanged and superseded by **R5** ([`PACTTALLY-R5-SCREENED-STAGING.zip`](PACTTALLY-R5-SCREENED-STAGING.zip)).
- R5 enforces unconditional checks under both normal and `-O` Python, independently pins its own source and inputs, passes all `14,375` cases with an identical canonical receipt in both modes, and rejects all `36/36` controlled mutation invocations plus independent stale-source and wrong-expected controls.

---

## Future Concept: Bilateral Work-Exchange Agreements (`NOT_IMPLEMENTED`)

Alongside Pactbraid Chapter 14 bilateral agreements, a **separate** concept layer explores direct offline work exchange between two independent communities (for example, IT support exchanged for legal review — see [Pactcircle & Pactleague](PACTCIRCLE-PACTLEAGUE-CONCEPT.md)):

- Each community keeps its own local records; there is **no cross-group issuance, no pooled balance, no money, no transfer, and no voting rights**.
- A read-only symbolic model passed `16/16` bounded checks and rejected `5/5` guard-removal controls conditional on externally established stable occurrence identity and a unique earning home.
- **Current native proof status:** The versioned R2 Lean repair (`BilateralReceiptResearch.lean` inside [`PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip)) **passed strict native Lean `4.37.1` (`-DwarningAsError=true`, `0` `sorryAx`) with `4/4` direct semantic false-control rejections** (superseding the preserved R1 compile fail). Complementary strict Lean `4.37.1` proofs in `OwnReceiptPersistence.lean` (`4/4` FC) and `EvidenceLatticeAndClosure.lean` R2 (`5/5` FC) establish duplicate-only idempotence, positive sum-break, and closure-gated finality. The concept itself remains **`NOT_IMPLEMENTED`** in production software.
- Real-world legal, tax, and contract obligations remain completely outside the software.

---

## What Is Checked vs. What Is `NOT_PROVED`

| Area | Current Verified / Reported Evidence | Explicit Boundary |
| --- | --- | --- |
| **Pacttally R5 bounded checker** | `14,375` checks under normal and `-O` Python, identical canonical receipt, `36/36` mutations + stale/wrong controls rejected ([`PACTTALLY-R5-SCREENED-STAGING.zip`](PACTTALLY-R5-SCREENED-STAGING.zip)) | Bounded finite Python replay; fresh native formal rerun of the 23 preserved Lean/Agda files `NOT_RUN` |
| **Pacttally R4 formal model** | Lean 4.37.1 & `--safe` Agda 2.9.0 (`42` examples + `16` semantic false controls each) ([`PACTTALLY-R4-SCREENED-STAGING.zip`](PACTTALLY-R4-SCREENED-STAGING.zip)) | Scoped abstract model; no cross-language equivalence proof, wire parser, or factual completeness guarantee |
| **Pacttally R3 conditional bounds** | `11,073` bounded checks + Lean/Agda semantic false controls ([`PACTTALLY-R3-SCREENED-STAGING.zip`](PACTTALLY-R3-SCREENED-STAGING.zip)) | Historical predecessor; supplied flags only |
| **Bilateral work exchange & receipt persistence** | Strict Lean `4.37.1` PASS (`0` `sorryAx`): `BilateralReceiptResearch` R2 (`4/4` FC), `OwnReceiptPersistence` (`4/4` FC), `EvidenceLatticeAndClosure` R2 (`5/5` FC) | **`NOT_IMPLEMENTED`** in deployed software; no Agda mirror yet, no cross-group money/transfers/votes |

---

## Sealed Archives & Related Reading

- **Current successor archive:** [`PACTTALLY-R5-SCREENED-STAGING.zip`](PACTTALLY-R5-SCREENED-STAGING.zip)
- **Preserved historical archives:** [`PACTTALLY-R4-SCREENED-STAGING.zip`](PACTTALLY-R4-SCREENED-STAGING.zip) · [`PACTTALLY-R3-SCREENED-STAGING.zip`](PACTTALLY-R3-SCREENED-STAGING.zip)
- **Part of the Pactweft stack:** [Pactweft Overview](PACTWEFT.md) · [Pactbraid (Agreements)](PACTBRAID.md) · [Pactreason (Bounded Inquiry)](PACTREASON.md) · [Earth–Mars Stress Test](EARTH-MARS-STRESS-TEST.md) · [Dated Research Status](RESEARCH-STATUS.md)

---

## Explicit Limits

Pacttally does **not** establish real-world work verification, cryptographic signatures, wire parsing, cross-group balances, payments, enforceable contracts, or qualified governance.

[← Pactbraid](PACTBRAID.md) · [Back to Research Index](README.md) · [Pactreason →](PACTREASON.md)
