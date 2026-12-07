# Paper selection: Vered Shwartz, University of British Columbia

Checked 2026-12-02. Speed-first scouting: two candidates were shortlisted and both failed the feasibility gate; two more were examined and also failed. The scout gate then allowed up to 2 more candidates in a fix round. The first of those, candidate 5, passed, so it is the chosen paper and no sixth candidate was scored.

Gate for a pass: pip or npm code that is public, public data, and a primary experiment that runs on a CPU-only Apple laptop with free tools in under 30 minutes counting its clean rerun (about 15 minutes per run, estimated conservatively), at a scale where the reported effect still shows. Candidates were taken from her 2023 to 2026 publications where the result looked reachable by re-scoring released model outputs or analysing released annotations. Her 2026 papers that depend on many LLM or VLM generations were not shortlisted.

Substance scores are this scout's judgment: scientific value (30), centrality to her work (25), headroom (20), scale invariance (15), application and fit (10).

## Candidate 1: From chocolate bunny to chocolate crocodile: Do Language Models Understand Noun Compounds?

- Venue and year: Findings of ACL 2023
- Authors: Jordan Coil (University of British Columbia), Vered Shwartz (University of British Columbia, Vector Institute for AI). She is author 2 of 2, the last author. Verified from the author block of the arXiv source.
- Open access: https://arxiv.org/abs/2305.10568 (v2)
- Code: https://github.com/jordancoil/noun-compound-interpretation at commit f5b27b4cfa649482e3db2fdc4b36fe79dc6d53a8. No LICENSE file in the cloned tree, and the raw-file address for LICENSE on either common default branch name returns HTTP 404.
- Data: a revised SemEval-2013 Task 4 split in the repo's data/ folder (110 test compounds, 105 novel compounds in NCC_set.csv). No data license stated in the repo.
- Gate: authorship pass; access pass; artifact fail; data partial; compute fit fail; scale fail.
  - The headline result scores text-davinci-002 paraphrases obtained through the paid OpenAI API and judged by Mechanical Turk workers. The repo does not contain those GPT-3 outputs; its notebook writes them to a CSV that is not in the repository.
  - The supervised baseline is T5-large fine-tuned for 4 epochs, then sampling as many paraphrases as there are references (4,820 on the test set, per the notebook's own count). That is far beyond 15 minutes on this CPU.
  - The GPT-3 versus T5 contrast cannot be shown at a small scale without the GPT-3 outputs and the human ratings.
- Substance: scientific value 20, centrality 22, headroom 10, scale invariance 6, application and fit 6. Total 64 of 100.
- Result: fail.

## Candidate 2: Is It Bad to Work All the Time? Cross-Cultural Evaluation of Social Norm Biases in GPT-4

- Venue and year: arXiv preprint, 2025
- Authors: Zhuozhuo Joy Liu (University of British Columbia Computer Science, Vector Institute for AI), Farhan Samir (University of British Columbia Linguistics), Mehar Bhatia (Mila, McGill University), Laura K. Nelson (University of British Columbia Sociology), Vered Shwartz (University of British Columbia Computer Science, Vector Institute for AI). She is author 5 of 5, the last author. Verified from the author block of the arXiv source.
- Open access: https://arxiv.org/abs/2505.18322 (v1)
- Code: the paper's footnote links https://github.com/liuzz10/movies_culture_nlp. HTTP 404 on 2026-12-02; https://github.com/liuzz10/movies also returns 404. No license to read.
- Data: GPT-4 generated norms for narratives from different cultures. Not found at the linked address.
- Gate: authorship pass; access pass; artifact fail; data fail; compute fit fail (regenerating the outputs needs the paid GPT-4 API); scale not assessed.
- Substance: scientific value 21, centrality 22, headroom 12, scale invariance 6, application and fit 7. Total 68 of 100.
- Result: fail.

## Candidate 3: Efficiently Identifying Low-Quality Language Subsets in Multilingual Datasets: A Case Study on a Large-Scale Multilingual Audio Dataset

- Venue and year: arXiv 2024; her publication list gives the published version as "A Comparative Approach for Auditing Multilingual Phonetic Transcript Archives", TACL 2025 (https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00759/131563)
- Authors: Farhan Samir (University of British Columbia, Vector Institute for AI), Emily P. Ahn (University of Washington), Shreya Prakash (University of Washington), Márton Soskuthy (University of British Columbia), Vered Shwartz (University of British Columbia, Vector Institute for AI), Jian Zhu (University of British Columbia). She is author 5 of 6. Verified from the author block of the arXiv source.
- Open access: https://arxiv.org/abs/2410.04292 (v1, the only version). The TACL page returned HTTP 403 to a script; OpenAlex lists the arXiv PDF as the open copy.
- Code: none linked in the arXiv v1 source. The only repository link points to the VoxPopuli corpus.
- Data: X-IPAPack (Zhu et al., 2024), a large transcribed audio dataset. The 20 human preference annotations per language subset that the Preference Proportion Test runs on were not found released. Data license not checked because the artifact check failed first.
- Gate: authorship pass; access pass; artifact fail; data fail (no released annotations); compute fit likely pass for the test itself (a statistical test on 20 annotations per subset, per the abstract), fail for the downstream phonetic transcription training; scale not assessed.
- Substance: scientific value 20, centrality 12, headroom 12, scale invariance 12, application and fit 6. Total 62 of 100.
- Result: fail.

## Candidate 4: CASE: Commonsense-Augmented Score with an Expanded Answer Space

- Venue and year: Findings of EMNLP 2023
- Authors: Wenkai Chen, Sahithya Ravi, Vered Shwartz; the paper header lists University of British Columbia and Vector Institute for AI. She is author 3 of 3, the last author. Verified from the ACL Anthology PDF.
- Open access: https://aclanthology.org/2023.findings-emnlp.180/ (13-page PDF)
- Code: footnote 1 reads "Our code is available at Github." and links https://github.com/WK-Chen/Commonsense-Augmented-Score-with-an-Expanded-Answer-Space. HTTP 404 on 2026-12-02, while the account page https://github.com/WK-Chen returns 200. No license to read.
- Data: public multiple-choice commonsense benchmarks. Licenses not checked because the artifact check failed first.
- Gate: authorship pass; access pass; artifact fail; data not assessed; compute fit would likely pass (GPT-2 scoring), but there is no released code to run, so this fails the pip or npm code requirement; scale not assessed.
- Substance: scientific value 18, centrality 18, headroom 12, scale invariance 11, application and fit 7. Total 66 of 100.
- Result: fail.

## Candidate 5: Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models

- Venue and year: EACL 2024, long papers, pages 2257 to 2273
- Authors: Natalie Shapira (Bar-Ilan University), Mosh Levy (Bar-Ilan University), Seyed Hossein Alavi (University of British Columbia, Vector Institute for AI), Xuhui Zhou (Carnegie Mellon University), Yejin Choi (Allen Institute for AI, University of Washington), Yoav Goldberg (Bar-Ilan University, Allen Institute for AI), Maarten Sap (Carnegie Mellon University, Allen Institute for AI), Vered Shwartz (University of British Columbia, Vector Institute for AI). She is author 8 of 8, the last author. Verified from the author block of the ACL Anthology PDF; her publication list gives the same order.
- Open access: https://aclanthology.org/2024.eacl-long.138/ (17-page PDF; the Anthology page licenses material from 2016 on under CC BY 4.0)
- Code: footnote 3 links https://github.com/salavi/Clever_Hans_or_N-ToM. Shallow clone at commit a16b224e3b046405f14d59439fb58c8a548aa801 (2024-05-06). The tree has 39 entries and no LICENSE file, and the GitHub API reports no license. Their code therefore stays out of the package's public files, and the package writes its own scorer. requirements.txt lists pip packages only (datasets, numpy, openai, scikit_learn, tqdm); the scoring functions in Adv-CSFB/predict.py use numpy and scikit-learn.
- Data: the Adv-CSFB stories in the repo (110 unexpected contents and 73 unexpected transfer stories, the counts section 3.1 gives) and, under Adv-CSFB/results_log, the saved predictions of 5 OpenAI models (text-davinci-001, text-davinci-002, text-davinci-003, gpt-3.5-turbo-0301, gpt-4) on all 183 stories, 3 questions per story, with the gold fields. No data license is stated in the repo. The paper's ethics statement says all datasets it used are publicly available.
- Gate: authorship pass; access pass; artifact pass (public code and released per-story outputs, no license, so the code stays private); data partial (public, no license stated); compute fit pass; scale pass.
  - Primary experiment: re-score the released outputs to rebuild Figures 2 and 3 (accuracy per adversarial category, the average of questions 2 and 3) and the Adv-CSFB column of Table 2 (question level and story level). A scout spot check with a short scorer written for the check matched all 55 bars of Figures 2 and 3 to within 0.09 points, and all 8 Adv-CSFB values of Table 2 for the 4 GPT models after rounding to whole numbers. It took about 0.1 s wall clock on this laptop, so a clean rerun fits easily.
  - Scale: the released outputs cover the paper's full Adv-CSFB evaluation set, so nothing has to be scaled down. Each category holds 7 to 20 stories, which limits how precise the per-category bars are.
  - Table 2 also reports Flan-T5-small, base and large on Adv-CSFB. Those models fit on this CPU, and 183 stories times 3 questions is 549 short prompts, so a small-model extension would also fit.
- Substance: scientific value 22, centrality 19, headroom 15, scale invariance 14, application and fit 8. Total 78 of 100.
- Result: pass.

## Decision

Chosen paper: candidate 5, "Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models" (EACL 2024).

Why it won: it is the only one of the 5 candidates whose released artifacts let the paper's own numbers be rebuilt on this laptop. The repository ships the per-story outputs of the 5 GPT models behind Figures 2 and 3, so the primary experiment is a released-output replay that needs pip packages, no paid API and under a second of CPU time, at the paper's full scale. Candidates 1 to 4 failed for the reasons given above. Its weak points: neither the code nor the data carries a license, and each per-category bar rests on 7 to 20 stories.

MemeCap (EMNLP 2023; EunJeong Hwang and Vered Shwartz, both University of British Columbia and Vector Institute for AI) was looked at alongside candidate 5 and not scored. Its repository, https://github.com/eujhwang/meme-cap, holds a README and 2 meme data files, no LICENSE file and no model outputs, so its result would need vision-language model generation.
