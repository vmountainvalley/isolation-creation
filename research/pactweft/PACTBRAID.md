# Pactbraid — Offline Group Agreements & Accountability

> **DRAFT / RESEARCH ONLY.** Full J6-A and J6-B remain `NOT_PROVED` / `NOT_RUN`. Pactbraid is a bounded mathematical and design study, not a deployed network protocol, binding governance system, or cryptographic security qualification.

---

## In Plain English

Imagine a disaster-response crew, a rural co-op, a remote field team, or an isolated habitat with **no reliable internet, no central server, and no global live quorum**. Messages arrive late, out of order, or not at all.

How can a group still follow a shared rulebook — and detect when someone breaks it — without assuming everyone can see the full history?

**Pactbraid** models a group rulebook built around four simple ideas:

1. **Explicit seat roster and rules.** Every independent group owns its own roster of seats and its own constitutional rules. No outside central server is required.
2. **Structured decision records.** Proposals, acknowledgments, and decisions are represented as structured records referencing prior state.
3. **Conflicting record pairs as positive evidence.** Under Pactbraid's explicit mathematical assumptions, two specific mutually incompatible records can serve as self-contained evidence of a rule violation — even when an observer only has a partial slice of history.
4. **Silence is never proof of guilt.** Missing records, disconnected nodes, or delayed messages stay `UNKNOWN / HOLD`. Absence from a partial view never establishes wrongdoing or consent.

Independent groups can also form **bilateral agreements** (Chapter 14) directly with each other without merging their membership, voting power, or trust roots.

---

## How the Model Works

### 1. Accountability Without Complete History (C1 Core)
- Given a fixed unique weighted roster, supplied structural validity, and citation closure, the checked **J6-C1** finite model defines exact conditions under which a pair of records forms an adverse witness.
- **Persistence under growth:** Adding more observations later cannot erase a valid positive record-pair witness already observed (axiom-free persistence in the finite model).
- **No false certainty on partial views:** If required closure or context is missing, the verdict stays `UNKNOWN / HOLD` instead of silently rounding to `PASS`.

### 2. Multi-Partition Merge & Order-Independent Verdict Determinism
- Offline groups split and reconnect unpredictably. Bounded multi-partition merge research (3 and 4 partitions, reported `19,721` allocations, `399,576` packet arrival schedules, `799,152` verdict comparisons) tested whether arrival order changes the verdict.
- **Result under the stated premise:** Whenever two sites hold the **exact same final evidence set and evaluation context**, they converge deterministically (`0` discrepancies). When evidence sets differ, verdicts can differ — and adding previously missing conflicting evidence can validly shift `MATCH -> UNKNOWN` (reported `12,168` times).
- **Critical boundary:** Equal evidence implying equal verdicts does **not** establish eventual evidence delivery across disconnected participants.

### 3. Bilateral Agreements Between Independent Groups (Chapter 14)
- Two autonomous communities (see [Pactcircle & Pactleague](PACTCIRCLE-PACTLEAGUE-CONCEPT.md)) can record a scoped bilateral agreement without creating a global ruler or shared quorum.
- Each group retains local sovereignty even while disconnected.

### 4. Restoration Classification & Offline Key/Epoch Rebind (Checked Models)
- **Restoration classification (R2):** Across `580,800` ordered marker/old/new triples under supplied freshness, the bounded model separates admitted pair-free cross-boundary candidates (`5,952`), structural `HOLD` (`564,608`, including `33,600` raw-pair-positive), and `UNKNOWN` for missing closure (`10,240`), confirming that prior independent adverse witnesses remain visible regardless of how new candidates are classified.
- **Offline key/epoch rebind & conditional no-framing (strict Lean `4.37.1` & sealed Agda `2.9.0`):** `EpochRebindCandidate.lean` (R2, `3/3` FC), `RestoreMarkInterval.lean` (R2, axiom-free, `6/6` FC), `ConditionalNoFraming.lean` (R3, `4/4` FC), and `ComposedAccountableIdentity.lean` (`5/5` FC) — alongside sealed Agda `2.9.0` mirrors `agda-accountable-identity-002` (`4/4`) and `r3-provenance-role-lineage-018` (`7/7`) — formally compose local compliance, fresh restore anchors, and certified lineage, AND explicitly prove key-custody transcript indistinguishability (`noExactCustodyClassifier`) and stale-restore self-framing (`lostHistoryIsBad`). Real signature unforgeability and exclusive key custody remain external premises.

