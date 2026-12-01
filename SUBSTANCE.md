# Substance

## What an expert learns

On Ookla mobile 2022 Q1 tiles with download Mbps as the score, the self-tuning bandwidth gain in sparse New Mexico tiles (paper ratio 0.773) did not appear over 16 splits (ratio 0.987, log ratio 95% CI -0.075 to 0.050), and cross-validation chose only k = 5 neighbors with the lowest grid c in 32 of 32 sparse fits, so the bandwidth rule had little room to act.

## Strongest objection

The setup differs from the paper in ways that could remove the effect: the paper's quarter and score are undefined (its mean score is 460.067 against our 105.3), and our c grid was bounded on the low side, so a lower c or the paper's score might restore the gain. The 16 splits reuse one set of 7,472 tiles, so they say nothing about other quarters or regions.

## Auditor verdict

Accept (auditor, 2026-12-01). The study answers one sealed question with 16 splits, a working control (GP above FBKR in 16 of 16 splits in both regions), an independent validator and a clean rerun; the inconclusive result and the setup differences are reported as they are. The privacy scan that held the release passes after AMENDMENT-1 (re-checked 2026-12-01, see AUDIT.md).
