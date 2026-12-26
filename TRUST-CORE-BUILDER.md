# Build an independent Trust Core — reference design
December 26, 2026 • Proposed architecture for independent implementation and review, not a certified product or interoperable protocol specification.

## For software builders

This is for software design and review, not a ready-to-use service. Do not rely on a system built only from this guide for real private data; seek expert review. Anyone may independently create a local trust service for their own devices, people, content and applications. You do not need our federation, approval, keys, AI provider, or an Internet connection for local use. Use mature libraries and the simplest adequate design. Never use someone else's trust roots or private keys. A fork has its own identity and trust relationships; compatibility and voluntary federation are separate future goals.

**Post-quantum migration is a design requirement.** Design for algorithm agility and the finalized NIST standards in FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), and FIPS 205 (SLH-DSA). Their selection, platform support, hybrid interoperability, migration, and real-device qualification remain proposed and unverified. No post-quantum security claim applies to this practice preview.

## Five boundaries

| Component | Responsibility | Explicit non-authority |
|---|---|---|
| Identity | Identify an enrolled person, device or publisher; use platform authentication | Does not grant access or voting rights |
| Confidentiality | Keep local documents encrypted with authenticated encryption and access control | Encryption alone does not establish identity |
| Authenticity | Verify a signed release or educational resource against deliberately established publisher trust | Hashes alone are not publisher authentication; no implication of currentness |
| Authorization | Explicit, scoped permissions; deny by default; revoke deliberately | An AI suggestion, local admin or publisher is not automatically authorized by a remote community |
| Governance | Advisory preferences and recorded human decisions only in V1 | No binding remote voting, balances or automated governance |

## Build in stages

1. **Local private workspace.** Choose a supported OS and maintained system crypto library. Define assets, users, device ownership, data flows, retention and recovery needs. Use separate data-protection, identity and release-signing keys; choose platform-backed storage where supported. Document hardware support and fallback honestly; don't silently substitute exportable keys for hardware-protected ones. Use authenticated encryption for private content with standard library nonce management. Store backups separately, encrypted, and demonstrate restoration with invented data before real data enters. No open network service is necessary.
2. **Read-only provenance verifier.** Use The Update Framework (TUF) as the update baseline: separate trust roots and delegated signing, versioned metadata, expiry, target hashes and supported rotation. Start from a trusted root acquired independently, rather than trusting whatever a download supplies. Use SLSA provenance as a reference for tying build outputs to source/revision. Show the exact artifact, publisher trust basis, verification result, version and limits. A hash match is integrity only. Do not execute imported content automatically.
   **Two distinct modes:** Current update acceptance uses standard TUF verification requirements, including expiry relative to a trustworthy reference time, trusted metadata and retained trustworthy version state. If required freshness, trustworthy time or version state is unavailable, current acceptance fails closed. Where separately applicable revocation or current-authority evidence is required, its unavailability also prevents current acceptance. Expired or uncertain metadata must not authorize a current update. Historical archive inspection may examine integrity and authenticity against an independently justified historical trust reference, recording the artifact and reference date and scope. Label it “Historical evidence only; current freshness and revocation unknown offline.” This neither renews metadata nor bypasses TUF, upgrades trust, authorizes installation, or proves the archive is latest.

3. **Identity and permissions.** Use OS-native user presence and established authentication; distinguish two factors from two prompts for the same factor. Grant access by object and purpose, explicitly and narrowly. Design consent, revocation, recovery, and audit together. Record the actor, action, object, result and version without logging secrets or documents. Keep recovery of personal data separate from restoration of trust authority. Do not introduce backdoors or automatically restore revoked authority.
4. **Independent groups and optional sharing.** Each group chooses its own trust roots, publishers, policies and members. No global owner, mandatory token, or dependence on the founding station. Sharing, cross-group trust, and connected services are separately qualified capabilities and off by default. An offline device cannot determine whether an unseen later event exists; show the last trusted observation and its date, version and scope, not an invented green status. If essential evidence is missing, keep the decision unresolved.
5. **Future migration.** Inventory cryptographic algorithms and version the trust format. Evaluate standardized post-quantum algorithms (NIST FIPS 203 ML-KEM for establishment; FIPS 204 ML-DSA and FIPS 205 SLH-DSA for signatures). Platform support, safe migration, coexistence, rollback handling, and interoperability need expert review and actual device testing. Use standardized or platform-reviewed hybrid schemes where appropriate; do not invent bespoke hybrid constructions.

