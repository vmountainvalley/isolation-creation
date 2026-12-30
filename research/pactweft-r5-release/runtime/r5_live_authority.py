#!/usr/bin/env python3
"""Pactweft R5_DEV_ONLY hardened live signed authority engine (R5.11).

Implements Ed25519-signed authority admission, bounded charge, SSHSIG reviewer
receipt settlement with persisted signatures re-verified at every commit in the
chain, full parent-to-child transition replay (also run pre-push inside
_commit_successor), host-role separation between owner/reviewer and cross-role
hold verifiers, in-band monotonic key status & deterministic epoch expiry
(blocking owner deactivation during active work in both commands and replay —
breaking change vs R5.6 library chains) plus hold-revoked for revoked-reviewer
in-flight grants, remote-first atomic CAS push before moving the local ref,
caller-pinned root guard execution (TOCTOU-safe, forwarding Python -I -S -B and
-O), append-only rollback forbidding active slots and simultaneous settlements,
EFFECT_UNKNOWN reporting for every indeterminate or post-push local failure
(preserving inner readback cause), adopt-remote recovery supporting HWM-ahead
catch-up (with hardened fetch: core.hooksPath=/dev/null, fetch.fsckObjects=true,
transfer.fsckObjects=true, gc.auto=0, maintenance.auto=false), strict
coordinator-authenticated restore-hwm (refusing older or multi-commit wiped
remotes under require_remote_cas_before_admit, requiring --accept-unverified-head
for empty/lower-bound/unpinned restores, and writing a signed restore audit log
beside the mark), reconcile prioritizing proven REMOTE_PROBLEM (exit 2) over
failed fetches, reporting REWIND_DETECTED / HWM_MISSING_LOCAL_STATE /
HWM_DAMAGED_LOCAL_STATE / HWM_WRITE_FAILED_LOCAL_STATE (exit 2) with heads, and
LOCAL_STATE_ONLY (exit 0) for unreachable/UNKNOWN/unproven failed fetches, and
an external monotonic HWM protected by an exclusive flock, hard-link preflight
(HWM_LINK_UNSUPPORTED), temp+fsync+os.link/os.replace, parent-dir fsync, and a
signed path pin.

Strict-policy recovery note: if the HWM file is lost while require_remote_cas_before_admit
is enabled and the pinned remote is older, diverged, or wiped (with >1 local commit),
restore-hwm and publish-cas intentionally refuse; operators must verify the true head
against an outside record and repair the remote out-of-band before running restore-hwm.

Emergency stop note: when require_remote_cas_before_admit is enabled, an
unreachable remote intentionally blocks all mutations (including revocation and
rollback) so no unserialized local split-brain fork can be created.

Remote fetch note: REMOTE_FETCH_FAILED means the remote answered ls-remote but Git
refused or dropped the object fetch (including malformed-object fsck rejections);
repeated failures warrant investigation.

Remote trust boundary note: restore-hwm cross-checks against the pinned remote
assuming the remote is append-only and separately controlled; if both local and
remote are rewound together, operators must compare heads against an external
record.
"""
import copy
import fcntl
import hashlib
import json
import os
import pathlib
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import types

P = pathlib.Path
HERE = P(__file__).resolve().parent

CORE_PINS = {
    "r4_store.py": "4cfaf75d1f7e488fd1e477812c00c802d87ea8fb952525bbccabb11f05788238",
    "receipt_auth.py": "53ee930a59ed78dd1f43e73e77ec2ac8419e21bb2cb8bf92db6d0ef7d0304344",
}


def _load_pinned_core_module(mod_name, fname):
    """Row 12: read core module bytes once, verify SHA-256, and exec those exact bytes without mutating sys.path."""
    fp = HERE / "core" / fname
    if not fp.is_file() or fp.is_symlink():
        raise RuntimeError("CORE_MODULE_MISSING")
    raw = fp.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CORE_PINS[fname]:
        raise RuntimeError("CORE_MODULE_PIN_MISMATCH")
    mod = types.ModuleType(mod_name)
    mod.__file__ = str(fp)
    mod.__package__ = ""
    sys.modules[mod_name] = mod
    code = compile(raw.decode("utf-8"), str(fp), "exec")
    exec(code, mod.__dict__)
    return mod


r4_store = _load_pinned_core_module("_pw_pinned_r4_store", "r4_store.py")
crypto = _load_pinned_core_module("_pw_pinned_receipt_auth", "receipt_auth.py")

Hold = r4_store.Hold
SignedGitStore = r4_store.SignedGitStore
ZERO = r4_store.ZERO
ident = r4_store.ident
need = r4_store.need
strict = r4_store.strict
wire = r4_store.wire

FROZEN_ROOT = "1f1b470dabb82a18bf880775e5d4aaa25daba6a52c690528a651929f6f1f6d5c"
FROZEN_REF = "refs/heads/research/pactweft-r43-team-authority"
LIVE_REF = "refs/heads/research/pactweft-r5-dev-authority"
INVENTORY_SCHEMA = "PW-PUBLIC-IDENTITY-INVENTORY-1"
STATE_SCHEMA = "PW-R5-DEV-AUTHORITY-5"
CONFIG_SCHEMA = "PW-R5-DEV-CONFIG-5"
IDENTITY_SCHEMA = "PW-R5-LIVE-IDENTITY-5"
RECEIPT_SCHEMA = "PW-R5-DEV-RECEIPT-3"
GRANT_SCHEMA = "PW-R5-DEV-GRANT-2"
HWM_SCHEMA = "PW-R5-HWM-1"
MODE = "R5_DEV_ONLY"
RECEIPT_NAMESPACE = "pactweft-r5-dev-receipt"
GUARD_SHA256 = "0b8939c867f6353d7b0906ba917a49933a2d4519b84fe609465c31694bc3eb01"
ALLOWED_VERDICTS = ("PASS", "FAIL", "HOLD_UNKNOWN")
TERMINAL_SETTLED = ("SETTLED_PASS", "SETTLED_FAIL")
HOLD_STATES = ("HOLD_UNKNOWN", "HOLD_REVOKED")
KEY_STATES = ("ACTIVE", "REVOKED", "COMPROMISED", "EXPIRED")
MAX_SIG_BYTES = 8192
MAX_EPOCH = (1 << 31) - 1
ACTOR_RE = re.compile(r"[a-z0-9][a-z0-9-]{1,62}\Z")
TASK_RE = re.compile(r"[a-z0-9][a-z0-9._-]{1,95}\Z")
REASON_RE = re.compile(r"[A-Z0-9_]{3,64}\Z")


class EffectUnknown(Hold):
    """Raised when a mutating ref update or remote push has indeterminate or post-push local failure."""

    def __init__(self, reason, **details):
        super().__init__(reason)
        self.details = details


def pin(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def private_dir(path):
    need(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir() and not path.is_symlink(), "PRIVATE_DIR")
    st = path.stat()
    need(st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) == 0o700, "PRIVATE_DIR_MODE")


def private_file(path):
    need(path.is_absolute() and path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), "PRIVATE_FILE")
    st = path.stat()
    need(st.st_uid == os.getuid() and (stat.S_IMODE(st.st_mode) & 0o077) == 0, "PRIVATE_FILE_MODE")


def canonical_file(path_str, expected_sha=None):
    path = P(path_str).absolute()
    need(path == path.resolve(strict=True) and path.is_file() and not path.is_symlink(), "INPUT_PATH")
    need(0 < path.stat().st_size <= 65536, "INPUT_BOUND")
    raw = path.read_bytes()
    if expected_sha is not None:
        need(pin(expected_sha) and sha(raw) == expected_sha, "INPUT_PIN")
    return strict(raw)


def put_exclusive(path, obj):
    with path.open("xb") as f:
        f.write(wire(obj))
        f.flush()
        os.fsync(f.fileno())
    path.chmod(0o600)


def validate_remote(remote):
    need(type(remote) is str and 1 <= len(remote) <= 512, "REMOTE_INVALID")
    need(not remote.startswith("-"), "REMOTE_OPTION_INJECTION")
    need(all(33 <= ord(ch) <= 126 for ch in remote), "REMOTE_CHARS")
    need("?" not in remote and "#" not in remote, "REMOTE_QUERY_OR_FRAGMENT_FORBIDDEN")
    if remote.startswith(("https://", "file:///")):
        authority = remote.split("://", 1)[1].split("/", 1)[0]
        need("@" not in authority, "REMOTE_CREDENTIALS_FORBIDDEN")
    elif remote.startswith("ssh://"):
        authority = remote.split("://", 1)[1].split("/", 1)[0]
        if "@" in authority:
            userinfo, hostpart = authority.split("@", 1)
            need(
                "@" not in hostpart
                and ":" not in userinfo
                and re.fullmatch(r"[A-Za-z0-9._-]+", userinfo) is not None
                and len(hostpart) > 0,
                "REMOTE_CREDENTIALS_FORBIDDEN",
            )
    elif "@" in remote:
        userpart, rest = remote.split("@", 1)
        need(":" not in userpart and "@" not in rest, "REMOTE_CREDENTIALS_FORBIDDEN")
    ok_abs = remote.startswith("/")
    ok_url = (
        remote.startswith(("https://", "ssh://", "file:///"))
        or re.fullmatch(r"[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:[A-Za-z0-9._/~-]+", remote) is not None
    )
    need(ok_abs or ok_url, "REMOTE_RELATIVE_FORBIDDEN")
    return remote


def run_root_guard(candidate_root, expected_root, guard_path=None):
    """Hash-verify pactweft-guard.py once and execute those exact bytes from a private copy (TOCTOU-safe)."""
    need(pin(candidate_root) and pin(expected_root), "ROOT_PIN_FORMAT")
    gp = P(guard_path) if guard_path is not None else (HERE / "pactweft-guard.py")
    need(gp.is_file() and not gp.is_symlink(), "GUARD_SHA_MISMATCH")
    guard_bytes = gp.read_bytes()
    need(sha(guard_bytes) == GUARD_SHA256, "GUARD_SHA_MISMATCH")
    opt_flags = ["-O"] if not __debug__ else []
    with tempfile.TemporaryDirectory(prefix="r5-guard-") as td:
        tdir = P(td)
        tdir.chmod(0o700)
        snap = tdir / "pactweft-guard.py"
        snap.write_bytes(guard_bytes)
        snap.chmod(0o600)
        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", *opt_flags, str(snap), "--root", candidate_root, "--expected-root", expected_root],
            capture_output=True,
            text=True,
            timeout=15,
        )
    if proc.returncode != 0 or proc.stderr:
        try:
            reason = json.loads(proc.stdout.strip()).get("reason") or "GUARD_REJECT"
        except Exception:
            reason = "GUARD_EXEC_FAIL"
        raise Hold(reason)
    verdict = json.loads(proc.stdout.strip())
    need(verdict.get("status") == "ROOT_GATE_ONLY_PASS", "GUARD_REJECT")
    return verdict


def validate_inventory(inv):
    need(type(inv) is dict and set(inv) == {"schema", "mode", "actors"}, "INVENTORY_SCHEMA")
    need(inv["schema"] == INVENTORY_SCHEMA and inv["mode"] == "PUBLIC_KEYS_ONLY", "INVENTORY_MODE")
    actors = inv["actors"]
    need(type(actors) is list and 3 <= len(actors) <= 8, "INVENTORY_ROSTER_BOUND")
    ids = []
    keys = set()
    by_id = {}
    for entry in actors:
        need(
            type(entry) is dict
            and set(entry) == {"actor", "host_role", "public_key", "public_key_sha256", "provenance"},
            "INVENTORY_ENTRY_FIELDS",
        )
        aid = entry["actor"]
        role = entry["host_role"]
        pk = entry["public_key"]
        pk_sha = entry["public_key_sha256"]
        prov = entry["provenance"]
        need(type(aid) is str and ACTOR_RE.fullmatch(aid) is not None, "INVENTORY_ACTOR_ID")
        need(type(role) is str and ACTOR_RE.fullmatch(role) is not None, "INVENTORY_HOST_ROLE")
        need(prov == "OWNER_ATTESTED", "INVENTORY_PROVENANCE")
        crypto.validate_public_key(pk)
        need(pin(pk_sha) and sha(pk.encode("ascii")) == pk_sha, "INVENTORY_KEY_PIN")
        need(aid not in by_id and pk not in keys, "INVENTORY_DUPLICATE")
        ids.append(aid)
        keys.add(pk)
        by_id[aid] = entry
    need(ids == sorted(ids), "INVENTORY_UNSORTED")
    need("owner-signer" in by_id and by_id["owner-signer"]["host_role"] == "mac-studio", "OWNER_SIGNER_REQUIRED")
    return by_id


