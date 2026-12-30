# J6 + R5.11 Cold Audit R18: all findings

**Verdict: HOLD, with no MUST_FIX on any track.** Both R17 MUST_FIX rows and the proof runner HOLD row are closed. Runtime and tests are both CONCUR. Every HOLD row left depends on facts outside the packet, and none needs a code change.

| Track | Verdict | What drives it |
|---|---|---|
| 1. Proofs | HOLD | Outside facts only. Two of the rows are new: the packet doesn't name these assumptions |
| 2. Auth & controls | HOLD | The same outside facts |
| 3a. Runtime | CONCUR | OPTIONAL rows only |
| 3b. Tests | CONCUR | OPTIONAL rows only |
| 3c. Receipts | HOLD | Outside facts: who holds the key, and an independent run |

**Corrections to our earlier audits**
- **Proof assumptions:** R15 to R17 called the prompt's list of proof limits complete. A fresh pass found two assumptions it doesn't name, both in code unchanged since R13 (section 1 HOLD).

**Packet**
- Archive SHA-256: `47c193a5628952a7ad34b6d1bb7ef0cdabb8f87d472287d007d27f31571a87d2` (matches)
- `SHA256SUMS` SHA-256: `07a2c43214f131320be2021bc7bb37bcbc8a7fb6e01f2fcbee255339f9eebc28` (matches)
- 78 files, and all 77 manifest entries match.

**How it was read:** as text. Nothing from the packet was compiled or run, so counterexamples and "survives" results are derived by hand. A few Git and Python behaviors were checked with our own dummy files and repositories. Separate scripts did the hashing, Git object rebuild, signature check and log comparison. The compiler, mutation and Python logs are owner-supplied evidence.

**Severity:** MUST_FIX means a stated claim or control fails, or a safety property is broken. HOLD means an open gap, or something the packet can't settle. OPTIONAL means hardening.

**"Survives"** means the test suite would still pass with that check removed.

**Short names**
- `Lock`: `lean/C1J6PartialLock.lean`; `LockA`: `agda/C1J6PartialLockMirror.agda`
- `Auth`: `lean/C1J6AuthBoundary.lean`; `AuthA`: `agda/C1J6AuthBoundaryMirror.agda`
- `RT`: `runtime/r5_live_authority.py`; `CLI`: `runtime/pactweft-r5-live-authority.py`; `test`: `runtime/test_r5_live_authority.py`
- `prompt`: `CLAUDE-COLD-AUDIT-PROMPT-R18.md`
- `leanlog`: `raw_receipts/lean_4.37.1_wave10_r2_raw.txt`; `agdalog`: `raw_receipts/agda_2.9.0_wave10_r2_raw.txt`; `pylog`: `raw_receipts/python_r5_11_raw.txt`
- `snap`: `raw_receipts/r18_snapshot_git_objects.txt`; `runner`: `raw_receipts/runners/capture_r511_receipt.py`; `proofrunner`: `raw_receipts/runners/verify_wave10_r2.py`
- HWM: the external high-water mark

---

## 1. Proofs

All `lean/` and `agda/` files, the axiom script and the six mutants are byte-identical to R13 through R17, checked by hash. Both proof logs are new captures, and their compiler output is identical to R17. This round also took a fresh adversarial pass over the unchanged statements, which found the two new HOLD rows below. Neither makes a theorem false. The findings below carry over with the same line numbers. Only their match to the new prompt was rechecked.

### MUST_FIX

None.

### HOLD

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Same votes, different list (new; widens the instance id row) | Lock:1030-1034; LockA:889-892; prompt:16 | `ScopeUnique` compares logs as exact lists. Take `both`, and `both` with one prepare vote repeated. They hold the same votes, but a scope may accept the first as instance 9 and the second as instance 12, under the same policy, domain and observation id. `ScopeUnique` still holds, and the open gate can release both. Reordering votes does the same. | State one more outside premise: scope accepts only one canonical form of a log, sorted and without repeats. Or make `ScopeUnique` treat logs that include each other as equal; that is a stronger premise, so the existing theorems and fixture should still follow, but both stacks would need a rerun. | Known by reading. Lock:1030-1031 says "exact observed bytes" and that real encoding must justify the premise, but nothing names repeats or order. **Unknown:** whether the real scope check normalizes logs. **All our earlier rounds missed this** |
| Unsigned release conditions (new) | Lock:222-242; LockA:201-210; Auth:392-425; AuthA:422-434 | `effectsSettled`, `custodySettled`, `writer` and `verifier` are caller inputs. No vote tag, closure tag or scope check covers them. Changing `effectsSettled` from false to true turns a hold into a release with the same signatures. `writer ≠ verifier` compares two numbers that aren't tied to the roster or to any signer. | Add these to the prompt's outside assumptions. Don't add them to `ClosureTag`, because log signers would then vouch for effects. If proof is wanted, use a separate signed receipt. | Known. Lock:222-224 calls them independent premises, but prompt:15-18 omits them. **Unknown:** who sets them, because nothing links the runtime's similar flags (RT:437-438) to the proofs. **All our earlier rounds missed this** |
| Closed-log boundary (narrowed) | Auth:438-467,519-530,548-556; AuthA:442-471,519-538,555-560 | The closed gate alone still accepts a truncated `aDone` that enough signers signed. Its boundary is now `seen` itself, so `ClosureBound` holds by construction. Only the external `ClosureSound` premise rules the truncation out. `HonestClosureSound` in turn assumes each honest signer signs only the unique complete log, and an honest signer with a partial view breaks that. | No proof change is needed. Wherever the gate is used, name `ClosureSound` as an assumption and document how signers establish that a log is complete. | Known, and stated honestly at Auth:446-448 and prompt:15. **Unknown:** what signers know, their honesty, and which relation is the real log |
| Instance id (narrowed) | Lock:1030-1048; LockA:889-909; Auth:792-796; AuthA:796-807 | `ScopeUnique` compares instances only under one policy, domain and observation id. A scope that accepts `both` as (observation 10, instance 9) and (observation 11, instance 12) satisfies it, and suitable tags pass both. It also can't detect a log that mixes votes from two instances under one label, because vote tags carry no instance id. | Add two named premises: one log has only one observation id, and every vote in an accepted log belongs to its instance. | Known. The prompt now states the limit (prompt:16). **Unknown:** the real slot-to-domain mapping |
| Prior lock (unchanged) | Lock:79-90; LockA:84-93 | The prior lock uses commit votes only. If R4 also locks on prepared certificates, `LockRefinement` accepts an actor who breaks that lock. | Quote R4's lock rule, then match it. | Known: the prompt says this is unchanged. **Unknown:** R4's rule |

