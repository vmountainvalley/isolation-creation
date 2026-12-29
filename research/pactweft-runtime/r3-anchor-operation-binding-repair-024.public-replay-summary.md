# Public Independent Native Agda Replay Summary — `r3-anchor-operation-binding-repair-024`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-ANCHOR-RECOVERY-CANDIDATE-R3-02.zip`](../pactweft/PACTWEFT-AGDA-ANCHOR-RECOVERY-CANDIDATE-R3-02.zip) (`8058` bytes, `10` members)
- **Archive SHA-256:** `eeeb43ceefb77782d043595162a74b606824719473ff84ca2a5b2269a544aaee` (inner `SHA256SUMS`: `9/9 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Anchor-operation binding (`AnchorOperationBinding.agda`, repaired successor to retired `017`): exact reservation-to-operation anchor binding & anti-replay without inversion-depth failure.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `AnchorOperationBinding.agda` | `0` | `f80a7c81899e616f926c114bf2f833c43e85cfddf31d0d40f0dc0ede026d9b10` |

## Semantic Negative Controls (`5 / 5` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `FalseCrashPermit.agda` | `42` | `[UnequalTerms]` | `b0e5add2b53022d9b2cfca02410acddf0667c377225604e9870dc102c7d2bde4` |
| `FalseJointRollbackCounts.agda` | `42` | `[UnequalTerms]` | `885f514b1a408f986676d16d2937da61fc3238487b5e69cef14df799168d835f` |
| `FalseRepeatedIssue.agda` | `42` | `[UnequalTerms]` | `3d2ae65a121f394a3b96dffdc90d4d278d46001dc4bfbc8f3aab6f4158780782` |
| `FalseStaleLocal.agda` | `42` | `[UnequalTerms]` | `afa87b1ddd05fcedb32116c3d438d7a9d0fea3fe3ef7b800446c0ac7e12bcc6b` |
| `FalseStaleRef.agda` | `42` | `[UnequalTerms]` | `291f4762b06f1ee94a4b4435968e24bfe54b59298095b4333449434e50c410fb` |

*Narrow mathematical research model only; does not establish full implementation equivalence, production security, comparative superiority, or token savings. Original documentation: CC BY-SA 4.0.*
