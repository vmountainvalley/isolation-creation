# Isolation Creation

*… just in case.*

**Public research and guides now; the app is not available to download.** The separate [P18-R2 source and UX public review pre-release](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p18-r2-source-preview) is for comments on screened material, not an installable application.

Start here: [what each repository file does](FILE-GUIDE.md). Want to contribute? Try one beginner-sized [starter task (issue #1)](https://github.com/vmountainvalley/isolation-creation/issues/1).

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

The design goals are understandable local data custody, independently checkable origins of software and educational materials, explicit permissions, reversible trust relationships and dependable recovery. Trust Core is not independently qualified; the private practice preview does not currently encrypt notebook contents. Read [Trust Core and its boundaries](TRUST-CORE.md).

Trust Core is intended to be independently understandable and buildable from established standards, rather than requiring the project owner's infrastructure to work. A builder should be able to identify what evidence supports each narrowly scoped trust decision and when evidence is missing. See the [independent Trust Core builder guide](TRUST-CORE-BUILDER.md) for a conceptual architecture and review path; no production trust authority or working independent implementation is claimed.

**Post-quantum migration is a design requirement.** Evaluate standardized NIST ML-KEM (FIPS 203), ML-DSA (FIPS 204) and SLH-DSA (FIPS 205), with algorithm agility. Actual PQC implementation, hybrid interoperability and real-device qualification are NOT ESTABLISHED.

## Pactbraid — mathematical research

Pactbraid is the research into accountable shared decisions when devices, connections, or historical information are unreliable. The first step is to make its narrow mathematical foundations open to review, and be honest about what they cannot prove.

This public repository contains:
- 26 original arithmetic statements and Lean proofs in three modules: threshold mathematics, allocation and abstract non-monetary conservation.
- The separate Agda counterparts, statement mapping and replay instructions.
- Research questions, evidence, limitations, project scope and licensing.


See [mathematical evidence](EVIDENCE.md), [exact statements](STATEMENTS.md), [Agda verification](AGDA.md) and [academic review questions](REVIEW.md).

**Advisory-only V1.** These proofs are not a production protocol and do not establish binding voting, consensus, current authority, complete history, security or real transaction correctness. Shared decisions are intended to remain informational; the public app and binding governance are not released.

### Reproducible public research and knowledge snapshots

- [Frozen mathematical research archive](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Public-Research-5966491.zip), 55,317 bytes, SHA-256 `eacd17aa343069d251a755817c21e638809a692b10d64a3b7e577e654e00b4bd`, corresponds to [commit `5966491`](https://github.com/vmountainvalley/isolation-creation/tree/596649187b0e37da4d113fb1c02d469773f9bfb3). Its [historical checksum manifest](https://github.com/vmountainvalley/isolation-creation/blob/596649187b0e37da4d113fb1c02d469773f9bfb3/SHA256SUMS) identifies that snapshot, not future narrative edits. The original proof sources and historical manifest remain unchanged. This is mathematical evidence, not a digital signature, complete trust architecture, or application release.
- [22-record original learning edition](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Original-Learning-22-CC-BY-SA-4.0.zip), 7,380 bytes, SHA-256 `6e6d1dee22171f5dd51165afd9b7dfde335eaf6ec789cd7a12b05a7783cdcd13`; CC BY-SA 4.0 only to the extent applicable rights may be granted. Materials outside the two separately licensed editions remain held; this is not the complete library or an app. Historical knowledge preview retired from active public download; archive SHA-256 `b3c00f662cd0c43fbc33d8978215df212e2ad9b541c05a13198bbe79609950e4`.
- [56-record learning edition 1](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-CC-BY-SA-4.0.zip), 13,092 bytes, SHA-256 `e66d2870f4806348d20d206f282faa4a0a3baef1fc4c003145de70057598fb60`. The 56 new project-original/invented educational practice records in five exact content files are separate from the unchanged 22-record edition (78 records across two editions). CC BY-SA 4.0 applies only to the extent applicable project-grantable rights exist; historical restrictions and provenance remain documented, no broader rights or human educator/product qualification claimed. [Exact file list](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-File-List.md), 2,414 bytes, SHA-256 `bd010b573d94d8f44fcc5d5f79ef45f0961ed46f5818eb6682556ed3108e5ec4`.

## Where things stand

Isolation Creation has a private macOS practice candidate; the roadmap describes 106 planned packs with 18 standalone civilian candidates. The earlier P18-R2 producer evidence is 343 checks, with 45 independently assessed model/backend checks and six static checks. All 21 native graphical workflow checks are still NOT_RUN. No production qualification or release date is claimed. There is no application binary, complete application source, private data, credential or deployment configuration in this repository. The public pre-release is a review-only, nonbuildable source subset (18/30 original pinned inputs, all 12 resource inputs omitted) and seven static adapted civilian UX illustrations, not actual app screenshots. No app binary or executable deployment is provided. Actual native GUI remains NOT_RUN (21 checks); private model/backend and static checks are not GUI tests. Review comments only for rights-limited previews pending license confirmation; do not adapt or redistribute those preview records. See [Preview file guide](PREVIEW-FILE-GUIDE.md). The documented current app candidate is private macOS Apple Silicon; affordable cross-platform computing remains a design goal. P20 predecessor (365/365 producer, corrected independent 27/27 native model/backend plus 5 static; initial 23/27 harness result preserved; actual GUI NOT_RUN). P19 predecessor recorded 355/355 producer, 39/39 independent native model/backend and 5 static, GUI NOT_RUN. The [P19/P20 review-only prerelease](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p20-source-preview) preserves both nonbuildable 18/30-input screened archives, with all 12 resource inputs omitted; no binary, public build or production qualification, and review comments only pending source license confirmation. P19 ZIP SHA-256 `ce3c57ff968440d99ce95ef0e005f5bce0a68a90660d0fb019c50e451003a37e`; P20 ZIP SHA-256 `2c1b10da233db036b2ff875cdb76ab56602a3910180dc482f8003763c243b3a1`. P21 predecessor: 374/374 producer, 25/25 independent native model/backend and 6/6 static; actual GUI NOT_RUN. [P21 source review](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p21-source-preview) ZIP 76,170 bytes SHA-256 `aa1987ed9aa94153a14760acf0a2125d23145d8f80cf3d89aef20acfe742a68d`, exactly 18/30 screened input pins; all 12 resources omitted, review/comment only pending source license confirmation, nonbuildable, no binary, no real data or production qualification. P22 predecessor: producer 386/386, independent native model/backend 24/24 and static 6/6; actual GUI NOT_RUN. Explicit read-only comparison shows an as-last-checked snapshot; refresh and ordinary mismatch preserve drafts and newer saved bytes, not a restoration feature. [P22 source review](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p22-source-preview) ZIP 77,470 bytes SHA-256 `268c4d4de1af5ab76b3a725229d3a8d96ba900abf4242d05e0c3357f397c0a5f`, 22 members and 18/30 input pins, all 12 resources omitted; review/comment only pending source license confirmation, nonbuildable, no binary or production qualification. P23 predecessor: producer 397/397, independent native model/backend 23/23 and static 6/6; actual GUI and reopened window NOT_RUN. Typed versus submitted local search state is distinct in the model, with no new persistence. [P23 source review](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p23-source-preview) ZIP 78,246 bytes SHA-256 `600b5cd6816e9d1811b60492be71afab422c66ea9f3ab9535288f370c00d1927`, 22 members, 18/30 input pins, all 12 resource inputs omitted; review/comment only pending source license confirmation, nonbuildable, no binary or production qualification. P24 is the current private practice candidate: producer 408/408, independent native model/backend 23/23 and static 7/7; actual GUI NOT_RUN. Metadata-only reading list, read-only detail/Back, previous status preserved; no extra persisted data, deletion or import. Source-only work paused pending GUI, rights and review gates. [P24 source review](https://github.com/vmountainvalley/isolation-creation/releases/tag/v0.1.0-p24-source-preview) ZIP 79,673 bytes SHA-256 `51a275442d58ab83872b786e71affea1d99e265a523f740c77e029c7b4093516`, 22 members, 18/30 input pins, all 12 resources withheld; review/comment only pending source licensing, nonbuildable, no binary or production qualification. See [civilian learning and verification lab](LAB.md).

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

Start with the [public chat-first contribution workflow](CONTRIBUTOR-CHAT-WORKFLOW.md), [copy-ready prompts](CONTRIBUTOR-CHAT-PROMPTS.md), [contributor skills](CONTRIBUTOR-SKILLS.md) and [public library](https://isolation-creation-library.diib.chatgpt.site/#chat-contribute). Use your own AI account or a local model, choose a public contribution question, and keep the discussion tied to exact public evidence. You can learn and prepare a proposed contribution without accepting the authority of a founding station or obtaining access to a private workspace. Share only a screened, human-reviewed proposal through the appropriate repository issue or pull request; an AI review or suggestion is not approval to execute, merge, publish or release anything.

Read [our design philosophy](DESIGN-PHILOSOPHY.md) and [contribution guide](CONTRIBUTING.md). The project welcomes constructive criticism of its mathematical premises, accessible educational coverage, privacy and portability requirements, and reproducibility. Report what you actually verified, and what remains unknown. Help preserve the independence of the people using the tools.

Original proof code: Apache-2.0. Original documentation: CC BY-SA 4.0. See [provenance and attribution](PROVENANCE-AND-LICENSE.md). These research licenses do not extend to the review-only source/UX or other rights-limited knowledge records; their existing notices govern. The separately versioned 22- and 56-record learning editions have only the limited grants stated above. External tools and libraries are not redistributed.
