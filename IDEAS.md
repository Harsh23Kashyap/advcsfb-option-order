# Ideas

## Candidates

1. Option-order counterbalancing with a local open model (chosen). Score every Adv-CSFB question twice, with the two options in the released order and swapped, and measure how often the choice follows the listed position instead of the option's content. Needs no paid API; the model is already in the shared cache.
2. Paired reading of the released GPT outputs. Each adversarial variant shares the idx of the false-belief story it came from, so one could count, per model, the variants answered right together with their source story, and split the errors into "answers the real state" and "answers as in the false-belief story". Not chosen: the per-category accuracies are already known from the scout check and they bound the paired score tightly. For GPT-4 on unexpected transfer, false-belief accuracy is 97.5, so the paired score can sit at most 2.5 points below the variant accuracy. The outcome is largely fixed before the analysis, and the option-order confound would still sit under it.
3. Flan-T5 rerun of the Table 2 rows with both option orders. The paper reports Flan-T5 small to xxl on Adv-CSFB, so a match to a reported number would anchor the local run. Not chosen at quick depth: the Flan-T5 decoding settings sit in appendix 7.4, which was only skimmed, and no Flan-T5 weights are in the shared cache, which is already above its 15 GB cap.

## Novelty check

Not searched (quick depth). The closest work met in the reading is the paper's own section 4.2 and Table 3, which compare probing techniques (including MC-probing) on SocialIQa and ToMi but keep the option order fixed and do not cover Adv-CSFB. Ullman (2023), the source of the variation types, is cited in the paper and was not read.

## Chosen hypothesis

Mechanism: in the released MC-probing prompts the gold option's listed position is constant within every task and category (0 of 33 cells vary), so a model that prefers one listed position gets high scores on some categories and low scores on others for reasons unrelated to belief tracking.

Hypothesis H1: for Qwen2-0.5B-Instruct, the choice on a belief question follows the listed position, not the option content, in more than half of the 324 cohort belief questions (the lower end of the 95% cluster-bootstrap interval of the position-following rate is above 0.50).

Outcomes that can be told apart:

- Position-dominated (H1 holds): interval above 0.50.
- Content-driven (H1 rejected): interval below 0.20.
- Mixed: interval inside 0.20 to 0.50.
- Inconclusive: interval crosses 0.20 or 0.50.

Mechanism check: under the released order, a position preference makes the false-belief minus other-category belief-accuracy gap of each task take one sign, and swapping the order reverses it. A content-driven model keeps the gap's sign under both orders.