def check_live_ref(ref):
    need(type(ref) is str and ref != FROZEN_REF and ref == LIVE_REF, "LIVE_REF_FORBIDDEN")


def validate_key_status_map(kmap, actors):
    need(type(kmap) is dict and set(kmap) == set(actors), "KEY_STATUS_ROSTER_MISMATCH")
    for aid, entry in kmap.items():
        need(type(entry) is dict and set(entry) == {"status", "not_after_epoch"}, "KEY_STATUS_FIELDS")
        need(entry["status"] in KEY_STATES, "KEY_STATUS_INVALID")
        nae = entry["not_after_epoch"]
        need(nae is None or (type(nae) is int and 1 <= nae <= MAX_EPOCH), "KEY_EXPIRY_INVALID")


def is_key_active(key_status_map, epoch, actor):
    entry = key_status_map[actor]
    if entry["status"] != "ACTIVE":
        return False
    nae = entry["not_after_epoch"]
    if nae is not None and epoch > nae:
        return False
    return True


def require_active_key(key_status_map, epoch, actor, *, is_owner=False):
    entry = key_status_map[actor]
    if entry["status"] != "ACTIVE":
        raise Hold("OWNER_KEY_NOT_ACTIVE" if is_owner else ("KEY_STATUS_" + entry["status"]))
    nae = entry["not_after_epoch"]
    if nae is not None and epoch > nae:
        raise Hold("OWNER_KEY_EXPIRED" if is_owner else "KEY_EXPIRED")


def validate_policy(policy, actors):
    need(
        type(policy) is dict
        and set(policy)
        == {
            "post_rollback_receipts",
            "hold_blocks_queue_reload",
            "settlement_binding",
            "distinct_owner_reviewer_host_role",
            "distinct_hold_verifier_host_role",
            "hold_release_requires_distinct_verifier",
            "require_remote_cas_before_admit",
            "require_hwm",
        },
        "POLICY_FIELDS",
    )
    need(policy["post_rollback_receipts"] == "FORBIDDEN_TERMINAL_ROLLBACK", "POLICY_POST_ROLLBACK")
    need(policy["hold_blocks_queue_reload"] is True, "POLICY_HOLD_BLOCKS_RELOAD")
    need(policy["settlement_binding"] == "STRICT_SERIAL_HEAD_BOUND", "POLICY_SETTLEMENT_BINDING")
    need(type(policy["distinct_owner_reviewer_host_role"]) is bool, "POLICY_HOST_ROLE_TYPE")
    need(type(policy["distinct_hold_verifier_host_role"]) is bool, "POLICY_HOST_ROLE_TYPE")
    need(policy["hold_release_requires_distinct_verifier"] is True, "POLICY_HOLD_VERIFIER")
    need(type(policy["require_remote_cas_before_admit"]) is bool, "POLICY_REMOTE_CAS_TYPE")
    need(type(policy["require_hwm"]) is bool, "POLICY_HWM_TYPE")
    if policy["distinct_owner_reviewer_host_role"]:
        owner_role = actors["owner-signer"]["host_role"]
        for aid, ainfo in actors.items():
            if aid != "owner-signer":
                need(ainfo["host_role"] != owner_role, "SHARED_HOST_ROLE_FORBIDDEN")
    if policy["distinct_hold_verifier_host_role"]:
        rev_roles = {ainfo["host_role"] for aid, ainfo in actors.items() if aid != "owner-signer"}
        need(len(rev_roles) >= 2, "INSUFFICIENT_DISTINCT_REVIEWER_HOST_ROLES")


def verify_sshsig_receipt(obs, sig_armor_bytes, actor, public_key, namespace=RECEIPT_NAMESPACE):
    need(type(sig_armor_bytes) is bytes and 0 < len(sig_armor_bytes) <= MAX_SIG_BYTES, "SIGNATURE_BOUND")
    crypto.validate_public_key(public_key)
    crypto._validate_signature(sig_armor_bytes)
    raw = wire(obs)
    with tempfile.TemporaryDirectory(prefix="r5-verify-") as td:
        p = P(td)
        allowed = p / "allowed_signers"
        allowed.write_bytes((actor + " " + public_key + "\n").encode("ascii"))
        sig = p / "receipt.sig"
        sig.write_bytes(sig_armor_bytes)
        cp = subprocess.run(
            ["/usr/bin/ssh-keygen", "-Y", "verify", "-f", str(allowed), "-I", actor, "-n", namespace, "-s", str(sig)],
            input=raw,
            capture_output=True,
            timeout=15,
            check=False,
        )
        need(cp.returncode == 0, "SIGNATURE_REJECT")


def sign_sshsig_receipt(obs, private_key_path, namespace=RECEIPT_NAMESPACE):
    kp = P(private_key_path).absolute()
    private_file(kp)
    raw = wire(obs)
    with tempfile.TemporaryDirectory(prefix="r5-sign-") as td:
        msg = P(td) / "receipt"
        msg.write_bytes(raw)
        cp = subprocess.run(
            ["/usr/bin/ssh-keygen", "-q", "-Y", "sign", "-f", str(kp), "-n", namespace, str(msg)],
            capture_output=True,
            timeout=15,
            check=False,
        )
        need(cp.returncode == 0, "SIGN_RECEIPT_FAILED")
        sig = msg.with_suffix(".sig").read_bytes()
        crypto._validate_signature(sig)
        return sig


def ref_head(store, ref):
    q = store._git("show-ref", "--verify", "--hash", ref, check=False)
    if q.returncode:
        q2 = store._git("show-ref", "--verify", "--quiet", ref, check=False)
        need(q2.returncode == 1, "LIVE_REF_UNKNOWN")
        return ZERO
    return ident(q.stdout.decode("ascii").strip())


def read_commit_state(store, oid, config):
    store.verify(oid)
    entries = store._git("ls-tree", "-z", oid).stdout
    need(entries.count(b"\x00") == 1 and entries.startswith(b"100644 blob ") and entries.endswith(b"\tstate.json\x00"), "TREE_SCOPE")
    state = strict(store._git("show", oid + ":state.json").stdout)
    need(type(state.get("config")) is dict and wire(state["config"]) == wire(config), "CONFIG_MISMATCH")
    return state


def validate_receipt_fields(obs, grant, root_id, oid, actors, *, allow_distinct_verifier=False, expected_target_head=None):
    need(
        type(obs) is dict
        and set(obs)
        == {
            "schema",
            "root_id",
            "occurrence_id",
            "target_head",
            "task_id",
            "actor",
            "packet_sha",
            "scope_sha",
            "evidence_sha",
            "verdict",
            "effects_verified",
            "custody_settled",
        },
        "RECEIPT_FIELDS",
    )
    need(obs["schema"] == RECEIPT_SCHEMA and obs["root_id"] == root_id and obs["occurrence_id"] == oid, "RECEIPT_ROOT_BINDING")
    ident(obs["target_head"])
    if expected_target_head is not None:
        need(obs["target_head"] == expected_target_head, "RECEIPT_TARGET_HEAD_MISMATCH")
    need(type(obs["effects_verified"]) is bool and type(obs["custody_settled"]) is bool, "RECEIPT_BOOL_FIELDS")
    need(
        obs["task_id"] == grant["task_id"]
        and obs["packet_sha"] == grant["packet_sha"]
        and obs["scope_sha"] == grant["scope_sha"]
        and pin(obs["evidence_sha"])
        and obs["verdict"] in ALLOWED_VERDICTS,
        "RECEIPT_GRANT_BINDING",
    )
    actor = obs["actor"]
    need(type(actor) is str and actor in actors and actor != "owner-signer", "RECEIPT_ACTOR_INVALID")
    if not allow_distinct_verifier:
        need(actor == grant["actor"], "RECEIPT_GRANT_BINDING")


def validate_hold_release_receipt(obs, grant, actors, policy):
    """Runtime subset of J6 hold-release conditions: separate active verifier, distinct host role, and signed effects_verified/custody_settled claims."""
    need(obs["verdict"] in ("PASS", "FAIL"), "OCCURRENCE_ALREADY_HELD")
    need(obs["actor"] != grant["actor"], "HOLD_RELEASE_SAME_REVIEWER_FORBIDDEN")
    need(obs["actor"] != "owner-signer" and obs["actor"] in actors, "HOLD_RELEASE_INVALID_VERIFIER")
    if policy["distinct_hold_verifier_host_role"]:
        need(
            actors[obs["actor"]]["host_role"] != actors[grant["actor"]]["host_role"],
            "HOLD_RELEASE_SHARED_HOST_ROLE_FORBIDDEN",
        )
    need(obs["effects_verified"] is True, "HOLD_RELEASE_EFFECTS_UNVERIFIED")
    need(obs["custody_settled"] is True, "HOLD_RELEASE_CUSTODY_UNSETTLED")


