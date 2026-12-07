# Substance

## What an expert learns

Adv-CSFB's released MC-probing prompts keep the gold option in one listed position per category (33 of 33 cells), and when the two options are swapped Qwen2-0.5B-Instruct keeps the same listed position on 92 of 324 belief questions (0.284, interval 0.188 to 0.389), so for this model position decides fewer than half of the choices (the whole interval is below 0.50) while the size of a smaller position effect stays unresolved.

## Strongest objection

One 0.5B model scored by option likelihood is a weak stand-in for the GPT models the paper tested by generating and matching answers, so the fixed gold position stays an untested confound for the paper's own models. The result is also inconclusive on its own terms: with 36 clusters the interval runs from 0.188 to 0.389, and the reality question, which needs no belief reasoning, shows a similar rate (40 of 162, 0.247), so the study cannot say how much of the position effect is specific to belief questions.

## Auditor verdict

Accept. All 17 claims trace to their evidence: every pointer in claims.json resolves, and the values match the stated counts and intervals after rounding. The fixed gold position (0 of 33 cells vary) is a checkable property of the released prompts. The swap measurement was sealed before the run, a separately written validator passed 26 of 26 checks and rejected 9 of 9 planted corruptions, and the rerun matched the first run on 972 of 972 rows. The result is inconclusive and is reported that way. The objection above still holds: one 0.5B model scored by likelihood says nothing about the paper's GPT models, and the reality question gives a similar rate, so the position effect is not shown to be specific to belief questions.
