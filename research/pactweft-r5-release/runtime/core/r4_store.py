"""Offline signed-Git policy storage primitive; never touches an external repo."""
import base64
import binascii
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import threading

ZERO = "0" * 40
AUTH_REF = "refs/heads/authority"
OID = re.compile(r"[0-9a-f]{40}\Z")
MAX_STATE = 16_000_000


class Hold(RuntimeError):
    pass


def need(ok, reason):
    if not ok:
        raise Hold(reason)


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def strict(raw):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_STATE, "STATE_BOUND")

    def pairs(items):
        result = {}
        for k, v in items:
            need(k not in result, "DUPLICATE_KEY")
            result[k] = v
        return result

    def forbidden(_):
        raise Hold("NONINTEGER")

    value = json.loads(raw.decode("ascii", "strict"), object_pairs_hook=pairs,
                       parse_float=forbidden, parse_constant=forbidden)
    need(type(value) is dict and wire(value) == raw, "NONCANONICAL_STATE")
    return value


def ident(value):
    need(type(value) is str and OID.fullmatch(value) is not None, "BAD_OID")
    return value


def windows_child_environment(base, root, create, source):
    """Narrow Windows loader/tool compatibility; never inherit an ambient temp.

    Store and its parent remain owner-approved private-custody premises; mode
    bits and this path check are not an NTFS ACL or hostile-peer guarantee.
    """
    env = dict(base)
    for var in ("SystemRoot", "WINDIR", "ProgramData"):
        values = [v for k, v in source.items() if k.casefold() == var.casefold()]
        need(bool(values) and all(v == values[0] for v in values), "WINDOWS_OS_ENV_UNAVAILABLE")
        value = values[0]
        need(type(value) is str and PureWindowsPath(value).is_absolute()
             and re.fullmatch(r"[A-Za-z]:", PureWindowsPath(value).drive) is not None,
             "WINDOWS_OS_ENV_PATH")
        env[var] = value
    # Use the same new exact store-local directory for both variables. Never
    # forward arbitrary caller TEMP/TMP, profile, agent or Git environment.
    temp = root / "tmp"
    try:
        if create:
            temp.mkdir(mode=0o700)
        for directory in (root, temp):
            st = directory.lstat()
            need(stat.S_ISDIR(st.st_mode) and not directory.is_symlink()
                 and not (getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
                 and directory.resolve(strict=True) == directory,
                 "WINDOWS_PRIVATE_TEMP_PATH")
    except OSError as exc:
        raise Hold("WINDOWS_PRIVATE_TEMP_UNAVAILABLE") from exc
    need(temp.parent == root and temp.is_absolute(), "WINDOWS_PRIVATE_TEMP_PATH")
    env["TEMP"] = env["TMP"] = str(temp)
    return env


def _require_ssh_gpgsig_header(commit_header):
    """Row 24: enforce that the commit carries exactly one SSHSIG armor header (never PGP/X509)."""
    lines = commit_header.splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        if lines[i].startswith(b"gpgsig "):
            blk = [lines[i][7:]]
            i += 1
            while i < len(lines) and lines[i].startswith(b" "):
                blk.append(lines[i][1:])
                i += 1
            blocks.append(blk)
        elif lines[i].startswith(b"gpgsig-sha256 "):
            raise Hold("NON_SSH_SIGNATURE_FORBIDDEN")
        else:
            i += 1
    need(len(blocks) == 1, "NON_SSH_SIGNATURE_FORBIDDEN")
    blk = blocks[0]
    need(
        len(blk) >= 3
        and blk[0] == b"-----BEGIN SSH SIGNATURE-----"
        and blk[-1] == b"-----END SSH SIGNATURE-----",
        "NON_SSH_SIGNATURE_FORBIDDEN",
    )
    body = b"".join(blk[1:-1])
    try:
        decoded = base64.b64decode(body, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise Hold("NON_SSH_SIGNATURE_FORBIDDEN") from exc
    need(decoded.startswith(b"SSHSIG") and base64.b64encode(decoded) == body, "NON_SSH_SIGNATURE_FORBIDDEN")


class SignedGitStore:
    """Only Git objects + refs carry state; no custom journal. Pinned existing test coordinator key.

    read() and successful CAS verify actual SSH-signed commit bytes. Competing
    rejected commits may be retained under non-authority conflict refs.
    """
    def __init__(self, root, config, key=None, *, create=False, genesis=None):
        supplied = Path(root).absolute()
        self.root = supplied.resolve()
        need(supplied == self.root, "NONCANONICAL_STORE_PATH")
        # Fresh exclusive local sandbox root only; caller decides its qualification.

        if create: self.root.mkdir(mode=0o700)
        need(self.root.is_dir(), "STORE_MISSING")
        self.home = self.root / "home"
        self.hooks = self.root / "hooks"
        if create:
            self.home.mkdir(mode=0o700)
            self.hooks.mkdir(mode=0o700)
        self.repo = self.root / "authority.git"
        self.key = Path(key).resolve() if key else None
        self.genesis = genesis
        self.config = config
        self.allowed = self.root / "allowed_signers"
        self.git = shutil.which("git")
        self.ssh_keygen = shutil.which("ssh-keygen")
        self.false_bin = shutil.which("false") or os.devnull
        need(self.git and self.ssh_keygen, "TOOL_UNAVAILABLE")
        self.env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "LANG": "C", "LC_ALL": "C",
            "GIT_AUTHOR_NAME": "R4 test coordinator",
            "GIT_AUTHOR_EMAIL": "r4-synthetic@example.invalid",
            "GIT_COMMITTER_NAME": "R4 test coordinator",
            "GIT_COMMITTER_EMAIL": "r4-synthetic@example.invalid",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+00:00",
            "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+00:00",
        }
        # Windows local fixture tools need the explicit OS loader/config roots
        # and a validated private temp. Git/user config remains isolated.
        if os.name == "nt":
            self.env = windows_child_environment(self.env, self.root, create, os.environ)
        allowed = ("r4-coordinator " + config["coordinator_public_key"] + "\n").encode("ascii")
        if create:
            self._raw([self.git, "init", "--bare", "--object-format=sha1", str(self.repo)])
            self.allowed.write_bytes(allowed)
            self.allowed.chmod(0o600)
        need(self.allowed.is_file() and not self.allowed.is_symlink() and self.allowed.read_bytes() == allowed, "PINNED_SIGNER_MISMATCH")
        need(self.repo.is_dir() and self.home.is_dir() and self.hooks.is_dir(), "STORE_MISSING")
        if self.key is not None:
            derived = self._raw([self.ssh_keygen, "-y", "-f", str(self.key)]).stdout.decode("ascii").split()
            need(" ".join(derived[:2]) == config["coordinator_public_key"], "COORDINATOR_KEY_MISMATCH")
        self._lock = threading.Lock()
        self.verified_count = 0
        self.commit_prepared = 0
        self.committed_count = 0
        self.cas_rejected_count = 0
        self._verified = set()

    def _raw(self, argv, raw=None, check=True):
        p = subprocess.run(argv, input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=self.env, timeout=30)
        if check and p.returncode:
            raise Hold("SUBPROCESS_FAILED_" + str(p.returncode))
        return p

    def _git(self, *args, raw=None, check=True):
        return self._raw([self.git, "--git-dir=" + str(self.repo),
                          "-c", "core.hooksPath=" + str(self.hooks),
                          "-c", "gpg.format=ssh",
                          "-c", "gpg.program=" + str(self.false_bin),
                          "-c", "gpg.x509.program=" + str(self.false_bin),
                          "-c", "gpg.ssh.program=" + str(self.ssh_keygen),
                          "-c", "gpg.ssh.allowedSignersFile=" + str(self.allowed),
                          "-c", "user.signingkey=" + str(self.key or ""), *args],
                         raw, check)

    def head(self):
        r = self._git("rev-parse", "--verify", AUTH_REF, check=False)
        if r.returncode:
            # Distinguish truly nonexistent ref from unreadable/corrupt ref.
            test = self._git("show-ref", "--verify", "--quiet", AUTH_REF, check=False)
            need(test.returncode == 1, "AUTHORITY_REF_UNKNOWN")
            return ZERO
        return ident(r.stdout.decode("ascii").strip())

    def parent(self, oid):
        p = self._git("cat-file", "-p", ident(oid)).stdout.split(b"\n\n", 1)[0]
        parents = [line[7:].decode("ascii") for line in p.splitlines() if line.startswith(b"parent ")]
        need(len(parents) <= 1, "NONLINEAR_COMMIT")
        return ident(parents[0]) if parents else ZERO

    def verify(self, oid, *, use_cache=False):
        ident(oid)
        if use_cache and oid in self._verified:
            return
        need(self.allowed.is_file() and not self.allowed.is_symlink() and self.allowed.read_bytes() == ("r4-coordinator " + self.config["coordinator_public_key"] + "\n").encode("ascii"), "PINNED_SIGNER_MISMATCH")
        # Row 24: require SSHSIG commit header before running git verify-commit (blocks PGP/X509 keyrings).
        commit_header = self._git("cat-file", "-p", oid).stdout.split(b"\n\n", 1)[0]
        _require_ssh_gpgsig_header(commit_header)
        v = self._git("verify-commit", oid, check=False)
        need(v.returncode == 0 and b'Good "git" signature for r4-coordinator with ED25519 key ' in v.stderr, "SIGNATURE_UNVERIFIED")
        # With exactly one known allowed ephemeral public key, success verifies
        # its signature. No claim this identifies an actual independent human.
        with self._lock:
            self.verified_count += 1
            self._verified.add(oid)

    def verify_chain(self, oid):
        """Check each unseen ancestor; no merge commits or missing parent."""
        seen = set()
        last = None
        while oid != ZERO:
            need(oid not in seen and len(seen) < 10000, "CHAIN_CYCLE_OR_BOUND")
            seen.add(oid)
            if oid in self._verified:
                # Verified oid does not attest whole ancestor chain; traverse
                # parent links regardless; immutable object content.
                self.verify(oid, use_cache=True)
            else:
                self.verify(oid)
            last = oid
            oid = self.parent(oid)
        if self.genesis is not None: need(last == self.genesis, "GENESIS_MISMATCH")

    def read(self, oid=None, *, require_current=True):
        now = self.head()
        if oid is None:
            oid = now
        ident(oid)
        if require_current:
            need(oid == now, "STALE_AUTHORITY")
        need(oid != ZERO, "UNINITIALIZED")
        self.verify_chain(oid)
        # Tree must contain one root regular snapshot, no extra journal or paths.
        entries = self._git("ls-tree", "-z", oid).stdout
        need(entries.count(b"\x00") == 1 and entries.startswith(b"100644 blob ")
             and entries.endswith(b"\tstate.json\x00"), "TREE_SCOPE")
        raw = self._git("show", oid + ":state.json").stdout
        value = strict(raw)
        need(type(value.get("config")) is dict and wire(value["config"]) == wire(self.config), "CONFIG_MISMATCH")
        if require_current: need(self.head() == oid, "AUTHORITY_READBACK_UNKNOWN")
        return value

    def prepare(self, expected, state, operation="policy result"):
        """Sign a successor of the exact expected head. This grants no authority."""
        need(self.key is not None, "READ_ONLY")
        ident(expected)
        if expected != ZERO:
            self.verify_chain(expected)
        need(type(operation) is str and "\n" not in operation and 0 < len(operation) <= 200,
             "COMMIT_MESSAGE_SCOPE")
        raw = wire(state)
        strict(raw)
        blob = ident(self._git("hash-object", "-w", "--stdin", raw=raw).stdout.decode("ascii").strip())
        tree_raw = ("100644 blob " + blob + "\tstate.json\n").encode("ascii")
        tree = ident(self._git("mktree", raw=tree_raw).stdout.decode("ascii").strip())
        args = ["commit-tree", "-S", tree]
        if expected != ZERO:
            args.extend(["-p", expected])
        args.extend(["-m", operation])
        oid = ident(self._git(*args).stdout.decode("ascii").strip())
        self.verify(oid)
        need(self.parent(oid) == expected, "WRONG_COMMIT_PARENT")
        with self._lock:
            self.commit_prepared += 1
        return oid

    def cas(self, expected, successor, *, retain_divergence=True):
        """Atomic local bare-Git expected-old update; no force push/remote."""
        ident(expected)
        ident(successor)
        self.verify(successor)
        need(self.parent(successor) == expected, "NONFASTFORWARD_OR_WRONG_PARENT")
        # The expected OID is part of Git's atomic update-ref operation.
        p = self._git("update-ref", AUTH_REF, successor, expected, check=False)
        if p.returncode:
            now = self.head()
            if now == successor:
                # Would require reconciliation if another actor independently
                # submitted identical signed bytes. Do not count another commit.
                return "UNKNOWN_ALREADY_CURRENT"
            need(now != expected, "CAS_ERROR_OR_UNKNOWN")
            with self._lock:
                self.cas_rejected_count += 1
            if retain_divergence:
                ref = "refs/heads/divergence/" + successor
                keep = self._git("update-ref", ref, successor, ZERO, check=False)
                if keep.returncode:
                    observed = self._git("rev-parse", "--verify", ref, check=False)
                    need(observed.returncode == 0 and observed.stdout.decode("ascii").strip() == successor,
                         "DIVERGENCE_RETENTION_UNKNOWN")
            return "HOLD_STALE_CAS"
        need(self.head() == successor, "AUTHORITY_READBACK_UNKNOWN")
        self.verify(successor)
        with self._lock:
            self.committed_count += 1
        return "COMMITTED"

    def commit(self, expected, state, operation="policy result"):
        # Only the atomic CAS grants authority; stale expected head need not be
        # evaluated by caller but a simulated competing writer may prepare it.
        oid = self.prepare(expected, state, operation)
        return self.cas(expected, oid), oid

    def metrics(self):
        # Measured logical final object bytes and ref bytes, not physical IO.
        loose = [p for p in (self.repo / "objects").glob("[0-9a-f][0-9a-f]/*")
                 if p.is_file()]
        refs = [p for p in (self.repo / "refs").rglob("*") if p.is_file()]
        return {"git_objects": len(loose),
                "git_object_bytes": sum(p.stat().st_size for p in loose),
                "git_ref_bytes": sum(p.stat().st_size for p in refs),
                "git_commits_prepared": self.commit_prepared,
                "git_authority_commits": self.committed_count,
                "git_cas_rejections": self.cas_rejected_count,
                "signature_checks": self.verified_count,
                "physical_bytes_written": "NOT_AVAILABLE"}