### OPTIONAL

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Committee policy, open | Lock:732-764; LockA:643-670; Auth:418-426 | At `Q = 3`, the 3-actor case passes the open gate with `F = 0` if `scope` allows it. No theorem shows a hold for a mismatched policy. | Add one `F = 0` hold per gate against the fixed `F = 1` scope. | Known; the prompt lists it as open |
| Honest-signer fixture, open | Auth:532-546; AuthA:539-552 | The only `ClosureSound` example has no faulty signer, so the `bad` weight bound is never tested with a real fault. No theorem shows that `ClosureSound` can fail, and none applies `closed_release_real_verdict` to a concrete log. | Add a faulty signer within `F`, a proof that an always-true verifier breaks `ClosureSound`, and one worked verdict for `aDone` or `both`. | Known. By hand, an always-true verifier accepts both `aDone` and `both`, which contradicts uniqueness |
| Single-instance theorem is narrow, open | Auth:792-796; AuthA:796-807 | Both releases must share the same verifiers, pins, custody, verdict, tags and `admissible`, though the proof uses only the scope premise and the log. | Let those arguments differ between the two releases. | Known; `single_instance_unique` (Lock:1035) already covers the general case |
| Implicit variable, open | Auth:572-577 | `realComplete` isn't declared in this theorem, so it relies on Lean adding undeclared names automatically. Agda declares it. | Add it to the binder list. | Known by reading; the supplied log shows the theorem compiled |
| Agda headers, open | `agda/C1.agda:1`; `agda/WeightedBilateral.agda:1`; `agda/WeightedD2.agda:1` | `--without-K` isn't declared in these files. | Leave as is while they stay pinned. | Known; the prompt lists it as open |

### The new `ClosureSound` and its lemmas

| Question | Result |
|---|---|
| Does it link accepted signatures to the real log? | Yes. For every log, signer list and tag list, accepted signatures imply that the log is complete and unique |
| Can it be satisfied? | Yes. The fixture satisfies it for every roster, weights, `Q`, `F` and expected log, at fixed domain 9, observation id 10, instance 9 and occurrence 1 |
| Is it trivially true or false? | No. An always-true verifier makes it false. It is trivially true only if the verifier accepts nothing, and then the gate can't release |
| Is `realComplete` out of the caller's hands? | Yes for the gate, which no longer takes it. Choosing the true relation in the theorems remains an outside assumption |
| Does the `aDone` hold depend on the signatures? | Yes. Its proof uses the accepted `ClosureSignatures` |
| Is the honest-signer bound correct? | Yes. Faulty weight at most `F` and signer weight above `F` give an honest signer with positive weight |
| Is anything circular or vacuous? | No. `ClosureSound` and a real `both` log can hold together; only releasing `aDone` contradicts them |

**Lean/Agda drift:** none found in R13, and nothing has changed since. All nine new Lean theorems have Agda counterparts.

---

## 2. Auth & controls

### MUST_FIX

None.

### HOLD

The closed-log boundary, instance id, same-votes and unsigned-conditions rows in section 1 also hold this track. There are no separate HOLD rows for the auth gates or controls.

### OPTIONAL

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Mutants use local copies, open | `raw_receipts/mutants/` (all six files) | Each file defines its own weakened predicate. None edits the real module or compiles the original control file, so a later change to the real gate would go unnoticed. | Prove that the real predicate equals the local copy plus the removed check, or patch the real module and rerun the control. | Known. The prompt now says so accurately (prompt:13,18) |
| Closed-gate tag tests, open | Auth:737-752; AuthA:754-775 | The holds cover instance, domain and signer weight only. | Add the remaining fields, a rejected token, a duplicate signer and a mismatched receipt instance. | Known; the prompt now lists all of these as open |
| Accountability can be empty, open | Auth:76-94; AuthA:98-113 | If every culprit's key is compromised, the theorem names no one. | Bound the intact culprit weight. | Known. The prompt now lists it as open |
| Unused premise, open | Auth:86; AuthA:105-113 | `DistinctPins` is required but never used. | Remove it from this theorem. | Known; the prompt lists it as open |
| Second committee, open | Auth:697-710; AuthA:708-720 | Only a conflict is shown, and actor 2 never votes or signs. | Add a benign release, and a case that uses actor 2. | Known; the prompt now lists both parts as open |

### Attempts to break the authenticated gates

| Attack | Result |
|---|---|
| Release a truncated log without assuming `ClosureSound` | **Succeeds**, as the source states |
| Release it with `ClosureSound`, when `both` is the real log | Blocked |
| Fill the signer set with faulty actors | Blocked if faulty weight is at most `F` |
| Repeat a signer, or use one marked compromised | Blocked |
| Change the roster, weights, `Q` or `F` | Blocked unless the scope verifier and every counted signer accept that policy |
| Choose a convenient `admissible` set | Blocked: it can contain only `seen` |
| Reuse a receipt or closure tag for another instance | Blocked |
| Give one log two instances under different observation ids | **Succeeds**; see the instance id row |
| Repeat or reorder votes to get a second instance | **Succeeds**; new HOLD row |
| Change the effects flag, custody flag, writer or verifier under the same signatures | **Succeeds**; new HOLD row |
| Attach the wrong verdict, since closure tags don't sign it | Blocked: the gate derives it from the signed log |
| Find a slashable pair that the honest-actor theorem misses | None: `pair_bridge` covers all four cases |
| Find a legal history that contains a bad pair | None: `legal_no_bad_pair` covers every pair |

**Accepting witnesses:** the `aDone`, `both` and 3-actor cases satisfy every gate premise together in both stacks.

### The 18 controls per stack

All 36 files are byte-identical to R12 through R17, and the definitions they test are unchanged. Every one has a single fault and notices the weakening it targets.

| Controls | Predicate tested |
|---|---|
| Tag and signature (8) | `ValidTag` or `Creditable`, in full |
| Other occurrence, unknown effects, partial log (3) | Base gate, in full |
| Bare certificate, stray commit (2) | Base gate, in full |
| Invented prior, stale prior (2) | `DerivedPriorLock`, in full |
| Old citation control (1) | `Justifies` only |
| Missing citation (1) | `CurrentLockGuard`, in full |
| Unbacked citation (1) | `BackedJustifies`, in full |

### The six mutants

| Mutant, one per stack | Removes only the intended check? | Matching statement then provable? | Mutates the real module? |
|---|---|---|---|
| `Valid` | Yes | Yes, on the bare-certificate log | No, local copy |
| `CommitVotesBacked` | Yes | Yes, on the stray-commit log | No, local copy |
| Certificate membership | Yes | Yes, on the unbacked-citation log | No, local copies of `ReadyFrom` and `BackedJustifies` |

