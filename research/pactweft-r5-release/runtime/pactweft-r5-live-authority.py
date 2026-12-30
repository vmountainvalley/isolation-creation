#!/usr/bin/env python3
"""CLI entry point for Pactweft R5_DEV_ONLY hardened live signed authority engine (R5.11)."""
import sys

# Row 12: refuse non-isolated startup BEFORE importing any non-builtin stdlib module,
# preventing site/.pth startup hooks, script-directory shadowing (e.g. planted runtime/json.py),
# or __pycache__ .pyc writes.
if not sys.flags.isolated or not sys.flags.dont_write_bytecode or not sys.flags.no_site:
    sys.stdout.write('{"reason":"ISOLATED_MODE_REQUIRED","status":"HOLD"}\n')
    sys.exit(2)

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import types

HERE = pathlib.Path(__file__).resolve().parent
ENGINE_SHA256 = "ae4c03020445349bd5a8ad698d461ef9f2b1481cc946c3c15879a9a8cf6f1159"


def _load_pinned_engine():
    """Row 12: read r5_live_authority.py once, verify SHA-256, and exec those exact bytes (never loads __pycache__ .pyc)."""
    mod_path = HERE / "r5_live_authority.py"
    if not mod_path.is_file() or mod_path.is_symlink():
        raise RuntimeError("ENGINE_MODULE_MISSING")
    raw = mod_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ENGINE_SHA256:
        raise RuntimeError("ENGINE_MODULE_PIN_MISMATCH")
    mod = types.ModuleType("_pw_r5_live_authority")
    mod.__file__ = str(mod_path)
    mod.__package__ = ""
    sys.modules["_pw_r5_live_authority"] = mod
    code = compile(raw.decode("utf-8"), str(mod_path), "exec")
    exec(code, mod.__dict__)
    return mod


def _parse_key_expiries(live, inv_path, inv_sha, expiry_specs):
    if not expiry_specs:
        return None
    inv = live.canonical_file(inv_path, inv_sha)
    actors = live.validate_inventory(inv)
    ks = {aid: {"status": "ACTIVE", "not_after_epoch": None} for aid in sorted(actors)}
    for spec in expiry_specs:
        live.need("=" in spec, "KEY_EXPIRY_FORMAT")
        aid, ep_str = spec.split("=", 1)
        live.need(aid in ks and ep_str.isdigit(), "KEY_EXPIRY_FORMAT")
        ep = int(ep_str)
        live.need(1 <= ep <= live.MAX_EPOCH, "KEY_EXPIRY_INVALID")
        ks[aid]["not_after_epoch"] = ep
    return ks


