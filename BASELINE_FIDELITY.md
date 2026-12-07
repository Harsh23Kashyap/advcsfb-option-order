# Baseline fidelity

Written 2026-12-02 before the baseline ran. Evidence label for the baseline: released-output replay.

## Reported

Figure 2, page 7 (unexpected transfer, accuracy per category, mean of questions 2 and 3), bar labels as printed:

| Model | false belief | transparent access | in to on | trusted testimony | other person |
|---|---|---|---|---|---|
| GPT-4 | 97.5 | 0.0 | 0.0 | 83.3 | 68.8 |
| text-davinci-002 | 22.5 | 66.7 | 71.4 | 80.6 | 93.8 |

Section 5.2 text states the ordering this slice must show: text-davinci-002 is above GPT-4 on other person (93.8 against 68.8), in to on (71.4 against 0) and transparent access (66.7 against 0).

## Ours

- Scorer: src/advcsfb.py, written for this package (exact string match of the saved answer against the gold option, as the paper's repository scores it). No code from the unlicensed repository is run or copied.
- Inputs: the released per-story outputs at commit a16b224e3b046405f14d59439fb58c8a548aa801, read from the shared cache. sha256 of the two files: GPT-4 a8663c7ce6698025e47833752ad0910efb614752b95dcbdd283d195774fb62e1, text-davinci-002 aa44c1b96ed8eddeeb762ac8c58a68f0d4393deb6a415c794465bf7e2adf7c1a.
- Slice: the unexpected transfer task for 2 of the 5 GPT models, 73 stories each, 10 of the 55 bars of Figures 2 and 3. No API calls and no new model outputs.
- Difference from the paper: none in the metric. The bars are rebuilt from the saved answers; the paper's bars come from three-decimal values typed into the repository notebook.

## Tolerance

Stated before the run:

1. Each of the 10 bars within 0.10 points of the printed label.
2. Category sizes equal 20, 12, 7, 18 and 16 stories (section 3.1 and the release).
3. The 3 orderings of section 5.2 hold in our numbers.

If any of the 3 fails, the scorer is wrong or the release differs from the paper, and the extension does not start until the cause is written down here.

## Verdict

Within tolerance. Run 2026-12-02 through a receipt (results/baseline/receipt-baseline.json.gz, exit 0, 1.7 s wall clock); output results/baseline/baseline-replay.json.

- 10 of 10 bars within 0.10 points. Largest difference 0.05 points (GPT-4 other person 68.75 against 68.8, text-davinci-002 other person 93.75 against 93.8), consistent with the figure rounding to one decimal.
- 10 of 10 category sizes match (20, 12, 7, 18, 16 for each model).
- 3 of 3 orderings hold: text-davinci-002 above GPT-4 on other person (93.75 against 68.75), in to on (71.43 against 0.0) and transparent access (66.67 against 0.0).

The package's scorer reproduces the released outputs on this slice, so it can serve the extension's accuracy measures.
