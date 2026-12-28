# Pactweft Research Status Index (2026-12-28)

**DRAFT / RESEARCH ONLY — STATUS OF DECEMBER 28, 2026.**
No release authorization, security qualification, or live Factory/QA/application wiring. Research publication does not authorize production use. All prior checked archives listed in `SHA256SUMS` remain unchanged. Every unretrieved historical source remains explicitly marked **`TRANSFER_PENDING`** until its actual bytes arrive and pass independent verification.

---

## Plain-English Summary

Across the three-protocol **Pactweft** research stack — [**Pactbraid**](PACTBRAID.md) (offline agreements), [**Pacttally**](PACTTALLY.md) (non-monetary work receipts), and [**Pactreason**](PACTREASON.md) (bounded fail-closed inquiry) — **12 active Lean `4.37.1` modules** have now passed independent strict native compilation (`-DwarningAsError=true`, `0` `sorryAx`, standard Lean core axioms only) with **48 direct importing semantic false-control rejections** (plus 3 separate Boolean fixture rejections and 3 internal `Prop` refutations on `DistributedCertainty`), alongside **`DomainResilience.lean`** (axiom-free, `1/1` direct semantic rejection).

In addition, the isolated local **Pactweft Agent Runtime Pilot (`INTERNAL_AGENT_RUNTIME_PILOT_R2`, [`research/pactweft-runtime/`](../pactweft-runtime/README.md))** passed independent cross-platform replay on Linux (`Python 3.12.16`) and macOS (`Python 3.9.6`) — `15/15` checks under normal, `-O`, and repeat modes, `0` AST `assert`s, and `4/4` semantic mutants killed under `-O` — and has been activated for our **internal private research-agent admission workflow** (keeping the Isolation Creation application, QA, Factory, and frozen v1 specifications completely separate and untouched).

What is **not** established: Agda `--safe` mirrors for Waves 1–4, real Ed25519/post-quantum cryptographic signatures, live networking, human peer review, or production/application release qualification.

---

## Independently Verified Native Lean `4.37.1` Scoreboard (`12 / 12` Strict Active Modules + `DomainResilience`)

Toolchain: `Lean (version 4.37.1, arm64-apple-darwin24.6.0, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)` with `-DwarningAsError=true`, `0` `sorryAx`, and every importing false control run separately (`Tactic 'decide' proved that the proposition ... is false`).

