# Pactweft & Pactbraid Research

> **DRAFT / RESEARCH ONLY.** Full J6-A and J6-B remain `NOT_PROVED` / `NOT_RUN`. No release authorization, security qualification, or production deployment is claimed. This documentation and archive bundle is separate from Isolation Creation application code and its QA.

---

## In Plain English (30-Second Version)

**The problem:** Imagine a disaster-response team, a rural co-op, a remote field crew, or a future Mars base with no reliable internet, central server, or bank. How could independent groups make accountable decisions, record acknowledged work without inventing a currency, and investigate hard problems without guessing?

**Three modular ideas (research umbrella: [Pactweft](PACTWEFT.md)):**

1. **Pactbraid v1 — the offline rulebook.** A shared constitution and seat roster with signed receipts for group decisions and bilateral agreements between independent groups (Chapter 14). Under its stated mathematical assumptions, specific conflicting record pairs provide evidence of a rule violation without requiring a complete history. Missing records alone never establish wrongdoing.
2. **Pacttally (Counters v1) — work receipts, not money.** Optional, off-by-default signed mutual work logs within one group (CTR-1/CTR-3/CTR-4). Receipts cannot be bought, sold, transferred, or cashed out, and never buy votes. A receipt records mutual acknowledgment, not proof that work occurred. Missing or inconsistent receipts stay `UNKNOWN / HOLD`.
3. **Pactreason (WhyIsWhy v1) — careful bounded inquiry.** A proposed fail-closed controller for running bounded checks, pinning exact source and verifier context, rejecting stale or duplicate claims, and stopping cleanly (`STOPPED_BLOCKED`) rather than pretending an unresolved question is settled. Stopping is not disproving.

**One rule across all three:** *Unknown stays unknown.* Missing data, stale context, conflicting observations, or failed verification never become `PASS`.

**Why the math matters:** Specific rules are checked with Lean 4.37.1, `--safe` Agda 2.9.0, and deterministic offline harnesses — including deliberate false controls that must fail for the right semantic reason.

---

## Start Here

| Guide | What it covers | Status / Boundary |
| --- | --- | --- |
| [**Pactweft — 3-Protocol Stack**](PACTWEFT.md) | Umbrella overview of Pactbraid, Pacttally (Counters v1), and Pactreason (WhyIsWhy v1), plus evidence table | Research umbrella only; not a 4th protocol |
| [**Why Mars? Offline Stress Test**](EARTH-MARS-STRESS-TEST.md) | Plain-English walkthrough of the bounded Earth–Mars 3-layer stress test and why it applies on Earth | Bounded research illustration |
| [**Dated Research Status (2026-12-28)**](RESEARCH-STATUS.md) | Current wave-by-wave status, independent native Lean 4.37.1 results, and `TRANSFER_PENDING` / `NOT_PROVED` items | Living status index |
| [**Pactcircle & Pactleague**](PACTCIRCLE-PACTLEAGUE-CONCEPT.md) | Design-only proposed modes for local communities and independent inter-community cooperation | `NOT_IMPLEMENTED` |
| [**Private Staging Across AI Families**](PRIVATE-STAGING-WORKFLOW.md) | The four-step build, independent-replay, fix, and explicit-promotion airlock workflow | Operating guidance |
| [**Operating Workflows (`../workflows/`)**](../workflows/README.md) | Adversarial verification playbook, Gate 1/2 staging workflow, and team operating model | Operating guidance (not code-enforced gates) |
| [**Why We Built This Way**](DESIGN-PHILOSOPHY.md) | "Vibe-verifying": learn by doing, challenge AI drafts, and let proof checkers decide | Philosophy & methodology |

---

## Directory Index (Current vs. Historical Archives)

Every non-manifest file in this folder is listed exactly once in [`SHA256SUMS`](SHA256SUMS) (`shasum -a 256 -c SHA256SUMS`). Checksums verify file identity, not mathematical truth.