## What to specify before implementation

Write a short architecture document with: roles; data classification; trusted/untrusted inputs; per-purpose key lifecycle; enrollment, authorization and revocation policies; authenticated artifact metadata and versioning; recovery policy; offline/time assumptions; privacy and audit policy; error states; supported hardware and a test matrix. Document exact library and OS versions after selection. Keep private material out of the specification. Use established interfaces and standards instead of designing custom cryptographic primitives. This reference is intentionally not a wire-format or production interoperability claim.

## Verify before trusting

Use known public conformance vectors and disposable fictional records on devices you own or have explicit permission to test. Independently review implementation, configuration, privacy and actual artifact identity. Demonstrate good data verifies, changed data is rejected, wrong publisher is rejected, unavailable key is handled safely, expired or untrusted metadata is not promoted, lost device recovery does not confer new authority, and backup restoration preserves confidentiality. Test keyboard and accessibility, readable status labels, explicit sharing consent, cancel and recovery. Record exact artifact revision, test environment, actual results and limitations. Use PASS/FAIL/NOT_RUN/NOT_APPLICABLE only for a defined check; separate architecture proposal, machine evidence and qualified human review.

## Beginner experience

Home offers Learn, Library, Create, My tools and Help. Under My tools: **My devices**, **My private files**, **Verify a download**, **Backup and restore**, **Sharing**. The default is local only. Display plain language: “File matches the published copy”, “Publisher not established”, “Last checked [date]”, “Not available yet”, or “Needs review”; never say “safe” merely because a checksum matches. Advanced view shows algorithms, key origin/type (never values), source identifiers, evidence and policy. One guided task at a time; no raw secrets in chat, logs or exported diagnostics. All consequential actions require understandable consent. Help should work offline and explain how to undo what can be undone.

## Independent reference reading

- [Apple CryptoKit](https://developer.apple.com/documentation/cryptokit) and [Secure Enclave key protection](https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave) — platform crypto, candidate hardware key storage; confirm device/OS capabilities.
- [NIST authentication and authenticator management](https://csrc.nist.gov/pubs/sp/800/63/B/4/final) and [NIST key management Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) — reference requirements for identity and key lifecycle.
- [The Update Framework specification](https://theupdateframework.github.io/specification/latest/) — role-separated update verification; freshness depends on reliable reference time and available metadata.
- [SLSA provenance v1.2](https://slsa.dev/spec/v1.2/provenance) — artifact origin and build evidence.
- [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) — migration references, not a claim that any given device has qualified hardware support.

## Present project evidence and limits

The public research baseline is GitHub commit 596649187b0e37da4d113fb1c02d469773f9bfb3. [Trust Core overview](https://github.com/vmountainvalley/isolation-creation/blob/596649187b0e37da4d113fb1c02d469773f9bfb3/TRUST-CORE.md). Pactbraid's 26 elementary mathematical propositions have machine-check evidence, not a production cryptographic protocol proof. The private practice candidate has unencrypted notebooks; Trust Core and federation are not qualified. Nothing here authorizes real-world access, deployment, operational testing or binding decisions. Independent teams may use these design goals, develop alternatives, and publish their own evidence without requiring affiliation.

Please contribute one reviewed design improvement through the [public backlog](https://github.com/vmountainvalley/isolation-creation/issues/1). Specify the source version, assumptions, test evidence, and what is still unknown. Never share private keys, tokens, personal data or device serial numbers.
