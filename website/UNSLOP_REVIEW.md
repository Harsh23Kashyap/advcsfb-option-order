# Unslop review

Checklist: references/signs.md from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e; credited in THIRD_PARTY_NOTICES.md). Every group was read against the code first, then against the QA screenshots.

## Direction

- Product: an independent check of one evaluation detail in a published theory-of-mind benchmark, with one model and one measured result.
- Character: exact, unhurried, a little clinical.
- World: the examiner's side of a false-belief test, an answer card read twice and a record of which slot was picked.
- Moment: the swap ladder, in the first screen and the case inspector.
- Signature: the rung, straight in the accent when the pick kept its slot, crossed and dashed in the neutral line color when it moved.

## Audit against the code, before the first render

- Surfaces and color: no gradients, glows, blobs or glass. One neutral ramp and one accent (#6b0024), used for the finding's count, straight rungs and the primary interval only. Hairlines were at 12% opacity; changed to 10%.
- Type: Georgia and Gill Sans at weights 400 and 500, sentence-case labels, no tracking on small text, no italic emphasis, tabular lining figures in the chart.
- Icons: none. The ring and square glyphs stand for the two options and are explained in a legend.
- Spacing: slot padding was 6 by 10 px, off the 4 px grid; changed to 8 by 12. Slot radius was 8 inside a 12 px card with 16 px padding; changed to 4 to follow the nested-radius rule.
- Copy: no exclamation marks, no hype words, no trailing periods on labels or buttons. The error message guessed at the cause ("usually a network problem"); replaced with a plain instruction.
- Components: no pills or badges, one chart, the accent only on the primary series.
- Landing and hero: an asymmetric split with one primary action ("Inspect a case") and the saved swap pair on the right; no badge above the headline.
- Visuals: the ladder is the only visual apart from the chart; it is drawn from real rows of the results file.
- Motion: opacity transitions only, playback is user-started and finite, nothing pulses or moves on scroll.
- Template look: off-white paper rather than cream, Georgia and Gill Sans rather than a default sans, an accent from the world of the record.

## Review of the QA screenshots

Three images were opened, as review sheets cut from the first QA run's captures: desktop-home.png, tablet-text-200.png and phone-text-250.png (each tall capture tiled into columns in qa/review/). What they showed and what changed:

- Hyphenation on desktop split words in wide columns and broke a model name across lines ("text-davin-ci-002"). Hyphenation now stays on only below 64rem, where 200% and 250% text needs it.
- The chart's middle decision band was an accent tint, so the band competed with the primary interval for the accent (sign: a chart in several shades of the accent). The zone bands are now neutral steps; the accent marks only the belief-question estimate, its interval and its decision label.
- The disclosure summaries had lost their open and closed marker (the summary was set to flex). The native marker is back.
- At 200% the legend's square glyph ended one line and its label started the next. Each glyph and label now wrap as one unit.
- At 200% the chart kept a 36rem minimum width and was cut off inside its scroll region. It now scales to its box, and under 480px it switches to a layout with the row labels above each interval, so it fits a phone without scrolling.
- At 250% on a phone the page was 39,596 px tall and the capture repeated the top of the page past 16,384 px, so the lower sections never appeared in the image. The visible copy is now short statements under headings that name their setting, and the longer text sits in disclosures (the humanizer fact check confirms no number or name was dropped from the page). On phones the first-screen example shows one ladder instead of two, and below 64rem the inspector shows the two belief questions; the reality question stays in the export and the cohort line.
- The first run also failed two QA checks (the hidden status line counted as a squeezed column at 200% and 250%) and the mobile Lighthouse layout-shift check (0.055 against 0.05, from the status line's margin collapsing through main). The status line is now removed from layout once data loads and main no longer lets child margins collapse through it.

Kept on purpose: the inspector's ladders are equal cards side by side on desktop. They are small multiples of one encoding, one per question of the same story, so equal size is the point. No uppercase labels, heavy headings, emoji, glows, gradients or pulsing elements appeared in the screenshots.
