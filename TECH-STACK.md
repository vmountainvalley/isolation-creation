# Technical stack and architecture

This is a public, high-level technology inventory. **Current** refers to an evidenced research or practice-candidate artifact. **Planned** means a design direction, not an installed or qualified capability. **Research** means an option or unresolved dependency, not an adoption decision.

| Layer | Technologies / approach | Maturity |
|---|---|---|
| Native desktop | Swift, SwiftUI, Foundation, Apple Silicon macOS. Accessible native views, shared local models and contextual Help. | Current private practice candidate; native user workflows unqualified. |
| Local information | Local structured files, JSON resources, SQLite and SQLite FTS for search/reference candidates; portable import/export formats. | Current practice work and separate candidates; real-data durability and encryption not qualified. |
| Offline reference | Original lessons, permissioned open educational content, Kiwix/ZIM as an offline encyclopedia option, searchable reference indexes. | Separate content/reference work; rights, completeness and release packaging still require review. |
| Local AI | Hardware-adaptive local inference, Apple Silicon MLX/oMLX, llama.cpp-compatible model approaches, optional separately approved AI-provider integrations. | Research/candidates; not an enabled or qualified production service. Cloud and Local Only are intended to be distinct user choices. |
| Development and testing | Native Swift/Xcode tooling, native UI testing, Python for isolated contract/reference checks; Lima virtual-machine approach and explicit test environments. | Native builds and backend checks evidenced; all current 21 native GUI workflows NOT_RUN. |
| Source and CI | Git; GitHub and GitLab as development/review and CI candidates; exact artifact identity, reproducible builds, independent QA. | Research repo public; private candidate development separate. No public app build authority or hosted CI deployment claimed. |
| Recovery and future platforms | macOS-first, offline recovery design; Linux ARM64 and x86-64 as future target architectures; Windows-assisted preparation concept. | Planned/research; no recovery image or cross-platform production release qualified. |
| Trust and privacy | Apple platform protections, CryptoKit and Keychain as candidates, independently verified signatures/provenance, encrypted data and recovery design, TUF as a research reference for signed updates, replaceable algorithms. | Design goals only; no operational Trust Core qualification, and current practice notes are unencrypted. |
| Post-quantum migration | Evaluate standardized NIST ML-KEM (FIPS 203), ML-DSA (FIPS 204), SLH-DSA (FIPS 205); algorithm agility. | Design requirement; implementation, hybrid interoperability and real-device qualification NOT ESTABLISHED. |
| Community infrastructure | Standards-based interoperability, independent administration, optional communication and resource sharing; educational server, network, web and cloud topics. | Roadmap; no connected infrastructure or automated authority enabled or qualified by this release. |
| Mathematical research | Lean 4.37.1, Agda 2.9.0 + stdlib 2.4.1, and separate Z3 5.5.0 numerical checks. | 26 Lean and 26 corresponding Agda propositions checked. External tools are not redistributed. |
| Quality and security | Minimal permissions, privacy by default, honest threat/limitation documentation, independent review, regression and release evidence. | Review process and planned requirements, not production security certification. |

## Intended shape

One native, understandable application shell and shared service boundaries. Educational content and optional capability packs should not be able to silently grant themselves additional permissions. A capable machine can expand the local environment; ordinary users should not be required to operate complex infrastructure to read, learn or organize their own work.

The goal is to use mature standards and tools rather than write a bespoke alternative whenever there is a simpler adequate method. Platform-specific capabilities, content rights and actual user workflows each require evidence before release.

See [Trust Core](TRUST-CORE.md), [implementation roadmap](IMPLEMENTATION-PLAN.md) and [current development status](STATUS.md).

## Proposed shared application components

The technical planning inventory names eleven core components: application shell (C-APP), backup/recovery (C-BACKUP), capability catalog (C-CATALOG), group information (C-GROUP), knowledge library (C-LIBRARY), local ownership boundaries (C-OWN), inter-community relationship research (C-PARENT), project workspace (C-PROJECT), protected personal storage (C-STORE), Trust Core (C-TRUST), and update verification (C-UPDATE). These are design components, not eleven independently qualified systems. Groups and inter-community components are advisory/design research; no binding authority is released.

Additional design candidates include established SQLCipher-compatible encrypted storage and platform security mechanisms, Linux-based local development environments, and standards-based educational networking and cloud interoperability (e.g. routing, virtualization, databases and containers). Selection, versions, licensing, actual operation and compatibility require qualification; the roadmap does not install or activate these technologies.
