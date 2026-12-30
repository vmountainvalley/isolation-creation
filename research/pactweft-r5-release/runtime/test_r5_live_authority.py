#!/usr/bin/env python3
"""Isolated TEST_ONLY verification suite for hardened R5 live authority engine (R5.11).

Verifies:
- All 30 active non-redundant checks in validate_transition (41 total: 30 active + 11 redundant),
  matched against an explicit 30-name canonical set, plus 5 direct calls to redundant checks.
- Signed chain attacks for validate_state invariants (SETTLEMENT_VERDICT_MISMATCH, all 11 receipt
  and grant bindings including receipt.schema and grant.ref, config bindings, rollback reason,
  UNSETTLED_HAS_RECEIPT, QUEUE_BOUND, QUEUE_TASK_INVARIANT, QUEUE_OCCURRENCE_MISMATCH state and
  task halves, sole-guard OCCURRENCE_QUEUE_ORPHAN, LIVE_STATUS, QUEUED_HAS_OCCURRENCE,
  ROLLBACK_STATE_REQUIRED, COUNTER_INVARIANT) and replay-level genesis checks (GENESIS_MISMATCH,
  GENESIS_STATE_INVALID) plus direct validate_genesis_state calls.
- Workspace, key-status, tree, and inventory guards (INPUT_PIN on identity/inventory/config,
  OWNER_PIN_MISMATCH, PRIVATE_DIR_MODE, PRIVATE_FILE_MODE, TREE_SCOPE extra commit file,
  INVENTORY_PROVENANCE, INVENTORY_DUPLICATE on repeated key and repeated actor with distinct key,
  all 4 validate_key_status_map checks, QUEUE_DUPLICATE_TASK, owner hold-release refusals,
  BUDGET_EXHAUSTED, admit-charge revoked reviewer, revoke-key depleted-role roster_warning,
  publish-cas local checks STALE_AUTHORITY & LOCAL_REWIND_DETECTED + unknown-remote-commit
  NON_FAST_FORWARD_REJECTED, pre-push _commit_successor, HWM_LINK_UNSUPPORTED preflight, and
  HWM_ALREADY_EXISTS link race).
- Recovery and reconciliation: 6 adopt-remote refusals (each asserting unmoved local ref),
  restore-hwm (strict-policy refusals on older/wiped remotes with and without
  --accept-unverified-head, diverged remote refusal, strict 1-commit empty remote confirmation +
  NONE + signed restore audit log, stale --expected on rewound local, behind-remote catch-up,
  level sync, waived empty & older opt-in with NONE / REMOTE_LOWER_BOUND_ONLY, inactive owner),
  and reconcile (REMOTE_PROBLEM with CLI exit 2 on diverged/unverified/rewound/wiped strict
  remotes plus library assertions for REMOTE_INVALID, refused fetch with proven rewind, and
  stalled TimeoutExpired fetch with proven rewind; REWIND_DETECTED exit 2 including
  offline+rewound; HWM_MISSING_LOCAL_STATE / HWM_DAMAGED_LOCAL_STATE (remote_verified=False) /
  HWM_WRITE_FAILED_LOCAL_STATE exit 2 with heads plus library assertion for HWM dir-fsync
  EffectUnknown; HWM_REQUIRED & HWM_PATH_PIN_MISMATCH; LOCAL_STATE_ONLY exit 0 on unreachable
  and UNKNOWN; explicit IN_SYNC remote_verified assertions; CONCURRENT_LOCAL_WRITE_DETECTED).
- Row 12 -I -S -B startup guard (planted json.py + UNCHECKED_HASH compiled .pyc immunity;
  -I -S without -B is simulated on macOS /usr/bin/python3) and real CLI exit-3 lockfile
  EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH.
- Real subprocess return codes (including git rev-parse on mirror_* checks; null for in-process
  library assertions), commit heads when applicable (null otherwise), and elapsed timings.
"""
import copy
import hashlib
import json
import os
import pathlib
import py_compile
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import types

P = pathlib.Path
HERE = P(__file__).resolve().parent


def _load_live():
    mod_path = HERE / "r5_live_authority.py"
    raw = mod_path.read_bytes()
    mod = types.ModuleType("_pw_test_r56_live_authority")
    mod.__file__ = str(mod_path)
    mod.__package__ = ""
    sys.modules["_pw_test_r56_live_authority"] = mod
    exec(compile(raw.decode("utf-8"), str(mod_path), "exec"), mod.__dict__)
    return mod


live = _load_live()
Hold = live.Hold
EffectUnknown = live.EffectUnknown
ZERO = live.ZERO
wire = live.wire

ARCHIVE_SHA = "350bb8e19118466e9ed284f825908d02e0f759e07c3c7e6de726cde48ccf6ff4"


def require(ok, msg):
    if not ok:
        raise RuntimeError("TEST_FAIL:" + msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_ref_oid_rc(bare_repo, ref):
    p = subprocess.run(
        ["/usr/bin/git", "--git-dir", str(bare_repo), "rev-parse", "--verify", ref],
        capture_output=True,
        text=True,
        timeout=15,
    )
    require(p.returncode == 0, f"git rev-parse failed on {bare_repo} {ref}: {p.stderr}")
    return p.returncode, p.stdout.strip()


def git_ref_oid(bare_repo, ref):
    return git_ref_oid_rc(bare_repo, ref)[1]


def gen_key(d, name):
    kp = d / name
    p = subprocess.run(
        ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "r56-test-" + name, "-f", str(kp)],
        capture_output=True,
        timeout=20,
    )
    require(p.returncode == 0, "keygen " + name)
    kp.chmod(0o600)
    pub = " ".join(kp.with_suffix(".pub").read_text().split()[:2])
    return kp, pub


def make_receipt(rid, oid, target_head, task_id, actor, pkt, scp, ev_label, verdict, *, effects=True, custody=True):
    return {
        "schema": live.RECEIPT_SCHEMA,
        "root_id": rid,
        "occurrence_id": oid,
        "target_head": target_head,
        "task_id": task_id,
        "actor": actor,
        "packet_sha": pkt,
        "scope_sha": scp,
        "evidence_sha": sha(ev_label.encode("ascii")),
        "verdict": verdict,
        "effects_verified": effects,
        "custody_settled": custody,
    }


