# Pactweft R3: start a new research coordinator

**R3 research preview, December 2026.** This guide is for a new team. Start with
an empty R3 ledger. No earlier release, historical data, migration, or
budget transfer is required. One team has one active coordinator, not one
coordinator on every machine.

Pactweft coordinates bounded research and engineering work. Pactbraid records
one accountable writer and exact scope; Pacttally binds independent work
receipts; Pactreason admits and stops bounded investigations using evidence
rather than verbal agreement. It is a research operating system, not a voting
or monetary production ledger, a new cryptographic primitive, or an autonomous
agent executor.

## 1. Pick the roles and machines

| Role | Responsibilities |
|---|---|
| Owner | Approves scope, budget, methods, protected actions and publication. |
| Coordinator | Sole writer of the authoritative append-only journal and external current reference; admits, retains, verifies, and closes. |
| Builder | Writes one assigned artifact in an isolated workspace; delivers exact bytes and a source handback. |
| Independent replayer | Separate model family/person; runs the prescribed checker on exact bytes, returns actual outputs. |
| Publisher | Copies only separately authorized, eligible sealed output; never modifies the authoritative evidence. |

Prefer one Linux or macOS POSIX coordinator, with Windows, macOS, and Linux
workers. Windows workers do not need a local coordinator ledger.
Choose an owner-approved private staging repository and separate restricted
authority branch. Each task pins artifact, context, occurrence, checker policy
and writer. Store only approved screened source and receipts in staging; no
tokens, provider credentials, personal records, machine-specific paths or
private prompts.

## 2. Fresh R3 startup (no migration)

Use an existing Python 3.9+ standard-library-compatible interpreter and Git.
The following are the exact tested package names. See [the release index](PACTWEFT-R3-FRESH-RELEASE.md) for hashes and scope. Obtain them from an authorized distribution and verify each outer SHA-256 against its independently retained release pin. Never substitute an
old package or ignore integrity failures.

### macOS or Linux

Package: PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip.
Extract to a new directory; do not reuse any existing coordinator store.
Run from the extracted package:

    python3 --version
    git --version
    python3 -B verify_manifest.py
    CANON_TMP="$(python3 -B -c 'import os,tempfile; print(os.path.realpath(tempfile.gettempdir()))')"
    umask 077
    SCRATCH="$(mktemp -d "$CANON_TMP/pactweft-r3.XXXXXX")"
    export TMPDIR="$SCRATCH"
    python3 -B demo_fresh_r3.py "$SCRATCH/fresh-demo"
    python3 -B demo_fresh_r3_git.py "$SCRATCH/fresh-git-demo"

The first demo generates canonical fictional fresh config, starts with
zero tasks, zero used proposals, no legacy fences, records a single synthetic
proposal and consumes its one-use marker. The second repeats the same lifecycle
with an actual locally created disposable Git authority repository and eight
retained commits, not a network service. Both report PASS only for their
specified synthetic operation; actual work sent=false, live authority=NONE.
Each demo target must be new and outside the extracted package, so manifest rechecks remain valid. On macOS, resolving TMPDIR is required: the default /var path can traverse a symlink and is intentionally rejected. The commands above select a canonical private scratch root.

    FRESH_ADAPTER="$PWD/fresh_guarded_posix.py" python3 -B -m unittest -v test_fresh_posix
    FRESH_ADAPTER="$PWD/fresh_guarded_posix.py" python3 -O -B -m unittest -v test_fresh_posix
    python3 -B -m unittest -v test_git_anchor_cas
    python3 -O -B -m unittest -v test_git_anchor_cas

Repeat in normal mode. The candidate was actually executed on Linux: independent
fresh coordinator 8/8 and local Git CAS 6/6 in normal/optimized/repeat;
both fresh demos also passed in all three modes. Independent native macOS arm64 replay passed 8/8 and 6/6 on Python 3.9.6 and 3.14.9, each in normal, optimized and repeat modes, with both demos and the manifest passing. Real remote transport and real deployment remain NOT_RUN. No older runtime or migration is a prerequisite.