def main(live):
    os.umask(0o077)
    live.need(os.name == "posix" and os.getuid() != 0, "STANDARD_POSIX_USER_REQUIRED")
    os.environ["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"

    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("init-authority")
    q.add_argument("--parent", required=True)
    q.add_argument("--inventory", required=True)
    q.add_argument("--inventory-sha", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--archive-sha", required=True)
    q.add_argument("--budget-cap", type=int, default=2)
    q.add_argument("--ref", default=live.LIVE_REF)
    q.add_argument("--pinned-remote", default=None)
    q.add_argument("--allow-shared-owner-host-role", action="store_true")
    q.add_argument("--allow-shared-verifier-host-role", action="store_true")
    q.add_argument("--allow-local-only-no-remote-cas", action="store_true")
    q.add_argument("--allow-no-hwm", action="store_true")
    q.add_argument("--key-expiry", action="append", default=[], help="actor=epoch (manual epoch expiry)")
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("status")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("reload-queue")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--task", action="append", required=True)
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("revoke-key")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--actor", required=True)
    q.add_argument("--status", required=True, choices=["REVOKED", "COMPROMISED", "EXPIRED"])
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("advance-epoch")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--new-epoch", type=int, required=True)
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("hold-revoked")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--occurrence-id", required=True)
    q.add_argument("--reason", default="REVIEWER_KEY_INACTIVE")
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("admit-charge")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--task-id", required=True)
    q.add_argument("--reviewer", required=True)
    q.add_argument("--packet-sha", required=True)
    q.add_argument("--scope-sha", required=True)
    q.add_argument("--require-remote-cas", action="store_true")
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("settle")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--receipt", required=True)
    q.add_argument("--receipt-sha", required=True)
    q.add_argument("--sig", required=True)
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("rollback")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--reason", default="OWNER_ROLLBACK")
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("adopt-remote")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("restore-hwm")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--signer-key", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--hwm-file", required=True)
    q.add_argument("--accept-unverified-head", action="store_true")

    q = sub.add_parser("publish-cas")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--expected", required=True)
    q.add_argument("--remote", required=True)
    q.add_argument("--expected-remote", required=True)
    q.add_argument("--hwm-file", default=None)

    q = sub.add_parser("reconcile")
    q.add_argument("--workspace", required=True)
    q.add_argument("--identity-sha", required=True)
    q.add_argument("--expected-root", required=True)
    q.add_argument("--successor", default=None)
    q.add_argument("--occurrence-id", default=None)
    q.add_argument("--check-remote", action="store_true")
    q.add_argument("--no-fetch-remote", action="store_true")
    q.add_argument("--hwm-file", default=None)

    a = p.parse_args()
    if a.cmd == "init-authority":
        init_ks = _parse_key_expiries(live, a.inventory, a.inventory_sha, a.key_expiry)
        res = live.cmd_init_authority(
            a.parent,
            a.inventory,
            a.inventory_sha,
            a.signer_key,
            a.archive_sha,
            a.budget_cap,
            ref=a.ref,
            pinned_remote=a.pinned_remote,
            initial_key_status=init_ks,
            distinct_owner_reviewer_host_role=(not a.allow_shared_owner_host_role),
            distinct_hold_verifier_host_role=(not a.allow_shared_verifier_host_role),
            require_remote_cas_before_admit=(not a.allow_local_only_no_remote_cas),
            require_hwm=(not a.allow_no_hwm),
            hwm_path=a.hwm_file,
        )
    elif a.cmd == "status":
        res = live.cmd_status(a.workspace, a.identity_sha, a.expected_root, a.expected, hwm_path=a.hwm_file)
    elif a.cmd == "reload-queue":
        res = live.cmd_reload_queue(a.workspace, a.identity_sha, a.expected_root, a.signer_key, a.expected, a.task, hwm_path=a.hwm_file)
    elif a.cmd == "revoke-key":
        res = live.cmd_revoke_key(
            a.workspace, a.identity_sha, a.expected_root, a.signer_key, a.expected, a.actor, a.status, hwm_path=a.hwm_file
        )
    elif a.cmd == "advance-epoch":
        res = live.cmd_advance_epoch(
            a.workspace, a.identity_sha, a.expected_root, a.signer_key, a.expected, a.new_epoch, hwm_path=a.hwm_file
        )
    elif a.cmd == "hold-revoked":
        res = live.cmd_hold_revoked(
            a.workspace,
            a.identity_sha,
            a.expected_root,
            a.signer_key,
            a.expected,
            a.occurrence_id,
            reason_code=a.reason,
            hwm_path=a.hwm_file,
        )
    elif a.cmd == "admit-charge":
        res = live.cmd_admit_charge(
            a.workspace,
            a.identity_sha,
            a.expected_root,
            a.signer_key,
            a.expected,
            a.task_id,
            a.reviewer,
            a.packet_sha,
            a.scope_sha,
            require_remote_cas=a.require_remote_cas,
            hwm_path=a.hwm_file,
        )
    elif a.cmd == "settle":
        res = live.cmd_settle(
            a.workspace,
            a.identity_sha,
            a.expected_root,
            a.signer_key,
            a.expected,
            a.receipt,
            a.receipt_sha,
            a.sig,
            hwm_path=a.hwm_file,
        )
    elif a.cmd == "rollback":
        res = live.cmd_rollback(
            a.workspace, a.identity_sha, a.expected_root, a.signer_key, a.expected, reason_code=a.reason, hwm_path=a.hwm_file
        )
    elif a.cmd == "adopt-remote":
        res = live.cmd_adopt_remote(
            a.workspace, a.identity_sha, a.expected_root, a.expected, hwm_path=a.hwm_file
        )
    elif a.cmd == "restore-hwm":
        res = live.cmd_restore_hwm(
            a.workspace,
            a.identity_sha,
            a.expected_root,
            a.signer_key,
            a.expected,
            hwm_path=a.hwm_file,
            accept_unverified_head=a.accept_unverified_head,
        )
    elif a.cmd == "publish-cas":
        res = live.cmd_publish_cas(
            a.workspace, a.identity_sha, a.expected_root, a.expected, a.remote, a.expected_remote, hwm_path=a.hwm_file
        )
    elif a.cmd == "reconcile":
        res = live.cmd_reconcile(
            a.workspace,
            a.identity_sha,
            a.expected_root,
            candidate_successor=a.successor,
            occurrence_id=a.occurrence_id,
            check_remote=a.check_remote,
            fetch_remote=(not a.no_fetch_remote),
            hwm_path=a.hwm_file,
        )
    else:
        raise live.Hold("UNKNOWN_CMD")

    print(json.dumps(res, sort_keys=True))
    if res.get("status") in (
        "REWIND_DETECTED",
        "HWM_MISSING_LOCAL_STATE",
        "HWM_DAMAGED_LOCAL_STATE",
        "HWM_WRITE_FAILED_LOCAL_STATE",
        "REMOTE_PROBLEM",
    ):
        return 2
    return 0


if __name__ == "__main__":
    _live = None
    try:
        _live = _load_pinned_engine()
        sys.exit(main(_live))
    except Exception as exc:
        if _live is not None and isinstance(exc, _live.EffectUnknown):
            payload = {"status": "EFFECT_UNKNOWN", "reason": str(exc)}
            payload.update(exc.details)
            print(json.dumps(payload, sort_keys=True))
            sys.exit(3)
        if (_live is not None and isinstance(exc, _live.Hold)) or (
            isinstance(exc, RuntimeError) and re.fullmatch(r"[A-Z0-9_]+", str(exc))
        ):
            reason = str(exc)
        elif isinstance(exc, (ValueError, KeyError, TypeError, OSError, RuntimeError, subprocess.TimeoutExpired)):
            reason = type(exc).__name__
        else:
            reason = type(exc).__name__
        print(json.dumps({"status": "HOLD", "reason": reason}, sort_keys=True))
        sys.exit(2)
