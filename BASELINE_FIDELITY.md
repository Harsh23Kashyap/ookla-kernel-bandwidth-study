# Baseline fidelity: GP, FBKR and STBKR on Georgia mobile tiles

Written 2026-12-01 before any baseline run. No code, outputs, logs or checkpoints were released by the authors, so this is a separately implemented local validation on a development slice, not a released-output replay.

## Reported

arXiv 2311.05641v1, Table 1 (Georgia dense) and Table 2 (Georgia sparse), one 80/20 split, no seed:

| Region | Metric | GP | FBKR | STBKR |
|---|---|---|---|---|
| Dense | MSE | 144105.22 | 20746.26 | 19594.86 |
| Dense | MNE | 5524.22 | 2334.2 | 2248 |
| Sparse | MSE | 73267.2 | 47111.7 | 37534.83 |
| Sparse | MNE | 2312.76 | 2399.2 | 1942.5 |

Reported ordering on MSE: GP above FBKR above STBKR in both regions. STBKR/FBKR MSE ratio: dense 19594.86 / 20746.26 = 0.944; sparse 37534.83 / 47111.7 = 0.797.

## Ours

- Data: Ookla mobile tiles 2022 Q1 (sha256 2a1981a5...6b84310), Georgia bounding box lon -85.605 to -80.839, lat 30.356 to 35.001 (the paper's Figure 7 maps fill a square, consistent with a box rather than a state outline). 28,902 tiles here against the paper's 28,587 (1.1% more). The quarter is our choice; the paper says only "2019 to 2022".
- Score: the paper does not define it. We use mean download speed in Mbps (avg_d_kbps / 1000). Our Georgia mean is 105.3 against the paper's 460.067, so absolute errors are on a different scale and are not compared.
- Coordinates: equirectangular kilometres. The paper does not state the scale, so c and h are re-tuned by 5-fold CV on our grids (k in {5, 10}; h in {0.1, 0.3, 1, 3} km; c in {0.03, 0.1, 0.3, 1}) instead of copying Table 3.
- Targets: training targets replaced by the mean of their 5 nearest training tiles (self included). Test targets: we run both raw and averaged (test value plus its 4 nearest training tiles) on the development slice, because the paper's Figure 7 caption says "test data after data averaging" but the text does not say it. The averaged version is the one compared to the tolerance below, decided now.
- GP: scikit-learn, constant times anisotropic RBF plus a white-noise term (added for numerical stability), normalize_y, trained on 10% of each 15 x 15 grid cell's training tiles.
- Dense: a tile whose 15 x 15 cell holds more tiles than the mean over non-empty cells.
- Development slice: Georgia only, seeds 0, 1, 2. New Mexico is not touched before the seal.

## Tolerance

Stated before running. Ordinal checks on averaged targets, mean over the 3 development seeds:
1. GP MSE above FBKR MSE in both regions.
2. STBKR MSE below FBKR MSE in the sparse region.
3. Sparse STBKR/FBKR MSE ratio in [0.70, 0.95] (reported 0.797).
4. Dense STBKR/FBKR MSE ratio in [0.85, 1.05] (reported 0.944).

All 4 pass: within tolerance. Checks 1 and 2 pass but 3 or 4 fails: ordering reproduced, size not reproduced. Check 1 or 2 fails: not reproduced; the design is changed before the seal and the reason recorded here.

## Verdict

Run 2026-12-01, actual local execution, Georgia development seeds 0, 1, 2 (logs: results/dev-smooth_s0.log, results/dev-smooth_s12.log, results/dev-raw_s012.log; per-seed outputs in results/dev/). Each seed took about 10 s.

Averaged targets, mean MSE over 3 seeds (download Mbps squared):

| Region | GP | FBKR | STBKR | STBKR/FBKR per seed | Mean ratio |
|---|---|---|---|---|---|
| Dense (about 4,340 test tiles) | 9222.8 | 2948.5 | 2895.3 | 1.015, 0.991, 0.938 | 0.981 |
| Sparse (about 1,441 test tiles) | 3668.6 | 779.0 | 797.2 | 1.015, 0.943, 1.117 | 1.025 |

- Check 1 (GP above FBKR, both regions): pass.
- Check 2 (STBKR below FBKR, sparse): fail, ratio 1.025.
- Check 3 (sparse ratio in [0.70, 0.95]): fail.
- Check 4 (dense ratio in [0.85, 1.05]): pass, 0.981.

Verdict: not reproduced on the development slice. The GP gap is reproduced; the STBKR sparse-region MSE gain (reported 20%) is not. CV picked k = 5 in all 6 region fits for both kernel methods, so prediction averages only 5 neighbors and the bandwidth rule changes only their relative weights.

Raw (unaveraged) test targets give MSE about 8 times higher in the dense region (FBKR 24017.6) with ratios 1.008 dense and 1.012 sparse; the averaged reading stays the one used, as decided before the run.

Discrepancy decision: per the tolerance rule, the design changed before the seal. The study no longer tries to reproduce the 20% gain as a fixed fact; it tests whether the gain exists across repeated splits on untouched data (New Mexico) and whether widening the neighbor set, where an adaptive bandwidth has room to act, changes it. See PROTOCOL.md.
