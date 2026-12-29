# Public Independent Native Agda Replay Summary — `r3-canonical-record-decoder-022`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-RAW-BYTE-CODEC-CANDIDATE-R3-01.zip`](../pactweft/PACTWEFT-AGDA-RAW-BYTE-CODEC-CANDIDATE-R3-01.zip) (`5917` bytes, `10` members)
- **Archive SHA-256:** `ad5106ae619a5bbca43e38d3cb9a9529eb42555f825244b95b769d6baff9ad0f` (inner `SHA256SUMS`: `9/9 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Canonical ASCII record decoding (`CanonicalAsciiRecord.agda`): unique canonical byte-representation decoding and rejection of non-canonical/trailing/duplicate-key encodings.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `CanonicalAsciiRecord.agda` | `0` | `9f16f21d968bf3f6dbd5c05e910552b6f89b75d79459ae4742ac7ac430cdba30` |

## Semantic Negative Controls (`6 / 6` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `FalseDuplicateKey.agda` | `42` | `[UnequalTerms]` | `ab09f05683088658bf1db9b388aaccc7cdb747aff4163a32973b095448a4c824` |
| `FalseLeadingZero.agda` | `42` | `[UnequalTerms]` | `05f98af0b406030a6c546b49502d1e047469a0f343d51097cf9233b22587cd58` |
| `FalseMissingField.agda` | `42` | `[UnequalTerms]` | `c7d0fa9e39bec63711fc28c770a4cf556c3ea9d93ecbfed3f2fecb130ff554d6` |
| `FalseOrder.agda` | `42` | `[UnequalTerms]` | `59e92b12103edf3d53ccc37e0e5901174528b33efe70ac07fe6e79d73234b5df` |
| `FalseTrailing.agda` | `42` | `[UnequalTerms]` | `d87fd3e162659e92af7c14ae8b1e3e3b9e02a27c32fdf0e2537f32bde4ad5da7` |
| `FalseUnknownKey.agda` | `42` | `[UnequalTerms]` | `13a0af6d28b62ee49b9e9c323f62a60c7b41776068f7fdbb9d4230229acd2918` |

*Narrow mathematical research model only; does not establish full implementation equivalence, production security, or token savings. Original documentation: CC BY-SA 4.0.*
