# Pactweft R4.3 Cloud Quickstart

## Scope

Pactweft organizes bounded AI-assisted work with an accountable coordinator, a builder and an independent replayer. This guide is for a fresh Linux cloud workspace, not a local Mac or Windows device. It uses the R4.3 **TEST_ONLY** release candidate: a small signed-Git practice runtime, not production agent orchestration, real-user authentication, deployment authorization, or a proof that arbitrary work is correct.

**Starter prompt to send to another ChatGPT Dot:**

> Set up my own independent cloud-based AI research lab using Pactweft R4.3. Follow the public quickstart:
>
> [https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md](https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md)
>
> Verify the exact release checksums, run the TEST_ONLY rehearsal in a fresh private cloud workspace, and show me the actual exit codes and receipts. Keep everything private using only authorized cloud resources — do not touch my local computer, credentials, or external systems, and never mark anything passed without an independent check. Once the rehearsal passes, help me pick my first bounded research problem and wait for my go-ahead before starting the first cycle.

This R4.3 guide is public. A successful rehearsal does not authorize a real research cycle: present the actual receipts and a bounded proposed research question, then wait for the reader's explicit go-ahead before admitting or dispatching work. If an exact file is unavailable, stop; do not substitute an older R3 guide or unpinned source.

### Exact release files

| Archive | SHA-256 |
|---|---|
| `PACTWEFT-R4.3-WINDOWS-RUNTIME-REPAIR-TEST-ONLY.zip` | `09b700aee4824bb3d30e18c2bac115540899f0e424b4e9962d552557d45b2a0b` |
| `PACTWEFT-R4.3-ONE-CLICK-TEST-ONLY.zip` | `bf7e3988d1bd103c3e859bbd9abcb5e43bf752af1f227f31c25088b9f50d9d81` |
| `PACTWEFT-R4.3-WINDOWS-ENV-TEST-SUPPLEMENT.zip` | `786395f62181e02e3882e124a53e54e7399dddfbccc68c3a3f336c99471f5f42` |

The Linux-named workflow uses the same core archive despite its Windows repair filename. The release evidence reports native Linux, macOS and Windows TEST_ONLY passes; the Windows environment supplement closes the earlier symlink-privilege qualification gap using a separate native junction control. This is qualification of the supplied practice runtime and bounded tests, not qualification of real users, external effects or arbitrary work. The three archive byte digests and inner manifests were independently read back in preparing this guide. The companion archive below is an additional rehearsal, not part of the frozen core.

## One-command rehearsal

Use an authorized cloud workspace with Python 3.9+, Git and OpenSSH `ssh-keygen` already installed. Work in a new disposable folder. Keep all extracted launcher files together. Verify each downloaded archive against the exact SHA-256 above and its inner `SHA256SUMS` before use. If a file or tool is missing, stop and report it. Do not install software or override trust settings as part of this pilot.

From the fully extracted one-click archive, run the supplied Linux launcher:

```sh
./Launch-R4-Preview.sh
```

The launcher checks Python, pins the embedded core ZIP and all 60 content files, creates separate disposable fixture role keys, exercises a fictional checksum workflow, and verifies signed readback. A successful `FINAL.json` is evidence of the exact fixture's final state, not general proof validity. No account sign-in, real key or provider calls are required by the fixture. Do not export the private practice directory.

For the more explicit fresh-root companion, obtain and extract `PACTWEFT-FRESH-R43-COORDINATOR-TEST-ONLY-CANDIDATE.zip` from its separately approved source and place the exact original core ZIP beside `fresh_fixture.py`. Verify the companion against its independently retained manifest and archive pin. The approved rehearsal command is:

```sh
python3 -B fresh_fixture.py --core-archive PACTWEFT-R4.3-WINDOWS-RUNTIME-REPAIR-TEST-ONLY.zip
```

The documented Linux producer normal, optimized and repeated runs of this command passed; it uses four distinct disposable local keys, fresh counters, two worker checksum subprocesses, separate role ACKs and a replayer-signed closure. Its external pointer is an in-memory simulation, and its temporary rehearsal state is deleted afterwards. It does not transfer authority or dispatch actual model work. Use the launcher if the separate companion is unavailable, not an invented replacement command.

