# Pactweft Research (`research/pactweft/`)

> **DRAFT / RESEARCH ONLY.** Full J6-A and J6-B remain `NOT_PROVED` / `NOT_RUN`. No release authorization, security qualification, or production deployment is claimed. This documentation and archive bundle is separate from Isolation Creation application code and its QA.

---

## In Plain English (30-Second Version)

**The problem:** Imagine a disaster-response team, a rural co-op, a remote field crew, or a future Mars base with no reliable internet, central server, or bank. How could independent groups make accountable decisions, record acknowledged work without inventing a currency, and investigate hard problems without guessing?

**Three modular protocols (research umbrella: [Pactweft](PACTWEFT.md)):**

1. [**Pactbraid**](PACTBRAID.md) — **the offline rulebook.** A shared constitution and seat roster with signed receipts for group decisions and bilateral agreements between independent groups (Chapter 14). Under its stated mathematical assumptions, specific conflicting record pairs provide evidence of a rule violation without requiring a complete history. Missing records alone never establish wrongdoing.
2. [**Pacttally**](PACTTALLY.md) — **work receipts, not money.** Optional, off-by-default signed mutual work logs within one group (`CTR-1`/`CTR-3`/`CTR-4`). Receipts cannot be bought, sold, transferred, or cashed out, and never buy votes. A receipt records mutual acknowledgment, not proof that work occurred. Missing or inconsistent receipts stay `UNKNOWN / HOLD`.
3. [**Pactreason**](PACTREASON.md) — **careful bounded inquiry.** A proposed fail-closed controller for running bounded checks, pinning exact source and verifier context, rejecting stale or duplicate claims, and stopping cleanly (`STOPPED_BLOCKED`) rather than pretending an unresolved question is settled. Stopping is not disproving.

**One rule across all three:** *Unknown stays unknown.* Missing data, stale context, conflicting observations, or failed verification never become `PASS`.

## What We're Learning (And Why We Run It Live on Our Own Agents)

We're learning the difference between **trusting somebody** and **having enough evidence to trust a specific claim**:

- **Merge without blind trust:** Two disconnected groups can combine their records without counting the same contribution twice or automatically trusting each other.
- **Missing evidence is never a yes — or an accusation:** A final decision requires matching, scoped evidence. Absence stays `UNKNOWN`.
- **Signatures are not intent or custody:** Even a valid cryptographic signature cannot by itself prove who actually controlled the key or that somebody intended an action.
- **Stopping is not disproving:** A stopped investigation does not mean no solution exists — it means the evidence or finite budget ran out.
- **Safe `HOLD` retirement & crash recovery:** Running Pactweft live across **two independent AI model families** (OpenAI ChatGPT as cloud coordinator & research builders; Google Antigravity on local hardware as independent native proof referee and fail-closed auto-publisher) surfaced a real systems problem: evidence can survive disagreement, **and** an unresolved `HOLD` needs a safe way to retire without laundering into a `PASS` or refunding spent budget — alongside crash/restart anchor recovery. Both properties are now formally modeled and checked below (`HoldLifecycle` and `ExternalAnchorRecovery`).

Instead of letting one LLM tell another LLM *"looks good to me,"* every research claim must pass **real proof checkers** (**12 / 12** strict Lean `4.37.1` modules with `48` direct semantic false controls, plus **11 / 11** sealed `--safe --without-K` Agda `2.9.0` constructive mirrors with **`53 / 53`** `[UnequalTerms]` semantic false controls) before entering [`PACTWEFT-FINAL-PASS-LEDGER.md`](PACTWEFT-FINAL-PASS-LEDGER.md).

### What We're Already Getting Out of Pactweft Today (Live Internal Pilot)

Running [`pactweft_agent.py`](../pactweft-runtime/README.md) live across our own multi-AI research workflow already produces concrete, auditable engineering benefits:

- **Pactbraid → zero silent custody collisions:** Every assignment pins one writer, one base commit, and an externally retained ledger anchor before dispatch. Conflicting ownership claims cannot silently overwrite each other.
- **Pacttally → zero unverified work credit:** A work receipt only closes (`FINAL_PASS`) after both the builder and an independent cross-model native proof replayer verify the exact same archive SHA-256 (**11 / 11** sealed public Agda closures so far). When a candidate hit a real Agda operator-precedence parse bug (`agda-bounded-inquiry-003`), Pactweft automatically held it at **`HOLD_UNKNOWN` (zero credit)** until a clean 1-line R2 repair passed native compilation and all 4 semantic false controls.
- **Pactreason → bounded budgets & no fake certainty:** Every admitted proposal is charged against a finite budget *before* work starts — failed attempts cannot be silently wiped to look free or turn into `PASS`. Incomplete evidence stays `HOLD` / private while sealed `FINAL_PASS` artifacts publish automatically through a fail-closed gate.