They cover 3 of the 18 controls per stack.

---

## 3a. Runtime

"Strict" means `require_remote_cas_before_admit` is on. "Waived" means it is off. "The flag" is `--accept-unverified-head`. The mark is the HWM file. A fetch is "refused" when Git returns an error, and "stalled" when it hits the 30-second limit.

### MUST_FIX

None. Both R17 rows are closed.

### HOLD

None.

### OPTIONAL

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| The lock can wait forever, open | RT:768-774 | `flock` has no time limit, while every Git call has one. If a process holding the lock is suspended or stuck on a slow drive, every command that uses the mark hangs, including `status` and `reconcile`. After a landed push, the operator sees no exit 3 and no `successor`. | Retry with `LOCK_NB` for about 30 seconds, then raise `HWM_LOCK_TIMEOUT`. After a push, the existing wrapper turns that into exit 3. | Known. A crashed holder is not a problem, because the system releases its lock |
| Lock failure misreports the mark in `reconcile`, open | RT:763-770,2066,2073-2075,2228; test:1043 | `reconcile` opens the lock for writing before it reads the mark. If it can't, as on a read-only disk, a healthy mark that needs no update gives `HWM_WRITE_FAILED_LOCAL_STATE`. A mark that proves a local rewind gives the same status, so `REWIND_DETECTED` is lost. R5.9 reported both correctly. | After an `OSError`, repeat the check with `update=False`. Report a rewind if found, and keep exit 2 otherwise only if an update was needed. The test at test:1043 then needs a mark that is behind. | Known by reading. Fails safe: still exit 2 |
| Deleted lock file splits the lock, open | RT:763-770 | If someone deletes or replaces `<hwm>.lock` while it is held, the next process creates and locks a new file. Both then write, and the R16 update race is back. | After locking, compare the open file with the path (device and inode), and retry if they differ. Document that the lock file must not be deleted. | Known. Nothing in the engine deletes it, and only the same user can |
| Preflight doesn't test the lock, open | RT:723-736,770,1240 | On a drive that supports hard links but not `flock`, init passes the preflight, moves the local ref, then exits 3 and leaves a workspace with no mark. | Also take and release a lock on the preflight's temp file, and refuse with `HWM_LOCK_UNSUPPORTED`. | Known from code; nothing is pushed. **Unknown:** whether V uses such a drive |
| Exit 3 when nothing was pushed, open | RT:840-852, reached from RT:1383,1432,1487,1529,1581,1652,1732,1998 | Every changing command and `publish-cas` can advance the mark before pushing. If the folder sync fails there, the command exits 3 with no `successor` and no `remote_landed`, although only the mark changed. | Add `phase: "MARK_ONLY"` and `remote_landed: false` when this happens before the push. | Known; errs on the safe side |
| Cause of a mark failure is dropped, open | RT:2084-2088 | Several causes share one label in `reconcile`. A missing mark folder becomes `HWM_WRITE_FAILED`, and a mark from another authority becomes `HWM_DAMAGED`. | Add a `local_hwm_error` field with the original reason. | Known; affects diagnosis only |
| Some damaged marks still print no heads, open | RT:777-798,2087-2088 | A mark with unsafe permissions raises `PRIVATE_FILE_MODE`. A mark whose `min_admitted` or `min_charged` is text raises `TypeError`. Both stop `reconcile` with a plain `HOLD`. | Check that both counters are integers. Treat unsafe permissions as damaged in `reconcile`. | Known; exit 2 |
| No recovery note for a damaged mark, open | RT:29-32,1878 | `reconcile` now names the damage, but `restore-hwm` still refuses with `HWM_ALREADY_EXISTS`. The header covers only a lost mark. | Add one line: confirm the head independently, move the damaged file aside, then run `restore-hwm`. | Known |
| Non-ASCII ref stops `reconcile`, open | RT:987,2118 | A remote can also list a ref with a non-ASCII name that ends in the pinned ref. Decoding raises `UnicodeDecodeError`, which the handler doesn't catch, so no heads are printed. | Convert decoding errors to `REMOTE_INVALID`. | Known. Exit 2. Git lists such a ref on our own dummy repository |
| Restore log can miss a restore, open | RT:1942-1969 | The log line is written after the mark. After a crash between the two, a failed log write, or a folder sync failure, the mark exists with no entry. A second run stops with `HWM_ALREADY_EXISTS`, so the entry can't be added later. | Always print the signed line in the output, including on that error. To cover a crash as well, write an "attempt" line before the mark. | Known. A failed write is reported as `restore_log_written: false`. An attempt line may exist with no mark, so label it as an attempt |
| Short log write counts as success, open | RT:1963-1965 | The number of bytes written isn't checked. A cut-off line is reported as `restore_log_written: true`, and the next entry joins onto it. The folder isn't synced after the log is first created. | Loop until all bytes are written, start a new line if the file doesn't end with one, and sync the folder. | Known. **Unknown:** how likely a short write is on the real file system |
| Log entries can't be ordered or counted, open | RT:1931-1940 | An entry has no time, no link to the previous entry and no observed remote head. Removing, copying or reordering lines leaves every signature valid. | Add a UTC time, the hash of the previous line and the observed remote head. | Known. This can't show that the last lines were removed |
| Label after a hand-repaired remote, open | RT:29-32,1905-1906 | After the documented repair, the remote matches local, so the output and log say `PINNED_REMOTE_IN_SYNC`, although only the operator checked the head. This is the one R17 row that prompt:27 leaves out. | Tell operators in the recovery note to record the outside check. | Known; wording only |
| Roster warning has gaps, open | RT:430,1449-1470,1474 | The warning covers `revoke-key` under the host-role policy, as claimed. It is silent when `advance-epoch` expires the last key in a role. It is also silent when that policy is waived and only one reviewer is left, though a different reviewer must still release holds. | Move the check to a helper, call it from both commands, and also warn when fewer than two reviewers are active. | Known; the prompt doesn't claim these cases |
| Compromised owner during work, open | `cmd_rollback`; prompt:27 | The owner can't be marked `COMPROMISED` during active work or after rollback. | Let `rollback` also set the owner's status. | Known, and the prompt says it is open. Rollback does stop the authority |
| Fetch note doesn't mention stalls, new | RT:38-40,2112-2117 | `REMOTE_FETCH_FAILED` now also covers timeouts and local system errors. The header says only that Git "refused or dropped" the fetch, and the `TimeoutExpired` detail is no longer shown. | Add "or it timed out, or couldn't be started locally" to the note. | Known; wording only |

