# Sources

All retrieved 2026-12-02. The chosen paper is candidate 5 in SELECTION.md. The other candidate sources were used only for the feasibility gate.

## Official pages

- https://www.cs.ubc.ca/people/vered-shwartz: UBC Computer Science people page. Used for title, department and research areas.
- https://www.cs.ubc.ca/~vshwartz/: her personal page. Used for title and current affiliation.
- https://www.cs.ubc.ca/~vshwartz/papers.json: the data file behind her Publications page (87 entries). Used to pick candidates and to confirm venue, year and author order.

## Chosen paper

- ACL Anthology 2024.eacl-long.138, "Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in Large Language Models", EACL 2024, pages 2257 to 2273. PDF from https://aclanthology.org/2024.eacl-long.138.pdf, 17 pages, sha256 b490719cc57234b4231e90e28b0a91163e611534c4b72e270e8fc93bd298428c. License: CC BY 4.0 (the Anthology page licenses material from 2016 on under it). Used for authorship, the method, the Adv-CSFB evaluation (sections 3.1 and 5.2, Figures 2 and 3, Table 2), the stated limitations and the code link.

## Code and released outputs for the chosen paper

- https://github.com/salavi/Clever_Hans_or_N-ToM at commit a16b224e3b046405f14d59439fb58c8a548aa801 (shallow clone in the shared cache). No LICENSE file and no license in the GitHub API record. Read: requirements.txt, the scoring functions in Adv-CSFB/predict.py, the code cells of Adv-CSFB/Accuracy by Category.ipynb, and the record format of the 10 files in Adv-CSFB/results_log. Used for the Adv-CSFB stories (110 unexpected contents, 73 unexpected transfer) and the released predictions of 5 OpenAI models. Nothing from it is copied into this package; the scout spot check used a scorer written for this package.

## Other candidate papers

- arXiv 2305.10568v2, "From chocolate bunny to chocolate crocodile: Do Language Models Understand Noun Compounds?" Source bundle from https://arxiv.org/e-print/2305.10568, sha256 b6ce297e9d8ad761be98bcd97db9203467dfae66601c9f7c982be4f76a591b58. License: arXiv non-exclusive distribution license 1.0. Used for authorship, excerpts of the method, evaluation and limitations sections (2 and 7) for the gate check, and the code link.
- arXiv 2505.18322v1, "Is It Bad to Work All the Time? Cross-Cultural Evaluation of Social Norm Biases in GPT-4". Source bundle from https://arxiv.org/e-print/2505.18322, sha256 ebbf4e6fc3e4027003b88388d6ab45e72c3f35e4d12c9fda0789e906704409ce. License: arXiv non-exclusive distribution license 1.0. Used for authorship and the code link.
- arXiv 2410.04292v1, "Efficiently Identifying Low-Quality Language Subsets in Multilingual Datasets: A Case Study on a Large-Scale Multilingual Audio Dataset". Source bundle from https://arxiv.org/e-print/2410.04292, sha256 82d44296c56558744e3e62717f370b48e3682a6d611473ad8d42fa8873e5c5c5. License: CC BY-NC-SA 4.0. Used for authorship, the abstract and a search for code or data links.
- ACL Anthology 2023.findings-emnlp.180, "CASE: Commonsense-Augmented Score with an Expanded Answer Space". PDF from https://aclanthology.org/2023.findings-emnlp.180.pdf, sha256 368bb3870a15d505020f5a48c98706938500ba8a2510d78f4689a70665494b0c. License not checked. Used for authorship and the code link.
- ACL Anthology 2023.emnlp-main.89, "MemeCap: A Dataset for Captioning and Interpreting Memes". PDF from https://aclanthology.org/2023.emnlp-main.89.pdf, sha256 6f5ef01a8a7845eeaa404192ad4cba81e54eceaca9cd90edf851d0957b993983. License: CC BY 4.0 (same Anthology terms). Used for the author block and the code link only.
- OpenAlex record https://api.openalex.org/works/doi:10.1162/tacl_a_00759: used to find the open copy of the TACL version of the third candidate.

## Other code repositories

- https://github.com/jordancoil/noun-compound-interpretation at commit f5b27b4cfa649482e3db2fdc4b36fe79dc6d53a8 (shallow clone). No LICENSE file. Used to check which data and outputs were released; no code was run and none is copied into this package.
- https://github.com/liuzz10/movies_culture_nlp and https://github.com/liuzz10/movies: HTTP 404.
- https://github.com/WK-Chen/Commonsense-Augmented-Score-with-an-Expanded-Answer-Space: HTTP 404.
- https://github.com/eujhwang/meme-cap: file tree read through the GitHub API (README.md, data/memes-test.json, data/memes-trainval.json); no license in the API record. Not cloned.
