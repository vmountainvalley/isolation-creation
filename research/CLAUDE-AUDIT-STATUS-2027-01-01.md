# Claude audit status

1 January 2027 · Isolation Creation

**Each audit ended on HOLD overall.** Claude reported zero `MUST_FIX` findings for the versions listed here. Some checks failed. Others had no recorded result. None of these audits authorized a software release or production use.

## Reviews archived on 31 December 2026

The first three columns of numbers count findings by severity. The final two count checks. A failed check can support an optional finding. `NOT_RUN` means the audit recorded no result for that check.

| Reviewed version | MUST_FIX | HOLD | OPTIONAL | Failed checks | NOT_RUN |
| --- | ---: | ---: | ---: | ---: | ---: |
| R7 Track A · Mac Build 49 · R5 | 0 | 7 | 8 | 2 | 16 |
| R7 Track B · CivSim · R5 | 0 | 2 | 9 | 2 | 15 |
| R7 Track C · Lean trace bridge · R4 | 0 | 1 | 12 | 2 | 7 |
| WHYISWHY · R1 and R2 together | 0 | 6 | 15 | 0 | 8 |

- **Mac Build 49.** The audit left policy decisions and native Mac checks open. The two failed checks concerned scanner timing and consistency across commands.
- **CivSim.** The review called for agreed settlement limits, a sequence for the two scale checks and a second physical Mac for replay. Two checks failed on partial output and validation of release credit.
- **Lean trace bridge.** The review lacked independent evidence of the bundle’s origin. The two failed checks concerned command identity and comparison of captured output.
- **WHYISWHY.** The audit reproduced the reported calculations from the supplied records and matched 412 manifest entries. Hardware origin and timing remained unverified. Of the six HOLD findings, one applied to R1, four to R2 and one to both. R1 had nine optional findings and R2 had six. The check log separately recorded one `HOLD` verdict for each track.

## J6 audit rounds

Both audits examined the supplied files as text and relied on supplied logs for execution evidence. Neither audit compiled or ran the reviewed package. The counts below refer to finding rows under the HOLD and OPTIONAL headings. Shared rows count once.

- **R10 · J6 and R5.3.** All three tracks were on hold. The report lists 0 `MUST_FIX`, 21 HOLD and 20 OPTIONAL rows. Open issues included proof assumptions, receipts, runtime behavior and test coverage. Source — *J6 + R5.3 Cold Audit R10*, sections 2–9, copy saved on 29 December 2026 (Eastern time), SHA-256 prefix `53a34ec55f355b98`.
- **R18 · J6 and R5.11.** The [findings](https://github.com/vmountainvalley/isolation-creation/blob/c6fa0b72177bf0e38916689aa771986d26b2ba84/research/pactweft-r5-release/J6-R18-Cold-Audit-Findings.md#L1-L23) published on 30 December 2026 list 0 `MUST_FIX`, 7 HOLD and 64 OPTIONAL rows. Runtime and Tests received `CONCUR`. Proofs, Authentication and controls, and Receipts remained on hold for outside evidence. The [release overview](pactweft-r5-release/README.md) identifies Wave 10 R2 as the proof package.

## Sources for the 31 December reviews

Counts come from the original findings and check records. The table gives the first 16 characters of each archived report’s SHA-256 digest. The reports and receipts remain private.

| Claude cold audit report | Sections | Report SHA-256 prefix |
| --- | --- | --- |
| R7 Track A · R5 · Mac Build 49 | 3–5, 8 | `1e13d8e6b5434bd4` |
| R7 Track B · R5 · CivSim | 3–5, 8 | `42d75c6a4a336c6e` |
| R7 Track C · R4 · Lean trace bridge | 3–5, 8 | `7314f79050aeaf6e` |
| WHYISWHY R1/R2 | Manifests, HOLD, OPTIONAL, NOT_RUN | `7de2291e153feb8c` |
