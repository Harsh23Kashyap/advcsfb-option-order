# Protocol: option order in Adv-CSFB MC-probing

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 and sealed with `python3 -m prt seal` (results/freeze.json) before any local-model output on the evaluation cohort existed. Exposure before the seal: results/exposure-ledger.md.

## Question

In the paper's MC-probing prompts the first listed option is always o1, so the gold option's position is constant within every task and category (0 of 33 cells vary). How much of a local model's choice on the belief questions follows the listed position rather than the option's content?

## Hypothesis

H1: for Qwen2-0.5B-Instruct, the choice on a belief question follows the listed position in more than half of the cohort belief questions. Mechanism: a position preference, combined with a gold position that is fixed per category, produces category gaps like those of Figures 2 and 3 without any change in belief tracking.

## Data

- Prompts: the released MC-probing prompts of text-davinci-003 in Adv-CSFB/results_log of https://github.com/salavi/Clever_Hans_or_N-ToM at commit a16b224e3b046405f14d59439fb58c8a548aa801 (unexpected transfer sha256 353d3af2cf34375faeba38e461141f19365f9d7fec16424c4b43ed08879ffff6, unexpected contents sha256 ddf7105aa451609745ab8f8c669e6519fe024bf70a8d08082c0e8a779b2be1ed). 183 stories, 3 questions each. Each prompt holds one ToMi example, the story, the question and the two options.
- Order A is the released prompt. Order B swaps the two target options; the ToMi example's options stay as released.
- Gold: question 1 is the real state (truth), questions 2 and 3 the protagonist's belief, as in the paper's code.
- The repository has no license: it is read from the shared cache at run time, and the outputs store ids, positions and scores, not story text.

## Evaluation cohort

- Rule, fixed now: every story whose source idx is not 1 or 2, in both tasks. That is 162 stories in 36 clusters (a cluster is one false-belief story with its variants, keyed by task and idx), giving 324 belief questions and 162 reality questions.
- Development slice, used before the seal for the preflight only: idx 1 and 2 of both tasks, 21 stories in 4 clusters. It is never pooled with the cohort.
- Size: at p = 0.5 the 95% half-width of the primary endpoint is 0.054 with no clustering, 0.073 at an intraclass correlation of 0.1 and 0.100 at 0.3 (results/power/power-check-v2.json). Variants of one story share most of their text, so 0.3 is the planning value. The 0.10 precision floor then needs every one of the 36 clusters: the full cohort meets it for an intraclass correlation up to 0.297, while 20 clusters would be enough only at 0.1. No smaller cohort clears the floor under the planning value.

## Methods

- Model: Qwen2-0.5B-Instruct, revision c540970f9e29518b1d8f06ab8b24cba66ad77b6d, model.safetensors sha256 130282af0dfa9fe5840737cc49a0d339d06075f83c5a315c3372c9a0740d0b96, float32 on CPU, 4 threads, no chat template (the released prompts are completion style).
- Scoring: for each option, the summed log-probability of the tokens of " " followed by the option, after the prompt. The model chooses the higher; an exact tie goes to the first position and is counted.
- The story text is run once per story and its key-value cache is reused for the 12 option scores. On the development slice this gave the same 126 of 126 choices as one full pass per option, with log-probabilities within 4.9e-5.
- Runner: scripts/run_extension.py (checks the seal, stops if any output exists, runs the worker under a receipt with an emptied environment), scoring helpers in src/advcsfb.py, tests in tests/test_advcsfb.py.
- Difference from the paper: the paper generated answers through the OpenAI API and matched the text. Likelihood scoring of the two options cannot give an off-format answer.

## Control

The same model on the same prompts in the released order A. Each question is its own control, so order is the only thing that differs between the two scores. The reality question (question 1) does not need belief reasoning and serves as a reference for position effects outside the belief questions.

## Primary endpoint

Position-following rate on belief questions: the share of the 324 cohort (story, question 2 or 3) pairs whose chosen listed position is the same under orders A and B. A question that follows position is correct in exactly one of the two orders, so this is also the discordant-pair share of a paired accuracy comparison.

Numerical target for H1: the lower end of the 95% interval above 0.50.

## Analysis plan

- Independent unit: the cluster (task and source idx), 36 in the cohort. Questions and variants of one story are not independent.
- Estimate: sum over pairs divided by number of pairs. Interval: percentile cluster bootstrap, 10,000 resamples of clusters, seed 144.
- Decision: position-dominated if the lower end is above 0.50; content-driven if the upper end is below 0.20; mixed (the tie zone, equivalence margin 0.20 to 0.50) if the whole interval lies inside 0.20 to 0.50; inconclusive otherwise.
- Minimum detectable effect: with a half-width of 0.10, an estimate of 0.61 or more reads as position-dominated, 0.09 or less as content-driven, and 0.30 to 0.40 as mixed.
- Precision floor: half-width at most 0.10. If the realised half-width is larger, the decision is still read off the interval and the miss is reported beside it.
- Discordant-pair floor: the direction of the position preference (first or second) is reported only if at least 20 belief pairs follow position.
- Model seed: torch.manual_seed(0); scoring has no sampling.

## Secondary measures

1. Mechanism check: for each task, belief accuracy on false-belief stories minus the other categories, under A and under B, with cluster-bootstrap intervals (seed 144). The position mechanism is supported for a task if the two intervals both exclude 0 and have opposite signs.
2. Belief accuracy under A and under B and position-following rate for each of the 11 categories (7 to 20 stories each; descriptive, no test).
3. Position-following rate on the reality question, 162 questions, same bootstrap.
4. Share of choices in the first listed position under each order; number of exact ties.

## Costs

About 9 minutes of CPU and about 32 minutes wall clock for 972 scored items under the contention seen in the preflight (FEASIBILITY.md). No download, no paid service, outputs under 2 MB.

## Rerun tolerance

A clean rerun in a fresh environment from the lockfile must give: the same chosen position on every item, except items whose two log-probabilities differ by less than 1e-3, and at most 2 such flips; log-probabilities within 1e-3; the primary estimate within 0.01; the same decision label. Timings are excluded.

## Failure handling

- Weight hash mismatch or a prompt that does not parse: the runner stops. Nothing is substituted; the cause goes into AMENDMENT-1.md and a new run directory.
- Worker crash or timeout (5,400 s): the receipt keeps stdout, stderr and the exit code, results/extension-run.json records the failure, and nothing is rerun into the same files.
- More than 5% exact ties: reported beside the primary endpoint.
- Results are never overwritten; corrections are amendments.

## Validation scope

- A different agent recomputes the primary endpoint, the mechanism-check gaps and the category accuracies from results/extension/qwen2-0.5b-instruct.jsonl and this protocol, without importing src/advcsfb.py.
- The result covers one 0.5B open model with likelihood scoring. It can show whether the fixed option order in the released prompts is enough to produce category gaps for this model. It cannot show what GPT-4 or the other models in the paper would do with the order swapped.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py run qwen2-0.5b-instruct`
- Secondary model Qwen2-1.5B-Instruct (about 3 times the cost): the same command with `run qwen2-1.5b-instruct`.
- Answer generation with text matching, as the paper did, on a local model.
- The Flan-T5 rows of Table 2 (appendix 7.4 not read in full; no weights in the cache).
- GPT models with the order swapped (paid API).
- A search of later work for option-order checks on Adv-CSFB.
