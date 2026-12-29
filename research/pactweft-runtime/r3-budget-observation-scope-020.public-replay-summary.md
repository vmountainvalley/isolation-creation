# Public Independent Native Agda Replay Summary — `r3-budget-observation-scope-020`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-BOUNDED-INQUIRY-R2-CANDIDATE-R3-01.zip`](../pactweft/PACTWEFT-AGDA-BOUNDED-INQUIRY-R2-CANDIDATE-R3-01.zip) (`7978` bytes, `12` members)
- **Archive SHA-256:** `37b28933af8c32d967334ef2fa1b87776c9ccd5045d6d82d302db9c14c1f28ba` (inner `SHA256SUMS`: `11/11 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Budget & provider-observation scope separation (`BudgetObservationScope.agda`), preventing missing/unobserved telemetry from laundering into zero cost or PASS.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `BudgetObservationScope.agda` | `0` | `30e260fccaa5205f37b8ea862f9386cb6d52ea2d70731833f7d4794479b2451a` |

## Semantic Negative Controls (`7 / 7` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `FalseConflictTrusted.agda` | `42` | `[UnequalTerms]` | `12ea64b645104a4812315bc1d69b4df43950f6bc28f0ef59787931f81c644070` |
| `FalseDeniedNoCharge.agda` | `42` | `[UnequalTerms]` | `90b8ad7e07587f5a9680beec3bd0e30cfca38d9408374ed776a6488b0727214e` |
| `FalseDuplicate.agda` | `42` | `[UnequalTerms]` | `eb7e75bf2c141905facd3758230a4d614b6e1fab0b7650151ec74cc8e1610a5c` |
| `FalseForeignScope.agda` | `42` | `[UnequalTerms]` | `96eb3258e7ce29da4b1f492ec8e844ff5b63fbf3efeaa56bdbf0356e80762f47` |
| `FalseMissingRefund.agda` | `42` | `[UnequalTerms]` | `ecbbe3ee7b28f07fbb71811c2ed474451c7e1ccd702f1aea1883e2c5c0b26e21` |
| `FalseTokensAuthorize.agda` | `42` | `[UnequalTerms]` | `73178d3fb4d7c25daeb8abeca73e703225376eca0963d3e1b96d8ba265681ae4` |
| `FalseTokensReopen.agda` | `42` | `[UnequalTerms]` | `485bd99050c53497c8ce42a3e1603df92e0342d9bce622df9129feb68ca3dcfd` |

*Research formal model only; does not establish production qualification, cryptographic signature enforcement, or mechanized cross-language equivalence. Original documentation: CC BY-SA 4.0.*