### Windows

Use the independently supplied Windows fresh coordinator TEST_ONLY candidate
and native V2 backend. The current Windows worker does not need a coordinator.
From a fresh authorized native NTFS test workspace:

    python --version
    python -B test_fresh_windows.py
    python -O -B test_fresh_windows.py
    python -B test_fresh_windows.py

Expected mock results: 8/8 each. Mock is not native NTFS evidence.
The fresh Windows demonstration uses the separate demo_fresh_windows.py
beside the exact fresh source files:

    python -B demo_fresh_windows.py --test-root '<approved-existing-private-local-NTFS-scratch-parent>'

Expected fresh synthetic result: initial zero history; after one example proposal,
used=1; no legacy fences; external effect NONE; REAL NOT_STARTED.
Independent native Windows x86_64 replay passed all three fresh demos on distinct private local NTFS roots, plus 2/2 demo mock controls and 8/8 fresh coordinator mock controls in each mode under Python 3.12.10. These are test-only results, not permission to launch a Windows real coordinator. Windows remains a valid
portable R3 worker: startup receipt WORKER_READY / authority NONE was actually
observed with native Python 3.12.10. Use the provided Windows worker startup script and exact approved R3 worker archive; see [Windows annex](PACTWEFT-R3-WINDOWS-IMPLEMENTATION-ANNEX.md). No migration.

## 3. How a real coordinator operates

The fresh guarded POSIX interface is ready for further qualification. Real
activation is not claimed by the synthetic demos. The independently trusted
root must establish one dedicated new authority reference in an authenticated
private repository, with no unauthorized writer, rewrite or deletion. Start
only when the ref is proved absent on a successful authenticated request and
the local store does not exist. Use a unique genesis identity and exact owner
approval, config, registry, store and source pins. Never reuse another team's
genesis, branch, store, or receipt. Test-mode data cannot initialize real mode.

The exact fresh interface uses canonical compact sorted ASCII JSON with no
trailing LF and separately retained SHA-256 pins. Configure scope, owner,
coordinator, approval_sha, separate artifact_root, context, budget, verifiers,
checker_sha, and families. Each family has cap, approved exact artifact/lane
aliases, method (AGDA_FORMAL or EXECUTABLE_NATIVE) and checker_sha. Configurable
budgets are proposal charges, not token limits. Maximum seven live local tasks
includes held custody. Two qualifying nonprogress outcomes stop that family;
new aliases or context rotation cannot reset its earned streak or spending.

The owner-approved root does the same committed sequence per operation:

  1. Independently authenticate the current external ref and local readback.
  2. Prepare exact input and a new reservation pinning prior committed ref,
     its reservation parent, current local head, operation, input SHA and
     fresh reservation id. Attempt one exact create-only or exact-parent CAS.
  3. Read the actual reserved ref back. Only then invoke the guarded local
     command with the exact receipt and input bytes.
  4. Retain exact local result in the next external commit, parented to the
     reservation. Authenticate fresh current readback, then check local status.
     A successful local result alone is not authority.
  5. For dispatch, mark first, retain the externally issued exact task,
     occurrence, marker, and input digest, consume once locally, then retain
     committed result before assigning the one admitted task. If effect
     issuance is ambiguous, freeze instead of dispatching twice.

Command form (absolute paths, exact approved pinned input, not sample hashes):

    python3 -B fresh_guarded_posix.py "$STORE" "$OP" --mode FRESH_R3_ROOT_GUARDED_POSIX_V1 --receipt "$RECEIPT" --receipt-sha "$RECEIPT_SHA" --json-file "$INPUT" --json-sha "$INPUT_SHA"

