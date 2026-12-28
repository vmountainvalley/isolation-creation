# Studio Independent Replayer Evidence — `agda-raw-byte-codec-004`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-raw-byte-codec-004`
- **Lane:** `raw-byte-codec`
- **Builder (`actor`):** `crypto-math` (builder evidence `agda-raw-byte-codec-004.builder-evidence.txt`, SHA-256 `a1f792fe8c980d26c1a98aee430ab2cdfc88e37d4dddaf7bee3d763588d97f31`, `NOT_RUN`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `579c274a112991ab79c31a55dbfe5f43b2509812` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-RAW-BYTE-CODEC-CANDIDATE.zip` (`5,588` bytes)
- **Archive SHA-256 (`artifact_sha`):** `36b8d3dbe1c60db5bf3c869709b2731d88248aff0094c37fdbec0dc910d8487a`
- **Candidate Context SHA (`context_sha`):** `958e9eff2bbff76e55a5d8a7109b71ca7b2bb008f10f661f9dbc0e7971319f87`
- **Occurrence ID (`occurrence_id`):** `ea69752fd02667b89efbc1a67ef21413a32fa9decfd22faacf5d0862e72b80a4`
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

### 1. Positive Module (`RawByteCanonicalCodec.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> RawByteCanonicalCodec.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`4 / 4` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseInvalidSeq.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just invalidSeq` (`decode (encode invalidSeq) ≡ just invalidSeq`) |
| `FalseOutOfRange.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just invalidOctet` (`decode (encode invalidOctet) ≡ just invalidOctet`) |
| `FalseTrailing.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just coreEmpty` (`decode (161 ∷ 0 ∷ 0 ∷ 255 ∷ []) ≡ just coreEmpty`) |
| `FalseWrongLength.agda` | `42` | `[UnequalTerms]` — `nothing` ≠ `just coreEmpty` (`decode (161 ∷ 0 ∷ 1 ∷ []) ≡ just coreEmpty`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped closure under `ACTIVATION.md`.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `RawByteCanonicalCodec.agda` and its 4 semantic false controls only. Does not establish formal cross-language equivalence with Lean, real cryptographic parsing/signatures, production software, or QA/app/public release authorization.