def validate_state(state, config, actors, verify_sigs=True):
    need(
        set(state)
        == {
            "schema",
            "mode",
            "root_id",
            "ref",
            "archive_disposition_sha256",
            "inventory_sha256",
            "config",
            "epoch",
            "key_status",
            "status",
            "rollback_reason",
            "budget_cap",
            "counters",
            "queue",
            "occurrences",
        },
        "LIVE_STATE_FIELDS",
    )
    need(state["schema"] == STATE_SCHEMA and state["mode"] == MODE, "LIVE_STATE_SCHEMA")
    need(wire(state["config"]) == wire(config), "CONFIG_MISMATCH")
    validate_policy(config["policy"], actors)
    if config["policy"]["require_remote_cas_before_admit"]:
        need(config.get("pinned_remote") is not None, "REMOTE_UNPINNED")
    if config["policy"]["require_hwm"]:
        need(pin(config.get("hwm_path_sha256")), "HWM_PATH_PIN_REQUIRED")
    need(state["root_id"] == config["root_id"] and pin(state["root_id"]) and state["root_id"] != FROZEN_ROOT, "STATE_ROOT_CONFIG_MISMATCH")
    check_live_ref(state["ref"])
    need(state["ref"] == config["ref"], "STATE_REF_CONFIG_MISMATCH")
    need(state["archive_disposition_sha256"] == config["archive_disposition_sha256"], "STATE_ARCHIVE_CONFIG_MISMATCH")
    need(state["inventory_sha256"] == config["inventory_sha256"], "STATE_INVENTORY_CONFIG_MISMATCH")
    cap = state["budget_cap"]
    need(type(cap) is int and 1 <= cap <= 6 and cap == config["budget_cap"], "STATE_BUDGET_CONFIG_MISMATCH")
    epoch = state["epoch"]
    need(type(epoch) is int and 1 <= epoch <= MAX_EPOCH, "STATE_EPOCH_INVALID")
    validate_key_status_map(state["key_status"], actors)

    status = state["status"]
    need(status in ("ACTIVE", "ROLLED_BACK"), "LIVE_STATUS")
    if status == "ACTIVE":
        need(state["rollback_reason"] is None, "ACTIVE_HAS_ROLLBACK_REASON")
    else:
        need(type(state["rollback_reason"]) is str and REASON_RE.fullmatch(state["rollback_reason"]) is not None, "ROLLBACK_REASON_MISSING")

    occs = state["occurrences"]
    need(type(occs) is dict and len(occs) <= cap, "OCCURRENCES_BOUND")
    settled_cnt = 0
    held_cnt = 0
    for oid, slot in occs.items():
        need(pin(oid) and type(slot) is dict and set(slot) == {"grant", "state", "settlement", "settlement_sig"}, "OCCURRENCE_SLOT_FIELDS")
        grant = slot["grant"]
        need(
            type(grant) is dict
            and set(grant)
            == {
                "schema",
                "mode",
                "root_id",
                "ref",
                "task_id",
                "actor",
                "reviewer_public_key_sha256",
                "packet_sha",
                "scope_sha",
                "issuing_parent",
                "nonce",
            },
            "GRANT_FIELDS",
        )
        need(grant["schema"] == GRANT_SCHEMA and grant["mode"] == MODE, "GRANT_SCHEMA")
        need(grant["root_id"] == config["root_id"] and grant["ref"] == config["ref"], "GRANT_ROOT_BINDING")
        need(grant["actor"] != "owner-signer" and grant["actor"] in actors, "GRANT_ACTOR_BINDING")
        need(grant["reviewer_public_key_sha256"] == actors[grant["actor"]]["public_key_sha256"], "GRANT_KEY_PIN_BINDING")
        need(sha(wire(grant)) == oid, "OCCURRENCE_ID_MISMATCH")

        sstate = slot["state"]
        need(sstate in ("CHARGED_IN_FLIGHT", "SETTLED_PASS", "SETTLED_FAIL", "HOLD_UNKNOWN", "HOLD_REVOKED", "HELD_ROLLBACK"), "OCCURRENCE_STATE")
        if status == "ROLLED_BACK":
            need(sstate != "CHARGED_IN_FLIGHT", "ROLLBACK_ACTIVE_SLOTS_FORBIDDEN")

        if sstate in ("CHARGED_IN_FLIGHT", "HOLD_REVOKED", "HELD_ROLLBACK"):
            need(slot["settlement"] is None and slot["settlement_sig"] is None, "UNSETTLED_HAS_RECEIPT")
            if sstate in ("HOLD_REVOKED", "HELD_ROLLBACK"):
                held_cnt += 1
        else:
            obs = slot["settlement"]
            sig_str = slot["settlement_sig"]
            allow_distinct = sstate in TERMINAL_SETTLED
            validate_receipt_fields(obs, grant, config["root_id"], oid, actors, allow_distinct_verifier=allow_distinct)
            expected_sstate = "HOLD_UNKNOWN" if obs["verdict"] == "HOLD_UNKNOWN" else ("SETTLED_" + obs["verdict"])
            need(sstate == expected_sstate, "SETTLEMENT_VERDICT_MISMATCH")
            if sstate in TERMINAL_SETTLED and obs["actor"] != grant["actor"]:
                validate_hold_release_receipt(obs, grant, actors, config["policy"])
            need(type(sig_str) is str and 0 < len(sig_str) <= MAX_SIG_BYTES, "SETTLEMENT_SIG_MISSING")
            if verify_sigs:
                verify_sshsig_receipt(obs, sig_str.encode("ascii"), obs["actor"], actors[obs["actor"]]["public_key"])
            if sstate == "HOLD_UNKNOWN":
                held_cnt += 1
            else:
                settled_cnt += 1

    queue = state["queue"]
    need(type(queue) is list and len(queue) <= cap, "QUEUE_BOUND")
    seen_tasks = set()
    queue_by_oid = {}
    for q in queue:
        need(type(q) is dict and set(q) == {"task_id", "state", "occurrence_id"}, "QUEUE_ENTRY_FIELDS")
        tid = q["task_id"]
        qs = q["state"]
        qoid = q["occurrence_id"]
        need(type(tid) is str and TASK_RE.fullmatch(tid) is not None and tid not in seen_tasks, "QUEUE_TASK_INVARIANT")
        seen_tasks.add(tid)
        need(qs in ("QUEUED_UNCHARGED", "CHARGED_IN_FLIGHT", "SETTLED_PASS", "SETTLED_FAIL", "HOLD_UNKNOWN", "HOLD_REVOKED", "HELD_ROLLBACK"), "QUEUE_STATE_INVALID")
        if status == "ROLLED_BACK":
            need(qs not in ("QUEUED_UNCHARGED", "CHARGED_IN_FLIGHT"), "ROLLBACK_ACTIVE_SLOTS_FORBIDDEN")
        if qs == "QUEUED_UNCHARGED":
            need(qoid is None, "QUEUED_HAS_OCCURRENCE")
        elif qs == "HELD_ROLLBACK" and qoid is None:
            need(status == "ROLLED_BACK", "ROLLBACK_STATE_REQUIRED")
        else:
            need(pin(qoid) and qoid in occs, "QUEUE_OCCURRENCE_MISSING")
            need(qoid not in queue_by_oid, "QUEUE_OCCURRENCE_DUPLICATE")
            need(occs[qoid]["grant"]["task_id"] == tid and occs[qoid]["state"] == qs, "QUEUE_OCCURRENCE_MISMATCH")
            queue_by_oid[qoid] = tid
    need(set(queue_by_oid) == set(occs), "OCCURRENCE_QUEUE_ORPHAN")

    ctrs = state["counters"]
    need(set(ctrs) == {"admitted", "charged", "settled", "held", "rolled_back"}, "COUNTER_FIELDS")
    need(all(type(ctrs[k]) is int and 0 <= ctrs[k] <= cap for k in ctrs), "COUNTER_TYPE")
    need(
        ctrs["admitted"] == len(occs)
        and ctrs["charged"] == len(occs)
        and ctrs["settled"] == settled_cnt
        and ctrs["held"] == held_cnt
        and ctrs["rolled_back"] == (1 if status == "ROLLED_BACK" else 0),
        "COUNTER_INVARIANT",
    )
    return state


def validate_genesis_state(state, config):
    need(
        state["status"] == "ACTIVE"
        and state["epoch"] == 1
        and wire(state["key_status"]) == wire(config["initial_key_status"])
        and state["queue"] == []
        and state["occurrences"] == {},
        "GENESIS_STATE_INVALID",
    )
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)
    need(all(v == 0 for v in state["counters"].values()), "GENESIS_COUNTERS_NONZERO")


def validate_transition(prev_oid, prev_state, next_state, config, actors):
    """Enforce monotonic append-only transitions, signed policies (rows 11/27), key status, issuing_parent, target_head, and hold-release checks."""
    need(prev_state["status"] == "ACTIVE", "TRANSITION_AFTER_ROLLBACK")
    require_active_key(prev_state["key_status"], prev_state["epoch"], "owner-signer", is_owner=True)
    need(next_state["epoch"] >= prev_state["epoch"], "EPOCH_DECREASED")

    for aid in actors:
        pk = prev_state["key_status"][aid]
        nk = next_state["key_status"][aid]
        if pk["status"] != "ACTIVE":
            need(nk["status"] == pk["status"], "KEY_STATUS_REVERTED")
        if pk["not_after_epoch"] is not None:
            need(nk["not_after_epoch"] is not None and nk["not_after_epoch"] <= pk["not_after_epoch"], "KEY_EXPIRY_EXTENDED")

    if next_state["status"] == "ACTIVE" and not is_key_active(next_state["key_status"], next_state["epoch"], "owner-signer"):
        need(all(q["state"] in TERMINAL_SETTLED for q in next_state["queue"]), "ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION")

    p_occ = prev_state["occurrences"]
    n_occ = next_state["occurrences"]
    need(set(p_occ).issubset(set(n_occ)), "OCCURRENCE_DELETED")
    new_oids = set(n_occ) - set(p_occ)
    need(len(new_oids) <= 1, "MULTI_ADMISSION_COMMIT")

    slot_transitions = 0
    for oid, p_slot in p_occ.items():
        n_slot = n_occ[oid]
        need(wire(p_slot["grant"]) == wire(n_slot["grant"]), "GRANT_MUTATED")
        ps, ns = p_slot["state"], n_slot["state"]
        if ps in TERMINAL_SETTLED:
            need(
                ns == ps
                and wire(p_slot["settlement"]) == wire(n_slot["settlement"])
                and p_slot["settlement_sig"] == n_slot["settlement_sig"],
                "SETTLED_SLOT_MUTATED",
            )
        elif ps in HOLD_STATES:
            need(ns in (ps, "SETTLED_PASS", "SETTLED_FAIL"), "INVALID_HOLD_TRANSITION")
            if ns != ps:
                slot_transitions += 1
                obs = n_slot["settlement"]
                need(obs["target_head"] == prev_oid, "TRANSITION_TARGET_HEAD_MISMATCH")
                validate_hold_release_receipt(obs, p_slot["grant"], actors, config["policy"])
                require_active_key(prev_state["key_status"], prev_state["epoch"], obs["actor"])
            elif ps == "HOLD_UNKNOWN":
                need(
                    wire(p_slot["settlement"]) == wire(n_slot["settlement"])
                    and p_slot["settlement_sig"] == n_slot["settlement_sig"],
                    "HOLD_SLOT_MUTATED",
                )
        elif ps == "CHARGED_IN_FLIGHT":
            need(ns in ("CHARGED_IN_FLIGHT", "SETTLED_PASS", "SETTLED_FAIL", "HOLD_UNKNOWN", "HOLD_REVOKED", "HELD_ROLLBACK"), "INVALID_INFLIGHT_TRANSITION")
            if ns == "HELD_ROLLBACK":
                need(next_state["status"] == "ROLLED_BACK", "ROLLBACK_STATE_REQUIRED")
            elif ns == "HOLD_REVOKED":
                slot_transitions += 1
                need(not is_key_active(prev_state["key_status"], prev_state["epoch"], p_slot["grant"]["actor"]), "REVIEWER_STILL_ACTIVE_FOR_HOLD_REVOKED")
            elif ns != ps:
                slot_transitions += 1
                obs = n_slot["settlement"]
                need(obs["actor"] == p_slot["grant"]["actor"], "RECEIPT_GRANT_BINDING")
                need(obs["target_head"] == prev_oid, "TRANSITION_TARGET_HEAD_MISMATCH")
                require_active_key(prev_state["key_status"], prev_state["epoch"], obs["actor"])
        else:
            raise Hold("INVALID_PRIOR_SLOT_STATE")

    # Row 27 policy enforced in replay: strict serial one-at-a-time transitions on active commits, and zero new settlements during rollback.
    if next_state["status"] == "ACTIVE":
        need(slot_transitions <= 1, "MULTI_SETTLEMENT_COMMIT_FORBIDDEN")
        need(not (len(new_oids) > 0 and slot_transitions > 0), "MIXED_ADMIT_SETTLE_COMMIT_FORBIDDEN")
    else:
        need(slot_transitions == 0, "SETTLEMENT_DURING_ROLLBACK_FORBIDDEN")

    p_queue = prev_state["queue"]
    n_queue = next_state["queue"]
    need(len(n_queue) >= len(p_queue), "QUEUE_SHRUNK")
    if len(n_queue) > len(p_queue):
        need(all(pq["state"] in TERMINAL_SETTLED for pq in p_queue), "QUEUE_RELOAD_WITH_UNSETTLED_FORBIDDEN")
    for idx, pq in enumerate(p_queue):
        nq = n_queue[idx]
        need(nq["task_id"] == pq["task_id"], "QUEUE_TASK_REORDERED_OR_REPLACED")
        if pq["occurrence_id"] is not None:
            need(nq["occurrence_id"] == pq["occurrence_id"], "QUEUE_TASK_RECHARGED")
        if pq["state"] in TERMINAL_SETTLED:
            need(nq["state"] == pq["state"], "SETTLED_TASK_REQUEUED")
        elif pq["state"] == "QUEUED_UNCHARGED":
            need(nq["state"] in ("QUEUED_UNCHARGED", "CHARGED_IN_FLIGHT", "HELD_ROLLBACK"), "INVALID_QUEUE_TRANSITION")
    for nq in n_queue[len(p_queue):]:
        need(nq["state"] == "QUEUED_UNCHARGED" and nq["occurrence_id"] is None, "NEW_QUEUE_ITEM_NOT_UNCHARGED")

    for oid in new_oids:
        nslot = n_occ[oid]
        need(nslot["state"] == "CHARGED_IN_FLIGHT" and nslot["settlement"] is None and nslot["settlement_sig"] is None, "NEW_SLOT_NOT_INFLIGHT")
        need(nslot["grant"]["issuing_parent"] == prev_oid, "GRANT_ISSUING_PARENT_MISMATCH")
        require_active_key(prev_state["key_status"], prev_state["epoch"], nslot["grant"]["actor"])

    need(next_state["counters"]["admitted"] == prev_state["counters"]["admitted"] + len(new_oids), "ADMITTED_COUNTER_DRIFT")
    need(next_state["counters"]["charged"] == prev_state["counters"]["charged"] + len(new_oids), "CHARGED_COUNTER_DRIFT")
    need(next_state["counters"]["settled"] >= prev_state["counters"]["settled"], "SETTLED_COUNTER_DECREASE")
    if next_state["status"] == "ROLLED_BACK":
        need(len(new_oids) == 0, "ADMISSION_DURING_ROLLBACK")
        need(all(s["state"] != "CHARGED_IN_FLIGHT" for s in n_occ.values()), "ROLLBACK_ACTIVE_SLOTS_FORBIDDEN")
        need(all(q["state"] not in ("QUEUED_UNCHARGED", "CHARGED_IN_FLIGHT") for q in n_queue), "ROLLBACK_ACTIVE_SLOTS_FORBIDDEN")