| Sealed Archive (`SHA-256`) | Module | Strict `-DwarningAsError=true` | Direct Semantic Controls | Core Result & Explicit Boundary |
| --- | --- | --- | --- | --- |
| [`PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip) (`9bac4981...0fbe3b3`) | **`BilateralReceiptResearch.lean`** (R2) | **PASS (`0`)** | **4 / 4 REJECT** | Non-monetary scoped bilateral work-receipt contract & no cross-group duplicate; `NOT_IMPLEMENTED` runtime, no money/transfers/votes. *(Supersedes R1 compile fail preserved in partial archive.)* |
| [`PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip) (`9bac4981...0fbe3b3`) | **`EpochRebindCandidate.lean`** (R2) | **PASS (`0`)** | **3 / 3 REJECT** | Authenticated same-lineage bridge holds `UNKNOWN`/`incomparable` when lineage/bridge missing; abstract oracle only, no real key-management extension. *(Supersedes R1 compile fail.)* |
| [`PACTWEFT-CROSS-STACK-NONLAUNDERING-CANDIDATE.zip`](PACTWEFT-CROSS-STACK-NONLAUNDERING-CANDIDATE.zip) (`b4238a50...6fbaa44`) | **`CrossStackNonLaundering.lean`** | **PASS (`0`)** | **3 / 3 REJECT** | Missing or stale receipt in any required layer forces `HOLD` — no laundering into `researchPass` or `rawPair`. Abstract model only. |
| [`PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip`](PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip) (`c12499b2...561fa058`) | **`CanonicalDomain.lean`** | **PASS (`0`)** | **3 / 3 REJECT** | Injectivity of three abstract typed length-delimited fields (`List Symbol`). Not a real wire parser or collision-resistance proof. |
| [`PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip`](PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip) (`c12499b2...561fa058`) | **`OwnReceiptPersistence.lean`** | **PASS (`0`)** | **4 / 4 REJECT** | Distinct positive receipt breaks provisional matching sum; exact duplicate replay preserves scoped ledger without inflation. |
| [`PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip) (`ce0279ea...5a11387`) | **`RestoreMarkInterval.lean`** (R2) | **PASS (`0`)** *(axiom-free)* | **6 / 6 REJECT** | Cross-restore bad-pair exclusion under fresh same-participant mark & literal intervening citation + stale-mark self-framing counterexample. Freshness remains external. |
| [`PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip) (`ce0279ea...5a11387`) | **`DistributedCertainty.lean`** (R2) | **PASS (`0`)** | `3/3` internal `Prop` refutations + `3/3` Boolean fixture rejections *(separate `ControlsR2` without general equivalence bridge)* | Nonempty common surviving hypotheses all affirmative; empty/missing evidence never certifies affirmation. |
| [`PACTWEFT-CONDITIONAL-NO-FRAMING-R3-CANDIDATE.zip`](PACTWEFT-CONDITIONAL-NO-FRAMING-R3-CANDIDATE.zip) (`61b00d59...23f0946`) | **`ConditionalNoFraming.lean`** (R3) | **PASS (`0`)** | **4 / 4 REJECT** | Derives two-record `¬ BadPair` from legal local signing history + explicit honest attribution (`AuthenticFor`). Does not establish cryptographic unforgeability or exclusive key custody. |
| [`PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip) (`d7677af1...013e56d3`) | **`BoundedDurableInquiry.lean`** (R2) | **PASS (`0`)** | **4 / 4 REJECT** | Exact finite proposal-charge bound under trusted non-rollback anchor, indistinguishable-prefix honesty (`STOPPED_BLOCKED ≠ no solution`), and balanced adaptive positive/negative finite cost witnesses. No OS wall-clock claim. |
| [`PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip) (`d7677af1...013e56d3`) | **`EvidenceLatticeAndClosure.lean`** (R2) | **PASS (`0`)** | **5 / 5 REJECT** | ACI evidence-set merge, extensional determinism under identical `(evidence, policy, seal)`, sticky positive witness under growth, non-monotone provisional sum, and closure-required finality (`none` seal → `unknown`). |
| [`PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip) (`d7677af1...013e56d3`) | **`RawByteCanonicalCodec.lean`** (R2) | **PASS (`0`)** | **7 / 7 REJECT** | Total raw-byte (`List UInt8`) `encode`/`decode` round-trip, canonical uniqueness (`decode bs = some p → encode p = bs`), rejection of non-canonical/trailing/out-of-range bytes, and cross-domain tag separation. Lab-only; frozen v1 unchanged. |
| [`PACTWEFT-COMPOSED-ACCOUNTABLE-IDENTITY-CANDIDATE.zip`](PACTWEFT-COMPOSED-ACCOUNTABLE-IDENTITY-CANDIDATE.zip) (`0dc619ee...f7d01805`) | **`ComposedAccountableIdentity.lean`** (importing R3 `ConditionalNoFraming`) | **PASS (`0`)** | **5 / 5 REJECT** | Composes legal local history + exact restored anchor + certified lineage (`composedNoBadPair`) AND proves key-custody transcript indistinguishability (`noExactCustodyClassifier`) + stale-restore self-framing (`lostHistoryIsBad`). |
| [`PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip) (`3c2b483a...5a935c5`) | **`DomainResilience.lean`** | **PASS (`0`)** *(axiom-free)* | **1 / 1 REJECT** | Observations surviving loss of trusted source domains (`8` declarations). *(Original failed R1 `BilateralReceiptResearch` and `EpochRebindCandidate` inside this sealed ZIP remain preserved unchanged; superseded by R2 above.)* |

