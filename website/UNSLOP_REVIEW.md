# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (`references/signs.md`). Screenshots read as images: `qa/screenshots/desktop-home.png`, `qa/screenshots/phone-text-250.png` (three slices), `qa/screenshots/tablet-text-200.png` (three slices). 3 files opened.

## Direction

- Product: a study page that reports a repeated-split test of one claim from a mobile-coverage paper, with a bench for the saved splits.
- Character: surveyed, patient, plain.
- World: a field survey sheet: grey-green paper, ink, one survey-green pen.
- Moment: the split dot chart.
- Signature: both arms on one log-ratio axis with the paper's value as a dashed line.

## Audit, by group

- Surfaces and colour: no gradients, glows, blobs or glass. One accent (#056a4f) on the primary arm dots, the selected split, the two primary buttons and the setting headings. Hairlines at 10% of the text colour. No sign found.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, no italic emphasis. Found: `strong` rendered at the browser default 700. Fixed to 600.
- Numbers: one format per column (MSE 1 decimal, MAE 2, log ratio 3 with a sign), tabular mono figures. No sign found.
- Icons: none used. No sign found.
- Spacing: rem steps on a 4px grid. Found: at 250% text on a phone, page padding of 1.5rem took 120px of a 390px screen and squeezed the heading and the saved-split list. Fixed with `min(1.5rem, 5vw)` and a capped heading size; QA now passes the narrow-column check.
- Copy: no greetings, exclamation marks or hype; labels without trailing periods. Found: automatic hyphenation split "STBKR" into "ST-BKR" and "paper" into "pa-per" at 250% text. Fixed by turning hyphenation off for body text.
- Components: one chart, two series, muted grid, one highlight. No pills or badges. Found: the evidence table squeezed its last column at 200% text. Fixed with `nowrap` cells inside the existing scroll region.
- Landing and hero: asymmetric split first screen, one primary action. No sign found.
- Motion: one user-started, finite playback; hidden under reduced motion. Found in QA: the Play button stayed visible under reduced motion because the button style overrode `hidden`. Fixed with a `[hidden]` rule.
- Template look: the palette is tinted toward the survey sheet and the headings use this study's own nouns (region, arm, slice).

## Not checked

The 250% phone screenshot is 26,480 px tall and its lower half repeats the top of the page. It looks like a full-page capture artifact, since the desktop and tablet captures show each section once, but I did not confirm it.

## QA

QA reports: first run 35 of 39 passed (2 at 250% phone text, reduced motion, desktop CLS 0.12); after fixes 39 of 39; final run after the Unslop fixes 39 of 39. Earlier reports are in `qa/history/`.

## Rework, first screen (plan 5.8)

The first screen now leads with the question, what the paper showed and the reproduced GP control (C4), with the bench entry. The primary-arm result (C1, C3), the Table 6 comparison (C2) and the k = 50 arm (C5) moved into "Our extension" under their own headings; the C2 heading names it a difference in setup. The seed 1000 tile tally moved with the primary-arm result; a GP control card for the same split took its place on the first screen. No claim text or number changed.

Screenshots opened: 3 of 13 (desktop-home, tablet-text-200, phone-text-250). Found: at 200% text the GP card's last column was clipped inside its scroll region. Fixed with tighter cell padding and wrapping headers in the card. Two accent-bordered cards now appear (first screen and study section); kept, since both hold one saved split. The phone 250% capture is too tall to read at display size; judged from QA (no overflow, narrow-column check passes), not by eye.

QA after the rework: run 1 39 of 39; after the card fix 39 of 39.
