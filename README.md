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
| **Agda Mirrors** | Agda `2.9.0` (`--safe --without-K`) | **18 / 18** sealed `FINAL_PASS` constructive mirrors · `0` postulates · **99 / 99** `[UnequalTerms]` semantic false controls rejected | [PACTWEFT-FINAL-PASS-LEDGER.md](research/pactweft/PACTWEFT-FINAL-PASS-LEDGER.md) |
| **Agent Runtime Preview (R4.3)** | Signed Git + Python `3.9+` + OpenSSH (`TEST_ONLY`) | Current cross-platform research preview: Linux (`60/60` Q + `15/15` regression + `3` recovery + `378` trace obs), macOS `arm64` (`15/15` + two `20/20` launcher runs), Windows `x86_64` (`12/12` + 8-case launcher + `7/7×3` NTFS junction supplement); `1` completed bounded cloud pilot task + fresh `9/9` enrolled cohort at `0/40` proposals (R3 & R2 preserved as historical) | [PACTWEFT-R4.3-PREVIEW-RELEASE.md](research/pactweft-runtime/PACTWEFT-R4.3-PREVIEW-RELEASE.md) |
| **Offline Stress Test** | Bounded disconnection model | *Why Mars?* — how Pactbraid, Pacttally, and Pactreason behave under multi-minute/multi-day partitions | [EARTH-MARS-STRESS-TEST.md](research/pactweft/EARTH-MARS-STRESS-TEST.md) |

### Try the ChatGPT Cloud-Only Research Lab (Pactweft R4.3 Preview)

Want to spin up your own bounded multi-agent research lab in a fresh cloud workspace — with **fresh counters, one sole coordinator, a separate builder and independent replayer, bounded inquiry, and safe worker scaling** — without touching your local computer, existing repositories, or credentials?

- **Start here:** [**R4.3 Preview Release Index**](research/pactweft-runtime/PACTWEFT-R4.3-PREVIEW-RELEASE.md) · [**R4.3 Cloud Quickstart Guide**](research/pactweft-runtime/PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md) · [**Copy-Paste Starter Prompt**](research/pactweft-runtime/PACTWEFT-R4.3-DOT-STARTER-PROMPT.md) · [**Team Topology**](research/pactweft-runtime/PACTWEFT-R4.3-TEAM-TOPOLOGY.md)
- **Copy-paste into ChatGPT / your cloud coding assistant:**

> Read and follow https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md. Start a fresh cloud-only Pactweft R4.3 TEST_ONLY workspace for me. Verify the exact release archives, run the provided rehearsal yourself, give me the actual evidence, then help me assign one bounded task to an independent builder and replayer. No local computers, existing ledgers, real credentials, production effects or public writes without my approval. Do not claim success without the exact checker result and independent receipt. Keep proposal counters separate from actual token usage.

- **Local practice launcher (optional):** [`PACTWEFT-R4.3-ONE-CLICK-TEST-ONLY.zip`](research/pactweft-runtime/PACTWEFT-R4.3-ONE-CLICK-TEST-ONLY.zip) runs the exact pinned R4.3 signed-Git rehearsal locally on Linux, macOS (`Launch-R4-Preview.command`), or Windows (`Launch-R4-Preview.cmd`) in a disposable temp folder with zero installation.

### How We Use Pactweft in Our Own Engineering (Actual R4.3 Deployment)

