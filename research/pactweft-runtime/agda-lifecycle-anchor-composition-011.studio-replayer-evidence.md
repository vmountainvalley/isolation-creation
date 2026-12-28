# Studio Independent Replayer Evidence — `agda-lifecycle-anchor-composition-011`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-lifecycle-anchor-composition-011`
- **Lane:** `lifecycle-anchor-composition`
- **Builder (`actor`):** `math-inquiry` (builder evidence `agda-lifecycle-anchor-composition-011.builder-evidence.txt`, SHA-256 `df51e0958993471c7b6ee4f3e6b5e1be49b664a5d9463972ec6a8707e6640c26`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `b3376662105390011f74f065d772d271ef5609c1` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `6595ac722f94db8436db0df566fae18b74d5b3da`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-LIFECYCLE-ANCHOR-COMPOSITION-CANDIDATE.zip` (`12,793` bytes)
- **Archive SHA-256 (`artifact_sha`):** `1122a9a91d34853a863eb04683ac74bbe4f9b7d47ca86aa043305eebb42d1e3c`
- **Candidate Context SHA (`context_sha`):** `fb738b285ecc3aabaf7043c51d056a4d7c7f4e1ccfd070a1b2e0c44aaed24271`
- **Occurrence ID (`occurrence_id`):** `ea50d86fefd519e4240c0b897ed3a87877fe744797905728a96c92f1660b7065`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity, Predecessor Byte-Identity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **56 / 56 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **159 / 159 OK**
- Archive internal `SHA256SUMS`: **10 / 10 OK**
- Included `HoldLifecycle.agda` vs sealed `006`: **BYTE-IDENTICAL**
- Included `ExternalAnchorRecovery.agda` vs sealed `007`: **BYTE-IDENTICAL**
- `postulate` / `TRUST_ME` / `unsafe` scan across all 7 `.agda` files: **0 hits**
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

### 1. Positive Modules — **`AGDA_EXIT=0` (All 3)**
- `ExternalAnchorRecovery.agda`: **EXIT 0**, zero warnings, zero postulates.
- `HoldLifecycle.agda`: **EXIT 0**, zero warnings, zero postulates.
- `LifecycleAnchorComposition.agda`: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`4 / 4` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseMarkerReissue.agda` | `42` | `[UnequalTerms]` — `false` ≠ `true` (`E.mayDispatch (E.restart (E.permit 1)) ≡ true`) |
| `FalseRefundAfterRetirement.agda` | `42` | `[UnequalTerms]` — `2` ≠ `1` (`H.FamilyLedger.charges l2 ≡ 1`) |
| `FalseRetirementPromotion.agda` | `42` | `[UnequalTerms]` — `H.recordedUnknown` ≠ `H.recordedPass` (`H.Task.historical (newTask ...) ≡ H.recordedPass`) |
| `FalseThirdAdmission.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just (H.chargedNext l2 a3)` (`H.admitSuccessor l2 a3 ≡ just ...`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `LifecycleAnchorComposition.agda`, its byte-identical included predecessors, and its 4 semantic false controls only. Does not establish R2 runtime implementation equivalence, joint rollback enforcement, production software, or QA/app/public release authorization.
