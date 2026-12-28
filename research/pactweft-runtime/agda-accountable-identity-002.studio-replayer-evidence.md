# Studio Independent Replayer Evidence — `agda-accountable-identity-002`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-accountable-identity-002`
- **Lane:** `accountable-identity`
- **Builder (`actor`):** `math-identity` (builder evidence `agda-accountable-identity-002.builder-evidence.txt`, SHA-256 `4364552b4fc245f90a510127e592003d8aff59f038b3ae6f12d95a127d4eca83`, `NOT_RUN`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `579c274a112991ab79c31a55dbfe5f43b2509812` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-ACCOUNTABLE-IDENTITY-CANDIDATE.zip` (`18,283` bytes)
- **Archive SHA-256 (`artifact_sha`):** `8b549fa1e0b2cca15198dc3c504ffa191230a837a9fb731d29baf548356d2afa`
- **Candidate Context SHA (`context_sha`):** `23586b9019e76a47fe36c26db563e700dbf7f859c0144c38e0d23165836107f9`
- **Occurrence ID (`occurrence_id`):** `6f1bf11a43a7ef4fbc04a0496ba09fcbf2285d013a6a8ee519ce260bf4587951`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **40 / 40 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **43 / 43 OK**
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

### 1. Positive Module (`ComposedAccountableIdentity.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> ComposedAccountableIdentity.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`4 / 4` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseCustodyIdentity.agda` | `42` | `[UnequalTerms]` — `exclusive` ≠ `nonexclusive` at `Custody` (`custody wExclusive ≡ custody wShared`) |
| `FalseMissingObservation.agda` | `42` | `[UnequalTerms]` — `11` ≠ `10` at `Nat` (`after ∈ before ∷ []`) |
| `FalseSameKeyLineage.agda` | `42` | `[UnequalTerms]` — `99` ≠ `9` at `Nat` (`lineage otherLine ≡ some 9`) |
| `FalseStaleRestore.agda` | `42` | `[UnequalTerms]` — `[]` ≠ `oldVote ∷ []` at `List Vote` (`[] ≡ oldVote ∷ []`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped closure under `ACTIVATION.md`.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `ComposedAccountableIdentity.agda` and its 4 semantic false controls only. Does not establish formal cross-language equivalence with Lean, real cryptographic signatures, production software, or QA/app/public release authorization.