---

## Verified Local Runtime & Adapter Pilots (Offline / Internal Research Only)

| Artifact | Verification Status | Explicit Boundary |
| --- | --- | --- |
| [**Pactweft Agent Runtime R2 (`research/pactweft-runtime/`)**](../pactweft-runtime/README.md) (`pactweft_agent.py`, SHA-256 `61597868...dc84fb0`) | **INDEPENDENTLY VERIFIED PASS (`INTERNAL_AGENT_RUNTIME_PILOT_R2`)**: `15/15` checks passing in `normal`, `-O`, and `repeat` modes on both Linux (`Python 3.12.16`) and macOS (`Python 3.9.6`, canonical non-symlink `TMPDIR`); `0` AST `assert`s; `4/4` semantic mutants killed under `-O`; macOS symlink-root fail-closed confirmed (`HOLD / ROOT_PATH`). Activated for internal private research-agent admission workflow. | Pure local evidence/admission ledger for private research coordination only. Does not launch processes, access the network, verify cryptographic signatures, or establish production/QA/app qualification. See [`STUDIO-INDEPENDENT-REPLAY-RECEIPT-20261228.md`](../pactweft-runtime/STUDIO-INDEPENDENT-REPLAY-RECEIPT-20261228.md). |
| [`PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip`](PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip) (`65,829` B, SHA-256 `dbade469...d420d2c`) | **INDEPENDENTLY VERIFIED PASS (Isolated Offline Fixture)**: Producer `149` checks (`normal`/`-O`/`repeat`), `12` semantic negatives, wrong-expected controls rejected. Independent macOS replay confirmed unmodified archive fails closed (`HOLD`) on host binary mismatch and passes `149/149` + `12/12` once re-pinned in isolated scratch. | Isolated disposable fixture only. **NO LIVE WIRING** to Factory, QA, or Isolation Creation application code. |

---

## Remaining `TRANSFER_PENDING` / `NOT_RUN` / `NOT_PROVED` Items

| Track | Current Status | Explicit Boundary |
| --- | --- | --- |
| **Agda `2.9.0` (`--safe --without-K`) mirrors for Waves 1–4** | **`NOT_RUN`** | Prior root arithmetic + Pacttally R4 + C1 core have `--safe` Agda checks; the 12 newer Lean modules above are Lean-only pending independent Agda mirrors. |
| **Historical Wave 2A/B/C & inquiry original scripts** (`Q1Closure`, `MinimumEvidence`, `InquiryStop`, `PartialReceiptJoin`, Wave 2B `399,576`-schedule script, Wave 2C `40/40` QA observer script) | **`TRANSFER_PENDING`** | Original files unretrieved; never reconstructed from summaries. Core mathematical properties were freshly formalized and proved in `RawByteCanonicalCodec`, `EvidenceLatticeAndClosure`, `DistributedCertainty`, and `BoundedDurableInquiry` above. |
| **Real Ed25519 / hybrid ML-DSA (FIPS 204) cryptography & live P2P networking** | **`NOT_PROVED` / `NOT_IMPLEMENTED`** | SHA-256 byte pins and abstract attribution premises do not establish cryptographic signature security or network safety. |
| **Full J6-A, J6-B, human academic peer review & production qualification** | **`NOT_PROVED` / `NOT_RUN`** | Independent AI-family verification and native Lean/Agda replays do not replace human peer review, security audits, or application release qualification. |

---

## Prior Checked Archives (Unchanged)

All previously published and verified research files in this directory — including `DESIGN-PHILOSOPHY.md`, `PACTWEFT.md`, `Pactbraid-J6-Human-Review.md`, `STATUS-INDEX.md`, and all prior checked `PACTBRAID-*` / `PACTTALLY-*` / `Pactbraid-*` archives — remain byte-identical and verified by `SHA256SUMS`.