def _validate_hwm_path(hwm_path, workspace_dir=None, *, forbidden_parent=None):
    hp = P(hwm_path).absolute()
    need(hp.parent == hp.parent.resolve(strict=True), "HWM_PATH_NONCANONICAL")
    private_dir(hp.parent)
    need(not hp.is_symlink(), "HWM_SYMLINK_FORBIDDEN")
    if workspace_dir is not None:
        ws_root = P(workspace_dir).resolve()
        try:
            hp.resolve(strict=False).relative_to(ws_root)
            raise Hold("HWM_INSIDE_WORKSPACE_FORBIDDEN")
        except ValueError:
            pass
    if forbidden_parent is not None:
        fp_root = P(forbidden_parent).resolve()
        try:
            hp.resolve(strict=False).relative_to(fp_root)
            raise Hold("HWM_INSIDE_WORKSPACE_FORBIDDEN")
        except ValueError:
            pass
    return hp


def _check_hwm_link_supported(hwm_dir):
    """Preflight hard-link support in the HWM directory before moving refs or creating marks."""
    src_fd, src_name = tempfile.mkstemp(prefix=".hwm-linktest-", dir=str(hwm_dir))
    os.close(src_fd)
    src = P(src_name)
    dst = P(src_name + ".lnk")
    try:
        try:
            os.link(str(src), str(dst))
        except OSError:
            raise Hold("HWM_LINK_UNSUPPORTED")
    finally:
        dst.unlink(missing_ok=True)
        src.unlink(missing_ok=True)


