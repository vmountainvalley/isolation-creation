# Studio Independent Replayer Evidence — `agda-cross-stack-nonlaundering-005`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-cross-stack-nonlaundering-005`
- **Lane:** `cross-stack-agda`
- **Builder (`actor`):** `crypto-math` (builder evidence `agda-cross-stack-nonlaundering-005.builder-evidence.txt`, SHA-256 `1cf28e85b207e57533784b7dee20adf061ee16d6b8a65ae594c82272da6d74c6`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `4a9bfeb3f8711365ad47d2b8e8042fcf82619ecc` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `17e6a6911879f36d427d8e310f266d2d5f54879e`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-CROSS-STACK-NONLAUNDERING-CANDIDATE.zip` (`6,323` bytes)
- **Archive SHA-256 (`artifact_sha`):** `d484ac68e45651849d0c0d5ead027ca260223bf948afb158a743623766557afe`
- **Candidate Context SHA (`context_sha`):** `9981e0e4c5cdd4c8db8b4f2bbe422b2056661f372d084bf5eadd07104a369df4`
- **Occurrence ID (`occurrence_id`):** `69c793df75b84d0dea5987a9cc8979f137ca56df8f949967d06b1225cd113024`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **44 / 44 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **85 / 85 OK**
- Archive internal `SHA256SUMS`: **7 / 7 OK**
- `postulate` / `TRUST_ME` / `unsafe` scan across all 5 `.agda` files: **0 hits**
- Targeted privacy scan across all unpacked files: **0 hits**
- Producer files modified: **none**

---

## Observed Compiler & Native `--safe --without-K` Replay Results

**Observed compiler (`agda --version`):**
```text
Agda version 2.9.0
Built with flags (cabal -f)
 - enable-cluster-counting: unicode cluster counting in LaTeX backend using the ICU library
 - optimise-heavily: extra optimisations
```

### 1. Positive Module (`CrossStackNonLaundering.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> CrossStackNonLaundering.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`4 / 4` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseMissingAdmission.agda` | `42` | `[UnequalTerms]` — `hold` ≠ `researchPass` (`consume (just ctx) [] progress wanted base ≡ researchPass`) |
| `FalseMissingReason.agda` | `42` | `[UnequalTerms]` — `hold` ≠ `researchPass` (`consume (just ctx) registry progress wanted missingReason ≡ researchPass`) |
| `FalseStaleTally.agda` | `42` | `[UnequalTerms]` — `hold` ≠ `researchPass` (`consume (just ctx) registry progress wanted oldTally ≡ researchPass`) |
| `FalseStaleVote.agda` | `42` | `[UnequalTerms]` — `hold` ≠ `rawPair 41` (`consume (just ctx) registry pairMode wanted oldVote ≡ rawPair 41`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `CrossStackNonLaundering.agda` and its 4 semantic false controls only. Does not establish formal cross-language equivalence with Lean, real cryptographic signatures, production software, or QA/app/public release authorization.
