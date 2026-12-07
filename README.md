# Option order in Adv-CSFB: a swap test

An independent study of "Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models" (EACL 2024, ACL Anthology 2024.eacl-long.138). It rebuilds part of the paper's figures from the released outputs, measures one thing those outputs cannot show, and includes a static site for inspecting each case.

## Question

In the released Adv-CSFB MC-probing prompts the first listed option is always o1, so the gold option sits in the same listed position in 33 of 33 task, category and question cells. How much of a model's choice on the belief questions follows the listed position rather than the option's content?

## Finding

- With Qwen2-0.5B-Instruct, 92 of 324 belief questions (0.284) chose the same listed position when the two options were swapped. 95% cluster bootstrap interval 0.188 to 0.389 (36 clusters, 10,000 resamples). Label: clean rerun.
- The sealed decision rule calls this inconclusive, because the interval crosses 0.20. The hypothesis that position decides more than half of the choices is not supported: the whole interval lies below 0.50. The half-width, 0.1005, misses the 0.10 precision floor by 0.0005, within the bootstrap's Monte Carlo error (0.0999 to 0.1036 over 10 seeds).
- Control, the same prompts in the released order: belief accuracy 180 of 324, against 202 of 324 with the options swapped. The reality question, which needs no belief reasoning, followed position on 40 of 162 (0.247, interval 0.145 to 0.359), so the study cannot say the effect is specific to belief questions.
- The false-belief gap interval includes 0 in 4 of 4 task and order cells, so the fixed order does not explain this model's category gaps.

## What was reproduced, extended and built

- Reproduced (released-output replay): a scorer written for this study, run on the released GPT-4 and text-davinci-002 outputs, rebuilt 10 of 10 unexpected transfer bars of Figure 2 within 0.05 points, matched 10 of 10 category sizes and kept the 3 of 3 model orderings stated in section 5.2. No API calls.
- Extended and measured (actual local execution): Qwen2-0.5B-Instruct on CPU scores each option by its summed log-probability after the prompt, once in the released order and once with the two target options swapped. The cohort is 162 of the 183 stories in 36 clusters, giving 324 belief and 162 reality questions; the other 21 stories were used only for a preflight before the protocol was sealed (PROTOCOL.md, results/freeze.json).
- Checked: a validator that imports nothing from the runner passed 26 of 26 checks and rejected 9 of 9 planted corruptions. A clean rerun reproduced 972 of 972 rows bit for bit.
- Application (website/): a case inspector. Pick a task, a story version and a story key, and it draws the two listed-option slots under both orders, joined by a straight rung when the pick kept its listed position and a crossed rung when it moved with the content. A chart places the belief and reality intervals over the decision zones. Each case can be exported as JSON and checked with tools/check_export.py.

## Run it

Commands run from this folder. The scripts and tests import `prt.integrity` (sha256 helpers) from a toolkit folder at `../../toolkit`, which this release does not include.

1. Environment: `cd environment && uv sync --python 3.11 --frozen` (Python 3.11 with numpy, pytest, torch and transformers pinned in uv.lock).
2. Inputs outside this folder (details in environment/README.md): the paper's repository at commit a16b224e3b046405f14d59439fb58c8a548aa801 in `../../cache/repos/Clever_Hans_or_N-ToM`, and Qwen2-0.5B-Instruct at revision c540970f9e29518b1d8f06ab8b24cba66ad77b6d in `../../cache/models/Qwen/Qwen2-0.5B-Instruct@c540970f9e29518b1d8f06ab8b24cba66ad77b6d`.
3. Tests: `environment/.venv/bin/python -m pytest -q tests` (12 tests).
4. Baseline replay: `environment/.venv/bin/python scripts/run_baseline.py <new output.json>`.
5. Extension run: `environment/.venv/bin/python scripts/run_extension.py run qwen2-0.5b-instruct`. The two runs here took 2,510 s and 711 s of worker time under different machine loads. It stops if its outputs exist.
6. Validator: `python3 validate/validate_extension.py --dry` prints the validation record without writing it (standard library only).
7. Rerun: `environment/.venv/bin/python -B scripts/rerun_extension.py rerun qwen2-0.5b-instruct`, then `python3 -B validate/compare_rerun.py`, which writes results/rerun.json and stops if it exists. To compare two row files without writing: `python3 validate/compare_rerun.py --dry <first.jsonl> <second.jsonl>`.
8. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). The base path comes from the `SITE_BASE` variable; the default is relative.

## Evidence labels

- released-output replay: the baseline.
- actual local execution: the extension run.
- separately implemented local validation: the validator's recomputation.
- clean rerun: the primary result, after the rerun matched.
- locally frozen: the protocol, cohort and decision rule, sealed before the run.
- locally QA checked: the site (43 of 43 local QA checks).
- unrun: the items listed under Limits.

## Limits

- One 0.5B open model scored by option likelihood. The paper generated answers through the OpenAI API and matched the text; likelihood scoring cannot give an off-format answer. The result does not show what GPT-4 or the other models in the paper would do with the order swapped.
- 36 clusters. Variants of one story share most of their text, so the cluster is the unit and the interval is wide.
- Per-category rates rest on 10 to 36 belief questions each and are descriptive only.
- The swap moves the two target options only; the ToMi example inside each prompt keeps its released order.
- The prompts are the released text-davinci-003 prompts, an earlier version than the repository's predict.py.
- Unrun: Qwen2-1.5B-Instruct; answer generation with text matching on a local model; the Flan-T5 rows of Table 2; GPT models with the order swapped (paid API); a search of later work for option-order checks on Adv-CSFB.

## Licenses and credits

- Code and text written for this study: MIT (LICENSE).
- The paper's repository, https://github.com/salavi/Clever_Hans_or_N-ToM, has no license file, so none of its code, prompts or story text is copied here. results/ stores story keys, positions and scores computed by this study.
- Qwen2-0.5B-Instruct: Apache License 2.0; the weights are not included.
- Python dependencies, site tools and the design checklist: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
