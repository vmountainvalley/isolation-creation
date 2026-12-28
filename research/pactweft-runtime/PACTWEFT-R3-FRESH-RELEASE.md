# Pactweft R3 fresh-start research preview

Start at R3. New teams do not need historical releases, migration, or old ledgers. One team has one coordinator and multiple isolated workers and independent replayers. This package is an executable research preview, not production qualification or a general live deployment installer.

## Download and start

- [Coordinator guide](PACTWEFT-R3-COORDINATOR-GUIDE.md)
- [macOS](PACTWEFT-R3-MACOS-COORDINATOR-ANNEX.md), [Linux](PACTWEFT-R3-LINUX-SETUP-ANNEX.md), [Windows](PACTWEFT-R3-WINDOWS-IMPLEMENTATION-ANNEX.md)
- [Agent client commands and receipt reference](PACTWEFT-R3-AGENT-CLIENT-COMMANDS.md): Codex, Claude Code, Gemini CLI, Antigravity, OpenCode, Hermes. Examples are NOT_RUN; verify installed versions and permission policy. No client activation is implied.

| Exact archive | SHA-256 |
|---|---|
| [POSIX coordinator candidate](PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip) | `937321c5b2641840b95307d612340639bc87334e17573040ff5ff6a3ae49f946` |
| [Windows native demo candidate](PACTWEFT-R3-FRESH-WINDOWS-DEMO-CANDIDATE.zip) | `0c57d10c99def4d690540a8c89e0bc71e1a3bb8389f1914f526b482b3e0572be` |
| [Windows test-only candidate](PACTWEFT-R3-FRESH-WINDOWS-TEST-ONLY-CANDIDATE.zip) | `34465ec0e15828c202e52b7ad6fa96d818ee6a90013afe8bdba5e631c355ed3a` |

## Observed results (2026-12-28)

| Platform | Executed scope | Result |
|---|---|---|
| Linux | Fresh POSIX and local Git demos, 8/8 coordinator and 6/6 CAS tests in normal/optimized/repeat | PASS |
| macOS arm64 | Independent exact replay under Python 3.9.6 and 3.14.9, 84 test executions, 12 demos, six manifest checks, one prepare-only check | PASS, zero skips |
| Windows x86_64 | Independent exact native NTFS demo with Python 3.12.10, three modes on distinct roots; bundled 2/2 and 8/8 mock controls in each mode | TEST_ONLY PASS |

POSIX archive: 38/38 manifest entries. Windows demo: 20/20; Windows control archive: 17/17. No source modifications during native replay. No real remote network transport, live external work, history import or actual deployment occurred. The Windows native coordinator REAL mode remains NOT_STARTED. Actual provider token counts NOT_AVAILABLE; savings NOT_MEASURED. Cryptographic identity, same-account isolation and arbitrary power-loss durability are not established by these tests. The app release is separate.

Code: Apache-2.0; original documentation: CC BY-SA 4.0, subject to the repository's applicable license and notices. Research contributors should preserve exact attribution and report negative results without weakening checks.
