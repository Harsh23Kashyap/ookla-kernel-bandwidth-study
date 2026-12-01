# Amendment 1: portable paths in the run code

Date: 2026-12-01. Stage 19 correction, made after the audit (AUDIT.md) and the final verification found absolute home-directory paths in 4 public scripts.

## What changed

Path lookups only. No method, seed, cohort, endpoint, threshold, grid or analysis step changed.

- scripts/run_extension.py, scripts/analyze_eval.py, scripts/dev_baseline.py (not sealed): the toolkit path is `PRT_TOOLKIT` if set, else `<package>/../../toolkit`; the parquet path is `STUDY022_PARQUET` if set, else `<package>/../../cache/study-022/2022-01-01_performance_mobile_tiles.parquet`. The run_extension.py record command is built from the toolkit path. Both defaults resolve to the same files as before in this workspace (checked by import). scripts/analyze_eval.py recomputed results/extension-analysis.json in memory with the new paths: identical to the saved file.
- scripts/run_eval.py is sealed and is not edited. scripts/run_eval_portable.py is a new copy of it with the same two path changes and a new docstring; `diff` shows 3 changed hunks and nothing else. It has its own seal, results/freeze-amendment-1.json (label `amendment-1`, sha256 1913c3db...62a9).

## What was kept

- results/freeze.json, the 6 sealed files and every first output (results/eval/, results/rerun/, results/receipts/, results/extension-analysis.json, results/eval-validation.json, results/rerun.json) are unchanged. `prt check-seal` still passes.
- The sealed scripts/run_eval.py stays in the private handoff and is left out of the public release (deployment/PUBLIC_ALLOWLIST.txt). In the public copy, rerun_clean.py and 2 of the 7 tests import run_eval and do not run as is; the results of record come from the sealed runner.

## New check

- scripts/amendment1_check.py ran split seed 1000 of the primary arm with the portable runner under prt heavy into results/amendment-1/eval/ (log results/amendment-1.log, exit 0), then compared every field except seconds with results/eval/NM-primary/seed1000.json at relative 1e-9, integers and strings exact.
- Result (results/amendment-1/check.json): 6,021 leaf values compared, 0 differences, matched true.
- Not run: the other 31 splits with the portable runner, `cd <workspace>/toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python -B -c "import sys; sys.path.insert(0, 'scripts'); import run_eval_portable as r; r.preflight(); [r.run('NM', a, out_root='results/amendment-1/full') for a in ('primary', 'mechanism')]"` (run from the package directory).
