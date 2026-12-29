# Public Independent Native Agda Replay Summary — `r3-method-verdict-nonlaundering-023`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-CROSS-STACK-NONLAUNDERING-CANDIDATE-R3-01.zip`](../pactweft/PACTWEFT-AGDA-CROSS-STACK-NONLAUNDERING-CANDIDATE-R3-01.zip) (`6547` bytes, `10` members)
- **Archive SHA-256:** `fbe8137a0228b3bf840b885dec0d3b01556153b57d52a79e4e6485ff83e8b130` (inner `SHA256SUMS`: `9/9 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Method-verdict non-laundering (`source/MethodVerdict.agda`): formal vs. executable verdict separation preventing executable test runs from laundering into `FINAL_FORMAL_PASS`.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `source/MethodVerdict.agda` | `0` | `305a14a8c885d80b0e530f8c057b99a7d4e589e0caca1996810e1702b7294e91` |

## Semantic Negative Controls (`6 / 6` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `source/FalseCheckerMismatch.agda` | `42` | `[UnequalTerms]` | `dea4372b2e7d33018d9eda52908ec4d75f78fb4508c2d28acdd51fb3be948966` |
| `source/FalseExecutableAsFormal.agda` | `42` | `[UnequalTerms]` | `e4c1cc7e734c52038f8fb04b68243dc6b4c4fdaea1fd010baf3b736430283f09` |
| `source/FalseFormalAsExecutable.agda` | `42` | `[UnequalTerms]` | `0bbc15b5d8ffda408ef5d78f9b642a234d96f4f0f6777e081308a8bbeb9e6a71` |
| `source/FalseMissingMethod.agda` | `42` | `[UnequalTerms]` | `de25188647f10cdbddabd46b1a22b5771742895b4991a31dc26373d978b7733e` |
| `source/FalseScopeMismatch.agda` | `42` | `[UnequalTerms]` | `ecf55a4cb7c4976e5841b527c135cbcdbcc4a48acf99b49568c425fe516e0edb` |
| `source/FalseUnknownMethod.agda` | `42` | `[UnequalTerms]` | `5e07447be7bb2bc945810dc309227caadb40a9e17de1db7b26b509ea7ad057ba` |

*Narrow mathematical research model only; does not establish full implementation equivalence, production security, or token savings. Original documentation: CC BY-SA 4.0.*
