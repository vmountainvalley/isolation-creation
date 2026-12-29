# Public Independent Native Agda Replay Summary — `r3-scoped-closure-partition-repair-025`

- **Status:** `FINAL_FORMAL_PASS` *(sealed under Pactweft R3; raw private authority records and internal identifiers intentionally omitted from public distribution)*
- **Archive:** [`PACTWEFT-AGDA-EVIDENCE-LATTICE-CLOSURE-CANDIDATE-R3-02.zip`](../pactweft/PACTWEFT-AGDA-EVIDENCE-LATTICE-CLOSURE-CANDIDATE-R3-02.zip) (`11200` bytes, `14` members)
- **Archive SHA-256:** `0816a41da7f18f2071402e52ad69886eced58313df4466e799b29398454f3cff` (inner `SHA256SUMS`: `13/13 OK`)
- **Native Compiler:** `Agda version 2.9.0` (`--safe --without-K`, `arm64` macOS binary SHA-256 `4d1e3a8e82180d79c189337e0f69e7fbdda227e4c6110940b7db51c4b9d458ca`)
- **Static Checks:** `0` postulates, `0` unsafe pragmas, `0` warnings, `0` privacy hits
- **Scope:** Scoped closure partitions (`ScopedClosurePartitions.agda`, repaired successor to retired `019`): partitioned evidence-set closure & duplicate-inflation resistance across disjoint scopes.

## Positive Module
| Module | Exit Code | Output SHA-256 |
| --- | --- | --- |
| `ScopedClosurePartitions.agda` | `0` | `134913b366268acb3c98ba84a896adcb92d12717d8cd50134b8cda46d2ebc8b2` |

## Semantic Negative Controls (`8 / 8` Genuine `[UnequalTerms]`)
| Control Module | Exit Code | Diagnostic | Combined Output SHA-256 |
| --- | --- | --- | --- |
| `controls/FalseCrossOccurrenceSeal.agda` | `42` | `[UnequalTerms]` | `992a129992bb85e7ce08237117abeb2941432252294729ad7882e6730e97e319` |
| `controls/FalseCrossScopeSeal.agda` | `42` | `[UnequalTerms]` | `99a085ba4eedb3ef3051a178d70dbdee878c2ae14a0721455df9658000ccef5a` |
| `controls/FalseDuplicateInflation.agda` | `42` | `[UnequalTerms]` | `0a6658b4fc84ba11c889f1b012a8503943b7b56cc47aababfc291f1ac87de858` |
| `controls/FalseIncompleteAgreement.agda` | `42` | `[UnequalTerms]` | `4b16b5519674119fc76a9e20416e7b9f231dd9b65ab8f64138969ce7f37b74d3` |
| `controls/FalseMissingSeal.agda` | `42` | `[UnequalTerms]` | `ffec3d1a189963e18c1d24d75888524c76151bcd2948b013fb71eb68929714eb` |
| `controls/FalseThreeArrivals.agda` | `42` | `[UnequalTerms]` | `6a72c719420856b6baab23aeba6c9f91e64bf3d07d41e8a8392ad16970cfa967` |
| `controls/FalseUnauthorizedSeal.agda` | `42` | `[UnequalTerms]` | `19a42339fea188756747d5693ec9fc545c48b9dccd4f7ed96e999899d6f2fcad` |
| `controls/FalseWrongRosterSeal.agda` | `42` | `[UnequalTerms]` | `704bdf3769290d229e741b246b70f829ee2142fde30982ac67de5477e2124f1c` |

*Narrow mathematical research model only; does not establish full implementation equivalence, production security, comparative superiority, or token savings. Original documentation: CC BY-SA 4.0.*