**V's decision, not graded as a defect:** moving the pinned HWM path needs a new authority.

### Every change since R17

| Lines | Change | Declared in the prompt? |
|---|---|---|
| RT:2; CLI:2,22 | Version and engine hash | Yes. The hash pinned in the CLI matches the engine file |
| RT:2073-2075 | `except (OSError, EffectUnknown)` moved ahead of `except Hold`; its body is unchanged | Yes (prompt:26) |
| RT:2112-2115 | The fetch has its own `try` | Yes (prompt:25) |
| Guard and both core modules | Byte-identical | Not applicable |

### Side effects of the two fixes

| Question | Result |
|---|---|
| Can an exception escape the inner `try`? | Only a `Hold` from the remote or ref check, and both checks have already passed with the same values |
| The fetch can't start locally | Now `REMOTE_FETCH_FAILED`, followed by the ancestry checks. Before, it was `UNREACHABLE` |
| Partial objects after a killed fetch | They can't produce a false "verified", because the full chain is replayed from the store. No ref moves |
| Partial history read as a fork | If a middle commit were missing, `reconcile` could report `DIVERGED` with exit 2. That fails safe, refused fetches already behaved this way, and there is no evidence that a killed fetch leaves such a gap |
| Stalled fetch in `adopt-remote` or `restore-hwm` | Unchanged. It stops with exit 2 before anything moves |
| Does the reordered handler swallow anything? | No. The folder sync failure is the only `EffectUnknown` the mark check can raise, and every other `Hold` still reaches its own branch |
| After a folder sync failure | The new mark is normally already in place, so "failed" is cautious. A second run normally reports `OK` |
| Exit 3 | Can no longer come from `reconcile`. Changing commands and `restore-hwm` still use it |

### `reconcile` states

**Mark is OK**

| Remote | Fetch | Top status | Sync status | Exit | `remote_verified` | Correct? |
|---|---|---|---|---|---|---|
| Same head | Not needed | `RECONCILED_LIVE_STATE` | `IN_SYNC` | 0 | true | Yes |
| Ahead, valid, contains the mark | Works | `RECONCILED_LIVE_STATE` | `REMOTE_AHEAD` | 0 | true | Yes |
| Ahead, valid, already stored locally, contains the mark | Refused or stalled | `LOCAL_STATE_ONLY` | `REMOTE_AHEAD` | 0 | true | Yes; that exact head was checked |
| Ahead, invalid chain | Works, or refused or stalled but already stored | `REMOTE_PROBLEM` | `UNVERIFIED_REMOTE` | 2 | false | Yes |
| Older, strict | Works, refused, stalled or skipped | `REMOTE_PROBLEM` | `REMOTE_REWIND_OR_FORK_DETECTED` | 2 | false | Yes |
| Older, waived | Works or skipped | `RECONCILED_LIVE_STATE` | `LOCAL_AHEAD` | 0 | false | Yes; normal unpublished work |
| Older, waived | Refused or stalled | `LOCAL_STATE_ONLY` | `LOCAL_AHEAD` | 0 | false | Yes |
| Diverged, known locally | Works, refused, stalled or skipped | `REMOTE_PROBLEM` | `DIVERGED` | 2 | false | Yes |
| Ahead, valid, already stored locally, lacks the mark | Works, refused or stalled | `REMOTE_PROBLEM` | `REMOTE_REWIND_OR_FORK_DETECTED` | 2 | false | Yes |
| Head unknown locally | Refused, stalled or skipped | `LOCAL_STATE_ONLY` | `UNKNOWN` | 0 | false | Yes; the header explains refusals |
| Empty, strict, genesis only | Not needed | `RECONCILED_LIVE_STATE` | `REMOTE_UNINITIALIZED` | 0 | false | Yes; first publish pending |
| Empty, strict, longer chain | Not needed | `REMOTE_PROBLEM` | `REMOTE_UNINITIALIZED` | 2 | false | Yes |
| Empty, waived | Not needed | `RECONCILED_LIVE_STATE` | `REMOTE_UNINITIALIZED` | 0 | false | Yes; can't be told from never published |
| Duplicate ref or malformed commit id | Not reached | `REMOTE_PROBLEM` | `REMOTE_INVALID` | 2 | false | Yes |
| Listing fails or times out | Not reached | `LOCAL_STATE_ONLY` | `UNREACHABLE` | 0 | false | Yes |

**Mark has a problem**

| Mark | Remote | Top status | Exit | `remote_verified` | Correct? |
|---|---|---|---|---|---|
| Rewind or fork | Ahead, contains the mark | `REWIND_DETECTED` | 2 | true | Yes; `adopt-remote` can recover |
| Rewind or fork | Any other state | `REWIND_DETECTED` | 2 | false | Yes |
| Missing | Any | `HWM_MISSING_LOCAL_STATE` | 2 | false | Yes |
| Damaged content or wrong authority | Any | `HWM_DAMAGED_LOCAL_STATE` | 2 | false | Yes; remote problems still show in the sync status |
| Update needed, and the lock, write or folder sync fails | Any | `HWM_WRITE_FAILED_LOCAL_STATE` | 2 | false | Yes |
| Level, lock can't be opened | Any | `HWM_WRITE_FAILED_LOCAL_STATE` | 2 | false | **No** (OPTIONAL); honest state shown as a problem |
| Proves a rewind, lock can't be opened | Any | `HWM_WRITE_FAILED_LOCAL_STATE` | 2 | false | **No** (OPTIONAL); right exit code, wrong status |

**Other cases**

| Case | Result | Correct? |
|---|---|---|
| Mark waived and no path given | As in the first table, with `local_hwm_status: UNCHECKED` | Yes |
| Remote not checked | Set by the mark; `remote_verified` is null | Yes |
| Required mark path missing, or path doesn't match the pin | `HOLD`, exit 2, no heads | Yes; caller error |
| Local head moves during the run | `HOLD`, exit 2 | Yes; run it again |

**What `reconcile` writes:** it creates and locks `<hwm>.lock`, moves the mark forward after a full local replay, and stores fetched objects. It never creates a mark and never writes a local ref, a remote ref or the restore log. The lock is released before any network call.

The `restore-hwm`, restore log, lock and mark-failure tables in the R17 report still apply, because that code is identical. The one change is that a folder sync failure in `reconcile` now gives `HWM_WRITE_FAILED_LOCAL_STATE` with heads and exit 2.

---

## 3b. Tests

