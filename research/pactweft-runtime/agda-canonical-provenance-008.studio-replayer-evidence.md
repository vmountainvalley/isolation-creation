# Studio Independent Replayer Evidence — `agda-canonical-provenance-008`

**OUTCOME: `PASS` (Governed Pactweft Research Replay Only)**

## Pinned Pactweft Context & Identifiers
- **Task ID (`id`):** `agda-canonical-provenance-008`
- **Lane:** `canonical-provenance`
- **Builder (`actor`):** `crypto-math` (builder evidence `agda-canonical-provenance-008.builder-evidence.txt`, SHA-256 `a8e7b94dff5f034fa05f292f1728013b06fec9cc49a37e1c9b8f922dc1f3e3ff`)
- **Independent Replayer (`role: replayer`):** Studio Gemini (`studio-gemini`)
- **Audited Staging Commit:** `9037d718c804a8f53d6189916062c9f749970000` (`vmountainvalley/isolation-creation-staging`, `research/pactweft-docs-stage`)
- **Retained Admission Commit:** `3443a1d23b7bdd3704101c0ee05dc3c17cb0fd0f`
- **Archive:** `research/pactweft-active/PACTWEFT-AGDA-CANONICAL-PROVENANCE-CANDIDATE.zip` (`6,138` bytes)
- **Archive SHA-256 (`artifact_sha`):** `92459bde52cb2f46b41550bd005a4ff697eaa3c5d19e586434e3e5b4120d9b6b`
- **Candidate Context SHA (`context_sha`):** `88d5704a10ec296204780bbd6c0c270e9e11ac0f537136fa122b6af52aa028ee`
- **Occurrence ID (`occurrence_id`):** `73e0a029bc8c24a4d2c02d759295de0d8b2915c053ba7e164864a88bab4f76ce`
- **Base Git Commit (`base_sha`):** `d5594dcdfea2ce57e68d7e0ee787115e24d9adc6`
- **Epoch:** `1`
- **Verifier Version (`verifier_version`):** `Agda-2.9.0-safe-without-K`
- **Checker Contract SHA (`checker_sha`):** `2f811ddba264659980da189b431284c0a980ade23b12277298f5c4826592f51e`

---

## Integrity & Privacy Verification
- `research/pactweft-active/SHA256SUMS`: **52 / 52 OK** · Sidecar `.sha256`: **OK**
- `research/pactweft-runtime/SHA256SUMS`: **121 / 121 OK**
- Archive internal `SHA256SUMS`: **9 / 9 OK**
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

### 1. Positive Module (`CanonicalProvenance.agda`) — **`AGDA_EXIT=0`**
- Command: `agda --safe --without-K --include-path=<isolated_build> CanonicalProvenance.agda`
- Result: **EXIT 0**, zero warnings, zero postulates, pure constructive (`{-# OPTIONS --safe --without-K #-}`).

### 2. Importing Semantic False Controls (`False*.agda`) — **`6 / 6` GENUINE SEMANTIC REJECTIONS (`[UnequalTerms]`, `exit 42`)**
Command: `agda --safe --without-K --include-path=<isolated_build> <control>.agda`

| Control File | Exit Code | Semantic Rejection Reason |
| --- | --- | --- |
| `FalseContextTransfer.agda` | `42` | `[UnequalTerms]` — `11` ≠ `13` (`frameScope knownFrame ≡ foreignContext`) |
| `FalseCustody.agda` | `42` | `[UnequalTerms]` — `false` ≠ `true` (`exclusiveCustody worldNo ≡ true`) |
| `FalseDomainTransfer.agda` | `42` | `[UnequalTerms]` — `core` ≠ `counters` at `Domain` (`frameScope knownFrame ≡ foreignDomain`) |
| `FalseEpochTransfer.agda` | `42` | `[UnequalTerms]` — `4` ≠ `5` (`frameScope knownFrame ≡ foreignEpoch`) |
| `FalseRoleTransfer.agda` | `42` | `[UnequalTerms]` — `builder` ≠ `replayer` at `Role` (`frameScope knownFrame ≡ foreignRole`) |
| `FalseUnknownKey.agda` | `42` | `[UnequalTerms]` — `7` ≠ `99` (`FixtureTrust 99 builder 4 9`) |

---

## Verdict & Explicit Scope Boundary
- **Independent Replayer Outcome:** **`PASS`** — ready for Dot to bind as the independent replayer ACK and execute scoped `FINAL_PASS` closure.
- **Boundary:** Independent `--safe --without-K` Agda `2.9.0` verification of `CanonicalProvenance.agda` and its 6 semantic false controls only (abstract authentication premises; does not establish real cryptographic signatures, key custody, production software, or QA/app/public release authorization).
