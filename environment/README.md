# Environment

Fresh machine setup, from the package root:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

The runner reads the Ookla 2022 Q1 mobile tile parquet from <workspace>/cache/study-022/. On another machine, download it from the URL in FEASIBILITY.md, check its sha256, and edit PARQUET in scripts/run_eval.py (this breaks the seal, so record it as an amendment).

The runner imports `prt.integrity` from the toolkit at <workspace>/toolkit for seal checks.