def check_and_advance_hwm(
    hwm_path,
    root_id,
    ref,
    chain,
    state,
    *,
    update=True,
    create_ok=False,
    require_hwm=False,
    expected_hwm_path_sha=None,
    workspace_dir=None,
):
    """Row 10: external monotonic HWM enforcing exact ancestor membership, flock serialization, and optional signed path SHA-256 pin."""
    if require_hwm:
        need(hwm_path is not None, "HWM_REQUIRED")
    if hwm_path is None:
        return None
    hp = _validate_hwm_path(hwm_path, workspace_dir=workspace_dir)
    if expected_hwm_path_sha is not None:
        need(sha(str(hp).encode("utf-8")) == expected_hwm_path_sha, "HWM_PATH_PIN_MISMATCH")
    chain_len = len(chain)
    head = chain[-1]

    lock_path = hp.parent / (hp.name + ".lock")
    need(not lock_path.is_symlink(), "SYMLINK_FORBIDDEN")
    lock_fd = None
    if update:
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
        lock_fd = os.open(str(lock_path), flags, 0o600)
        os.chmod(lock_fd, 0o600)
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
    elif lock_path.exists():
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        lock_fd = os.open(str(lock_path), flags)
        fcntl.flock(lock_fd, fcntl.LOCK_SH)

    try:
        existed = hp.exists()
        if existed:
            private_file(hp)
            try:
                hwm = strict(hp.read_bytes())
            except (Hold, ValueError) as exc:
                if isinstance(exc, Hold) and str(exc) not in ("STATE_BOUND", "DUPLICATE_KEY", "NONINTEGER", "NONCANONICAL_STATE"):
                    raise
                raise Hold("HWM_DAMAGED")
            need(
                set(hwm) == {"schema", "root_id", "ref", "min_chain_len", "min_admitted", "min_charged", "last_head"}
                and hwm["schema"] == HWM_SCHEMA
                and hwm["root_id"] == root_id
                and hwm["ref"] == ref,
                "HWM_SCHEMA_OR_ROOT_MISMATCH",
            )
            min_len = hwm["min_chain_len"]
            need(type(min_len) is int and min_len >= 1, "HWM_SCHEMA_OR_ROOT_MISMATCH")
            need(chain_len >= min_len, "LOCAL_REWIND_DETECTED")
            need(chain[min_len - 1] == hwm["last_head"], "LOCAL_REWIND_OR_FORK_DETECTED")
            need(state["counters"]["admitted"] >= hwm["min_admitted"], "LOCAL_REWIND_DETECTED")
            need(state["counters"]["charged"] >= hwm["min_charged"], "LOCAL_REWIND_DETECTED")
            if not update or chain_len == min_len:
                return hwm
        else:
            need(create_ok, "HWM_MISSING")

        new_hwm = {
            "schema": HWM_SCHEMA,
            "root_id": root_id,
            "ref": ref,
            "min_chain_len": chain_len,
            "min_admitted": state["counters"]["admitted"],
            "min_charged": state["counters"]["charged"],
            "last_head": head,
        }
        raw_hwm = wire(new_hwm)
        tmp_fd, tmp_name = tempfile.mkstemp(prefix=".hwm-", dir=str(hp.parent))
        tmp_path = P(tmp_name)
        linked_or_replaced = False
        try:
            with os.fdopen(tmp_fd, "wb") as f:
                f.write(raw_hwm)
                f.flush()
                os.fsync(f.fileno())
            tmp_path.chmod(0o600)
            if not existed:
                try:
                    os.link(str(tmp_path), str(hp))
                except FileExistsError:
                    raise Hold("HWM_ALREADY_EXISTS")
                linked_or_replaced = True
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
            else:
                os.replace(str(tmp_path), str(hp))
                linked_or_replaced = True
        except Exception:
            if not linked_or_replaced and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise
        try:
            dir_fd = os.open(str(hp.parent), os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError as exc:
            raise EffectUnknown(
                "EFFECT_UNKNOWN_HWM_DIR_FSYNC",
                hwm_path=str(hp),
                last_head=head,
                detail=type(exc).__name__,
            )
        return new_hwm
    finally:
        if lock_fd is not None:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
            finally:
                os.close(lock_fd)


def _replay_chain_from_oid(store, tip_oid, genesis, config, actors):
    """Verify every SSH commit signature, state invariant, reviewer SSHSIG, and parent->child transition from genesis to tip_oid."""
    ident(tip_oid)
    need(tip_oid != ZERO, "STALE_AUTHORITY")
    chain_rev = []
    seen = set()
    cur = tip_oid
    while cur != ZERO:
        need(cur not in seen and len(seen) < 10000, "CHAIN_CYCLE_OR_BOUND")
        seen.add(cur)
        store.verify(cur)
        chain_rev.append(cur)
        cur = store.parent(cur)
    need(chain_rev and chain_rev[-1] == genesis, "GENESIS_MISMATCH")

    chain = list(reversed(chain_rev))
    prev_oid = None
    prev_state = None
    for idx, oid in enumerate(chain):
        st = read_commit_state(store, oid, config)
        validate_state(st, config, actors, verify_sigs=True)
        if idx == 0:
            validate_genesis_state(st, config)
        else:
            validate_transition(prev_oid, prev_state, st, config, actors)
        prev_oid = oid
        prev_state = st
    return chain, prev_state


def verify_live_chain(
    store,
    ref,
    expected_head,
    genesis,
    config,
    actors,
    *,
    hwm_path=None,
    update_hwm=False,
    create_hwm=False,
    workspace_dir=None,
):
    check_live_ref(ref)
    current = ref_head(store, ref)
    need(current == expected_head and current != ZERO, "STALE_AUTHORITY")
    chain, prev_state = _replay_chain_from_oid(store, current, genesis, config, actors)
    need(ref_head(store, ref) == current, "AUTHORITY_READBACK_UNKNOWN")
    check_and_advance_hwm(
        hwm_path,
        config["root_id"],
        ref,
        chain,
        prev_state,
        update=update_hwm,
        create_ok=create_hwm,
        require_hwm=config["policy"]["require_hwm"],
        expected_hwm_path_sha=config.get("hwm_path_sha256"),
        workspace_dir=workspace_dir,
    )
    return prev_state


def cas_update_live(store, ref, expected_old, successor, **effect_context):
    check_live_ref(ref)
    ident(expected_old)
    ident(successor)
    store.verify(successor)
    need(store.parent(successor) == expected_old, "NONFASTFORWARD_OR_WRONG_PARENT")
    txn = ("start\nupdate " + ref + " " + successor + " " + expected_old + "\nprepare\ncommit\n").encode("ascii")
    try:
        q = store._git("update-ref", "--stdin", raw=txn, check=False)
    except Exception:
        raise EffectUnknown("EFFECT_UNKNOWN_LOCAL_UPDATE_EXCEPTION", successor=successor, **effect_context)
    try:
        observed = ref_head(store, ref)
    except Exception as exc:
        raise EffectUnknown(
            "EFFECT_UNKNOWN_LOCAL_READBACK",
            successor=successor,
            detail=str(exc) if isinstance(exc, Hold) else type(exc).__name__,
            **effect_context,
        )
    if q.returncode != 0:
        if observed != expected_old:
            raise EffectUnknown("EFFECT_UNKNOWN_LOCAL_RACE", successor=successor, observed_head=observed, **effect_context)
        raise Hold("CAS_STALE_OR_FAILED")
    if observed != successor:
        raise EffectUnknown("EFFECT_UNKNOWN_LOCAL_READBACK", successor=successor, observed_head=observed, **effect_context)
    return successor


def post_commit_readback(store, ref, successor, genesis, config, actors, expected_state, *, hwm_path=None, workspace_dir=None, **effect_context):
    """Row 8a: any race, timeout, or verification failure AFTER ref update raises EffectUnknown with full context."""
    try:
        rb = verify_live_chain(
            store,
            ref,
            successor,
            genesis,
            config,
            actors,
            hwm_path=hwm_path,
            update_hwm=True,
            create_hwm=False,
            workspace_dir=workspace_dir,
        )
        need(rb == expected_state, "POST_COMMIT_STATE_MISMATCH")
        return rb
    except Exception as exc:
        raise EffectUnknown(
            "EFFECT_UNKNOWN_POST_COMMIT_READBACK",
            successor=successor,
            detail=str(exc) if isinstance(exc, Hold) else type(exc).__name__,
            **effect_context,
        )


def exact_remote_ref(store, remote, ref):
    """Finding #8 & #9: pass `--` before remote and compare exact ref column (no suffix matching)."""
    validate_remote(remote)
    check_live_ref(ref)
    ls = store._git("ls-remote", "--refs", "--", remote, ref, check=False)
    need(ls.returncode == 0, "REMOTE_UNREACHABLE")
    matched = []
    for ln in ls.stdout.decode("ascii").splitlines():
        if not ln.strip():
            continue
        parts = ln.split("\t")
        if len(parts) == 2 and parts[1] == ref:
            matched.append(ident(parts[0]))
    need(len(matched) <= 1, "REMOTE_AMBIGUOUS_REF")
    return ZERO if not matched else matched[0]


def _fetch_remote_objects(store, remote, ref):
    """Read-only fetch of remote ref objects into FETCH_HEAD with hooks disabled, fetch/transfer fsck on, and gc/maintenance disabled."""
    validate_remote(remote)
    check_live_ref(ref)
    f = store._raw(
        [
            store.git,
            "--git-dir=" + str(store.repo),
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "transfer.fsckObjects=true",
            "-c",
            "fetch.fsckObjects=true",
            "-c",
            "gc.auto=0",
            "-c",
            "maintenance.auto=false",
            "fetch",
            "--no-tags",
            "--",
            remote,
            ref,
        ],
        check=False,
    )
    return f.returncode == 0


def _push_cas_remote(store, remote, ref, expected_remote_head, local_head, **effect_context):
    lease = f"--force-with-lease={ref}:{expected_remote_head}"
    try:
        push = store._git("push", "--atomic", lease, "--", remote, f"{local_head}:{ref}", check=False)
    except Exception as exc:
        raise EffectUnknown(
            "EFFECT_UNKNOWN_REMOTE_PUSH_EXCEPTION",
            remote_landed="UNKNOWN",
            successor=local_head,
            remote=remote,
            detail=type(exc).__name__,
            **effect_context,
        )
    if push.returncode != 0:
        raise EffectUnknown(
            "EFFECT_UNKNOWN_REMOTE_PUSH",
            remote_landed="UNKNOWN",
            successor=local_head,
            remote=remote,
            **effect_context,
        )

    try:
        post_remote = exact_remote_ref(store, remote, ref)
    except Exception as exc:
        raise EffectUnknown(
            "EFFECT_UNKNOWN_REMOTE_READBACK",
            remote_landed="UNKNOWN",
            successor=local_head,
            remote=remote,
            detail=type(exc).__name__,
            **effect_context,
        )
    if post_remote != local_head:
        raise EffectUnknown(
            "EFFECT_UNKNOWN_REMOTE_READBACK",
            remote_landed="UNKNOWN",
            successor=local_head,
            observed_remote=post_remote,
            remote=remote,
            **effect_context,
        )


def _precheck_remote_if_enforced(store, config, ref, expected_head, force_remote=False):
    enforce = bool(force_remote or config["policy"]["require_remote_cas_before_admit"])
    if not enforce:
        return False, None
    pinned_remote = config.get("pinned_remote")
    need(pinned_remote is not None, "REMOTE_UNPINNED")
    observed_remote = exact_remote_ref(store, pinned_remote, ref)
    need(observed_remote == expected_head, "REMOTE_CAS_PRECHECK_STALE")
    return True, pinned_remote


def _commit_successor(
    store,
    ref,
    expected_head,
    succ,
    genesis,
    config,
    actors,
    nxt,
    *,
    enforce_remote=False,
    pinned_remote=None,
    hwm_path=None,
    workspace_dir=None,
    **effect_context,
):
    """R11 MUST_FIX #2, R12 MUST_FIX #1 & R14 3a OPTIONAL: validate_transition BEFORE push, win atomic remote push BEFORE moving local ref, and convert ANY post-push local failure into EffectUnknown(remote_landed=True)."""
    prev_state = read_commit_state(store, expected_head, config)
    validate_transition(expected_head, prev_state, nxt, config, actors)
    if enforce_remote:
        need(pinned_remote is not None, "REMOTE_UNPINNED")
        _push_cas_remote(store, pinned_remote, ref, expected_head, succ, **effect_context)
        try:
            cas_update_live(store, ref, expected_head, succ, remote_landed=True, remote=pinned_remote, **effect_context)
            post_commit_readback(
                store, ref, succ, genesis, config, actors, nxt,
                hwm_path=hwm_path, workspace_dir=workspace_dir,
                remote_landed=True, remote=pinned_remote, **effect_context,
            )
        except Exception as exc:
            inner_cause = exc.details.get("detail") if isinstance(exc, EffectUnknown) else None
            extra = dict(effect_context)
            if inner_cause is not None:
                extra["cause"] = inner_cause
            raise EffectUnknown(
                "EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH",
                remote_landed=True,
                remote=pinned_remote,
                successor=succ,
                detail=str(exc) if isinstance(exc, (Hold, EffectUnknown)) else type(exc).__name__,
                **extra,
            )
    else:
        cas_update_live(store, ref, expected_head, succ, **effect_context)
        post_commit_readback(store, ref, succ, genesis, config, actors, nxt, hwm_path=hwm_path, workspace_dir=workspace_dir, **effect_context)


def build_store_config(
    root_id,
    owner_pub_key,
    inventory_sha,
    archive_sha,
    budget_cap,
    actors,
    *,
    pinned_remote=None,
    initial_key_status=None,
    distinct_owner_reviewer_host_role=True,
    distinct_hold_verifier_host_role=True,
    require_remote_cas_before_admit=True,
    require_hwm=True,
    hwm_path_sha256=None,
):
    if initial_key_status is None:
        ks = {aid: {"status": "ACTIVE", "not_after_epoch": None} for aid in sorted(actors)}
    else:
        ks = copy.deepcopy(initial_key_status)
    validate_key_status_map(ks, actors)
    require_active_key(ks, 1, "owner-signer", is_owner=True)

    policy = {
        "post_rollback_receipts": "FORBIDDEN_TERMINAL_ROLLBACK",
        "hold_blocks_queue_reload": True,
        "settlement_binding": "STRICT_SERIAL_HEAD_BOUND",
        "distinct_owner_reviewer_host_role": bool(distinct_owner_reviewer_host_role),
        "distinct_hold_verifier_host_role": bool(distinct_hold_verifier_host_role),
        "hold_release_requires_distinct_verifier": True,
        "require_remote_cas_before_admit": bool(require_remote_cas_before_admit),
        "require_hwm": bool(require_hwm),
    }
    validate_policy(policy, actors)
    if require_remote_cas_before_admit:
        need(pinned_remote is not None, "REMOTE_UNPINNED")
    if require_hwm:
        need(pin(hwm_path_sha256), "HWM_PATH_PIN_REQUIRED")

    return {
        "schema": CONFIG_SCHEMA,
        "mode": MODE,
        "root_id": root_id,
        "ref": LIVE_REF,
        "coordinator_public_key": owner_pub_key,
        "inventory_sha256": inventory_sha,
        "archive_disposition_sha256": archive_sha,
        "budget_cap": budget_cap,
        "pinned_remote": validate_remote(pinned_remote) if pinned_remote is not None else None,
        "hwm_path_sha256": hwm_path_sha256,
        "initial_key_status": ks,
        "policy": policy,
    }


def open_workspace(workspace_dir, identity_sha, expected_root, signer_key=None, guard_path=None):
    d = P(workspace_dir).absolute()
    private_dir(d)
    need(d.name.startswith("PW-R5-LIVE-AUTHORITY-"), "NOT_LIVE_WORKSPACE")
    m = canonical_file(str(d / "identity.json"), identity_sha)
    need(m.get("schema") == IDENTITY_SCHEMA and m.get("mode") == MODE, "INVALID_LIVE_IDENTITY")
    need(pin(m.get("root_id")) and m["root_id"] != FROZEN_ROOT, "FENCED_STALE_ROOT")
    run_root_guard(m["root_id"], expected_root, guard_path)
    check_live_ref(m.get("ref"))
    inv = canonical_file(str(d / "inventory.json"), m["inventory_sha256"])
    actors = validate_inventory(inv)
    config = canonical_file(str(d / "config.json"), m["config_sha256"])
    need(config.get("schema") == CONFIG_SCHEMA, "CONFIG_SCHEMA_MISMATCH")
    need(config["root_id"] == m["root_id"] and config["ref"] == m["ref"], "IDENTITY_CONFIG_MISMATCH")
    need(config["coordinator_public_key"] == actors["owner-signer"]["public_key"], "OWNER_PIN_MISMATCH")
    validate_policy(config["policy"], actors)
    if signer_key is not None:
        kp = P(signer_key).absolute()
        private_file(kp)
        key_arg = str(kp)
    else:
        key_arg = None
    store = SignedGitStore(d / "store", config, key_arg, genesis=m["genesis"])
    return d, m, inv, actors, config, store


def cmd_init_authority(
    parent_dir,
    inventory_path,
    inventory_sha,
    signer_key_path,
    archive_sha,
    budget_cap,
    ref=LIVE_REF,
    root_id=None,
    pinned_remote=None,
    initial_key_status=None,
    distinct_owner_reviewer_host_role=True,
    distinct_hold_verifier_host_role=True,
    require_remote_cas_before_admit=True,
    require_hwm=True,
    hwm_path=None,
    guard_path=None,
):
    check_live_ref(ref)
    need(pin(archive_sha), "ARCHIVE_SHA_PIN")
    need(type(budget_cap) is int and 1 <= budget_cap <= 6, "BUDGET_CAP_BOUND")
    if pinned_remote is not None:
        validate_remote(pinned_remote)
    parent = P(parent_dir).absolute()
    private_dir(parent)
    hwm_path_sha = None
    if require_hwm:
        need(hwm_path is not None, "HWM_REQUIRED")
    if hwm_path is not None:
        hp = _validate_hwm_path(hwm_path, forbidden_parent=parent)
        need(not hp.exists(), "HWM_ALREADY_EXISTS")
        _check_hwm_link_supported(hp.parent)
        if require_hwm:
            hwm_path_sha = sha(str(hp).encode("utf-8"))

    inv = canonical_file(inventory_path, inventory_sha)
    actors = validate_inventory(inv)
    kp = P(signer_key_path).absolute()
    private_file(kp)

    rid = root_id if root_id is not None else sha(secrets.token_bytes(32))
    run_root_guard(rid, rid, guard_path)

    owner_pub = actors["owner-signer"]["public_key"]
    config = build_store_config(
        rid,
        owner_pub,
        inventory_sha,
        archive_sha,
        budget_cap,
        actors,
        pinned_remote=pinned_remote,
        initial_key_status=initial_key_status,
        distinct_owner_reviewer_host_role=distinct_owner_reviewer_host_role,
        distinct_hold_verifier_host_role=distinct_hold_verifier_host_role,
        require_remote_cas_before_admit=require_remote_cas_before_admit,
        require_hwm=require_hwm,
        hwm_path_sha256=hwm_path_sha,
    )
    config_sha = sha(wire(config))

    d = P(tempfile.mkdtemp(prefix="PW-R5-LIVE-AUTHORITY-", dir=parent))
    private_dir(d)
    cas_attempted = False
    genesis = None
    try:
        store = SignedGitStore(d / "store", config, str(kp), create=True)
        initial_state = {
            "schema": STATE_SCHEMA,
            "mode": MODE,
            "root_id": rid,
            "ref": ref,
            "archive_disposition_sha256": archive_sha,
            "inventory_sha256": inventory_sha,
            "config": config,
            "epoch": 1,
            "key_status": copy.deepcopy(config["initial_key_status"]),
            "status": "ACTIVE",
            "rollback_reason": None,
            "budget_cap": budget_cap,
            "counters": {"admitted": 0, "charged": 0, "settled": 0, "held": 0, "rolled_back": 0},
            "queue": [],
            "occurrences": {},
        }
        validate_state(initial_state, config, actors)
        genesis = store.prepare(ZERO, initial_state, "R5_DEV_ONLY live authority genesis")

        # Row 26: write and fsync all identity/config files BEFORE updating the live ref.
        identity = {
            "schema": IDENTITY_SCHEMA,
            "mode": MODE,
            "root_id": rid,
            "ref": ref,
            "genesis": genesis,
            "config_sha256": config_sha,
            "inventory_sha256": inventory_sha,
            "archive_disposition_sha256": archive_sha,
            "pinned_remote": config["pinned_remote"],
            "owner_public_key_sha256": actors["owner-signer"]["public_key_sha256"],
            "old_frozen_root": FROZEN_ROOT,
            "old_frozen_ref": FROZEN_REF,
        }
        put_exclusive(d / "inventory.json", inv)
        put_exclusive(d / "config.json", config)
        put_exclusive(d / "identity.json", identity)

        cas_attempted = True
        try:
            cas_update_live(store, ref, ZERO, genesis, workspace=str(d))
            store.genesis = genesis
            readback = verify_live_chain(
                store,
                ref,
                genesis,
                genesis,
                config,
                actors,
                hwm_path=hwm_path,
                update_hwm=True,
                create_hwm=True,
                workspace_dir=d,
            )
            need(readback == initial_state, "GENESIS_READBACK_MISMATCH")
        except Exception as exc:
            raise EffectUnknown(
                "EFFECT_UNKNOWN_INIT_POST_COMMIT",
                workspace=str(d),
                successor=genesis,
                detail=str(exc) if isinstance(exc, (Hold, EffectUnknown)) else type(exc).__name__,
            )
    except Exception:
        if not cas_attempted:
            shutil.rmtree(d, ignore_errors=True)
        raise

    return {
        "status": "LIVE_AUTHORITY_INITIALIZED",
        "workspace": str(d),
        "root_id": rid,
        "ref": ref,
        "genesis": genesis,
        "head": genesis,
        "identity_sha256": sha(wire(identity)),
        "pinned_remote": config["pinned_remote"],
        "owner_public_key_sha256": actors["owner-signer"]["public_key_sha256"],
        "budget_cap": budget_cap,
        "policy": config["policy"],
        "next_step": "PUBLISH_GENESIS_WITH_PUBLISH_CAS" if config["policy"]["require_remote_cas_before_admit"] else "READY_LOCAL",
        "counters": initial_state["counters"],
    }


def cmd_status(workspace_dir, identity_sha, expected_root, expected_head, *, hwm_path=None, guard_path=None):
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=False, workspace_dir=d)
    return {
        "status": "LIVE_READBACK",
        "authority_status": state["status"],
        "rollback_reason": state["rollback_reason"],
        "root_id": state["root_id"],
        "ref": state["ref"],
        "head": expected_head,
        "epoch": state["epoch"],
        "key_status": state["key_status"],
        "budget_cap": state["budget_cap"],
        "policy": config["policy"],
        "counters": state["counters"],
        "queue": state["queue"],
        "occurrence_count": len(state["occurrences"]),
    }


