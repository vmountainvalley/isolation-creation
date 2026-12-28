# Gate and staging workflow

**Operating procedure.** Offline candidate code and its measured tests are implementation evidence only for that candidate. Live integration, access control, automatic handoff, durable custody and publication are not established by this document.

## Integration gates

- **Gate 1: offline merged candidate.** Combine the frozen controller policy and runtime adapter in one isolated candidate. Preserve terminal precedence, finite budgets, context-bound evidence and approvals, one-writer custody, strict parsing, duplicate handling, restart recovery, bounded child output and timeout behavior. Run normal and optimized interpreter modes, repeat deterministic tests, negative controls and actual semantic mutations. Do not accept stipulated passing labels.
- **Gate 2: isolated real local readback.** Use a disposable fixture repository and harmless pinned verifier. Read actual file and Git revision hashes, actual verifier binary identity, actual OS lock/lease, actual exit status and bounded output. Test context drift before/during/after the run, missing or conflicting receipts, stale identity, lock loss, timeouts and wrong expected outcomes. Producer results require independent replay. Scope excludes live application or QA effects.
- **Live wiring: separately authorized.** Only after the combined candidate is independently reviewed and actual applicable gates pass may a sole writer propose a minimal live adapter under owner-approved scope. Do not interpret a model proof or synthetic pass as live authorization. Preserve truthful assertions and existing security boundaries. A real QA run needs its own current evidence and result.

## Artifact custody and delivery

Screen each completed research artifact and its supporting receipts for private paths, identities, secrets, machine details and generated build artifacts. Keep immutable originals; use a successor for corrections. Publish matching bytes to all three owner-approved destinations:

1. Private GitHub staging on an isolated research/docs branch.
2. The owner's iCloud Drive.
3. The owner's private Google Drive.

Record exact filename, byte size, SHA-256, manifest coverage, destination readback and relevant branch/commit or file reference. Do not rebuild a sealed archive merely to transfer it. A failed or unconfirmed transfer is not delivered. Avoid duplicate uploads or concurrent repository writers. Never change sharing permissions or publish publicly as a transfer workaround.

## Independent replay and public boundary

Independently inspect the same screened artifact and outer digest, verify the manifest, rerun applicable native proof checkers and semantic false controls, and compare test evidence. Document what did not run, unresolved issues, and conditional assumptions. Review opinions do not replace actual execution or human expert acceptance.

Private staging is not public promotion. An owner-approved public promotion must be a distinct action on the exact screened revision, after required independent native replay and honest scope review. Preserve frozen specifications, existing application code, QA evidence and Factory boundaries. No claims of live enforcement until actual integration and runtime qualification establish them.
