# Feasibility

Checked 2026-12-02 on this laptop (Apple Silicon, 14 logical CPUs, CPU only, Darwin 25.6.0).

## Tools

- uv 0.11.31 (Homebrew), Python 3.11.15 from uv.
- Pins (environment/pyproject.toml, resolved in environment/uv.lock): numpy 2.2.6, pytest 9.0.2, torch 2.6.0, transformers 4.52.4; uv resolved tokenizers 0.21.4 and safetensors 0.8.0 with them.
- Install commands used, from environment/: `UV_CACHE_DIR=<root>/cache/uv uv lock --python 3.11`, then `uv sync --python 3.11 --frozen` (18 s from the shared wheel cache; log in environment/uv-install.log). The .venv takes 503 MB.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| Adv-CSFB released outputs, results_log/unexpected_transfer_gpt-4_kosinski-test.txt | repo commit a16b224e3b046405f14d59439fb58c8a548aa801 | a8663c7ce6698025e47833752ad0910efb614752b95dcbdd283d195774fb62e1 |
| results_log/unexpected_transfer_text-davinci-002_kosinski-test.txt | same | aa44c1b96ed8eddeeb762ac8c58a68f0d4393deb6a415c794465bf7e2adf7c1a |
| results_log/unexpected_transfer_text-davinci-003_kosinski-test.txt (prompt source) | same | 353d3af2cf34375faeba38e461141f19365f9d7fec16424c4b43ed08879ffff6 |
| results_log/unexpected_contents_text-davinci-003_kosinski-test.txt (prompt source) | same | ddf7105aa451609745ab8f8c669e6519fe024bf70a8d08082c0e8a779b2be1ed |
| Qwen2-0.5B-Instruct model.safetensors (shared cache) | Hugging Face revision c540970f9e29518b1d8f06ab8b24cba66ad77b6d | 130282af0dfa9fe5840737cc49a0d339d06075f83c5a315c3372c9a0740d0b96 |
| Qwen2-1.5B-Instruct model.safetensors (shared cache) | revision 2ebb13f1f55edeb5bd4b108d0ad589397a6ee4ac | 302e327795994403cb1e3cb6a3345c76b246b894d14078c936b570c83a4e9057 |

The repository has no license, so its files stay in the shared cache and are read at run time; none is copied into the package. The Qwen2 weights carry Apache 2.0 (LICENSE file next to the weights). The runner checks the weight hash before loading, loads with local_files_only, safetensors only and no trust_remote_code, and runs the worker with an emptied environment (no credentials, Hugging Face offline flags set).

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q tests`: 12 passed.
- Baseline (released-output replay): 23 of 23 checks passed in 1.7 s (BASELINE_FIDELITY.md).
- Runner without a seal: `run_extension.py run qwen2-0.5b-instruct` exits 1 with "refusing to run: no seal at results/freeze.json".
- Development slice only (source stories idx 1 and 2 of both tasks: 21 stories, 126 scored items, 252 option scores), Qwen2-0.5B-Instruct, through `prt heavy`:
  - one pass per option: 276 s of scoring;
  - story text run once and its key-value cache reused: 247 s of scoring and 73 s user CPU for the whole process. 126 of 126 choices equal the uncached run; largest log-probability difference 4.9e-5.
  - The heavy command got 66% CPU (uncached) and 36% CPU (cached) by `time`. A process listing right after the second run showed two other packages' Python processes at about 400% CPU together, which fits the low share.
- The preflight analysis files exist in results/preflight; their endpoint values were not read before the seal.

## Fit

- Primary run: 162 cohort stories, 972 scored items. Scaling the cached preflight by 972 / 126 gives about 9 minutes of CPU and about 32 minutes wall clock if the same contention holds.
- Qwen2-1.5B-Instruct has 3 times the parameters, so roughly 3 times the cost. It is left unrun in the protocol, with its command.
- Disk: no new download. The package's working data stay well under 3 GB (the .venv is 503 MB).