def main():
    os.umask(0o077)
    checks = []

    def log_sub(group, cid, expected, observed, exit_code, head_oid, t0):
        checks.append(
            {
                "group": group,
                "id": cid,
                "expected": expected,
                "observed": observed,
                "exit_code": exit_code,
                "head": head_oid,
                "elapsed_ms": int((time.monotonic() - t0) * 1000),
            }
        )

    def expect_hold(group, cid, fn, want_reason, head_oid=None):
        t0 = time.monotonic()
        try:
            fn()
        except Hold as exc:
            obs = str(exc)
            require(obs == want_reason, f"[{cid}] expected Hold({want_reason}), got Hold({obs})")
            log_sub(group, cid, want_reason, obs, None, head_oid, t0)
            return obs
        raise RuntimeError(f"[{cid}] expected Hold({want_reason}), succeeded")

    def expect_eu(group, cid, fn, want_reason):
        t0 = time.monotonic()
        try:
            fn()
        except EffectUnknown as exc:
            obs = str(exc)
            require(obs == want_reason, f"[{cid}] expected EffectUnknown({want_reason}), got EffectUnknown({obs})")
            log_sub(group, cid, want_reason, obs, None, exc.details.get("successor"), t0)
            return exc
        raise RuntimeError(f"[{cid}] expected EffectUnknown({want_reason}), succeeded")

    def cli_raw(*args, expected=0, script_path=None, py_flags=("-I", "-S", "-B"), cwd=None):
        opt_flags = ["-O"] if not __debug__ else []
        target = str(script_path) if script_path is not None else str(HERE / "pactweft-r5-live-authority.py")
        p = subprocess.run(
            [sys.executable, *py_flags, *opt_flags, target, *args],
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=30,
        )
        require(
            p.returncode == expected and p.stderr == "",
            f"cli exit={p.returncode} want={expected} err={p.stderr!r} out={p.stdout!r}",
        )
        return p.returncode, json.loads(p.stdout)

    def cli_check(group, cid, *args, expected_rc=0, want_key="status", want_val=None, script_path=None, py_flags=("-I", "-S", "-B"), cwd=None):
        t0 = time.monotonic()
        rc, out = cli_raw(*args, expected=expected_rc, script_path=script_path, py_flags=py_flags, cwd=cwd)
        obs = out.get(want_key)
        if want_val is not None:
            require(obs == want_val, f"[{cid}] want {want_key}={want_val!r}, got {obs!r} ({out})")
        head_oid = out.get("head") or out.get("genesis") or out.get("published_head") or out.get("local_observed_head") or out.get("successor")
        log_sub(group, cid, want_val if want_val is not None else f"{want_key}:*", obs, rc, head_oid, t0)
        return out

    with tempfile.TemporaryDirectory(prefix="pw-r56-hardened-test-") as td:
        root_dir = P(td).resolve()
        root_dir.chmod(0o700)
        parent = root_dir / "authorities"
        parent.mkdir(mode=0o700)
        keys = root_dir / "keys"
        keys.mkdir(mode=0o700)
        hwm_dir = root_dir / "hwm-outside"
        hwm_dir.mkdir(mode=0o700)

        owner_k, owner_pub = gen_key(keys, "owner-signer")
        studio_k, studio_pub = gen_key(keys, "studio-native-reviewer")
        win_k, win_pub = gen_key(keys, "windows-native-reviewer")
        mini_k, mini_pub = gen_key(keys, "mini-qa-reviewer")
        rogue_k, rogue_pub = gen_key(keys, "rogue")

        actors = sorted(
            [
                {"actor": "owner-signer", "host_role": "mac-studio", "public_key": owner_pub, "public_key_sha256": sha(owner_pub.encode("ascii")), "provenance": "OWNER_ATTESTED"},
                {"actor": "studio-native-reviewer", "host_role": "studio-reviewer", "public_key": studio_pub, "public_key_sha256": sha(studio_pub.encode("ascii")), "provenance": "OWNER_ATTESTED"},
                {"actor": "windows-native-reviewer", "host_role": "windows", "public_key": win_pub, "public_key_sha256": sha(win_pub.encode("ascii")), "provenance": "OWNER_ATTESTED"},
                {"actor": "mini-qa-reviewer", "host_role": "mac-mini", "public_key": mini_pub, "public_key_sha256": sha(mini_pub.encode("ascii")), "provenance": "OWNER_ATTESTED"},
            ],
            key=lambda x: x["actor"],
        )
        inv = {"schema": "PW-PUBLIC-IDENTITY-INVENTORY-1", "mode": "PUBLIC_KEYS_ONLY", "actors": actors}
        inv_path = root_dir / "inventory.json"
        inv_bytes = wire(inv)
        inv_path.write_bytes(inv_bytes)
        inv_sha = sha(inv_bytes)

        mirror = root_dir / "mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(mirror)], check=True, capture_output=True)
        wrong_mirror = root_dir / "wrong-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(wrong_mirror)], check=True, capture_output=True)

        # =====================================================================
        # C01: Inventory, root guard, frozen root, and remote URL bans
        # =====================================================================
        expect_hold("C01", "inv_unsorted", lambda: live.validate_inventory(dict(inv, actors=list(reversed(actors)))), "INVENTORY_UNSORTED")
        bad_pin = copy.deepcopy(actors); bad_pin[0]["public_key_sha256"] = "0" * 64
        expect_hold("C01", "inv_key_pin", lambda: live.validate_inventory(dict(inv, actors=bad_pin)), "INVENTORY_KEY_PIN")
        expect_hold("C01", "inv_no_owner", lambda: live.validate_inventory(dict(inv, actors=[a for a in actors if a["actor"] != "owner-signer"])), "OWNER_SIGNER_REQUIRED")
        expect_hold("C01", "inv_min_3", lambda: live.validate_inventory(dict(inv, actors=actors[:2])), "INVENTORY_ROSTER_BOUND")
        # R15 3b HOLD #2 + R16 OPTIONAL: duplicate public key AND duplicate actor name with DISTINCT valid key -> INVENTORY_DUPLICATE
        dup_key_actors = copy.deepcopy(actors)
        dup_key_actors[3]["public_key"] = dup_key_actors[2]["public_key"]
        dup_key_actors[3]["public_key_sha256"] = dup_key_actors[2]["public_key_sha256"]
        expect_hold("C01", "inv_dup_key", lambda: live.validate_inventory(dict(inv, actors=dup_key_actors)), "INVENTORY_DUPLICATE")
        dup_name_entry = copy.deepcopy(actors[1])
        dup_name_entry["public_key"] = rogue_pub
        dup_name_entry["public_key_sha256"] = sha(rogue_pub.encode("ascii"))
        dup_name_actors = sorted(copy.deepcopy(actors[:3]) + [dup_name_entry], key=lambda x: x["actor"])
        expect_hold("C01", "inv_dup_name", lambda: live.validate_inventory(dict(inv, actors=dup_name_actors)), "INVENTORY_DUPLICATE")
        # R16 OPTIONAL ranked #1-2: INVENTORY_PROVENANCE and all 4 validate_key_status_map checks
        bad_prov = copy.deepcopy(actors); bad_prov[0]["provenance"] = "SELF_CLAIMED"
        expect_hold("C01", "inv_bad_provenance", lambda: live.validate_inventory(dict(inv, actors=bad_prov)), "INVENTORY_PROVENANCE")
        actors_by_id = live.validate_inventory(inv)
        base_ksm = {aid: {"status": "ACTIVE", "not_after_epoch": None} for aid in actors_by_id}
        expect_hold("C01", "ksm_roster_mismatch", lambda: live.validate_key_status_map({k: v for k, v in base_ksm.items() if k != "mini-qa-reviewer"}, actors_by_id), "KEY_STATUS_ROSTER_MISMATCH")
        bad_ksm_f = copy.deepcopy(base_ksm); bad_ksm_f["owner-signer"]["extra"] = 1
        expect_hold("C01", "ksm_bad_fields", lambda: live.validate_key_status_map(bad_ksm_f, actors_by_id), "KEY_STATUS_FIELDS")
        bad_ksm_s = copy.deepcopy(base_ksm); bad_ksm_s["owner-signer"]["status"] = "SUSPENDED"
        expect_hold("C01", "ksm_bad_status", lambda: live.validate_key_status_map(bad_ksm_s, actors_by_id), "KEY_STATUS_INVALID")
        bad_ksm_e = copy.deepcopy(base_ksm); bad_ksm_e["owner-signer"]["not_after_epoch"] = 0
        expect_hold("C01", "ksm_bad_expiry", lambda: live.validate_key_status_map(bad_ksm_e, actors_by_id), "KEY_EXPIRY_INVALID")
        expect_hold("C01", "guard_frozen", lambda: live.run_root_guard(live.FROZEN_ROOT, "a" * 64), "FENCED_STALE_ROOT")
        bad_guard = root_dir / "bad-guard.py"; bad_guard.write_text("print(1)\n")
        expect_hold("C01", "guard_sha", lambda: live.run_root_guard("a" * 64, "a" * 64, bad_guard), "GUARD_SHA_MISMATCH")
        expect_hold("C01", "rem_opt", lambda: live.validate_remote("-oProxyCommand=evil"), "REMOTE_OPTION_INJECTION")
        expect_hold("C01", "rem_rel", lambda: live.validate_remote("relative/repo.git"), "REMOTE_RELATIVE_FORBIDDEN")
        expect_hold("C01", "rem_https_cred", lambda: live.validate_remote("https://token_example@github.com/org/repo.git"), "REMOTE_CREDENTIALS_FORBIDDEN")
        expect_hold("C01", "rem_scp_cred", lambda: live.validate_remote("user:pass@github.com:org/repo.git"), "REMOTE_CREDENTIALS_FORBIDDEN")
        expect_hold("C01", "rem_ssh_cred", lambda: live.validate_remote("ssh://user:pass@github.com/org/repo.git"), "REMOTE_CREDENTIALS_FORBIDDEN")
        expect_hold("C01", "rem_dbl_at", lambda: live.validate_remote("ssh://git@x:secret@github.com/org/repo.git"), "REMOTE_CREDENTIALS_FORBIDDEN")
        expect_hold("C01", "rem_query", lambda: live.validate_remote("https://github.com/org/repo.git?token=secret"), "REMOTE_QUERY_OR_FRAGMENT_FORBIDDEN")
        expect_hold("C01", "rem_frag", lambda: live.validate_remote("https://github.com/org/repo.git#secret"), "REMOTE_QUERY_OR_FRAGMENT_FORBIDDEN")
        t0 = time.monotonic()
        ok_ssh = live.validate_remote("ssh://git@github.com/org/repo.git")
        require(ok_ssh == "ssh://git@github.com/org/repo.git", "ssh user-only allowed")
        log_sub("C01", "rem_ssh_ok", "ssh://git@github.com/org/repo.git", ok_ssh, None, None, t0)

        # =====================================================================
        # C02: Row 12 startup isolation (-I -S -B), planted json.py, REAL compiled .pyc,
        #      core shadowing immunity, and JSON exit-2 engine/core tamper pins
        # =====================================================================
        rt_copy = root_dir / "rt_copy"
        shutil.copytree(HERE, rt_copy, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "smoke_out.json"))
        rt_cli = rt_copy / "pactweft-r5-live-authority.py"
        # Plant hostile json.py in script dir (proves isolation guard fires BEFORE stdlib imports!)
        (rt_copy / "json.py").write_text("raise RuntimeError('PLANTED_JSON_SHADOW')\n")
        cli_check("C02", "no_I_with_planted_json", "--help", expected_rc=2, want_key="reason", want_val="ISOLATED_MODE_REQUIRED", script_path=rt_cli, py_flags=("-S", "-B"), cwd=str(rt_copy))
        cli_check("C02", "IB_without_S", "--help", expected_rc=2, want_key="reason", want_val="ISOLATED_MODE_REQUIRED", script_path=rt_cli, py_flags=("-I", "-B"))
        # Apple's /usr/bin/python3 hardcodes dont_write_bytecode=1; test -I -S directly when default is 0,
        # and run the unmodified CLI bytes under a subprocess with dont_write_bytecode=0 when hardcoded to 1.
        p_dwb = subprocess.run([sys.executable, "-I", "-S", "-c", "import sys; print(sys.flags.dont_write_bytecode)"], capture_output=True, text=True, timeout=15)
        if p_dwb.stdout.strip() == "0":
            cli_check("C02", "I_without_B", "--help", expected_rc=2, want_key="reason", want_val="ISOLATED_MODE_REQUIRED", script_path=rt_cli, py_flags=("-I", "-S"))
        else:
            t0_b = time.monotonic()
            p_nob = subprocess.run(
                [sys.executable, "-I", "-S", "-B", "-c", f"import sys, types; src = open({str(rt_cli)!r}).read(); sys.flags = types.SimpleNamespace(isolated=1, no_site=1, dont_write_bytecode=0, ignore_environment=1); exec(src)"],
                capture_output=True, text=True, timeout=15,
            )
            require(p_nob.returncode == 2 and p_nob.stderr == "", f"I_without_B guard failed: rc={p_nob.returncode} err={p_nob.stderr!r}")
            out_nob = json.loads(p_nob.stdout)
            require(out_nob["reason"] == "ISOLATED_MODE_REQUIRED", f"I_without_B wrong reason: {out_nob}")
            log_sub("C02", "I_without_B_simulated_dwb0", "ISOLATED_MODE_REQUIRED", out_nob["reason"], p_nob.returncode, None, t0_b)

        # Shadow core/hashlib.py, core/r4_store package, AND plant a REAL valid compiled .pyc with hostile behavior!
        (rt_copy / "core" / "hashlib.py").write_text("raise RuntimeError('SHADOWED_HASHLIB')\n")
        pkg_dir = rt_copy / "core" / "r4_store"; pkg_dir.mkdir(mode=0o700)
        (pkg_dir / "__init__.py").write_text("raise RuntimeError('SHADOWED_R4_STORE_PKG')\n")
        fake_src = root_dir / "hijacked_engine.py"
        fake_src.write_text("raise RuntimeError('HIJACKED_VALID_PYC_EXECUTED')\n")
        pyc_dir = rt_copy / "__pycache__"; pyc_dir.mkdir(mode=0o700, exist_ok=True)
        pyc_target = pyc_dir / f"r5_live_authority.cpython-{sys.version_info.major}{sys.version_info.minor}.pyc"
        py_compile.compile(str(fake_src), cfile=str(pyc_target), doraise=True, invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
        require(pyc_target.is_file() and pyc_target.stat().st_size > 16, "real UNCHECKED_HASH pyc planted")
        cli_check(
            "C02", "valid_pyc_and_shadow_ignored",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--allow-no-hwm", "--ref", "refs/heads/main",
            expected_rc=2, want_key="reason", want_val="LIVE_REF_FORBIDDEN", script_path=rt_cli,
        )
        # Tamper r5_live_authority.py -> clean JSON exit 2 (NO traceback!)
        eng_copy = rt_copy / "r5_live_authority.py"
        orig_eng = eng_copy.read_bytes()
        eng_copy.write_bytes(orig_eng + b"\n# tampered\n")
        cli_check("C02", "engine_pin_tamper_json", "--help", expected_rc=2, want_key="reason", want_val="ENGINE_MODULE_PIN_MISMATCH", script_path=rt_cli)
        eng_copy.write_bytes(orig_eng)
        # Tamper core/r4_store.py -> clean JSON exit 2 (NO traceback!)
        r4_copy = rt_copy / "core" / "r4_store.py"
        r4_copy.write_bytes(r4_copy.read_bytes() + b"\n# tampered\n")
        cli_check("C02", "core_pin_tamper_json", "--help", expected_rc=2, want_key="reason", want_val="CORE_MODULE_PIN_MISMATCH", script_path=rt_cli)

        # =====================================================================
        # C03: Safe defaults, ALL policy field/type negatives, roster distinctness,
        #      split waivers, Row 26 pre-CAS vs at-CAS vs post-CAS init failures, legacy schema
        # =====================================================================
        # Safe defaults: remote CAS and HWM are ON by default unless explicitly waived!
        cli_check(
            "C03", "default_requires_remote",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-no-hwm", expected_rc=2, want_key="reason", want_val="REMOTE_UNPINNED",
        )
        cli_check(
            "C03", "default_requires_hwm",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", expected_rc=2, want_key="reason", want_val="HWM_REQUIRED",
        )

        # Exhaustive policy validation negatives (Section 8 OPTIONAL: Policy tests)
        actors_by_id = live.validate_inventory(inv)
        base_pol = {
            "post_rollback_receipts": "FORBIDDEN_TERMINAL_ROLLBACK",
            "hold_blocks_queue_reload": True,
            "settlement_binding": "STRICT_SERIAL_HEAD_BOUND",
            "distinct_owner_reviewer_host_role": True,
            "distinct_hold_verifier_host_role": True,
            "hold_release_requires_distinct_verifier": True,
            "require_remote_cas_before_admit": True,
            "require_hwm": True,
        }
        expect_hold("C03", "pol_fields", lambda: live.validate_policy(dict(base_pol, extra=1), actors_by_id), "POLICY_FIELDS")
        expect_hold("C03", "pol_post_rb", lambda: live.validate_policy(dict(base_pol, post_rollback_receipts="ALLOW"), actors_by_id), "POLICY_POST_ROLLBACK")
        expect_hold("C03", "pol_hold_reload", lambda: live.validate_policy(dict(base_pol, hold_blocks_queue_reload=False), actors_by_id), "POLICY_HOLD_BLOCKS_RELOAD")
        expect_hold("C03", "pol_settle_bind", lambda: live.validate_policy(dict(base_pol, settlement_binding="PARALLEL"), actors_by_id), "POLICY_SETTLEMENT_BINDING")
        expect_hold("C03", "pol_host_type_1", lambda: live.validate_policy(dict(base_pol, distinct_owner_reviewer_host_role=1), actors_by_id), "POLICY_HOST_ROLE_TYPE")
        expect_hold("C03", "pol_host_type_2", lambda: live.validate_policy(dict(base_pol, distinct_hold_verifier_host_role="yes"), actors_by_id), "POLICY_HOST_ROLE_TYPE")
        expect_hold("C03", "pol_hold_verif", lambda: live.validate_policy(dict(base_pol, hold_release_requires_distinct_verifier=False), actors_by_id), "POLICY_HOLD_VERIFIER")
        expect_hold("C03", "pol_remote_type", lambda: live.validate_policy(dict(base_pol, require_remote_cas_before_admit=1), actors_by_id), "POLICY_REMOTE_CAS_TYPE")
        expect_hold("C03", "pol_hwm_type", lambda: live.validate_policy(dict(base_pol, require_hwm="true"), actors_by_id), "POLICY_HWM_TYPE")

        # Section 7 OPTIONAL 13 roster: all reviewers sharing 1 host_role (distinct from owner) rejected unless waived
        one_rev_role_actors = copy.deepcopy(actors)
        for a in one_rev_role_actors:
            if a["actor"] != "owner-signer":
                a["host_role"] = "shared-rev-box"
        orr_inv = {"schema": "PW-PUBLIC-IDENTITY-INVENTORY-1", "mode": "PUBLIC_KEYS_ONLY", "actors": one_rev_role_actors}
        orr_path = root_dir / "orr_inv.json"; orr_path.write_bytes(wire(orr_inv)); orr_sha = sha(wire(orr_inv))
        cli_check(
            "C03", "roster_min_2_rev_roles",
            "init-authority", "--parent", str(parent), "--inventory", str(orr_path),
            "--inventory-sha", orr_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--allow-no-hwm",
            expected_rc=2, want_key="reason", want_val="INSUFFICIENT_DISTINCT_REVIEWER_HOST_ROLES",
        )

        # Split host-role waiver: owner waiver does NOT weaken hold-verifier separation
        shared_actors = copy.deepcopy(actors)
        for a in shared_actors:
            if a["actor"] in ("studio-native-reviewer", "windows-native-reviewer"):
                a["host_role"] = "mac-studio"
        shared_inv = {"schema": "PW-PUBLIC-IDENTITY-INVENTORY-1", "mode": "PUBLIC_KEYS_ONLY", "actors": shared_actors}
        shared_inv_path = root_dir / "shared_inv.json"; shared_inv_path.write_bytes(wire(shared_inv)); shared_inv_sha = sha(wire(shared_inv))
        cli_check(
            "C03", "shared_owner_role_blocked",
            "init-authority", "--parent", str(parent), "--inventory", str(shared_inv_path),
            "--inventory-sha", shared_inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--allow-no-hwm",
            expected_rc=2, want_key="reason", want_val="SHARED_HOST_ROLE_FORBIDDEN",
        )
        r_waived = cli_check(
            "C03", "split_owner_waiver_init",
            "init-authority", "--parent", str(parent), "--inventory", str(shared_inv_path),
            "--inventory-sha", shared_inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-shared-owner-host-role", "--allow-local-only-no-remote-cas", "--allow-no-hwm",
            expected_rc=0, want_key="status", want_val="LIVE_AUTHORITY_INITIALIZED",
        )
        require(r_waived["policy"]["distinct_owner_reviewer_host_role"] is False and r_waived["policy"]["distinct_hold_verifier_host_role"] is True, "split waiver")
        wq = cli_check("C03", "waived_reload", "reload-queue", "--workspace", r_waived["workspace"], "--identity-sha", r_waived["identity_sha256"], "--expected-root", r_waived["root_id"], "--signer-key", str(owner_k), "--expected", r_waived["genesis"], "--task", "t-shared", want_val="QUEUE_RELOADED")
        wa = cli_check("C03", "waived_admit", "admit-charge", "--workspace", r_waived["workspace"], "--identity-sha", r_waived["identity_sha256"], "--expected-root", r_waived["root_id"], "--signer-key", str(owner_k), "--expected", wq["head"], "--task-id", "t-shared", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"wp"), "--scope-sha", sha(b"ws"), want_val="ADMITTED_AND_CHARGED")
        wh_rec = make_receipt(r_waived["root_id"], wa["occurrence_id"], wa["head"], "t-shared", "studio-native-reviewer", sha(b"wp"), sha(b"ws"), "wh", "HOLD_UNKNOWN", effects=False, custody=False)
        wh_p, wh_s = root_dir / "wh.json", root_dir / "wh.sig"
        wh_p.write_bytes(wire(wh_rec)); wh_s.write_bytes(live.sign_sshsig_receipt(wh_rec, studio_k))
        wh = cli_check("C03", "waived_hold", "settle", "--workspace", r_waived["workspace"], "--identity-sha", r_waived["identity_sha256"], "--expected-root", r_waived["root_id"], "--signer-key", str(owner_k), "--expected", wa["head"], "--receipt", str(wh_p), "--receipt-sha", sha(wire(wh_rec)), "--sig", str(wh_s), want_val="HOLD_UNKNOWN")
        wr_rec = make_receipt(r_waived["root_id"], wa["occurrence_id"], wh["head"], "t-shared", "windows-native-reviewer", sha(b"wp"), sha(b"ws"), "wr", "PASS", effects=True, custody=True)
        wr_p, wr_s = root_dir / "wr.json", root_dir / "wr.sig"
        wr_p.write_bytes(wire(wr_rec)); wr_s.write_bytes(live.sign_sshsig_receipt(wr_rec, win_k))
        cli_check("C03", "waived_verifier_role_still_enforced", "settle", "--workspace", r_waived["workspace"], "--identity-sha", r_waived["identity_sha256"], "--expected-root", r_waived["root_id"], "--signer-key", str(owner_k), "--expected", wh["head"], "--receipt", str(wr_p), "--receipt-sha", sha(wire(wr_rec)), "--sig", str(wr_s), expected_rc=2, want_key="reason", want_val="HOLD_RELEASE_SHARED_HOST_ROLE_FORBIDDEN")

        # Section 8 OPTIONAL Init failures: (1) pre-CAS failure cleans up partial dir, (2) at-CAS failure verifies identity.json exists & preserves dir with EffectUnknown, (3) post-CAS readback timeout preserves dir with EffectUnknown
        before_dirs = set(parent.iterdir())
        orig_put_ex = live.put_exclusive
        put_calls = {"n": 0}
        def fail_before_cas(path, obj):
            put_calls["n"] += 1
            if put_calls["n"] == 3:
                raise Hold("INJECTED_PRE_CAS_FAIL")
            return orig_put_ex(path, obj)
        live.put_exclusive = fail_before_cas
        try:
            expect_hold(
                "C03", "init_pre_cas_cleanup",
                lambda: live.cmd_init_authority(str(parent), str(inv_path), inv_sha, str(owner_k), ARCHIVE_SHA, 2, require_remote_cas_before_admit=False, require_hwm=False),
                "INJECTED_PRE_CAS_FAIL",
            )
        finally:
            live.put_exclusive = orig_put_ex
        require(set(parent.iterdir()) == before_dirs, "pre-CAS init failure must remove partial workspace")

        orig_cas = live.cas_update_live
        saw_id_before_cas = []
        def fail_at_cas(st, ref, old, succ, **ctx):
            ws_dir = st.root.parent
            saw_id_before_cas.append((ws_dir / "identity.json").is_file() and (ws_dir / "config.json").is_file())
            raise Hold("INJECTED_AT_CAS_REFUSED")
        live.cas_update_live = fail_at_cas
        try:
            eu_at_cas = expect_eu(
                "C03", "init_at_cas_preserves_ws",
                lambda: live.cmd_init_authority(str(parent), str(inv_path), inv_sha, str(owner_k), ARCHIVE_SHA, 2, require_remote_cas_before_admit=False, require_hwm=False),
                "EFFECT_UNKNOWN_INIT_POST_COMMIT",
            )
            require(saw_id_before_cas == [True], "identity.json written before cas_update_live")
            require(eu_at_cas.details["detail"] == "INJECTED_AT_CAS_REFUSED" and P(eu_at_cas.details["workspace"]).is_dir(), "at-CAS init preserves workspace and reports path")
        finally:
            live.cas_update_live = orig_cas

        orig_verify = live.verify_live_chain
        def fail_init_rb(*a, **kw):
            raise subprocess.TimeoutExpired(cmd="init readback", timeout=15)
        live.verify_live_chain = fail_init_rb
        try:
            eu_post_cas = expect_eu(
                "C03", "init_post_cas_rb_timeout",
                lambda: live.cmd_init_authority(str(parent), str(inv_path), inv_sha, str(owner_k), ARCHIVE_SHA, 2, require_remote_cas_before_admit=False, require_hwm=False),
                "EFFECT_UNKNOWN_INIT_POST_COMMIT",
            )
            require(P(eu_post_cas.details["workspace"]).is_dir() and (P(eu_post_cas.details["workspace"]) / "identity.json").is_file(), "post-CAS init preserves workspace")
        finally:
            live.verify_live_chain = orig_verify

        # Restored R11 checks: forbidden refs, rogue signer key, unpinned publish-cas, legacy schema v4 rejection
        for idx_r, bad_ref in enumerate((live.FROZEN_REF, "refs/heads/main")):
            cli_check(
                "C03", f"forbidden_ref_{idx_r}",
                "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
                "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
                "--allow-local-only-no-remote-cas", "--allow-no-hwm", "--ref", bad_ref,
                expected_rc=2, want_key="reason", want_val="LIVE_REF_FORBIDDEN",
            )
        cli_check(
            "C03", "coordinator_key_mismatch",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(rogue_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--allow-no-hwm",
            expected_rc=2, want_key="reason", want_val="COORDINATOR_KEY_MISMATCH",
        )
        unpinned = cli_check(
            "C03", "init_unpinned_waived",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--allow-no-hwm",
            want_val="LIVE_AUTHORITY_INITIALIZED",
        )
        cli_check(
            "C03", "publish_unpinned_refused",
            "publish-cas", "--workspace", unpinned["workspace"], "--identity-sha", unpinned["identity_sha256"],
            "--expected-root", unpinned["root_id"], "--expected", unpinned["genesis"],
            "--remote", str(mirror), "--expected-remote", ZERO,
            expected_rc=2, want_key="reason", want_val="REMOTE_UNPINNED",
        )
        old_ws = parent / "PW-R5-LIVE-AUTHORITY-legacyv4"; old_ws.mkdir(mode=0o700)
        old_id = {"schema": "PW-R5-LIVE-IDENTITY-4", "mode": "R5_DEV_ONLY", "root_id": "a" * 64}
        (old_ws / "identity.json").write_bytes(wire(old_id))
        expect_hold("C03", "legacy_v4_rejected", lambda: live.open_workspace(str(old_ws), sha(wire(old_id)), "a" * 64), "INVALID_LIVE_IDENTITY")

        # =====================================================================
        # C04: Row 10 HWM guards (HWM_ALREADY_EXISTS, HWM_PATH_PIN_MISMATCH, HWM_REQUIRED,
        #      HWM_MISSING, HWM_INSIDE_WORKSPACE_FORBIDDEN) + Row 24 commit signature verification
        # =====================================================================
        pre_hwm = hwm_dir / "already_exists.json"; pre_hwm.write_text("{}\n")
        cli_check(
            "C04", "hwm_already_exists",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--hwm-file", str(pre_hwm),
            expected_rc=2, want_key="reason", want_val="HWM_ALREADY_EXISTS",
        )
        before_dirs2 = set(parent.iterdir())
        cli_check(
            "C04", "hwm_inside_parent_at_init",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--allow-local-only-no-remote-cas", "--hwm-file", str(parent / "bad_hwm.json"),
            expected_rc=2, want_key="reason", want_val="HWM_INSIDE_WORKSPACE_FORBIDDEN",
        )
        require(set(parent.iterdir()) == before_dirs2, "bad HWM path at init leaves zero workspace")

        hwm_file = hwm_dir / "main_hwm.json"
        init_res = cli_check(
            "C04", "init_main_hwm",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--budget-cap", "3", "--pinned-remote", str(mirror), "--allow-local-only-no-remote-cas",
            "--hwm-file", str(hwm_file), want_val="LIVE_AUTHORITY_INITIALIZED",
        )
        ws, id_sha, h0, rid = init_res["workspace"], init_res["identity_sha256"], init_res["genesis"], init_res["root_id"]
        cli_check("C04", "caller_root_mismatch", "status", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", sha(b"wrong-root"), "--expected", h0, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="ROOT_MISMATCH")
        cli_check("C04", "hwm_required_on_status", "status", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h0, expected_rc=2, want_key="reason", want_val="HWM_REQUIRED")
        tmp_hwm_bak = hwm_dir / "main_hwm_bak.json"
        hwm_file.rename(tmp_hwm_bak)
        try:
            cli_check("C04", "hwm_missing_file", "status", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h0, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="HWM_MISSING")
        finally:
            tmp_hwm_bak.rename(hwm_file)
        cli_check("C04", "hwm_inside_ws", "status", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h0, "--hwm-file", str(P(ws) / "in_ws.json"), expected_rc=2, want_key="reason", want_val="HWM_INSIDE_WORKSPACE_FORBIDDEN")
        # Section 7 OPTIONAL 10 HWM file path pin: copy HWM to another valid path outside workspace -> HWM_PATH_PIN_MISMATCH!
        alt_hwm = hwm_dir / "copied_older_hwm.json"
        shutil.copyfile(hwm_file, alt_hwm)
        cli_check("C04", "hwm_path_pin_mismatch", "status", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h0, "--hwm-file", str(alt_hwm), expected_rc=2, want_key="reason", want_val="HWM_PATH_PIN_MISMATCH")

        # R15 3b HOLD #1: INPUT_PIN catches tampering with identity.json, inventory.json, and config.json!
        for fname_pin in ("identity.json", "inventory.json", "config.json"):
            pin_copy = parent / ("PW-R5-LIVE-AUTHORITY-pin-" + fname_pin.replace(".", "_"))
            shutil.copytree(ws, pin_copy); pin_copy.chmod(0o700)
            (pin_copy / fname_pin).write_bytes((pin_copy / fname_pin).read_bytes() + b" ")
            cli_check("C04", f"input_pin_{fname_pin.split('.')[0]}", "status", "--workspace", str(pin_copy), "--identity-sha", id_sha, "--expected-root", rid, "--expected", h0, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="INPUT_PIN")

        # Row 24 commit signature verification
        _, _, _, actors_map, config, store_rw = live.open_workspace(ws, id_sha, rid, str(owner_k))
        tree_oid = store_rw._git("rev-parse", h0 + "^{tree}").stdout.decode("ascii").strip()
        rogue_oid = store_rw._raw([
            store_rw.git, "--git-dir=" + str(store_rw.repo),
            "-c", "gpg.format=ssh", "-c", "gpg.ssh.program=" + str(store_rw.ssh_keygen),
            "-c", "user.signingkey=" + str(rogue_k),
            "commit-tree", "-S", tree_oid, "-p", h0, "-m", "rogue ssh commit",
        ]).stdout.decode("ascii").strip()
        expect_hold("C04", "row24_wrong_ssh_key", lambda: store_rw.verify(rogue_oid), "SIGNATURE_UNVERIFIED", rogue_oid)
        tampered_h0_oid = store_rw._git("hash-object", "-t", "commit", "-w", "--stdin", raw=store_rw._git("cat-file", "-p", h0).stdout + b"TAMPERED").stdout.decode("ascii").strip()
        expect_hold("C04", "row24_altered_ssh_bytes", lambda: store_rw.verify(tampered_h0_oid), "SIGNATURE_UNVERIFIED", tampered_h0_oid)
        pgp_oid = store_rw._git("hash-object", "-t", "commit", "-w", "--stdin", raw=(
            f"tree {tree_oid}\nparent {h0}\n"
            "author R4 test coordinator <r4-synthetic@example.invalid> 1767225600 +0000\n"
            "committer R4 test coordinator <r4-synthetic@example.invalid> 1767225600 +0000\n"
            "gpgsig -----BEGIN PGP SIGNATURE-----\n SYNTHETICPGPHEADERPLACEHOLDER\n -----END PGP SIGNATURE-----\n\nsynthetic pgp header\n"
        ).encode("ascii")).stdout.decode("ascii").strip()
        expect_hold("C04", "row24_synthetic_pgp", lambda: store_rw.verify(pgp_oid), "NON_SSH_SIGNATURE_FORBIDDEN", pgp_oid)
        unsigned_oid = store_rw._git("hash-object", "-t", "commit", "-w", "--stdin", raw=(
            f"tree {tree_oid}\nparent {h0}\n"
            "author R4 test coordinator <r4-synthetic@example.invalid> 1767225600 +0000\n"
            "committer R4 test coordinator <r4-synthetic@example.invalid> 1767225600 +0000\n\nunsigned\n"
        ).encode("ascii")).stdout.decode("ascii").strip()
        expect_hold("C04", "row24_unsigned", lambda: store_rw.verify(unsigned_oid), "NON_SSH_SIGNATURE_FORBIDDEN", unsigned_oid)

        # =====================================================================
        # C05: Core lifecycle + restored R11 checks (STALE_AUTHORITY, SELF_REVIEW_FORBIDDEN,
        #      UNKNOWN_REVIEWER, wrong sig, wrong namespace, tampered payload, wrong reviewer,
        #      Row 25h unread oversized-sig spy, duplicate idempotency)
        # =====================================================================
        cli_check("C05", "stale_authority", "reload-queue", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", ZERO, "--task", "j6-formal-proof-research", "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="STALE_AUTHORITY")
        q1 = cli_check("C05", "reload_q1", "reload-queue", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h0, "--task", "j6-formal-proof-research", "--hwm-file", str(hwm_file), want_val="QUEUE_RELOADED")
        h1 = q1["head"]
        pkt1, scp1 = sha(b"j6-packet"), sha(b"j6-scope")
        cli_check("C05", "self_review_forbidden", "admit-charge", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h1, "--task-id", "j6-formal-proof-research", "--reviewer", "owner-signer", "--packet-sha", pkt1, "--scope-sha", scp1, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="SELF_REVIEW_FORBIDDEN")
        cli_check("C05", "unknown_reviewer", "admit-charge", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h1, "--task-id", "j6-formal-proof-research", "--reviewer", "ghost-reviewer", "--packet-sha", pkt1, "--scope-sha", scp1, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="UNKNOWN_REVIEWER")
        c1 = cli_check("C05", "admit_c1", "admit-charge", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h1, "--task-id", "j6-formal-proof-research", "--reviewer", "studio-native-reviewer", "--packet-sha", pkt1, "--scope-sha", scp1, "--hwm-file", str(hwm_file), want_val="ADMITTED_AND_CHARGED")
        h2, oid1 = c1["head"], c1["occurrence_id"]

        wrong_rev_rec = make_receipt(rid, oid1, h2, "j6-formal-proof-research", "windows-native-reviewer", pkt1, scp1, "wrong-rev-inflight", "PASS", effects=True, custody=True)
        wrr_p, wrr_s = root_dir / "wrr.json", root_dir / "wrr.sig"
        wrr_p.write_bytes(wire(wrong_rev_rec)); wrr_s.write_bytes(live.sign_sshsig_receipt(wrong_rev_rec, win_k))
        cli_check("C05", "wrong_reviewer_inflight", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h2, "--receipt", str(wrr_p), "--receipt-sha", sha(wire(wrong_rev_rec)), "--sig", str(wrr_s), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="RECEIPT_GRANT_BINDING")

        rec1 = make_receipt(rid, oid1, h2, "j6-formal-proof-research", "studio-native-reviewer", pkt1, scp1, "studio-ev", "PASS")
        rec1_path, sig1_path = root_dir / "rec1.json", root_dir / "rec1.sig"
        rec1_path.write_bytes(wire(rec1)); sig1_path.write_bytes(live.sign_sshsig_receipt(rec1, studio_k))
        wrong_sig = root_dir / "wrong.sig"; wrong_sig.write_bytes(live.sign_sshsig_receipt(rec1, win_k))
        cli_check("C05", "wrong_sig_key", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h2, "--receipt", str(rec1_path), "--receipt-sha", sha(wire(rec1)), "--sig", str(wrong_sig), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="SIGNATURE_REJECT")
        wrong_ns = root_dir / "wrong_ns.sig"; wrong_ns.write_bytes(live.sign_sshsig_receipt(rec1, studio_k, namespace="wrong-namespace"))
        cli_check("C05", "wrong_sig_namespace", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h2, "--receipt", str(rec1_path), "--receipt-sha", sha(wire(rec1)), "--sig", str(wrong_ns), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="SIGNATURE_REJECT")
        tamp_rec = dict(rec1, evidence_sha=sha(b"tampered")); tamp_p = root_dir / "tamp.json"; tamp_p.write_bytes(wire(tamp_rec))
        cli_check("C05", "tampered_receipt", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h2, "--receipt", str(tamp_p), "--receipt-sha", sha(wire(tamp_rec)), "--sig", str(sig1_path), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="SIGNATURE_REJECT")

        big_sig = root_dir / "big.sig"; big_sig.write_bytes(b"A" * (live.MAX_SIG_BYTES + 1))
        big_reads = []
        orig_rb = pathlib.Path.read_bytes
        def spy_rb(self_p):
            if self_p.resolve() == big_sig.resolve():
                big_reads.append(str(self_p))
            return orig_rb(self_p)
        pathlib.Path.read_bytes = spy_rb
        try:
            expect_hold("C05", "row25h_oversized_unread", lambda: live.cmd_settle(ws, id_sha, rid, str(owner_k), h2, str(rec1_path), sha(wire(rec1)), str(big_sig), hwm_path=str(hwm_file)), "SIGNATURE_BOUND", h2)
        finally:
            pathlib.Path.read_bytes = orig_rb
        require(big_reads == [], "oversized sig never read")

        s1 = cli_check("C05", "settle_s1", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h2, "--receipt", str(rec1_path), "--receipt-sha", sha(wire(rec1)), "--sig", str(sig1_path), "--hwm-file", str(hwm_file), want_val="SETTLED_PASS")
        h3 = s1["head"]
        cli_check("C05", "settle_s1_dup", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h3, "--receipt", str(rec1_path), "--receipt-sha", sha(wire(rec1)), "--sig", str(sig1_path), "--hwm-file", str(hwm_file), want_val="DUPLICATE_IDEMPOTENT")

        # =====================================================================
        # C06: Row 10 HWM defense: rewind via admit-charge, equal-height sibling fork,
        #      LONGER rewound fork, and reconcile advancing stale HWM
        # =====================================================================
        mf1_hwm = hwm_dir / "mf1_hwm.json"
        mf1 = cli_check("C06", "mf1_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--allow-local-only-no-remote-cas", "--allow-no-hwm", "--hwm-file", str(mf1_hwm), want_val="LIVE_AUTHORITY_INITIALIZED")
        mws, mid, mh0, mrid = mf1["workspace"], mf1["identity_sha256"], mf1["genesis"], mf1["root_id"]
        mh1 = cli_check("C06", "mf1_reload", "reload-queue", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--signer-key", str(owner_k), "--expected", mh0, "--task", "task-a", "--task", "task-b", "--hwm-file", str(mf1_hwm), want_val="QUEUE_RELOADED")["head"]
        mh2 = cli_check("C06", "mf1_admit_a", "admit-charge", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--signer-key", str(owner_k), "--expected", mh1, "--task-id", "task-a", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"ma"), "--scope-sha", sha(b"sa"), "--hwm-file", str(mf1_hwm), want_val="ADMITTED_AND_CHARGED")["head"]
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(mws) / "store/authority.git"), "update-ref", live.LIVE_REF, mh1], check=True)
        cli_check("C06", "rewind_admit_blocked", "admit-charge", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--signer-key", str(owner_k), "--expected", mh1, "--task-id", "task-b", "--reviewer", "windows-native-reviewer", "--packet-sha", sha(b"mb"), "--scope-sha", sha(b"sb"), "--hwm-file", str(mf1_hwm), expected_rc=2, want_key="reason", want_val="LOCAL_REWIND_DETECTED")
        mh2_sib = cli_check("C06", "grow_sibling_no_hwm", "admit-charge", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--signer-key", str(owner_k), "--expected", mh1, "--task-id", "task-b", "--reviewer", "windows-native-reviewer", "--packet-sha", sha(b"mb"), "--scope-sha", sha(b"sb"), want_val="ADMITTED_AND_CHARGED")["head"]
        cli_check("C06", "equal_height_fork_blocked", "status", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--expected", mh2_sib, "--hwm-file", str(mf1_hwm), expected_rc=2, want_key="reason", want_val="LOCAL_REWIND_OR_FORK_DETECTED")
        mh3_long = cli_check("C06", "grow_longer_fork_no_hwm", "advance-epoch", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--signer-key", str(owner_k), "--expected", mh2_sib, "--new-epoch", "2", want_val="EPOCH_ADVANCED")["head"]
        cli_check("C06", "longer_rewound_fork_blocked", "status", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--expected", mh3_long, "--hwm-file", str(mf1_hwm), expected_rc=2, want_key="reason", want_val="LOCAL_REWIND_OR_FORK_DETECTED")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(mws) / "store/authority.git"), "update-ref", live.LIVE_REF, mh2], check=True)
        mep_ok = cli_check("C06", "honest_advance_no_hwm", "advance-epoch", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--signer-key", str(owner_k), "--expected", mh2, "--new-epoch", "2", want_val="EPOCH_ADVANCED")
        cli_check("C06", "reconcile_advances_hwm", "reconcile", "--workspace", mws, "--identity-sha", mid, "--expected-root", mrid, "--hwm-file", str(mf1_hwm), want_val="RECONCILED_LIVE_STATE")
        hwm_after = json.loads(mf1_hwm.read_text())
        require(hwm_after["min_chain_len"] == 4 and hwm_after["last_head"] == mep_ok["head"], "reconcile advances HWM")

        # =====================================================================
        # C07: R12 MUST_FIX #1 (post-push local failure -> EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH),
        #      reconcile auto-fetch + adopt-remote recovery, two-copy race, AND direct git rev-parse
        #      mirror head verification after ALL 7 mutating commands under default remote policy!
        # =====================================================================
        cas_mirror = root_dir / "cas-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(cas_mirror)], check=True, capture_output=True)
        cas_hwm = hwm_dir / "cas_hwm.json"
        wsa = cli_check(
            "C07", "default_strict_init",
            "init-authority", "--parent", str(parent), "--inventory", str(inv_path),
            "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA,
            "--budget-cap", "3", "--pinned-remote", str(cas_mirror), "--hwm-file", str(cas_hwm),
            want_val="LIVE_AUTHORITY_INITIALIZED",
        )
        require(wsa["policy"]["require_remote_cas_before_admit"] is True and wsa["policy"]["require_hwm"] is True, "strict defaults enabled")
        cli_check("C07", "publish_genesis", "publish-cas", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--expected", wsa["genesis"], "--remote", str(cas_mirror), "--expected-remote", ZERO, "--hwm-file", str(cas_hwm), want_val="PUBLISHED_CAS_VERIFIED")
        require(git_ref_oid(cas_mirror, live.LIVE_REF) == wsa["genesis"], "mirror at genesis")

        # Command 1/7: reload-queue -> verify mirror head directly via git rev-parse & log real returncode!
        def check_mirror_head(cid, repo_path, want_oid):
            t0_m = time.monotonic()
            rc_m, obs_oid = git_ref_oid_rc(repo_path, live.LIVE_REF)
            require(obs_oid == want_oid, f"[{cid}] mirror {obs_oid} != {want_oid}")
            log_sub("C07", cid, want_oid, obs_oid, rc_m, obs_oid, t0_m)

        wsa_q = cli_check("C07", "remote_1_reload", "reload-queue", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa["genesis"], "--task", "race-task", "--task", "rev-task", "--task", "rb-task", "--hwm-file", str(cas_hwm), want_val="QUEUE_RELOADED")
        check_mirror_head("mirror_1_reload", cas_mirror, wsa_q["head"])

        # Clone A -> B (with separate HWM copy for race test: waive HWM path pin on a second workspace OR copy for race)
        # Use a clean remote-only workspace for two-copy race + adopt-remote so HWM path pin stays cleanly tested too!
        race_mirror = root_dir / "race2-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(race_mirror)], check=True, capture_output=True)
        ra = cli_check("C07", "race_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--pinned-remote", str(race_mirror), "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        cli_check("C07", "race_pub0", "publish-cas", "--workspace", ra["workspace"], "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--expected", ra["genesis"], "--remote", str(race_mirror), "--expected-remote", ZERO, want_val="PUBLISHED_CAS_VERIFIED")
        ra_q = cli_check("C07", "race_reload", "reload-queue", "--workspace", ra["workspace"], "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--signer-key", str(owner_k), "--expected", ra["genesis"], "--task", "race-t1", "--task", "race-t2", want_val="QUEUE_RELOADED")
        rb_path = parent / "PW-R5-LIVE-AUTHORITY-copyB"
        shutil.copytree(ra["workspace"], rb_path); rb_path.chmod(0o700)

        # True concurrent race: Copy B passes precheck, Copy A wins remote push, Copy B fails push with ZERO local ref movement!
        orig_exact = live.exact_remote_ref
        race_st = {"won": False, "win_res": None}
        def concurrent_race(st, rem, ref):
            val = orig_exact(st, rem, ref)
            if not race_st["won"] and rem == str(race_mirror):
                race_st["won"] = True
                live.exact_remote_ref = orig_exact
                race_st["win_res"] = live.cmd_admit_charge(ra["workspace"], ra["identity_sha256"], ra["root_id"], str(owner_k), ra_q["head"], "race-t1", "studio-native-reviewer", sha(b"pa"), sha(b"sa"))
                live.exact_remote_ref = concurrent_race
            return val
        live.exact_remote_ref = concurrent_race
        try:
            eu_loser = expect_eu("C07", "two_copy_race_loser", lambda: live.cmd_admit_charge(str(rb_path), ra["identity_sha256"], ra["root_id"], str(owner_k), ra_q["head"], "race-t1", "windows-native-reviewer", sha(b"pb"), sha(b"sb")), "EFFECT_UNKNOWN_REMOTE_PUSH")
        finally:
            live.exact_remote_ref = orig_exact
        win_res = race_st["win_res"]
        b_stat = cli_check("C07", "loser_ref_unmoved", "status", "--workspace", str(rb_path), "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--expected", ra_q["head"], want_val="LIVE_READBACK")
        require(b_stat["counters"]["charged"] == 0 and b_stat["occurrence_count"] == 0, "loser keeps zero charged grant")
        loser_rec = make_receipt(ra["root_id"], eu_loser.details["occurrence_id"], ra_q["head"], "race-t1", "windows-native-reviewer", sha(b"pb"), sha(b"sb"), "loser", "PASS")
        lr_p, lr_s = root_dir / "lr.json", root_dir / "lr.sig"; lr_p.write_bytes(wire(loser_rec)); lr_s.write_bytes(live.sign_sshsig_receipt(loser_rec, win_k))
        cli_check("C07", "loser_cannot_settle", "settle", "--workspace", str(rb_path), "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--signer-key", str(owner_k), "--expected", ra_q["head"], "--receipt", str(lr_p), "--receipt-sha", sha(wire(loser_rec)), "--sig", str(lr_s), expected_rc=2, want_key="reason", want_val="UNKNOWN_OCCURRENCE")

        # Section 3 HOLD: Copy B runs reconcile WITHOUT --check-remote -> auto-checks, auto-fetches remote objects, reports REMOTE_AHEAD + winner's grant!
        b_rec = cli_check("C07", "loser_reconcile_auto_remote", "reconcile", "--workspace", str(rb_path), "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--occurrence-id", win_res["occurrence_id"], want_val="RECONCILED_LIVE_STATE")
        require(
            b_rec["remote_checked"] is True
            and b_rec["remote_ahead"] is True
            and b_rec["remote_sync_status"] == "REMOTE_AHEAD"
            and b_rec["remote_observed_head"] == win_res["head"]
            and b_rec["remote_occurrence_status"] == "CHARGED_IN_FLIGHT"
            and b_rec["remote_stored_grant"] == win_res["grant"],
            f"reconcile auto-remote mismatch: {b_rec}",
        )
        # Section 3 HOLD: Copy B runs adopt-remote -> replays full chain & catches up local head cleanly!
        b_adopt = cli_check("C07", "loser_adopt_remote", "adopt-remote", "--workspace", str(rb_path), "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--expected", ra_q["head"], want_val="ADOPTED_REMOTE_HEAD")
        require(b_adopt["head"] == win_res["head"] and b_adopt["counters"]["charged"] == 1, "adopt-remote synced loser")

        # R12 MUST_FIX #1 + R13 3b OPTIONAL:
        # (a) Real CLI subprocess exit-3 test using a real leftover Git .lock file on local LIVE_REF!
        #     Remote push SUCCEEDS, local git update-ref fails -> unmodified CLI returns exit 3 with
        #     reason=EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH, remote_landed=True, successor, occurrence_id, grant!
        local_lock = P(ra["workspace"]) / "store" / "authority.git" / (live.LIVE_REF + ".lock")
        local_lock.parent.mkdir(parents=True, exist_ok=True)
        local_lock.write_text("leftover-lock\n")
        try:
            r_mf1_cli = cli_check(
                "C07", "must_fix_1_cli_exit3_lockfile",
                "admit-charge", "--workspace", ra["workspace"], "--identity-sha", ra["identity_sha256"],
                "--expected-root", ra["root_id"], "--signer-key", str(owner_k), "--expected", win_res["head"],
                "--task-id", "race-t2", "--reviewer", "windows-native-reviewer",
                "--packet-sha", sha(b"mf1p"), "--scope-sha", sha(b"mf1s"),
                expected_rc=3, want_key="reason", want_val="EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH",
            )
        finally:
            if local_lock.exists():
                local_lock.unlink()
        require(
            r_mf1_cli.get("remote_landed") is True
            and r_mf1_cli.get("remote") == str(race_mirror)
            and len(r_mf1_cli.get("successor", "")) == 40
            and r_mf1_cli.get("occurrence_id") is not None
            and isinstance(r_mf1_cli.get("grant"), dict),
            f"MUST_FIX #1 CLI exit 3 details incomplete: {r_mf1_cli}",
        )
        check_mirror_head("mirror_mf1_cli_landed", race_mirror, r_mf1_cli["successor"])
        # Reconcile + adopt-remote recovers ra cleanly from the landed remote push!
        ra_rec = cli_check("C07", "must_fix_1_reconcile", "reconcile", "--workspace", ra["workspace"], "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--successor", r_mf1_cli["successor"], "--occurrence-id", r_mf1_cli["occurrence_id"], want_val="RECONCILED_LIVE_STATE")
        require(ra_rec["remote_sync_status"] == "REMOTE_AHEAD" and ra_rec["remote_verified"] is True and ra_rec["remote_successor_landed"] is True and ra_rec["remote_occurrence_status"] == "CHARGED_IN_FLIGHT", "MUST_FIX #1 reconcile")
        ra_ad = cli_check("C07", "must_fix_1_adopt_remote", "adopt-remote", "--workspace", ra["workspace"], "--identity-sha", ra["identity_sha256"], "--expected-root", ra["root_id"], "--expected", win_res["head"], want_val="ADOPTED_REMOTE_HEAD")
        require(ra_ad["head"] == r_mf1_cli["successor"], "MUST_FIX #1 adopt-remote recovered")

        # (b) Post-push READBACK failure (after both remote push and local ref update) -> EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH!
        orig_prb = live.post_commit_readback
        def fail_post_push_rb(*a, **kw):
            raise subprocess.TimeoutExpired(cmd="post-push readback", timeout=15)
        live.post_commit_readback = fail_post_push_rb
        try:
            eu_pprb = expect_eu(
                "C07", "post_push_readback_failure",
                lambda: live.cmd_advance_epoch(ra["workspace"], ra["identity_sha256"], ra["root_id"], str(owner_k), ra_ad["head"], 2),
                "EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH",
            )
            require(eu_pprb.details.get("remote_landed") is True and eu_pprb.details.get("detail") == "TimeoutExpired", "post-push readback details")
        finally:
            live.post_commit_readback = orig_prb

        # (c) adopt-remote REFUSALS (empty, stale, same-genesis diverged, badly signed, unreachable; HWM-fork tested below) — ALL assert local ref NEVER moves!
        ar_empty_m = root_dir / "ar-empty.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(ar_empty_m)], check=True, capture_output=True)
        ar_ws = cli_check("C07", "ar_refusal_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--pinned-remote", str(ar_empty_m), "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        ar_h0 = ar_ws["genesis"]
        ar_repo = P(ar_ws["workspace"]) / "store" / "authority.git"
        cli_check("C07", "adopt_refuse_empty_remote", "adopt-remote", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], "--expected", ar_h0, expected_rc=2, want_key="reason", want_val="REMOTE_UNINITIALIZED")
        require(git_ref_oid(ar_repo, live.LIVE_REF) == ar_h0, "ref unmoved on empty remote")
        cli_check("C07", "adopt_refuse_stale_expected", "adopt-remote", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], "--expected", ZERO, expected_rc=2, want_key="reason", want_val="STALE_AUTHORITY")
        require(git_ref_oid(ar_repo, live.LIVE_REF) == ar_h0, "R14 MUST_FIX #2: ref unmoved on stale expected")

        # Same-genesis diverged fork (local at epoch=2, remote at sibling epoch=3 off ar_h0) -> NON_FAST_FORWARD_REJECTED & reconcile REMOTE_PROBLEM (exit 2)!
        _, _, _, _, ar_cfg, ar_st = live.open_workspace(ar_ws["workspace"], ar_ws["identity_sha256"], ar_ws["root_id"], str(owner_k))
        ar_s0 = live.read_commit_state(ar_st, ar_h0, ar_cfg)
        ar_s_loc = copy.deepcopy(ar_s0); ar_s_loc["epoch"] = 2
        ar_loc_oid = ar_st.prepare(ar_h0, ar_s_loc, "same-genesis local fork")
        ar_s_rem = copy.deepcopy(ar_s0); ar_s_rem["epoch"] = 3
        ar_rem_oid = ar_st.prepare(ar_h0, ar_s_rem, "same-genesis remote fork")
        subprocess.run(["/usr/bin/git", "--git-dir", str(ar_repo), "update-ref", live.LIVE_REF, ar_loc_oid], check=True)
        subprocess.run(["/usr/bin/git", "--git-dir", str(ar_repo), "push", "--force", str(ar_empty_m), f"{ar_rem_oid}:{live.LIVE_REF}"], check=True, capture_output=True)
        cli_check("C07", "adopt_refuse_diverged", "adopt-remote", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], "--expected", ar_loc_oid, expected_rc=2, want_key="reason", want_val="NON_FAST_FORWARD_REJECTED")
        require(git_ref_oid(ar_repo, live.LIVE_REF) == ar_loc_oid, "ref unmoved on same-genesis diverged remote")
        rec_div = cli_check("C07", "reconcile_status_diverged", "reconcile", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], expected_rc=2, want_val="REMOTE_PROBLEM")
        require(rec_div["remote_sync_status"] == "DIVERGED" and rec_div["remote_verified"] is False, f"expected DIVERGED REMOTE_PROBLEM: {rec_div}")
        subprocess.run(["/usr/bin/git", "--git-dir", str(ar_repo), "update-ref", live.LIVE_REF, ar_h0], check=True)

        # Push a BADLY SIGNED child commit (signed by rogue_k on top of ar_h0) -> SIGNATURE_UNVERIFIED & reconcile REMOTE_PROBLEM (exit 2)!
        ar_tree = ar_st._git("rev-parse", ar_h0 + "^{tree}").stdout.decode("ascii").strip()
        bad_child = ar_st._raw([
            ar_st.git, "--git-dir=" + str(ar_st.repo),
            "-c", "gpg.format=ssh", "-c", "gpg.ssh.program=" + str(ar_st.ssh_keygen),
            "-c", "user.signingkey=" + str(rogue_k),
            "commit-tree", "-S", ar_tree, "-p", ar_h0, "-m", "badly signed remote child",
        ]).stdout.decode("ascii").strip()
        subprocess.run(["/usr/bin/git", "--git-dir", str(ar_repo), "push", "--force", str(ar_empty_m), f"{bad_child}:{live.LIVE_REF}"], check=True, capture_output=True)
        cli_check("C07", "adopt_refuse_bad_sig", "adopt-remote", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], "--expected", ar_h0, expected_rc=2, want_key="reason", want_val="SIGNATURE_UNVERIFIED")
        require(git_ref_oid(ar_repo, live.LIVE_REF) == ar_h0, "ref unmoved on bad-sig remote")
        rec_unv = cli_check("C07", "reconcile_status_unverified_remote", "reconcile", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], expected_rc=2, want_val="REMOTE_PROBLEM")
        require(rec_unv["remote_sync_status"] == "UNVERIFIED_REMOTE" and rec_unv["remote_verified"] is False and rec_unv["remote_error"] == "SIGNATURE_UNVERIFIED", f"expected UNVERIFIED_REMOTE REMOTE_PROBLEM: {rec_unv}")
        # R15 3b HOLD #9: CONCURRENT_LOCAL_WRITE_DETECTED during reconcile!
        orig_ex_cw = live.exact_remote_ref
        def move_local_mid_reconcile(st, rem, ref):
            val = orig_ex_cw(st, rem, ref)
            subprocess.run(["/usr/bin/git", "--git-dir", str(ar_repo), "update-ref", live.LIVE_REF, ar_loc_oid], check=True)
            return val
        live.exact_remote_ref = move_local_mid_reconcile
        try:
            expect_hold("C07", "reconcile_concurrent_local_write", lambda: live.cmd_reconcile(ar_ws["workspace"], ar_ws["identity_sha256"], ar_ws["root_id"]), "CONCURRENT_LOCAL_WRITE_DETECTED", ar_h0)
        finally:
            live.exact_remote_ref = orig_ex_cw
        subprocess.run(["/usr/bin/git", "--git-dir", str(ar_repo), "update-ref", live.LIVE_REF, ar_h0], check=True)

        # Unreachable remote -> adopt-remote refuses REMOTE_UNREACHABLE & reconcile returns LOCAL_STATE_ONLY (exit 0) with remote_ahead=UNKNOWN & remote_error!
        ar_moved = root_dir / "ar-empty-offline.git"
        ar_empty_m.rename(ar_moved)
        try:
            cli_check("C07", "adopt_refuse_unreachable", "adopt-remote", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], "--expected", ar_h0, expected_rc=2, want_key="reason", want_val="REMOTE_UNREACHABLE")
            require(git_ref_oid(ar_repo, live.LIVE_REF) == ar_h0, "ref unmoved on unreachable remote")
            rec_off = cli_check("C07", "reconcile_offline_unreachable", "reconcile", "--workspace", ar_ws["workspace"], "--identity-sha", ar_ws["identity_sha256"], "--expected-root", ar_ws["root_id"], expected_rc=0, want_val="LOCAL_STATE_ONLY")
            require(rec_off["remote_sync_status"] == "UNREACHABLE" and rec_off["remote_ahead"] == "UNKNOWN" and rec_off["remote_error"] == "REMOTE_UNREACHABLE" and rec_off["local_observed_head"] == ar_h0 and rec_off["remote_verified"] is False, f"offline reconcile mismatch: {rec_off}")
        finally:
            ar_moved.rename(ar_empty_m)

        # Mirror head logged with real git returncode after all 7 mutating commands on wsa (strict defaults: remote + HWM),
        # plus strict-default post-push recovery, HWM-ahead catch-up, adopt-remote HWM fork refusal, and restore-hwm cases!
        wsa_lock = P(wsa["workspace"]) / "store" / "authority.git" / (live.LIVE_REF + ".lock")
        wsa_lock.parent.mkdir(parents=True, exist_ok=True)
        wsa_lock.write_text("strict-lock\n")
        try:
            wsa_a1_eu = cli_check(
                "C07", "strict_default_post_push_fail",
                "admit-charge", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"],
                "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_q["head"],
                "--task-id", "race-task", "--reviewer", "studio-native-reviewer",
                "--packet-sha", sha(b"r2p"), "--scope-sha", sha(b"r2s"), "--hwm-file", str(cas_hwm),
                expected_rc=3, want_key="reason", want_val="EFFECT_UNKNOWN_LOCAL_AFTER_REMOTE_PUSH",
            )
        finally:
            if wsa_lock.exists():
                wsa_lock.unlink()
        require(wsa_a1_eu["status"] == "EFFECT_UNKNOWN", "exit 3 status is EFFECT_UNKNOWN")
        wsa_a1_head = wsa_a1_eu["successor"]
        wsa_a1_oid = wsa_a1_eu["occurrence_id"]
        check_mirror_head("mirror_2_admit", cas_mirror, wsa_a1_head)
        wsa_ad1 = cli_check("C07", "strict_default_adopt_remote", "adopt-remote", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--expected", wsa_q["head"], "--hwm-file", str(cas_hwm), want_val="ADOPTED_REMOTE_HEAD")
        require(wsa_ad1["head"] == wsa_a1_head and json.loads(cas_hwm.read_text())["last_head"] == wsa_a1_head, "strict adopt-remote advanced HWM")

        # R14 3a HOLD #4 & 3b HOLD #5: HWM-ahead catch-up + REWIND_DETECTED (exit 2) + adopt-remote HWM fork refusal!
        wsa_repo = P(wsa["workspace"]) / "store" / "authority.git"
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "update-ref", live.LIVE_REF, wsa_q["head"]], check=True)
        # First: push a valid sibling fork (epoch=7 off wsa_q["head"], missing HWM mark wsa_a1_head!) to cas_mirror -> adopt-remote MUST REFUSE before moving local ref, and reconcile flags REMOTE_REWIND_OR_FORK_DETECTED!
        _, _, _, _, wsa_cfg, wsa_st = live.open_workspace(wsa["workspace"], wsa["identity_sha256"], wsa["root_id"], str(owner_k))
        wsa_sq = copy.deepcopy(live.read_commit_state(wsa_st, wsa_q["head"], wsa_cfg)); wsa_sq["epoch"] = 7
        wsa_fork_oid = wsa_st.prepare(wsa_q["head"], wsa_sq, "valid sibling fork missing HWM")
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "push", "--force", str(cas_mirror), f"{wsa_fork_oid}:{live.LIVE_REF}"], check=True, capture_output=True)
        rec_rf = cli_check("C07", "reconcile_remote_missing_hwm", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="REWIND_DETECTED")
        require(rec_rf["remote_sync_status"] == "REMOTE_REWIND_OR_FORK_DETECTED" and rec_rf["remote_verified"] is False, f"remote missing HWM: {rec_rf}")
        cli_check("C07", "adopt_refuse_hwm_fork", "adopt-remote", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--expected", wsa_q["head"], "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="LOCAL_REWIND_OR_FORK_DETECTED")
        require(git_ref_oid(wsa_repo, live.LIVE_REF) == wsa_q["head"], "ref unmoved on HWM fork refusal")
        # Restore honest wsa_a1_head on cas_mirror -> reconcile returns REWIND_DETECTED (exit 2) WITH remote_verified=True & REMOTE_AHEAD, then adopt-remote catches up!
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "push", "--force", str(cas_mirror), f"{wsa_a1_head}:{live.LIVE_REF}"], check=True, capture_output=True)
        rec_hwm_ah = cli_check("C07", "reconcile_hwm_ahead_rewind_exit2", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="REWIND_DETECTED")
        require(rec_hwm_ah["local_hwm_status"] == "LOCAL_REWIND_DETECTED" and rec_hwm_ah["remote_sync_status"] == "REMOTE_AHEAD" and rec_hwm_ah["remote_verified"] is True, f"HWM-ahead reconcile: {rec_hwm_ah}")
        wsa_ad_hwm = cli_check("C07", "adopt_remote_hwm_ahead_ok", "adopt-remote", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--expected", wsa_q["head"], "--hwm-file", str(cas_hwm), want_val="ADOPTED_REMOTE_HEAD")
        require(wsa_ad_hwm["head"] == wsa_a1_head, "HWM-ahead adopt-remote succeeded")

        # R15 MUST_FIX #1 + HOLDs + R16 3a HOLD #1-#3 & 3b HOLD #1-#3:
        # 1) Only remote rewound (local at wsa_a1_head, mirror rewound to wsa_q["head"]) -> reconcile returns REMOTE_PROBLEM (exit 2), REMOTE_REWIND_OR_FORK_DETECTED, remote_verified=False!
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "push", "--force", str(cas_mirror), f"{wsa_q['head']}:{live.LIVE_REF}"], check=True, capture_output=True)
        rec_rem_rw = cli_check("C07", "reconcile_remote_only_rewound", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="REMOTE_PROBLEM")
        require(rec_rem_rw["remote_sync_status"] == "REMOTE_REWIND_OR_FORK_DETECTED" and rec_rem_rw["remote_verified"] is False, f"rewound remote must not be verified: {rec_rem_rw}")
        # R16 3a HOLD #1 + R17 MUST_FIX #1: proven rewind/fork takes precedence over BOTH refused AND stalled (TimeoutExpired) fetch -> REMOTE_PROBLEM!
        orig_fetch_fn = live._fetch_remote_objects
        live._fetch_remote_objects = lambda *a, **kw: False
        try:
            t0 = time.monotonic()
            rec_ff_rw = live.cmd_reconcile(wsa["workspace"], wsa["identity_sha256"], wsa["root_id"], hwm_path=str(cas_hwm))
            require(
                rec_ff_rw["status"] == "REMOTE_PROBLEM"
                and rec_ff_rw["remote_sync_status"] == "REMOTE_REWIND_OR_FORK_DETECTED"
                and rec_ff_rw["remote_error"] == "REMOTE_FETCH_FAILED"
                and rec_ff_rw["remote_verified"] is False,
                f"failed fetch must not mask proven rewind: {rec_ff_rw}",
            )
            log_sub("C07", "reconcile_failed_fetch_with_proven_rewind", "REMOTE_PROBLEM", rec_ff_rw["status"], None, rec_ff_rw["local_observed_head"], t0)
        finally:
            live._fetch_remote_objects = orig_fetch_fn
        def _stall_fetch(*a, **kw):
            raise subprocess.TimeoutExpired(cmd=["git", "fetch"], timeout=30)
        live._fetch_remote_objects = _stall_fetch
        try:
            t0 = time.monotonic()
            rec_st_rw = live.cmd_reconcile(wsa["workspace"], wsa["identity_sha256"], wsa["root_id"], hwm_path=str(cas_hwm))
            require(
                rec_st_rw["status"] == "REMOTE_PROBLEM"
                and rec_st_rw["remote_sync_status"] == "REMOTE_REWIND_OR_FORK_DETECTED"
                and rec_st_rw["remote_error"] == "REMOTE_FETCH_FAILED"
                and rec_st_rw["remote_verified"] is False,
                f"stalled fetch must not mask proven rewind: {rec_st_rw}",
            )
            log_sub("C07", "reconcile_stalled_fetch_timeout_with_proven_rewind", "REMOTE_PROBLEM", rec_st_rw["status"], None, rec_st_rw["local_observed_head"], t0)
        finally:
            live._fetch_remote_objects = orig_fetch_fn
        # Under strict remote policy, restore-hwm refuses older remote AND refuses wiped/empty remote when chain len > 1 — WITH AND WITHOUT --accept-unverified-head!
        cas_hwm.unlink()
        cli_check("C07", "restore_hwm_strict_refuse_older_remote", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="REMOTE_REWIND_OR_FORK_DETECTED")
        cli_check("C07", "restore_hwm_strict_refuse_older_with_flag", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), "--accept-unverified-head", expected_rc=2, want_key="reason", want_val="REMOTE_REWIND_OR_FORK_DETECTED")
        require(not cas_hwm.exists(), "no HWM written on older-remote refusal")
        subprocess.run(["/usr/bin/git", "--git-dir", str(cas_mirror), "update-ref", "-d", live.LIVE_REF], check=True)
        cli_check("C07", "restore_hwm_strict_refuse_wiped_remote", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="REMOTE_REWIND_OR_FORK_DETECTED")
        cli_check("C07", "restore_hwm_strict_refuse_wiped_with_flag", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), "--accept-unverified-head", expected_rc=2, want_key="reason", want_val="REMOTE_REWIND_OR_FORK_DETECTED")
        require(not cas_hwm.exists(), "no HWM written on wiped-remote refusal")
        # R15 3b HOLD #8: diverged restore-hwm refused & creates NO HWM file!
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "push", "--force", str(cas_mirror), f"{wsa_fork_oid}:{live.LIVE_REF}"], check=True, capture_output=True)
        cli_check("C07", "restore_hwm_refuse_diverged", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="NON_FAST_FORWARD_REJECTED")
        require(not cas_hwm.exists(), "no HWM written on diverged refusal")
        # Restore honest wsa_a1_head on cas_mirror -> check HWM_MISSING + REMOTE_AHEAD sets remote_verified=False!
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "push", "--force", str(cas_mirror), f"{wsa_a1_head}:{live.LIVE_REF}"], check=True, capture_output=True)
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "update-ref", live.LIVE_REF, wsa_q["head"]], check=True)
        rec_hm_ah = cli_check("C07", "reconcile_hwm_missing_remote_ahead_unverified", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="HWM_MISSING_LOCAL_STATE")
        require(rec_hm_ah["remote_sync_status"] == "REMOTE_AHEAD" and rec_hm_ah["remote_verified"] is False, f"HWM missing + remote ahead must be unverified: {rec_hm_ah}")
        # R16 3b HOLD #2: stale --expected in restore-hwm while local is rewound and mark is missing -> STALE_AUTHORITY, no HWM file created!
        cli_check("C07", "restore_hwm_stale_head_rewound", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="STALE_AUTHORITY")
        require(not cas_hwm.exists(), "no HWM written on stale-head refusal")
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "update-ref", live.LIVE_REF, wsa_a1_head], check=True)

        # Lost HWM recovery: reconcile prints heads (HWM_MISSING_LOCAL_STATE exit 2) with remote_verified=False on IN_SYNC, restore-hwm handles behind-remote, level, strict 1-commit empty, no-remote opt-in, and inactive owner!
        rec_hm = cli_check("C07", "reconcile_hwm_missing_prints_head", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="HWM_MISSING_LOCAL_STATE")
        require(rec_hm["local_observed_head"] == wsa_a1_head and rec_hm["remote_observed_head"] == wsa_a1_head and rec_hm["remote_sync_status"] == "IN_SYNC" and rec_hm["remote_verified"] is False, f"reconcile prints heads + unverified IN_SYNC when HWM missing: {rec_hm}")
        # R16 OPTIONAL: reconcile HWM_REQUIRED, HWM_PATH_PIN_MISMATCH, HWM_DAMAGED_LOCAL_STATE (exit 2 with heads), and HWM_WRITE_FAILED_LOCAL_STATE (exit 2 with heads)
        cli_check("C07", "reconcile_hwm_required", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], expected_rc=2, want_key="reason", want_val="HWM_REQUIRED")
        cli_check("C07", "reconcile_hwm_path_pin_mismatch", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(hwm_dir / "wrong_reconcile.json"), expected_rc=2, want_key="reason", want_val="HWM_PATH_PIN_MISMATCH")
        cas_hwm.write_bytes(b"corrupt-not-json"); cas_hwm.chmod(0o600)
        rec_dmg = cli_check("C07", "reconcile_hwm_damaged_prints_head", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="HWM_DAMAGED_LOCAL_STATE")
        require(rec_dmg["local_hwm_status"] == "HWM_DAMAGED" and rec_dmg["local_observed_head"] == wsa_a1_head and rec_dmg["remote_verified"] is False, f"damaged HWM reconcile: {rec_dmg}")
        cas_hwm.unlink()
        cli_check("C07", "status_fails_after_hwm_lost", "status", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="HWM_MISSING")
        cli_check("C07", "restore_hwm_wrong_key", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(rogue_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="COORDINATOR_KEY_MISMATCH")
        cli_check("C07", "restore_hwm_wrong_path", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(hwm_dir / "other_path.json"), expected_rc=2, want_key="reason", want_val="HWM_PATH_PIN_MISMATCH")
        # Local BEHIND remote + lost HWM (old backup on new disk): restore-hwm replays remote chain & sets HWM to remote head (wsa_a1_head), then adopt-remote catches up!
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "update-ref", live.LIVE_REF, wsa_q["head"]], check=True)
        rh_beh = cli_check("C07", "restore_hwm_local_behind_remote", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_q["head"], "--hwm-file", str(cas_hwm), want_val="HWM_RESTORED")
        require(rh_beh["head_verified_by"] == "PINNED_REMOTE_AHEAD" and rh_beh["head"] == wsa_a1_head and rh_beh["restore_log_written"] is True and json.loads(cas_hwm.read_text())["last_head"] == wsa_a1_head, f"behind restore-hwm: {rh_beh}")
        cli_check("C07", "adopt_after_behind_restore_hwm", "adopt-remote", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--expected", wsa_q["head"], "--hwm-file", str(cas_hwm), want_val="ADOPTED_REMOTE_HEAD")
        # Level sync restore-hwm + HWM_ALREADY_EXISTS refusal + signed restore audit log verification!
        cas_hwm.unlink()
        rh_lvl = cli_check("C07", "restore_hwm_ok", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), want_val="HWM_RESTORED")
        require(rh_lvl["head_verified_by"] == "PINNED_REMOTE_IN_SYNC" and rh_lvl["restore_log_written"] is True and json.loads(cas_hwm.read_text())["last_head"] == wsa_a1_head, "level restore-hwm verified")
        restore_log_file = cas_hwm.parent / (cas_hwm.name + ".restore.log.jsonl")
        require(restore_log_file.is_file() and (stat.S_IMODE(restore_log_file.stat().st_mode) & 0o077) == 0, "restore log file private")
        last_rlog = json.loads(restore_log_file.read_text("utf-8").splitlines()[-1])
        live.verify_sshsig_receipt(last_rlog["record"], last_rlog["signature"].encode("ascii"), "owner-signer", owner_pub, namespace="pactweft-r5-hwm-restore")
        require(last_rlog["record"]["head_verified_by"] == "PINNED_REMOTE_IN_SYNC", "restore log signed head_verified_by")
        cli_check("C07", "restore_hwm_refuse_exists", "restore-hwm", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="HWM_ALREADY_EXISTS")

        # R16 3b HOLD #3: wiped strict remote in reconcile (multi-commit chain -> REMOTE_PROBLEM exit 2, then restore mirror ref)!
        subprocess.run(["/usr/bin/git", "--git-dir", str(cas_mirror), "update-ref", "-d", live.LIVE_REF], check=True)
        rec_wiped = cli_check("C07", "reconcile_strict_wiped_remote", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="REMOTE_PROBLEM")
        require(rec_wiped["remote_sync_status"] == "REMOTE_UNINITIALIZED" and rec_wiped["remote_verified"] is False, f"wiped strict remote reconcile: {rec_wiped}")
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "push", str(cas_mirror), f"{wsa_a1_head}:{live.LIVE_REF}"], check=True, capture_output=True)
        # R16 OPTIONAL: reconcile REMOTE_INVALID -> REMOTE_PROBLEM + remote_verified=False!
        orig_ex_inv = live.exact_remote_ref
        live.exact_remote_ref = lambda *a, **kw: (_ for _ in ()).throw(live.Hold("REMOTE_REF_AMBIGUOUS"))
        try:
            t0 = time.monotonic()
            rec_inv = live.cmd_reconcile(wsa["workspace"], wsa["identity_sha256"], wsa["root_id"], hwm_path=str(cas_hwm))
            require(rec_inv["status"] == "REMOTE_PROBLEM" and rec_inv["remote_sync_status"] == "REMOTE_INVALID" and rec_inv["remote_verified"] is False and rec_inv["remote_error"] == "REMOTE_REF_AMBIGUOUS", f"REMOTE_INVALID reconcile: {rec_inv}")
            log_sub("C07", "reconcile_remote_invalid", "REMOTE_PROBLEM", rec_inv["status"], None, rec_inv["local_observed_head"], t0)
        finally:
            live.exact_remote_ref = orig_ex_inv

        # R16 OPTIONAL: reconcile offline + rewound -> REWIND_DETECTED (exit 2), NOT LOCAL_STATE_ONLY!
        subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "update-ref", live.LIVE_REF, wsa_q["head"]], check=True)
        cas_mirror_tmp = root_dir / "cas-mirror-offline-tmp.git"
        cas_mirror.rename(cas_mirror_tmp)
        try:
            rec_off_rw = cli_check("C07", "reconcile_offline_and_rewound", "reconcile", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--hwm-file", str(cas_hwm), expected_rc=2, want_val="REWIND_DETECTED")
            require(rec_off_rw["local_hwm_status"] == "LOCAL_REWIND_DETECTED" and rec_off_rw["remote_sync_status"] == "UNREACHABLE", f"offline + rewound: {rec_off_rw}")
        finally:
            cas_mirror_tmp.rename(cas_mirror)
            subprocess.run(["/usr/bin/git", "--git-dir", str(wsa_repo), "update-ref", live.LIVE_REF, wsa_a1_head], check=True)

        # R16 3a HOLD #3 & 3b HOLD #3 (genesis-only empty strict remote) + HWM_LINK_UNSUPPORTED preflight + HWM_ALREADY_EXISTS link race!
        gen_mirror = root_dir / "gen-strict-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(gen_mirror)], check=True, capture_output=True)
        gen_hwm = hwm_dir / "gen_strict_hwm.json"
        # Preflight hard-link unsupported refusal BEFORE init moves any ref!
        orig_os_link = os.link
        os.link = lambda s, d: (_ for _ in ()).throw(OSError("EXDEV_SIMULATED"))
        try:
            expect_hold("C07", "hwm_link_unsupported_init", lambda: live.cmd_init_authority(str(parent), str(inv_path), inv_sha, str(owner_k), ARCHIVE_SHA, 2, pinned_remote=str(gen_mirror), hwm_path=str(gen_hwm)), "HWM_LINK_UNSUPPORTED")
        finally:
            os.link = orig_os_link
        gen_ws = cli_check("C07", "strict_gen_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--pinned-remote", str(gen_mirror), "--hwm-file", str(gen_hwm), want_val="LIVE_AUTHORITY_INITIALIZED")
        rec_gen_empty = cli_check("C07", "reconcile_strict_empty_genesis", "reconcile", "--workspace", gen_ws["workspace"], "--identity-sha", gen_ws["identity_sha256"], "--expected-root", gen_ws["root_id"], "--hwm-file", str(gen_hwm), expected_rc=0, want_val="RECONCILED_LIVE_STATE")
        require(rec_gen_empty["remote_sync_status"] == "REMOTE_UNINITIALIZED" and rec_gen_empty["remote_verified"] is False, f"strict genesis empty reconcile: {rec_gen_empty}")
        gen_hwm.unlink()
        cli_check("C07", "restore_hwm_strict_genesis_empty_refused", "restore-hwm", "--workspace", gen_ws["workspace"], "--identity-sha", gen_ws["identity_sha256"], "--expected-root", gen_ws["root_id"], "--signer-key", str(owner_k), "--expected", gen_ws["genesis"], "--hwm-file", str(gen_hwm), expected_rc=2, want_key="reason", want_val="UNVERIFIED_HEAD_CONFIRMATION_REQUIRED")
        require(not gen_hwm.exists(), "no HWM written on strict 1-commit empty without flag")
        rh_ge = cli_check("C07", "restore_hwm_strict_genesis_empty_optin", "restore-hwm", "--workspace", gen_ws["workspace"], "--identity-sha", gen_ws["identity_sha256"], "--expected-root", gen_ws["root_id"], "--signer-key", str(owner_k), "--expected", gen_ws["genesis"], "--hwm-file", str(gen_hwm), "--accept-unverified-head", want_val="HWM_RESTORED")
        require(rh_ge["head_verified_by"] == "NONE" and rh_ge["restore_log_written"] is True and json.loads(gen_hwm.read_text())["last_head"] == gen_ws["genesis"], f"strict 1-commit empty opt-in: {rh_ge}")
        # Simulate os.link FileExistsError race (mark created between check and link -> HWM_ALREADY_EXISTS)
        gen_hwm.unlink()
        orig_link_race = os.link
        def race_link(s, d):
            P(d).write_bytes(b"race-winner")
            return orig_link_race(s, d)
        _, _, _, g_act, g_cfg, g_st = live.open_workspace(gen_ws["workspace"], gen_ws["identity_sha256"], gen_ws["root_id"])
        g_chain, g_state = live._replay_chain_from_oid(g_st, gen_ws["genesis"], gen_ws["genesis"], g_cfg, g_act)
        os.link = race_link
        try:
            expect_hold("C07", "hwm_link_race_already_exists", lambda: live.check_and_advance_hwm(str(gen_hwm), gen_ws["root_id"], live.LIVE_REF, g_chain, g_state, update=True, create_ok=True, require_hwm=True, expected_hwm_path_sha=g_cfg["hwm_path_sha256"], workspace_dir=P(gen_ws["workspace"])), "HWM_ALREADY_EXISTS")
        finally:
            os.link = orig_link_race
            gen_hwm.unlink(missing_ok=True)

        # R16 OPTIONAL + R17 MUST_FIX #2: reconcile HWM_WRITE_FAILED_LOCAL_STATE (read-only lock file + dir-fsync EffectUnknown on mark advance -> exit 2 with heads)!
        ro_hwm_dir = root_dir / "ro_hwm_dir"; ro_hwm_dir.mkdir(mode=0o700)
        ro_hwm = ro_hwm_dir / "ro.json"
        ro_ws = cli_check("C07", "ro_hwm_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--allow-local-only-no-remote-cas", "--hwm-file", str(ro_hwm), want_val="LIVE_AUTHORITY_INITIALIZED")
        ro_lock = ro_hwm_dir / (ro_hwm.name + ".lock")
        ro_lock.chmod(0o400)
        try:
            rec_wf = cli_check("C07", "reconcile_hwm_write_failed_prints_head", "reconcile", "--workspace", ro_ws["workspace"], "--identity-sha", ro_ws["identity_sha256"], "--expected-root", ro_ws["root_id"], "--hwm-file", str(ro_hwm), expected_rc=2, want_val="HWM_WRITE_FAILED_LOCAL_STATE")
            require(rec_wf["local_hwm_status"] == "HWM_WRITE_FAILED" and rec_wf["local_observed_head"] == ro_ws["genesis"], f"write-failed HWM reconcile: {rec_wf}")
        finally:
            ro_lock.chmod(0o600)
        # R17 MUST_FIX #2: mark behind local head + dir os.fsync raises OSError -> EFFECT_UNKNOWN_HWM_DIR_FSYNC caught by reconcile as HWM_WRITE_FAILED_LOCAL_STATE with heads & remote_verified=False!
        cas_hwm_backup = cas_hwm.read_bytes()
        older_hwm = json.loads(cas_hwm_backup.decode("utf-8"))
        older_hwm["min_chain_len"] = 2; older_hwm["min_admitted"] = 0; older_hwm["min_charged"] = 0; older_hwm["last_head"] = wsa_q["head"]
        cas_hwm.write_bytes(wire(older_hwm)); cas_hwm.chmod(0o600)
        orig_os_fsync = os.fsync
        def _fail_dir_fsync(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError("EIO_DIR_FSYNC_SIMULATED")
            return orig_os_fsync(fd)
        os.fsync = _fail_dir_fsync
        try:
            t0 = time.monotonic()
            rec_dfs = live.cmd_reconcile(wsa["workspace"], wsa["identity_sha256"], wsa["root_id"], hwm_path=str(cas_hwm))
            require(
                rec_dfs["status"] == "HWM_WRITE_FAILED_LOCAL_STATE"
                and rec_dfs["local_hwm_status"] == "HWM_WRITE_FAILED"
                and rec_dfs["local_observed_head"] == wsa_a1_head
                and rec_dfs["remote_observed_head"] == wsa_a1_head
                and rec_dfs["remote_verified"] is False,
                f"dir-fsync failure must be caught as HWM_WRITE_FAILED_LOCAL_STATE with heads: {rec_dfs}",
            )
            log_sub("C07", "reconcile_hwm_dir_fsync_failure_prints_head", "HWM_WRITE_FAILED_LOCAL_STATE", rec_dfs["status"], None, rec_dfs["local_observed_head"], t0)
        finally:
            os.fsync = orig_os_fsync
            cas_hwm.write_bytes(cas_hwm_backup); cas_hwm.chmod(0o600)

        # No-pinned-remote restore-hwm (refused without --accept-unverified-head; succeeds with flag & reports head_verified_by=NONE) + inactive-owner refusal!
        nr_hwm = hwm_dir / "no_remote_hwm.json"
        nr_ws = cli_check("C07", "no_remote_hwm_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--allow-local-only-no-remote-cas", "--hwm-file", str(nr_hwm), want_val="LIVE_AUTHORITY_INITIALIZED")
        nr_hwm.unlink()
        cli_check("C07", "restore_hwm_no_remote_refused", "restore-hwm", "--workspace", nr_ws["workspace"], "--identity-sha", nr_ws["identity_sha256"], "--expected-root", nr_ws["root_id"], "--signer-key", str(owner_k), "--expected", nr_ws["genesis"], "--hwm-file", str(nr_hwm), expected_rc=2, want_key="reason", want_val="REMOTE_UNPINNED")
        rh_nr = cli_check("C07", "restore_hwm_no_remote_optin", "restore-hwm", "--workspace", nr_ws["workspace"], "--identity-sha", nr_ws["identity_sha256"], "--expected-root", nr_ws["root_id"], "--signer-key", str(owner_k), "--expected", nr_ws["genesis"], "--hwm-file", str(nr_hwm), "--accept-unverified-head", want_val="HWM_RESTORED")
        require(rh_nr["head_verified_by"] == "NONE" and json.loads(nr_hwm.read_text())["last_head"] == nr_ws["genesis"], "unverified restore-hwm opt-in")
        # Revoke owner (zero active work), delete HWM, verify restore-hwm refuses inactive owner!
        nr_rev = cli_check("C07", "revoke_owner_idle_for_restore_test", "revoke-key", "--workspace", nr_ws["workspace"], "--identity-sha", nr_ws["identity_sha256"], "--expected-root", nr_ws["root_id"], "--signer-key", str(owner_k), "--expected", nr_ws["genesis"], "--actor", "owner-signer", "--status", "REVOKED", "--hwm-file", str(nr_hwm), want_val="KEY_STATUS_UPDATED")
        nr_hwm.unlink()
        cli_check("C07", "restore_hwm_inactive_owner_refused", "restore-hwm", "--workspace", nr_ws["workspace"], "--identity-sha", nr_ws["identity_sha256"], "--expected-root", nr_ws["root_id"], "--signer-key", str(owner_k), "--expected", nr_rev["head"], "--hwm-file", str(nr_hwm), "--accept-unverified-head", expected_rc=2, want_key="reason", want_val="OWNER_KEY_NOT_ACTIVE")

        # Direct pre-push _commit_successor check: invalid transition refused BEFORE remote push, mirror head unmoved!
        _, _, _, wsa_act2, wsa_cfg2, wsa_st2 = live.open_workspace(wsa["workspace"], wsa["identity_sha256"], wsa["root_id"], str(owner_k))
        bad_pre_st = copy.deepcopy(live.read_commit_state(wsa_st2, wsa_a1_head, wsa_cfg2))
        bad_pre_st["epoch"] = 0
        bad_pre_oid = wsa_st2.prepare(wsa_a1_head, bad_pre_st, "bad pre-push transition")
        expect_hold("C07", "pre_push_validate_transition_blocks_push", lambda: live._commit_successor(wsa_st2, live.LIVE_REF, wsa_a1_head, bad_pre_oid, wsa["genesis"], wsa_cfg2, wsa_act2, bad_pre_st, enforce_remote=True, pinned_remote=str(cas_mirror), hwm_path=str(cas_hwm), workspace_dir=P(wsa["workspace"])), "EPOCH_DECREASED", bad_pre_oid)
        check_mirror_head("mirror_unmoved_pre_push_reject", cas_mirror, wsa_a1_head)

        # Command 3/7: settle
        wsa_r1 = make_receipt(wsa["root_id"], wsa_a1_oid, wsa_a1_head, "race-task", "studio-native-reviewer", sha(b"r2p"), sha(b"r2s"), "r3ev", "PASS")
        wsa_r1p, wsa_r1s = root_dir / "wsa_r1.json", root_dir / "wsa_r1.sig"; wsa_r1p.write_bytes(wire(wsa_r1)); wsa_r1s.write_bytes(live.sign_sshsig_receipt(wsa_r1, studio_k))
        wsa_s1 = cli_check("C07", "remote_3_settle", "settle", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a1_head, "--receipt", str(wsa_r1p), "--receipt-sha", sha(wire(wsa_r1)), "--sig", str(wsa_r1s), "--hwm-file", str(cas_hwm), want_val="SETTLED_PASS")
        check_mirror_head("mirror_3_settle", cas_mirror, wsa_s1["head"])
        wsa_a2 = cli_check("C07", "remote_admit2", "admit-charge", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_s1["head"], "--task-id", "rev-task", "--reviewer", "windows-native-reviewer", "--packet-sha", sha(b"r4p"), "--scope-sha", sha(b"r4s"), "--hwm-file", str(cas_hwm), want_val="ADMITTED_AND_CHARGED")
        # Command 4/7: revoke-key (also verify depleted-role roster_warning!)
        wsa_rev = cli_check("C07", "remote_4_revoke", "revoke-key", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_a2["head"], "--actor", "windows-native-reviewer", "--status", "REVOKED", "--hwm-file", str(cas_hwm), want_val="KEY_STATUS_UPDATED")
        require(wsa_rev.get("roster_warning") == "REVIEWER_HOST_ROLE_DEPLETED_USE_ROLLBACK_IF_HOLD_CANNOT_BE_RELEASED", f"expected roster_warning: {wsa_rev}")
        check_mirror_head("mirror_4_revoke", cas_mirror, wsa_rev["head"])
        # R16 OPTIONAL (restored assertion #2): admit-charge refuses a revoked reviewer at the CLI!
        cli_check("C07", "admit_revoked_reviewer_cli", "admit-charge", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_rev["head"], "--task-id", "rev-task", "--reviewer", "windows-native-reviewer", "--packet-sha", sha(b"rvp"), "--scope-sha", sha(b"rvs"), "--hwm-file", str(cas_hwm), expected_rc=2, want_key="reason", want_val="KEY_STATUS_REVOKED")
        # Command 5/7: advance-epoch
        wsa_ep = cli_check("C07", "remote_5_epoch", "advance-epoch", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_rev["head"], "--new-epoch", "2", "--hwm-file", str(cas_hwm), want_val="EPOCH_ADVANCED")
        check_mirror_head("mirror_5_epoch", cas_mirror, wsa_ep["head"])
        # Command 6/7: hold-revoked
        wsa_hr = cli_check("C07", "remote_6_hold_revoked", "hold-revoked", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_ep["head"], "--occurrence-id", wsa_a2["occurrence_id"], "--reason", "REVIEWER_KEY_REVOKED_REMOTE", "--hwm-file", str(cas_hwm), want_val="HOLD_REVOKED")
        check_mirror_head("mirror_6_hold_revoked", cas_mirror, wsa_hr["head"])
        # Command 7/7: rollback
        wsa_rb = cli_check("C07", "remote_7_rollback", "rollback", "--workspace", wsa["workspace"], "--identity-sha", wsa["identity_sha256"], "--expected-root", wsa["root_id"], "--signer-key", str(owner_k), "--expected", wsa_hr["head"], "--reason", "REMOTE_ALL7_RB", "--hwm-file", str(cas_hwm), want_val="ROLLED_BACK")
        check_mirror_head("mirror_7_rollback", cas_mirror, wsa_rb["head"])

        # CLI --require-remote-cas flag on admit-charge in a waived workspace
        flag_mirror = root_dir / "flag-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(flag_mirror)], check=True, capture_output=True)
        fw = cli_check("C07", "flag_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--pinned-remote", str(flag_mirror), "--allow-local-only-no-remote-cas", "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        fq = cli_check("C07", "flag_reload", "reload-queue", "--workspace", fw["workspace"], "--identity-sha", fw["identity_sha256"], "--expected-root", fw["root_id"], "--signer-key", str(owner_k), "--expected", fw["genesis"], "--task", "flag-task", want_val="QUEUE_RELOADED")
        cli_check("C07", "flag_require_remote_cas", "admit-charge", "--workspace", fw["workspace"], "--identity-sha", fw["identity_sha256"], "--expected-root", fw["root_id"], "--signer-key", str(owner_k), "--expected", fq["head"], "--task-id", "flag-task", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"fp"), "--scope-sha", sha(b"fs"), "--require-remote-cas", expected_rc=2, want_key="reason", want_val="REMOTE_CAS_PRECHECK_STALE")

        # =====================================================================
        # C08: Row 13 key expiry, owner-key active-work guard, hold-revoked CLI refusals,
        #      settle-after-revocation, and distinct-verifier release
        # =====================================================================
        exp_ws = cli_check("C08", "exp_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--allow-local-only-no-remote-cas", "--allow-no-hwm", "--key-expiry", "windows-native-reviewer=1", "--key-expiry", "owner-signer=1", want_val="LIVE_AUTHORITY_INITIALIZED")
        ews, eid, eh0, erid = exp_ws["workspace"], exp_ws["identity_sha256"], exp_ws["genesis"], exp_ws["root_id"]
        eq = cli_check("C08", "exp_reload", "reload-queue", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", eh0, "--task", "t-exp", "--task", "t-rev-inflight", want_val="QUEUE_RELOADED")
        ea = cli_check("C08", "exp_admit", "admit-charge", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", eq["head"], "--task-id", "t-rev-inflight", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"rp"), "--scope-sha", sha(b"rs"), want_val="ADMITTED_AND_CHARGED")
        # Section 7 OPTIONAL 13 owner key: active work blocks revoking owner-signer, expiring via advance-epoch, OR expiring via cmd_revoke_key(..., advance_epoch=1)!
        cli_check("C08", "owner_revoke_blocked_active_work", "revoke-key", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", ea["head"], "--actor", "owner-signer", "--status", "REVOKED", expected_rc=2, want_key="reason", want_val="ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION")
        cli_check("C08", "owner_epoch_expire_blocked_active_work", "advance-epoch", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", ea["head"], "--new-epoch", "2", expected_rc=2, want_key="reason", want_val="ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION")
        expect_hold("C08", "owner_expire_via_revoke_key_advance_epoch", lambda: live.cmd_revoke_key(ews, eid, erid, str(owner_k), ea["head"], "mini-qa-reviewer", "REVOKED", advance_epoch=1), "ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION", ea["head"])
        # Section 8 OPTIONAL hold-revoked CLI refusal #1: still-active reviewer refused!
        cli_check("C08", "hold_revoked_still_active_refused", "hold-revoked", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", ea["head"], "--occurrence-id", ea["occurrence_id"], expected_rc=2, want_key="reason", want_val="REVIEWER_STILL_ACTIVE_FOR_HOLD_REVOKED")
        erev = cli_check("C08", "revoke_studio", "revoke-key", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", ea["head"], "--actor", "studio-native-reviewer", "--status", "REVOKED", want_val="KEY_STATUS_UPDATED")
        rev_rec = make_receipt(erid, ea["occurrence_id"], erev["head"], "t-rev-inflight", "studio-native-reviewer", sha(b"rp"), sha(b"rs"), "rev-after-admit", "PASS")
        rr_p, rr_s = root_dir / "rr.json", root_dir / "rr.sig"; rr_p.write_bytes(wire(rev_rec)); rr_s.write_bytes(live.sign_sshsig_receipt(rev_rec, studio_k))
        cli_check("C08", "settle_revoked_after_admit", "settle", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", erev["head"], "--receipt", str(rr_p), "--receipt-sha", sha(wire(rev_rec)), "--sig", str(rr_s), expected_rc=2, want_key="reason", want_val="KEY_STATUS_REVOKED")
        ehr = cli_check("C08", "hold_revoked_ok", "hold-revoked", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", erev["head"], "--occurrence-id", ea["occurrence_id"], "--reason", "STUDIO_KEY_REVOKED", want_val="HOLD_REVOKED")
        # Section 8 OPTIONAL hold-revoked CLI refusal #2: occurrence no longer CHARGED_IN_FLIGHT refused!
        cli_check("C08", "hold_revoked_not_inflight_refused", "hold-revoked", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", ehr["head"], "--occurrence-id", ea["occurrence_id"], expected_rc=2, want_key="reason", want_val="OCCURRENCE_NOT_IN_FLIGHT")
        rel_rec = make_receipt(erid, ea["occurrence_id"], ehr["head"], "t-rev-inflight", "mini-qa-reviewer", sha(b"rp"), sha(b"rs"), "mini-rel", "PASS", effects=True, custody=True)
        rl_p, rl_s = root_dir / "rl.json", root_dir / "rl.sig"; rl_p.write_bytes(wire(rel_rec)); rl_s.write_bytes(live.sign_sshsig_receipt(rel_rec, mini_k))
        esel = cli_check("C08", "hold_revoked_settled_by_mini", "settle", "--workspace", ews, "--identity-sha", eid, "--expected-root", erid, "--signer-key", str(owner_k), "--expected", ehr["head"], "--receipt", str(rl_p), "--receipt-sha", sha(wire(rel_rec)), "--sig", str(rl_s), want_val="SETTLED_PASS")
        require(esel["verifier_actor"] == "mini-qa-reviewer", "distinct verifier")

        # Separate workspace for reviewer key expiry (without owner expiry so owner can advance epoch cleanly)
        exp2 = cli_check("C08", "exp2_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--allow-local-only-no-remote-cas", "--allow-no-hwm", "--key-expiry", "windows-native-reviewer=1", want_val="LIVE_AUTHORITY_INITIALIZED")
        e2q = cli_check("C08", "exp2_reload", "reload-queue", "--workspace", exp2["workspace"], "--identity-sha", exp2["identity_sha256"], "--expected-root", exp2["root_id"], "--signer-key", str(owner_k), "--expected", exp2["genesis"], "--task", "t-exp2", want_val="QUEUE_RELOADED")
        e2ep = cli_check("C08", "exp2_epoch2", "advance-epoch", "--workspace", exp2["workspace"], "--identity-sha", exp2["identity_sha256"], "--expected-root", exp2["root_id"], "--signer-key", str(owner_k), "--expected", e2q["head"], "--new-epoch", "2", want_val="EPOCH_ADVANCED")
        cli_check("C08", "exp2_admit_expired", "admit-charge", "--workspace", exp2["workspace"], "--identity-sha", exp2["identity_sha256"], "--expected-root", exp2["root_id"], "--signer-key", str(owner_k), "--expected", e2ep["head"], "--task-id", "t-exp2", "--reviewer", "windows-native-reviewer", "--packet-sha", sha(b"e2p"), "--scope-sha", sha(b"e2s"), expected_rc=2, want_key="reason", want_val="KEY_EXPIRED")

        # =====================================================================
        # C09: Row 25c fault injection on ALL 7 mutating commands + restored R11
        #      local two-writer CAS race & show-ref TimeoutExpired + real CLI exit 3
        # =====================================================================
        fi = live.cmd_init_authority(str(parent), str(inv_path), inv_sha, str(owner_k), ARCHIVE_SHA, 2, require_remote_cas_before_admit=False, require_hwm=False)
        fws, fid, fh0, frid = fi["workspace"], fi["identity_sha256"], fi["genesis"], fi["root_id"]
        def run_rb_fault(cid, call_fn):
            orig_v = live.verify_live_chain
            calls = {"n": 0}
            def fault_second(*a, **kw):
                calls["n"] += 1
                if calls["n"] == 2:
                    raise subprocess.TimeoutExpired(cmd="git readback", timeout=15)
                return orig_v(*a, **kw)
            live.verify_live_chain = fault_second
            try:
                return expect_eu("C09", cid, call_fn, "EFFECT_UNKNOWN_POST_COMMIT_READBACK")
            finally:
                live.verify_live_chain = orig_v

        fh1 = run_rb_fault("fi_reload", lambda: live.cmd_reload_queue(fws, fid, frid, str(owner_k), fh0, ["fi-t1", "fi-t2"])).details["successor"]
        eu_ac = run_rb_fault("fi_admit", lambda: live.cmd_admit_charge(fws, fid, frid, str(owner_k), fh1, "fi-t1", "studio-native-reviewer", sha(b"fp"), sha(b"fs")))
        fh2, foid = eu_ac.details["successor"], eu_ac.details["occurrence_id"]
        fh3 = run_rb_fault("fi_revoke", lambda: live.cmd_revoke_key(fws, fid, frid, str(owner_k), fh2, "studio-native-reviewer", "REVOKED")).details["successor"]
        fh4 = run_rb_fault("fi_epoch", lambda: live.cmd_advance_epoch(fws, fid, frid, str(owner_k), fh3, 2)).details["successor"]
        fh5 = run_rb_fault("fi_hold_revoked", lambda: live.cmd_hold_revoked(fws, fid, frid, str(owner_k), fh4, foid)).details["successor"]
        frec = make_receipt(frid, foid, fh5, "fi-t1", "mini-qa-reviewer", sha(b"fp"), sha(b"fs"), "fi-ev", "PASS", effects=True, custody=True)
        fp_p, fp_s = root_dir / "fp.json", root_dir / "fp.sig"; fp_p.write_bytes(wire(frec)); fp_s.write_bytes(live.sign_sshsig_receipt(frec, mini_k))
        eu_st = run_rb_fault("fi_settle", lambda: live.cmd_settle(fws, fid, frid, str(owner_k), fh5, str(fp_p), sha(wire(frec)), str(fp_s)))
        require("grant" in eu_st.details and eu_st.details["grant"]["task_id"] == "fi-t1", "R11 restored: grant in settle readback fault")
        fh6 = eu_st.details["successor"]
        run_rb_fault("fi_rollback", lambda: live.cmd_rollback(fws, fid, frid, str(owner_k), fh6, reason_code="FI_RB"))

        # Restored R11 local two-writer CAS race (EFFECT_UNKNOWN_LOCAL_RACE) & show-ref TimeoutExpired (EFFECT_UNKNOWN_LOCAL_READBACK)
        lr_ws = live.cmd_init_authority(str(parent), str(inv_path), inv_sha, str(owner_k), ARCHIVE_SHA, 2, require_remote_cas_before_admit=False, require_hwm=False)
        _, _, _, _, lr_cfg, lr_st = live.open_workspace(lr_ws["workspace"], lr_ws["identity_sha256"], lr_ws["root_id"], str(owner_k))
        lr_base = live.read_commit_state(lr_st, lr_ws["genesis"], lr_cfg)
        lr_sa = copy.deepcopy(lr_base); lr_sa["epoch"] = 2
        lr_sb = copy.deepcopy(lr_base); lr_sb["epoch"] = 3
        lr_oa = lr_st.prepare(lr_ws["genesis"], lr_sa, "local writer A")
        lr_ob = lr_st.prepare(lr_ws["genesis"], lr_sb, "local writer B")
        live.cas_update_live(lr_st, live.LIVE_REF, lr_ws["genesis"], lr_oa)
        eu_lrace = expect_eu("C09", "local_two_writer_cas_race", lambda: live.cas_update_live(lr_st, live.LIVE_REF, lr_ws["genesis"], lr_ob), "EFFECT_UNKNOWN_LOCAL_RACE")
        require(eu_lrace.details["observed_head"] == lr_oa, "observed_head == writer A")

        lr_sc = copy.deepcopy(lr_sa); lr_sc["epoch"] = 4
        lr_oc = lr_st.prepare(lr_oa, lr_sc, "local readback timeout")
        orig_rh = live.ref_head
        def boom_rh(_st, _ref):
            raise subprocess.TimeoutExpired(cmd="git show-ref", timeout=15)
        live.ref_head = boom_rh
        try:
            eu_rh = expect_eu("C09", "local_show_ref_timeout", lambda: live.cas_update_live(lr_st, live.LIVE_REF, lr_oa, lr_oc), "EFFECT_UNKNOWN_LOCAL_READBACK")
            require(eu_rh.details["detail"] == "TimeoutExpired" and eu_rh.details["successor"] == lr_oc, "show-ref timeout details")
        finally:
            live.ref_head = orig_rh
        require(live.ref_head(lr_st, live.LIVE_REF) == lr_oc, "show-ref timed out AFTER commit landed")

        # Real CLI exit-code 3 on rejecting mirror hook
        rej_mirror = root_dir / "reject-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(rej_mirror)], check=True, capture_output=True)
        hk = rej_mirror / "hooks" / "pre-receive"; hk.write_text("#!/bin/sh\nexit 1\n"); hk.chmod(0o700)
        rj = cli_check("C09", "rej_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--pinned-remote", str(rej_mirror), "--allow-local-only-no-remote-cas", "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        r_e3_pub = cli_check("C09", "cli_real_exit_3", "publish-cas", "--workspace", rj["workspace"], "--identity-sha", rj["identity_sha256"], "--expected-root", rj["root_id"], "--expected", rj["genesis"], "--remote", str(rej_mirror), "--expected-remote", ZERO, expected_rc=3, want_key="reason", want_val="EFFECT_UNKNOWN_REMOTE_PUSH")
        require(r_e3_pub["status"] == "EFFECT_UNKNOWN", "R11 restored: status == EFFECT_UNKNOWN on exit 3")

        # =====================================================================
        # C10: Row 25e & 25f: true ancestor push-lease race, known sibling fork,
        #      restored REMOTE_CAS_STALE, restored decoy suffix ref, restored unlanded local
        #      successor, and remote reconcile True/False/UNKNOWN
        # =====================================================================
        anc_mirror = root_dir / "anc-mirror.git"
        subprocess.run(["/usr/bin/git", "init", "--bare", "--object-format=sha1", str(anc_mirror)], check=True, capture_output=True)
        am_ws = cli_check("C10", "am_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--pinned-remote", str(anc_mirror), "--allow-local-only-no-remote-cas", "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        am_h0 = am_ws["genesis"]
        # Restored R11 decoy suffix ref immunity BEFORE publishing am_h0!
        deceptive_ref = "refs/heads/decoy/" + live.LIVE_REF
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(am_ws["workspace"]) / "store/authority.git"), "push", str(anc_mirror), f"{am_h0}:{deceptive_ref}"], check=True, capture_output=True)
        _, _, _, _, am_cfg, am_st = live.open_workspace(am_ws["workspace"], am_ws["identity_sha256"], am_ws["root_id"], str(owner_k))
        t0 = time.monotonic()
        obs_decoy = live.exact_remote_ref(am_st, str(anc_mirror), live.LIVE_REF)
        require(obs_decoy == ZERO, "decoy suffix ref ignored")
        log_sub("C10", "decoy_suffix_ref_ignored", ZERO, obs_decoy, None, None, t0)

        cli_check("C10", "am_pub0", "publish-cas", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--expected", am_h0, "--remote", str(anc_mirror), "--expected-remote", ZERO, want_val="PUBLISHED_CAS_VERIFIED")
        am_h1 = cli_check("C10", "am_ep2", "advance-epoch", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--signer-key", str(owner_k), "--expected", am_h0, "--new-epoch", "2", want_val="EPOCH_ADVANCED")["head"]
        am_h2 = cli_check("C10", "am_ep3", "advance-epoch", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--signer-key", str(owner_k), "--expected", am_h1, "--new-epoch", "3", want_val="EPOCH_ADVANCED")["head"]

        # Restored R11 unlanded local successor -> local_successor_landed is False
        unlanded_st = copy.deepcopy(live.read_commit_state(am_st, am_h2, am_cfg)); unlanded_st["epoch"] = 7
        unlanded_oid = am_st.prepare(am_h2, unlanded_st, "unlanded candidate")
        rec_un = cli_check("C10", "reconcile_unlanded_local", "reconcile", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--successor", unlanded_oid, "--check-remote", want_val="RECONCILED_LIVE_STATE")
        require(rec_un["local_successor_landed"] is False and rec_un["remote_successor_landed"] is False, "unlanded local=False")

        # True ancestor push-lease race
        orig_ex = live.exact_remote_ref
        pushed_anc = {"done": False}
        def anc_race(st, rem, ref):
            val = orig_ex(st, rem, ref)
            if not pushed_anc["done"] and rem == str(anc_mirror):
                pushed_anc["done"] = True
                subprocess.run(["/usr/bin/git", "--git-dir", str(P(am_ws["workspace"]) / "store/authority.git"), "push", str(anc_mirror), f"{am_h1}:{live.LIVE_REF}"], check=True, capture_output=True)
            return val
        live.exact_remote_ref = anc_race
        try:
            expect_eu("C10", "true_ancestor_push_lease_race", lambda: live.cmd_publish_cas(am_ws["workspace"], am_ws["identity_sha256"], am_ws["root_id"], am_h2, str(anc_mirror), am_h0), "EFFECT_UNKNOWN_REMOTE_PUSH")
        finally:
            live.exact_remote_ref = orig_ex

        # Restored R11 REMOTE_CAS_STALE
        cli_check("C10", "remote_cas_stale", "publish-cas", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--expected", am_h2, "--remote", str(anc_mirror), "--expected-remote", am_h0, expected_rc=2, want_key="reason", want_val="REMOTE_CAS_STALE")

        rec_t = cli_check("C10", "reconcile_remote_true", "reconcile", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--successor", am_h0, "--check-remote", want_val="RECONCILED_LIVE_STATE")
        require(rec_t["remote_successor_landed"] is True and rec_t["remote_sync_status"] == "LOCAL_AHEAD" and rec_t["remote_verified"] is False, f"known ancestor + LOCAL_AHEAD unverified: {rec_t}")
        rec_f = cli_check("C10", "reconcile_remote_false", "reconcile", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--successor", am_h2, "--check-remote", want_val="RECONCILED_LIVE_STATE")
        require(rec_f["remote_successor_landed"] is False, "known non-ancestor -> False")

        am_s0 = copy.deepcopy(live.read_commit_state(am_st, am_h0, am_cfg)); am_s0["epoch"] = 9
        am_sib = am_st.prepare(am_h0, am_s0, "known sibling fork")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(am_ws["workspace"]) / "store/authority.git"), "update-ref", live.LIVE_REF, am_sib], check=True)
        cli_check("C10", "known_sibling_nff", "publish-cas", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--expected", am_sib, "--remote", str(anc_mirror), "--expected-remote", am_h1, expected_rc=2, want_key="reason", want_val="NON_FAST_FORWARD_REJECTED")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(ws) / "store/authority.git"), "push", "--force", str(anc_mirror), f"{h0}:{live.LIVE_REF}"], check=True, capture_output=True)
        # R15 restored assertion #1: publish-cas against a remote commit UNKNOWN locally (git merge-base exit 128) -> NON_FAST_FORWARD_REJECTED!
        cli_check("C10", "unknown_remote_commit_nff", "publish-cas", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--expected", am_sib, "--remote", str(anc_mirror), "--expected-remote", h0, expected_rc=2, want_key="reason", want_val="NON_FAST_FORWARD_REJECTED")
        # R16 3a HOLD #2: locally unknown remote (--no-fetch-remote) -> LOCAL_STATE_ONLY (exit 0), remote_sync_status=UNKNOWN, remote_verified=False!
        rec_u = cli_check("C10", "reconcile_remote_unknown", "reconcile", "--workspace", am_ws["workspace"], "--identity-sha", am_ws["identity_sha256"], "--expected-root", am_ws["root_id"], "--successor", am_sib, "--check-remote", "--no-fetch-remote", expected_rc=0, want_val="LOCAL_STATE_ONLY")
        require(rec_u["remote_sync_status"] == "UNKNOWN" and rec_u["remote_verified"] is False and rec_u["remote_successor_landed"] == "UNKNOWN" and rec_u["local_successor_landed"] is True and rec_u["remote_observed_head"] == h0, f"locally unknown remote -> LOCAL_STATE_ONLY + UNKNOWN: {rec_u}")

        # =====================================================================
        # C11: Row 11 hold blocks reload, Row 23 withdrawn PASS, restored R11 hold-release
        #      effects_verified & custody_settled & same-reviewer refusals, Row 25g active-work
        #      rollback, and restored R11 post-rollback receipt refusal
        # =====================================================================
        q2 = cli_check("C11", "reload_q2", "reload-queue", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h3, "--task", "mac-provider-watch", "--hwm-file", str(hwm_file), want_val="QUEUE_RELOADED")
        h4 = q2["head"]
        pkt2, scp2 = sha(b"mac-pkt"), sha(b"mac-scp")
        c2 = cli_check("C11", "admit_c2", "admit-charge", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h4, "--task-id", "mac-provider-watch", "--reviewer", "windows-native-reviewer", "--packet-sha", pkt2, "--scope-sha", scp2, "--hwm-file", str(hwm_file), want_val="ADMITTED_AND_CHARGED")
        h5, oid2 = c2["head"], c2["occurrence_id"]
        wp = make_receipt(rid, oid2, h5, "mac-provider-watch", "windows-native-reviewer", pkt2, scp2, "withdrawn-pass", "PASS")
        wp_p, wp_s = root_dir / "wp.json", root_dir / "wp.sig"; wp_p.write_bytes(wire(wp)); wp_s.write_bytes(live.sign_sshsig_receipt(wp, win_k))
        rec2_h = make_receipt(rid, oid2, h5, "mac-provider-watch", "windows-native-reviewer", pkt2, scp2, "win-hold", "HOLD_UNKNOWN", effects=False, custody=False)
        r2hp, r2hs = root_dir / "r2h.json", root_dir / "r2h.sig"; r2hp.write_bytes(wire(rec2_h)); r2hs.write_bytes(live.sign_sshsig_receipt(rec2_h, win_k))
        h6 = cli_check("C11", "settle_hold", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h5, "--receipt", str(r2hp), "--receipt-sha", sha(wire(rec2_h)), "--sig", str(r2hs), "--hwm-file", str(hwm_file), want_val="HOLD_UNKNOWN")["head"]
        cli_check("C11", "hold_blocks_reload", "reload-queue", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--task", "blocked", "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="QUEUE_ALREADY_LOADED")
        cli_check("C11", "row23_withdrawn_pass", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--receipt", str(wp_p), "--receipt-sha", sha(wire(wp)), "--sig", str(wp_s), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="RECEIPT_TARGET_HEAD_MISMATCH")
        # Restored R11 hold-release refusals: same reviewer, effects_verified=False, custody_settled=False
        r_sr = make_receipt(rid, oid2, h6, "mac-provider-watch", "windows-native-reviewer", pkt2, scp2, "same-rel", "FAIL", effects=True, custody=True)
        rsrp, rsrs = root_dir / "rsr.json", root_dir / "rsr.sig"; rsrp.write_bytes(wire(r_sr)); rsrs.write_bytes(live.sign_sshsig_receipt(r_sr, win_k))
        cli_check("C11", "hold_rel_same_rev", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--receipt", str(rsrp), "--receipt-sha", sha(wire(r_sr)), "--sig", str(rsrs), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="HOLD_RELEASE_SAME_REVIEWER_FORBIDDEN")
        r_ne = make_receipt(rid, oid2, h6, "mac-provider-watch", "mini-qa-reviewer", pkt2, scp2, "ne-rel", "FAIL", effects=False, custody=True)
        rnep, rnes = root_dir / "rne.json", root_dir / "rne.sig"; rnep.write_bytes(wire(r_ne)); rnes.write_bytes(live.sign_sshsig_receipt(r_ne, mini_k))
        cli_check("C11", "hold_rel_effects_unverified", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--receipt", str(rnep), "--receipt-sha", sha(wire(r_ne)), "--sig", str(rnes), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="HOLD_RELEASE_EFFECTS_UNVERIFIED")
        r_nc = make_receipt(rid, oid2, h6, "mac-provider-watch", "mini-qa-reviewer", pkt2, scp2, "nc-rel", "FAIL", effects=True, custody=False)
        rncp, rncs = root_dir / "rnc.json", root_dir / "rnc.sig"; rncp.write_bytes(wire(r_nc)); rncs.write_bytes(live.sign_sshsig_receipt(r_nc, mini_k))
        cli_check("C11", "hold_rel_custody_unsettled", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--receipt", str(rncp), "--receipt-sha", sha(wire(r_nc)), "--sig", str(rncs), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="HOLD_RELEASE_CUSTODY_UNSETTLED")

        # R15 3b HOLD #5: Owner attempting to release a HOLD_UNKNOWN -> RECEIPT_ACTOR_INVALID (CLI) + direct validate_hold_release_receipt (HOLD_RELEASE_INVALID_VERIFIER)!
        r_own_rel = make_receipt(rid, oid2, h6, "mac-provider-watch", "owner-signer", pkt2, scp2, "owner-rel", "PASS", effects=True, custody=True)
        rorp, rors = root_dir / "ror.json", root_dir / "ror.sig"; rorp.write_bytes(wire(r_own_rel)); rors.write_bytes(live.sign_sshsig_receipt(r_own_rel, owner_k))
        cli_check("C11", "hold_rel_owner_refused_cli", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--receipt", str(rorp), "--receipt-sha", sha(wire(r_own_rel)), "--sig", str(rors), "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="RECEIPT_ACTOR_INVALID")
        expect_hold("C11", "hold_rel_owner_refused_direct", lambda: live.validate_hold_release_receipt(r_own_rel, c2["grant"], actors_map, config["policy"]), "HOLD_RELEASE_INVALID_VERIFIER")

        rec2_f = make_receipt(rid, oid2, h6, "mac-provider-watch", "mini-qa-reviewer", pkt2, scp2, "mini-fail", "FAIL", effects=True, custody=True)
        r2fp, r2fs = root_dir / "r2f.json", root_dir / "r2f.sig"; r2fp.write_bytes(wire(rec2_f)); r2fs.write_bytes(live.sign_sshsig_receipt(rec2_f, mini_k))
        h7 = cli_check("C11", "hold_rel_mini_ok", "settle", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h6, "--receipt", str(r2fp), "--receipt-sha", sha(wire(rec2_f)), "--sig", str(r2fs), "--hwm-file", str(hwm_file), want_val="SETTLED_FAIL")["head"]
        # R15 3b HOLD #3 (command check): reloading an already-settled task name refused with QUEUE_DUPLICATE_TASK!
        cli_check("C11", "reload_duplicate_settled_task", "reload-queue", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h7, "--task", "mac-provider-watch", "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="QUEUE_DUPLICATE_TASK")

        # Row 25g active-work rollback + restored R11 post-rollback receipt refusal
        rbi = cli_check("C11", "rb_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "2", "--allow-local-only-no-remote-cas", "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        rbq = cli_check("C11", "rb_reload", "reload-queue", "--workspace", rbi["workspace"], "--identity-sha", rbi["identity_sha256"], "--expected-root", rbi["root_id"], "--signer-key", str(owner_k), "--expected", rbi["genesis"], "--task", "rb-inf", "--task", "rb-q", want_val="QUEUE_RELOADED")
        rba = cli_check("C11", "rb_admit", "admit-charge", "--workspace", rbi["workspace"], "--identity-sha", rbi["identity_sha256"], "--expected-root", rbi["root_id"], "--signer-key", str(owner_k), "--expected", rbq["head"], "--task-id", "rb-inf", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"rbp"), "--scope-sha", sha(b"rbs"), want_val="ADMITTED_AND_CHARGED")
        rbd = cli_check("C11", "rb_exec", "rollback", "--workspace", rbi["workspace"], "--identity-sha", rbi["identity_sha256"], "--expected-root", rbi["root_id"], "--signer-key", str(owner_k), "--expected", rba["head"], "--reason", "ACTIVE_WORK_RB", want_val="ROLLED_BACK")
        require(rbd["counters"]["held"] == 1 and all(q["state"] == "HELD_ROLLBACK" for q in rbd["queue"]), "25g rollback")
        late_rec = make_receipt(rbi["root_id"], rba["occurrence_id"], rbd["head"], "rb-inf", "studio-native-reviewer", sha(b"rbp"), sha(b"rbs"), "late-rb", "PASS")
        lrp, lrs = root_dir / "late_rb.json", root_dir / "late_rb.sig"; lrp.write_bytes(wire(late_rec)); lrs.write_bytes(live.sign_sshsig_receipt(late_rec, studio_k))
        cli_check("C11", "post_rollback_receipt_refused", "settle", "--workspace", rbi["workspace"], "--identity-sha", rbi["identity_sha256"], "--expected-root", rbi["root_id"], "--signer-key", str(owner_k), "--expected", rbd["head"], "--receipt", str(lrp), "--receipt-sha", sha(wire(late_rec)), "--sig", str(lrs), expected_rc=2, want_key="reason", want_val="AUTHORITY_NOT_ACTIVE")

        # =====================================================================
        # C12: All 30 active non-redundant validate_transition checks, 5 direct redundant checks,
        #      signed validate_state attacks, replay-level genesis checks, and BUDGET_EXHAUSTED
        # =====================================================================
        def chain_atk(cid, st_obj, ws_p, gen_oid, cfg_obj, act_obj, parent_oid, mut_state, want_err, msg):
            subprocess.run(["/usr/bin/git", "--git-dir", str(P(ws_p) / "store/authority.git"), "update-ref", live.LIVE_REF, parent_oid], check=True)
            adv_oid = st_obj.prepare(parent_oid, mut_state, "adv " + msg)
            live.cas_update_live(st_obj, live.LIVE_REF, parent_oid, adv_oid)
            expect_hold("C12", cid, lambda: live.verify_live_chain(st_obj, live.LIVE_REF, adv_oid, gen_oid, cfg_obj, act_obj), want_err, adv_oid)

        atk = cli_check("C12", "atk_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "3", "--allow-local-only-no-remote-cas", "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        aws, aid, ah0, arid = atk["workspace"], atk["identity_sha256"], atk["genesis"], atk["root_id"]
        _, _, _, a_act, a_cfg, a_st = live.open_workspace(aws, aid, arid, str(owner_k))
        ah1 = cli_check("C12", "atk_reload", "reload-queue", "--workspace", aws, "--identity-sha", aid, "--expected-root", arid, "--signer-key", str(owner_k), "--expected", ah0, "--task", "at-1", "--task", "at-2", want_val="QUEUE_RELOADED")["head"]
        ac1 = cli_check("C12", "atk_admit1", "admit-charge", "--workspace", aws, "--identity-sha", aid, "--expected-root", arid, "--signer-key", str(owner_k), "--expected", ah1, "--task-id", "at-1", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"ap1"), "--scope-sha", sha(b"as1"), want_val="ADMITTED_AND_CHARGED")
        ah2, aoid1 = ac1["head"], ac1["occurrence_id"]
        ac2 = cli_check("C12", "atk_admit2", "admit-charge", "--workspace", aws, "--identity-sha", aid, "--expected-root", arid, "--signer-key", str(owner_k), "--expected", ah2, "--task-id", "at-2", "--reviewer", "windows-native-reviewer", "--packet-sha", sha(b"ap2"), "--scope-sha", sha(b"as2"), want_val="ADMITTED_AND_CHARGED")
        ah3, aoid2 = ac2["head"], ac2["occurrence_id"]
        ah_rec = make_receipt(arid, aoid2, ah3, "at-2", "windows-native-reviewer", sha(b"ap2"), sha(b"as2"), "ah2", "HOLD_UNKNOWN", effects=False, custody=False)
        ahp, ahs = root_dir / "ah.json", root_dir / "ah.sig"; ahp.write_bytes(wire(ah_rec)); ahs.write_bytes(live.sign_sshsig_receipt(ah_rec, win_k))
        ah4 = cli_check("C12", "atk_hold2", "settle", "--workspace", aws, "--identity-sha", aid, "--expected-root", arid, "--signer-key", str(owner_k), "--expected", ah3, "--receipt", str(ahp), "--receipt-sha", sha(wire(ah_rec)), "--sig", str(ahs), want_val="HOLD_UNKNOWN")["head"]

        st_ah0 = live.read_commit_state(a_st, ah0, a_cfg)
        st_ah1 = live.read_commit_state(a_st, ah1, a_cfg)
        st_ah2 = live.read_commit_state(a_st, ah2, a_cfg)
        st_ah3 = live.read_commit_state(a_st, ah3, a_cfg)
        st_ah4 = live.read_commit_state(a_st, ah4, a_cfg)

        # 1. R12 MUST_FIX #3 & R13 3b OPTIONAL: NEW_SLOT_NOT_INFLIGHT via signed chain attack in BOTH ACTIVE (sole guard!) and ROLLED_BACK status!
        s_nsni_act = copy.deepcopy(st_ah1)
        nsni_g = {
            "schema": live.GRANT_SCHEMA, "mode": live.MODE, "root_id": arid, "ref": live.LIVE_REF,
            "task_id": "at-1", "actor": "studio-native-reviewer",
            "reviewer_public_key_sha256": a_act["studio-native-reviewer"]["public_key_sha256"],
            "packet_sha": sha(b"np"), "scope_sha": sha(b"ns"), "issuing_parent": ah1, "nonce": sha(b"nn"),
        }
        nsni_oid = sha(wire(nsni_g))
        s_nsni_act["occurrences"][nsni_oid] = {"grant": nsni_g, "state": "HELD_ROLLBACK", "settlement": None, "settlement_sig": None}
        s_nsni_act["queue"][0]["state"] = "HELD_ROLLBACK"; s_nsni_act["queue"][0]["occurrence_id"] = nsni_oid
        s_nsni_act["counters"]["admitted"] = 1; s_nsni_act["counters"]["charged"] = 1; s_nsni_act["counters"]["held"] = 1
        chain_atk("vt_new_slot_not_inflight", a_st, aws, ah0, a_cfg, a_act, ah1, s_nsni_act, "NEW_SLOT_NOT_INFLIGHT", "NEW_SLOT_NOT_INFLIGHT_ACTIVE")

        s_nsni_rb = copy.deepcopy(s_nsni_act)
        s_nsni_rb["status"] = "ROLLED_BACK"; s_nsni_rb["rollback_reason"] = "SNEAK_NSNI"; s_nsni_rb["counters"]["rolled_back"] = 1
        s_nsni_rb["queue"][1]["state"] = "HELD_ROLLBACK"; s_nsni_rb["queue"][1]["occurrence_id"] = None
        chain_atk("vs_new_slot_not_inflight_rollback", a_st, aws, ah0, a_cfg, a_act, ah1, s_nsni_rb, "NEW_SLOT_NOT_INFLIGHT", "NEW_SLOT_NOT_INFLIGHT_RB")

        # 1b. R13 3a OPTIONAL: ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION enforced in replay (validate_transition)!
        s_own_act = copy.deepcopy(st_ah2)
        s_own_act["key_status"]["owner-signer"]["status"] = "REVOKED"
        chain_atk("vt_active_work_blocks_owner_deactivation", a_st, aws, ah0, a_cfg, a_act, ah2, s_own_act, "ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION", "owner revoked during active work")

        # 2. Section 7 OPTIONAL 27: SETTLEMENT_DURING_ROLLBACK_FORBIDDEN via signed chain attack!
        #    Rollback commit that also settles in-flight at-1 -> passes validate_state, hits SETTLEMENT_DURING_ROLLBACK_FORBIDDEN!
        s_sdr = copy.deepcopy(st_ah2)
        s_sdr["status"] = "ROLLED_BACK"; s_sdr["rollback_reason"] = "SNEAK_SETTLE_RB"; s_sdr["counters"]["rolled_back"] = 1
        sdr_rec = make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "sdr-pass", "PASS")
        s_sdr["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s_sdr["occurrences"][aoid1]["settlement"] = sdr_rec
        s_sdr["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(sdr_rec, studio_k).decode("ascii")
        s_sdr["queue"][0]["state"] = "SETTLED_PASS"; s_sdr["queue"][1]["state"] = "HELD_ROLLBACK"
        s_sdr["counters"]["settled"] = 1
        chain_atk("vt_settlement_during_rollback", a_st, aws, ah0, a_cfg, a_act, ah2, s_sdr, "SETTLEMENT_DURING_ROLLBACK_FORBIDDEN", "SETTLEMENT_DURING_ROLLBACK_FORBIDDEN")

        # 3-29: Every other active non-redundant validate_transition check!
        # OWNER_KEY_NOT_ACTIVE
        s_own_rev = copy.deepcopy(st_ah0); s_own_rev["key_status"]["owner-signer"]["status"] = "REVOKED"
        o_own_rev = a_st.prepare(ah0, s_own_rev, "owner revoke")
        s_after_own = copy.deepcopy(s_own_rev); s_after_own["epoch"] = 2
        o_after_own = a_st.prepare(o_own_rev, s_after_own, "after owner revoke")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_after_own], check=True)
        expect_hold("C12", "vt_owner_key_not_active", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_after_own, ah0, a_cfg, a_act), "OWNER_KEY_NOT_ACTIVE", o_after_own)

        # TRANSITION_AFTER_ROLLBACK
        s_rb0 = copy.deepcopy(st_ah0); s_rb0["status"] = "ROLLED_BACK"; s_rb0["rollback_reason"] = "RB0"; s_rb0["counters"]["rolled_back"] = 1
        o_rb0 = a_st.prepare(ah0, s_rb0, "rb0")
        s_rb1 = copy.deepcopy(s_rb0); s_rb1["epoch"] = 2
        o_rb1 = a_st.prepare(o_rb0, s_rb1, "post-rb")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_rb1], check=True)
        expect_hold("C12", "vt_transition_after_rollback", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_rb1, ah0, a_cfg, a_act), "TRANSITION_AFTER_ROLLBACK", o_rb1)

        # EPOCH_DECREASED, KEY_STATUS_REVERTED, KEY_EXPIRY_EXTENDED
        s_ep2 = copy.deepcopy(st_ah1); s_ep2["epoch"] = 2; o_ep2 = a_st.prepare(ah1, s_ep2, "ep2")
        s_ep1 = copy.deepcopy(s_ep2); s_ep1["epoch"] = 1; o_ep1 = a_st.prepare(o_ep2, s_ep1, "ep1")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_ep1], check=True)
        expect_hold("C12", "vt_epoch_decreased", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_ep1, ah0, a_cfg, a_act), "EPOCH_DECREASED", o_ep1)

        s_arev = copy.deepcopy(st_ah1); s_arev["key_status"]["studio-native-reviewer"]["status"] = "REVOKED"
        o_arev = a_st.prepare(ah1, s_arev, "rev studio")
        s_rev_back = copy.deepcopy(s_arev); s_rev_back["key_status"]["studio-native-reviewer"]["status"] = "ACTIVE"
        o_rev_back = a_st.prepare(o_arev, s_rev_back, "revert studio")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_rev_back], check=True)
        expect_hold("C12", "vt_key_status_reverted", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_rev_back, ah0, a_cfg, a_act), "KEY_STATUS_REVERTED", o_rev_back)

        s_ke1 = copy.deepcopy(st_ah1); s_ke1["key_status"]["windows-native-reviewer"]["not_after_epoch"] = 2; o_ke1 = a_st.prepare(ah1, s_ke1, "ke1")
        s_ke2 = copy.deepcopy(s_ke1); s_ke2["key_status"]["windows-native-reviewer"]["not_after_epoch"] = 5; o_ke2 = a_st.prepare(o_ke1, s_ke2, "ke2")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_ke2], check=True)
        expect_hold("C12", "vt_key_expiry_extended", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_ke2, ah0, a_cfg, a_act), "KEY_EXPIRY_EXTENDED", o_ke2)

        # OCCURRENCE_DELETED, MULTI_ADMISSION_COMMIT, SETTLED_SLOT_MUTATED, INVALID_HOLD_TRANSITION,
        # HOLD target_head / hold-release verifier / hold-release revoked verifier / HOLD_SLOT_MUTATED
        s = copy.deepcopy(st_ah4); s["occurrences"] = {}; s["queue"] = []; s["counters"] = {"admitted": 0, "charged": 0, "settled": 0, "held": 0, "rolled_back": 0}
        chain_atk("vt_occurrence_deleted", a_st, aws, ah0, a_cfg, a_act, ah4, s, "OCCURRENCE_DELETED", "wipe")

        s_ma = copy.deepcopy(st_ah1)
        for idx_t, tn in enumerate(("at-1", "at-2")):
            mg = {"schema": live.GRANT_SCHEMA, "mode": live.MODE, "root_id": arid, "ref": live.LIVE_REF, "task_id": tn, "actor": "studio-native-reviewer", "reviewer_public_key_sha256": a_act["studio-native-reviewer"]["public_key_sha256"], "packet_sha": sha(b"mp" + str(idx_t).encode()), "scope_sha": sha(b"ms" + str(idx_t).encode()), "issuing_parent": ah1, "nonce": sha(b"mn" + str(idx_t).encode())}
            moid = sha(wire(mg))
            s_ma["occurrences"][moid] = {"grant": mg, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}
            s_ma["queue"][idx_t]["state"] = "CHARGED_IN_FLIGHT"; s_ma["queue"][idx_t]["occurrence_id"] = moid
        s_ma["counters"]["admitted"] = 2; s_ma["counters"]["charged"] = 2
        chain_atk("vt_multi_admission", a_st, aws, ah0, a_cfg, a_act, ah1, s_ma, "MULTI_ADMISSION_COMMIT", "multi admit")

        s_set1 = copy.deepcopy(st_ah2); ok_r1 = make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "ok-r1", "PASS")
        s_set1["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s_set1["occurrences"][aoid1]["settlement"] = ok_r1; s_set1["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(ok_r1, studio_k).decode("ascii")
        s_set1["queue"][0]["state"] = "SETTLED_PASS"; s_set1["counters"]["settled"] = 1
        o_set1 = a_st.prepare(ah2, s_set1, "settle at-1")
        s_mut1 = copy.deepcopy(s_set1); mut_r1 = make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "mut-r1", "PASS")
        s_mut1["occurrences"][aoid1]["settlement"] = mut_r1; s_mut1["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(mut_r1, studio_k).decode("ascii")
        o_mut1 = a_st.prepare(o_set1, s_mut1, "mut settled")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_mut1], check=True)
        expect_hold("C12", "vt_settled_slot_mutated", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_mut1, ah0, a_cfg, a_act), "SETTLED_SLOT_MUTATED", o_mut1)

        s = copy.deepcopy(st_ah4); s["status"] = "ROLLED_BACK"; s["rollback_reason"] = "BAD_HRB"; s["counters"]["rolled_back"] = 1
        s["occurrences"][aoid1]["state"] = "HELD_ROLLBACK"; s["queue"][0]["state"] = "HELD_ROLLBACK"
        s["occurrences"][aoid2]["state"] = "HELD_ROLLBACK"; s["occurrences"][aoid2]["settlement"] = None; s["occurrences"][aoid2]["settlement_sig"] = None; s["queue"][1]["state"] = "HELD_ROLLBACK"; s["counters"]["held"] = 2
        chain_atk("vt_invalid_hold_transition", a_st, aws, ah0, a_cfg, a_act, ah4, s, "INVALID_HOLD_TRANSITION", "hold to held_rollback")

        s = copy.deepcopy(st_ah4); old_th = make_receipt(arid, aoid2, ah3, "at-2", "mini-qa-reviewer", sha(b"ap2"), sha(b"as2"), "old-th-hold", "PASS", effects=True, custody=True)
        s["occurrences"][aoid2]["state"] = "SETTLED_PASS"; s["occurrences"][aoid2]["settlement"] = old_th; s["occurrences"][aoid2]["settlement_sig"] = live.sign_sshsig_receipt(old_th, mini_k).decode("ascii")
        s["queue"][1]["state"] = "SETTLED_PASS"; s["counters"]["held"] = 0; s["counters"]["settled"] = 1
        chain_atk("vt_hold_target_head", a_st, aws, ah0, a_cfg, a_act, ah4, s, "TRANSITION_TARGET_HEAD_MISMATCH", "hold target_head")

        s = copy.deepcopy(st_ah4); same_rel = make_receipt(arid, aoid2, ah4, "at-2", "windows-native-reviewer", sha(b"ap2"), sha(b"as2"), "same-rel", "PASS", effects=True, custody=True)
        s["occurrences"][aoid2]["state"] = "SETTLED_PASS"; s["occurrences"][aoid2]["settlement"] = same_rel; s["occurrences"][aoid2]["settlement_sig"] = live.sign_sshsig_receipt(same_rel, win_k).decode("ascii")
        s["queue"][1]["state"] = "SETTLED_PASS"; s["counters"]["held"] = 0; s["counters"]["settled"] = 1
        chain_atk("vt_hold_release_same_rev", a_st, aws, ah0, a_cfg, a_act, ah4, s, "HOLD_RELEASE_SAME_REVIEWER_FORBIDDEN", "hold release same rev")

        s_vrev = copy.deepcopy(st_ah4); s_vrev["key_status"]["mini-qa-reviewer"]["status"] = "REVOKED"
        o_vrev = a_st.prepare(ah4, s_vrev, "rev mini")
        s_vrel = copy.deepcopy(s_vrev); vrel_rec = make_receipt(arid, aoid2, o_vrev, "at-2", "mini-qa-reviewer", sha(b"ap2"), sha(b"as2"), "vrel", "PASS", effects=True, custody=True)
        s_vrel["occurrences"][aoid2]["state"] = "SETTLED_PASS"; s_vrel["occurrences"][aoid2]["settlement"] = vrel_rec; s_vrel["occurrences"][aoid2]["settlement_sig"] = live.sign_sshsig_receipt(vrel_rec, mini_k).decode("ascii")
        s_vrel["queue"][1]["state"] = "SETTLED_PASS"; s_vrel["counters"]["held"] = 0; s_vrel["counters"]["settled"] = 1
        o_vrel = a_st.prepare(o_vrev, s_vrel, "revoked verifier rel")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_vrel], check=True)
        expect_hold("C12", "vt_hold_release_revoked_verifier", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_vrel, ah0, a_cfg, a_act), "KEY_STATUS_REVOKED", o_vrel)

        s = copy.deepcopy(st_ah4); mut_h = make_receipt(arid, aoid2, ah3, "at-2", "windows-native-reviewer", sha(b"ap2"), sha(b"as2"), "mut-hold", "HOLD_UNKNOWN", effects=False, custody=False)
        s["occurrences"][aoid2]["settlement"] = mut_h; s["occurrences"][aoid2]["settlement_sig"] = live.sign_sshsig_receipt(mut_h, win_k).decode("ascii")
        chain_atk("vt_hold_slot_mutated", a_st, aws, ah0, a_cfg, a_act, ah4, s, "HOLD_SLOT_MUTATED", "hold slot mutated")

        # In-flight transitions: ROLLBACK_STATE_REQUIRED, REVIEWER_STILL_ACTIVE_FOR_HOLD_REVOKED, RECEIPT_GRANT_BINDING,
        # TRANSITION_TARGET_HEAD_MISMATCH, KEY_STATUS_REVOKED
        s = copy.deepcopy(st_ah2); s["occurrences"][aoid1]["state"] = "HELD_ROLLBACK"; s["queue"][0]["state"] = "HELD_ROLLBACK"; s["counters"]["held"] = 1
        chain_atk("vt_rollback_state_required", a_st, aws, ah0, a_cfg, a_act, ah2, s, "ROLLBACK_STATE_REQUIRED", "held_rollback active")

        s = copy.deepcopy(st_ah2); s["occurrences"][aoid1]["state"] = "HOLD_REVOKED"; s["queue"][0]["state"] = "HOLD_REVOKED"; s["counters"]["held"] = 1
        chain_atk("vt_reviewer_still_active_hr", a_st, aws, ah0, a_cfg, a_act, ah2, s, "REVIEWER_STILL_ACTIVE_FOR_HOLD_REVOKED", "hold_revoked active rev")

        s_wrev = copy.deepcopy(st_ah2); wrev_rec = make_receipt(arid, aoid1, ah2, "at-1", "mini-qa-reviewer", sha(b"ap1"), sha(b"as1"), "wrev", "PASS", effects=True, custody=True)
        s_wrev["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s_wrev["occurrences"][aoid1]["settlement"] = wrev_rec; s_wrev["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(wrev_rec, mini_k).decode("ascii")
        s_wrev["queue"][0]["state"] = "SETTLED_PASS"; s_wrev["counters"]["settled"] = 1
        chain_atk("vt_inflight_wrong_reviewer", a_st, aws, ah0, a_cfg, a_act, ah2, s_wrev, "RECEIPT_GRANT_BINDING", "wrong reviewer inflight")

        s = copy.deepcopy(st_ah2); bad_th = make_receipt(arid, aoid1, ah0, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "bth", "PASS")
        s["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s["occurrences"][aoid1]["settlement"] = bad_th; s["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(bad_th, studio_k).decode("ascii"); s["queue"][0]["state"] = "SETTLED_PASS"; s["counters"]["settled"] = 1
        chain_atk("vt_inflight_target_head", a_st, aws, ah0, a_cfg, a_act, ah2, s, "TRANSITION_TARGET_HEAD_MISMATCH", "inflight target_head")

        s_srev = copy.deepcopy(st_ah2); s_srev["key_status"]["studio-native-reviewer"]["status"] = "REVOKED"
        o_srev = a_st.prepare(ah2, s_srev, "rev studio inflight")
        s_sset = copy.deepcopy(s_srev); sset_rec = make_receipt(arid, aoid1, o_srev, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "sset", "PASS")
        s_sset["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s_sset["occurrences"][aoid1]["settlement"] = sset_rec; s_sset["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(sset_rec, studio_k).decode("ascii")
        s_sset["queue"][0]["state"] = "SETTLED_PASS"; s_sset["counters"]["settled"] = 1
        o_sset = a_st.prepare(o_srev, s_sset, "revoked studio settles")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_sset], check=True)
        expect_hold("C12", "vt_inflight_revoked_reviewer", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_sset, ah0, a_cfg, a_act), "KEY_STATUS_REVOKED", o_sset)

        # MULTI_SETTLEMENT_COMMIT_FORBIDDEN & MIXED_ADMIT_SETTLE_COMMIT_FORBIDDEN
        s_mset = copy.deepcopy(st_ah3)
        r_m1 = make_receipt(arid, aoid1, ah3, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "m1", "PASS")
        r_m2 = make_receipt(arid, aoid2, ah3, "at-2", "windows-native-reviewer", sha(b"ap2"), sha(b"as2"), "m2", "PASS")
        s_mset["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s_mset["occurrences"][aoid1]["settlement"] = r_m1; s_mset["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(r_m1, studio_k).decode("ascii")
        s_mset["occurrences"][aoid2]["state"] = "SETTLED_PASS"; s_mset["occurrences"][aoid2]["settlement"] = r_m2; s_mset["occurrences"][aoid2]["settlement_sig"] = live.sign_sshsig_receipt(r_m2, win_k).decode("ascii")
        s_mset["queue"][0]["state"] = "SETTLED_PASS"; s_mset["queue"][1]["state"] = "SETTLED_PASS"; s_mset["counters"]["settled"] = 2
        chain_atk("vt_multi_settlement", a_st, aws, ah0, a_cfg, a_act, ah3, s_mset, "MULTI_SETTLEMENT_COMMIT_FORBIDDEN", "multi settle")

        s_mix = copy.deepcopy(s_set1)
        mg2 = {"schema": live.GRANT_SCHEMA, "mode": live.MODE, "root_id": arid, "ref": live.LIVE_REF, "task_id": "at-2", "actor": "windows-native-reviewer", "reviewer_public_key_sha256": a_act["windows-native-reviewer"]["public_key_sha256"], "packet_sha": sha(b"mxp"), "scope_sha": sha(b"mxs"), "issuing_parent": ah2, "nonce": sha(b"mxn")}
        mg2_oid = sha(wire(mg2))
        s_mix["occurrences"][mg2_oid] = {"grant": mg2, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}
        s_mix["queue"][1]["state"] = "CHARGED_IN_FLIGHT"; s_mix["queue"][1]["occurrence_id"] = mg2_oid; s_mix["counters"]["admitted"] = 2; s_mix["counters"]["charged"] = 2
        chain_atk("vt_mixed_admit_settle", a_st, aws, ah0, a_cfg, a_act, ah2, s_mix, "MIXED_ADMIT_SETTLE_COMMIT_FORBIDDEN", "mixed admit settle")

        # Queue & new_oids checks: QUEUE_SHRUNK, QUEUE_RELOAD_WITH_UNSETTLED_FORBIDDEN, QUEUE_TASK_REORDERED_OR_REPLACED,
        # INVALID_QUEUE_TRANSITION, NEW_QUEUE_ITEM_NOT_UNCHARGED, GRANT_ISSUING_PARENT_MISMATCH, admitted-revoked KEY_STATUS_REVOKED
        s = copy.deepcopy(st_ah1); s["queue"] = s["queue"][:-1]
        chain_atk("vt_queue_shrunk", a_st, aws, ah0, a_cfg, a_act, ah1, s, "QUEUE_SHRUNK", "queue shrunk")

        s = copy.deepcopy(st_ah4); s["queue"].append({"task_id": "at-3", "state": "QUEUED_UNCHARGED", "occurrence_id": None})
        chain_atk("vt_queue_reload_unsettled", a_st, aws, ah0, a_cfg, a_act, ah4, s, "QUEUE_RELOAD_WITH_UNSETTLED_FORBIDDEN", "reload during hold")

        s = copy.deepcopy(st_ah1); s["queue"] = list(reversed(s["queue"]))
        chain_atk("vt_queue_reordered", a_st, aws, ah0, a_cfg, a_act, ah1, s, "QUEUE_TASK_REORDERED_OR_REPLACED", "queue reorder")

        bip = {"schema": live.GRANT_SCHEMA, "mode": live.MODE, "root_id": arid, "ref": live.LIVE_REF, "task_id": "at-1", "actor": "studio-native-reviewer", "reviewer_public_key_sha256": a_act["studio-native-reviewer"]["public_key_sha256"], "packet_sha": sha(b"ip"), "scope_sha": sha(b"is"), "issuing_parent": ah1, "nonce": sha(b"in")}
        s = copy.deepcopy(st_ah1); iqg_oid = sha(wire(bip))
        iqr = make_receipt(arid, iqg_oid, ah1, "at-1", "studio-native-reviewer", sha(b"ip"), sha(b"is"), "iqr", "PASS")
        s["occurrences"][iqg_oid] = {"grant": bip, "state": "SETTLED_PASS", "settlement": iqr, "settlement_sig": live.sign_sshsig_receipt(iqr, studio_k).decode("ascii")}
        s["queue"][0]["state"] = "SETTLED_PASS"; s["queue"][0]["occurrence_id"] = iqg_oid; s["counters"]["admitted"] = 1; s["counters"]["charged"] = 1; s["counters"]["settled"] = 1
        chain_atk("vt_invalid_queue_transition", a_st, aws, ah0, a_cfg, a_act, ah1, s, "INVALID_QUEUE_TRANSITION", "queue jump settled")

        s_nq = copy.deepcopy(st_ah0); s_nq["status"] = "ROLLED_BACK"; s_nq["rollback_reason"] = "NQ_RB"; s_nq["counters"]["rolled_back"] = 1
        s_nq["queue"].append({"task_id": "sneak-q", "state": "HELD_ROLLBACK", "occurrence_id": None})
        chain_atk("vt_new_queue_not_uncharged", a_st, aws, ah0, a_cfg, a_act, ah0, s_nq, "NEW_QUEUE_ITEM_NOT_UNCHARGED", "new queue not uncharged")

        s = copy.deepcopy(st_ah1); bip2 = dict(bip, issuing_parent=ah0); bip2_oid = sha(wire(bip2))
        s["occurrences"][bip2_oid] = {"grant": bip2, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}
        s["queue"][0]["state"] = "CHARGED_IN_FLIGHT"; s["queue"][0]["occurrence_id"] = bip2_oid; s["counters"]["admitted"] = 1; s["counters"]["charged"] = 1
        chain_atk("vt_grant_issuing_parent", a_st, aws, ah0, a_cfg, a_act, ah1, s, "GRANT_ISSUING_PARENT_MISMATCH", "issuing_parent mismatch")

        s_aad = copy.deepcopy(s_arev); ag = dict(bip, issuing_parent=o_arev); ag_oid = sha(wire(ag))
        s_aad["occurrences"][ag_oid] = {"grant": ag, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}
        s_aad["queue"][0]["state"] = "CHARGED_IN_FLIGHT"; s_aad["queue"][0]["occurrence_id"] = ag_oid; s_aad["counters"]["admitted"] = 1; s_aad["counters"]["charged"] = 1
        o_aad = a_st.prepare(o_arev, s_aad, "admit revoked")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_aad], check=True)
        expect_hold("C12", "vt_admit_revoked_reviewer", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_aad, ah0, a_cfg, a_act), "KEY_STATUS_REVOKED", o_aad)

        # R14 MUST_FIX #1 (sole-guard OCCURRENCE_QUEUE_ORPHAN: newly charged occurrence with NO queue entry at all) + 5 direct redundant R11 checks!
        s_orp = copy.deepcopy(st_ah1)
        orp_g = {"schema": live.GRANT_SCHEMA, "mode": live.MODE, "root_id": arid, "ref": live.LIVE_REF, "task_id": "at-1", "actor": "studio-native-reviewer", "reviewer_public_key_sha256": a_act["studio-native-reviewer"]["public_key_sha256"], "packet_sha": sha(b"op"), "scope_sha": sha(b"os"), "issuing_parent": ah1, "nonce": sha(b"on")}
        orp_oid = sha(wire(orp_g))
        s_orp["occurrences"][orp_oid] = {"grant": orp_g, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}
        s_orp["counters"]["admitted"] = 1; s_orp["counters"]["charged"] = 1
        chain_atk("vs_occurrence_queue_orphan", a_st, aws, ah0, a_cfg, a_act, ah1, s_orp, "OCCURRENCE_QUEUE_ORPHAN", "newly charged occurrence with no queue entry")
        s_gm = copy.deepcopy(st_ah2); s_gm["occurrences"][aoid1]["grant"]["nonce"] = "f" * 64
        expect_hold("C12", "vtr_grant_mutated", lambda: live.validate_transition(ah2, st_ah2, s_gm, a_cfg, a_act), "GRANT_MUTATED")
        s_qr = copy.deepcopy(s_set1); s_qr["queue"][0]["occurrence_id"] = "e" * 64
        expect_hold("C12", "vtr_queue_task_recharged", lambda: live.validate_transition(o_set1, s_set1, s_qr, a_cfg, a_act), "QUEUE_TASK_RECHARGED")
        s_sr = copy.deepcopy(s_set1); s_sr["queue"][0]["state"] = "QUEUED_UNCHARGED"
        expect_hold("C12", "vtr_settled_task_requeued", lambda: live.validate_transition(o_set1, s_set1, s_sr, a_cfg, a_act), "SETTLED_TASK_REQUEUED")
        s_ii = copy.deepcopy(st_ah2); s_ii["occurrences"][aoid1]["state"] = "UNKNOWN_STATE"
        expect_hold("C12", "vtr_invalid_inflight_transition", lambda: live.validate_transition(ah2, st_ah2, s_ii, a_cfg, a_act), "INVALID_INFLIGHT_TRANSITION")
        s_adr = copy.deepcopy(st_ah2); s_adr["status"] = "ROLLED_BACK"; s_adr["rollback_reason"] = "RB_ADMIT"
        expect_hold("C12", "vtr_admission_during_rollback", lambda: live.validate_transition(ah1, st_ah1, s_adr, a_cfg, a_act), "ADMISSION_DURING_ROLLBACK")

        # Owner expiry during active work enforced in replay (transition check)!
        s_oexp = copy.deepcopy(st_ah2); s_oexp["key_status"]["owner-signer"]["not_after_epoch"] = 1; s_oexp["epoch"] = 2
        chain_atk("vtx_owner_expiry_during_active_work", a_st, aws, ah0, a_cfg, a_act, ah2, s_oexp, "ACTIVE_WORK_BLOCKS_OWNER_KEY_DEACTIVATION", "owner expired in replay during active work")

        # R15 3b HOLD #3, #4, #6, #7:
        # HOLD #3: Re-queueing an already-settled task name in replay -> QUEUE_TASK_INVARIANT!
        s_dup_t = copy.deepcopy(s_set1); s_dup_t["queue"].append({"task_id": "at-1", "state": "QUEUED_UNCHARGED", "occurrence_id": None})
        o_dup_t = a_st.prepare(o_set1, s_dup_t, "requeue settled task name")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, o_dup_t], check=True)
        expect_hold("C12", "vs_queue_duplicate_task_replay", lambda: live.verify_live_chain(a_st, live.LIVE_REF, o_dup_t, ah0, a_cfg, a_act), "QUEUE_TASK_INVARIANT", o_dup_t)
        # HOLD #4: Queue entry names different task than grant (task half of QUEUE_OCCURRENCE_MISMATCH)!
        s_qt = copy.deepcopy(st_ah2); s_qt["queue"][0]["task_id"] = "at-other"
        chain_atk("vs_queue_occ_task_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, s_qt, "QUEUE_OCCURRENCE_MISMATCH", "queue task != grant task")
        # HOLD #6: Unknown status (LIVE_STATUS), queued task with fake occurrence_id (QUEUED_HAS_OCCURRENCE), HELD_ROLLBACK w/ None occurrence while ACTIVE (ROLLBACK_STATE_REQUIRED)!
        s_ls = copy.deepcopy(st_ah2); s_ls["status"] = "PAUSED"
        chain_atk("vs_live_status_unknown", a_st, aws, ah0, a_cfg, a_act, ah2, s_ls, "LIVE_STATUS", "unknown authority status")
        s_qho = copy.deepcopy(st_ah1); s_qho["queue"][0]["occurrence_id"] = "b" * 64
        chain_atk("vs_queued_has_occurrence", a_st, aws, ah0, a_cfg, a_act, ah1, s_qho, "QUEUED_HAS_OCCURRENCE", "queued task has occurrence_id")
        s_hba = copy.deepcopy(st_ah1); s_hba["queue"][0]["state"] = "HELD_ROLLBACK"
        chain_atk("vs_held_rollback_none_while_active", a_st, aws, ah0, a_cfg, a_act, ah1, s_hba, "ROLLBACK_STATE_REQUIRED", "HELD_ROLLBACK None while ACTIVE")
        # HOLD #7: Replay-level genesis checks through verify_live_chain (GENESIS_MISMATCH and altered signed genesis GENESIS_STATE_INVALID)!
        alt_gen = a_st.prepare(ZERO, copy.deepcopy(st_ah0), "alternate genesis commit")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, alt_gen], check=True)
        expect_hold("C12", "vs_replay_genesis_mismatch", lambda: live.verify_live_chain(a_st, live.LIVE_REF, alt_gen, ah0, a_cfg, a_act), "GENESIS_MISMATCH", alt_gen)
        bad_gen_st = copy.deepcopy(st_ah0); bad_gen_st["queue"].append({"task_id": "preloaded", "state": "QUEUED_UNCHARGED", "occurrence_id": None})
        bad_gen_oid = a_st.prepare(ZERO, bad_gen_st, "bad genesis with preloaded queue")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, bad_gen_oid], check=True)
        expect_hold("C12", "vs_replay_genesis_state_invalid", lambda: live.verify_live_chain(a_st, live.LIVE_REF, bad_gen_oid, bad_gen_oid, a_cfg, a_act), "GENESIS_STATE_INVALID", bad_gen_oid)
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, ah4], check=True)

        # R14 3b HOLD #1: SETTLEMENT_VERDICT_MISMATCH (signed FAIL receipt recorded as SETTLED_PASS — sole guard!)
        s_vm = copy.deepcopy(st_ah2)
        vm_rec = make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "signed-fail-as-pass", "FAIL")
        s_vm["occurrences"][aoid1]["state"] = "SETTLED_PASS"; s_vm["occurrences"][aoid1]["settlement"] = vm_rec
        s_vm["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(vm_rec, studio_k).decode("ascii")
        s_vm["queue"][0]["state"] = "SETTLED_PASS"; s_vm["counters"]["settled"] = 1
        chain_atk("vs_settlement_verdict_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, s_vm, "SETTLEMENT_VERDICT_MISMATCH", "FAIL receipt recorded as SETTLED_PASS")

        # R14 3b HOLD #2 + R16 OPTIONAL: all 11 receipt and grant bindings in validate_state (including receipt.schema and grant.ref)!
        def set_signed_rec(base_st, rec_obj, key_obj):
            st_c = copy.deepcopy(base_st)
            st_c["occurrences"][aoid1]["state"] = "SETTLED_PASS"; st_c["occurrences"][aoid1]["settlement"] = rec_obj
            st_c["occurrences"][aoid1]["settlement_sig"] = live.sign_sshsig_receipt(rec_obj, key_obj).decode("ascii")
            st_c["queue"][0]["state"] = "SETTLED_PASS"; st_c["counters"]["settled"] = 1
            return st_c

        bad_schema_rec = dict(make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "rsch", "PASS"), schema="PW-R5-DEV-RECEIPT-WRONG")
        chain_atk("vs_receipt_schema_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, set_signed_rec(st_ah2, bad_schema_rec, studio_k), "RECEIPT_ROOT_BINDING", "receipt schema mismatch")
        chain_atk("vs_receipt_root_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, set_signed_rec(st_ah2, make_receipt(sha(b"other-root"), aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "rr", "PASS"), studio_k), "RECEIPT_ROOT_BINDING", "receipt root mismatch")
        chain_atk("vs_receipt_occ_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, set_signed_rec(st_ah2, make_receipt(arid, sha(b"other-occ"), ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "ro", "PASS"), studio_k), "RECEIPT_ROOT_BINDING", "receipt occurrence mismatch")
        chain_atk("vs_receipt_task_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, set_signed_rec(st_ah2, make_receipt(arid, aoid1, ah2, "at-2", "studio-native-reviewer", sha(b"ap1"), sha(b"as1"), "rt", "PASS"), studio_k), "RECEIPT_GRANT_BINDING", "receipt task mismatch")
        chain_atk("vs_receipt_packet_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, set_signed_rec(st_ah2, make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"wrong-pkt"), sha(b"as1"), "rp", "PASS"), studio_k), "RECEIPT_GRANT_BINDING", "receipt packet mismatch")
        chain_atk("vs_receipt_scope_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, set_signed_rec(st_ah2, make_receipt(arid, aoid1, ah2, "at-1", "studio-native-reviewer", sha(b"ap1"), sha(b"wrong-scp"), "rs", "PASS"), studio_k), "RECEIPT_GRANT_BINDING", "receipt scope mismatch")

        s = copy.deepcopy(st_ah1); bg = dict(orp_g, root_id=sha(b"bad-gr")); boid = sha(wire(bg))
        s["occurrences"][boid] = {"grant": bg, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}; s["queue"][0]["state"] = "CHARGED_IN_FLIGHT"; s["queue"][0]["occurrence_id"] = boid; s["counters"]["admitted"] = 1; s["counters"]["charged"] = 1
        chain_atk("vs_grant_root_binding", a_st, aws, ah0, a_cfg, a_act, ah1, s, "GRANT_ROOT_BINDING", "grant root mismatch")
        s = copy.deepcopy(st_ah1); bg = dict(orp_g, ref="refs/heads/research/wrong-ref"); boid = sha(wire(bg))
        s["occurrences"][boid] = {"grant": bg, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}; s["queue"][0]["state"] = "CHARGED_IN_FLIGHT"; s["queue"][0]["occurrence_id"] = boid; s["counters"]["admitted"] = 1; s["counters"]["charged"] = 1
        chain_atk("vs_grant_ref_binding", a_st, aws, ah0, a_cfg, a_act, ah1, s, "GRANT_ROOT_BINDING", "grant ref mismatch")
        s = copy.deepcopy(st_ah1); bg = dict(orp_g, actor="owner-signer"); boid = sha(wire(bg))
        s["occurrences"][boid] = {"grant": bg, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}; s["queue"][0]["state"] = "CHARGED_IN_FLIGHT"; s["queue"][0]["occurrence_id"] = boid; s["counters"]["admitted"] = 1; s["counters"]["charged"] = 1
        chain_atk("vs_grant_actor_binding", a_st, aws, ah0, a_cfg, a_act, ah1, s, "GRANT_ACTOR_BINDING", "grant actor owner-signer")
        s = copy.deepcopy(st_ah1); bg = dict(orp_g, reviewer_public_key_sha256="0" * 64); boid = sha(wire(bg))
        s["occurrences"][boid] = {"grant": bg, "state": "CHARGED_IN_FLIGHT", "settlement": None, "settlement_sig": None}; s["queue"][0]["state"] = "CHARGED_IN_FLIGHT"; s["queue"][0]["occurrence_id"] = boid; s["counters"]["admitted"] = 1; s["counters"]["charged"] = 1
        chain_atk("vs_grant_key_pin_binding", a_st, aws, ah0, a_cfg, a_act, ah1, s, "GRANT_KEY_PIN_BINDING", "grant key pin mismatch")
        s = copy.deepcopy(st_ah2); s["occurrences"][aoid1]["grant"]["nonce"] = "a" * 64
        chain_atk("vs_occurrence_id_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, s, "OCCURRENCE_ID_MISMATCH", "occurrence id hash mismatch")

        # R14 3b HOLD #3: Other active validate_state & validate_genesis_state checks!
        s = copy.deepcopy(st_ah2); s["root_id"] = sha(b"other-state-root")
        chain_atk("vs_state_root_config", a_st, aws, ah0, a_cfg, a_act, ah2, s, "STATE_ROOT_CONFIG_MISMATCH", "state root config mismatch")
        s = copy.deepcopy(st_ah2); s["archive_disposition_sha256"] = sha(b"other-arch")
        chain_atk("vs_state_archive_config", a_st, aws, ah0, a_cfg, a_act, ah2, s, "STATE_ARCHIVE_CONFIG_MISMATCH", "state archive config mismatch")
        s = copy.deepcopy(st_ah2); s["inventory_sha256"] = sha(b"other-inv")
        chain_atk("vs_state_inventory_config", a_st, aws, ah0, a_cfg, a_act, ah2, s, "STATE_INVENTORY_CONFIG_MISMATCH", "state inventory config mismatch")
        s = copy.deepcopy(st_ah2); s["rollback_reason"] = "SNEAK_ACTIVE_RB"
        chain_atk("vs_active_has_rb_reason", a_st, aws, ah0, a_cfg, a_act, ah2, s, "ACTIVE_HAS_ROLLBACK_REASON", "active state with rollback_reason")
        s = copy.deepcopy(st_ah0); s["status"] = "ROLLED_BACK"; s["rollback_reason"] = None; s["counters"]["rolled_back"] = 1
        chain_atk("vs_rb_reason_missing", a_st, aws, ah0, a_cfg, a_act, ah0, s, "ROLLBACK_REASON_MISSING", "rollback missing reason")
        s = copy.deepcopy(st_ah2); s["occurrences"][aoid1]["settlement"] = ok_r1
        chain_atk("vs_unsettled_has_receipt", a_st, aws, ah0, a_cfg, a_act, ah2, s, "UNSETTLED_HAS_RECEIPT", "unsettled slot has receipt")
        s = copy.deepcopy(st_ah1); s["queue"].extend([{"task_id": "at-3", "state": "QUEUED_UNCHARGED", "occurrence_id": None}, {"task_id": "at-4", "state": "QUEUED_UNCHARGED", "occurrence_id": None}])
        chain_atk("vs_queue_bound", a_st, aws, ah0, a_cfg, a_act, ah1, s, "QUEUE_BOUND", "queue exceeds budget_cap")
        s = copy.deepcopy(st_ah2); s["queue"][0]["state"] = "HELD_ROLLBACK"
        chain_atk("vs_queue_occ_mismatch", a_st, aws, ah0, a_cfg, a_act, ah2, s, "QUEUE_OCCURRENCE_MISMATCH", "queue state != occurrence state")
        s = copy.deepcopy(st_ah2); s["counters"]["settled"] = 1
        chain_atk("vs_counter_invariant", a_st, aws, ah0, a_cfg, a_act, ah2, s, "COUNTER_INVARIANT", "settled counter mismatch")
        # Direct validate_genesis_state failures
        g_bad_ep = copy.deepcopy(st_ah0); g_bad_ep["epoch"] = 2
        expect_hold("C12", "vs_genesis_state_invalid", lambda: live.validate_genesis_state(g_bad_ep, a_cfg), "GENESIS_STATE_INVALID")
        g_bad_ctr = copy.deepcopy(st_ah0); g_bad_ctr["counters"]["admitted"] = 1
        expect_hold("C12", "vs_genesis_counters_nonzero", lambda: live.validate_genesis_state(g_bad_ctr, a_cfg), "GENESIS_COUNTERS_NONZERO")

        # R14 MUST_FIX #1: Restored R11 signed rollback leaving a QUEUED_UNCHARGED task!
        s_rb_q = copy.deepcopy(st_ah1); s_rb_q["status"] = "ROLLED_BACK"; s_rb_q["rollback_reason"] = "BAD_RB_Q"; s_rb_q["counters"]["rolled_back"] = 1
        chain_atk("vs_rollback_leaves_queued", a_st, aws, ah0, a_cfg, a_act, ah1, s_rb_q, "ROLLBACK_ACTIVE_SLOTS_FORBIDDEN", "rollback leaves queued task")

        # R14 3b HOLD #4: BUDGET_EXHAUSTED at budget cap (cap=1 -> spend 1 -> next reload & admit refused!)
        b_ws = cli_check("C12", "budget_cap1_init", "init-authority", "--parent", str(parent), "--inventory", str(inv_path), "--inventory-sha", inv_sha, "--signer-key", str(owner_k), "--archive-sha", ARCHIVE_SHA, "--budget-cap", "1", "--allow-local-only-no-remote-cas", "--allow-no-hwm", want_val="LIVE_AUTHORITY_INITIALIZED")
        b_q1 = cli_check("C12", "budget_cap1_reload", "reload-queue", "--workspace", b_ws["workspace"], "--identity-sha", b_ws["identity_sha256"], "--expected-root", b_ws["root_id"], "--signer-key", str(owner_k), "--expected", b_ws["genesis"], "--task", "cap-t1", want_val="QUEUE_RELOADED")
        b_a1 = cli_check("C12", "budget_cap1_admit", "admit-charge", "--workspace", b_ws["workspace"], "--identity-sha", b_ws["identity_sha256"], "--expected-root", b_ws["root_id"], "--signer-key", str(owner_k), "--expected", b_q1["head"], "--task-id", "cap-t1", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"bp1"), "--scope-sha", sha(b"bs1"), want_val="ADMITTED_AND_CHARGED")
        b_r1 = make_receipt(b_ws["root_id"], b_a1["occurrence_id"], b_a1["head"], "cap-t1", "studio-native-reviewer", sha(b"bp1"), sha(b"bs1"), "bev1", "PASS")
        br1p, br1s = root_dir / "br1.json", root_dir / "br1.sig"; br1p.write_bytes(wire(b_r1)); br1s.write_bytes(live.sign_sshsig_receipt(b_r1, studio_k))
        b_s1 = cli_check("C12", "budget_cap1_settle", "settle", "--workspace", b_ws["workspace"], "--identity-sha", b_ws["identity_sha256"], "--expected-root", b_ws["root_id"], "--signer-key", str(owner_k), "--expected", b_a1["head"], "--receipt", str(br1p), "--receipt-sha", sha(wire(b_r1)), "--sig", str(br1s), want_val="SETTLED_PASS")
        cli_check("C12", "budget_exhausted_on_reload", "reload-queue", "--workspace", b_ws["workspace"], "--identity-sha", b_ws["identity_sha256"], "--expected-root", b_ws["root_id"], "--signer-key", str(owner_k), "--expected", b_s1["head"], "--task", "cap-t2", expected_rc=2, want_key="reason", want_val="BUDGET_EXHAUSTED")
        cli_check("C12", "budget_exhausted_on_admit", "admit-charge", "--workspace", b_ws["workspace"], "--identity-sha", b_ws["identity_sha256"], "--expected-root", b_ws["root_id"], "--signer-key", str(owner_k), "--expected", b_s1["head"], "--task-id", "cap-t1", "--reviewer", "studio-native-reviewer", "--packet-sha", sha(b"bp2"), "--scope-sha", sha(b"bs2"), expected_rc=2, want_key="reason", want_val="BUDGET_EXHAUSTED")

        # Budget raise, rollback leaves active, fabricated head PASS, forged intermediate HOLD
        s = copy.deepcopy(st_ah4); s["budget_cap"] = 6
        chain_atk("vs_budget_raise", a_st, aws, ah0, a_cfg, a_act, ah4, s, "STATE_BUDGET_CONFIG_MISMATCH", "budget raise")
        s = copy.deepcopy(st_ah3); s["status"] = "ROLLED_BACK"; s["rollback_reason"] = "BAD_RB"; s["counters"]["rolled_back"] = 1
        chain_atk("vs_rollback_active", a_st, aws, ah0, a_cfg, a_act, ah3, s, "ROLLBACK_ACTIVE_SLOTS_FORBIDDEN", "rollback leaves active")
        s_fab = copy.deepcopy(s_set1); s_fab["occurrences"][aoid1]["settlement"]["evidence_sha"] = sha(b"fabricated-head")
        chain_atk("vs_fabricated_head", a_st, aws, ah0, a_cfg, a_act, ah2, s_fab, "SIGNATURE_REJECT", "fabricated head pass")
        fh = copy.deepcopy(st_ah3)
        fh["occurrences"][aoid2]["state"] = "HOLD_UNKNOWN"; fh["occurrences"][aoid2]["settlement"] = dict(ah_rec, evidence_sha=sha(b"forged-mid")); fh["occurrences"][aoid2]["settlement_sig"] = ahs.read_text("ascii")
        fh["queue"][1]["state"] = "HOLD_UNKNOWN"; fh["counters"]["held"] = 1
        fh_o = a_st.prepare(ah3, fh, "forged mid")
        va = copy.deepcopy(fh); rva = make_receipt(arid, aoid2, fh_o, "at-2", "mini-qa-reviewer", sha(b"ap2"), sha(b"as2"), "va", "PASS", effects=True, custody=True)
        va["occurrences"][aoid2]["state"] = "SETTLED_PASS"; va["occurrences"][aoid2]["settlement"] = rva; va["occurrences"][aoid2]["settlement_sig"] = live.sign_sshsig_receipt(rva, mini_k).decode("ascii")
        va["queue"][1]["state"] = "SETTLED_PASS"; va["counters"]["held"] = 0; va["counters"]["settled"] = 1
        va_o = a_st.prepare(fh_o, va, "valid over forged mid")
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(aws) / "store/authority.git"), "update-ref", live.LIVE_REF, va_o], check=True)
        expect_hold("C12", "vs_forged_intermediate", lambda: live.verify_live_chain(a_st, live.LIVE_REF, va_o, ah0, a_cfg, a_act), "SIGNATURE_REJECT", va_o)

        # R16 OPTIONAL ranked #1 & #3: OWNER_PIN_MISMATCH, PRIVATE_DIR_MODE, PRIVATE_FILE_MODE, and TREE_SCOPE (extra file in signed commit)!
        own_pin_copy = parent / "PW-R5-LIVE-AUTHORITY-owner-pin-test"
        shutil.copytree(ws, own_pin_copy)
        own_pin_copy.chmod(0o700)
        bad_cfg_obj = json.loads((own_pin_copy / "config.json").read_text("utf-8"))
        bad_cfg_obj["coordinator_public_key"] = rogue_pub
        (own_pin_copy / "config.json").write_bytes(wire(bad_cfg_obj))
        bad_id_obj = json.loads((own_pin_copy / "identity.json").read_text("utf-8"))
        bad_id_obj["config_sha256"] = sha(wire(bad_cfg_obj))
        bad_id_bytes = wire(bad_id_obj)
        (own_pin_copy / "identity.json").write_bytes(bad_id_bytes)
        expect_hold("C12", "open_ws_owner_pin_mismatch", lambda: live.open_workspace(str(own_pin_copy), sha(bad_id_bytes), rid), "OWNER_PIN_MISMATCH")
        own_pin_copy.chmod(0o755)
        try:
            expect_hold("C12", "open_ws_private_dir_mode", lambda: live.open_workspace(str(own_pin_copy), sha(bad_id_bytes), rid), "PRIVATE_DIR_MODE")
        finally:
            own_pin_copy.chmod(0o700)
        bad_key_copy = root_dir / "bad_mode_key"
        shutil.copy2(owner_k, bad_key_copy); bad_key_copy.chmod(0o644)
        expect_hold("C12", "open_ws_private_file_mode", lambda: live.open_workspace(ws, id_sha, rid, str(bad_key_copy)), "PRIVATE_FILE_MODE")
        # TREE_SCOPE: signed commit containing state.json + an extra blob
        st_blob = a_st._git("hash-object", "-w", "--stdin", raw=wire(st_ah0)).stdout.decode("ascii").strip()
        ex_blob = a_st._git("hash-object", "-w", "--stdin", raw=b"extra\n").stdout.decode("ascii").strip()
        two_tree = a_st._git("mktree", raw=f"100644 blob {ex_blob}\textra.txt\n100644 blob {st_blob}\tstate.json\n".encode("ascii")).stdout.decode("ascii").strip()
        two_oid = a_st._git("commit-tree", "-S", two_tree, "-p", ah0, "-m", "extra file tree").stdout.decode("ascii").strip()
        expect_hold("C12", "read_commit_extra_file_tree_scope", lambda: live.read_commit_state(a_st, two_oid, a_cfg), "TREE_SCOPE", two_oid)

        # =====================================================================
        # C13: Clean publish-cas, local publish-cas checks (3b HOLD #1), waived
        #      empty & ahead restore-hwm (3b HOLD #4), REMOTE_PIN_MISMATCH,
        #      post-publish reconcile (asserting IN_SYNC remote_verified=True),
        #      terminal rollback & double-rollback refusal on main HWM workspace
        # =====================================================================
        # R16 3b HOLD #4: waived restore-hwm while pinned mirror is EMPTY -> refuses without flag, succeeds with NONE with flag!
        cli_check("C13", "wrong_mirror_pin", "publish-cas", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h7, "--remote", str(wrong_mirror), "--expected-remote", ZERO, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="REMOTE_PIN_MISMATCH")
        hwm_file.unlink()
        cli_check("C13", "restore_hwm_waived_empty_refused", "restore-hwm", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h7, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="UNVERIFIED_HEAD_CONFIRMATION_REQUIRED")
        require(not hwm_file.exists(), "no HWM written on waived empty without flag")
        rh_we = cli_check("C13", "restore_hwm_waived_empty_optin", "restore-hwm", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h7, "--hwm-file", str(hwm_file), "--accept-unverified-head", want_val="HWM_RESTORED")
        require(rh_we["head_verified_by"] == "NONE" and rh_we["restore_log_written"] is True and json.loads(hwm_file.read_text())["last_head"] == h7, f"waived empty restore-hwm: {rh_we}")

        # Test waived restore-hwm when local is AHEAD of pinned remote (refuses without --accept-unverified-head; opt-in reports REMOTE_LOWER_BOUND_ONLY)!
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(ws) / "store/authority.git"), "push", str(mirror), f"{h0}:{live.LIVE_REF}"], check=True, capture_output=True)
        hwm_file.unlink()
        cli_check("C13", "restore_hwm_ahead_refused_without_flag", "restore-hwm", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h7, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="UNVERIFIED_HEAD_CONFIRMATION_REQUIRED")
        require(not hwm_file.exists(), "no HWM written without confirmation flag")
        rh_ah = cli_check("C13", "restore_hwm_local_ahead_of_remote", "restore-hwm", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h7, "--hwm-file", str(hwm_file), "--accept-unverified-head", want_val="HWM_RESTORED")
        require(rh_ah["head_verified_by"] == "REMOTE_LOWER_BOUND_ONLY" and json.loads(hwm_file.read_text())["last_head"] == h7, f"ahead restore-hwm: {rh_ah}")

        # R16 3b HOLD #1: publish-cas local checks (stale --expected -> STALE_AUTHORITY; rewound local ref -> LOCAL_REWIND_DETECTED; mirror unmoved!)
        cli_check("C13", "publish_cas_stale_expected", "publish-cas", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h6, "--remote", str(mirror), "--expected-remote", h0, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="STALE_AUTHORITY")
        check_mirror_head("mirror_unmoved_publish_stale", mirror, h0)
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(ws) / "store/authority.git"), "update-ref", live.LIVE_REF, h6], check=True)
        cli_check("C13", "publish_cas_rewound_local", "publish-cas", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h6, "--remote", str(mirror), "--expected-remote", h0, "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="LOCAL_REWIND_DETECTED")
        check_mirror_head("mirror_unmoved_publish_rewound", mirror, h0)
        subprocess.run(["/usr/bin/git", "--git-dir", str(P(ws) / "store/authority.git"), "update-ref", live.LIVE_REF, h7], check=True)

        cli_check("C13", "publish_main_clean", "publish-cas", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--expected", h7, "--remote", str(mirror), "--expected-remote", h0, "--hwm-file", str(hwm_file), want_val="PUBLISHED_CAS_VERIFIED")
        rec_p = cli_check("C13", "reconcile_post_publish", "reconcile", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--successor", h7, "--occurrence-id", oid2, "--check-remote", "--hwm-file", str(hwm_file), want_val="RECONCILED_LIVE_STATE")
        require(rec_p["local_successor_landed"] is True and rec_p["remote_successor_landed"] is True and rec_p["remote_sync_status"] == "IN_SYNC" and rec_p["remote_verified"] is True and rec_p["stored_grant"] == c2["grant"], f"post-publish reconcile + IN_SYNC remote_verified=True: {rec_p}")
        rb = cli_check("C13", "terminal_rollback", "rollback", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", h7, "--reason", "FINAL_AUDIT_ROLLBACK", "--hwm-file", str(hwm_file), want_val="ROLLED_BACK")
        require(rb["rollback_reason"] == "FINAL_AUDIT_ROLLBACK", "R11 restored: rollback_reason in output")
        cli_check("C13", "double_rollback_refused", "rollback", "--workspace", ws, "--identity-sha", id_sha, "--expected-root", rid, "--signer-key", str(owner_k), "--expected", rb["head"], "--hwm-file", str(hwm_file), expected_rc=2, want_key="reason", want_val="AUTHORITY_NOT_ACTIVE")

    EXPECTED_ACTIVE_VT_IDS = {
        "vt_new_slot_not_inflight",
        "vt_active_work_blocks_owner_deactivation",
        "vt_settlement_during_rollback",
        "vt_owner_key_not_active",
        "vt_transition_after_rollback",
        "vt_epoch_decreased",
        "vt_key_status_reverted",
        "vt_key_expiry_extended",
        "vt_occurrence_deleted",
        "vt_multi_admission",
        "vt_settled_slot_mutated",
        "vt_invalid_hold_transition",
        "vt_hold_target_head",
        "vt_hold_release_same_rev",
        "vt_hold_release_revoked_verifier",
        "vt_hold_slot_mutated",
        "vt_rollback_state_required",
        "vt_reviewer_still_active_hr",
        "vt_inflight_wrong_reviewer",
        "vt_inflight_target_head",
        "vt_inflight_revoked_reviewer",
        "vt_multi_settlement",
        "vt_mixed_admit_settle",
        "vt_queue_shrunk",
        "vt_queue_reload_unsettled",
        "vt_queue_reordered",
        "vt_invalid_queue_transition",
        "vt_new_queue_not_uncharged",
        "vt_grant_issuing_parent",
        "vt_admit_revoked_reviewer",
    }
    observed_vt_ids = {c["id"] for c in checks if c["id"].startswith("vt_")}
    require(observed_vt_ids == EXPECTED_ACTIVE_VT_IDS, f"vt set mismatch: missing={EXPECTED_ACTIVE_VT_IDS - observed_vt_ids} extra={observed_vt_ids - EXPECTED_ACTIVE_VT_IDS}")
    print(
        json.dumps(
            {
                "status": "PASS_R5_11_HARDENED_AUTHORITY_ENGINE_TEST_ONLY",
                "python_optimize": (not __debug__),
                "python_flags": {"isolated": bool(sys.flags.isolated), "no_site": bool(sys.flags.no_site), "dont_write_bytecode": bool(sys.flags.dont_write_bytecode)},
                "active_validate_transition_tests_passed": len(observed_vt_ids),
                "total_subchecks_passed": len(checks),
                "subchecks": checks,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
