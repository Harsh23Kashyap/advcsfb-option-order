# validate

Written separately from the runner: nothing here imports src/ or scripts/. Both files use the Python standard library only.

- `validate_extension.py`: recomputes every count and interval from results/extension/qwen2-0.5b-instruct.jsonl and the released files, runs the planted-corruption checks and writes results/extension-validation.json once. `python3 validate/validate_extension.py --dry` prints the record instead.
- `compare_rerun.py`: applies the PROTOCOL.md rerun tolerance and writes results/rerun.json once. `python3 validate/compare_rerun.py --dry <first.jsonl> <second.jsonl>` compares two row files and writes nothing.
