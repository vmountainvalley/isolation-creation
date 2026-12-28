# Studio Independent Replayer Evidence — `agda-bounded-inquiry-003-r2`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-bounded-inquiry-003-r2`
- **Lane:** `bounded-inquiry-r2`
- **Builder (`actor`):** `math-inquiry` (builder evidence `agda-bounded-inquiry-003-r2.builder-evidence.txt`, SHA-256 `36d71deb4f71fd85366099688fedd6aab7ee2bb907ab33ebf244d03c5725155c`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `4a9bfeb3f8711365ad47d2b8e8042fcf82619ecc` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `a3258129a331923261f45827f9cf455e2c350450`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-BOUNDED-INQUIRY-R2-CANDIDATE.zip` (`6,570` bytes)
- **Archive SHA-256 (`artifact_sha`):** `bf429484c9b0726953652fdb2eb2e190ae2f944b1719b0bd711fe5e45bbaea8d`
- **Candidate Context SHA (`context_sha`):** `ec2fd8704ae5a60ba01c813379346ec204f30e5cd86364d4b7e3b23d66337236`
- **Occurrence ID (`occurrence_id`):** `97377e82b6ab91c7be7b02883d4c0c000a129023f3c56149492a9d5421892280`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity, R1→R2 Diff & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **44 / 44 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **85 / 85 OK**
- Archive internal `SHA256SUMS`: **8 / 8 OK**
- **R1→R2 Source Diff Audit (Zero Weakened Obligations):**
  - `BoundedDurableInquiryAgda.agda`: sole delta is line 202 parenthesizing negation (`× ¬ (answer a ≡ answer b)` → `× (¬ (answer a ≡ answer b))`).
  - `FalseBudget.agda`, `FalseDisproof.agda`, `FalseFixedPair.agda`, `FalseOverhead.agda`: **all 4 byte-identical to R1**.
  - Original R1 `agda-bounded-inquiry-003` (`HOLD_UNKNOWN`) remains preserved untouched.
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

### 1. Positive Module (`BoundedDurableInquiryAgda.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> BoundedDurableInquiryAgda.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`4 / 4` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseBudget.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just 0` (`run 2 (fresh ∷ duplicate ∷ replay ∷ []) ≡ just 0`) |
| `FalseDisproof.agda` | `42` | `[UnequalTerms]` — `true` ≠ `false` (`hasSolution hidden ≡ false`) |
| `FalseFixedPair.agda` | `42` | `[UnequalTerms]` — `false` ≠ `true` (`answer routeLeftA ≡ answer routeLeftB`) |
| `FalseOverhead.agda` | `42` | `[UnequalTerms]` — `3` ≠ `1` (`length (overheadPlan routeLeftA) ≡ 1`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `BoundedDurableInquiryAgda.agda` (R2) and its 4 semantic false controls only. Does not establish formal cross-language equivalence with Lean, production software, or QA/app/public release authorization.
