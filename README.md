# Isolation Creation

**Designed with Mars in mind. Built for Earth, just in case.**

Mars is a thought experiment about resilient learning, repair and independent computing without dependable connectivity. Isolation Creation is civilian software for Earth; no spaceflight, off-world deployment or safety-critical qualification is claimed.

**You can read our guides and research now. There is no app to download.** The [P24 source preview](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p24-source-preview) is incomplete and for reading and comments only, not an installable application.

**New source review:** [P26 civilian practice modules](P26-CIVILIAN-SOURCE-PREVIEW.md) (Wi-Fi education, recovery practice, fictional device practice and privacy learning). Read the exact screened source and static evidence; not an installable app, and native/GUI qualification remains pending. [Original review ZIP](Isolation-Creation-P26-Civilian-Source-Preview.zip).

**P28 source review:** [Three standalone civilian learning views](P28-CIVILIAN-SOURCE-PREVIEW.md) (trust, lab and mobile learning), with independent portable static review. The original private integrated P28 candidate passed static review but failed native compilation at a SwiftUI catalog-row type check. Fresh P28-R2 (build 28.2, native arm64) then passed 444/444 ordered unique producer CI model/backend checks. Independent evidence readback verified the exact result, not an independent test rerun. A separate P28-R2 native GUI regression ran one test: 0 passed, 1 failed, 0 skipped. Retained screenshot and hierarchy evidence show the selected article detail rendered, but the test timed out identifying its title; Back, empty-result and requery steps remained unrun. No complete workflow or accessibility qualification. The separate 332 design states are not app qualification. [Original P28 review ZIP](Isolation-Creation-P28-Civilian-Source-Preview.zip). No runnable application or operational capability is released.

