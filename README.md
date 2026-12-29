# Isolation Creation

**Designed with Mars in mind. Built for Earth, just in case.**

An offline-first civilian learning environment, personal knowledge library, and formal protocol research project — built so people and independent communities can learn, build, repair, and cooperate even when the internet or cloud providers aren't there.

[![Live Website & Library](https://img.shields.io/badge/Website-Live_Project_Library-6b2d5c?style=for-the-badge)](https://isolation-creation-library.diib.chatgpt.site/)
[![Download Mac App](https://img.shields.io/badge/macOS_arm64-Download_Build_47_Preview-2f6f4e?style=for-the-badge)](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p47-practice-preview)
[![Pactweft Research](https://img.shields.io/badge/Research-Pactweft_Proof_Ledger-1f4e79?style=for-the-badge)](research/pactweft/PACTWEFT-FINAL-PASS-LEDGER.md)
[![Contribute](https://img.shields.io/badge/Contribute-Starter_Task_%231-555555?style=for-the-badge)](https://github.com/vmountainvalley/isolation-creation/issues/1)

🌐 **Website:** [**https://isolation-creation-library.diib.chatgpt.site/**](https://isolation-creation-library.diib.chatgpt.site/) ([Try the App](https://isolation-creation-library.diib.chatgpt.site/#try-app) · [Pactweft Research](https://isolation-creation-library.diib.chatgpt.site/#pactweft) · [Research Workflow](https://isolation-creation-library.diib.chatgpt.site/#pactweft-in-use) · [Public Library](https://isolation-creation-library.diib.chatgpt.site/#library))

---

## Try the Mac App (v0.1.0 Build 47 — Experimental Preview)

Download and try the native Apple Silicon macOS practice app locally — no account or internet required:

- **Download:** [**Release Notes & `P47-Exact-App.zip`**](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p47-practice-preview) (`2,008,013` bytes · SHA-256 `3cfdf68eb4445de56070db48e989da0a28e40a19053adc22abafde9c2bdca835`)
- **What you can try today:**
  - Browse and search **22 included articles** and track a reading list
  - Study with **36 flashcards** and worked arithmetic exercises
  - Create local **practice notebooks, checklists, and checkpoints** (persists across relaunches)
  - Customize appearance & text size, explore the **106-pack roadmap**, and browse contextual help

> [!NOTE]
> **Honest preview limits:** Build 47 is an **experimental local-only practice prerelease** for Apple Silicon (`arm64`) — **use invented practice data only**. It passed **21/21 scoped direct native GUI workflows** on macOS 27.0.1 (including cold relaunch and clean quit), but it is **ad-hoc signed (not notarized)**, not XCTest-qualified, and not production- or security-qualified. macOS may warn or block opening an unnotarized download — do not weaken system security settings. The 106 capability packs are a roadmap, and Pactweft protocols are **not** wired into Build 47. Full details in [STATUS.md](STATUS.md).

---

## Pactweft — Offline-First Protocol Research

[**Pactweft**](research/pactweft/README.md) explores the difference between **trusting somebody** and **having enough scoped, falsifiable evidence to trust a specific claim** — designed for both disconnected human communities and multi-AI engineering teams that cannot rely on a central authority or blind agreement:

| Protocol | What it explores | Guide |
| --- | --- | --- |
| **Pactbraid** | Offline group agreements, seat rosters, and conflicting-record accountability (`Pactcircle` / `Pactleague` concepts) | [PACTBRAID.md](research/pactweft/PACTBRAID.md) |
| **Pacttally** | Optional, off-by-default, strictly **non-monetary** mutual work receipts (cannot be traded, transferred, or buy votes) | [PACTTALLY.md](research/pactweft/PACTTALLY.md) |
| **Pactreason** | Bounded fail-closed inquiry — pin context, reject stale/duplicate claims, and stop honestly at `UNKNOWN` / `HOLD` | [PACTREASON.md](research/pactweft/PACTREASON.md) |

### Current Independently Checked Formal Evidence

| Track | Verifier | Verified Scope | Link |
| --- | --- | --- | --- |
| **Lean 4 Models** | Lean `4.37.1` (`-DwarningAsError=true`) | **12 / 12** strict active modules · `0` `sorryAx` · **48** direct importing semantic false controls rejected | [RESEARCH-STATUS.md](research/pactweft/RESEARCH-STATUS.md) |
| **Agda Mirrors** | Agda `2.9.0` (`--safe --without-K`) | **13 / 13** sealed `FINAL_PASS` constructive mirrors · `0` postulates · **67 / 67** `[UnequalTerms]` semantic false controls rejected | [PACTWEFT-FINAL-PASS-LEDGER.md](research/pactweft/PACTWEFT-FINAL-PASS-LEDGER.md) |
| **Agent Runtime Pilot** | Python `3.9+` POSIX stdlib (`normal` / `-O` / repeat) | `15/15` controls on Linux & macOS + `4/4` mutation controls killed (not native Windows-qualified) — running live across **OpenAI ChatGPT** (coordinator/builders) and **Google Antigravity** (independent native replayer & authorized public research publisher) | [research/pactweft-runtime/](research/pactweft-runtime/README.md) |
| **Offline Stress Test** | Bounded disconnection model | *Why Mars?* — how Pactbraid, Pacttally, and Pactreason behave under multi-minute/multi-day partitions | [EARTH-MARS-STRESS-TEST.md](research/pactweft/EARTH-MARS-STRESS-TEST.md) |

### How We Use Pactweft in Our Own Engineering

We coordinate separate AI model families using shared, replayable evidence rather than model agreement alone ([website walkthrough](https://isolation-creation-library.diib.chatgpt.site/#pactweft-in-use)):

- **Roles:** **OpenAI ChatGPT** coordinates assignments and builds research candidates; **Google Antigravity** independently replays exact candidate bytes on native proof checkers and acts as the sole authorized fail-closed public research publisher; the **human owner** defines scope and controls application releases separately.
- **What each protocol does live:**
  - **Pactbraid (single-writer custody):** Records assignment, writer, artifact, base revision, view, and lineage, retaining conflicting custody frames instead of silently overwriting them.
  - **Pacttally (two independent receipts):** Binds builder and independent replayer receipts to identical candidate bytes and occurrence without duplicate inflation; completion requires a separate scoped closure matching both receipts.
  - **Pactreason (bounded investigation):** Charges proposals before admission, applies a finite budget and two-round nonprogress rule, rejects protected or stale requests, and preserves honest `UNKNOWN / HOLD` (stopping does not disprove a claim).
- **Five-step evidence trail:** (1) *Define scope & admit* (pin revision/artifact/verifier/epoch, charge proposal, record one writer, retain external anchor before dispatch) → (2) *Build privately* (disjoint candidate + checksums on private Git staging) → (3) *Replay independently* (separate model family runs native checker + intended semantic negative controls, rejecting parser/missing-dependency/import errors as proof credit) → (4) *Bind & close* (bind exact builder + replayer receipts and retain anchor; one receipt is never enough) → (5) *Publish scoped result* (only sealed `FINAL_PASS` research copies to public `main`; unverified/`HOLD` candidates stay private; app releases remain human-controlled and separate).
- **Real `HOLD` → corrected successor case:** An early bounded-inquiry Agda candidate (`agda-bounded-inquiry-003`) failed native Agda parsing and was retained privately as `HOLD_UNKNOWN` with zero completion credit. Only its corrected successor (`agda-bounded-inquiry-003-r2`), which passed native `--safe --without-K` compilation and all `4/4` intended `[UnequalTerms]` semantic negative controls, was sealed (Anchor `33`) and published.

> [!IMPORTANT]
> **Implementation boundary & honest limits:** Code-enforced R2 checks (domain-tagged `PW1` binary frames, local hash-chained journal, external retained anchor, exact byte re-reads, precharged budgets, and conflict retention when the coordinator invokes the CLI) are distinct from cooperative operating norms (R2 never launches agents, isolates processes, or verifies real-world worker actions). This internal POSIX Python pilot does **not** establish OS-wide isolation, real cryptographic signatures, production consensus, actual work/intent, or cross-language formal equivalence. Native Windows qualification, safe automated `HOLD` retirement/recovery, and R3 token-efficiency measurement are **proposed, not qualified** — no token or cost savings are claimed. Independent human expert review is welcomed: [Pactbraid-J6-Human-Review.md](research/pactweft/Pactbraid-J6-Human-Review.md).

---

## Verify Locally in 30 Seconds

Run the zero-dependency Python runtime test suite (use a canonical non-symlink temp dir on macOS):

```sh
python3 -B research/pactweft-runtime/test_pactweft.py
python3 -B -O research/pactweft-runtime/test_pactweft.py
```

Or check the original root Lean 4.37.1 arithmetic modules:

```sh
lean --version
lean Thresholds.lean Allocation.lean ToyAccounting.lean
```

Every research folder carries a verifiable `SHA256SUMS` manifest ([`research/pactweft/SHA256SUMS`](research/pactweft/SHA256SUMS), [`research/pactweft-runtime/SHA256SUMS`](research/pactweft-runtime/SHA256SUMS), [`research/workflows/SHA256SUMS`](research/workflows/SHA256SUMS)).

---

## Repository Map

| Path | What's inside |
| --- | --- |
| [**Live Website**](https://isolation-creation-library.diib.chatgpt.site/) | Clean web reader for the Build 47 preview, Pactweft overview, and searchable public document library |
| [`research/pactweft/`](research/pactweft/README.md) | Plain-English protocol guides, verified Lean & Agda archives, Earth–Mars stress test, and sealed `FINAL_PASS` ledger |
| [`research/pactweft-runtime/`](research/pactweft-runtime/README.md) | Runnable local Python research-agent runtime (`pactweft_agent.py`), tests, independent replay receipts, and sealed anchors |
| [`research/workflows/`](research/workflows/README.md) | Cross-model verification playbooks, private-staging airlock workflow, and operating guidance |
| [`PROJECT.md`](PROJECT.md) · [`ROADMAP.md`](ROADMAP.md) · [`OWN-YOUR-CLOUD.md`](OWN-YOUR-CLOUD.md) | Long-term vision, 106-pack roadmap, and step-by-step guide to owning your own computing |
| [`TRUST-CORE.md`](TRUST-CORE.md) · [`TRUST-CORE-BUILDER.md`](TRUST-CORE-BUILDER.md) | Proposed local-first trust & post-quantum migration architecture (design only, not qualified) |
| [`STATUS.md`](STATUS.md) · [`LAB.md`](LAB.md) | Current Build 47 status plus complete historical P18–P28 evidence records |
| [`FILE-GUIDE.md`](FILE-GUIDE.md) · [`PROVENANCE-AND-LICENSE.md`](PROVENANCE-AND-LICENSE.md) | Guide to frozen root files, licenses, and exact distribution boundaries |

---

## Contribute

- **5-minute starter task (no coding required):** Find one unclear sentence in any public guide and post a clearer version in [**Issue #1**](https://github.com/vmountainvalley/isolation-creation/issues/1).
- **Use your own AI chat or local model:** See the [chat-first contribution workflow](CONTRIBUTOR-CHAT-WORKFLOW.md), [copy-ready prompts](CONTRIBUTOR-CHAT-PROMPTS.md), and [website contribution guide](https://isolation-creation-library.diib.chatgpt.site/#chat-contribute).
- **Formal methods / distributed systems / crypto reviewers:** Challenge our assumptions, missing premises, or counterexamples via [Pactbraid-J6-Human-Review.md](research/pactweft/Pactbraid-J6-Human-Review.md) and [REVIEW.md](REVIEW.md).

Read [DESIGN-PHILOSOPHY.md](DESIGN-PHILOSOPHY.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.

---

<details>
<summary><strong>Historical Archives, Learning Data Editions &amp; Predecessor Previews (P18–P28)</strong></summary>

All earlier source previews, frozen snapshots, and structured CC BY-SA 4.0 learning datasets remain preserved verbatim with exact SHA-256 identities:

- **Frozen root math snapshot (commit `5966491`):** [ZIP (55,317 B)](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Public-Research-5966491.zip) · SHA-256 `eacd17aa343069d251a755817c21e638809a692b10d64a3b7e577e654e00b4bd` · [historical manifest](https://github.com/vmountainvalley/isolation-creation/blob/596649187b0e37da4d113fb1c02d469773f9bfb3/SHA256SUMS) · [EVIDENCE.md](EVIDENCE.md) · [AGDA.md](AGDA.md) · [AGDA-REPLAY-RECEIPT.md](AGDA-REPLAY-RECEIPT.md).
- **22 original learning records (CC BY-SA 4.0 data files):** [ZIP (7,380 B)](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Original-Learning-22-CC-BY-SA-4.0.zip) · SHA-256 `6e6d1dee22171f5dd51165afd9b7dfde335eaf6ec789cd7a12b05a7783cdcd13`.
- **56 additional learning/practice records (CC BY-SA 4.0 data files):** [ZIP (13,092 B)](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-CC-BY-SA-4.0.zip) · SHA-256 `e66d2870f4806348d20d206f282faa4a0a3baef1fc4c003145de70057598fb60` · [file list](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-File-List.md).
- **Historical non-buildable source previews (read/comment only):** [P24 release](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p24-source-preview), [P26 civilian modules](P26-CIVILIAN-SOURCE-PREVIEW.md), [P28 standalone views](P28-CIVILIAN-SOURCE-PREVIEW.md), [PREVIEW-FILE-GUIDE.md](PREVIEW-FILE-GUIDE.md), and [CI-QA-TROUBLESHOOTING.md](CI-QA-TROUBLESHOOTING.md). Full P18–P28 check tables are preserved in [STATUS.md](STATUS.md).

</details>

---

## License & Attribution

- **Founder:** Vasiliy Ivanov · [LinkedIn](https://www.linkedin.com/in/vasiliy-s-ivanov) *(no employer affiliation or endorsement implied)*
- **Original proof code:** Apache-2.0 · **Original documentation:** CC BY-SA 4.0
- **Build 47 preview & separately scoped materials:** Governed by their explicit notices in [PROVENANCE-AND-LICENSE.md](PROVENANCE-AND-LICENSE.md). Mars is a resilience thought experiment; Isolation Creation is civilian software for Earth with no spaceflight or safety-critical qualification claimed.