### Current Evidence, Reviews & Inventories

| File | Purpose |
| --- | --- |
| [`RESEARCH-STATUS.md`](RESEARCH-STATUS.md) | Dated status index (Dec 28): Gate 2, Wave 1, Wave 2A/B/C, and independent Lean 4.37.1 replay summary |
| [`STATUS-INDEX.md`](STATUS-INDEX.md) | Immutable source/receipt identities, exact evidence classifications, and custody gaps |
| [`SCREENED-STAGING-INVENTORY.md`](SCREENED-STAGING-INVENTORY.md) | Exact source archive identities, individual manifests, evidence scope, and omissions |
| [`PACTBRAID-FOUR-REVIEW-RECONCILIATION-20261227.md`](PACTBRAID-FOUR-REVIEW-RECONCILIATION-20261227.md) | Four independent research perspectives, replay coverage, remaining disagreements, and primary literature |
| [`Pactbraid-J6-Human-Review.md`](Pactbraid-J6-Human-Review.md) | Unverified draft brief for independent human mathematical review (original scope preserved unchanged) |
| [`SHA256SUMS`](SHA256SUMS) | Complete 1-to-1 SHA-256 manifest for this directory |

### Sealed Research Archives (Current & Successors)

| Archive | Sidecar | Scope & Boundary |
| --- | --- | --- |
| [`WhyIsWhy-Gate2-Local-Adapter-Pilot.zip`](WhyIsWhy-Gate2-Local-Adapter-Pilot.zip) | [`.sha256`](WhyIsWhy-Gate2-Local-Adapter-Pilot.zip.sha256) | Pactreason Gate 2 offline local-readback adapter pilot (149 checks, 12 semantic negatives; isolated offline fixture only, **no live Factory/QA wiring**) |
| [`PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip) | [`.sha256`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip.sha256) | Sealed partial Lean candidate bundle originally labeled `NOT_RUN`; see [`RESEARCH-STATUS.md`](RESEARCH-STATUS.md) for exact independent Lean 4.37.1 pass/fail results (`DomainResilience.lean` compiled axiom-free; `BilateralReceiptResearch.lean` & `EpochRebindCandidate.lean` failed compilation, `NOT_PROVED`) |
| [`PACTBRAID-COUNTERS-R5-SCREENED-STAGING.zip`](PACTBRAID-COUNTERS-R5-SCREENED-STAGING.zip) | — | Counters R5 checker-integrity successor (14,375 checks under normal/`-O`, 36 mutations rejected; fixes R4 `assert`/source-hash issues) |
| [`PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip`](PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip) | — | C1 restoration classification R2 successor (580,800 ordered triples; explicit normal/`-O` checks and pinned inputs) |
| [`PACTBRAID-C1-PUBLIC-REPLAY-R2.zip`](PACTBRAID-C1-PUBLIC-REPLAY-R2.zip) | — | Self-contained C1 public derivative (250,668 bounded checks under normal/`-O`, stale-input/checker controls) |

### Preserved Historical Archives (Unchanged Originals)

| Archive | Notes |
| --- | --- |
| [`PACTBRAID-C1-SCREENED-STAGING.zip`](PACTBRAID-C1-SCREENED-STAGING.zip) | Original C1 typed finite math + paired Lean/Agda sources (not standalone without omitted private Gate 2 paper; use C1 Public Replay R2 above for fresh Python replay) |
| [`PACTBRAID-COUNTERS-R3-SCREENED-STAGING.zip`](PACTBRAID-COUNTERS-R3-SCREENED-STAGING.zip) | Counters R3 conditional arithmetic (11,073 bounded checks; Lean `UInt64` vs Agda `Nat`) |
| [`PACTBRAID-COUNTERS-R4-SCREENED-STAGING.zip`](PACTBRAID-COUNTERS-R4-SCREENED-STAGING.zip) | Historical Counters R4 typed context/rate hygiene (42 Lean + 42 Agda examples, 16 semantic false controls each; preserved unchanged — use R5 above for fresh Python replay) |
| [`Pactbraid-F3-R3-Screened-Workcopy.zip`](Pactbraid-F3-R3-Screened-Workcopy.zip) | Original screened F3-R3 workcopy with nested manifest (standalone full-J6 replay remains `BLOCKED / NOT_RUN`) |
| [`Pactbraid-Checked-Research.zip`](Pactbraid-Checked-Research.zip) | Earlier, narrower snapshot of F3-R3 preserved for provenance (not additional proof credit) |

---

## Core Architecture & Open Research Questions

### Frozen Core Specifications (Normative Names Unchanged)

1. **Pactbraid v1 — offline group constitution.** Defines each group's seat roster, accountable group decisions, and bilateral agreements between groups (Chapter 14). The checked J6-C1 core establishes two-record accountability under explicit finite-model assumptions and axiom-free persistence of positive record-pair witnesses when observations are extended. This is **not** a proof of binding votes, real-world attribution, no-framing, or full J6.
2. **Counters v1 (`Pacttally`) — optional mutual work-receipt engine.** Off by default, strictly non-monetary and non-transferable within one group (CTR-1/CTR-3/CTR-4: no money, payment claim, or buying votes). Fail-closed: period- and scope-bound receipts, duplicate rejection, overflow-safe arithmetic within stated bounds, and `UNKNOWN` when evidence is incomplete. Internal work accounting plugs into VOT-9/10/11; the checked Counters R4 model in Lean 4.37.1 and `--safe` Agda 2.9.0 establishes scoped mathematical claims, not a production receipt engine or qualified governance.
3. **WhyIsWhy v1 (`Pactreason`) — bounded fail-closed inquiry controller.** Separates evidence from authorization, pins exact raw source revision and trusted verifier context, bounds stagnation and proposal loops, and requires immutable snapshots or enforced fencing before crediting a result. Gate 1/2 offline prototypes are isolated research artifacts with **no live Factory, QA, or app wiring**.

### Open Research Within Pactbraid v1

- **J6-A (complete supplied mathematical information):** Under a precise, independently reviewable finite mathematical model, which conclusions follow from its stipulated observations, initial boundary, order, and evidence? The relevant definitions and central implication remain unresolved; the existing weighted theorem assumes positive evidence and coverage rather than establishing them.
- **J6-B (surviving information):** What can an observer conclude from an incomplete surviving collection, and what must remain unknown? Subjective trust and incomplete observation are not equivalent, and absence from a supplied collection is not independently affirmative evidence of an event or failure. No new theorem or scientific novelty is asserted.
- **Abstract continuity:** The checked generic fold theorem uses an arbitrary supplied initial state and a supplied total deterministic step. It is not a real recovery guarantee and does not show that filtering observations preserves state.

### Future Concept — Bilateral Work-Exchange Agreements (`NOT_IMPLEMENTED`)

Alongside Chapter 14 bilateral agreements, a separate layer is envisioned for direct offline work exchange between parties or communities (for example, IT support for legal review) using tamper-evident mutually signed receipts with no central intermediary. This concept is separate from internal Counters governance (VOT-9/10/11), is **`NOT_IMPLEMENTED`** and unqualified, and leaves real-world legal, tax, and contract obligations outside the software.

### Explicit Limits

No binding voting, shared spendable balance, demonstrated consensus, production cryptographic guarantee, operational security, or application qualification. No historical completeness, currentness, actual attribution, or misconduct inference. Independent AI source review and external reported replays are not qualified human acceptance.

Next priority: independent mathematical review of precise assumptions and scope, then genuine evidence reproducibility. Do not accumulate generic proofs merely to increase counts.

---

<details>
<summary><strong>Historical Reproducibility & Integrity Corrections (Dec 27–28, preserved verbatim in substance)</strong></summary>

#### Custody & Historical J6 Note
The original screened F3-R3 workcopy ZIP (`Pactbraid-F3-R3-Screened-Workcopy.zip`) is unchanged with its original nested manifest. The retained legacy `Pactbraid-Checked-Research.zip` is an earlier, narrower snapshot of the F3-R3 workcopy, not additional proof credit. Exact source transfer for the older full J6 archive remains unavailable; standalone replay of the full earlier J6 package remains **BLOCKED / NOT_RUN**. No unavailable source is reconstructed from a description. The December 28 C1 public derivative below separately enables a self-contained bounded Python replay; it does not reconstitute the unavailable full-J6 source.

#### Counters R4 → R5 Checker-Integrity Correction
The December 27 checker review identified two genuine issues in the historical Counters R4 Python harness: optimization-sensitive `assert` comparisons and a receipt field that echoed a caller-supplied source hash. There is no evidence the earlier observed runs used optimization or that the separate Lean/Agda proofs failed. R4 and its original receipt are preserved; use the separately versioned [`PACTBRAID-COUNTERS-R5-SCREENED-STAGING.zip`](PACTBRAID-COUNTERS-R5-SCREENED-STAGING.zip) for fresh bounded replay. R5 checks its actual source and independently pinned inputs/coverage, compares explicitly regardless of Python optimization (`-O`), and increments counts only after success. Six producer runs each checked 14,375 cases with zero disagreements and the same canonical receipt under normal and `-O` Python; all 36 controlled mutation invocations rejected. An independent replay matched the canonical receipt in both modes and rejected stale-source and wrong-expected controls. All 23 prior Lean/Agda files remain unchanged (`NOT_RUN` for fresh native formal replay in R5).

#### C1 Restoration Classification R2 Successor
[`PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip`](PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip) clarifies the earlier bounded result. Among 580,800 ordered marker/old/new triples under supplied freshness, 5,952 admitted cross-boundary pairs are pair-free, 564,608 are structural `HOLD` (33,600 raw-pair-positive), and 10,240 are `UNKNOWN` for missing closure (old aggregated `HOLD` count was 574,848). Zero admitted positive cross-boundary pairs follows from the stipulated rank and matching citation conditions in this bounded domain. Independent old-pair evidence can remain present under added compliant observations regardless of whether a new candidate is admitted, `UNKNOWN`, or held; nine classification and five retention controls distinguish these axes. R2 enforces unconditional checks under `-O` and explicitly pins source/dependency bytes. Independent replay matched normal/`-O` output byte for byte and rejected re-pinned wrong fixture and stale source controls. No actual restoration, no-framing, general history, cryptographic, or full J6 result.

#### C1 Public Replay R2 Successor
[`PACTBRAID-C1-PUBLIC-REPLAY-R2.zip`](PACTBRAID-C1-PUBLIC-REPLAY-R2.zip) provides a self-contained screened specification, checker, normal/`-O` replay instructions, source mapping, original 13 proof/fingerprint files, and raw synthetic outputs. Only metadata on two lines of the 9,292-byte private historical specification was redacted; its mathematical text and 5,889-byte evaluator body are unchanged. The new input is separately pinned, not claimed byte-identical to the withheld original. Two fresh producer runs each performed 250,668 bounded checks with zero failures and the same canonical mathematical payload as the historical receipt (excluding input/runtime metadata), and all four stale-input/checker controls rejected in normal and `-O` modes. Independent review verified spec byte mapping, evaluator equivalence by exact source region, normal/`-O` payload equality, and repeated stale-input, stale-checker, and re-pinned arithmetic expectation failures. This is a reproducibility correction, not a new Lean/Agda proof, external exhibit replay, no-framing theorem, or claim of full J6 or novelty.

</details>

---

[← Back to Repository Home](../../README.md) · [Operating Workflows →](../workflows/README.md)
