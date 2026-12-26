# What is in this repository?

**Public research and guides now; the app is not available to download.** This index explains the 33 files in the [frozen research snapshot at commit 5966491](https://github.com/vmountainvalley/isolation-creation/tree/596649187b0e37da4d113fb1c02d469773f9bfb3). Later narrative edits may clarify the project without changing that archived evidence.

Start with [README.md](README.md), then [PROJECT.md](PROJECT.md) for the vision, [STATUS.md](STATUS.md) for evidence, or [CONTRIBUTING.md](CONTRIBUTING.md) to get involved. One beginner-sized task is available in [issue #1](https://github.com/vmountainvalley/isolation-creation/issues/1). The public [contributor site](https://isolation-creation-library.diib.chatgpt.site/#chat-contribute) also provides guided chat-based learning. Preview review is comments-only pending confirmation of licensing.

## Project and contributor guides (10)

| File | What it does |
|---|---|
| [README.md](README.md) | Start here: purpose, public research, development limitations and contribution paths. |
| [PROJECT.md](PROJECT.md) | Describes the civilian learning, creation and resilience vision and scope; not a finished product. |
| [ROADMAP.md](ROADMAP.md) | Counts 106 proposed packs by category: 37 V1 planned, one partial, two locked and 66 later. Counts are plans, not working features. |
| [STATUS.md](STATUS.md) | Dated development and evidence ledger, including private practice candidate model/backend checks and 21 native GUI workflows NOT_RUN. |
| [TECH-STACK.md](TECH-STACK.md) | High-level technology inventory separating current practice work, planned technology and research options. |
| [IMPLEMENTATION-PLAN.md](IMPLEMENTATION-PLAN.md) | Proposed development stages, dependencies and acceptance evidence; not a delivery schedule or release approval. |
| [TRUST-CORE.md](TRUST-CORE.md) | Proposed foundation separating identity, confidentiality, authenticity, authorization and governance. Not qualified or implemented as a complete trust system. |
| [DESIGN-PHILOSOPHY.md](DESIGN-PHILOSOPHY.md) | Simplest adequate design, established standards, beginner guidance, portability and honest evidence. |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to suggest research, documentation and educational improvements, respecting privacy and review boundaries. |
| [PROVENANCE-AND-LICENSE.md](PROVENANCE-AND-LICENSE.md) | Scope of approved public material, attribution, provenance, excluded materials and per-file licensing. |

## Research and verification guides (6)

| File | What it does |
|---|---|
| [EVIDENCE.md](EVIDENCE.md) | Summarizes verified mathematical evidence, sources, reported versus observed checks and limitations. Not application QA. |
| [REVIEW.md](REVIEW.md) | Conceptual R1.3.6 academic-review questions on conditional evidence and historical records. Draft, NOT SENT; no human endorsement. |
| [STATEMENTS.md](STATEMENTS.md) | Exact headers and supporting abstract definitions for the 26 frozen Lean statements, without proof bodies. |
| [AGDA.md](AGDA.md) | Describes the 26 Agda counterparts, local version-pinned replay and limits of cross-language correspondence. |
| [AGDA-REPLAY-RECEIPT.md](AGDA-REPLAY-RECEIPT.md) | Dated actual native Agda 2.9.0 / stdlib 2.4.1 replay: positive pass and intentional false equality rejected; not hermetic. |
| [AGDA-STATEMENT-MAP.tsv](AGDA-STATEMENT-MAP.tsv) | Tab-separated mapping of 26 Lean declarations to Agda counterparts; historical type-check PASS and independent semantic review NOT_RUN. |

## Mathematical source (14)

These files are narrow mathematical research, not working voting, ledger, cryptography or application code. The original theorem replay accepted 26 Lean statements and 26 mapped Agda counterparts. That does not establish formal cross-language equivalence, real-world guarantees, or independent human acceptance.

| File | What it does |
|---|---|
| [Thresholds.lean](Thresholds.lean) | Eleven natural-number statements about ceiling thresholds, ordering, a finite small-group table, overlap inequalities and bilateral counting. |
| [Allocation.lean](Allocation.lean) | Nine statements about exact integer allocation, partition, conservation, uniqueness and granularity under stated premises. |
| [ToyAccounting.lean](ToyAccounting.lean) | Six statements about conservation in already-admitted abstract nonmonetary movements and traces; no real accounting or transaction authority. |
| [ArithmeticCore.agda](ArithmeticCore.agda) | Shared threshold/allocation definitions and elementary table, partition and conservation counterparts. |
| [CeilingChecks.agda](CeilingChecks.agda) | Relates natural-number ceiling formulas to equivalent integer inequalities. |
| [RatioChecks.agda](RatioChecks.agda) | Threshold ordering and separately evaluated bilateral threshold equivalence. |
| [OverlapArithmetic.agda](OverlapArithmetic.agda) | Derives overlap arithmetic bounds from the supplied numeric inequalities; does not establish real identity or behavior. |
| [ScaleChecks.agda](ScaleChecks.agda) | Exact arithmetic scaling relations for the two parts of an abstract fixed allocation. |
| [UniqueCheck.agda](UniqueCheck.agda) | Uniqueness counterpart for allocation under exact stated total and proportion assumptions. |
| [GranularityCheck.agda](GranularityCheck.agda) | Divisibility/granularity counterpart for exact allocation under its integer premise. |
| [ToyConservation.agda](ToyConservation.agda) | Agda counterparts for conservation across admitted abstract moves and traces. |
| [AllChecks.agda](AllChecks.agda) | Imports the positive arithmetic modules and smoke check as the replay entry point; deliberately excludes the negative control. |
| [Smoke.agda](Smoke.agda) | Elementary true arithmetic equality, a positive proof-tool smoke check. |
| [FalseSmoke.agda](FalseSmoke.agda) | Deliberately false equality, which must be rejected; expected failure, not a broken positive theorem. |

## Licenses and frozen integrity (3)

| File | What it does |
|---|---|
| [LICENSE-APACHE-2.0.txt](LICENSE-APACHE-2.0.txt) | Apache-2.0 license text for original proof code where copyright applies. |
| [LICENSE-CC-BY-SA-4.0.txt](LICENSE-CC-BY-SA-4.0.txt) | CC BY-SA 4.0 license text for approved original documentation where copyright applies. |
| [SHA256SUMS (frozen version)](https://github.com/vmountainvalley/isolation-creation/blob/596649187b0e37da4d113fb1c02d469773f9bfb3/SHA256SUMS) | SHA-256 hashes for the other 32 files in the frozen commit. It identifies the original bytes, not the changing narrative, later files, a signature or publisher authenticity. |

For reproducibility, use the [exact archived research ZIP](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Public-Research-5966491.zip), rather than assuming the latest branch still matches the old manifest. That archive is 55,317 bytes with SHA-256 `eacd17aa343069d251a755817c21e638809a692b10d64a3b7e577e654e00b4bd`. The separate public knowledge selection is not the complete knowledge library or downloadable app. See [PROVENANCE-AND-LICENSE.md](PROVENANCE-AND-LICENSE.md) for actual approved terms. No preview license expansion is implied.
