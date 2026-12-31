# Isolation Creation

**Designed with Mars in mind. Built for Earth, just in case.**

**Local-first research and software-building. Cloud workspaces are today's proving ground.**

The project is designed for a computer you own, with an offline technical library, local AI and verifiable evidence. Today we use authorized cloud workspaces and native verification because the local models and tooling for the next research workflow are not qualified yet. The long-term goal is to do the same useful work offline, without requiring permanent cloud access.

[![Live Public Witness](https://ic.fiveninesconsulting.net/v1/badge/pw-ad6227faf5a2302daba08384.svg)](https://ic.fiveninesconsulting.net/v1/receipts/pw-ad6227faf5a2302daba08384)
[![R18 Cold Audit](https://img.shields.io/badge/Cold_Audit_R18-HOLD_%C2%B7_0_MUST__FIX-d97706?style=for-the-badge)](research/pactweft-r5-release/J6-R18-Cold-Audit-Findings.md)
[![Verify Frozen Release CI](https://github.com/vmountainvalley/isolation-creation/actions/workflows/verify-r5-release.yml/badge.svg)](https://github.com/vmountainvalley/isolation-creation/actions/workflows/verify-r5-release.yml)
[![Live Website & Library](https://img.shields.io/badge/Website-Live_Project_Library-6b2d5c?style=for-the-badge)](https://isolation-creation-library.diib.chatgpt.site/)
[![Download Mac App](https://img.shields.io/badge/macOS_arm64-Download_Build_47_Preview-2f6f4e?style=for-the-badge)](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p47-practice-preview)
[![Contribute](https://img.shields.io/badge/Contribute-Starter_Task_%231-555555?style=for-the-badge)](https://github.com/vmountainvalley/isolation-creation/issues/1)

**V** is the solo developer behind Isolation Creation and Pactweft. [See how he checks AI-assisted work](https://isolation-creation-library.diib.chatgpt.site/solo-builder/).

🔐 **Maintainer-operated Public Witness (Cloud KMS P-256 + GCS WORM):** [**https://ic.fiveninesconsulting.net**](https://ic.fiveninesconsulting.net) ([R18 Release Receipt `pw-ad6227faf5a2302daba08384`](https://ic.fiveninesconsulting.net/v1/receipts/pw-ad6227faf5a2302daba08384) · [Offline Verifier](https://ic.fiveninesconsulting.net/verify_witness.py))

🌐 **Website:** [**https://isolation-creation-library.diib.chatgpt.site/**](https://isolation-creation-library.diib.chatgpt.site/) ([Try the App](https://isolation-creation-library.diib.chatgpt.site/#try-app) · [Pactweft Research](https://isolation-creation-library.diib.chatgpt.site/#pactweft) · [Research Workflow](https://isolation-creation-library.diib.chatgpt.site/#pactweft-in-use) · [Public Library](https://isolation-creation-library.diib.chatgpt.site/#library))

**Project discussion/contact:** [u/Isolation-Creation on Reddit](https://www.reddit.com/user/Isolation-Creation/). This dedicated new project account is separate from personal Reddit activity.

---

## Frozen Pactweft R5.11 + Wave 10 R2 Release (Cold-Audited at R18)

**Overall R18 cold-audit verdict: HOLD (not production-qualified).** Two tracks CONCUR (Runtime and Tests); three tracks remain on external-facts HOLD (Proofs, Auth & controls, Receipts). Zero MUST_FIX and zero packet-fixable HOLDs. This is the frozen audit verdict, not a claim that later CI or witness evidence closes the proof assumptions.

The latest verified protocol release is frozen verbatim in [**`research/pactweft-r5-release/`**](research/pactweft-r5-release/README.md) and independently replayed on GitHub Actions CI ([workflow](.github/workflows/verify-r5-release.yml)):

- **Formal Proofs (`Wave 10 R2`, Lean 4.37.1 + Agda `--safe --without-K`):** `254/254` Lean theorems (`0 sorryAx`, standard axioms only), `8/8` Agda positive modules (`0` warnings, `0` postulates), `36/36` single-fault negative controls (`18` per stack), and `6/6` projected-gate local-copy mutants.
- **Hardened Authority Engine (`R5.11`, `TEST_ONLY` / `R5_DEV_ONLY`):** `CONCUR` on both Runtime and Tests in [**Cold Audit R18**](research/pactweft-r5-release/J6-R18-Cold-Audit-Findings.md) (`0 MUST_FIX` across all 5 tracks, `0` packet-fixable `HOLD`s). Verified across 4 parallel isolated runs (`3x -I -S -B` + `1x -I -S -O -B`), `339/339` subchecks per run, `30/30` active `validate_transition` checks.
- **Cryptographic Provenance:** Audited source commit `a443d956520756869f8104dc81cc23d722a42e4f` -> receipts commit `36179c5fa746cd68c71a87344e4fcb84bd3379b8`, signed with persistent snapshot key `SHA256:M+n0ScWg8oKNxfRKU304c14vhgyZ5Z+BaQ0vt5SGwLw` and anchored via Cloud KMS P-256 receipt [`pw-ad6227faf5a2302daba08384`](https://ic.fiveninesconsulting.net/v1/receipts/pw-ad6227faf5a2302daba08384).

The public witness service is operated by the project maintainer in the same operator domain. It uses a non-exportable Cloud KMS P-256 key (SOFTWARE protection level; private key never leaves GCP Cloud KMS) and GCS WORM storage (operator-reported configuration); key non-exportability does not make the operator an independent third-party organization. The existing R18 receipt verifies SSHSIG attestation, not proof compilation or live deployment. Independently hosted GitHub Actions replay is separate; GitHub Artifact Attestations using public Sigstore/Rekor are proposed by the wrapper CI update and remain NOT_RUN until the public workflow completes and the attestations are verified.

**Toolchain label:** The frozen `verify_wave10_r2.py` retains its audited output filename `agda_2.9.0_wave10_r2_raw.txt` to preserve all 77 manifest entries. The filename is not evidence of the executed version. Studio native replay used Agda 2.9.0; Ubuntu CI run 52694347622 detected Agda 2.8.0. The updated workflow prints and publishes the actual detected versions on each run.

<details>
<summary><strong>Explicit Scope &amp; Outside Assumptions (R18 Cold Audit)</strong></summary>

- **Closed-log completeness (`ClosureSound`):** Without `ClosureSound`, the closed proof gate alone accepts a truncated signed log. Signer honesty and what signers observe are external assumptions.
- **Canonical log form (`ScopeUnique`):** `ScopeUnique` compares logs as exact lists; real scope checks must normalize/deduplicate logs into one canonical form.
- **Instance &amp; observation mapping:** `ScopeUnique` binds instances under a fixed policy, domain, and observation id; real slot-to-domain and vote-to-instance mapping are external premises.
- **Unsigned proof-gate release conditions:** In the abstract proof gates, `effectsSettled`, `custodySettled`, `writer`, and `verifier` are independent outside premises; in the R5.11 runtime, `effects_verified`, `custody_settled`, and verifier identity are carried inside SSHSIG-signed reviewer receipts.
- **Prior lock rule &amp; operational custody:** Equivalence of the commit-vote prior lock to R4's external lock rule, live key custody, append-only remote enforcement, and production deployment remain separate operational qualifications beyond `R5_DEV_ONLY` / `TEST_ONLY`.

</details>

---

## One developer, many models

[![One developer, many models. When you build solo with AI, who checks the work?](assets/solo-builder-1280x640.png)](https://isolation-creation-library.diib.chatgpt.site/solo-builder/)

In the [Pactweft research workflow](research/pactweft-runtime/README.md#L32-L42), one AI model prepares a candidate. A separate model runs a checker on the same files. V decides what ships in the Mac app.

One Agda proof failed to parse. The first draft stayed on hold. The revision added two parentheses on line 202 and kept all four deliberately false claims unchanged. The [replay report](research/pactweft-runtime/agda-bounded-inquiry-003-r2.studio-replayer-evidence.md#L27-L65) shows why Agda accepted the revision and rejected each false claim. Only that proof earned credit. The separate R18 audit remains **HOLD**.

[Read the solo developer’s story](https://isolation-creation-library.diib.chatgpt.site/solo-builder/)

---

## What is available and what is next

- **Public Mac practice preview:** Isolation Creation Build 47 remains the separate Apple Silicon practice prerelease with its own exact app and scoped QA evidence. No new app release or integrated Pactweft/local-model execution is implied.
- **Public Pactweft R4.3:** cross-platform TEST_ONLY research preview and independent cloud-only starter are available. Begin with a fresh private workspace and verify exact release checksums and scoped receipts. No existing ledger migration, production identity or live network operation is qualified.
- **Historical R5 DEV predecessor (not the frozen R5.11 release):** one known-byte TEST_ONLY pilot completed twelve role reviews, one implementation and two matching acknowledgments. Linux exact compatibility fixture passed 25/25 controls and 118 operations per mode (normal, optimized, repeat). A macOS predecessor passed 25/25 per mode, not the exact Linux successor. Windows passed 21/21 environment controls but stopped after 15/25 fixture controls and 87 completed operations per mode at signature armor; file-mode signing repair and independent native replay are required. R4.3 remains a historical public preview; the frozen R5.11 research runtime is now public separately. No production qualification or savings claim.
- **Full R5 Research & Design (active R5.11 development; integrated end-to-end QA NOT_RUN):** one scoped action should produce four matching Markdown documents and a safe evidence ZIP after a bounded question and source selection. Actual independent cloud run, unknown-output semantic checker, native platform and local model integration require separate qualification.

### Research & Design: four useful outputs, one coherent revision

1. Product Design — requirement, alternatives, evidence, scope and risks.
2. Implementation Plan — architecture, dependencies, ownership, build sequence and non-vacuous acceptance.
3. Research Value and Savings — actual unique findings, all attempts and observed time/usage; hypothetical avoided rework clearly distinguished from measured net savings.
4. Exact Implementation Runbook — selected environment, versioned syntax, expected result, negative controls and actionable HOLD/recovery. Proposed commands are not verified just because they are written down.

The proposed evidence ZIP contains all four exact current-revision documents, safe authorized authored material/actual receipts where available, README and manifest. Late findings from exact command research must update every affected document; retain a deduplicated finding record and re-review the changed revision. No stale document mixing, fabricated evidence, private credentials, or unshared source. A missing independent role or checker leaves draft or scoped locally checked status, not accepted work. A Research & Design request does not authorize arbitrary command execution, code build, deployment or publication. Actual token savings and net comparative speed are not established.

A future cloud-only starter will reference a real verified public versioned guide. It must work in a new unrelated user's own authorized private workspace, no personal computer, existing deployment, private repo or inherited credentials. Exact fresh cloud four-document and ZIP run and independent evidence are a full-release gate, not delivered by the current DEV checks. The native local-only Mac workflow requires its own exact build, GUI QA, approved local model catalog and actual inference qualification. Keep public R4.3 starter links and Mac download unchanged until a qualified successor is published.


---

## Next Mac research station — design roadmap, not released

- **Research and design:** four aligned documents plus evidence ZIP; actual independent checks and exact command acceptance.
- **Offline school and library:** original/rights-cleared programming, math, formal methods (Lean/Agda), protocol engineering, networking, GitLab/CD, Nautobot, security and recovery, and education/reference packs. No live infrastructure integration is implied.
- **Machine learning school:** foundations, retrieval, data, model evaluation and qualified local adapter training; small 2–5B and 5–10B training/inference tiers, larger inference candidates; optional compatible local engines including Splash/oMLX, separately qualified. SSD streaming for inference is not proof of training offload.
- **Private library:** explicit drag/drop/chooser, bounded preview, preserve originals and provenance, local search and citations; separate training/export/research consent and rights.
- **Circle inference:** default-off, separately scoped peer offering and requester acceptance, authenticated transport, exact prompt preview and budgets, no automatic private-library transfer. Proposed two-physical-Mac acceptance, actual rights and native transport HOLD until qualified.
- **Optional daily knowledge updates:** one manager, per installed pack, source-tagged and rights-cleared references including ML source releases, guides, research and CVE/security advisories. Offline copies retained, Local Only disables network. Never automatically execute, patch, scan, install or activate a model or live system.
- **Portable ownership:** signed immutable bundle, owner-owned data folder and explicit removal, preserve shared models/exports, no hidden service or secure-erasure claim.

Full reviewed design roadmap: [Mac design](docs/mac-research-station/ISOLATION-CREATION-MAC-DESIGN-R1.md) · [Implementation plan](docs/mac-research-station/ISOLATION-CREATION-MAC-IMPLEMENTATION-PLAN-R1.md) · [Exact syntax index](docs/mac-research-station/ISOLATION-CREATION-MAC-SYNTAX-INDEX-R1.md). Actual native app, model, training, updater and peer-sharing qualification remain NOT_RUN. Cloud workspaces remain the proving ground. Existing Build 47 is intentionally separate.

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
| **Agent Runtime Preview (R4.3)** | Signed Git + Python `3.9+` + OpenSSH (`TEST_ONLY`) | Current cross-platform research preview: Linux (`60/60` Q + `15/15` regression + `3` recovery + `378` trace obs), macOS `arm64` (`15/15` + two `20/20` launcher runs), Windows `x86_64` (`12/12` + 8-case launcher + `7/7×3` NTFS junction supplement); `1` completed bounded cloud pilot task (R3 & R2 preserved as historical) | [PACTWEFT-R4.3-PREVIEW-RELEASE.md](research/pactweft-runtime/PACTWEFT-R4.3-PREVIEW-RELEASE.md) |
| **Offline Stress Test** | Bounded disconnection model | *Why Mars?* — how Pactbraid, Pacttally, and Pactreason behave under multi-minute/multi-day partitions | [EARTH-MARS-STRESS-TEST.md](research/pactweft/EARTH-MARS-STRESS-TEST.md) |

### Try an independent cloud-only rehearsal today (Pactweft R4.3 Preview)

Want to spin up your own bounded multi-agent research lab in a fresh cloud workspace — with **fresh counters, one sole coordinator, a separate builder and independent replayer, bounded inquiry, and safe worker scaling** — without touching your local computer, existing repositories, or credentials?

- **Start here:** [**R4.3 Preview Release Index**](research/pactweft-runtime/PACTWEFT-R4.3-PREVIEW-RELEASE.md) · [**R4.3 Cloud Quickstart Guide**](research/pactweft-runtime/PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md) · [**Copy-Paste Starter Prompt**](research/pactweft-runtime/PACTWEFT-R4.3-DOT-STARTER-PROMPT.md)
- **Copy-paste into ChatGPT / your cloud coding assistant:**

> Read and follow https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md. Start a fresh cloud-only Pactweft R4.3 TEST_ONLY workspace for me. Verify the exact release archives, run the provided rehearsal yourself, give me the actual evidence, then help me choose a first bounded research problem and wait for my explicit go-ahead before dispatch. No local computers, existing ledgers, real credentials, production effects or public writes without my approval. Do not claim success without the exact checker result and independent receipt. Keep proposal counters separate from actual token usage.

- **Local practice launcher (optional):** [`PACTWEFT-R4.3-ONE-CLICK-TEST-ONLY.zip`](research/pactweft-runtime/PACTWEFT-R4.3-ONE-CLICK-TEST-ONLY.zip) runs the exact pinned R4.3 signed-Git rehearsal locally on Linux, macOS (`Launch-R4-Preview.command`), or Windows (`Launch-R4-Preview.cmd`) in a disposable temp folder with already installed, supported Python, Git and OpenSSH. It does not install missing dependencies.

### Research workflow and independence

Start with a bounded problem. Review and challenge the specification, research the exact implementation commands, reconcile every affected document, then independently inspect the same versioned evidence. Only then propose a build. A local model can draft multiple review perspectives but cannot establish independent identity by itself. Signed receipts bind exact evidence to a scope; they do not automatically establish factual truth, production safety or the intent of a real person.

Each user creates an independent fresh workspace with their own permitted roles and scope. No private owner deployment or credentials are needed. Actual provider token usage is NOT_AVAILABLE and net savings NOT_MEASURED.

### Post-R18 verification standard (SOP R3)

Isolation Creation and Pactweft are developed by **V**, a solo developer, using separate AI authoring, deterministic native verification and cold-audit roles. The post-R18 standard is being integrated; it is not part of the frozen R18 audit, a production qualification, or DO-178C certification.

- **Matrix-first acceptance.** Every deliverable has a source-derived test and requirement inventory using `PW-MATRIX-INVENTORY-2`, `PW-MATRIX-OBSERVATIONS-2` and the `PW-MATRIX-2` result generated by `build_matrix.py`. Expected cases begin without execution credit (NOT_RUN; security-critical cases are held until mutation evidence is present). Missing, skipped, stale, duplicate or mismatched required results cannot earn PASS. Exact matching evidence is only ready for independent review.
- **Guard-to-control traceability.** A required `security_critical` row names the source `guard_symbol` in file:symbol form and a unique `mutation_control_id` per guard/subcondition case. Actual isolated single-fault `PW-GUARD-MUTATION-1` evidence binds exact original and mutated source, diff, baseline and changed observed outcome. Missing/unproven evidence yields `HOLD_UNPROVEN_GUARD`; independent source review and replay remain separate. This is high-assurance engineering traceability, not a claim of aviation certification or standards compliance.
- **Known Breakage & Anomaly Ledger.** Preserve original failures and unresolved limitations, then append exact successor evidence rather than rewriting history. Examples: S3, simultaneous workspace/HWM/remote rollback cannot be detected by those same rolled-back anchors alone; an independent external append-only anchor is necessary. CLO-01, an asynchronous partition can leave indistinguishable local histories with different unseen records; complete-history safety cannot promise unconditional progress under that model. Real prior defects and NOT_RUN work (including physical two-Mac power interruption, manual GUI and real local inference, the 90-attempt benchmark, and unrelated institutional replay) stay visible even after repair.
- **Active post-R18 engineering gates.** Seeded adversarial input fuzzing with a <50 ms timing bound, native `llvm-cov` branch and AST/control checks, and runtime-versus-formal and simulation differential replay are development practices being qualified on exact candidates. Fuzzing and coverage do not prove absence of bugs. Neither these practices nor a staged matrix or a locally generated cold-audit packet authorize a release.

The frozen R18 **HOLD** verdict and its 77-file manifest remain unchanged (SHA-256 `07a2c43214f131320be2021bc7bb37bcbc8a7fb6e01f2fcbee255339f9eebc28`). Read the [public workflow explanation](https://isolation-creation-library.diib.chatgpt.site/#verification-standard). The maintainership and witness custody boundaries above remain unchanged.



---

## Historical R2 local smoke test (not current R4.3 qualification)

The historic R2 Python test suite is separate from the current R4.3 exact qualification. For R4.3, follow the release index and exact current guide. This historical R2 smoke requires Python and a verified checkout (use a canonical non-symlink temp directory on macOS):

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
| [**Live Public Witness**](https://ic.fiveninesconsulting.net) | Maintainer-operated Cloud KMS P-256 + GCS WORM verification service (same operator domain; offline OpenSSL verifier) |
| [**`research/pactweft-r5-release/`**](research/pactweft-r5-release/README.md) | **Frozen R18 release:** Wave 10 R2 Lean 4.37.1 &amp; Agda `--safe --without-K` proofs (`254/254` `0 sorryAx`), hardened **R5.11** authority engine (`339/339` x 4), self-hashed runners, full R18 cold audit report, and live KMS witness receipt |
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

- **Founder:** V · [LinkedIn](https://www.linkedin.com/in/vasiliy-s-ivanov) *(no employer affiliation or endorsement implied)*
- **Original proof code:** Apache-2.0 · **Original documentation:** CC BY-SA 4.0
- **Build 47 preview & separately scoped materials:** Governed by their explicit notices in [PROVENANCE-AND-LICENSE.md](PROVENANCE-AND-LICENSE.md). Mars is a resilience thought experiment; Isolation Creation is civilian software for Earth with no spaceflight or safety-critical qualification claimed.

## How I split trust across models (the Pactweft fabric)

When you build solo with AI, two problems show up quickly: models miss their own bugs, and giving every tool full access to your computer creates unnecessary risk. I split the work across three differently scoped environments.

1. **Most restricted: Claude (web-only auditor).** For this workflow, Claude receives privacy-screened ZIP packets through the web interface, with no local workstation execution, repository credentials or signing keys. Its job is to challenge the packet, not to perform infrastructure work. Frontier labs publish research on [sabotage evaluations](https://www.anthropic.com/research/sabotage-evaluations) and [agentic misalignment](https://www.anthropic.com/research/agentic-misalignment) across models. These are risk demonstrations, not accusations of real-world sabotage by a particular vendor. Keeping the reviewer web-only limits direct exposure; malicious or mistaken output still needs screening. A trusted local collector binds the exact packet hash, occurrence and returned report; a separate native verifier checks the evidence. An unavailable fact is HOLD, and a reproducible defect is MUST_FIX. This is separation of roles, not a guarantee that an auditor has never seen related work or that its findings are correct.

2. **Middle tier: ChatGPT / Dot (cloud authoring and private staging).** Dot drafts specifications, patches, acceptance matrices and documentation and performs Linux-side checks in a cloud workspace. The assigned boundary is private staging only: no workstation changes, signing-key custody, live authority mutation or public-main pushes. This is an operational scope restriction, not a claim that every possible connected capability is technically absent.

3. **Local workstation: Google / Gemini (supervised local tasks and native execution).** I have chosen Gemini for model-assisted workstation tasks on a business plan. My choice reflects my operational trust in Google's infrastructure and data-governance approach, not a blanket guarantee for every product or account setting; [Google Cloud publishes its customer-data training restrictions](https://cloud.google.com/security/compliance/ai-trust-and-transparency). Our public KMS witness is maintainer-operated in the same operator domain. On the hardware I own, deterministic builds, Swift/Lean/Agda compilers, fuzzers, coverage checks and acceptance matrices are the verification path, with zero vendor AI calls in that path. A local watcher checks staging every 60 seconds; the upgraded sandbox and runner adapter still require native qualification before replacement.

None of this makes the system bug-free. No model should approve its own work. Cloud reviewers get only the assigned material, claims need evidence, and release approval stays with the owner. The frozen R18 research release remains HOLD overall and is not production-qualified.

Full public-safe topology diagram and role boundaries: [PUBLIC-FABRIC-TOPOLOGY-R2.2.md](research/pactweft-r5-release/PUBLIC-FABRIC-TOPOLOGY-R2.2.md) (historical [R1](research/pactweft-r5-release/PUBLIC-FABRIC-TOPOLOGY-R1.md)).

Plain-English R8 research preview (work in progress, independent qualification pending): [PUBLIC-R8-RESEARCH-PREVIEW.md](research/pactweft-r5-release/PUBLIC-R8-RESEARCH-PREVIEW.md).
