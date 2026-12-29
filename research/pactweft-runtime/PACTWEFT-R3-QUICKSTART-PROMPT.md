# Start with Pactweft R3: one coordinator, independent AI workers

**A copy-ready prompt for a fresh research workspace.** Paste the prompt below into your preferred coding assistant, or give it this page's URL. Works as an onboarding guide for ChatGPT/Codex, Claude Code, Gemini/Antigravity, OpenCode and Hermes; exact client capabilities vary. No earlier Pactweft version or historical ledger is required.

Start with the **tested, isolated local demonstration**. R3 is a research preview: it records scoped evidence, not actual work or identity. The demo does not launch AI agents or activate a live coordinator.

## Copy-paste prompt

```text
Help me start a fresh Pactweft R3 research workspace. I am new to Pactweft.

1. Read the public release index, coordinator guide, platform annex and client command reference. Check my platform and installed Python/Git/client versions. Do not install anything, request credentials, or change security settings without my approval.

Release index:
https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R3-FRESH-RELEASE.md

Coordinator guide:
https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R3-COORDINATOR-GUIDE.md

Agent client commands:
https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R3-AGENT-CLIENT-COMMANDS.md

PHASE 1 — Verify and run the isolated fresh-start demonstration.

On macOS or Linux, obtain PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip from the release index. Verify its exact SHA-256:

937321c5b2641840b95307d612340639bc87334e17573040ff5ff6a3ae49f946

Extract into a fresh directory only after the archive hash matches. Run the exact Section 2 commands in the coordinator guide: verify_manifest.py, demo_fresh_r3.py, demo_fresh_r3_git.py, test_fresh_posix and test_git_anchor_cas in normal, optimized (-O) and repeat modes. Use a canonical, non-symlink temporary root and unique external demo directories. On macOS, explicitly resolve TMPDIR as documented. No live state or existing Git authority branch may be opened, altered or reused.

On Windows, use the Windows annex and the exact Windows demo and test-only archives listed below. Verify their hashes first. Run the native demo in distinct private local NTFS scratch roots and its bundled mock controls in normal, optimized and repeat modes. The Windows REAL coordinator is NOT_STARTED; Windows may be a worker, not an automatically authorized coordinator.

Do not rewrite source, weaken controls, bypass a HOLD, use a remote Git service, or import old history. Report actual archive hash, manifest result, interpreter/OS, exact commands, exit codes and observed outcomes. Report NOT_RUN for anything unavailable.

Expected demonstration: start from zero tasks and zero proposal charges, perform one synthetic admission, consume a one-use issuance marker, retain the local result and read it back. The POSIX Git demo uses eight local disposable Git commits. The Windows demo remains TEST_ONLY. No live authority, actual agent dispatch, external effects or production qualification is established.

PHASE 2 — Help me plan my own team, without activating it.

After reporting the Phase 1 results, explain the four roles:
- Owner: chooses the project, permitted actions, budget and publication scope.
- Coordinator: one accountable writer for the journal and retained authority reference.
- Builder/worker: develops a bounded artifact in an isolated scope.
- Independent replayer: checks the exact artifact using a separate authorized actor and actual test evidence.

Ask me for my goal, task families, proposal budget, and which independent replayer I have available. Propose a first bounded task and its exact expected evidence, including a negative control. Show how Pactbraid binds custody, Pacttally binds receipts and Pactreason bounds inquiry. Explain that token use is separate from proposal charges: only provider-reported, correctly scoped measurements count; unavailable values are NOT_AVAILABLE, never zero.

Give me a beginner-friendly walkthrough and a copy-ready worker/replayer handoff, using the tested local sandbox as the example. Do not initialize a live authority, create a remote repository or branch, move credentials, start external agents, or publish anything during this walkthrough. If I later request real deployment, explain the unqualified real remote transport, identity, isolation and authorization boundaries and obtain explicit approval for the actual scope before any effect.

Stop after the walkthrough. Provide a concise report with VERIFIED, HOLD, NOT_RUN and NOT_PROVED labels. Do not claim completion without evidence.
```

## Exact public archive pins (2026-12-28)

| Archive | SHA-256 |
| --- | --- |
| [POSIX coordinator candidate](PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip) | `937321c5b2641840b95307d612340639bc87334e17573040ff5ff6a3ae49f946` |
| [Windows native demo candidate](PACTWEFT-R3-FRESH-WINDOWS-DEMO-CANDIDATE.zip) | `0c57d10c99def4d690540a8c89e0bc71e1a3bb8389f1914f526b482b3e0572be` |
| [Windows test-only candidate](PACTWEFT-R3-FRESH-WINDOWS-TEST-ONLY-CANDIDATE.zip) | `34465ec0e15828c202e52b7ad6fa96d818ee6a90013afe8bdba5e631c355ed3a` |

The [release index](PACTWEFT-R3-FRESH-RELEASE.md) contains observed Linux, macOS and Windows results and exact setup instructions. `REAL` Windows coordinator is `NOT_STARTED`; real remote network transport and production deployment are `NOT_RUN`; token savings are `NOT_MEASURED`.

Original documentation: CC BY-SA 4.0, subject to the repository's applicable license and notices.