def cmd_reload_queue(workspace_dir, identity_sha, expected_root, signer_key_path, expected_head, tasks, *, hwm_path=None, guard_path=None):
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)
    remaining = state["budget_cap"] - state["counters"]["charged"]
    need(remaining > 0, "BUDGET_EXHAUSTED")
    need(all(q["state"] in TERMINAL_SETTLED for q in state["queue"]), "QUEUE_ALREADY_LOADED")
    need(type(tasks) is list and 1 <= len(tasks) <= remaining, "QUEUE_BOUND")
    need(all(type(t) is str and TASK_RE.fullmatch(t) is not None for t in tasks), "QUEUE_TASK_FORMAT")
    need(len(set(tasks)) == len(tasks), "QUEUE_DUPLICATE_TASK")
    existing_tasks = {q["task_id"] for q in state["queue"]}
    need(not existing_tasks.intersection(tasks), "QUEUE_DUPLICATE_TASK")

    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head)
    nxt = copy.deepcopy(state)
    nxt["queue"].extend({"task_id": t, "state": "QUEUED_UNCHARGED", "occurrence_id": None} for t in tasks)
    validate_state(nxt, config, actors, verify_sigs=False)
    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY reload-queue")
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
    )
    return {
        "status": "QUEUE_RELOADED",
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "remote_cas_verified": enforce_remote,
        "counters": nxt["counters"],
        "queue": nxt["queue"],
    }


def cmd_revoke_key(
    workspace_dir,
    identity_sha,
    expected_root,
    signer_key_path,
    expected_head,
    target_actor,
    new_status,
    *,
    advance_epoch=0,
    hwm_path=None,
    guard_path=None,
):
    """Row 13: append-only monotonic key revocation/compromise/expiry; blocks owner deactivation while active work exists."""
    need(new_status in ("REVOKED", "COMPROMISED", "EXPIRED"), "INVALID_REVOCATION_STATUS")
    need(type(advance_epoch) is int and 0 <= advance_epoch <= 1000, "EPOCH_ADVANCE_INVALID")
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)
    need(target_actor in actors, "UNKNOWN_ACTOR")
    need(state["key_status"][target_actor]["status"] == "ACTIVE", "KEY_ALREADY_INACTIVE")
    nxt = copy.deepcopy(state)
    nxt["key_status"][target_actor]["status"] = new_status
    nxt["epoch"] = state["epoch"] + advance_epoch
    if not is_key_active(nxt["key_status"], nxt["epoch"], "owner-signer"):
        need(all(q["state"] in TERMINAL_SETTLED for q in nxt["queue"]), "ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION")
    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head)
    validate_state(nxt, config, actors, verify_sigs=False)
    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY key-status " + target_actor + " " + new_status)
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
    )
    active_rev_roles = {
        info["host_role"]
        for a, info in actors.items()
        if a != "owner-signer" and is_key_active(nxt["key_status"], nxt["epoch"], a)
    }
    all_rev_roles = {info["host_role"] for a, info in actors.items() if a != "owner-signer"}
    roster_warning = None
    if config["policy"]["distinct_hold_verifier_host_role"] and len(active_rev_roles) < len(all_rev_roles):
        roster_warning = "REVIEWER_HOST_ROLE_DEPLETED_USE_ROLLBACK_IF_HOLD_CANNOT_BE_RELEASED"
    out = {
        "status": "KEY_STATUS_UPDATED",
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "target_actor": target_actor,
        "new_status": new_status,
        "epoch": nxt["epoch"],
        "remote_cas_verified": enforce_remote,
        "key_status": nxt["key_status"],
    }
    if roster_warning is not None:
        out["roster_warning"] = roster_warning
    return out


def cmd_advance_epoch(
    workspace_dir,
    identity_sha,
    expected_root,
    signer_key_path,
    expected_head,
    new_epoch,
    *,
    hwm_path=None,
    guard_path=None,
):
    """Row 13: manual deterministic epoch advance for key expiry; blocks expiring owner-signer while work is active."""
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)
    need(type(new_epoch) is int and state["epoch"] < new_epoch <= MAX_EPOCH, "EPOCH_ADVANCE_INVALID")
    owner_exp = state["key_status"]["owner-signer"]["not_after_epoch"]
    if owner_exp is not None and new_epoch > owner_exp:
        need(all(q["state"] in TERMINAL_SETTLED for q in state["queue"]), "ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION")

    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head)
    nxt = copy.deepcopy(state)
    nxt["epoch"] = new_epoch
    validate_state(nxt, config, actors, verify_sigs=False)
    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY advance-epoch " + str(new_epoch))
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
    )
    return {
        "status": "EPOCH_ADVANCED",
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "epoch": nxt["epoch"],
        "remote_cas_verified": enforce_remote,
    }


def cmd_hold_revoked(
    workspace_dir,
    identity_sha,
    expected_root,
    signer_key_path,
    expected_head,
    occurrence_id,
    reason_code="REVIEWER_KEY_INACTIVE",
    *,
    hwm_path=None,
    guard_path=None,
):
    """Row 13 stuck-work escape hatch: move an in-flight occurrence whose reviewer became inactive/expired to HOLD_REVOKED with signed reason."""
    need(type(reason_code) is str and REASON_RE.fullmatch(reason_code) is not None, "HOLD_REASON_FORMAT")
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)
    need(pin(occurrence_id) and occurrence_id in state["occurrences"], "UNKNOWN_OCCURRENCE")
    slot = state["occurrences"][occurrence_id]
    need(slot["state"] == "CHARGED_IN_FLIGHT", "OCCURRENCE_NOT_IN_FLIGHT")
    grant = slot["grant"]
    need(not is_key_active(state["key_status"], state["epoch"], grant["actor"]), "REVIEWER_STILL_ACTIVE_FOR_HOLD_REVOKED")

    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head)
    nxt = copy.deepcopy(state)
    nxt["occurrences"][occurrence_id]["state"] = "HOLD_REVOKED"
    for q in nxt["queue"]:
        if q["task_id"] == grant["task_id"]:
            q["state"] = "HOLD_REVOKED"
    nxt["counters"]["held"] += 1
    validate_state(nxt, config, actors, verify_sigs=False)
    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY hold-revoked " + grant["task_id"] + " " + reason_code)
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
        occurrence_id=occurrence_id, grant=grant,
    )
    return {
        "status": "HOLD_REVOKED",
        "reason_code": reason_code,
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "occurrence_id": occurrence_id,
        "remote_cas_verified": enforce_remote,
        "counters": nxt["counters"],
    }


def cmd_admit_charge(
    workspace_dir,
    identity_sha,
    expected_root,
    signer_key_path,
    expected_head,
    task_id,
    reviewer_actor,
    packet_sha,
    scope_sha,
    nonce=None,
    *,
    require_remote_cas=False,
    hwm_path=None,
    guard_path=None,
):
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)
    need(reviewer_actor != "owner-signer", "SELF_REVIEW_FORBIDDEN")
    need(reviewer_actor in actors, "UNKNOWN_REVIEWER")
    require_active_key(state["key_status"], state["epoch"], reviewer_actor)
    need(pin(packet_sha) and pin(scope_sha), "ADMISSION_PIN")
    need(state["counters"]["charged"] < state["budget_cap"], "BUDGET_EXHAUSTED")

    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head, force_remote=require_remote_cas)

    nxt = copy.deepcopy(state)
    matches = [q for q in nxt["queue"] if q["task_id"] == task_id]
    need(len(matches) == 1 and matches[0]["state"] == "QUEUED_UNCHARGED", "TASK_NOT_ELIGIBLE")

    use_nonce = nonce if nonce is not None else sha(secrets.token_bytes(32))
    need(pin(use_nonce), "NONCE_PIN")
    grant = {
        "schema": GRANT_SCHEMA,
        "mode": MODE,
        "root_id": m["root_id"],
        "ref": m["ref"],
        "task_id": task_id,
        "actor": reviewer_actor,
        "reviewer_public_key_sha256": actors[reviewer_actor]["public_key_sha256"],
        "packet_sha": packet_sha,
        "scope_sha": scope_sha,
        "issuing_parent": expected_head,
        "nonce": use_nonce,
    }
    oid = sha(wire(grant))
    need(oid not in nxt["occurrences"], "OCCURRENCE_REPLAY")
    nxt["occurrences"][oid] = {"grant": grant, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}
    matches[0]["state"] = "CHARGED_IN_FLIGHT"
    matches[0]["occurrence_id"] = oid
    nxt["counters"]["admitted"] += 1
    nxt["counters"]["charged"] += 1
    validate_state(nxt, config, actors, verify_sigs=False)

    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY admit-charge " + task_id)
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
        occurrence_id=oid, grant=grant,
    )
    return {
        "status": "ADMITTED_AND_CHARGED",
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "occurrence_id": oid,
        "grant": grant,
        "remote_cas_verified": enforce_remote,
        "counters": nxt["counters"],
    }


def cmd_settle(
    workspace_dir,
    identity_sha,
    expected_root,
    signer_key_path,
    expected_head,
    receipt_path,
    receipt_sha,
    sig_path,
    *,
    hwm_path=None,
    guard_path=None,
):
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)

    obs = canonical_file(receipt_path, receipt_sha)
    oid = obs.get("occurrence_id")
    need(pin(oid) and oid in state["occurrences"], "UNKNOWN_OCCURRENCE")
    slot = state["occurrences"][oid]
    grant = slot["grant"]

    allow_distinct = slot["state"] in (*HOLD_STATES, *TERMINAL_SETTLED)
    validate_receipt_fields(obs, grant, m["root_id"], oid, actors, allow_distinct_verifier=allow_distinct)

    sp = P(sig_path).absolute()
    need(sp == sp.resolve(strict=True) and sp.is_file() and not sp.is_symlink(), "SIG_PATH")
    need(0 < sp.stat().st_size <= MAX_SIG_BYTES, "SIGNATURE_BOUND")
    sig_bytes = sp.read_bytes()
    verify_sshsig_receipt(obs, sig_bytes, obs["actor"], actors[obs["actor"]]["public_key"])
    sig_text = sig_bytes.decode("ascii")

    if slot["settlement"] == obs and slot["settlement_sig"] == sig_text:
        return {
            "status": "DUPLICATE_IDEMPOTENT",
            "root_id": m["root_id"],
            "ref": m["ref"],
            "head": expected_head,
            "occurrence_id": oid,
            "counters": state["counters"],
        }

    validate_receipt_fields(obs, grant, m["root_id"], oid, actors, allow_distinct_verifier=allow_distinct, expected_target_head=expected_head)
    require_active_key(state["key_status"], state["epoch"], obs["actor"])

    if slot["state"] in HOLD_STATES:
        validate_hold_release_receipt(obs, grant, actors, config["policy"])
    else:
        need(slot["state"] == "CHARGED_IN_FLIGHT", "OCCURRENCE_ALREADY_SETTLED")
        need(obs["actor"] == grant["actor"], "RECEIPT_GRANT_BINDING")

    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head)

    nxt = copy.deepcopy(state)
    new_slot_state = "HOLD_UNKNOWN" if obs["verdict"] == "HOLD_UNKNOWN" else ("SETTLED_" + obs["verdict"])
    was_held = slot["state"] in HOLD_STATES
    nxt["occurrences"][oid]["state"] = new_slot_state
    nxt["occurrences"][oid]["settlement"] = obs
    nxt["occurrences"][oid]["settlement_sig"] = sig_text
    for q in nxt["queue"]:
        if q["task_id"] == grant["task_id"]:
            q["state"] = new_slot_state
    if was_held:
        nxt["counters"]["held"] -= 1
        nxt["counters"]["settled"] += 1
    elif obs["verdict"] == "HOLD_UNKNOWN":
        nxt["counters"]["held"] += 1
    else:
        nxt["counters"]["settled"] += 1
    validate_state(nxt, config, actors, verify_sigs=True)

    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY settle " + grant["task_id"] + " " + obs["verdict"])
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
        occurrence_id=oid, grant=grant,
    )
    return {
        "status": new_slot_state,
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "occurrence_id": oid,
        "verifier_actor": obs["actor"],
        "remote_cas_verified": enforce_remote,
        "counters": nxt["counters"],
    }


