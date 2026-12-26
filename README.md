# Isolation Creation

*… just in case.*

**A technical university, personal knowledge library, and software-building environment you can carry on your own computer.**

What happens when the internet is unavailable, subscriptions stop working, a cloud provider disappears, or a community wants to manage its own technology? Isolation Creation is a civilian, open-source project exploring what a person or an independent community could still learn, build, repair, preserve, and share.

The ambition is not another online service. It is to make lasting technical capability accessible to people who are not experts, while giving experienced operators a deeper path as their resources and knowledge grow.

## The vision

- **Learn:** a searchable, offline-first technical university, from beginner lessons to substantial reference libraries.
- **Create and repair:** personal notebooks, guided projects, practice environments, and software-building tools that help people understand and maintain technology rather than merely consume it.
- **Own your information:** local-first personal files, portable formats, intentional sharing, and understandable recovery options.
- **Grow from one computer:** optional capabilities scale with computing resources, experience and real-world needs. A person should not need to manage every system on day one.
- **Cooperate freely:** independently organized communities can learn from each other and, where safely qualified, choose to establish trust and share resources. No community must depend on the founding community, accept its authority, or connect to a central service.

The complete roadmap currently describes 106 proposed capability packs. It is a roadmap, not a catalog of working production features. See [the full project vision and scope](PROJECT.md), [106-pack roadmap](ROADMAP.md), [technology stack](TECH-STACK.md), [implementation plan](IMPLEMENTATION-PLAN.md), and [current progress](STATUS.md).

## Trust Core — the foundation

Trust Core is the proposed common foundation for Isolation Creation. Its purpose is to keep personal information, software provenance, device identity, permissions, and shared authority distinct, so that trusting one thing does not automatically mean trusting everything.

The design goals are understandable local data custody, independently checkable origins of software and educational materials, explicit permissions, reversible trust relationships and dependable recovery. Trust Core is not independently qualified; the private practice preview does not currently encrypt notebook contents. Read [Trust Core and its boundaries](TRUST-CORE.md).

## Pactbraid — mathematical research

Pactbraid is the research into accountable shared decisions when devices, connections, or historical information are unreliable. The first step is to make its narrow mathematical foundations open to review, and be honest about what they cannot prove.

This public repository contains:
- 26 original arithmetic statements and Lean proofs in three modules: threshold mathematics, allocation and abstract non-monetary conservation.
- The separate Agda counterparts, statement mapping and replay instructions.
- Research questions, evidence, limitations, project scope and licensing.

See [mathematical evidence](EVIDENCE.md), [exact statements](STATEMENTS.md), [Agda verification](AGDA.md) and [academic review questions](REVIEW.md).

**Advisory-only V1.** These proofs are not a production protocol and do not establish binding voting, consensus, current authority, complete history, security or real transaction correctness. Shared decisions are intended to remain informational; the public app and binding governance are not released.

## Where things stand

Isolation Creation has a private macOS practice candidate; the roadmap describes 106 planned packs with 18 standalone civilian candidates. The current recorded P18-R2 producer evidence is 343 checks, with 45 independently assessed model/backend checks and six static checks. All 21 native graphical workflow checks are still NOT_RUN. No production qualification or release date is claimed. There is no application binary, application source, private data, credential or deployment configuration in this repository.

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

The [Agda guide](AGDA.md) gives corresponding version-pinned checks. Independent human review is still pending. Evidence is specific to the mathematical statements, not to app functionality or real-world claims.

## Contribute

Read [our design philosophy](DESIGN-PHILOSOPHY.md) and [contribution guide](CONTRIBUTING.md). The project welcomes constructive criticism of its mathematical premises, accessible educational coverage, privacy and portability requirements, and reproducibility. Report what you actually verified, and what remains unknown. Help preserve the independence of the people using the tools.

Original proof code: Apache-2.0. Original documentation: CC BY-SA 4.0. See [provenance and attribution](PROVENANCE-AND-LICENSE.md). External tools and libraries are not redistributed.
