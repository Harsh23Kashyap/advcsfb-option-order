# Gap

Paper: "Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models", EACL 2024 (ACL Anthology 2024.eacl-long.138). Facts below come from the pages read in full (1 and 3 to 10) and from the released files; nothing comes from a skimmed page.

## Demonstrated

- Data: Adv-CSFB, 183 stories (110 unexpected contents, 73 unexpected transfer). Each false-belief story from Kosinski (2023) gets up to 4 adversarial variants after Ullman (2023); unexpected contents also has a true-belief version of each story. Categories hold 7 to 20 stories.
- Setting: MC-probing, zero-shot with one ToMi example in front to fix the answer format, temperature 0, exact string match against the gold option.
- Result (Figures 2 and 3, section 5.2): GPT-4 scores 97.5 on unexpected transfer false belief and 100.0 on unexpected contents false belief, but 0.0 on transparent access and in to on (unexpected transfer) and 18.8, 34.3 and 33.4 on transparent access, uninformative label and late label (unexpected contents). text-davinci-002 is above GPT-4 on other person (93.8 against 68.8), in to on (71.4 against 0) and transparent access (66.7 against 0). The paper reads this as models relying on shallow heuristics rather than general theory-of-mind reasoning.
- Assumptions: the gold answer is one of two listed options; a mistake on a variant means the model failed to track what the protagonist knows.

## Reproducible here

- Released-output replay of the GPT results: the package's own scorer rebuilt the 10 unexpected transfer bars of Figure 2 for GPT-4 and text-davinci-002 within 0.05 points, with all 3 orderings of section 5.2 (BASELINE_FIDELITY.md). The scout check had already matched all 55 bars of Figures 2 and 3 within 0.09 points and the 8 Adv-CSFB values of Table 2 after rounding.
- New GPT outputs cannot be made here: they need the paid OpenAI API.
- A local open model can be run on all 183 stories on this CPU: Qwen2-0.5B-Instruct (Apache 2.0, already in the shared cache) scored the 21 development stories in both option orders in 247 s wall clock (73 s user CPU) while two other packages loaded the machine.

## Weakness

- Option position is fixed. In every released prompt the first listed option is o1. For each of the 33 cells (task by category by question) the gold option sits in one position only (results/power/power-check.json). For the belief questions: unexpected transfer false belief has the gold first and all 4 adversarial categories have it second; unexpected contents false belief has it second and the true-belief and 4 adversarial categories have it first. The reality question has the gold second in unexpected transfer and first in unexpected contents.
- So every per-category accuracy in Figures 2 and 3 mixes two things: whether the model tracks the protagonist's belief, and which listed position it prefers. A model that always picks the first option would score 100 on unexpected transfer false belief and 0 on every unexpected transfer variant. The released outputs cannot separate the two, because position never varies inside a category.
- The repository's current predict.py writes files named "_reordered_choices" that are not released, which suggests a reordered run existed. The pages read do not report one; appendix pages were only skimmed, so absence from the appendix is not claimed.
- Each bar rests on 7 to 20 stories, and no interval is reported.

## Prior work

- Inside the paper: section 4.2 and Table 3 compare probing techniques on SocialIQa and ToMi; they do not vary option order on Adv-CSFB.
- Later work was not searched (quick depth). Whether anyone has counterbalanced the Adv-CSFB option order is unknown here.

## Outcomes

- Useful: the primary endpoint's interval clears a decision threshold. Above 0.50 means the local model's choices follow the listed position on most belief questions, so fixed-order MC-probing on Adv-CSFB can produce the paper's category pattern without any change in belief tracking. Below 0.20 means choices follow content, and the fixed order is not a large confound for this model.
- Tie: the interval lies inside 0.20 to 0.50 ("mixed"): position matters but does not dominate.
- Failure: the interval straddles a threshold ("inconclusive"), the half-width exceeds the 0.10 floor, or the run breaks (model load, prompt parsing).
- In every case the result speaks for the local model only. It says what the fixed order can do; it does not say what GPT-4 did.
