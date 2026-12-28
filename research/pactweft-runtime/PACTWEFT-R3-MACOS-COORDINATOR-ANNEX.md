# Pactweft R3 on macOS

Download [the exact POSIX candidate](PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip). Verify its SHA-256 against [the release index](PACTWEFT-R3-FRESH-RELEASE.md), extract into a new directory, and follow [section 2 of the coordinator guide](PACTWEFT-R3-COORDINATOR-GUIDE.md#2-fresh-r3-startup-no-migration). The procedure starts at R3 with no imported history, and creates only an isolated demonstration. The prospective real coordinator interface is described in section 3; real remote authorization, deployment and effect delivery are NOT_RUN. Keep one coordinator per scope.

## Prerequisites

In Terminal, use an existing supported Python and Git. Check:

```sh
uname -m
python3 --version
git --version
python3 -B -c 'import os,fcntl; print(os.name,hasattr(os,"O_NOFOLLOW"),hasattr(os,"O_DIRECTORY"))'
```

Native arm64 macOS 27.2.1 with Apple Git 2.54.0 independently passed the fresh suite under Python 3.9.6 and 3.14.9. This is evidence for those versions, not an instruction to install an unsupported interpreter. Use a supported installed version; do not replace system Python. New platforms and versions require their own exact replay.

## Verify and start

Compare the downloaded archive with the pinned hash before extraction:

```sh
shasum -a 256 PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip
```

After extraction, run the guide commands. Canonical TMPDIR is required on macOS: the default symlinked temporary path produces a fail-closed HOLD. Place all demo directories outside the extracted package. Never run against any existing live state.

Official sources: [Python on macOS](https://docs.python.org/3/using/mac.html), [Git for macOS](https://git-scm.com/downloads/mac), [GitHub CLI](https://cli.github.com/). Installation and credential changes are separate owner actions; no privileged changes are necessary for the isolated replay.
