# Advisory-only V1 — not qualified for binding governance or a production protocol

## Isolation Creation — Pactbraid mathematical research release
This Isolation Creation research repository is prepared to contain only the Pactbraid mathematical research record. It includes no Isolation Creation application source or application release. It contains a narrow, abstract mathematical research record. It does not implement a protocol, consensus, governance, money handling, security, device identity, networking or an application. The owner has approved these mathematical research materials for the intended public repository vmountainvalley/isolation-creation under the file-specific terms below. Preparation does not mean the repository or package has already been published.

Pactbraid is a proposed research topic concerning record history, counting and shared decision accountability for independent communities. The related civilian application's current boundary is advisory-only informational decisions, without automatic effects on rights, membership, rates, funds or transactions. This package is not a tool for those decisions.

## Proposed purpose and contribution
The research asks how independently organized civilian communities could keep understandable records of shared discussions and decisions when connectivity, device availability and historical evidence are imperfect. Its broader purpose is to study which mathematical claims remain valid under clearly stated assumptions and which observations are insufficient to establish current history or authority.

Within Isolation Creation, Pactbraid is a proposed research direction for accountability and informational shared decisions. The current V1 scope is advisory-only. The intended benefit is greater clarity about preferences, disagreement and uncertainty while respecting communities' autonomy. These are proposed benefits, not demonstrated protocol guarantees.

What the project is doing now: making this narrowly scoped mathematical research available for open review at the intended owner-approved GitHub destination; inviting critique of the exact arithmetic statements, assumptions, and evidence; and treating unresolved questions about historical completeness, currentness and authority as research rather than implemented governance. Future independent contributors should examine the exact premises, reproduce the mathematical checks in their own trusted environments, and distinguish conditional mathematical statements from product behavior. No claim of novelty, production readiness, or binding consensus is made.

## What is included
- `PROJECT.md`: broader Isolation Creation civilian project purpose, current practice-candidate limits and contribution goals; no application source.
- Three byte-identical original Lean arithmetic modules, containing 26 statements and proofs: 11 threshold/count inequalities, nine allocation/partition identities, and six abstract non-monetary fixed-pool conservation results.
- `REVIEW.md`: conceptual review note with C1–C3 and three academic research questions. Draft only, not sent.
- `STATEMENTS.md`: exact 26 original mathematical statement headers, abstract definitions and historical cross-language correspondence, with proof bodies omitted in that companion.
- `EVIDENCE.md`: scope-specific historical and independently replayed mathematics.
- `PROVENANCE-AND-LICENSE.md`: source attribution, exact source hashes, approved file-specific licenses and exclusions.
- `LICENSE-APACHE-2.0.txt` and `LICENSE-CC-BY-SA-4.0.txt`: full canonical license texts.
- `SHA256SUMS`: candidate member digests; does not represent a digital signature.

## Reproduce only the mathematics
Use an already available trusted Lean 4.37.1 environment (the historical/current independently observed version). From the root of this candidate, these commands are mathematical checks only. No dependency download, package installation, runtime service, network activity or application execution is required or authorized by this README.

```sh
lean --version
lean Thresholds.lean
lean Allocation.lean
lean ToyAccounting.lean
```

Expected: all three modules accept and print their original mathematical axiom summaries. A deliberately false natural-number equation should fail. The following candidate negative control is expected to exit nonzero; it is an illustrative reproduction command, not a byte-for-byte claim about the earlier false-check input.

```sh
printf '%s\n' 'import Lean' 'example : (1 : Nat) = 2 := by decide' | lean --stdin
```

These commands were not run while assembling this release candidate. They do not perform an independent cross-language proof or a product test. The external Z3 and other checker materials are not bundled because their release provenance/licensing is unresolved; their narrow reported and locally replayed numerical results are recorded separately.

## Licensing

Original mathematical proof code is Apache-2.0. Original research documentation is CC BY-SA 4.0 International. The statement companion contains excerpts of Apache-licensed proof source; its prose and arrangement are CC BY-SA 4.0. See the file-by-file scope, attribution and canonical texts in PROVENANCE-AND-LICENSE.md. Third-party rights are not granted.

## Read the limitations
26 accepted arithmetic obligations and finite arithmetic checks are not evidence of a qualified consensus, current decision authority, historical completeness, signer behavior, actual transaction order, recovery authority, privacy, security, availability, or runtime integer equivalence. Independent human review remains pending and not sent. No public or binding qualification is claimed.

Read `EVIDENCE.md`, `REVIEW.md`, and `PROVENANCE-AND-LICENSE.md` before distributing.
