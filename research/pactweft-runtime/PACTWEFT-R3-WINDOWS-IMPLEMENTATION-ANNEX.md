# Pactweft R3 on Windows

Windows is a valid R3 worker platform. Its fresh native NTFS coordinator implementation is a TEST_ONLY research preview; no REAL Windows coordinator activation is qualified. Start on R3, never migrate earlier data. Use a standard user with existing Python and a private local NTFS scratch parent. Do not elevate or change security settings to pass a test.

## 1. Portable worker startup (separately distributed)

The following historical native worker startup was observed on an independently distributed R3 worker bundle. That exact worker bundle is not included in the new three-archive fresh coordinator preview. Do not download an arbitrary substitute. No historical data is required.

From the directory containing the independently supplied files, check `python --version` and then run:

```powershell
$ScriptHash = '2644fe36ec307377c64c6d566481c0ee86ccc56c2075c9a8a0eeb316badb0ce2'
$ArchiveHash = '0fbc5e9bd3e7c349ce854108e8bbe45ed6d03225e7a575146f80a7505cc89652'
$Archive = '.\PACTWEFT-R3-INTEGRATED-TRANSITION-CRLF-R2-CANDIDATE.zip'
if ((Get-FileHash -LiteralPath '.\start_pactweft_r3_windows_worker.py' -Algorithm SHA256).Hash.ToLowerInvariant() -cne $ScriptHash) { throw 'HOLD: worker pin' }
if ((Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash.ToLowerInvariant() -cne $ArchiveHash) { throw 'HOLD: archive pin' }
python -B .\start_pactweft_r3_windows_worker.py $Archive
if ($LASTEXITCODE -ne 0) { throw 'HOLD: worker startup' }
```

A synthetic startup receipt has `status=WORKER_READY`, `role=worker`, `authority=NONE`, `scope=SYNTHETIC_STARTUP`, `runtime=Pactweft R3`, `native_coordinator=NOT_STARTED`, `actual_task_replay=NOT_RUN`. The observed object is `status=UNTRUSTED_BYTE_DIGEST`, `authority=NONE`, `bytes=46`, `sha256=456e9aeb1b6715fe33c43de15bea2a3358baf10bf7d8de9f3fa3531282d869fd`. Script also verifies nested core archive `026a8fe7e8eb4c9a8568983eb32bf00c527d3671a7d6b223393a58f3de629886` and exact worker module `f943f96f41382ee62bcccc03bfddbe3cba893704d6d27c65cc8abdb7f5b166d9`. It creates a fresh OS temporary directory and exclusively writes `worker-ready.json`; it does not reopen, reset or transplant an existing ledger. Exit 2 and HOLD are not ready.

Optional one exact authorized artifact digest (replace placeholder with independently retained lowercase 64-character SHA-256; do not run placeholder literally):

```powershell
python -B .\start_pactweft_r3_windows_worker.py $Archive --artifact '.\candidate.zip' --sha256 '<expected-sha256>'
if ($LASTEXITCODE -ne 0) { throw 'HOLD: digest worker' }
```

The optional receipt scope becomes `PINNED_ARTIFACT_DIGEST`. Exact digest/length only; not a formal or executable verification. No worker reports FINAL_PASS on this basis.

## 2. Fresh Windows test-only coordinator

Download [the tested demo archive](PACTWEFT-R3-FRESH-WINDOWS-DEMO-CANDIDATE.zip) and [the tested mock-control archive](PACTWEFT-R3-FRESH-WINDOWS-TEST-ONLY-CANDIDATE.zip). Compare SHA-256 against [the release index](PACTWEFT-R3-FRESH-RELEASE.md) with PowerShell:

```powershell
python --version
Get-FileHash -Algorithm SHA256 -LiteralPath '.\PACTWEFT-R3-FRESH-WINDOWS-DEMO-CANDIDATE.zip'
Get-FileHash -Algorithm SHA256 -LiteralPath '.\PACTWEFT-R3-FRESH-WINDOWS-TEST-ONLY-CANDIDATE.zip'
```

Extract separately into fresh folders. In the demo folder, substitute an existing, separately approved, private local NTFS scratch parent (do not type the placeholder literally):

```powershell
python -B .\demo_fresh_windows.py --test-root '<approved-existing-private-local-NTFS-scratch-parent>'
if ($LASTEXITCODE -ne 0) { throw 'HOLD: fresh demo' }
python -B -m unittest -v test_demo_fresh_windows
python -O -B -m unittest -v test_demo_fresh_windows
```

Repeat the native demo with fresh distinct scratch roots using normal, optimized and repeat modes; run `python -B -m unittest -v test_fresh_windows` and its optimized equivalent from the test-only archive folder. Independently observed on Windows 11 x86_64 Python 3.12.10: three native demos passed with one synthetic charge, no history imported, no legacy fences, no external effects; 2/2 and 8/8 mock tests passed in each of three modes. Platform-level authorization, same-account/privileged isolation and arbitrary power-loss durability remain unestablished. Native REAL coordinator stays NOT_STARTED. A worker never initializes a competing authoritative ledger.

Official references: [Python on Windows](https://docs.python.org/3/using/windows.html), [Get-FileHash](https://learn.microsoft.com/powershell/module/microsoft.powershell.utility/get-filehash).