### MUST_FIX

None.

### HOLD

None.

### OPTIONAL

The first group covers the R5.10 and R5.11 branches, ranked by what gets through.

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Mark lock untested, open | RT:763-774,854-859 | No test has two writers. Removing both `flock` calls survives, and a slower writer could then replace a newer mark with an older one. | Hold the lock in a second process, start an update, and check that it waits and that the higher mark stays. | Known: only guard for updates. The race itself was graded OPTIONAL |
| Damaged or unwritable mark, remote ahead, open | RT:2190-2191 | Only `HWM_MISSING` is tested here. Dropping the other two names survives, and `remote_verified` would be `true` with no usable mark. | Repeat test:939 with a damaged mark and assert `false`. | Known. The command would still exit 2 |
| Mark problem while offline, open | RT:2224-2235 | Only a rewind is tested offline. If `LOCAL_STATE_ONLY` moved above the other mark cases, they would exit 0 when offline. | Repeat test:996 with a missing and a damaged mark. | Known |
| Restore log keeps history, open | RT:1958; test:968-972 | The test reads only the last line. Removing `O_APPEND` survives, because the second record is longer and overwrites the first. | Assert two lines after test:966, and verify both signatures. | Known |
| Restore log for an unverified head, open | test:968-973,1020 | The signature and `head_verified_by` are checked only for the level case. A log that always said `PINNED_REMOTE_IN_SYNC` would survive. | Verify the last line after test:1020, and expect `NONE` and the genesis head. | Known. The code writes the right value today |
| Restore log failure, open | RT:1956,1968-1969 | `restore_log_written: false` is never tested. | Make the log a symlink. Assert `false`, a restored mark and an unchanged link target. | Known |
| Folder sync failure elsewhere, open | RT:840-852 | Partly closed: swallowing this error now fails the suite, through `reconcile`. Exit 3 from `restore-hwm` and the changing commands is still untested. | Fail the folder sync during a restore and expect exit 3. | Known |
| `cause` field, open | RT:1111-1114; test:740-776 | No test reads it, and neither post-push failure test produces it. | Fail the second `verify_live_chain` call with the remote policy on, and assert `cause`. | Known; affects diagnosis only |
| Other damaged marks, open | RT:783-794,2084 | Only invalid JSON is tested. | Add another authority's root first. | Known. If the mapping were lost, the command would still exit 2 |
| Lock file symlink, open | RT:764 | Never tested. | Expect `SYMLINK_FORBIDDEN`. | Known: backed up by `O_NOFOLLOW` |
| Link preflight in `restore-hwm`, and cleanup, open | RT:829-832,837-838,1880 | Only the init preflight is tested. | Reuse the failing `os.link` on a restore, and assert that no mark exists. | Known. Without it, the restore still fails before writing |
| Write-failure test is narrow, open | test:1036-1047 | Partly closed: the comment is corrected. The test makes the lock file read-only, so it never reaches a mark write, and it would fail if run as root. | Add a failure in the temp file or `os.replace`. | Known |
| Made-up reason code, open | test:980-989; RT:993 | The test injects `REMOTE_REF_AMBIGUOUS`. The runtime's code is `REMOTE_AMBIGUOUS_REF`, and the real duplicate-ref check is never reached. | Feed duplicate `ls-remote` lines through the real function. | Known. The `REMOTE_INVALID` mapping itself is tested |
| Stalled fetch, other cases, new | RT:2112-2117; test:907-922; prompt:25 | Only a rewound remote is tested with a stalled fetch. A fork, a bad chain already stored locally and an unknown head aren't. Dropping `OSError` from RT:2114 also survives. | Reuse the stub at test:817 and test:802, and add one case where it raises `OSError`. | Known. By reading, all of these work today |

The second group covers older branches, validators and wording.

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Key status rules on replay, open | RT:479; test:254-261 | The four rules are tested by direct calls only. Deleting the call to them in `validate_state` survives. Replay would then accept an owner-signed state with an unknown status such as `SUSPENDED`, or an expiry of 0. | Add one signed attack with a bad reviewer status, and expect `KEY_STATUS_INVALID`. | Known. An unknown status counts as inactive, so this alone doesn't allow a false approval |
| Lower-impact untested checks, open | Check list below | 18 validator items could be removed without failing the suite, the same as in R17. | One table-driven test that changes one field at a time. | Known. None alone allows a false approval or extra charge in a workspace made by `init-authority` |
| Remote readback after a push, open | RT:1030-1067 | Push exceptions, readback failure and a changed remote head (RT:1059) are untested. | Move the mirror during the readback, and expect `EFFECT_UNKNOWN_REMOTE_READBACK`. | Known |
| `remote_verified` when level, open | RT:2137 | Both sides rewound together is still untested. | Rewind both and assert `false`. | Known. The command still exits 2 |
| Other `adopt-remote` branches, open | RT:1787,1794-1812,1814,1835-1849 | Untested: no pinned remote, already level, failed fetch, and update, readback or race failure. | Start with "already level" while the mark is ahead. | Known |
| Other `restore-hwm` branches, open | RT:1875-1876,1892,1900,1904,1913,1919 | Untested: HWM policy off, no path, the signing probe, unreachable remote, failed fetch, and an owner inactive only on the remote. | Add the remote-inactive owner first. | Known |
| Other `reconcile` branches, open | RT:2050-2235 | Partly closed: a fetch timeout is tested. Untested: a timeout while listing, a failed fetch with nothing proven, no pinned remote, a malformed occurrence id, `ABSENT`, a local fork against the mark, and an offline call with a successor. | Add the listing timeout first. | Known |
| List of open test items still has gaps, narrowed | prompt:34 | It leaves out the lock file symlink, the link preflight in `restore-hwm`, marks damaged in other ways, a failed write or replace of the mark, the made-up reason code, attacks with a second guard, the rollback group and the 30-name list. It also counts one check twice: RT:479 is one of the 18 untested checks. | Add the missing rows, and write "17 other lower-impact validator checks". | Known. The line doesn't claim to be complete |
| Attacks with a second guard, open | test:558,1586,1589,1592,1639,1644,1660,1714,1717,1722 | Something else would also refuse these inputs. For example, the owner-key test leaves the old `allowed_signers` file, so the store would refuse with `PINNED_SIGNER_MISMATCH`. | Owner key: also rewrite `store/allowed_signers`. Folder mode: use an otherwise valid copy. | Known. Losing a named check still fails the suite, on the reason text |
| Rollback group, open | RT:522,558,697,698; test:1673 | All four give the same reason, so any one can be removed unnoticed. | Call `validate_state` directly for RT:522 and 558. | Known: they back each other up |
| 30-name list, open | test:1767-1800 | It compares test names, not checks. | Compare against the reason strings in `validate_transition`. | Known. The list matches the code today |
| Nine older assertions, open | See the table below | Still absent, and the prompt now says so. | Restore item 3 first. | Known |
| `-I -S` without `-B`, open | test:33-34,303 | Still simulated on V's Mac. | Run it once on a Python that doesn't force the flag. | Known, and stated in the header and prompt |

