# Studio Independent Replayer Evidence — `agda-hold-lifecycle-006`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-hold-lifecycle-006`
- **Lane:** `hold-lifecycle`
- **Builder (`actor`):** `math-agda` (builder evidence `agda-hold-lifecycle-006.builder-evidence.txt`, SHA-256 `ade989aa48290402b11480dcf96c0cef773cc25554ca78213a9922a039e94ccb`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `3dbbf239cc` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `e040916d78f4cefcf0a8852002034ac9a1ddc426`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-HOLD-LIFECYCLE-CANDIDATE.zip` (`8,551` bytes)
- **Archive SHA-256 (`artifact_sha`):** `365e4f5087fb4a0fcc0e5e62433434a09b69fa23751c3c5d57746183cab8996b`
- **Candidate Context SHA (`context_sha`):** `43fc9d3bb7a7120e9f27890b94f0d542297c806dd955f1bc11a8f26dd15e382a`
- **Occurrence ID (`occurrence_id`):** `b7c064f94661073cd84ccdef8d0ddafaa53a58e3b0cd58c882bbb2729b43dca9`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **48 / 48 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **107 / 107 OK**
- Archive internal `SHA256SUMS`: **10 / 10 OK**
- `postulate` / `TRUST_ME` / `unsafe` scan across `HoldLifecycle.agda` and all 7 files in `controls/`: **0 hits**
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

### 1. Positive Module (`HoldLifecycle.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> HoldLifecycle.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`controls/*.agda`) — **`7 / 7` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> --include-path=<isolated_build>/controls <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `controls/FalseAliasReset.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just charged` (`admitSuccessor ledger2 aliasA ≡ just charged`) |
| `controls/FalseChangedRepeat.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just retired` (`settle retired changedReq ≡ just retired`) |
| `controls/FalseMissingRecon.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just retired` (`settle held missingReq ≡ just retired`) |
| `controls/FalseRetiredPass.agda` | `42` | `[UnequalTerms]` — `retiredUnknown` ≠ `finalPass` (`settle retired goodReq ≡ just wrongPass`) |
| `controls/FalseStaleContext.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just retired` (`settle held staleReq ≡ just retired`) |
| `controls/FalseUnauthorized.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just retired` (`settle held unauthorizedReq ≡ just retired`) |
| `controls/FalseUnsettledCustody.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just retired` (`settle held unsettledReq ≡ just retired`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `HoldLifecycle.agda` and its 7 semantic false controls only. Does not establish production runtime equivalence, real cryptographic enforcement, or QA/app/public release authorization.
