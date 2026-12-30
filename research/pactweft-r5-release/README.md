# Pactweft J6 Wave 10 R2 + R5.11 Hardened Authority Release (Frozen at Cold Audit R18)

[![Pactweft Public Witness](https://ic.fiveninesconsulting.net/v1/badge/pw-ad6227faf5a2302daba08384.svg)](https://ic.fiveninesconsulting.net/v1/receipts/pw-ad6227faf5a2302daba08384)
[![Verify Frozen Release CI](https://github.com/vmountainvalley/isolation-creation/actions/workflows/verify-r5-release.yml/badge.svg)](https://github.com/vmountainvalley/isolation-creation/actions/workflows/verify-r5-release.yml)

This directory contains the **frozen R18 cold-audited release** of:
- **Wave 10 R2 Formal Proofs** (`lean/` + `agda/`): `254/254` Lean 4.37.1 theorems (`0 sorryAx`, standard axioms only), `8/8` Agda `--safe --without-K` positive modules (`0` warnings, `0` postulates), `36/36` single-fault negative controls (`18` per stack), and `6/6` projected-gate local-copy mutants.
- **R5.11 Hardened Live Signed Authority Engine** (`runtime/`): Ed25519-signed Git state machine (`TEST_ONLY` / `R5_DEV_ONLY` schema), SSHSIG reviewer receipt settlement re-verified across the full chain, external `flock`-serialized atomic `os.link` high-water mark (HWM) with signed path pin, remote-first atomic CAS push, `adopt-remote` / `restore-hwm` / `reconcile` recovery, and `339/339` isolated subchecks (`30/30` active `validate_transition` checks) verified across 4 parallel isolated runs (`3x -I -S -B` + `1x -I -S -O -B`).
- **Full Cold Audit Report (`R18`)**: [J6-R18-Cold-Audit-Findings.md](J6-R18-Cold-Audit-Findings.md) — **`0 MUST_FIX` across all 5 tracks**, **`CONCUR` on 3a. Runtime (`R5.11`)**, **`CONCUR` on 3b. Tests**, and zero packet-fixable `HOLD`s remaining.

---

## Cryptographic Identities & Public Witness Anchor

| Artifact | Identity / Hash |
| --- | --- |
| **Audited Source Commit (R18 Commit 1)** | `a443d956520756869f8104dc81cc23d722a42e4f` (`raw_receipts/r18_snapshot_git_objects.txt`) |
| **Audited Receipts Commit (R18 Commit 2)** | `36179c5fa746cd68c71a87344e4fcb84bd3379b8` (child of Commit 1) |
| **Persistent Audit Snapshot SSH Key** | `SHA256:M+n0ScWg8oKNxfRKU304c14vhgyZ5Z+BaQ0vt5SGwLw` (public key text SHA-256 `6b2b0463ebe73122c8d9d32ee1e88e256a757e22eda13890e0ab280ec2bd16f8`, reused across R17 & R18) |
| **Live Public Witness Receipt (Cloud KMS P-256 + GCS WORM)** | [`pw-ad6227faf5a2302daba08384`](https://ic.fiveninesconsulting.net/v1/receipts/pw-ad6227faf5a2302daba08384) · [WITNESS-RECEIPT-R18.json](WITNESS-RECEIPT-R18.json) · receipt SHA-256 `012a620702690e14d8fa6a90abdfc358b588dad0cfceaf26f8f3e59c51cfb5b3` |
| **Lean 4.37.1 Manifest (`lean/SHA256SUMS`)** | `357a57917ced2d092f7e83d39f56fdd2a6b9a0d14b7e3246480128c9c07f79f5` |
| **Agda 2.9.0 Manifest (`agda/SHA256SUMS`)** | `4e682a57dbb93cbfb2ca1a0ddfc9c2f548f832163fcaabc3d53b880e89b8a6b1` |
| **R5.11 Engine (`runtime/r5_live_authority.py`)** | `ae4c03020445349bd5a8ad698d461ef9f2b1481cc946c3c15879a9a8cf6f1159` |
| **R18 Screened Archive SHA-256** | `47c193a5628952a7ad34b6d1bb7ef0cdabb8f87d472287d007d27f31571a87d2` |

---

## Reproduce Locally (Zero Vendor AI Calls)

```bash
# 1. Verify every file hash in this release directory
cd research/pactweft-r5-release
shasum -a 256 -c SHA256SUMS

# 2. Replay the 4x parallel isolated R5.11 runtime suite (339 subchecks/run)
PW_RT_DIR="$PWD/runtime" PW_OUT_DIR="/tmp/pw_r511_out" \
  python3 -I -S -B raw_receipts/runners/capture_r511_receipt.py

# 3. Replay Wave 10 R2 proofs (Lean 4.37.1 + Agda --safe --without-K)
PW_LEAN_DIR="$PWD/lean" PW_AGDA_DIR="$PWD/agda" PW_OUT_DIR="/tmp/pw_w10_out" \
  python3 -I -S -B raw_receipts/runners/verify_wave10_r2.py

# 4. Verify the Cloud KMS public witness receipt offline with OpenSSL
curl -sS https://ic.fiveninesconsulting.net/.well-known/pactweft-witness.pem -o /tmp/witness.pem
curl -sS https://ic.fiveninesconsulting.net/verify_witness.py -o /tmp/verify_witness.py
python3 -I -B /tmp/verify_witness.py --pub /tmp/witness.pem --receipt WITNESS-RECEIPT-R18.json
```

---

## Explicit Scope & External Assumptions (Audited in R18)

The formal proofs and hardened runtime are intentionally honest about what static math and local cryptography cannot settle on their own:

1. **Closed-log completeness (`ClosureSound`):** Without assuming `ClosureSound`, the closed gate alone accepts a truncated log signed by enough signers. Signer honesty, what signers observe, and which relation is the true complete log are external assumptions.
2. **Canonical log form (`ScopeUnique`):** `ScopeUnique` compares observed logs as exact lists; preventing a reordered or duplicated-vote list from passing as a second instance requires the real scope check to accept only one canonical normalized form.
3. **Instance & observation mapping:** `ScopeUnique` binds instances under a fixed policy, domain, and observation id; ensuring one log has a single observation id and every vote belongs to its instance is an external mapping premise.
4. **Unsigned release conditions in the proof model:** In the abstract proof gates (`Lock`/`Auth`), `effectsSettled`, `custodySettled`, `writer`, and `verifier` are independent outside premises (separate from vote/closure tags); in the runtime (`r5_live_authority.py`), `effects_verified`, `custody_settled`, and verifier identity are carried inside SSHSIG-signed reviewer receipts.
5. **Prior lock rule:** The proof's prior lock derives from earlier commit votes; equivalence to R4's external lock specification is an outside assumption.
6. **Operational boundaries:** Real key custody, append-only remote enforcement, filesystem hard-link/`flock`/`fsync` durability, and production multi-host deployment require separate operational qualification beyond `R5_DEV_ONLY` / `TEST_ONLY`.
