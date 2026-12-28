# Pactweft Research Status Index (2026-12-28)

**DRAFT / RESEARCH ONLY — STATUS OF DECEMBER 28, 2026.**
No release authorization and no live Factory/QA/application wiring. Research publication does not authorize production use. All prior checked math archives listed in `SHA256SUMS` remain unchanged. Every unretrieved source, proof candidate, or archive below is explicitly marked **`TRANSFER_PENDING`** until its actual bytes arrive in staging and pass independent verification.

## Plain-English Summary

Across the three-protocol **Pactweft** research stack — [**Pactbraid**](PACTBRAID.md) (offline agreements), [**Pacttally**](PACTTALLY.md) (non-monetary work receipts), and [**Pactreason**](PACTREASON.md) (bounded fail-closed inquiry) — the research team has completed its bounded offline checks for the Gate 2 local adapter and Waves 1 and 2.

What is **not** done yet: transfer of all source candidates and complete independent replay. One partial native-source archive has been staged and independently compiled; its exact results are recorded below. No claim of real-world cryptography, live QA automation, or deployed software follows.

## Dated Status Index (2026-12-28)

| Track | Artifact / Transfer Status | Producer-Reported Bounded Status *(not independently replayed)* | Explicit Boundaries (`NOT_RUN` / `NOT_PROVED`) |
| --- | --- | --- | --- |
| **Gate 2 — Pactreason offline adapter** | **STAGED** (`PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip`, `65,829` bytes, SHA-256 `dbade469910fbafd7c56db6ee1c6146626c83fba1a945c12208f1f4ddd420d2c` + `.sha256` file staged in this directory) | Producer reports `149` checks passing in `normal`, `-O`, and `repeat` modes, `12` semantic negatives caught, and wrong-expected controls rejected. | Independent offline replay tracked separately (not claimed as a live qualification). **NO LIVE WIRING** to Factory, QA, or application code. |
| **Wave 1 — Pactbraid `no-framing` & Cross-Stack Composition** | `TRANSFER_PENDING` (exact Lean candidate sources being gathered; no fabricated Agda counterparts) | C1 `no-framing` and cross-stack conditional composition are paper/source candidates; cross-stack bounded symbolic model passed `19/19` controls. | Paper-only, **`NOT_PROVED` / `NOT_RUN`** in native Lean/Agda; no real attribution, cryptographic verification, or interoperability claim. |
| **Wave 1 — Offline Key/Epoch Rebind & Bilateral Work Exchange** | **PARTIAL SOURCE STAGED** (both Lean candidates; original model scripts `TRANSFER_PENDING`) | Epoch rebind passed `15/15` bounded checks and rejected `4` negative controls. Bilateral work exchange passed `16/16` checks and rejected `5` negative controls. | **`NOT_PROVED` / `NOT_IMPLEMENTED`**; no v1 key-management extension, real revocation guarantee, cross-group issuance, pooled balance, money, transfer, or voting rights. |
| **Wave 1 — Inquiry Tracks (Distributed, Sufficient Evidence, Stopping/Pivot)** | **PARTIAL SOURCE STAGED** (`DomainResilience.lean`); remaining sources `TRANSFER_PENDING` | Fixed-observation closure, minimum sufficient evidence, and bounded stopping/pivot rules produced source/paper candidates. | See separate native replay below; remaining native proof execution **`NOT_RUN`**; `STOPPED_BLOCKED` is not `DISPROVED`; no universal performance or wall-clock claims. |
| **Wave 2A — Canonical Wire Shape & Domain Separation** | `TRANSFER_PENDING` | Restricted lab-only canonical byte shape and domain separation passed `27/27` symbolic checks and rejected `15` token-transplant negatives. | Real Ed25519 verification, source authenticity, actual cryptographic security, and production parser **`NOT_RUN` / `NOT_PROVED`**. Frozen hybrid-signature rules and original protocol namespace remain unchanged. |
| **Wave 2B — Multi-Partition Merge (3/4 Partitions)** | `TRANSFER_PENDING` (focused Lean candidate + `4` proposed importing false controls) | Checked `19,721` allocations, `399,576` packet arrival schedules, and `799,152` independent verdict comparisons with `0` discrepancies when the final evidence set and evaluation context match. Unequal evidence can yield different verdicts; `MATCH -> UNKNOWN` observed `12,168` times. | Focused Lean candidate and `4` importing false controls **`NOT_RUN`**. No real network or production claim. |
| **Wave 2C — Minimal Pactreason QA Observation Contract** | `TRANSFER_PENDING` | `40/40` synthetic checks distinguishing runner-initialization failure, missing/stale/conflicting evidence, crash, incomplete cleanup, and custody loss. Complete observation never means QA `PASS`. | Real runner integration, provenance, durable budget, and zero-click operation **`NOT_RUN`**. No actual QA or app change. |

## Independent native replay of partial source archive (December 28)

[PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip), SHA-256 `3c2b483a1bbb8f380be291a52b21712513598c1d08a6997bc056927945a935c5`, remains sealed as originally labeled `NOT_RUN`. The independent reviewer subsequently reported native Lean 4.37.1 compilation and importing controls against that exact archive (12/12 internal hashes verified; zero targeted privacy hits). This is a dated reviewer result summary, not an archive of complete raw compiler logs.

| Exact file | Reported native result | Boundary |
| --- | --- | --- |
| `DomainResilience.lean` | **LEAN CHECKED / PROVED under stated premises**: exit 0, 8 named theorem/fixture declarations, zero axioms and zero sorryAx reported. `DomainResilienceFalse1.lean`: exit 1 for the intended semantic false proposition. | No Agda mirror, real evidence provenance, cryptography or production claim. |
| `BilateralReceiptResearch.lean` | **COMPILE FAIL / NOT_PROVED**: exit 1; line 56:8 unexpected colon; line 86:29 invalid field `mutual` on `Ready d`; `missingLeftAck` depends on sorryAx in the failed candidate. | Controls 1–4 failed on missing import, not semantic rejection. |
| `EpochRebindCandidate.lean` | **COMPILE FAIL / NOT_PROVED**: exit 1; line 106:19–22 application type mismatch in `pairRequiresBoth`; sorryAx in the failed candidate. | Controls 1–3 failed on missing import, not semantic rejection. |

No failures are erased or counted as green. Corrections require separate versioned successors and fresh native checks. Agda counterparts and the remaining inquiry and Wave 2 original sources are `TRANSFER_PENDING` / `NOT_RUN`.

## Prior Checked Archives (Unchanged)

All previously staged and verified research files in this directory — including `DESIGN-PHILOSOPHY.md`, `PACTWEFT.md`, `Pactbraid-J6-Human-Review.md`, `STATUS-INDEX.md`, and all checked `PACTBRAID-*` / `Pactbraid-*` archives — remain byte-identical and verified by `SHA256SUMS`.

## Pending Transfer & Verification Gate

1. No `TRANSFER_PENDING` item above is claimed as a staged artifact, native proof, or independent pass until its actual bytes are committed/transferred, its SHA-256 is independently matched, and native Python / Lean 4 / `--safe` Agda checks are executed and recorded.
2. Private staging and integrity review are separate from public promotion, human expert review, security qualification, and production release.
