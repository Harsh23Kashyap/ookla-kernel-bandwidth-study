# Repeated-split test of self-tuning kernel regression on Ookla mobile tiles

This project tests one result from arXiv 2311.05641v1, which predicts mobile broadband speed on Ookla open-data tiles with Gaussian process (GP) regression, fixed-bandwidth kernel regression (FBKR) and self-tuning bandwidth kernel regression (STBKR). The paper released no code, so all three methods are reimplemented here with numpy and scikit-learn.

## Question

Does STBKR lower sparse-region MSE against FBKR on New Mexico tiles, as the paper's Table 6 reports (MSE ratio 0.773), when the 80/20 split is repeated with 16 seeds?

## What the paper showed and what this study reproduced

The paper reports that both kernel methods beat GP, and that STBKR lowers sparse-region MSE against FBKR on New Mexico (Table 6, MSE ratio 0.773). This study reproduced the control: over 16 random splits of the same 7,472 New Mexico tiles, GP MSE was above FBKR MSE in 16 of 16 splits in both the sparse and the dense region, as in the paper. The website's split bench shows every split. Label: actual local execution.

## Difference in setup: New Mexico sparse tiles, k = 5 (primary arm)

- The mean of L = log(MSE_STBKR / MSE_FBKR) on sparse test tiles was -0.013, 95% CI -0.075 to 0.050 (geometric mean ratio 0.987). The paper's ratio 0.773 (L = -0.258) is outside that interval. L was below 0 in 8 of 16 splits. The sealed target was missed; the verdict is inconclusive.
- STBKR chose c = 0.03, the lowest value in its grid, in 32 of 32 sparse fits.
- Setup: the paper does not state its data quarter or its score, and this study uses Ookla mobile 2022 Q1 with download Mbps (Georgia mean 105.3 against the paper's 460.067). The 16 splits reuse one set of tiles, so the intervals measure split variation only. We read the gap as a difference in setup (quarter, score definition, bounded c grid), not as evidence that the paper is wrong.

## Mechanism arm: k = 50

Widening the neighbor count from k = 5 to k = 50 made STBKR worse (sparse L +1.136, 95% CI 1.060 to 1.212, below 0 in 0 of 16 splits). The hypothesis predicted the opposite. Full text: FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced on a 3-seed Georgia development slice: GP above FBKR (yes); STBKR sparse gain (no, ratio 1.025 against 0.797). See BASELINE_FIDELITY.md.
- Extended and measured: a sealed 16-split New Mexico evaluation with a k = 50 mechanism arm (PROTOCOL.md, sealed before any evaluation seed ran).
- Checked: a separately written validator recomputed every metric from saved squared errors (20 of 20 checks, 5 of 5 planted corruptions rejected); a clean rerun matched 192,528 of 192,528 values at 1e-9 relative tolerance.
- The website shows the control, the setup difference and every split, with an export of any split pair that `website/tools/check_export.py` verifies.

## Install and run

From this folder:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_eval.py      # writes results/eval-validation.json; refuses to overwrite an existing one
```

The sealed evaluation (`scripts/run_extension.py`) and the clean rerun (`scripts/rerun_clean.py`) already ran; their outputs are in results/ and the scripts refuse to overwrite them. To repeat them, copy the package to a new folder first. The sealed runner scripts/run_eval.py has absolute local paths and is not in the public copy; the public copy has scripts/run_eval_portable.py, which reads the toolkit path from `PRT_TOOLKIT` and the parquet path from `STUDY022_PARQUET` (AMENDMENT-1.md). scripts/run_extension.py and scripts/rerun_clean.py call the sealed runner, so in the public copy they do not run as is. On another machine download the parquet, check the sha256 in DATA_AND_LICENSES.md and see environment/README.md.

Website: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels

actual local execution (evaluation and baseline), separately implemented local validation (validator), clean rerun (rerun), locally QA checked (website), awaiting deployment (hosting).

## Licenses and credits

Our code is MIT (LICENSE). Ookla open data and every file derived from it are CC BY-NC-SA 4.0 (DATA_AND_LICENSES.md). Other credits: THIRD_PARTY_NOTICES.md.

## Assistance and affiliation

Built by Harsh Kashyap with help from AI coding assistants; every number comes from a saved run in results/. This project is independent and is not affiliated with, reviewed by or endorsed by the paper's authors or their institutions.