## Actual cloud workflow

For our internal bounded cloud pilot, we use the release core with a separate coordinator driver, `coordinator.py`, and a role-specific `worker_check.py`. These are companion components, not implied features of the public one-click ZIP. The restricted pilot starts a new authority context and budget; it preserves old history separately, not by importing or refunding old charges. Its role keys are synthetic practice identities, not proof of independent people or provider accounts. For any future team, the flow is:

1. **Owner:** define the specific goal, scope, task and budget. Select an exact checker and objective acceptance conditions. Approve new access separately; a schedule or a task request does not itself authorize production effects.
2. **Coordinator (sole writer):** check current retained authority, root, epoch, configuration and release pins. Reserve and charge one proposal before dispatch, record the immutable occurrence and one-use issuance marker, and retain a separate expected-old revision with exact readback. Do not issue the same task twice. No parallel writers or unverified authority transitions.
3. **Builder:** work only in the assigned isolated folder. Pin exact artifact bytes and run the specified checker; report actual exit, output and limitations. A failed or missing check remains a failure or HOLD. No self-issued final acceptance.
4. **Independent replayer:** receive the exact candidate and checker pins, run a separate check, and bind the replay receipt to the same root, configuration, epoch, occurrence, method and candidate. A different model's agreement is not an independent check unless evidence actually supports it. In the current TEST_ONLY pilot, fixture keys are separate roles, not authenticated external agents.
5. **Explicit seal:** the coordinator validates both content-bound receipts and the separate replayer closure against the retained current head. Do not turn a producer PASS into a final result without these steps. A signed receipt binds the statement and bytes, not the truth of its content outside the checker scope.
6. **Retain the evidence:** record the approved scope, artifact and checker hashes, observed exits, receipt hashes, final state and proposal use. Use private staging for artifacts and readback; public promotion is a separate owner-approved step. No credentials, private local paths, personal logs or synthetic private keys in release artifacts.

Our coordination practice uses 10-minute watchers to check assigned staging work, separate replay/publisher work and other standby lanes. Those are reported schedules, not continuous process receipts or permission to act. A watcher reports available work to the sole coordinator; it does not reserve proposals, reissue stale work or write competing state itself. This cloud quickstart grants no access to any local device and does not require one.

## Failure and recovery

- **HOLD / UNKNOWN:** missing input, stale scope, unexpected receipt, changed artifact, uncertain current head or ambiguous evidence. Preserve the exact prior state and receipts. Missing information is neither misconduct nor success.
- **Budget:** charge before the attempt, never refund a failed or ambiguous attempt, and do not reset counters through a path, alias, restart or restored copy. New fresh-root counters belong only to an explicitly authorized distinct scope; old charges remain historical evidence.
- **Retry:** resolve the precise blocker and obtain current authorization before any new bounded attempt. Do not repeatedly rerun a held dispatch. Stop an exhausted family or configured nonprogress limit and document the open issue; `STOPPED_BLOCKED` is not a proof of impossibility.
- **Pointer or receipt mismatch:** preserve old evidence and stop. Reconcile exact independently retained head and authority before further mutation. Local signed Git alone cannot prove current external authority or atomicity with an external effect. Do not silently rollback, override a reference or recreate a store to erase history.

## What remains unverified

Production qualification, external effect enforcement, independently controlled real agent identities, external trust transport and secure recovery after complete joint rollback are **NOT_RUN** or unestablished in this guide. The archived fresh fixture is not a real authority cutover. The exact guide checker only tests required headings, required boundaries and targeted privacy patterns; it cannot prove every statement here. Any actual internal cloud pilot result must be reported separately from this guide once independently sealed. A fixture run is not an app release or a human expert review.

Actual provider token data: **NOT_AVAILABLE**. Savings: **NOT_MEASURED**. Neither is inferred from missing telemetry or a successful signed replay. Do not claim that this workflow reduces costs or guarantees correct AI results before comparable measured evidence exists.