def cmd_rollback(workspace_dir, identity_sha, expected_root, signer_key_path, expected_head, reason_code="OWNER_ROLLBACK", *, hwm_path=None, guard_path=None):
    need(type(reason_code) is str and REASON_RE.fullmatch(reason_code) is not None, "ROLLBACK_REASON_FORMAT")
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    state = verify_live_chain(store, m["ref"], ident(expected_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    need(state["status"] == "ACTIVE", "AUTHORITY_NOT_ACTIVE")
    require_active_key(state["key_status"], state["epoch"], "owner-signer", is_owner=True)

    enforce_remote, pinned_remote = _precheck_remote_if_enforced(store, config, m["ref"], expected_head)
    nxt = copy.deepcopy(state)
    nxt["status"] = "ROLLED_BACK"
    nxt["rollback_reason"] = reason_code
    for q in nxt["queue"]:
        if q["state"] in ("QUEUED_UNCHARGED", "CHARGED_IN_FLIGHT"):
            q["state"] = "HELD_ROLLBACK"
    newly_held = 0
    for slot in nxt["occurrences"].values():
        if slot["state"] == "CHARGED_IN_FLIGHT":
            slot["state"] = "HELD_ROLLBACK"
            newly_held += 1
    nxt["counters"]["held"] += newly_held
    nxt["counters"]["rolled_back"] += 1
    validate_state(nxt, config, actors, verify_sigs=False)

    succ = store.prepare(expected_head, nxt, "R5_DEV_ONLY append-only rollback " + reason_code)
    _commit_successor(
        store, m["ref"], expected_head, succ, m["genesis"], config, actors, nxt,
        enforce_remote=enforce_remote, pinned_remote=pinned_remote, hwm_path=hwm_path, workspace_dir=d,
    )
    return {
        "status": "ROLLED_BACK",
        "rollback_reason": reason_code,
        "root_id": m["root_id"],
        "ref": m["ref"],
        "head": succ,
        "remote_cas_verified": enforce_remote,
        "counters": nxt["counters"],
        "queue": nxt["queue"],
    }


def cmd_adopt_remote(
    workspace_dir,
    identity_sha,
    expected_root,
    expected_local_head,
    *,
    hwm_path=None,
    guard_path=None,
):
    """Row 10 recovery: replay local chain without HWM pre-abort, fetch pinned remote ref, verify ancestry and full remote chain, check HWM against remote chain, then advance local ref & HWM."""
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, guard_path=guard_path)
    ref = m["ref"]
    expected_local_head = ident(expected_local_head)
    current = ref_head(store, ref)
    need(current == expected_local_head, "STALE_AUTHORITY")
    local_chain, local_state = _replay_chain_from_oid(store, current, m["genesis"], config, actors)

    remote = config.get("pinned_remote")
    need(remote is not None, "REMOTE_UNPINNED")

    remote_head = exact_remote_ref(store, remote, ref)
    need(remote_head != ZERO, "REMOTE_UNINITIALIZED")
    if remote_head == expected_local_head:
        # Local already matches remote; enforce HWM check on local chain before reporting up-to-date.
        check_and_advance_hwm(
            hwm_path,
            config["root_id"],
            ref,
            local_chain,
            local_state,
            update=True,
            create_ok=False,
            require_hwm=config["policy"]["require_hwm"],
            expected_hwm_path_sha=config.get("hwm_path_sha256"),
            workspace_dir=d,
        )
        return {
            "status": "ALREADY_UP_TO_DATE",
            "root_id": m["root_id"],
            "ref": ref,
            "remote": remote,
            "head": expected_local_head,
            "counters": local_state["counters"],
        }

    need(_fetch_remote_objects(store, remote, ref), "REMOTE_FETCH_FAILED")
    anc = store._git("merge-base", "--is-ancestor", expected_local_head, remote_head, check=False)
    need(anc.returncode == 0, "NON_FAST_FORWARD_REJECTED")

    chain, remote_state = _replay_chain_from_oid(store, remote_head, m["genesis"], config, actors)
    # Pre-check HWM against the verified incoming remote chain (allows HWM-ahead catch-up when remote contains the marked commit).
    check_and_advance_hwm(
        hwm_path,
        config["root_id"],
        ref,
        chain,
        remote_state,
        update=False,
        create_ok=False,
        require_hwm=config["policy"]["require_hwm"],
        expected_hwm_path_sha=config.get("hwm_path_sha256"),
        workspace_dir=d,
    )

    # Atomic CAS update from expected_local_head -> remote_head (handles multi-commit fast-forward)
    txn = ("start\nupdate " + ref + " " + remote_head + " " + expected_local_head + "\nprepare\ncommit\n").encode("ascii")
    try:
        q = store._git("update-ref", "--stdin", raw=txn, check=False)
    except Exception:
        raise EffectUnknown("EFFECT_UNKNOWN_LOCAL_UPDATE_EXCEPTION", successor=remote_head, remote=remote, remote_landed=True)
    try:
        observed = ref_head(store, ref)
    except Exception as exc:
        raise EffectUnknown("EFFECT_UNKNOWN_LOCAL_READBACK", successor=remote_head, remote=remote, remote_landed=True, detail=type(exc).__name__)
    if q.returncode != 0 or observed != remote_head:
        raise EffectUnknown("EFFECT_UNKNOWN_LOCAL_RACE", successor=remote_head, observed_head=observed, remote=remote, remote_landed=True)

    post_commit_readback(
        store, ref, remote_head, m["genesis"], config, actors, remote_state,
        hwm_path=hwm_path, workspace_dir=d, remote=remote, remote_landed=True,
    )
    return {
        "status": "ADOPTED_REMOTE_HEAD",
        "root_id": m["root_id"],
        "ref": ref,
        "remote": remote,
        "previous_local_head": expected_local_head,
        "head": remote_head,
        "counters": remote_state["counters"],
        "queue": remote_state["queue"],
    }


def cmd_restore_hwm(
    workspace_dir,
    identity_sha,
    expected_root,
    signer_key_path,
    expected_head,
    *,
    hwm_path=None,
    accept_unverified_head=False,
    guard_path=None,
):
    """Row 10 recovery: recreate a lost HWM file at its signed pinned path after authenticating owner-signer and verifying the head against the pinned remote (handling level, local-behind-remote, local-ahead-of-remote, and explicit unverified local-only waivers)."""
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, signer_key_path, guard_path=guard_path)
    need(config["policy"]["require_hwm"], "HWM_POLICY_NOT_ENABLED")
    need(hwm_path is not None, "HWM_REQUIRED")
    hp = _validate_hwm_path(hwm_path, workspace_dir=d)
    need(sha(str(hp).encode("utf-8")) == config.get("hwm_path_sha256"), "HWM_PATH_PIN_MISMATCH")
    need(not hp.exists(), "HWM_ALREADY_EXISTS")
    _check_hwm_link_supported(hp.parent)

    ref = m["ref"]
    expected_head = ident(expected_head)
    current = ref_head(store, ref)
    need(current == expected_head, "STALE_AUTHORITY")
    local_chain, local_state = _replay_chain_from_oid(store, current, m["genesis"], config, actors)
    require_active_key(local_state["key_status"], local_state["epoch"], "owner-signer", is_owner=True)

    # Authenticate caller's owner-signer private key by signing a throwaway verification probe in memory.
    probe = {"schema": "PW-R5-HWM-RESTORE-PROBE-1", "root_id": m["root_id"], "head": expected_head}
    probe_sig = sign_sshsig_receipt(probe, signer_key_path, namespace="pactweft-r5-hwm-restore")
    verify_sshsig_receipt(probe, probe_sig, "owner-signer", actors["owner-signer"]["public_key"], namespace="pactweft-r5-hwm-restore")

    target_chain = local_chain
    target_state = local_state
    target_head = expected_head
    remote = config.get("pinned_remote")
    strict_remote = bool(config["policy"]["require_remote_cas_before_admit"])
    if remote is None:
        need(not strict_remote, "REMOTE_UNPINNED")
        need(accept_unverified_head, "REMOTE_UNPINNED")
        head_verified_by = "NONE"
    else:
        observed_remote = exact_remote_ref(store, remote, ref)
        if observed_remote == expected_head:
            head_verified_by = "PINNED_REMOTE_IN_SYNC"
        elif observed_remote == ZERO:
            if strict_remote:
                need(len(local_chain) == 1, "REMOTE_REWIND_OR_FORK_DETECTED")
            need(accept_unverified_head, "UNVERIFIED_HEAD_CONFIRMATION_REQUIRED")
            head_verified_by = "NONE"
        else:
            need(_fetch_remote_objects(store, remote, ref), "REMOTE_FETCH_FAILED")
            local_in_remote = _is_ancestor_tri(store, expected_head, observed_remote)
            remote_in_local = _is_ancestor_tri(store, observed_remote, expected_head)
            if local_in_remote is True:
                # Local copy is behind pinned remote (e.g. old backup + lost HWM): replay remote chain and set HWM to remote head so adopt-remote can catch up.
                r_chain, r_state = _replay_chain_from_oid(store, observed_remote, m["genesis"], config, actors)
                require_active_key(r_state["key_status"], r_state["epoch"], "owner-signer", is_owner=True)
                target_chain = r_chain
                target_state = r_state
                target_head = observed_remote
                head_verified_by = "PINNED_REMOTE_AHEAD"
            elif remote_in_local is True:
                need(not strict_remote, "REMOTE_REWIND_OR_FORK_DETECTED")
                need(accept_unverified_head, "UNVERIFIED_HEAD_CONFIRMATION_REQUIRED")
                head_verified_by = "REMOTE_LOWER_BOUND_ONLY"
            else:
                raise Hold("NON_FAST_FORWARD_REJECTED")

    restore_record = {
        "schema": "PW-R5-HWM-RESTORE-RECORD-1",
        "root_id": m["root_id"],
        "ref": ref,
        "head": target_head,
        "local_head": expected_head,
        "head_verified_by": head_verified_by,
        "min_chain_len": len(target_chain),
    }
    restore_sig = sign_sshsig_receipt(restore_record, signer_key_path, namespace="pactweft-r5-hwm-restore")

    rec = check_and_advance_hwm(
        hwm_path,
        config["root_id"],
        ref,
        target_chain,
        target_state,
        update=True,
        create_ok=True,
        require_hwm=True,
        expected_hwm_path_sha=config.get("hwm_path_sha256"),
        workspace_dir=d,
    )
    restore_log_path = hp.parent / (hp.name + ".restore.log.jsonl")
    restore_log_written = False
    if not restore_log_path.is_symlink():
        try:
            log_flags = os.O_CREAT | os.O_APPEND | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0)
            lfd = os.open(str(restore_log_path), log_flags, 0o600)
            try:
                os.chmod(lfd, 0o600)
                line = json.dumps({"record": restore_record, "signature": restore_sig.decode("ascii")}, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n"
                os.write(lfd, line)
                os.fsync(lfd)
                restore_log_written = True
            finally:
                os.close(lfd)
        except OSError:
            restore_log_written = False

    return {
        "status": "HWM_RESTORED",
        "root_id": m["root_id"],
        "ref": ref,
        "head": target_head,
        "local_head": expected_head,
        "head_verified_by": head_verified_by,
        "hwm_path_sha256": config["hwm_path_sha256"],
        "min_chain_len": rec["min_chain_len"],
        "restore_log_written": restore_log_written,
        "counters": target_state["counters"],
    }


def cmd_publish_cas(
    workspace_dir,
    identity_sha,
    expected_root,
    expected_local_head,
    remote_bare_repo,
    expected_remote_head,
    *,
    hwm_path=None,
    guard_path=None,
):
    """Strict fast-forward atomic CAS push to the pinned target Git repository."""
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, guard_path=guard_path)
    verify_live_chain(store, m["ref"], ident(expected_local_head), m["genesis"], config, actors, hwm_path=hwm_path, update_hwm=True, workspace_dir=d)
    ident(expected_remote_head)
    ref = m["ref"]
    check_live_ref(ref)

    remote = validate_remote(str(remote_bare_repo))
    need(config.get("pinned_remote") is not None, "REMOTE_UNPINNED")
    need(remote == config["pinned_remote"], "REMOTE_PIN_MISMATCH")

    observed_remote = exact_remote_ref(store, remote, ref)
    need(observed_remote == expected_remote_head, "REMOTE_CAS_STALE")

    if observed_remote != ZERO:
        anc = store._git("merge-base", "--is-ancestor", observed_remote, expected_local_head, check=False)
        need(anc.returncode == 0, "NON_FAST_FORWARD_REJECTED")

    _push_cas_remote(store, remote, ref, expected_remote_head, expected_local_head)

    return {
        "status": "PUBLISHED_CAS_VERIFIED",
        "root_id": m["root_id"],
        "ref": ref,
        "remote": remote,
        "previous_remote_head": expected_remote_head,
        "published_head": expected_local_head,
    }


