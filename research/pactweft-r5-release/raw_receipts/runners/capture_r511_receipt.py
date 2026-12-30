#!/usr/bin/env python3
"""Capture raw 3x (-I -S -B) + 1x (-I -S -O -B) native receipt for R5.11 runtime (4 parallel isolated workers)."""
import concurrent.futures
import datetime
import hashlib
import json
import os
import pathlib
import subprocess
import tempfile
import traceback

P = pathlib.Path
HERE = P(__file__).resolve().parent
RT_DIR = P(os.environ.get("PW_RT_DIR", str(HERE / "r5_runtime_hardened_r511"))).resolve()
OUT_DIR = P(os.environ.get("PW_OUT_DIR", str(HERE / "wave10_receipts"))).resolve()
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "python_r5_11_raw.txt"

RT_FILES = [
    "core/r4_store.py",
    "core/receipt_auth.py",
    "pactweft-guard.py",
    "r5_live_authority.py",
    "pactweft-r5-live-authority.py",
    "test_r5_live_authority.py",
]


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def sha256_file(path):
    return hashlib.sha256(P(path).read_bytes()).hexdigest()


def atomic_write(path, text):
    fd, tmp_name = tempfile.mkstemp(prefix=".receipt-", dir=str(path.parent))
    tmp_path = P(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        os.replace(str(tmp_path), str(path))
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def manifest_hashes():
    return {rel: sha256_file(RT_DIR / rel) for rel in RT_FILES}


def _exec_one(label, flags):
    t0 = utc_now()
    cmd = ["/usr/bin/python3", *flags, str(RT_DIR / "test_r5_live_authority.py")]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return label, flags, t0, utc_now(), p.returncode, p.stdout, p.stderr, None
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return label, flags, t0, utc_now(), None, out, err, f"TimeoutExpired: {exc}"
    except Exception as exc:
        return label, flags, t0, utc_now(), None, "", "", f"{type(exc).__name__}: {exc}"


def _tail(s, limit=16384):
    if len(s) <= limit:
        return s
    return f"[...truncated {len(s) - limit} leading chars...]\n" + s[-limit:]


def main():
    start_ts = utc_now()
    runner_sha = sha256_file(P(__file__).resolve())
    lines = [
        f"suite_start_utc: {start_ts}",
        "execution_mode: parallel_4_isolated_workers",
        "runner_script: raw_receipts/runners/capture_r511_receipt.py",
        f"runner_sha256: {runner_sha}",
    ]
    atomic_write(OUT_FILE, "\n".join(lines + ["VERDICT: INCOMPLETE (run in progress)"]) + "\n")

    errors = []
    passed_runs = 0
    runs = [
        ("run1_isolated_nosite", ["-I", "-S", "-B"]),
        ("run2_isolated_nosite", ["-I", "-S", "-B"]),
        ("run3_isolated_nosite", ["-I", "-S", "-B"]),
        ("run4_isolated_nosite_optimize", ["-I", "-S", "-O", "-B"]),
    ]

    try:
        py_ver = subprocess.run(["/usr/bin/python3", "--version"], capture_output=True, text=True, check=True).stdout.strip()
        git_ver = subprocess.run(["/usr/bin/git", "--version"], capture_output=True, text=True, check=True).stdout.strip()
        ssh_ver = subprocess.run(["/usr/bin/ssh", "-V"], capture_output=True, text=True, check=True).stderr.strip()
        pre_hashes = manifest_hashes()

        lines.extend([
            f"python: {py_ver}",
            f"git: {git_ver}",
            f"openssh: {ssh_ver}",
            "runtime_files_sha256_pre:",
        ])
        for rel, h in pre_hashes.items():
            lines.append(f"  {h}  runtime/{rel}")
        lines.append("")

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(_exec_one, label, flags) for label, flags in runs]
            results = [f.result() for f in futures]

        subcheck_counts = []
        vt_counts = []

        for label, flags, t0, t1, rc, stdout, stderr, exc_msg in results:
            lines.append(f"=== {label} ===")
            lines.append(f"cmd: /usr/bin/python3 {' '.join(flags)} runtime/test_r5_live_authority.py")
            lines.append(f"start_utc: {t0}")
            lines.append(f"end_utc: {t1}")
            lines.append(f"exit_code: {'null' if rc is None else rc}")
            if exc_msg is not None or rc != 0 or stderr != "":
                err_detail = exc_msg if exc_msg is not None else f"rc={rc}"
                lines.append(f"error: {err_detail}")
                if stderr:
                    lines.append("stderr_tail:")
                    for sln in _tail(stderr).splitlines():
                        lines.append(f"  {sln}")
                if stdout:
                    lines.append("stdout_tail:")
                    for oln in _tail(stdout, 4096).splitlines():
                        lines.append(f"  {oln}")
                lines.append("")
                errors.append(f"{label}: {err_detail}")
                continue
            try:
                data = json.loads(stdout)
                if not isinstance(data, dict) or not isinstance(data.get("subchecks"), list):
                    raise ValueError("JSON_SHAPE_INVALID")
                sc_list = data["subchecks"]
                for sc in sc_list:
                    if not isinstance(sc, dict) or not all(k in sc for k in ("group", "id", "expected", "observed", "exit_code", "head", "elapsed_ms")):
                        raise ValueError("SUBCHECK_SHAPE_INVALID")
                sc_total = data.get("total_subchecks_passed")
                vt_total = data.get("active_validate_transition_tests_passed")
                if type(sc_total) is not int or sc_total != len(sc_list):
                    raise ValueError(f"SUBCHECK_COUNT_MISMATCH: {sc_total} != {len(sc_list)}")
            except Exception as exc:
                err_detail = f"JSON_PARSE_OR_SHAPE_ERROR: {exc}"
                lines.append(f"error: {err_detail}")
                if stdout:
                    lines.append("stdout_tail:")
                    for oln in _tail(stdout, 4096).splitlines():
                        lines.append(f"  {oln}")
                lines.append("")
                errors.append(f"{label}: {err_detail}")
                continue

            stdout_sha = hashlib.sha256(stdout.encode("utf-8")).hexdigest()
            lines.append(f"stdout_sha256: {stdout_sha}")
            lines.append(f"status: {data.get('status')}")
            lines.append(f"python_optimize: {data.get('python_optimize')}")
            lines.append(f"python_flags: {json.dumps(data.get('python_flags'), sort_keys=True)}")
            lines.append(f"active_validate_transition_tests_passed: {vt_total}")
            lines.append(f"total_subchecks_passed: {sc_total}")
            if data.get("status") != "PASS_R5_11_HARDENED_AUTHORITY_ENGINE_TEST_ONLY" or vt_total != 30:
                err_detail = f"UNEXPECTED_STATUS_OR_VT: {data.get('status')} vt={vt_total}"
                lines.append(f"error: {err_detail}")
                if stdout:
                    lines.append("stdout_tail:")
                    for oln in _tail(stdout, 4096).splitlines():
                        lines.append(f"  {oln}")
                lines.append("")
                errors.append(f"{label}: {err_detail}")
                continue
            passed_runs += 1
            subcheck_counts.append(sc_total)
            vt_counts.append(vt_total)
            for sc in sc_list:
                ec = "null" if sc["exit_code"] is None else str(sc["exit_code"])
                hd = sc["head"] if sc["head"] is not None else "null"
                lines.append(
                    f"  [{sc['group']}:{sc['id']}] expected={sc['expected']} observed={sc['observed']} exit_code={ec} head={hd} elapsed_ms={sc['elapsed_ms']}"
                )
            lines.append("")

        post_hashes = manifest_hashes()
        match_pre_post = (pre_hashes == post_hashes)
        if not match_pre_post:
            errors.append("RUNTIME_HASH_CHANGED_PRE_POST")
        if passed_runs != len(runs) or len(set(subcheck_counts)) != 1 or len(set(vt_counts)) != 1:
            errors.append(f"RUN_COUNT_OR_SUBCHECK_MISMATCH: passed={passed_runs}/{len(runs)} subchecks={subcheck_counts} vt={vt_counts}")
        lines.append(f"runtime_files_match_pre_post: {match_pre_post}")
    except Exception as exc:
        errors.append(f"RUNNER_EXCEPTION: {type(exc).__name__}: {exc}")
        lines.append(f"runner_exception: {type(exc).__name__}: {exc}")
        for tln in _tail(traceback.format_exc(), 4096).splitlines():
            lines.append(f"  {tln}")

    verdict = "PASS" if not errors else "FAIL"
    lines.append(f"suite_end_utc: {utc_now()}")
    if verdict == "PASS":
        lines.append(
            f"VERDICT: PASS ({passed_runs}/{len(runs)} runs: 3x -I -S -B + 1x -I -S -O -B, {subcheck_counts[0]} subchecks/run, {vt_counts[0]} active validate_transition tests/run)"
        )
    else:
        lines.append(f"VERDICT: FAIL ({passed_runs}/{len(runs)} runs passed; errors={'; '.join(errors)})")
    atomic_write(OUT_FILE, "\n".join(lines) + "\n")
    if verdict != "PASS":
        raise RuntimeError("R511_CAPTURE_FAIL: " + "; ".join(errors))
    print(f"R511_CAPTURE_PASS runs={passed_runs} subchecks={subcheck_counts[0]} sha256={sha256_file(OUT_FILE)}")


if __name__ == "__main__":
    main()
