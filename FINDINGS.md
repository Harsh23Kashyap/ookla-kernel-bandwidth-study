# Findings

Study: self-tuning bandwidth kernel regression (STBKR) against fixed-bandwidth kernel regression (FBKR) for mobile download speed on Ookla open-data tiles, from arXiv 2311.05641v1 (Ellen Zegura is 4th of 5 authors). No code was released, so we reimplemented GP, FBKR and STBKR with numpy and scikit-learn. Data: Ookla mobile 2022 Q1. The paper states neither its quarter nor its score definition; this study uses download Mbps.

## Primary result

On New Mexico sparse-region test tiles, over 16 random splits of the same 7,472 tiles, STBKR did not beat FBKR. The mean of L = log(MSE_STBKR / MSE_FBKR) was -0.013, 95% CI -0.075 to 0.050 (geometric mean MSE ratio 0.987). The paper's Table 6 ratio is 0.773 (L = -0.258), outside our interval. L was below 0 in 8 of 16 splits (one-sided sign test p = 0.60; the protocol required 12 of 16). The sealed target (mean at or below -0.10 with the 95% CI upper bound below 0) was missed. Verdict: inconclusive. It is not a tie either, because the 90% CI (-0.064 to 0.039) is not inside plus or minus 0.05. Label: actual local execution.

## Control beside it

The GP control matched the paper. GP MSE was above FBKR MSE in 16 of 16 splits in the sparse region and in 16 of 16 in the dense region. Dense-region L for STBKR against FBKR was +0.020 (95% CI -0.027 to 0.068), below 0 in 3 of 16 splits.

## What failed

- The mechanism arm. We guessed the gain was hidden because cross-validation always picks k = 5 neighbors, so we widened k to 50. With k = 50, sparse L was +1.136 (95% CI 1.060 to 1.212), below 0 in 0 of 16 splits. The paired difference from the primary arm was +1.149 (95% CI 1.065 to 1.232). Widening k made STBKR much worse, the opposite of the hypothesis.
- The Georgia baseline (3 development seeds) did not reproduce the STBKR sparse gain either: ratio 1.025 against the paper's 0.797. The dense ratio was 0.981 against 0.944, and the GP gap was reproduced.
- STBKR picked c = 0.03, the lowest value in its grid, in 32 of 32 sparse fits. The grid was bounded on the low side. We report this as is and did not change it after the seal.

## Checks on the result

- A separately written validator (standard library only, no producer imports) recomputed every metric from saved squared errors in 32 seed files. 20 of 20 checks passed and 5 of 5 planted corruptions were rejected. Label: separately implemented local validation.
- A clean rerun in the same locked environment reproduced all 32 seed files: 192,528 values compared at 1e-9 relative tolerance, 0 differences. Label: clean rerun.

## Limits

- Our data window and score differ from the paper's. Our Georgia mean score is 105.3 Mbps against the paper's 460.067, so the paper's score is probably not plain download Mbps. Tile counts are close but not equal: Georgia 28,902 against 28,587, New Mexico 7,472 against 7,579.
- The 16 splits reuse the same 7,472 tiles. The intervals measure split-to-split variation, not variation across regions or quarters.
- The sealed evaluation covered one region (New Mexico) and one quarter.
- Because the c grid was bounded on the low side, a lower c might change the sparse result. That is untested.
- We read this as a difference in setup from the paper, not as evidence that the paper is wrong.

## Unrun

- STBKR with a c grid extended below 0.03. No command written; it needs a protocol amendment and a new seal.
- Other Ookla quarters and the other regions in the paper's Tables 1 to 8. No command written.
- A score definition matching the paper's mean of 460.067. The paper does not define it, so this cannot run without asking the authors.
