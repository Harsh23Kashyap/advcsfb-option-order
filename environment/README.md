# Environment

Python 3.11 with numpy, pytest, torch and transformers, pinned in pyproject.toml and locked in uv.lock.

## Fresh machine

1. Install uv (https://docs.astral.sh/uv/).
2. From this folder: `uv sync --python 3.11 --frozen`. This creates `.venv` from the lockfile and needs network access once to fetch wheels.
3. Inputs the scripts read, outside the package:
   - `../../cache/repos/Clever_Hans_or_N-ToM`: `git clone https://github.com/salavi/Clever_Hans_or_N-ToM` and `git checkout a16b224e3b046405f14d59439fb58c8a548aa801`. The repository has no license, so it is not copied into this package.
   - `../../cache/models/Qwen/Qwen2-0.5B-Instruct@c540970f9e29518b1d8f06ab8b24cba66ad77b6d`: config.json, generation_config.json, LICENSE, model.safetensors, tokenizer.json and tokenizer_config.json from https://huggingface.co/Qwen/Qwen2-0.5B-Instruct at that revision. The runner refuses weights whose sha256 differs from the one pinned in scripts/run_extension.py.
4. Check: `.venv/bin/python -m pytest -q ../tests` (12 tests).

## Commands (from the package folder)

- Baseline replay: `environment/.venv/bin/python scripts/run_baseline.py <new output.json>`
- Discriminating-power check: `environment/.venv/bin/python scripts/power_check.py <new output.json>`
- Sealed extension run: `cd <root>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py run qwen2-0.5b-instruct`, where `<root>` is the folder two levels above this package (the one that holds `toolkit/`) and `<pkg>` this package's absolute path. The scripts find their inputs from their own location, so the working directory does not matter.

Every script writes new files only and stops if the output exists.
