# Studio Independent Replayer Evidence — `agda-own-receipt-persistence-013`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-own-receipt-persistence-013`
- **Lane:** `own-receipt-persistence`
- **Builder (`actor`):** `math-agda` (builder evidence `agda-own-receipt-persistence-013.builder-evidence.txt`, SHA-256 `3246432f4a100a47d6feba0c38b0d50802e91b8b3105b829e0580f04427789cc`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `b3376662105390011f74f065d772d271ef5609c1` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `e6e723f5601f7795924a9ab5ecc6148f518ae2e7`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-OWN-RECEIPT-PERSISTENCE-CANDIDATE.zip` (`8,451` bytes)
- **Archive SHA-256 (`artifact_sha`):** `57a79f184a592e404be9d0283369dd61f02c26b011c3187dbf452591a34a0aa9`
- **Candidate Context SHA (`context_sha`):** `68f44abc1b4ce9ed23b382a2154be597400d3b199dd85465f5d3ec5bfea7f128`
- **Occurrence ID (`occurrence_id`):** `7fbd0fb2e62ffaf2894c98af23f1c1f6ae23cc6dd89512d6ef579e61459c3745`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity, Baseline & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **56 / 56 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **159 / 159 OK**
- Archive internal `SHA256SUMS`: **9 / 9 OK**
- `LEAN-BASELINE.lean` vs audited Wave 3 `OwnReceiptPersistence.lean`: **BYTE-IDENTICAL**
- `postulate` / `TRUST_ME` / `unsafe` scan across `OwnReceiptPersistence.agda` and all 5 files in `controls/`: **0 hits**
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

### 1. Positive Module (`OwnReceiptPersistence.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> OwnReceiptPersistence.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`controls/*.agda`) — **`5 / 5` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> --include-path=<isolated_build>/controls <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `controls/FalseConflictingId.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just (changedA ∷ a ∷ [])` (`admitOne (just ctx) (a ∷ []) changedA ≡ just ...`) |
| `controls/FalseDistinctNoChange.agda` | `42` | `[UnequalTerms]` — `5` ≠ `3` (`receiptTotal (b ∷ a ∷ []) ≡ 3`) |
| `controls/FalseDuplicateInflation.agda` | `42` | `[UnequalTerms]` — `[]` ≠ `a ∷ []` (`admitReplay (just ctx) (a ∷ []) (a ∷ a ∷ []) ≡ just (a ∷ a ∷ [])`) |
| `controls/FalseMissingScope.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just (b ∷ a ∷ [])` (`admitOne nothing (a ∷ []) b ≡ just ...`) |
| `controls/FalseStaleScope.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just (staleB ∷ a ∷ [])` (`admitOne (just ctx) (a ∷ []) staleB ≡ just ...`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `OwnReceiptPersistence.agda` and its 5 semantic false controls only. Does not establish cross-language formal equivalence with Lean, actual work proof, completeness, cryptography, production software, or QA/app/public release authorization.