### The two new tests

| Question | `reconcile_stalled_fetch_timeout_with_proven_rewind` (test:907-922) | `reconcile_hwm_dir_fsync_failure_prints_head` (test:1047-1072) |
|---|---|---|
| Reaches its branch? | Yes: RT:2114-2117, then the ancestry check and RT:2230 | Yes: RT:840-852, then RT:2073-2075 |
| Does anything refuse earlier? | No. The mark is valid, and the real listing returns the older head | No. The older mark is well formed and matches the second commit, so the update runs |
| Does undoing the fix fail the suite? | **Yes.** The result would be `UNREACHABLE` and `LOCAL_STATE_ONLY` | **Yes.** The error would be raised again, and the call would return nothing |
| Does the stub act like the real failure? | Yes. The real fetch raises the same `TimeoutExpired` after 30 seconds | Yes. Only folder syncs fail; file syncs still run |
| Restored afterwards? | Yes, in `finally` | Yes. Both `os.fsync` and the original mark |
| Exit code observed? | No. It is a library call, logged as `null` | No, for the same reason |

Exit code 2 for both statuses is covered by command-line tests at test:889 and test:1043.

### Full validator check list

- **Tested:** removing the check fails the suite.
- **Backed up:** the check survives, but something else refuses the same input.
- **Untested:** the check survives and nothing else refuses the input.

| Validator | Total | Tested | Backed up | Untested |
|---|---|---|---|---|
| `validate_state` | 47 | 22: RT:470, 473, 474, 476, 482, 484, 486, 514, 515, 516, 517, 525, 532, 534, 539, 546, 554, 560, 562, 566, 568, 573 | 16: RT:464, 465, 467, 469, 471, 472, 489, 520, 522, 536, 537, 556, 558, 564, 565, 572 | 9: RT:442, 463, 478, 479, 493, 495, 513, 550, 571 |
| `validate_genesis_state` and its replay call | 4 | 3: RT:585, 594, 884 | 1: RT:593 | 0 |
| `validate_receipt_fields` | 8 | 4: RT:408, 411, 413, 422 | 2: RT:409, 424 | 2: RT:389, 412 |
| `validate_hold_release_receipt` | 6 | 5: RT:430, 431, 433, 437, 438 | 1: RT:429 | 0 |
| `validate_policy` | 11 | 11: RT:297, 312-319, 324, 327 | 0 | 0 |
| `validate_key_status_map` | 4 | 4: RT:269, 271, 272, 274 | 0 | 0 |
| `validate_inventory` | 12 | 6: RT:235, 252, 254, 255, 259, 260 | 1: RT:253 | 5: RT:232, 233, 240, 250, 251 |
| `build_store_config` | 5 | 0 | 5: RT:1148, 1149, 1161, 1163, 1165 | 0 |
| `open_workspace` | 15 | 9: RT:1185, 1187, 1188, 1190, 1192, 1194, 1197, 1201, 1205 | 4: RT:1189, 1191, 1196, 1198 | 2: RT:1186, 1195 |
| `read_commit_state` | 3 | 1: RT:382 | 2: RT:380, 384 | 0 |
| **Total** | **115** | **65** (R17: 65) | **32** (32) | **18** (18) |

Every validator is byte-identical to R17, with the same line numbers.

**What is still untested, ranked**
1. **Key status call on replay:** RT:479.
2. **Labels and range in signed state:** state schema and mode (RT:463), grant schema and mode (RT:513), epoch range (RT:478).
3. **Unknown or missing fields:** RT:240, 389, 442, 493, 495, 550, 571, and the true/false type check on receipts (RT:412).
4. **Inventory and workspace labels and names:** RT:232, 233, 250, 251, 1186, 1195.

**Untested halves of tested checks:** evidence hash format (RT:417), rollback reason format (RT:486), a stray signature with no receipt (RT:525), held and rolled-back counts (RT:577-578), genesis status and key status (RT:586-588), the 8-actor limit (RT:235), the owner's host role (RT:260), an extra name in the key status map (RT:269), a wrong type or too-high expiry (RT:274), file ownership (RT:142, 148), and a single file with the wrong name or mode (RT:382).

### Transition checks, recounted

- **Total:** 41, at RT:599-698. `validate_transition` is byte-identical to R17.
- **Active:** 30, all tested.
- **Redundant:** 11, at RT:623, 647, 660, 678, 680, 692, 693, 694, 696, 697 and 698. Five have direct tests.

### Comparison with R17

All 337 R17 subchecks are present with the same exit codes, and none was dropped or weakened. Only the header, two comments and the version in the status text changed. The test header is accurate, and it now names refused and stalled fetches separately.

| # | Older assertion | R18 |
|---|---|---|
| 3 | `remote_cas_verified` in command output | Absent |
| 4 | `detail` after reload, admit, settle and rollback readback faults | Absent (test:1175-1186) |
| 5 | `grant` in admit's readback fault | Absent (test:1176-1177) |
| 6 | Successor id in rollback's readback fault | Absent (test:1186) |
| 7 | `successor` and `remote` on a failed push | Absent (test:1218-1219) |
| 8 | `grant` kept on a local readback timeout | Absent (test:1208) |
| 10 | `rolled_back` after a rollback and `held` after `hold-revoked` | Absent |
| 11 | `CAS_STALE_OR_FAILED` detail after a landed push | Absent |
| 12 | `reason_code` in `hold-revoked` output | Absent (test:1110) |

---

## 3c. Receipts

### MUST_FIX

None.

### HOLD

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Key provenance, narrowed to who holds the key | snap:4-8; prompt:8,39 | Nothing in the packet ties the key to a person or organization. | Publish the fingerprint somewhere dated outside the packet. To show possession, sign a fresh phrase chosen by someone else. Never send the private key. | Known: one key signed all four R17 and R18 commits, and the prompt states the limit openly. **Unknown:** who controls it |
| Independent run, open | leanlog:1-7; agdalog:1-10; pylog:1-14; prompt:39 | All three logs come from one party and one machine, including the runner and compiler hashes. | Have a separate machine or CI service run both runners on `a443d956` and publish the logs. | Known: the logs match the supplied sources and runner hashes, and the prompt states the limit openly. **Unknown:** whether the runs happened as logged |