The mode above is the prospective real interface, not an instruction to activate
an unqualified deployment. For test fixtures use FRESH_R3_TEST_ONLY_V1 and new
test store; never relabel a fictional receipt as real. Operations: initialize,
status, admit, rotate, mark, dispatch, candidate, report, retire, ack, seal,
usage-start, usage-record, usage-unknown. The exact fresh initializer has only
config input; no historical snapshot or legacy retirement operation. Read
status with exact canonical empty JSON object and a new committed-current
receipt. A non-mutating status readback is not a lease for later effects.

### Git authority transport

The supplied git_anchor_cas.py is a source candidate tested on local bare Git.
It requires an operator-approved remote name, SHA-256 of the exact single
fetch/push URL (do not log or place credentials in the URL), one dedicated
refs/heads/pactweft/authority/<name> reference, canonical record bytes and exact
expected old object id (or ABSENT at genesis). Example:

    python3 -B git_anchor_cas.py --repo "$CHECKOUT" --remote origin --ref refs/heads/pactweft/authority/team-a --remote-sha "$REMOTE_SHA" inspect
    python3 -B git_anchor_cas.py --repo "$CHECKOUT" --remote origin --ref refs/heads/pactweft/authority/team-a --remote-sha "$REMOTE_SHA" advance --expected "$EXPECTED_OID" --record "$CANONICAL_RECORD"

The helper constructs an exact single-parent successor and performs an explicit
expected-OID Git lease; it does not rewrite history and does not use an
implicit tracking-branch lease or broad force push. Require server restrictions
against non-fast-forward, delete and unauthorized writers. An explicit lease
can permit rewrite in other tools; the candidate helper's exact parent check
is essential. GitHub REST PATCH with force:false alone is not documented exact
old-OID compare-and-swap. See https://git-scm.com/docs/git-push and
https://git-scm.com/docs/git-ls-remote and https://docs.github.com/en/rest/git/refs.
Current record bytes must be independently re-read. A failed/uncertain effect,
stale head or missing receipt is HOLD, no retry/refund or restore-as-fresh.
The transport result is not task authority. Actual network authentication,
server policy, remote deployment and effect delivery remain unqualified.

## 4. The normal research loop

- Admit one distinct bounded task; charge before outcome; exact repeated
  proposals cannot create duplicate tasks. If protected, NEEDS_HUMAN.
- The assigned builder hands back exact file, manifest and source evidence.
  PROPOSED_UNKNOWN is not proof. Independent native checker is separate.
- Builder ACK documents handoff; replayer ACK documents actual prescribed
  execution. Match one exact key and artifact SHA, method and checker policy,
  distinct permitted actors, evidence path and hash. Both ACKs retain UNKNOWN
  until independent scoped closure has their exact sorted hashes.
- Seal FINAL_FORMAL_PASS only for formal method actual observed success;
  FINAL_EXECUTABLE_PASS only for scoped executable method. FINAL_MISMATCH is
  not success. If a control fails due to parser/import/dependency error,
  record UNKNOWN, never semantic proof credit.
- Retire UNKNOWN only after exact independent effect/custody reconciliation;
  no refund or upgrade of historical outcome. Missing evidence is never an
  accusation or proof of receipt of work. Two-round stop is not disproof.
- Use provider-reported actual token counts when complete and verified. No
  token data means NOT_AVAILABLE, not zero. Never infer savings from compact
  receipts alone.

## 5. Independent verification and publication

Source, manifest and raw native receipts identify what was actually executed.
Verify exact candidate, compiler/tool version, positive tests, intended
semantic negative controls and failures. Preserve honest NOT_RUN/NOT_PROVED/
NOT_IMPLEMENTED. Publish only reviewed, authorized scope; the app release is
separate. Do not publish authority records, private staging URLs, account
identifiers, credentials, personal information or raw provider conversation
logs.

Actor labels and hashes are not cryptographic identity/signatures. This
implementation is a trusted-root research pilot, not a Byzantine consensus
system, a general operating-system isolation boundary, a proof of actual work
or intent, a distributed lock, or production security clearance. Hostile
same-account/administrator isolation, joint rollback detection and arbitrary
power loss remain unproved. Do not automatically turn research completion into
production deployment.
