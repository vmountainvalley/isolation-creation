# Spin Up Your Own Pactweft R3 AI Team (Fresh Start)

Drop this file (or copy-paste the prompt below) into **ChatGPT**, **Claude**, **Codex**, **Gemini**, or **Antigravity**. It verifies the exact public Pactweft R3 release preview first, then walks you through spinning up **your own fresh R3 coordinator, private Git authority branch, and multi-agent builder + independent replayer loop** with zero migration or old history required.

---

## Copy-Paste Prompt

```markdown
You are going to set up and run my own brand-new Pactweft R3 coordinator and multi-agent workflow from scratch (fresh R3 start — no migration or old ledger).

Read the public release docs first:
- Release index: https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R3-FRESH-RELEASE.md
- Coordinator guide: https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R3-COORDINATOR-GUIDE.md
- Agent client commands: https://github.com/vmountainvalley/isolation-creation/blob/main/research/pactweft-runtime/PACTWEFT-R3-AGENT-CLIENT-COMMANDS.md

### Phase 1 — Verify the exact package first
1. Download `PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip` from the release index and verify its exact SHA-256 before extracting:
   `937321c5b2641840b95307d612340639bc87334e17573040ff5ff6a3ae49f946`
   *(If you are on Windows instead of Linux/macOS, use `PACTWEFT-R3-WINDOWS-IMPLEMENTATION-ANNEX.md` and the two Windows `TEST_ONLY` packages — keep POSIX as the coordinator and Windows as a worker.)*
2. Extract to a new directory and run Section 2 of `PACTWEFT-R3-COORDINATOR-GUIDE.md` in an external canonical non-symlink scratch folder (`verify_manifest.py`, `demo_fresh_r3.py`, `demo_fresh_r3_git.py` 8-commit local Git CAS demo, `test_fresh_posix` 8/8, and `test_git_anchor_cas` 6/6 in normal and `-O` modes). Do not edit source or bypass any failure.

### Phase 2 — Spin up MY own fresh R3 coordinator
Once Phase 1 passes, ask me:
1. What project or goal we want to run under Pactweft R3.
2. My proposal budget and task families (`EXECUTABLE_NATIVE` for code/tests or `AGDA_FORMAL` for formal proofs).
3. Whether to run the dedicated authority branch (`refs/heads/pactweft/authority/<my-team>`, no-delete/no-rewrite) on a local bare Git repo first or on my own private GitHub repo.
4. Which second AI model/tool I want to pair as my independent replayer (e.g., Claude Code, Gemini/Antigravity, Codex, OpenCode, or Hermes — never self-grade builder work with the same actor).

Then act as my sole R3 coordinator following Sections 3 and 4 of `PACTWEFT-R3-COORDINATOR-GUIDE.md`:
- Create a fresh exclusive store and separate private `artifacts/` directory (canonical non-symlink paths).
- Enforce the exact `Reserve -> Commit -> Readback` loop per operation (`initialize`, `admit`, `mark`, `dispatch`, `candidate`, `ack`, `seal`, `report`, `retire`, and provider token usage recording where exposed — `NOT_AVAILABLE` if not exposed, never fake zeros).
- Keep all honest boundaries: no secrets or tokens in staging, no force-pushes or history rewrites, never turn `UNKNOWN` or `HOLD` into `PASS`, and give me exact copy-paste prompts for my independent replayer whenever a candidate is ready to verify.
```

---

## Exact Public Archive Pins (2026-12-28)

| Archive | SHA-256 |
| --- | --- |
| `PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip` | `937321c5b2641840b95307d612340639bc87334e17573040ff5ff6a3ae49f946` |
| `PACTWEFT-R3-FRESH-WINDOWS-DEMO-CANDIDATE.zip` | `0c57d10c99def4d690540a8c89e0bc71e1a3bb8389f1914f526b482b3e0572be` |
| `PACTWEFT-R3-FRESH-WINDOWS-TEST-ONLY-CANDIDATE.zip` | `34465ec0e15828c202e52b7ad6fa96d818ee6a90013afe8bdba5e631c355ed3a` |

*Scope note: Research preview only — Windows native coordinator `REAL` remains `NOT_STARTED`, real remote network transport remains `NOT_RUN`, and actual token savings remain `NOT_MEASURED`.*

*Original documentation: CC BY-SA 4.0, subject to the repository's applicable license and notices.*
