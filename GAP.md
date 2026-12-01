# Gap: self-tuning bandwidth kernel regression for mobile internet quality

## Demonstrated

arXiv 2311.05641v1 shows, on Ookla mobile speed-test tiles for Georgia (28,587 tiles) and New Mexico (7,579 tiles) from an unstated 2019 to 2022 window, that k-nearest-neighbor kernel regression beats a Gaussian process trained on a 10% downsample on MAE, MSE and maximum error in dense and sparse regions (Tables 1, 2, 5, 6). Its proposed bandwidth rule h(x) = c R_k(x)^2 (STBKR) lowers MSE against a fixed bandwidth (FBKR) by 20% (Georgia sparse) and 23% (New Mexico sparse), and by 6% and 3% in dense regions. Each number comes from one 80/20 split with no seed or interval. Assumptions: an undefined "score" target, targets averaged over k nearest neighbors, and prediction truncated to the k nearest training tiles.

## Reproducible here

Yes, at full paper scale on a CPU laptop. The Ookla tiles are public (CC BY-NC-SA 4.0); a 2022 Q1 box around Georgia gives 28,902 tiles (paper 28,587) and around New Mexico 7,472 (paper 7,579). No code was released, so all three methods are separately implemented in src/stkr.py. One Georgia split with CV takes about 10 s. The score definition, quarter and coordinate scale are our documented choices (BASELINE_FIDELITY.md, Ours).

## Weakness

1. The STBKR advantage rests on one split per table; with about 1,441 sparse test tiles per Georgia split, split-to-split spread can be as large as the reported gap. On 3 development seeds our sparse STBKR/FBKR MSE ratio ranged 0.943 to 1.117.
2. With prediction truncated to k = 5 neighbors (the value the paper tunes in 7 of 8 cells of Tables 3 and 4), an adaptive bandwidth only reweights 5 points, so FBKR and STBKR may differ little by construction.
3. STBKR loses to FBKR on MAE in 3 of 4 region tables, which the paper does not discuss.

## Prior work

The paper cites Parzen (1962) for basic kernel regression, Rasmussen and Williams (2006) for the GP and Rosenblatt (1956) for its kernel density heatmaps; it does not cite earlier variable-bandwidth estimators, and we did not check whether such work covers the same rule. We did not search later work at quick depth. We did not find, in the paper, a repeated-split test or a test of how the gain depends on the neighbor count.

## Outcomes

- Useful: a seeded, repeated-split estimate of the STBKR/FBKR sparse MSE ratio with an interval, on New Mexico tiles never touched before the seal, and a mechanism check at a wider neighbor set.
- Tie: the 90% interval of the mean log ratio sits inside plus or minus 0.05 (about 5% MSE). This would mean the reported 20% gain does not generalize under our data choices.
- Failure: the runs cannot be completed, or the interval is wider than the gap between a tie and the paper's effect, so neither reading can be told apart.
