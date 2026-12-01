# Ideas

## Candidates

1. Repeated-split test of the STBKR versus FBKR sparse-region MSE gain on New Mexico tiles, with a neighbor-count mechanism check (k = 5 against k = 50). Cost: under 10 minutes of CPU.
2. Score-definition sensitivity: rerun the comparison with download, upload and a combined score to see whether the method ordering depends on the undefined target. Cost: similar; deferred because it adds no mechanism.
3. Classification robustness: served, underserved, unserved accuracy (Tables 7, 8) across repeated splits. Deferred; the class thresholds need download and upload jointly and the paper's score is undefined.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the chosen paper itself, arXiv 2311.05641v1, which reports a single split and does not vary the prediction neighbor count. No claim of novelty is made.

## Chosen hypothesis

Candidate 1. Mechanism: an adaptive bandwidth changes predictions only by reweighting the neighbors inside the truncation set; at k = 5 there is little to reweight, so the gain should be small, and it should grow if k is widened so that distant neighbors enter and a smaller local bandwidth can down-weight them.

Outcomes that can be told apart, on the New Mexico sparse region, mean over 16 sealed seeds of log(MSE_STBKR / MSE_FBKR):
- Paper supported: mean at or below -0.10 with the 95% interval below 0.
- Tie: 90% interval inside plus or minus 0.05.
- Mechanism supported: the k = 50 arm's mean log ratio is at least 0.05 lower than the k = 5 arm's.
- Inconclusive: anything else.