def _is_ancestor_tri(store, ancestor_oid, descendant_oid):
    """Row 8b: exit 0 -> True, exit 1 -> False, any other exit/error (e.g. 128 unknown remote object) -> 'UNKNOWN'."""
    try:
        q = store._git("merge-base", "--is-ancestor", ancestor_oid, descendant_oid, check=False)
    except Exception:
        return "UNKNOWN"
    if q.returncode == 0:
        return True
    if q.returncode == 1:
        return False
    return "UNKNOWN"


def cmd_reconcile(
    workspace_dir,
    identity_sha,
    expected_root,
    candidate_successor=None,
    occurrence_id=None,
    check_remote=False,
    *,
    fetch_remote=True,
    hwm_path=None,
    guard_path=None,
):
    """Row 8b & Row 10: offline-safe reconciliation advancing local HWM, verifying remote chains against both replay and HWM, prioritizing REWIND_DETECTED / HWM_MISSING_LOCAL_STATE / HWM_DAMAGED_LOCAL_STATE / HWM_WRITE_FAILED_LOCAL_STATE / REMOTE_PROBLEM (exit 2) ahead of LOCAL_STATE_ONLY (exit 0 for unreachable, UNKNOWN, or unproven failed fetches), and RECONCILED_LIVE_STATE (exit 0)."""
    d, m, _, actors, config, store = open_workspace(workspace_dir, identity_sha, expected_root, guard_path=guard_path)
    head = ref_head(store, m["ref"])
    local_chain, state = _replay_chain_from_oid(store, head, m["genesis"], config, actors)

    local_hwm_status = "UNCHECKED"
    hwm_file_present = False
    if hwm_path is not None or config["policy"]["require_hwm"]:
        try:
            check_and_advance_hwm(
                hwm_path,
                config["root_id"],
                m["ref"],
                local_chain,
                state,
                update=True,
                create_ok=False,
                require_hwm=config["policy"]["require_hwm"],
                expected_hwm_path_sha=config.get("hwm_path_sha256"),
                workspace_dir=d,
            )
            local_hwm_status = "OK"
            hwm_file_present = True
        except (OSError, EffectUnknown):
            local_hwm_status = "HWM_WRITE_FAILED"
            hwm_file_present = False
        except Hold as exc:
            if str(exc) in ("LOCAL_REWIND_DETECTED", "LOCAL_REWIND_OR_FORK_DETECTED"):
                local_hwm_status = str(exc)
                hwm_file_present = True
            elif str(exc) == "HWM_MISSING":
                local_hwm_status = "HWM_MISSING"
                hwm_file_present = False
            elif str(exc) in ("HWM_DAMAGED", "HWM_SCHEMA_OR_ROOT_MISMATCH"):
                local_hwm_status = "HWM_DAMAGED"
                hwm_file_present = False
            else:
                raise

    local_successor_landed = None
    if candidate_successor is not None:
        ident(candidate_successor)
        local_successor_landed = _is_ancestor_tri(store, candidate_successor, head)

    effective_check_remote = bool(check_remote or config["policy"]["require_remote_cas_before_admit"])
    remote_observed_head = None
    remote_successor_landed = None
    remote_ahead = None
    remote_sync_status = None
    remote_verified = None
    remote_error = None
    remote_occ_status = None
    remote_stored_grant = None

    if effective_check_remote:
        remote = config.get("pinned_remote")
        need(remote is not None, "REMOTE_UNPINNED")
        try:
            remote_observed_head = exact_remote_ref(store, remote, m["ref"])
            fetch_ok = True
            if remote_observed_head not in (ZERO, head) and fetch_remote:
                try:
                    fetch_ok = _fetch_remote_objects(store, remote, m["ref"])
                except (OSError, subprocess.TimeoutExpired):
                    fetch_ok = False
                if not fetch_ok:
                    remote_error = "REMOTE_FETCH_FAILED"
        except (Hold, OSError, subprocess.TimeoutExpired, RuntimeError) as exc:
            err_name = str(exc) if isinstance(exc, Hold) else type(exc).__name__
            remote_ahead = "UNKNOWN"
            remote_verified = False
            remote_error = err_name
            if err_name in ("REMOTE_UNREACHABLE", "TimeoutExpired") or isinstance(exc, (OSError, subprocess.TimeoutExpired)):
                remote_sync_status = "UNREACHABLE"
            else:
                remote_sync_status = "REMOTE_INVALID"
            if candidate_successor is not None:
                remote_successor_landed = "UNKNOWN"
        else:
            if remote_observed_head == ZERO:
                remote_ahead = False
                remote_sync_status = "REMOTE_UNINITIALIZED"
                remote_verified = False
            elif remote_observed_head == head:
                remote_ahead = False
                remote_sync_status = "IN_SYNC"
                remote_verified = (local_hwm_status == "OK" or local_hwm_status == "UNCHECKED")
            else:
                local_in_remote = _is_ancestor_tri(store, head, remote_observed_head)
                remote_in_local = _is_ancestor_tri(store, remote_observed_head, head)
                if local_in_remote is True:
                    remote_ahead = True
                    remote_sync_status = "REMOTE_AHEAD"
                elif remote_in_local is True:
                    remote_ahead = False
                    remote_verified = False
                    if config["policy"]["require_remote_cas_before_admit"]:
                        remote_sync_status = "REMOTE_REWIND_OR_FORK_DETECTED"
                    else:
                        remote_sync_status = "LOCAL_AHEAD"
                elif local_in_remote is False and remote_in_local is False:
                    remote_ahead = False
                    remote_sync_status = "DIVERGED"
                    remote_verified = False
                else:
                    remote_ahead = "UNKNOWN"
                    remote_sync_status = "UNKNOWN"
                    remote_verified = False

            if candidate_successor is not None:
                if remote_observed_head == ZERO:
                    remote_successor_landed = False
                elif remote_observed_head == candidate_successor:
                    remote_successor_landed = True
                else:
                    remote_successor_landed = _is_ancestor_tri(store, candidate_successor, remote_observed_head)

            if remote_ahead is True:
                try:
                    r_chain, r_state = _replay_chain_from_oid(store, remote_observed_head, m["genesis"], config, actors)
                    if hwm_file_present and hwm_path is not None:
                        try:
                            check_and_advance_hwm(
                                hwm_path,
                                config["root_id"],
                                m["ref"],
                                r_chain,
                                r_state,
                                update=False,
                                create_ok=False,
                                require_hwm=config["policy"]["require_hwm"],
                                expected_hwm_path_sha=config.get("hwm_path_sha256"),
                                workspace_dir=d,
                            )
                            remote_verified = True
                        except Hold as hexc:
                            remote_verified = False
                            remote_sync_status = "REMOTE_REWIND_OR_FORK_DETECTED"
                            remote_error = str(hexc)
                    elif local_hwm_status in ("HWM_MISSING", "HWM_DAMAGED", "HWM_WRITE_FAILED"):
                        remote_verified = False
                    else:
                        remote_verified = True
                    if occurrence_id is not None:
                        need(pin(occurrence_id), "OCCURRENCE_PIN")
                        if occurrence_id in r_state["occurrences"]:
                            remote_occ_status = r_state["occurrences"][occurrence_id]["state"]
                            remote_stored_grant = r_state["occurrences"][occurrence_id]["grant"]
                        else:
                            remote_occ_status = "ABSENT"
                except Exception as exc:
                    remote_verified = False
                    remote_sync_status = "UNVERIFIED_REMOTE"
                    remote_error = str(exc) if isinstance(exc, Hold) else type(exc).__name__
                    if occurrence_id is not None:
                        need(pin(occurrence_id), "OCCURRENCE_PIN")
                        remote_occ_status = "UNVERIFIED_REMOTE"

    need(ref_head(store, m["ref"]) == head, "CONCURRENT_LOCAL_WRITE_DETECTED")

    occ_status = None
    stored_grant = None
    if occurrence_id is not None:
        need(pin(occurrence_id), "OCCURRENCE_PIN")
        if occurrence_id in state["occurrences"]:
            occ_status = state["occurrences"][occurrence_id]["state"]
            stored_grant = state["occurrences"][occurrence_id]["grant"]
        else:
            occ_status = "ABSENT"

    strict_rem = bool(config["policy"]["require_remote_cas_before_admit"])
    if local_hwm_status in ("LOCAL_REWIND_DETECTED", "LOCAL_REWIND_OR_FORK_DETECTED"):
        top_status = "REWIND_DETECTED"
    elif local_hwm_status == "HWM_MISSING":
        top_status = "HWM_MISSING_LOCAL_STATE"
    elif local_hwm_status == "HWM_DAMAGED":
        top_status = "HWM_DAMAGED_LOCAL_STATE"
    elif local_hwm_status == "HWM_WRITE_FAILED":
        top_status = "HWM_WRITE_FAILED_LOCAL_STATE"
    elif remote_sync_status in ("DIVERGED", "UNVERIFIED_REMOTE", "REMOTE_INVALID", "REMOTE_REWIND_OR_FORK_DETECTED") or (
        remote_sync_status == "REMOTE_UNINITIALIZED" and strict_rem and len(local_chain) > 1
    ):
        top_status = "REMOTE_PROBLEM"
    elif remote_sync_status in ("UNREACHABLE", "UNKNOWN") or remote_error == "REMOTE_FETCH_FAILED":
        top_status = "LOCAL_STATE_ONLY"
    else:
        top_status = "RECONCILED_LIVE_STATE"

    return {
        "status": top_status,
        "root_id": m["root_id"],
        "ref": m["ref"],
        "local_observed_head": head,
        "local_hwm_status": local_hwm_status,
        "local_successor_landed": local_successor_landed,
        "remote_checked": effective_check_remote,
        "remote_observed_head": remote_observed_head,
        "remote_successor_landed": remote_successor_landed,
        "remote_ahead": remote_ahead,
        "remote_sync_status": remote_sync_status,
        "remote_verified": remote_verified,
        "remote_error": remote_error,
        "remote_occurrence_status": remote_occ_status,
        "remote_stored_grant": remote_stored_grant,
        "authority_status": state["status"],
        "occurrence_status": occ_status,
        "stored_grant": stored_grant,
        "counters": state["counters"],
    }
