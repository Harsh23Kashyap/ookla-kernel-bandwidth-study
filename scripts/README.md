# scripts

- `dev_baseline.py`: Georgia development slice (seeds 0 to 2), before the seal.
- `run_eval.py`: sealed evaluation runner, `run_eval.py NM primary|mechanism`, one JSON per seed in results/eval/. Private handoff only (absolute paths; see AMENDMENT-1.md).
- `run_eval_portable.py`: the same runner with the toolkit and parquet paths taken from `PRT_TOOLKIT` and `STUDY022_PARQUET` or package-relative defaults (AMENDMENT-1.md, own seal results/freeze-amendment-1.json).
- `amendment1_check.py`: runs seed 1000 of the primary arm with the portable runner and compares it with the sealed run (results/amendment-1/check.json).
- `run_extension.py`: runs both sealed arms with a gzip receipt each (results/receipts/); refuses to overwrite results/extension-run.json.
- `analyze_eval.py`: endpoint, intervals and verdicts into results/extension-analysis.json.
- `rerun_clean.py`: clean rerun of both arms into results/rerun/eval/.