### OPTIONAL

`proofrunner` is the Lean/Agda runner; `runner` is the Python one.

| Row | `file:line` | Concrete defect | Minimal fix | Known vs unknown |
|---|---|---|---|---|
| Negative controls pass on exit code alone, open | proofrunner:352,467 | Any Lean exit 1 or Agda exit 42 counts, including a parse error. The message is logged but not compared. | Store the expected line and message for each control, and compare. | Known: all 36 are right in this log, checked by hand |
| Totals aren't pinned, new | proofrunner:267,334,376,424,491 | Only the 18 negatives are checked against a fixed number. Fewer theorems would still print "N/N", and even zero would pass. A new module missing from the fixed list would be hashed but never compiled. | Require 254 theorems, and require every non-control source file to be in the module list. | Known: this log has 254, 7 and 8 |
| An old Agda PASS can survive, mostly closed | proofrunner:237-248,405,508-514 | The Agda log becomes `INCOMPLETE` only when Agda starts. If the process is killed during Lean, an earlier Agda PASS stays. The same happens to either log if its first write fails. | Mark both logs `INCOMPLETE` before Lean starts, and put one run id in both. | Known. Here Agda starts 0.8 ms after Lean ends, so the logs fit one run |
| Theorem finder is narrow, open | proofrunner:312 | It misses a theorem with an attribute or another modifier on the same line. With no pinned total, nothing would flag it. | Fail on any `theorem` or `lemma` line it can't parse. | Known: none is missed in the current sources |
| Compiler identity is only recorded, new | proofrunner:230-233,252-256,409-413 | A wrong version isn't refused, and an unresolved binary is logged as `UNRESOLVED` without failing. If `lean` or `agda` is a launcher such as `elan`, the hash covers the launcher. | Require the expected version, and hash the real compiler and its libraries. | Known: the logged versions are 4.37.1 and 2.9.0. **Unknown:** what the two hashed files are |
| Some labels are typed in, partly closed | proofrunner:17-19,243,258,400,415 | `source_dir` and the script path are still fixed text, and overrides aren't logged. | Log the overrides that were used, with private path parts removed. | Known: per-file hashes now make this low impact |
| PASS and FAIL in one log, new | proofrunner:380-389,495-504 | The PASS line is added before the final write and print. If either raises, the saved log can hold both PASS and FAIL. | Write the PASS from a separate copy of the lines, and move the print outside the `try`. | Known. The process still exits nonzero, and FAIL comes last |
| Python attempts are overwritten, open | runner:18,85,211 | All attempts share one file name. The R17 prompt disclosed this; the R18 prompt no longer mentions it. | Put the start time in the file name, or append to an attempts list. | Known. **Unknown:** how many attempts came before this log |
| Some error detail can still be lost, partly closed | runner:97-99,197-201,211-213 | The traceback is now logged. A failed version command's own stderr isn't. If the final write fails, that error is raised instead of the collected ones. | Log that stderr, and print the collected errors before the final write. | Known. In the second case the file still says `INCOMPLETE`, never PASS |
| Side assertions not logged, open | test:721-1762; prompt:34 | `remote_landed`, `remote_sync_status`, `remote_verified` and `head_verified_by` are asserted at 30 places but never appear in the log. | Log each as its own subcheck. | Known, and disclosed. A failed assertion would still stop the run |
| Open runner rows aren't listed, new | prompt:36-39 | The prompt lists open OPTIONAL rows for the other tracks, but not for the runners. | Add one line that names them. | Known; wording only |

The row about mutants using local copies is in section 2.

### Ways to get a wrong PASS from the proof runner

| Attempt | Result |
|---|---|
| Run with `-O` or `PYTHONOPTIMIZE` | Blocked: no `assert` remains, and `check()` raises normally |
| Caught exception that misses the verdict | Blocked: the handler writes FAIL and raises again |
| One stack fails, the other passes | The failing log says FAIL, the other says PASS, and the process exits nonzero |
| Both fail | Both logs say FAIL. The console shows only the Agda error |
| Compiler hangs | Blocked: all nine subprocess calls have a timeout |
| Interrupt or kill | The current log stays `INCOMPLETE`; see the old Agda PASS row |
| Stale build files | Blocked: only files in the manifest reach the build folder, and each copy is hashed |
| Custom or `native_decide` axiom in a listed theorem | Blocked by the allow-list |
| Parse error in a negative control | **Succeeds**; see OPTIONAL |
| Fewer theorems in the sources | **Succeeds**, with a smaller printed total; see OPTIONAL |

### Key reuse from R17

- **Verified:** the public key line, fingerprint and text hash are byte-identical to R17, and all four R17 and R18 signatures verify with that key.
- **What it settles:** whoever signed R18 had access to the key that signed R17. A later packet signed with a different key would stand out.
- **What it doesn't settle:** who that is, whether anyone else has a copy, when either packet was signed, or whether the logs are true. It doesn't reach back to R13 to R16, which used other keys.

### What was checked

| Check | Result |
|---|---|
| Source commit `a443d956…` | Verified. The id and tree rebuild, all 70 files match, the signature is valid, and it has no parent |
| Receipts commit `36179c5f…` | Verified. The id and tree rebuild, all 75 files match, the signature is valid, and its parent is `a443d956…`. It adds exactly the five files the prompt lists |
| Covered by neither commit | The prompt, the root `SHA256SUMS` and `snap` itself. The archive hash covers all three |
| Manifests and staging listing | Both manifests match their stated hashes, every entry verifies, and all 55 staging file ids match |
| Dates | Python 05:56:55Z to 06:00:10Z, Lean 05:57:00Z to 05:57:07Z, Agda to 05:57:14Z, both commits 06:00:25Z. Consistent, not proven |
| Could the proof runner have produced its logs? | Yes. All 79 Lean and 81 Agda fixed lines match its format and order, and its logged hash matches the supplied file |
| Source hashes in the logs | All 26 Lean, 27 Agda and 6 runtime hashes match the supplied files |
| Optimize flag | `False` in both proof logs |
| Axiom output | 254 results in order: 78 use no axioms, 64 use `propext`, 20 add `Quot.sound`, 92 use all three |
| Negative controls | All 36 errors are on the lines listed in the two `REPLAY.md` files, with the expected mismatch |
| Mutants and builds | All six mutants exit 0 and match their hashes. No stale build was seen |
| Proof logs against R17 | All compiler output is identical |
| Could the Python runner have produced its log? | Yes. All 1,356 subcheck lines fit its template, and its hash matches |
| Python log | 4 runs of 339 unique labels, with the same order and exit codes. All four `stdout_sha256` values rebuild |
| Python exit codes per run | 101 zeros, 95 twos, 3 threes and 140 `null`. None is typed in |
| Heads | 208 full heads per run, 153 distinct, none shared between runs |
| Parallel runs | All four start within 4 ms and end within 1.3 seconds of each other. Run 4 uses `-O` |
| `POST-REPLAY-STATUS.md` | Every line is supported by the logs. That the runs were native rests on V's word |

