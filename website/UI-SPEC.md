# UI spec: self-tuning bandwidth on New Mexico mobile tiles

Written before the page code.

## Audience and job

A reader (Professor Zegura, or someone in her group) who knows kernel regression and the Ookla tiles. In about one minute the page must answer: did the self-tuning bandwidth beat the fixed one on sparse tiles when we repeated the split, how close did we come to the paper, and where can I check one split myself. The page has one job: let the reader open any of the 16 saved New Mexico splits, read its error table and export it.

## Direction

- Product: a study page that reports a repeated-split test of one claim from a mobile-coverage paper, with a bench for the saved splits.
- Character: surveyed, patient, plain.
- World: a field survey sheet for sparse desert coverage: grey-green paper, ink, one survey-green pen for the line that matters.
- Moment: the split chart, where 32 measured dots sit against the paper's dashed value.
- Signature: the split dot chart, one log-ratio axis shared by both arms, with the paper value as a dashed line.

## Type pairing

Gill Sans (system on macOS, falls back to Seravek, then Trebuchet MS, then sans-serif) for headings, labels and buttons. Baskerville (falls back to Georgia, then serif) for body text. ui-monospace for split seeds and figures in the bench table, with tabular figures. Sizes in rem from a 1.25 scale (0.8125, 1, 1.25, 1.5625, 1.953 rem). Weights 400 and 500 only; hierarchy from size and colour.

## Palette and contrast

From `palette.json`, every pair checked by `prt contrast`.

- Light: paper #f3f4f1, raised #ffffff, text #1f2723 (13.86:1), secondary #4a544f (7.12:1), muted #56605a (5.91:1), accent #056a4f (5.98:1 on paper), paper-value line #8a4b14, widened-k dots #68716c.
- Dark: paper #141a17, raised #1d2521, text #e6ebe7 (14.62:1), accent #5cc29e (8.12:1), paper-value line #d9a46a.
- The accent marks only the primary arm dots, the selected split and the one primary button. Hairlines are the text colour at 10% opacity; control borders use #7d8781 (3.71:1) so they pass 3:1.

## Spacing

4px grid. Steps 0.5, 1, 1.5, 2, 3 rem. Page edge 1.5 rem on phones, 2 rem above 48 rem width. Space inside a group is smaller than space between sections.

## Layout archetype

Survey sheet. First screen (reworked under plan 5.8, sensitive finding): a left column with the question, what the paper showed, the scope of the study (16 splits of 7,472 tiles), the reproduced GP control (16 of 16) and one action (open the split bench); a right column with the GP control for one saved split (seed 1000). Under it the paper half beside our half. Our half opens with the primary-arm result (k = 5) and the seed 1000 tile tally, then the paper's Table 6 value against ours under a heading that names it a difference in setup, then the k = 50 arm. Then the split bench (one application view) and the split chart (one measured chart). Then closed disclosures for methods, limits, evidence, and sources and licenses. Everything stacks into one column under 60 rem or at 200% text.

## Signature visualisation

The split dot chart: an SVG with one horizontal axis, L = log(MSE STBKR / MSE FBKR). Row 1 holds the 16 primary-arm splits (k = 5) as accent dots; row 2 the 16 widened-k splits (k = 50) as grey dots. A vertical line at 0 and a dashed brown line at the paper's reported value. Each row carries its 95% interval bar. The selected split is ringed in both rows. A text table under the chart gives the same values for screen readers.

## Control states

Buttons and the split list: rest (raised surface, hairline), hover (surface step), focus (3px outline in text colour), pressed or selected (accent border on the left and `aria-pressed` or `aria-current`), disabled not used. Loading uses `aria-busy` and a status line; failure shows an explained message and a Retry button.

## Motion

One user-started walk through the 16 splits (Play splits), 700 ms per split, finite, pausable, stops when the tab is hidden. Under reduced motion the Play button is hidden and the bench shows the last split statically. No other motion.

## Copy tone

Plain sentences, numbers with denominators, labels in sentence case without trailing periods, no hype. Each claim sits under a heading that names its own setting (region, arm, slice).

## Data rules

Headline numbers in the static page come from `claims.json` display values. Per-split values in the bench come from `public/data.json`, which `build/project_data.py` writes only from the seed files listed in `results/eval-validation.json` after checking that validation passed and every input hash matches; `build/check_projection.py` recomputes each projected field from those files.

## References used

1. USGS topographic quadrangle sheets: the grey-green paper and a single coloured ink for the line that matters.
2. The paper's own tables (arXiv 2311.05641v1, Tables 1 to 8): the bench uses the same three error measures (MSE, MAE, MNE) in the same method order (GP, FBKR, STBKR).
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent, weights 400 and 500, sentence case, no glows; checked again after the screenshots.
4. Cleveland dot plots: one dot per split on a shared axis instead of bars, so both arms and the paper value read on one scale.