Start here: [what each frozen research file does](FILE-GUIDE.md) · [**Pactweft research (`research/pactweave/`)**](research/pactweave/README.md) · [Pactbraid](research/pactweave/PACTBRAID.md) · [Pacttally](research/pactweave/PACTTALLY.md) · [Pactreason](research/pactweave/PACTREASON.md) · [**Agent runtime pilot (`research/pactweft-runtime/`)**](research/pactweft-runtime/README.md) · [Why Mars?](research/pactweave/EARTH-MARS-STRESS-TEST.md) · [**Operating workflows**](research/workflows/README.md). Want to contribute? Try one beginner-sized [starter task (issue #1)](https://github.com/vmountainvalley/isolation-creation/issues/1).

**Our goal is a technical university, personal knowledge library, and software-building environment you can carry on your own computer.**

What happens when the internet is unavailable, subscriptions stop working, a cloud provider disappears, or a community wants to manage its own technology? Isolation Creation is a civilian, open-source project exploring what a person or an independent community could still learn, build, repair, preserve, and share.

The ambition is not another online service. It is to make lasting technical capability accessible to people who are not experts, while giving experienced operators a deeper path as their resources and knowledge grow.

## The vision

- **Learn:** a searchable, offline-first technical university, from beginner lessons to substantial reference libraries.
- **Create and repair:** personal notebooks, guided projects, practice environments, and software-building tools that help people understand and maintain technology rather than merely consume it.
- **Own your information:** local-first personal files, portable formats, intentional sharing, and understandable recovery options.
- **Grow from one computer:** optional capabilities scale with computing resources, experience and real-world needs. A person should not need to manage every system on day one.
- **Cooperate freely:** independently organized communities can learn from each other and, where safely qualified, choose to establish trust and share resources. No community must depend on the founding community, accept its authority, or connect to a central service.

The complete roadmap currently describes 106 proposed capability packs. It is a roadmap, not a catalog of working production features. See [the full project vision and scope](PROJECT.md), [106-pack roadmap](ROADMAP.md), [technology stack](TECH-STACK.md), [implementation plan](IMPLEMENTATION-PLAN.md), and [current progress](STATUS.md).

## Own your computing, one step at a time

Start with one affordable computer you already own. Begin with an offline reference library, personal notes and portable backups. Learn to keep your own work, understand where it lives, and check that a copy can be recovered. As your skills and resources grow, the long-term ambition is to help you own more of your computing and local services instead of making another provider essential to daily life.

A personal cloud is an ambition here: services and data under your own administration, using established standards, with explicit consent for any connection or sharing. It need not use a central server, a founding station, a founding federation or a particular cloud provider. Independent people and communities can build their own systems, remain offline, fork, or later choose to cooperate. Read [Own your cloud](OWN-YOUR-CLOUD.md) for the beginner-to-advanced learning path. This is not a deployment guide or an available connected service.

## Trust Core — the foundation

Trust Core is the proposed common foundation for Isolation Creation. Its purpose is to keep personal information, software provenance, device identity, permissions, and shared authority distinct, so that trusting one thing does not automatically mean trusting everything.

The design goals are understandable local data custody, independently checkable origins of software and educational materials, explicit permissions, reversible trust relationships and dependable recovery. A planned PKI-centered design lets individuals and independent federations control their own trust roots; no compulsory shared authority. Trust Core is not independently qualified; the private practice preview does not currently encrypt notebook contents. Read [Trust Core and its boundaries](TRUST-CORE.md).

Trust Core is intended to be independently understandable and buildable from established standards, rather than requiring the project owner's infrastructure to work. A builder should be able to identify what evidence supports each narrowly scoped trust decision and when evidence is missing. See the [independent Trust Core builder guide](TRUST-CORE-BUILDER.md) for a conceptual architecture and review path; no production trust authority or working independent implementation is claimed.

**Post-quantum migration is a design requirement.** Evaluate standardized NIST ML-KEM (FIPS 203), ML-DSA (FIPS 204) and SLH-DSA (FIPS 205), with algorithm agility. Actual PQC implementation, hybrid interoperability and real-device qualification are NOT ESTABLISHED. Zero-trust network access (ZTNA) and microsegmentation are planned design concepts, not implemented or qualified capabilities.

## Pactweft — three-protocol mathematical research

[**Pactweft**](research/pactweave/PACTWEFT.md) is the research umbrella for three separate offline-first protocol designs: [**Pactbraid**](research/pactweave/PACTBRAID.md) (accountable group agreements), [**Pacttally**](research/pactweave/PACTTALLY.md) (optional, non-monetary mutual work receipts), and [**Pactreason**](research/pactweave/PACTREASON.md) (bounded fail-closed inquiry). All three are research and design only; mathematical results are narrow and do not establish distributed consensus, shared spendable balances, binding governance, or production software.

Explore the full research bundle, verified agent runtime pilot, and operating playbooks:
- [**`research/pactweave/`**](research/pactweave/README.md) — plain-English overview, dedicated protocol guides ([Pactbraid](research/pactweave/PACTBRAID.md), [Pacttally](research/pactweave/PACTTALLY.md), [Pactreason](research/pactweave/PACTREASON.md)), [Earth–Mars offline stress test](research/pactweave/EARTH-MARS-STRESS-TEST.md), [Pactcircle & Pactleague concept](research/pactweave/PACTCIRCLE-PACTLEAGUE-CONCEPT.md), [dated research status](research/pactweave/RESEARCH-STATUS.md), and **12 independently verified strict Lean `4.37.1` modules** (`48` direct semantic false-control rejections, `0` `sorryAx`, under stated premises).
- [**`research/pactweft-runtime/`**](research/pactweft-runtime/README.md) — **`INTERNAL_AGENT_RUNTIME_PILOT_R2`**: runnable standard-library Python CLI (`pactweft_agent.py`) independently replayed on Linux (`Python 3.12.16`) and macOS (`Python 3.9.6`) with `15/15` normal/`-O`/repeat checks and `4/4` semantic mutations killed, now governing our internal research-agent admission workflow privately (research pilot only; not production software or cryptographic qualification).
- [**`research/workflows/`**](research/workflows/README.md) — [adversarial verification playbook](research/workflows/ADVERSARIAL-VERIFICATION-PLAYBOOK.md), [gate and staging workflow](research/workflows/GATE-AND-STAGING-WORKFLOW.md), and [team operating model](research/workflows/TEAM-OPERATING-MODEL.md) (operating guidance, not code-enforced gates).

At the repository root, this public repository also preserves:
- 26 original arithmetic statements and Lean proofs in three modules: threshold mathematics, allocation and abstract non-monetary conservation.
- The separate Agda counterparts, statement mapping and replay instructions.
- Research questions, evidence, limitations, project scope and licensing.

See [mathematical evidence](EVIDENCE.md), [exact statements](STATEMENTS.md), [Agda verification](AGDA.md) and [academic review questions](REVIEW.md).

**Advisory-only V1.** These proofs are not a production protocol and do not establish binding voting, consensus, current authority, complete history, security or real transaction correctness. Shared decisions are intended to remain informational; the public app and binding governance are not released.

### Reproducible public research and knowledge snapshots

- [Frozen mathematical research archive](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Public-Research-5966491.zip), 55,317 bytes, SHA-256 `eacd17aa343069d251a755817c21e638809a692b10d64a3b7e577e654e00b4bd`, corresponds to [commit `5966491`](https://github.com/vmountainvalley/isolation-creation/tree/596649187b0e37da4d113fb1c02d469773f9bfb3). Its [historical checksum manifest](https://github.com/vmountainvalley/isolation-creation/blob/596649187b0e37da4d113fb1c02d469773f9bfb3/SHA256SUMS) identifies that snapshot, not future narrative edits. The original proof sources and historical manifest remain unchanged. This is mathematical evidence, not a digital signature, complete trust architecture, or application release.
- [22 learning records (ZIP, 7 KB, JSONL data)](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Original-Learning-22-CC-BY-SA-4.0.zip), 7,380 bytes, SHA-256 `6e6d1dee22171f5dd51165afd9b7dfde335eaf6ec789cd7a12b05a7783cdcd13`; CC BY-SA 4.0 only to the extent applicable rights may be granted. Materials outside the two separately licensed editions remain held; this is not the complete library or an app. Historical knowledge preview retired from active public download; archive SHA-256 `b3c00f662cd0c43fbc33d8978215df212e2ad9b541c05a13198bbe79609950e4`.
- [56 learning and practice records (ZIP, 13 KB, JSON/CSV data)](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-CC-BY-SA-4.0.zip), 13,092 bytes, SHA-256 `e66d2870f4806348d20d206f282faa4a0a3baef1fc4c003145de70057598fb60`. The 56 new project-original/invented educational practice records in five exact content files are separate from the unchanged 22-record edition (78 records across two editions). CC BY-SA 4.0 applies only to the extent applicable project-grantable rights exist; historical restrictions and provenance remain documented, no broader rights or human educator/product qualification claimed. [Exact file list](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-File-List.md), 2,414 bytes, SHA-256 `bd010b573d94d8f44fcc5d5f79ef45f0961ed46f5818eb6682556ed3108e5ec4`.

These two editions contain structured data files for tools and reviewers, not formatted reading pages. The ZIPs contain 22 and 56 distinct learning/practice records, not 78 finished lessons. Their rights and exclusions remain as stated above.

## Where things stand

**There is no app to download.** P24 retains its narrow Settings/Home GUI pass and separate Library navigation failure. P28-R2 has newer producer native model/backend CI evidence (444/444) and a separate failed Library GUI regression with observed partial navigation only. Earlier evidence does not transfer, and accessibility qualification remains NOT_RUN. The [canonical development status](STATUS.md) records current and historical evidence.

| What was checked | P24 result |
|---|---|
| Builder checks on app logic | 408 of 408 passed |
| Separate AI-agent model/backend checks | 23 of 23 passed |
| Separate static file checks | 7 of 7 passed |
| Actual native graphical workflows | Narrow Settings/Home smoke 1/1 passed; separate Library navigation smoke failed (detail did not open); 0 of 21 full formal workflows qualified; qualification held |
| Qualified roadmap packs | 0 of 106 |

These checks do not establish that the screens work or replace independent human review. The [P24 source preview](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p24-source-preview) is a nonbuildable subset: 18 of 30 input pins, all 12 resources withheld, no app binary. Read and comment only pending source license confirmation. Earlier revisions and exact evidence are retained in [preview history](PREVIEW-FILE-GUIDE.md) and [status](STATUS.md). The seven UX drawings are historical static adaptations, not screenshots. P25-R2 has a staged source correction with static evidence only. P26 was an integrated source-only predecessor. P28-R2 has native producer model/backend CI evidence and a separate failed GUI regression; no successor has been qualified or promoted. Existing GUI, rights and review limits remain. No production qualification. See [civilian learning and verification lab](LAB.md) and [CI and QA troubleshooting](CI-QA-TROUBLESHOOTING.md).

## Review the mathematics

With trusted Lean 4.37.1 already installed, check the three original modules from the repository root:

```sh
lean --version
lean Thresholds.lean
lean Allocation.lean
lean ToyAccounting.lean
```

An intentionally false natural-number equation should fail:

```sh
printf '%s\n' 'import Lean' 'example : (1 : Nat) = 2 := by decide' | lean --stdin
```

The [Agda guide](AGDA.md) gives corresponding version-pinned checks. Separately, the custodian ran native non-hermetic Agda 2.9.0 / standard library 2.4.1 on fresh exact source and library trees: all 26 mapped counterparts accepted (exit 0); intentional false control rejected (exit 42, UnequalTerms). Interfaces were confined to scratch trees; the default tool-data directory was used. See [Agda local replay receipt](AGDA-REPLAY-RECEIPT.md). The mapping is not formal cross-language equivalence or independent human statement-equivalence review; external six-kernel comparator and JavaScript results remain reported, not independently rerun. Independent qualified human review remains pending. Evidence is specific to the mathematical statements, not to app functionality or real-world claims.

## Contribute

New here? Find one unclear sentence in a public guide. Open [issue 1](https://github.com/vmountainvalley/isolation-creation/issues/1), scroll to the bottom and comment with the page name, the old sentence, your clearer sentence, and whether you used AI. No version number, pull request, AI account or task claim required. That is a complete contribution.

For larger contributions, start with the [public chat-first contribution workflow](CONTRIBUTOR-CHAT-WORKFLOW.md), [copy-ready prompts](CONTRIBUTOR-CHAT-PROMPTS.md), [contributor skills](CONTRIBUTOR-SKILLS.md) and [public library](https://isolation-creation-library.diib.chatgpt.site/#chat-contribute). Use your own AI account or a local model, choose a public contribution question, and keep the discussion tied to exact public evidence. You can learn and prepare a proposed contribution without accepting the authority of a founding station or obtaining access to a private workspace. Share only a screened, human-reviewed proposal through the appropriate repository issue or pull request; an AI review or suggestion is not approval to execute, merge, publish or release anything.

Read [our design philosophy](DESIGN-PHILOSOPHY.md) and [contribution guide](CONTRIBUTING.md). The project welcomes constructive criticism of its mathematical premises, accessible educational coverage, privacy and portability requirements, and reproducibility. Report what you actually verified, and what remains unknown. Help preserve the independence of the people using the tools.

Founder: Vasiliy Ivanov · [LinkedIn](https://www.linkedin.com/in/vasiliy-s-ivanov). No employer affiliation or endorsement is implied.

Original proof code: Apache-2.0. Original documentation: CC BY-SA 4.0. See [provenance and attribution](PROVENANCE-AND-LICENSE.md). These research licenses do not extend to the review-only source/UX or other rights-limited knowledge records; their existing notices govern. The separately versioned 22- and 56-record learning editions have only the limited grants stated above. External tools and libraries are not redistributed.
