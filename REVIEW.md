# Conceptual note for independent academic review — R1.3.6
**DRAFT — NOT SENT.** This requests critical review of a narrow civilian mathematical question, not endorsement, implementation, or product qualification. Work has been AI-assisted; no independent human approval is claimed.

## Scope and observation model

Consider a small community recording decisions. Abstract participants and an observer have access to an admitted record history; records may be lost or withheld, a device may restore older files, and a participant may sign conflicting statements. These are model assumptions, not verified properties of a particular implementation.

**Observation A** is static surviving information. **Observation B** additionally assumes independently authorized bounded communication, with a known upper bound on reply time for the relevant responders. This timing bound and responder availability are conditional assumptions, not automatic assurance from a network session or deadline. No communication mechanism is proposed.

## Three conditional claims

| Claim | Mathematical scope and assumptions |
|---|---|
| **C1 — Chain integrity relative to known origin** | For a defined genesis and admitted chain, assume the observer holds all authenticated predecessor-linked records from that known origin to an independently trusted anchor, and the relevant cryptographic commitments have collision and second-preimage resistance. These conditions support checking continuity and integrity of the *held admitted chain* relative to that origin. They do not prove every relevant event was admitted, exclude unknown pre-origin history, or establish that no later record exists. |
| **C2 — Count and overlap** | In a fixed authenticated roster, distinct signer identities and an exact quorum rule define mathematical sets. A shared correct signer conclusion is conditional on the actual assumed bound on participants signing conflicting positions within the same decision scope, together with the applicable intersection premise. No such behavior bound or roster authenticity is proven here. For three abstract members, two sets of two necessarily share at least one member; overlap alone does not demonstrate that member's behavior or retained knowledge. |
| **C3 — Static freshness** | Under a model permitting an admitted successor to remain undelivered, histories with and without that successor may give the same A observation and different freshness at the defined reference point. If the model admits this pair, no decision using A alone can distinguish both correctly. This is a conditional logical implication; it does not assert such a pair exists under terminal commitments or a different model that excludes the premise. |

A hypothetical unanimous in-person record may evidence that meeting under trustworthy membership, identity, participation, record and prior-state/reference assumptions. It is not alone evidence that the record is the newest or that all relevant history is complete.

## Mathematical evidence, not system qualification

Independent rerun of the original frozen Lean arithmetic sources accepted 26 named results in three modules; false control rejected. Independent execution of the same reviewed Z3 checker returned exit 0 and 26 covered rows, including step/base and derived checks, not a separate full trace induction or independent transcription. A bounded finite rational-ceiling check found zero violations across 482,403 comparisons. This closes the narrow replay evidence for those exact mathematical checks only. The 26 abstract obligations concern exact threshold ordering, numerical count/overlap inequalities, allocation identities and toy fixed-pool conservation conditional on move premises. The separate proposed roster-set lemma lies outside the frozen 26 and is externally reported only. Separately, the custodian ran native non-hermetic Agda 2.9.0 / standard library 2.4.1 on fresh exact source and library trees: all 26 mapped counterparts accepted (exit 0); intentional false control rejected (exit 42, UnequalTerms). Interfaces were confined to scratch trees; the default tool-data directory was used. See [Agda local replay receipt](AGDA-REPLAY-RECEIPT.md). The mapping is not formal cross-language equivalence or independent human statement-equivalence review; external six-kernel comparator and JavaScript results remain reported, not independently rerun. No arithmetic finding establishes implementation integer semantics, roster validity, signer behavior, real ledger ordering, authority, availability or consensus.

## Three questions

1. Are C1–C3 and their stated assumptions mathematically precise and appropriately separated? Which known results cover each under their particular models, and where do those models stop?
2. What independent evidence could justify the admitted-origin/anchor, identity, roster, behavior and observation assumptions? What formal semantic correspondence is still needed for the arithmetic across tools?
3. What evidence distinguishes these bounded claims from product qualification, and is advisory-only V1 a clear enough boundary to prevent unsupported binding authority?

A possible research contribution is only a precise statement of the conditions and limits above; no novelty is claimed. Review prerequisites: exact 26 original statements and historical mapping, complete independent replay/provenance evidence, exact current normative specification and actual user-facing wording. Some remain unavailable. **Advisory-only V1, independent human submission HELD, no public or binding qualification.**

References: [Malkhi–Reiter, Byzantine Quorum Systems](https://doi.org/10.1007/s004460050050); [SUNDR](https://www.usenix.org/conference/osdi-04/secure-untrusted-data-repository-sundr); [RFC9162 §2.1.4](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.4); [Dwork–Lynch–Stockmeyer](https://dwork.seas.harvard.edu/publications/consensus-presence-partial-synchrony); [Bailis et al., Coordination Avoidance](https://www.vldb.org/pvldb/vol8/p185-bailis.pdf); [TUF specification](https://theupdateframework.github.io/specification/latest/index.html); [Lean validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/); [Safe Agda](https://agda.readthedocs.io/en/stable/language/safe-agda.html).
