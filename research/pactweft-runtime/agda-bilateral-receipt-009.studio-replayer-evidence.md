# Studio Independent Replayer Evidence — `agda-bilateral-receipt-009`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-bilateral-receipt-009`
- **Lane:** `bilateral-receipt-mirror`
- **Builder (`actor`):** `math-identity` (builder evidence `agda-bilateral-receipt-009.builder-evidence.txt`, SHA-256 `bb28e263f47b7afa6438efd139281c7e91c55e339ae34740b6d8a1e94c745041`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `9037d718c804a8f53d6189916062c9f749970000` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `b569e4c0db03ac9c85a5e8ed32761cca53266cb9`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-BILATERAL-RECEIPT-CANDIDATE.zip` (`5,780` bytes)
- **Archive SHA-256 (`artifact_sha`):** `43eff80b27d32da898321172f4955a42313868619887799f7a4ec850e7d6c015`
- **Candidate Context SHA (`context_sha`):** `97740309df5bb6de0f6d8c6e09040854246eac290032e12ced0b2b36199b372f`
- **Occurrence ID (`occurrence_id`):** `99f11d083cc9f25c5685c6b5f95a60cbdc8901f4fda392dfa3aa1bf45e0219f9`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **52 / 52 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **121 / 121 OK**
- Archive internal `SHA256SUMS`: **8 / 8 OK**
- `postulate` / `TRUST_ME` / `unsafe` scan across all 6 `.agda` files: **0 hits**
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

### 1. Positive Module (`BilateralReceiptResearch.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> BilateralReceiptResearch.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`5 / 5` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseDuplicateReceipt.agda` | `42` | `[UnequalTerms]` — `occurrence rA ∷ map ... []` ≠ `[]` (`occurrence rA ∈ map ... (rA ∷ []) → ⊥`) |
| `FalseMissingAck.agda` | `42` | `[UnequalTerms]` — `none` ≠ `some ack` (`leftAck missingFixture ≡ some ack`) |
| `FalseWrongAckUnits.agda` | `42` | `[UnequalTerms]` — `13` ≠ `12` (`ackUnits wrongAck ≡ units rA`) |
| `FalseWrongHome.agda` | `42` | `[UnequalTerms]` — `1` ≠ `2` (`fixtureHome (occurrence rRepost) ≡ some (group cB)`) |
| `FalseWrongScope.agda` | `42` | `[UnequalTerms]` — `1` ≠ `2` (`context rA ≡ cB`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `BilateralReceiptResearch.agda` and its 5 semantic false controls only. Does not establish actual work proof, money, transfers, cross-language formal equivalence, production software, or QA/app/public release authorization.
