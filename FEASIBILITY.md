# Feasibility

Checked 2026-12-01 on this laptop (Apple silicon, macOS, 48 GB free disk at the time).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 fetched by uv.
- numpy 2.2.6, pandas 2.3.3, pyarrow 21.0.0, scipy 1.16.3, scikit-learn 1.7.2, pytest 8.4.2. Lockfile: environment/uv.lock.

## Install commands used

```
cd environment
UV_CACHE_DIR=<workspace>/cache/uv uv lock
UV_CACHE_DIR=<workspace>/cache/uv uv sync
```

## Inputs

- Ookla mobile tiles 2022 Q1: https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=mobile/year=2022/quarter=1/2022-01-01_performance_mobile_tiles.parquet, 190,719,774 bytes, ETag 5442bf7454b159b154878fa907dc41e0-23, Last-Modified 31 Mar 2024, sha256 2a1981a5954e2d9d521e40f21ef91fc059076195c6da39cc03732bf6c6b84310. Stored in the shared cache (cache/study-022/), 3,820,724 rows. License CC BY-NC-SA 4.0.
- Paper: arXiv 2311.05641v1, PDF sha256 ea07be629bcb800fe5af0bb902aab196d8b71c25b41c2b8562327afc56724740 (private/paper/).

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 1.31 s.
- One Georgia split with GP and CV for both kernel methods: 10.2 s (results/dev-smooth_s0.log).
- Expected sealed run: 16 seeds x 2 arms on New Mexico (7,472 tiles), under 5 minutes estimated from the Georgia timing; not yet run.
