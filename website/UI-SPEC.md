# UI spec: the swap ladder

## Audience and job

A reader who knows the false-belief literature or the paper, arriving from a short email. In under a minute they should learn the question (does a model's pick follow the listed position or the option's content), what the paper showed, what this study measured with the options swapped and how sure it is. The one job of the page after that is the case inspector: pick a real story, see both orders side by side, export the case with its provenance.

## Direction

- Product: an independent check of one evaluation detail in a published theory-of-mind benchmark, with one model and one measured result.
- Character: exact, unhurried, a little clinical.
- World: the examiner's side of a false-belief test. A two-option answer card read twice, once as released and once with the options swapped, and the examiner's record of which slot was picked.
- Moment: the swap ladder. It is the only rich element on the page; everything around it is neutral.
- Signature: the rung. A straight rung means the pick kept its listed position when the options moved; a crossed rung means the pick moved with the content. The same rung appears in the first-screen example, the inspector and the export summary.

## Type pairing

- Georgia for headings and running text. Its old-style figures suit numbers inside sentences; headings at weight 400, size carries hierarchy.
- Gill Sans for labels, controls, chart labels and the ladder slot names, with lining tabular figures.
- Menlo only for case ids (for example a story key from the results file), so an id never reads as a measured number.

## Palette and contrast

Declared in palette.json and checked by `prt contrast`. One neutral ramp from warm charcoal to off-white, no cream, and one accent taken from the record: an oxblood grease-pencil mark (#6b0024, claimed in the design registry). The accent marks only the thing that is measured: a pick that kept its listed position.

- Light: ink #23211f, secondary #4a4642, muted #615c56 on paper #fafaf8 and card #efeee9; accent #6b0024; neutral rung and axis #6b665f.
- Dark: ink #ece9e4, secondary #c9c4bd, muted #aaa39b on #1b1a19 and card #262422; accent mark #e48ea2; neutral rung #9a948c.
- Every text pair is at least 4.5:1 and every line pair at least 3:1 in both schemes.

## Spacing

A 4px grid: 8, 12, 16, 24, 32, 48, 64. Text measure capped at 68ch. Cards pad 24, controls are at least 44px tall. Space inside a group is smaller than between groups.

## Layout archetype

Examiner's record split. First screen: the question and the finding with its denominator on the left, the control result beneath it, one action ("Inspect a case"); on the right one saved swap pair drawn from the results file. Below it, short visible statements in their own sections: the paper (what it set out to do and how, what we reproduced), this study (the result and the one chart), and the case inspector. Everything longer sits in disclosures: the paper and replay in detail, the extension's setup, decision rule, control and mechanism check, limits, evidence and checks, sources and licenses. Every heading names its own setting: paper sections name the GPT outputs, study sections name Qwen2-0.5B-Instruct and the order.

Long text is kept out of the default view on purpose: at 250% text on a phone a line holds about three words, and a full-page capture taller than about 16,384 px repeats tiles. On phones the first-screen example shows one ladder instead of two, and below 64rem the inspector shows the two belief questions (the reality question stays in the export). At 200% and 250% text everything stacks into one column in reading order.

## Signature visualisation

Two columns of two slots, "first listed" over "second listed": the released order on the left, the swapped order on the right. The picked slot is filled, the gold slot carries a small notch, and the rung joins the picked slot in each column. Straight rung in the accent: the pick kept its position. Crossed rung in the neutral line color: the pick followed the content. Each ladder has a text description for screen readers. No log-probability numerals are drawn; the exact values travel in the export.

## Measured chart

One interval chart from claims.json values: the belief-question rate and the reality-question rate, each a dot with its 95% interval, over the protocol's decision zones (under 0.20 content-driven, 0.20 to 0.50 mixed, above 0.50 position-dominated). Muted grid, neutral zone bands, Gill Sans labels, the accent on the primary estimate only. Under 480px the row labels move above each interval so the chart fits a phone without scrolling.

## Control states

Selects, buttons and disclosure summaries: idle, hover (surface step, only under hover-capable pointers), focus (3px outline in the ink color), pressed (surface step), disabled (play while playing). Loading text with aria-busy, an explained error with Retry, and a static fallback when motion is reduced.

## Motion

One finite, user-started walk through the selected case in four steps (released order, options swap, swapped pick, rung). It pauses on a hidden tab, can be paused and reset, and under reduced motion the Play button is hidden and the final state is shown at once. Transitions use opacity only.

## Copy tone

Plain sentences, numbers with denominators, labels in sentence case with no trailing periods, no exclamation marks, the limitation next to the claim it limits. The page never calls the result a failure of the paper; it is a different setup with one small open model.

## References used

1. The paper's MC-probing format as recorded in the reading notes (story, two options, an instruction to choose): decided the two-slot ladder and the rule that only positions and picks are drawn.
2. Unslop by Damir Sokolovsky, references/signs.md (CC BY 4.0): one accent used where it means something, sentence-case labels, weights 400 and 500, one main chart with muted labels, no glows or gradients.
3. The /ui skill's design-thinking section (token plan, one signature, avoid the cream-serif-terracotta and SaaS-card defaults): decided the off-white paper, the Georgia and Gill Sans pairing and keeping boldness to the rung.
4. The package standard's website section: decided the first-screen contents (question, finding with denominator, control, one saved example, one action) and the disclosures.

The /ui skill's floating toolbar and in-page editor are for its standalone HTML themes and are not used here; the package standard defines this page.
