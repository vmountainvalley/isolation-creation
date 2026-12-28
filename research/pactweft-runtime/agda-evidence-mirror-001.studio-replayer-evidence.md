# Studio Independent Replayer Evidence — `agda-evidence-mirror-001`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-evidence-mirror-001`
- **Lane:** `evidence-closure`
- **Builder (`actor`):** `math-agda` (builder evidence `agda-evidence-mirror-001.builder-evidence.txt`, SHA-256 `f84025ad8d4db30a073d6b62ea4a6c1af77814c369548a5d3af0edc1a5b3f259`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `2f5698092da106e824d841e2fe491c2e78c1088e` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-EVIDENCE-LATTICE-CLOSURE-CANDIDATE.zip` (`10,656` bytes)
- **Archive SHA-256 (`artifact_sha`):** `d3cb3968fd236a910217f41325f8ee5304aabb31c0f518d5f633ee87341e18c0`
- **Candidate Context SHA (`context_sha`):** `ae1dce85ecb3a380ba2521461286ace4106875b07a26059301b78ef886defac9`
- **Occurrence ID (`occurrence_id`):** `bdb493423138718fe200ac9f75203298835970a22e80d1d5313a07ba87ec5f91`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity, Baseline & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **34 / 34 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **26 / 26 OK**
- Archive internal `SHA256SUMS`: **10 / 10 OK**
- `LEAN-BASELINE.lean` compared against audited Wave 4 R2 `EvidenceLatticeAndClosure.lean`: **BYTE-IDENTICAL**
- `postulate` / `TRUST_ME` / `unsafe` scan across `EvidenceLatticeAndClosure.agda` and all 6 files in `controls/`: **0 hits**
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

### 1. Positive Module (`EvidenceLatticeAndClosure.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> EvidenceLatticeAndClosure.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`Agda.Builtin.*` only, `{-# OPTIONS --safe --without-K #-}`).
- Verified mirrored theorems: `mergeAssoc`, `mergeComm`, `mergeIdem`, `allExt`, `tallyExt`, `duplicateNoInflation`, `conflictFreeExt`, `validatedExt`, `closedExt`, `closureRequired`, `verdictExt`, `witnessPersists`, `provisionalNonmonotone`, plus all 7 concrete witnesses.

### 2. Importing Semantic False Controls (`controls/*.agda`) — **`6 / 6` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> --include-path=<isolated_build>/controls <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `controls/FalseConflictFinal.agda` | `42` | `[UnequalTerms]` — `unknown` ≠ `finalPass` (`verdict pol (r3 ∷ conflict ∷ []) (just sConflict) 7 ≡ finalPass`) |
| `controls/FalseDuplicateInflation.agda` | `42` | `[UnequalTerms]` — `3` ≠ `6` (`tally (r3 ∷ r3 ∷ []) (Policy.scopeRows pol) ≡ 6`) |
| `controls/FalseNoSeal.agda` | `42` | `[UnequalTerms]` — `unknown` ≠ `finalPass` (`verdict pol (r3 ∷ []) nothing 3 ≡ finalPass`) |
| `controls/FalseOldSeal.agda` | `42` | `[UnequalTerms]` — `unknown` ≠ `finalPass` (`verdict pol (r3 ∷ r2 ∷ []) (just s3) 3 ≡ finalPass`) |
| `controls/FalseStableProvisional.agda` | `42` | `[UnequalTerms]` — `5` ≠ `3` (`tally (merge (r3 ∷ []) (r2 ∷ [])) (Policy.scopeRows pol) ≡ 3`) |
| `controls/FalseWrongContext.agda` | `42` | `[UnequalTerms]` — `unknown` ≠ `finalPass` (`verdict pol (old ∷ []) (just (seal 7 (old ∷ []))) 2 ≡ finalPass`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped closure under `ACTIVATION.md`.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `EvidenceLatticeAndClosure.agda` and its 6 semantic false controls only. Does not establish formal cross-language equivalence with Lean, real cryptographic signatures, production software, or QA/app/public release authorization.
