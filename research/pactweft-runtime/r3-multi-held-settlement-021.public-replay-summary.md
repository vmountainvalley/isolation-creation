# Public Independent Native Agda Replay Summary — `r3-multi-held-settlement-021`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-HOLD-LIFECYCLE-CANDIDATE-R3-01.zip`](../pactweft/PACTWEFT-AGDA-HOLD-LIFECYCLE-CANDIDATE-R3-01.zip) (`9351` bytes, `12` members)
- **Archive SHA-256:** `c19d9a24b1f9ddd05bf14bd719c4e92cdba5b991c7a8f4844d8d0b32b0a71947` (inner `SHA256SUMS`: `11/11 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Multi-held occurrence settlement (`MultiHeldSettlement.agda`): retiring multiple independent `HOLD_UNKNOWN` tasks without budget refund or silent `PASS` laundering.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `MultiHeldSettlement.agda` | `0` | `860608d436981cba06be85d62761aa59d6085abcea51435d8125b590ad85f0fd` |

## Semantic Negative Controls (`7 / 7` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `FalseChangedDigest.agda` | `42` | `[UnequalTerms]` | `efddc15a6dec5bc719488f8fbd23343bd93e767a6695359352b53a7f967c5434` |
| `FalseChangedReason.agda` | `42` | `[UnequalTerms]` | `8015eebc8b64893c6856c7d700bd24faea1b7076103566a3442413c7c167de83` |
| `FalseCrossOccurrence.agda` | `42` | `[UnequalTerms]` | `ed772915f7b5e5906a2daeeb10615e1f1782c1f94ebd9188de500186df7531b1` |
| `FalseRefund.agda` | `42` | `[UnequalTerms]` | `b616c5a3194a946975fbffd1fadc7fe9084c450bb35944129043c8d58152673c` |
| `FalseSelfIndependent.agda` | `42` | `[UnequalTerms]` | `57cd459218eea7ea4611de7eb9268ac32947c0a2c2f1d4ddbac5a9d2357fc15e` |
| `FalseStaleAck.agda` | `42` | `[UnequalTerms]` | `a679baa535c0c6c19d1c23d9846522cee842be11999f9ba338ec06b94181cd85` |
| `FalseUnrelatedRelease.agda` | `42` | `[UnequalTerms]` | `c269324b4748d1db0d072d59d4055eeb951124f13a827c4d3420d8f920188ddd` |

*Narrow mathematical research model only; does not establish full implementation equivalence, production security, or token savings. Original documentation: CC BY-SA 4.0.*