---

## What Is Checked vs. What Is `NOT_PROVED` (2026-12-28)

| Area | Current Verified / Reported Evidence | Explicit Boundary |
| --- | --- | --- |
| **Root arithmetic foundations** | 26 original statements checked in Lean `4.37.1` (`Thresholds.lean`, `Allocation.lean`, `ToyAccounting.lean`) and `--safe` Agda `2.9.0` | Narrow arithmetic foundations only; not a protocol |
| **C1 typed finite math & Public Replay R2** | `250,668` bounded checks under normal and `-O` Python (`0` failures), stale-input and stale-checker controls rejected ([`PACTBRAID-C1-PUBLIC-REPLAY-R2.zip`](PACTBRAID-C1-PUBLIC-REPLAY-R2.zip)) | Bounded synthetic derivative; not no-framing, real crypto, or full J6 |
| **C1 restoration classification R2** | `580,800` ordered triples under normal and `-O` Python, classification and retention controls verified ([`PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip`](PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip)) | Bounded synthetic domain; not universal restoration or live recovery |
| **Multi-partition merge (Wave 2B)** | Producer-reported `399,576` arrival schedules, `0` discrepancies under equal final evidence/context | Original Wave 2B script `TRANSFER_PENDING`; equal-evidence determinism ≠ eventual evidence delivery |
| **Conditional no-framing & composed identity** | Strict Lean `4.37.1` PASS (`0` `sorryAx`): `ConditionalNoFraming` R3 (`4/4` FC), `RestoreMarkInterval` R2 (axiom-free, `6/6` FC), `EpochRebindCandidate` R2 (`3/3` FC), `ComposedAccountableIdentity` (`5/5` FC). Sealed Agda `2.9.0` mirrors: `002` (`4/4`), `018` (`7/7`). | Abstract `AuthenticFor` attribution & external freshness premises; `ConditionalNoFraming` & `RestoreMarkInterval` have no standalone Agda mirror yet; no real Ed25519/PQC crypto or exclusive key-custody enforcement |
| **Raw-byte canonical framing, anchor recovery & merge closure** | Strict Lean `4.37.1` PASS (`0` `sorryAx`): `RawByteCanonicalCodec` R2 (`7/7` FC), `CanonicalDomain` (`3/3` FC), `EvidenceLatticeAndClosure` R2 (`5/5` FC). Sealed Agda `2.9.0` mirrors: `001` (`6/6`), `004` (`4/4`), `007` (`4/4`), `008` (`6/6`), `011` (`4/4`), `022` (`6/6`). | Lab-only bounded codec & finite set models; frozen v1 wire unchanged; no mechanized Lean ↔ Agda equivalence |
| **Full J6-A & J6-B** | Open formal research questions (complete supplied info vs. surviving incomplete info) | **`NOT_PROVED` / `NOT_RUN`** |

---

## Sealed Archives & Related Reading

- **Current replayable archives:** [`PACTBRAID-C1-PUBLIC-REPLAY-R2.zip`](PACTBRAID-C1-PUBLIC-REPLAY-R2.zip) · [`PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip`](PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip) · [`PACTWEFT-FINAL-PASS-LEDGER.md`](PACTWEFT-FINAL-PASS-LEDGER.md)
- **Preserved historical archives:** [`PACTBRAID-C1-SCREENED-STAGING.zip`](PACTBRAID-C1-SCREENED-STAGING.zip) · [`Pactbraid-F3-R3-Screened-Workcopy.zip`](Pactbraid-F3-R3-Screened-Workcopy.zip) · [`Pactbraid-Checked-Research.zip`](Pactbraid-Checked-Research.zip)
- **Part of the Pactweft stack:** [Pactweft Overview](PACTWEFT.md) · [Pacttally (Work Receipts)](PACTTALLY.md) · [Pactreason (Bounded Inquiry)](PACTREASON.md) · [Earth–Mars Stress Test](EARTH-MARS-STRESS-TEST.md) · [Dated Research Status](RESEARCH-STATUS.md)

---

## Explicit Limits

Pactbraid does **not** establish binding voting, distributed consensus, eventual network message delivery, real-world identity attribution, Ed25519 or post-quantum cryptographic security, live networking, recovery freshness, independent human expert peer review, comparative novelty over existing systems, or Isolation Creation application qualification.

[← Back to Research Index](README.md) · [Pacttally →](PACTTALLY.md) · [Pactreason →](PACTREASON.md)
