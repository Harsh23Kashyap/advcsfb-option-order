# Findings

Paper: "Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models", EACL 2024, ACL Anthology 2024.eacl-long.138. Code and released outputs: https://github.com/salavi/Clever_Hans_or_N-ToM at commit a16b224e3b046405f14d59439fb58c8a548aa801.

Question: in the released Adv-CSFB MC-probing prompts the first listed option is always o1, so the gold option sits in the same listed position in 33 of 33 task, category and question cells. How much of a model's choice on the belief questions follows the listed position rather than the option's content?

Setup: Qwen2-0.5B-Instruct on CPU, each option scored by its summed log-probability after the prompt. Order A is the released prompt; order B swaps the two target options. The cohort is 162 of the 183 released stories, in 36 clusters (a story with its variants), giving 324 belief questions and 162 reality questions. The other 21 stories (idx 1 and 2) were used only for a preflight before the protocol was sealed.

## Primary result

Label: clean rerun, also checked by separately implemented local validation.

- 92 of 324 belief questions (0.284) chose the same listed position under both orders. 95% cluster bootstrap interval 0.188 to 0.389 (36 clusters, 10,000 resamples, seed 144).
- Decision: inconclusive. The lower end is under 0.20 and the upper end is over 0.20, so the interval fits neither the content-driven rule (upper end under 0.20) nor the mixed rule (whole interval inside 0.20 to 0.50).
- H1, that position drives the choice on more than half of the belief questions (lower end above 0.50), is not supported: the whole interval lies below 0.50.
- Precision: the half-width is 0.1005 against a 0.10 floor, a miss of 0.0005. Across 10 validator bootstrap seeds (144 to 153) the half-width ran from 0.0999 to 0.1036, so the miss is within the bootstrap's Monte Carlo error. The result stays inconclusive.
- Direction, reported because 92 is over the 20-pair floor: of the 92 position-following belief questions, 57 chose the second listed option and 35 the first.

## Control

The same model on the same prompts in the released order A; each question is its own control, so option order is the only difference between the two scores.

- Belief accuracy: 180 of 324 under order A, 202 of 324 under order B.
- Reality question, which needs no belief reasoning: 40 of 162 followed position, 0.247, interval 0.145 to 0.359. Its interval overlaps the belief-question interval.
- First-position choices: 270 of 486 under A, 190 of 486 under B.
- Exact ties: 0 of 972 scored items.

## Mechanism check

The protocol's mechanism was that a position preference plus a gold position fixed per category produces false-belief category gaps like those in Figures 2 and 3. The check is false-belief accuracy minus the other categories, per task and order, with a cluster bootstrap interval:

- Unexpected transfer: A -0.111 (-0.481 to 0.267), B -0.028 (-0.398 to 0.342).
- Unexpected contents: A -0.102 (-0.482 to 0.267), B -0.219 (-0.534 to 0.103).

All 4 of 4 intervals include 0. The mechanism needed both intervals of a task to exclude 0 with opposite signs, so it is not supported for either task.

## Baseline

Label: released-output replay. A scorer written for this study, run on the released GPT-4 and text-davinci-002 outputs, rebuilt the 10 unexpected transfer bars of Figure 2 within 0.05 points (10 of 10), matched 10 of 10 category sizes, and kept the 3 of 3 model orderings stated in section 5.2.

## Checks on the result

- Validation: a validator that imports nothing from the runner recomputed every count exactly, passed 26 of 26 checks and rejected 9 of 9 planted corruptions.
- Clean rerun: 972 of 972 rows bit-identical, 0 chosen-position flips, 92 of 324 and the inconclusive label in both runs, the analysis file identical, the baseline replay identical.
- Near ties: 0 of 972 items had two log-probabilities within the 1e-3 flip margin; the smallest gap was 0.0075.

## What failed

- H1 is not supported, and the precision floor was missed by 0.0005.
- The position mechanism is not supported for either task (4 of 4 gap intervals include 0).
- The released outputs could not answer the question on their own: with the gold position fixed in 33 of 33 cells they cannot separate belief tracking from a position preference, so the study ran new local inference.
- A first validator dry run, with no record written, used one fixed 0.015 interval tolerance and flagged one interval end (difference 0.0176, 18 clusters). The written record uses a per-end tolerance from the seed-to-seed spread and lists every difference.

## Limits

- One 0.5B open model scored by option likelihood. The paper generated answers through the OpenAI API and matched the text; likelihood scoring cannot give an off-format answer. The result does not show what GPT-4 or the other models in the paper would do with the order swapped.
- 36 clusters. Variants of one story share most of their text, so the cluster is the unit and the interval is wide.
- Per-category rates rest on 10 to 36 belief questions each and are descriptive only.
- Order B swaps the two target options only; the ToMi example inside each prompt keeps its released order.
- The prompts are the released text-davinci-003 prompts, an earlier prompt version than the repository's predict.py.
- The repository has no license, so none of its code or story text is copied here; the outputs store ids, positions and scores.

## Unrun

- The secondary model Qwen2-1.5B-Instruct: the PROTOCOL.md Unrun command with `run qwen2-1.5b-instruct` in place of `run qwen2-0.5b-instruct`, about 3 times the cost of the primary run.
- Answer generation with text matching on a local model, as the paper did. No script was written.
- The Flan-T5 rows of Table 2: appendix 7.4 was not read in full and no weights are in the cache.
- GPT models with the order swapped: needs a paid API.
- A search of later work for option-order checks on Adv-CSFB.
