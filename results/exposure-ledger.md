# Exposure ledger

What was seen before the seal, and on which data. Newest last.

| When (2026-12-02) | Who | Data | What was seen |
|---|---|---|---|
| Scout fix round | scout | all 10 released GPT output files (183 stories, 5 models) | per-category belief accuracy (55 bars) and pooled question-level and story-level accuracy; category sizes; count of answers that are not an option string |
| Stages 4 to 8 | this stage | prompts of all 10 released files, input fields only | listed option order against o1, o2, truth and belief per task, category and question: o1 is always listed first, so the gold position is constant in each of the 33 cells (0 vary) |
| Stages 4 to 8 | this stage | prompts of text-davinci-003 (the prompt source), input fields only | cluster ids (idx 1 to 20 per task) and story counts; development slice fixed as idx 1 and 2 of both tasks (21 stories, 4 clusters) |
| Stages 4 to 8 | this stage | released outputs of GPT-4 and text-davinci-002, unexpected transfer | baseline replay: 10 bars, 10 category sizes, 3 orderings (results/baseline) |
| Stages 4 to 8 | this stage | development slice only (21 stories) | Qwen2-0.5B-Instruct scores in both orders, twice (uncached and cached); checked only that the two runs give the same 126 choices and log-probabilities within 4.9e-5. The endpoint values in results/preflight/*-analysis.json were not opened |

Not seen before the seal: any local-model output on the 162 evaluation-cohort stories, and any position-following rate, accuracy or gap from a local model.
