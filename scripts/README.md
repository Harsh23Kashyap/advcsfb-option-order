# scripts

Run from the package folder with the locked environment. Each script writes new files only and stops if an output exists.

- `run_baseline.py <new output.json>`: replays the released GPT-4 and text-davinci-002 outputs into the 10 unexpected transfer bars of Figure 2 and checks them against the stated tolerance.
- `power_check.py <new output.json>`: the design-stage check of cohort size and interval half-width.
- `run_extension.py run qwen2-0.5b-instruct`: the sealed extension run (option log-probabilities under both orders, then the analysis). Run it through `prt heavy`; it refuses model weights whose sha256 differs from the pin.
- `rerun_extension.py rerun qwen2-0.5b-instruct`: the clean rerun into results/rerun/, with an emptied environment and no bytecode.

Example: `environment/.venv/bin/python scripts/run_baseline.py "$(mktemp -d)/baseline-replay.json"`.