---

## 4. Claim-by-claim verification

### Provenance

| `prompt` line | Claim | Result |
|---|---|---|
| 6 | Source commit and its coverage | Supported: 70 files |
| 7 | Receipts commit, child of the source commit, adds five files | Supported |
| 8 | Same key as R17; ownership isn't claimed; dates are consistent, not proven | Supported |
| 9 | The staging id is only a reference label; both manifest hashes | Supported |
| 10 | `REPLAY.md` files unchanged; status documented separately | Supported |
| 39 | Key ownership and independent replay can't be claimed here | Supported. These are the two 3c HOLD rows |

### Proofs and auth

| `prompt` line | Claim | Result |
|---|---|---|
| 12-13 | Proof files unchanged, with the stated counts, and fresh logs | Supported by hashes, source text and supplied logs |
| 14 | Scope and open boundaries | **Partly:** what it lists is right, but it omits the two new HOLD rows |
| 15 | `ClosureSound` limits, including the gate alone | Supported |
| 16 | `ScopeUnique` stops one log passing for two instances | Supported only if "one log" means the exact same list |
| 17 | Prior lock and `ReadyFrom` limits | Supported |
| 18 | Every open OPTIONAL row is listed | Supported |

### R17 closures

| `prompt` line | Claim | Result |
|---|---|---|
| 22 | Only the three actionable R17 items were fixed | Supported for the runtime. The runners and tests also got the small changes that lines 33, 37 and 38 list |
| 25 | MUST_FIX 1 closed: a stalled fetch no longer hides a proven rewind | Supported (RT:2112-2117,2230-2236) |
| 26 | MUST_FIX 2 closed: a folder sync failure gives exit 2 with heads | Supported (RT:2073-2075) |
| 27 | Open runtime OPTIONAL rows | Supported, with one omission: the label after a hand-repaired remote |
| 30 | No R17 test dropped or weakened | Supported |
| 31 | Stalled fetch test and its four assertions | Supported (test:914-917) |
| 32 | Folder sync test and its assertions | Supported (test:1062-1066) |
| 33 | Stale comment fixed | Supported (test:1036) |
| 34 | Open test rows | Supported, but incomplete |
| 37 | Proof runner HOLD closed: every `assert` replaced | Supported |
| 37 | Logs Python version, optimize flag, compiler hash and per-file hashes | Supported. The compiler hash may cover only a launcher |
| 37 | Copies only listed files and checks each copy | Supported (proofrunner:279-282,438-441) |
| 37 | Axiom allow-list with counted results; PASS built from counters | Supported (proofrunner:326-334) |
| 37 | `INCOMPLETE` at startup | Supported for each log when its own half starts |
| 37 | `FAIL` on any exception before raising | Supported once a half's `try` begins. Interrupts leave `INCOMPLETE` |
| 37 | Timeouts, and Agda runs even if Lean fails | Supported |
| 38 | `stdout_tail` and traceback tail | Supported (runner:172-175,200-201) |
| 38 | 4 parallel runs, 339 subchecks, 30/30 transition tests, real exit codes | Supported by the code and the log |

---

## 5. R17 rows

| R17 row | Now |
|---|---|
| 3a MUST_FIX 1, stalled fetch hides a proven rewind | **Closed** |
| 3a MUST_FIX 2, `reconcile` misses the folder sync failure | **Closed** |
| 3c HOLD, proof runner's checks vanish under `-O` | **Closed** |
| 3c HOLD, key provenance | Narrowed: the key is reused, and who holds it is open |
| 3c HOLD, independent run | Open |
| Proof and auth HOLD and OPTIONAL rows | Open, files unchanged. Two HOLD rows added |
| 3a OPTIONAL rows | Open, as the prompt says |
| Folder sync failure elsewhere; write-failure test; other `reconcile` branches; list of open test items | Partly closed |
| All other 3b OPTIONAL rows | Open |
| Axiom check rejects only `sorryAx`; unlisted files are copied | Closed |
| Proof runner failure leaves the old PASS log | Mostly closed |
| Labels are typed in | Partly closed |
| Negative controls on exit code alone; theorem finder | Open |
| Wrong-status failure keeps no output | Closed |
| Some error detail can still be lost | Partly closed |
| Python attempts are overwritten; side assertions not logged | Open |

---

## 6. What static review can't settle

- **Real logs:** whether a log is complete and in one canonical form, what signers know, whether they are honest, and how slots map to domains and instances.
- **Release conditions:** who sets the effects, custody, writer and verifier fields, and whether they are true.
- **R4 equivalence:** whether R4's lock rule matches this one.
- **Cryptography and custody:** unforgeability, who holds the keys, and whether revocation works in practice.
- **Runs:** whether the Lean, Agda and Python runs happened as logged, on unmodified tools, and when the commits were really made.
- **Remote:** whether it is append-only, how it and V's Git version behave when a fetch stalls or is killed, and whether local, remote and mark were all rewound together.
- **File system:** whether the mark's folder supports `flock` and hard links, and whether syncs survive a power loss on V's Mac and drive.
- **Scripts around the tool:** whether anything that calls `reconcile` reads the detail fields or only the exit code.
- **Test strength:** the "survives" results are derived by hand. A mutation run that removes each check in turn would confirm them.

This report doesn't claim compilation, live cryptography or full J6.

---

## 7. Suggested next steps

1. **Freeze the code.** Nothing here needs a runtime, test or proof change to stay accurate.
2. **Name the two new assumptions** in the prompt's scope list: each log has one canonical form, and the effects, custody, writer and verifier fields are unsigned outside inputs. They would stay on HOLD, but the packet would then state every proof limit we know of.
3. **Get the outside evidence:** publish the key fingerprint somewhere dated, and have a separate machine or CI service run both runners on `a443d956`.
4. **Settle the design facts:** R4's lock rule, the slot-to-instance mapping, whether the real scope check normalizes logs, and how signers know a log is complete.

Another packet from the same machine can't clear the remaining HOLD rows. Only steps 3 and 4 can.
