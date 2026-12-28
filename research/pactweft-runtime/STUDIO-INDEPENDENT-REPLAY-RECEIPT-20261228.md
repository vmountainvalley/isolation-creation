# Independent Studio Replay Receipt — Pactweft Agent Runtime R2 (`INTERNAL_AGENT_RUNTIME_PILOT_R2`)

**VERDICT: `PASS` (Private Research Workflow Pilot Only) — STUDIO WATCHER READY FOR ACTIVATION**

- **Date:** 2026-12-28
- **Audited commit:** `a4f1c53d82c05b0bc033d9e966958ba2a7ef0466` (`vmountainvalley/isolation-creation-staging`, branch `research/pactweft-docs-stage`)
- **Sealed archive:** `research/pactweft-active/PACTWEFT-AGENT-RUNTIME-R2-PILOT.zip` (`20,761` bytes, `SHA-256: 3bfb7d051edf46987d75becf46f503a7b982fe66bbdf7142b44225d0237ed1ef`)
- **Exact unmodified source hashes (verified byte-identical between archive and `research/pactweft-runtime/`):**
  - `pactweft_agent.py`: `6159786804e03adac3c4a5609c3412e5fdb705d367fc985d7e42d618bdc84fb0`
  - `test_pactweft.py`: `bf89841668df314ed8ad8c23913105e3d082e12b1be6b1778f9fbcc637deb779`
- **Replay environment:** macOS `arm64`, `Python 3.9.6` (producer environment: `Python 3.12.16`), fresh isolated scratch directory, zero producer files modified.

---

## 1. Manifest, AST & Privacy Audit

| Check | Result | Observed Evidence |
| --- | --- | --- |
| `research/pactweft-active/SHA256SUMS` | **PASS** | `32 / 32 OK`, sidecar `.sha256` OK |
| `research/pactweft-runtime/SHA256SUMS` | **PASS** | `17 / 17 OK` (exact 1-to-1 coverage) |
| Archive vs. `research/pactweft-runtime/` | **PASS** | `17 / 17` internal pins OK; `diff -rq` byte-identical |
| AST `assert` audit (`-O` safety) | **PASS** | `0` `ast.Assert` nodes in `pactweft_agent.py`; `0` `ast.Assert` nodes in `test_pactweft.py` |
| Targeted privacy scan | **PASS** | `0` hits across all 17 files in `research/pactweft-runtime/` |

---

## 2. Independent Native Replay Results (`Python 3.9.6`, macOS `arm64`)

### A. Symlink-Root Fail-Closed Verification (Default macOS `TMPDIR`)
- Running `python3 -B test_pactweft.py` under default macOS `TMPDIR` (`/var/folders/...`, where `/var -> /private/var` is a symlink) exited `1` (`2/15` ok, `13/15` returned `{'status': 'HOLD', 'reason': 'ROOT_PATH'}`).
- **Finding:** `pactweft_agent.py`'s `safe_root` check (`p.resolve(strict=True) == p`) strictly enforced the non-symlink root contract documented in `README.md`. *(Non-blocking test portability note for a future R3: `test_pactweft.py` line 7 uses `P(self.tmp.name)` rather than `P(self.tmp.name).resolve()`. `pactweft_agent.py` itself requires no change; callers on macOS simply pass canonical non-symlink absolute paths.)*

### B. Full Canonical-Path Replay (Unmodified Producer Files, Canonical Non-Symlink `TMPDIR`)
- `TMPDIR=<canonical_scratch> python3 -B test_pactweft.py` (**normal**): **`exit 0` — `15 / 15 ok`**
- `TMPDIR=<canonical_scratch> python3 -B -O test_pactweft.py` (**optimized**): **`exit 0` — `15 / 15 ok`**
- `TMPDIR=<canonical_scratch> python3 -B test_pactweft.py` (**repeat**): **`exit 0` — `15 / 15 ok`**
- Semantic control list comparison (`normal == -O == repeat == producer normal.controls`): **15 / 15 exact match** (sole formatting delta is Python 3.9 `(__main__.Test)` vs. Python 3.12 `(__main__.Test.test_...)`):
  1. `test_anchor_and_restart ... ok`
  2. `test_candidate_ack_seal ... ok`
  3. `test_changed_artifact ... ok`
  4. `test_charge_duplicate_stale_protected_budget ... ok`
  5. `test_custody_lineage_and_two_nonprogress ... ok`
  6. `test_evidence_pins ... ok`
  7. `test_frame_canonical ... ok`
  8. `test_git_object_id ... ok`
  9. `test_lock_and_paths ... ok`
  10. `test_mismatch_and_unknown ... ok`
  11. `test_pending_and_corruption ... ok`
  12. `test_raw_pair ... ok`
  13. `test_seven ... ok`
  14. `test_stale_aba ... ok`
  15. `test_wrong_context_and_occurrence ... ok`

### C. Independent Adversarial Semantic Mutation Controls (under `python3 -B -O`)
Executed on isolated scratch copies without altering any staged file:
- `M1_drop_domain_check` (disable `DOMAIN_MISMATCH` check): **KILLED (`rc=1`)**
- `M2_allow_self_replay` (bypass verifier role independence): **KILLED (`rc=1`)**
- `M3_skip_closure_both_acks` (permit 1-ACK premature closure): **KILLED (`rc=1`)**
- `M4_skip_charge_before_exec` (remove pre-execution budget charge): **KILLED (`rc=1`)**
- **Result:** **`4 / 4` semantic mutants killed under `-O`**.

---

## 3. Activation State & Scope Boundaries

- **Studio activation state:** **READY** — Studio's 10-minute auto-watcher can execute `pactweft_agent.py` (with canonical non-symlink absolute paths) and supply independent raw replay receipts on `research/pactweft-docs-stage` for Dot to bind as replayer ACKs under `ACTIVATION.md`.
- **Explicit boundaries:** This receipt establishes independent offline replay of `INTERNAL_AGENT_RUNTIME_PILOT_R2` for the owner-approved private research workflow only. It is **not** a Lean/Agda proof of runtime equivalence, real cryptographic signature authentication, joint ledger+anchor rollback resistance, OS security boundary, QA/Factory integration, or production/public release qualification. Frozen v1 specifications, Isolation Creation app, Mini QA (`qa/p47-mini-direct`), and public `main` remain untouched.
