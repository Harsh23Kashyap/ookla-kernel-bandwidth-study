# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. Machine copy: claims.json.

## C1 (actual local execution)

On New Mexico sparse-region tiles, over 16 random splits of the same 7,472 tiles, self-tuning bandwidth kernel regression did not beat the fixed-bandwidth version: mean log MSE ratio -0.013, 95% CI -0.075 to 0.050.

Evidence: results/extension-analysis.json#/primary_endpoint/mean, results/extension-analysis.json#/primary_endpoint/ci95, results/extension-analysis.json#/primary_endpoint/n, results/eval-validation.json#/recomputed

Display values: 16, 7,472, -0.013, 95%, -0.075, 0.050

## C2 (actual local execution)

The paper's Table 6 ratio of 0.773 (log ratio -0.258) lies outside that interval; our geometric mean MSE ratio was 0.987.

Evidence: results/extension-analysis.json#/primary_endpoint/paper_value, results/extension-analysis.json#/primary_endpoint/ratio_geomean

Display values: 6, 0.773, -0.258, 0.987

## C3 (actual local execution)

The log ratio was below 0 in 8 of 16 splits (one-sided sign test p = 0.60), so the sealed target was missed and the verdict is inconclusive.

Evidence: results/extension-analysis.json#/primary_endpoint/n_negative, results/extension-analysis.json#/primary_endpoint/sign_test_p_one_sided, results/extension-analysis.json#/primary_endpoint/verdict

Display values: 0, 8, 16, 0.60

## C4 (actual local execution)

The GP control matched the paper: GP MSE was above fixed-bandwidth MSE in 16 of 16 splits in both the sparse and dense regions.

Evidence: results/extension-analysis.json#/secondary/gp_mse_above_fbkr_seeds_of_16

Display values: 16

## C5 (actual local execution)

Widening the neighbor count from k = 5 to k = 50 made the self-tuning method much worse: sparse log MSE ratio +1.136, 95% CI 1.060 to 1.212, below 0 in 0 of 16 splits.

Evidence: results/extension-analysis.json#/mechanism_arm/mean, results/extension-analysis.json#/mechanism_arm/ci95, results/extension-analysis.json#/mechanism_minus_primary/supported

Display values: 5, 50, +1.136, 95%, 1.060, 1.212, 0, 16

## C6 (actual local execution)

The self-tuning method picked c = 0.03, the lowest value in its grid, in 32 of 32 sparse fits.

Evidence: results/extension-analysis.json#/secondary/chosen

Display values: 0.03, 32

## C7 (separately implemented local validation)

A separately written validator recomputed every metric from saved squared errors: 20 of 20 checks passed and 5 of 5 planted corruptions were rejected.

Evidence: results/eval-validation.json#/checks, results/eval-validation.json#/corruption_tests

Display values: 20, 5

## C8 (clean rerun)

A clean rerun reproduced all 32 seed files with 0 differences across 192,528 values at 1e-9 relative tolerance.

Evidence: results/rerun.json#/counts, results/rerun.json#/matched

Display values: 32, 0, 192,528, 1e-9

## C9 (actual local execution)

On the Georgia development slice (3 seeds), the sparse MSE ratio was 1.025 against the paper's 0.797.

Evidence: BASELINE_FIDELITY.md

Display values: 3, 1.025, 0.797

## C10 (actual local execution)

Our data differ from the paper's setup: Ookla mobile 2022 Q1 with download Mbps as the score, a Georgia mean of 105.3 against the paper's 460.067.

Evidence: CONTINUATION.md, BASELINE_FIDELITY.md

Display values: 2022, 1, 105.3, 460.067