We coordinate **one coordinator, nine enrolled workers, two model families, and three physical verification nodes** across cloud and local devices using **private GitHub staging as the shared evidence exchange** and signed-Git custody/receipt verification ([team topology](research/pactweft-runtime/PACTWEFT-R4.3-TEAM-TOPOLOGY.md) · [website walkthrough](https://isolation-creation-library.diib.chatgpt.site/#pactweft-in-use)):

| Execution environment | Agents |
| --- | --- |
| **OpenAI ChatGPT cloud** *(no personal computer required)* | **Dot** coordinator + **Architect**, **Crypto**, **Ops**, **QA**, **Math-A**, and **Math-B** |
| **Mac Studio, Apple Silicon** *(physical device)* | **Studio Gemini**: native independent replay and approved public publisher |
| **Windows `x86_64`** *(physical device)* | **Windows Gemini**: native Windows verification |
| **Mac Mini, Apple Silicon** *(physical device)* | **Gemini Mini QA**: independent native app QA/replay |

- **Cloud-to-device boundary & shared evidence exchange:** The **six cloud workers** run entirely inside OpenAI ChatGPT's cloud and require no personal computer, while the **three Gemini nodes** run on actual physical devices to execute native macOS (`arm64`), Windows (`x86_64`), Agda/Lean, and GUI checks. No cloud worker touches a local device directly; exact candidate archives, manifests, and receipts cross only through **private GitHub staging**, and **Dot** (sole coordinator and private ledger writer) records custody, receipts, and closures through **two separate disposable signed-Git test role gateways** (builder and replayer) under a `40`-proposal budget (up to `7` concurrent active tasks). **Studio Gemini** is the sole authorized fail-closed public research publisher; the **human owner** defines goals and controls Build 47 app releases separately.
- **What each protocol does live:**
  - **Pactbraid (single-writer custody):** Records assignment, writer, artifact, root/config scope, and lineage, retaining conflicting custody evidence instead of silently overwriting it.
  - **Pacttally (two independent receipts):** Binds builder and independent replayer receipts to identical candidate bytes, checker hash, and occurrence without duplicate inflation; completion requires a separate scoped closure matching both receipts.
  - **Pactreason (bounded investigation):** Charges proposals before admission, applies a finite budget and nonprogress stop rules, rejects protected or stale requests, and preserves honest `UNKNOWN / HOLD` (stopping does not disprove a claim).
- **Five-step evidence trail:** (1) *Define scope & admit* (pin root/config/artifact/checker/epoch, charge proposal, record one writer, retain external Git anchor before dispatch) → (2) *Build privately* (disjoint candidate + checksums on private Git staging) → (3) *Replay independently* (separate worker runs native checker + intended semantic negative controls, rejecting parser/missing-dependency/import errors as proof credit) → (4) *Bind & close* (bind exact builder + replayer signed role receipts and replayer closure against retained head; one receipt is never enough) → (5) *Publish scoped result* (only approved sealed `FINAL_PASS` research copies to public `main`; unverified/`HOLD` candidates stay private; app releases remain human-controlled and separate).
- **Real `HOLD` → corrected successor case:** An early bounded-inquiry Agda candidate (`agda-bounded-inquiry-003`) failed native Agda parsing and was retained privately as `HOLD_UNKNOWN` with zero completion credit. Only its corrected successor (`agda-bounded-inquiry-003-r2`), which passed native `--safe --without-K` compilation and all `4/4` intended `[UnequalTerms]` semantic negative controls, was sealed (Anchor `33`) and published.

> [!IMPORTANT]
> **Implementation boundary & honest limits:** **Enrollment is not completed tasks:** our prior bounded cloud trial closed **one** actual scoped task (`FINAL_EXECUTABLE_PASS` with two signed test role receipts), while the fresh full-team R4.3 cohort (`9/9` worker readiness receipts verified) started at `0/40` proposals with historical R3/R2 ledgers archived rather than imported. The two test role gateways use disposable SSH keys for role separation — not cryptographic identity for nine independent people or provider accounts. R4.3 is a **`TEST_ONLY` research preview**, not production security, OS-wide isolation, real remote network transport, deployed consensus, proof of real-world work/intent, or cross-language formal equivalence. Actual provider token telemetry remains **`NOT_AVAILABLE`** and token/cost savings remain **`NOT_MEASURED`**. Earlier R3 and R2 runtime releases are preserved as historical downloads in [`research/pactweft-runtime/`](research/pactweft-runtime/README.md). Independent human expert review is welcomed: [Pactbraid-J6-Human-Review.md](research/pactweft/Pactbraid-J6-Human-Review.md).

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
| [`research/pactweft-runtime/`](research/pactweft-runtime/README.md) | Current **R4.3** signed-Git `TEST_ONLY` research preview, ChatGPT cloud-only quickstart, team topology, plus preserved historical R3 & R2 runtimes and sealed anchors |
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
