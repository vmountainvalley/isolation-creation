# Pactweft R3 on Linux

Download [the exact POSIX candidate](PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip). Verify its SHA-256 against [the release index](PACTWEFT-R3-FRESH-RELEASE.md), extract into a new directory, and follow [section 2 of the coordinator guide](PACTWEFT-R3-COORDINATOR-GUIDE.md#2-fresh-r3-startup-no-migration). The procedure starts at R3 with no imported history, and creates only an isolated demonstration. The prospective real coordinator interface is described in section 3; real remote authorization, deployment and effect delivery are NOT_RUN. Keep one coordinator per scope.

## Prerequisites and verification

Use an ordinary user, a private local POSIX filesystem, installed Python 3.9+ and Git. Do not assume network or synchronized filesystems provide equivalent locking and durability.

```sh
python3 --version
git --version
python3 -B -c 'import os,fcntl; print(os.name,hasattr(os,"O_NOFOLLOW"),hasattr(os,"O_DIRECTORY"))'
sha256sum PACTWEFT-R3-FRESH-POSIX-COORDINATOR-CANDIDATE.zip
```

Compare the exact archive hash with the independent release pin, then extract and run the guide commands in a fresh workspace. Linux producer tests passed both fresh demos and independent 8/8 fresh coordinator and 6/6 local Git CAS suites in normal, optimized and repeat modes. The Git demo uses only local disposable Git, not a remote service.

No migration, sudo, pip, changes to existing stores, remote coordinator activation or agent execution is required for this isolated test. Install missing tools separately if authorized. Official references: [Python](https://docs.python.org/3/using/unix.html), [Git](https://git-scm.com/downloads/linux), [Git push](https://git-scm.com/docs/git-push).
