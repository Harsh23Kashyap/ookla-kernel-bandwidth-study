# Protocol: does the STBKR sparse-region MSE gain survive repeated splits?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal`. No evaluation seed (1000 to 1015) and no New Mexico model fit has been run. Development used Georgia seeds 0, 1, 2 only (results/exposure-ledger.md).

## Question

On Ookla mobile tiles, does self-tuning bandwidth kernel regression (STBKR, h(x) = c R_k(x)^2) lower sparse-region MSE against fixed-bandwidth kernel regression (FBKR), as arXiv 2311.05641v1 Table 6 reports for New Mexico (ratio 24624.49 / 31870.79 = 0.773), when the 80/20 split is repeated with seeds?

## Hypothesis

At the paper's prediction neighbor count (k chosen from {5, 10}, where CV picked 5 in all 6 development fits) the adaptive bandwidth has only k points to reweight, so the STBKR/FBKR sparse MSE ratio is close to 1. Widening the neighbor set to k = 50 gives the bandwidth rule room to act, so if the mechanism is real, the ratio falls at k = 50.

## Data

Ookla Speedtest mobile performance tiles, 2022 Q1, sha256 2a1981a5954e2d9d521e40f21ef91fc059076195c6da39cc03732bf6c6b84310 (FEASIBILITY.md). New Mexico box lon -109.050 to -103.002, lat 31.332 to 37.000: 7,472 tiles. Score: avg_d_kbps / 1000 (download Mbps); the paper's score is undefined. Coordinates in equirectangular kilometres.

## Evaluation cohort

New Mexico, all 7,472 tiles, seeds 1000 to 1015 (16 splits), each an 80/20 random split. Fixed now. The development slice (Georgia, seeds 0, 1, 2) was used before the seal for the fidelity check and the power calculation and is not part of the evaluation. Georgia is not rerun.

## Methods

src/stkr.py, run by scripts/run_eval.py. Per split: training targets replaced by the mean of their 5 nearest training tiles; test targets averaged with their 4 nearest training tiles (decided before the baseline, BASELINE_FIDELITY.md). Dense and sparse regions from a 15 x 15 grid over the box (cell count above the mean over non-empty cells). Per region and method, 5-fold CV on the training tiles picks k and the bandwidth parameter (h in {0.1, 0.3, 1, 3} km for FBKR, c in {0.03, 0.1, 0.3, 1} for STBKR). Arms: `primary` (k in {5, 10}, plus GP on a 10% per-cell downsample) and `mechanism` (k fixed at 50, no GP).

## Control

FBKR with the same neighbor set, the same target averaging, the same CV budget (same number of grid points, 4) and the same split. It is the strongest equally informed control: it sees the same training tiles and differs only in the bandwidth rule.

## Primary endpoint

Mean over the 16 seeds of L = log(MSE_STBKR / MSE_FBKR) on New Mexico sparse test tiles, primary arm. Paper value: log(0.773) = -0.258. Numerical target for "paper supported": mean L at or below -0.10 with the 95% interval below 0.

## Analysis plan

- Independent unit: the split (seed). Splits reuse the same 7,472 tiles, so the interval measures split-to-split variation, not sampling from new tiles; this is stated beside every result.
- Clustering: none beyond the split; per-tile errors within a split are not treated as independent.
- Minimum detectable effect and sample size: from the Georgia development seeds, the SD of sparse L was 0.085 (n = 3). A 95% half-width of 0.05 needs 12 seeds; 16 are used as a margin because the SD comes from 3 seeds. At 16 seeds the MDE (two-sided alpha 0.05, power 0.8) is 0.059, against the paper's effect of 0.258 (results/dev/power.json).
- Discordant-pair floor: report the count of seeds with L < 0 out of 16; a one-sided sign test needs at least 12 of 16 (p = 0.038).
- Equivalence margin for a tie: 90% t-interval of mean L inside plus or minus 0.05.
- Method: one-sample t-interval on the 16 values of L; the same for the mechanism arm and for the difference L(k = 50) minus L(primary), paired by seed.
- Seeds: 1000 to 1015; CV fold seed is split seed plus 1; GP random_state 0.
- Inconclusive: neither the paper-supported rule nor the tie rule holds.
- Mechanism check: mechanism supported if the paired mean of L(k = 50) minus L(primary) is at most -0.05 with the 95% interval below 0.

## Secondary measures

Dense-region L; MAE and MNE ratios; GP against FBKR MSE ordering in both regions; chosen k, h and c per fit; seconds per split.

## Costs

About 10 s per split with GP on Georgia (28,902 tiles); New Mexico is smaller. 32 splits in total, estimated under 5 minutes of CPU. Run through `prt heavy`.

## Rerun tolerance

A clean rerun in a fresh venv from uv.lock must reproduce every per-seed MSE to a relative difference of 1e-9 or less (the pipeline is deterministic given seeds); timings excluded.

## Failure handling

A failed or interrupted run keeps its directory and log; a new attempt uses a new run directory named in an AMENDMENT-<n>.md. The runner refuses to start if the seal is broken or the parquet hash differs, and refuses to overwrite any result file. A GP numerical failure is recorded and does not block the kernel-method endpoint.

## Validation scope

A separate validator, written by a different agent, recomputes MSE per method and region from the saved per-tile squared errors and recomputes L and the intervals. It does not check the GP, the score definition or the data window, which remain our documented choices.

## Unrun

- `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py NM primary`
- `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py NM mechanism`
- Analysis script for the endpoint, validator and clean rerun: not written yet.