*(Observed inside our internal research-agent pilot `INTERNAL_AGENT_RUNTIME_PILOT_R2`; not a claim of real cryptographic enforcement, production consensus, or application qualification.)*

---

## Start Here

| Guide | What it covers | Status / Boundary |
| --- | --- | --- |
| [**Sealed `FINAL_PASS` Public Ledger**](PACTWEFT-FINAL-PASS-LEDGER.md) | Live auto-published index of all **11 / 11** sealed `--safe --without-K` Agda `2.9.0` mirrors (**53 / 53** `[UnequalTerms]` controls) and retained closure anchors | Live fail-closed public ledger |
| [**Pactweft — 3-Protocol Stack**](PACTWEFT.md) | Umbrella overview connecting Pactbraid, Pacttally, and Pactreason, plus evidence table | Research umbrella only; not a 4th protocol |
| [**Pactbraid — Offline Agreements**](PACTBRAID.md) | Full guide to rosters, conflicting record pairs, multi-partition merge, and Chapter 14 bilateral agreements | Bounded math checked; J6-A/B & no-framing `NOT_PROVED` |
| [**Pacttally — Mutual Work Receipts**](PACTTALLY.md) | Full guide to optional non-monetary work receipts, `CTR-1/3/4` rules, R3–R5 models, and bilateral exchange concept | Bounded R4/R5 checked; bilateral exchange `NOT_IMPLEMENTED` |
| [**Pactreason — Bounded Inquiry**](PACTREASON.md) | Full guide to fail-closed verification control, snapshot/fencing custody, duplicate/stagnation caps, and Gate 1/2 pilots | Isolated offline pilots; **no live Factory/QA wiring** |
| [**Why Mars? Offline Stress Test**](EARTH-MARS-STRESS-TEST.md) | Plain-English walkthrough of the bounded Earth–Mars 3-layer stress test and why it applies on Earth | Bounded research illustration |
| [**Dated Research Status (2026-12-28)**](RESEARCH-STATUS.md) | Complete scoreboard: **12/12 strict Lean `4.37.1` modules**, `48` direct semantic false controls, verified runtime pilot, and `NOT_PROVED` limits | Living status index |
| [**Pactweft Agent Runtime (`../pactweft-runtime/`)**](../pactweft-runtime/README.md) | Runnable Python CLI (`pactweft_agent.py`) independently replayed on Linux & macOS (`15/15` normal/`-O`/repeat, `4/4` mutants killed), governing internal research admission | `INTERNAL_AGENT_RUNTIME_PILOT_R2` (not production/app) |
| [**Pactcircle & Pactleague**](PACTCIRCLE-PACTLEAGUE-CONCEPT.md) | Design-only proposed modes for local communities and independent inter-community cooperation | `NOT_IMPLEMENTED` |
| [**Private Staging Across AI Families**](PRIVATE-STAGING-WORKFLOW.md) | The four-step build, independent-replay, fix, and explicit-promotion airlock workflow | Operating guidance |
| [**Operating Workflows (`../workflows/`)**](../workflows/README.md) | Adversarial verification playbook, Gate 1/2 staging workflow, and team operating model | Operating guidance (not code-enforced gates) |
| [**Why We Built This Way**](DESIGN-PHILOSOPHY.md) | Learn by doing, challenge AI drafts, and let proof checkers decide | Philosophy & methodology |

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
| [`PACTWEFT-COMPOSED-ACCOUNTABLE-IDENTITY-CANDIDATE.zip`](PACTWEFT-COMPOSED-ACCOUNTABLE-IDENTITY-CANDIDATE.zip) | [`.sha256`](PACTWEFT-COMPOSED-ACCOUNTABLE-IDENTITY-CANDIDATE.zip.sha256) | **Strict Lean 4.37.1 PASS (`5/5` FC):** `ComposedAccountableIdentity` (importing R3 `ConditionalNoFraming`), proving conditional no-framing across restore + lineage AND key-custody indistinguishability (`noExactCustodyClassifier`) + stale-restore self-framing |
| [`PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip) | [`.sha256`](PACTWEFT-WAVE4-R2-REPAIR-CANDIDATES.zip.sha256) | **Strict Lean 4.37.1 PASS (`16/16` FC):** `BoundedDurableInquiry` R2 (`4/4` FC), `EvidenceLatticeAndClosure` R2 (`5/5` FC), and `RawByteCanonicalCodec` R2 (`7/7` FC) |
| [`PACTWEFT-CONDITIONAL-NO-FRAMING-R3-CANDIDATE.zip`](PACTWEFT-CONDITIONAL-NO-FRAMING-R3-CANDIDATE.zip) | [`.sha256`](PACTWEFT-CONDITIONAL-NO-FRAMING-R3-CANDIDATE.zip.sha256) | **Strict Lean 4.37.1 PASS (`4/4` FC):** `ConditionalNoFraming` R3 (`11/11` theorems, `0` `sorryAx`) |
| [`PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip) | [`.sha256`](PACTWEFT-WAVE3-R2-REPAIR-CANDIDATES.zip.sha256) | **Strict Lean 4.37.1 PASS:** `RestoreMarkInterval` R2 (axiom-free, `6/6` FC) and `DistributedCertainty` R2 (`3/3` internal `Prop` + `3/3` Boolean FC) |
| [`PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip`](PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip) | [`.sha256`](PACTWEFT-WAVE3-FOUR-LANE-CANDIDATES.zip.sha256) | **Strict Lean 4.37.1 PASS (`7/7` FC):** `CanonicalDomain` (`3/3` FC) and `OwnReceiptPersistence` (`4/4` FC) *(R1 `RestoreMarkInterval` & `DistributedCertainty` superseded by Wave 3 R2 above)* |
| [`PACTWEFT-CROSS-STACK-NONLAUNDERING-CANDIDATE.zip`](PACTWEFT-CROSS-STACK-NONLAUNDERING-CANDIDATE.zip) | [`.sha256`](PACTWEFT-CROSS-STACK-NONLAUNDERING-CANDIDATE.zip.sha256) | **Strict Lean 4.37.1 PASS (`3/3` FC):** `CrossStackNonLaundering` (missing/stale evidence never launders into `researchPass` or `rawPair`) |
| [`PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip`](PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip) | [`.sha256`](PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip.sha256) | **Strict Lean 4.37.1 PASS (`7/7` FC):** `BilateralReceiptResearch` R2 (`4/4` FC) and `EpochRebindCandidate` R2 (`3/3` FC) |
| [`PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip`](PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip) | [`.sha256`](PACTREASON-GATE2-LOCAL-ADAPTER-PILOT.zip.sha256) | Pactreason Gate 2 offline local-readback adapter pilot (`149` checks, `12` semantic negatives; isolated offline fixture only, **no live Factory/QA wiring**) |
| [`PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip) | [`.sha256`](PACTWEFT-WAVE1-2-PARTIAL-NATIVE-CANDIDATES.zip.sha256) | Sealed earlier partial bundle: `DomainResilience.lean` compiled axiom-free (`1/1` FC); original R1 compile-fail candidates preserved unchanged and superseded by `PACTWEFT-LEAN-R2-REPAIR-CANDIDATES.zip` above |
| [`PACTTALLY-R5-SCREENED-STAGING.zip`](PACTTALLY-R5-SCREENED-STAGING.zip) | — | Pacttally R5 checker-integrity successor (`14,375` checks under normal/`-O`, `36` mutations rejected; fixes R4 `assert`/source-hash issues) |
| [`PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip`](PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip) | — | Pactbraid C1 restoration classification R2 successor (`580,800` ordered triples; explicit normal/`-O` checks and pinned inputs) |
| [`PACTBRAID-C1-PUBLIC-REPLAY-R2.zip`](PACTBRAID-C1-PUBLIC-REPLAY-R2.zip) | — | Self-contained Pactbraid C1 public derivative (`250,668` bounded checks under normal/`-O`, stale-input/checker controls) |

### Preserved Historical Archives (Unchanged Originals)

| Archive | Notes |
| --- | --- |
| [`PACTBRAID-C1-SCREENED-STAGING.zip`](PACTBRAID-C1-SCREENED-STAGING.zip) | Original C1 typed finite math + paired Lean/Agda sources (not standalone without omitted private Gate 2 paper; use C1 Public Replay R2 above for fresh Python replay) |
| [`PACTTALLY-R3-SCREENED-STAGING.zip`](PACTTALLY-R3-SCREENED-STAGING.zip) | Pacttally R3 conditional arithmetic (11,073 bounded checks; Lean `UInt64` vs Agda `Nat`) |
| [`PACTTALLY-R4-SCREENED-STAGING.zip`](PACTTALLY-R4-SCREENED-STAGING.zip) | Historical Pacttally R4 typed context/rate hygiene (42 Lean + 42 Agda examples, 16 semantic false controls each; preserved unchanged — use R5 above for fresh Python replay) |
| [`Pactbraid-F3-R3-Screened-Workcopy.zip`](Pactbraid-F3-R3-Screened-Workcopy.zip) | Original screened F3-R3 workcopy with nested manifest (standalone full-J6 replay remains `BLOCKED / NOT_RUN`) |
| [`Pactbraid-Checked-Research.zip`](Pactbraid-Checked-Research.zip) | Earlier, narrower snapshot of F3-R3 preserved for provenance (not additional proof credit) |

---

## Open Research & Explicit Limits

- **J6-A (complete supplied mathematical information):** Unresolved under a finite mathematical model; existing weighted theorem assumes positive evidence and coverage.
- **J6-B (surviving information):** What follows from an incomplete surviving collection and what must remain `UNKNOWN`. Absence is never affirmative evidence of wrongdoing.
- **Abstract continuity:** Generic fold theorem uses an arbitrary supplied initial state and deterministic step; not a real recovery guarantee.
- **Bilateral work-exchange agreements (`NOT_IMPLEMENTED`):** Separate future concept for direct offline work exchange between independent circles with local records and no pooled balance or money; see [`PACTTALLY.md`](PACTTALLY.md).
- **Explicit limits:** No binding voting, shared spendable balance, demonstrated consensus, production cryptographic guarantee, operational security, or application qualification. Independent AI source review and external reported replays are not qualified human acceptance.

---

<details>
<summary><strong>Historical Reproducibility & Integrity Corrections (Dec 27–28, preserved verbatim in substance)</strong></summary>

#### Custody & Historical J6 Note
The original screened F3-R3 workcopy ZIP (`Pactbraid-F3-R3-Screened-Workcopy.zip`) is unchanged with its original nested manifest. The retained legacy `Pactbraid-Checked-Research.zip` is an earlier, narrower snapshot of the F3-R3 workcopy, not additional proof credit. Exact source transfer for the older full J6 archive remains unavailable; standalone replay of the full earlier J6 package remains **BLOCKED / NOT_RUN**. No unavailable source is reconstructed from a description. The December 28 C1 public derivative below separately enables a self-contained bounded Python replay; it does not reconstitute the unavailable full-J6 source.

#### Pacttally R4 → R5 Checker-Integrity Correction
The December 27 checker review identified two genuine issues in the historical Pacttally R4 Python harness: optimization-sensitive `assert` comparisons and a receipt field that echoed a caller-supplied source hash. There is no evidence the earlier observed runs used optimization or that the separate Lean/Agda proofs failed. R4 and its original receipt are preserved; use the separately versioned [`PACTTALLY-R5-SCREENED-STAGING.zip`](PACTTALLY-R5-SCREENED-STAGING.zip) for fresh bounded replay. R5 checks its actual source and independently pinned inputs/coverage, compares explicitly regardless of Python optimization (`-O`), and increments counts only after success. Six producer runs each checked 14,375 cases with zero disagreements and the same canonical receipt under normal and `-O` Python; all 36 controlled mutation invocations rejected. An independent replay matched the canonical receipt in both modes and rejected stale-source and wrong-expected controls. All 23 prior Lean/Agda files remain unchanged (`NOT_RUN` for fresh native formal replay in R5).

#### Pactbraid C1 Restoration Classification R2 Successor
[`PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip`](PACTBRAID-C1-RESTORE-CLASSIFICATION-R2-SCREENED.zip) clarifies the earlier bounded result. Among 580,800 ordered marker/old/new triples under supplied freshness, 5,952 admitted cross-boundary pairs are pair-free, 564,608 are structural `HOLD` (33,600 raw-pair-positive), and 10,240 are `UNKNOWN` for missing closure (old aggregated `HOLD` count was 574,848). Zero admitted positive cross-boundary pairs follows from the stipulated rank and matching citation conditions in this bounded domain. Independent old-pair evidence can remain present under added compliant observations regardless of whether a new candidate is admitted, `UNKNOWN`, or held; nine classification and five retention controls distinguish these axes. R2 enforces unconditional checks under `-O` and explicitly pins source/dependency bytes. Independent replay matched normal/`-O` output byte for byte and rejected re-pinned wrong fixture and stale source controls. No actual restoration, no-framing, general history, cryptographic, or full J6 result.

#### Pactbraid C1 Public Replay R2 Successor
[`PACTBRAID-C1-PUBLIC-REPLAY-R2.zip`](PACTBRAID-C1-PUBLIC-REPLAY-R2.zip) provides a self-contained screened specification, checker, normal/`-O` replay instructions, source mapping, original 13 proof/fingerprint files, and raw synthetic outputs. Only metadata on two lines of the 9,292-byte private historical specification was redacted; its mathematical text and 5,889-byte evaluator body are unchanged. The new input is separately pinned, not claimed byte-identical to the withheld original. Two fresh producer runs each performed 250,668 bounded checks with zero failures and the same canonical mathematical payload as the historical receipt (excluding input/runtime metadata), and all four stale-input/checker controls rejected in normal and `-O` modes. Independent review verified spec byte mapping, evaluator equivalence by exact source region, normal/`-O` payload equality, and repeated stale-input, stale-checker, and re-pinned arithmetic expectation failures. This is a reproducibility correction, not a new Lean/Agda proof, external exhibit replay, no-framing theorem, or claim of full J6 or novelty.

</details>

---

[← Back to Repository Home](../../README.md) · [Operating Workflows →](../workflows/README.md)
