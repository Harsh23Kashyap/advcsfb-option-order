"""Clean rerun of the sealed extension into results/rerun/, using the sealed runner's own functions.

Same locked environment (environment/.venv), no new build. The worker runs with an emptied environment,
python -B, an empty bytecode prefix and an empty Hugging Face home, so no bytecode or hub cache is reused.

  environment/.venv/bin/python -B scripts/rerun_extension.py rerun qwen2-0.5b-instruct
"""
import importlib.util
import json
import os
import sys
import tempfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PKG, "results", "rerun")


def runner():
    spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts", "run_extension.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    cmd, tag = argv[0], argv[1]
    ext = runner()
    ext.require_seal()
    if cmd == "worker":
        ext.score(tag, ext.cohort_items(dev=False), os.path.join(OUT_DIR, f"{tag}.jsonl"),
                  os.path.join(OUT_DIR, f"{tag}.progress.jsonl"))
        return 0
    if cmd != "rerun":
        raise SystemExit(f"unknown command {cmd}")
    os.makedirs(OUT_DIR, exist_ok=False)
    scratch = tempfile.mkdtemp(prefix=".rerun-empty-", dir=PKG)
    env = {"PATH": "/usr/bin:/bin", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": os.path.join(scratch, "pycache"),
           "HF_HOME": os.path.join(scratch, "hf"), "XDG_CACHE_HOME": os.path.join(scratch, "xdg")}
    receipt = os.path.join(OUT_DIR, f"receipt-{tag}.json.gz")
    rec = ext.integrity.run_with_receipt([sys.executable, "-B", os.path.abspath(__file__), "worker", tag],
                                         receipt, cwd=PKG, timeout=5400, env=env)
    if rec["returncode"] == 0:
        with ext.integrity.open_new(os.path.join(OUT_DIR, f"{tag}-analysis.json")) as f:
            json.dump(ext.analyze(ext.read_jsonl(os.path.join(OUT_DIR, f"{tag}.jsonl"))), f, indent=1)
    with ext.integrity.open_new(os.path.join(OUT_DIR, "rerun-run.json")) as f:
        json.dump({"model": tag, "exit_code": rec["returncode"], "seconds": rec["seconds"], "env": sorted(env),
                   "receipt": os.path.relpath(receipt, PKG)}, f, indent=1)
    return rec["returncode"] or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
