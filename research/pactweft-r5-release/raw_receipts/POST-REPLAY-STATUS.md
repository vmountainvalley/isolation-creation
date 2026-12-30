# Post-Replay Native Execution Status (Wave 10 R2 + R5.11)

`lean/REPLAY.md` and `agda/REPLAY.md` remain byte-identical pre-replay staging notes so `lean/SHA256SUMS` (`357a57917ced2d092f7e83d39f56fdd2a6b9a0d14b7e3246480128c9c07f79f5`) and `agda/SHA256SUMS` (`4e682a57dbb93cbfb2ca1a0ddfc9c2f548f832163fcaabc3d53b880e89b8a6b1`) stay unmodified.

Native execution results recorded in this directory:
- `lean_4.37.1_wave10_r2_raw.txt` (via `runners/verify_wave10_r2.py`, explicit non-`assert` checks, `python_optimize: False`): Lean 4.37.1 (`-DwarningAsError=true`), 7/7 positive modules, 254/254 theorems parsed (`0 sorryAx`, standard axioms only), 18/18 negative controls (exit 1), 3/3 projected-gate local-copy mutants (`mutants/*.lean`, exit 0).
- `agda_2.9.0_wave10_r2_raw.txt` (via `runners/verify_wave10_r2.py`, explicit non-`assert` checks, `python_optimize: False`): Agda 2.9.0 (`--safe --without-K`), 8/8 positive modules (`0` warnings, `0` postulates), 18/18 negative controls (exit 42), 3/3 projected-gate local-copy mutants (`mutants/*.agda`, exit 0).
- `python_r5_11_raw.txt` (via `runners/capture_r511_receipt.py`): 4/4 parallel isolated runs (`3x -I -S -B` + `1x -I -S -O -B`), 339/339 subchecks per run, 30/30 active `validate_transition` tests matched against an explicit 30-name canonical set.
