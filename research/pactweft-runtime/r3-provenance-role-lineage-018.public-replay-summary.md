# Public Independent Native Agda Replay Summary — `r3-provenance-role-lineage-018`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-CANONICAL-PROVENANCE-CANDIDATE-R3-01.zip`](../pactweft/PACTWEFT-AGDA-CANONICAL-PROVENANCE-CANDIDATE-R3-01.zip) (`6479` bytes, `11` members)
- **Archive SHA-256:** `68aa8f8e0f11da4fa94c82810f56ddc25ac91d93db17e8b32ced45a875cdbc5a` (inner `SHA256SUMS`: `10/10 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Role-scoped provenance lineage authority (`RoleLineageAuthority.agda`), preventing role confusion and unauthorized provenance rebinding.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `RoleLineageAuthority.agda` | `0` | `86263d4cc0be15e67641b8757eb9977fd17e4bd9ccb82e2149175a0946e5158c` |

## Semantic Negative Controls (`7 / 7` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `FalseRevokedGrant.agda` | `42` | `[UnequalTerms]` | `fb85ea45215b89b4472956414622f4913d667ef468d1b733a6d77fa05e275b8f` |
| `FalseStaleDelegation.agda` | `42` | `[UnequalTerms]` | `304d17195c3fb9a4b81b3e701de7071c588b58f514176857e1e57d62abcbae14` |
| `FalseStaleKey.agda` | `42` | `[UnequalTerms]` | `c0a7d347bdd27831a6d44cb13cd1dfc5daa3d15a0ff092ed470d0a0ceccdedd2` |
| `FalseUnknownKey.agda` | `42` | `[UnequalTerms]` | `705fe79a39fef029dfd88d804d7a4c0bb5b3c8f5cc695aa100593eb1e099db5b` |
| `FalseWrongLineage.agda` | `42` | `[UnequalTerms]` | `14f4ce8012a3111b7faa66b76bc960c9661b6d993f06ddcce05882a421e5da1a` |
| `FalseWrongOccurrence.agda` | `42` | `[UnequalTerms]` | `23373e164e73829b5075bb04a2d2f45c590d6bac8874db6f072efd15d8bd96f0` |
| `FalseWrongRole.agda` | `42` | `[UnequalTerms]` | `a94bb10cc281a2adf029567db80beadaf0417bfc44bdfc0335b8e0120120941a` |

*Research formal model only; does not establish production qualification, cryptographic signature enforcement, or mechanized cross-language equivalence. Original documentation: CC BY-SA 4.0.*
