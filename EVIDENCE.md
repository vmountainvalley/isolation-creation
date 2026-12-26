# Evidence scope

This release preserves the frozen original mathematical proof sources and adds the actual December 26 native Agda replay evidence. It is not a product build or runtime test.

| Evidence | Status and limit |
|---|---|
| Original archive identity and manifest | SHA-256 `2bbce336b183ed76cfb7a9f25f69c578e3a7ef26009e289fcc5d24d8b893ece4`, 22/22 manifested file hashes, CRC pass. |
| Frozen originals: three Lean modules | Fresh independent replay using native Lean 4.37.1, commit `6be762c4573d467cf3159beda61a8e74cc269a36`: all three exits 0, 11+9+6 = 26 named theorem/axiom readouts. 24 report propext, Classical.choice, Quot.sound; two report none. Independently executed false theorem rejected exit 1. Exact narrow mathematical evidence only. |
| External replay ZIP | SHA-256 `6d03551e128faa2085738188632f67abe9bcefb5955d5bfcc800e5b48cd59c3a`, 22 files plus five directory entries, 21/21 manifested file hashes and CRC verified. Not included. |
| Z3 checker | Fresh independent execution of the same inspected math-only checker SHA-256 `a868d0580d7b71fcbc7c272950574b7deb5624b56e8dc33472eed7fd794f7539` with official pinned Z3 5.5.0 returned exit 0, 26 coverage rows. Includes checks of premises, step/base and derived rows; not a separate full induction or independent transcription. Script excluded pending explicit release rights. |
| Finite rational-ceiling check | Independently authored bounded check: 482,403 comparisons; zero observed violations. Exact retained releaseable source not confirmed, so not included. This is not an unbounded theorem or runtime qualification. |
| Agda | Fresh native Agda 2.9.0/stdlib 2.4.1: all 26 mapped counterparts checked, exit 0; false control rejected exit 42 with UnequalTerms. Scratch source/library had no pre-existing interfaces; generated caches permitted and existing default Agda tool-data directory used. [Exact scope and receipt](AGDA.md). |
| Multiple Lean kernels, comparator, JavaScript | Prior external machine evidence reported; not independently rerun. Formal cross-language equivalence and independent human review remain unestablished. |

The original numeric overlap proofs assume the premises of the stated inequalities. A separately proposed roster-set lemma was not in the frozen 26 and is deliberately excluded. Toy accounting models an abstract non-monetary relation with already-admitted movements and does not establish actual authorization, receipts, contracts or transaction order.

No application behavior, binding governance, production security, current/fresh history, completeness, consensus, real data admission or public release has been qualified. Independent human review remains pending; no academic submission, endorsement or clearance is claimed.
