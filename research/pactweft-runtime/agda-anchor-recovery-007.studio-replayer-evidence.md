# Studio Independent Replayer Evidence — `agda-anchor-recovery-007`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-anchor-recovery-007`
- **Lane:** `anchor-recovery`
- **Builder (`actor`):** `math-inquiry` (builder evidence `agda-anchor-recovery-007.builder-evidence.txt`, SHA-256 `9b48e74c2498dc1e245a579ca3be52e3119f849426927772fffb7a4449339092`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `3dbbf239cc` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `c1354990c0f0a8d33c5d1ce266fe5898d686055d`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-ANCHOR-RECOVERY-CANDIDATE.zip` (`7,193` bytes)
- **Archive SHA-256 (`artifact_sha`):** `7ab7b52164878dcc372c410781d9951d07adebf6a909d2b29284932bcad0c4f0`
- **Candidate Context SHA (`context_sha`):** `b202fa6e7a882d28f9e585b0871d0412be88d9beac564a6c05aba3291dd6c724`
- **Occurrence ID (`occurrence_id`):** `fade3fb8a64d0e85b7363c4ac06bdc117e90ae3f3f0615bc201249c64e750189`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **48 / 48 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **107 / 107 OK**
- Archive internal `SHA256SUMS`: **8 / 8 OK**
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

### 1. Positive Module (`ExternalAnchorRecovery.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> ExternalAnchorRecovery.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`4 / 4` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseDuplicateDispatch.agda` | `42` | `[UnequalTerms]` — `false` ≠ `true` (`mayDispatch (restart (permit 2)) ≡ true`) |
| `FalsePrematureRetention.agda` | `42` | `[UnequalTerms]` — `hold` ≠ `readyMark` (`recover (resultLive 2) ≡ readyMark`) |
| `FalseRefund.agda` | `42` | `[UnequalTerms]` — `2` ≠ `3` (`remaining (restart (chargedLive 2)) ≡ 3`) |
| `FalseStaleAnchor.agda` | `42` | `[UnequalTerms]` — `hold` ≠ `readyCharge` (`recover (staleAnchor 3) ≡ readyCharge`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `ExternalAnchorRecovery.agda` and its 4 semantic false controls only. Does not establish crash-recovery completeness on real disks/SQLite, joint rollback resistance, production software, or QA/app/public release authorization.
