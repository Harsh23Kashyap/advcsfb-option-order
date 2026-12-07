# Claims

Every sentence and number meant for the site or the email. The machine-readable copy with evidence pointers and display values is claims.json; the ids match.

- C1 (separately implemented local validation). In the released Adv-CSFB MC-probing prompts, the gold option sits in the same listed position in 33 of 33 task, category and question cells. Evidence: results/extension-validation.json, check 7.
- C2 (locally frozen). The cohort is 162 of the 183 released stories in 36 clusters, giving 324 belief questions; the other 21 stories were used only for a preflight. Evidence: PROTOCOL.md, results/extension-validation.json check 5.
- C3 (clean rerun). With Qwen2-0.5B-Instruct, 92 of 324 belief questions (0.284) chose the same listed position when the two options were swapped. Evidence: results/extension/qwen2-0.5b-instruct-analysis.json, results/extension-validation.json, results/rerun.json.
- C4 (clean rerun). The 95% cluster bootstrap interval is 0.188 to 0.389 (36 clusters, 10,000 resamples), so the result is inconclusive. Evidence: the analysis file, results/rerun.json.
- C5 (clean rerun). The hypothesis that position drives the choice on more than half of the belief questions is not supported: the whole interval lies below 0.50. Evidence: the analysis file, PROTOCOL.md decision rule.
- C6 (separately implemented local validation). The half-width is 0.1005 against a 0.10 precision floor; across 10 bootstrap seeds it ran from 0.0999 to 0.1036, so the miss is within Monte Carlo error. Evidence: the analysis file, results/extension-validation.json seed spread.
- C7 (clean rerun). Of the 92 position-following belief questions, 57 chose the second listed option and 35 the first. Evidence: results/extension-validation.json counts.
- C8 (clean rerun). In the control, the released order, belief accuracy was 180 of 324; with the options swapped it was 202 of 324. Evidence: results/extension-validation.json counts.
- C9 (clean rerun). On the reality question, which needs no belief reasoning, 40 of 162 answers followed position (0.247, interval 0.145 to 0.359). Evidence: the analysis file, results/extension-validation.json counts.
- C10 (clean rerun). The model chose the first listed option 270 of 486 times in the released order and 190 of 486 times with the options swapped, with 0 exact ties in 972 scored items. Evidence: results/extension-validation.json counts, the analysis file.
- C11 (clean rerun). The false-belief accuracy gap interval includes 0 in 4 of 4 task and order cells, so the data do not support the fixed option order as the source of this model's category gaps. Evidence: the analysis file, results/extension-validation.json mechanism.
- C12 (released-output replay). A scorer written for this study, run on the released GPT-4 and text-davinci-002 outputs, rebuilt 10 of 10 unexpected transfer bars of Figure 2 within 0.05 points. Evidence: results/baseline/baseline-replay.json, results/rerun-baseline.
- C13 (separately implemented local validation). A separately written validator passed 26 of 26 checks and rejected 9 of 9 planted corruptions. Evidence: results/extension-validation.json.
- C14 (clean rerun). A clean rerun reproduced 972 of 972 rows bit for bit, with 0 chosen-position flips. Evidence: results/rerun.json.
- C15 (locally frozen). The result covers one 0.5B open model scored by option likelihood; it does not show what GPT-4 or the other models in the paper would do with the order swapped. Evidence: PROTOCOL.md, validation scope.
- C16 (unrun). Not run: the Qwen2-1.5B-Instruct model, answer generation with text matching on a local model, the Flan-T5 rows of Table 2, and GPT models with the order swapped. Evidence: PROTOCOL.md, Unrun.
- C17 (locally frozen). The sealed protocol set the decision rule before the run: position-dominated if the interval's lower end is above 0.50, content-driven if its upper end is below 0.20, mixed if the whole interval lies inside 0.20 to 0.50, and inconclusive otherwise. Evidence: PROTOCOL.md, Analysis plan; results/freeze.json. Added at the site stage so the chart's zone labels have a claim.
